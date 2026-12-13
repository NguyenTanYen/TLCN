import re

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import require
from ..models import ClassSection, Lecturer, User
from ..security import hash_password
from ..services import accounts, departments, lms

router = APIRouter(prefix="/api/lecturer-accounts", tags=["Giảng viên và tài khoản"])


class LecturerIn(BaseModel):
    lecturer_code: str = Field(min_length=2, max_length=20)
    full_name: str = Field(min_length=2, max_length=100)
    department: str | None = Field(default=None, max_length=150)
    email: str | None = Field(default=None, max_length=150)
    program_ids: list[int] = []


class LecturerEdit(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    department: str | None = Field(default=None, max_length=150)
    email: str | None = Field(default=None, max_length=150)
    is_active: bool = True
    program_ids: list[int] | None = None


class AccountIn(BaseModel):
    email: str | None = Field(default=None, max_length=150)


def _department(value: str | None, current: str | None = None) -> str | None:
    if current is not None and (value or "").strip() == current:
        return current
    try:
        return departments.normalize(value)
    except ValueError as ex:
        raise HTTPException(422, str(ex))


def _row(db: Session, lid: int | None = None) -> list[dict]:
    sql = """SELECT l.id, l.lecturer_code, l.full_name, l.department, l.user_id, u.username, u.email, u.is_active,
                    (SELECT COUNT(*) FROM class_sections cs WHERE cs.lecturer_id=l.id) AS n_sections,
                    (SELECT COUNT(*) FROM class_sections cs WHERE cs.lecturer_id=l.id AND cs.moodle_course_id IS NOT NULL) AS n_moodle
             FROM lecturers l LEFT JOIN users u ON u.id=l.user_id """ + ("WHERE l.id=:i " if lid else "") + "ORDER BY l.lecturer_code"
    out = [dict(r) for r in db.execute(text(sql), {"i": lid} if lid else {}).mappings()]
    progs: dict[int, list[dict]] = {}
    for r in db.execute(text("""SELECT lp.lecturer_id, p.id, p.code FROM lecturer_programs lp JOIN programs p ON p.id=lp.program_id
                                ORDER BY p.cohort_year IS NULL, p.cohort_year DESC, p.code""")).all():
        progs.setdefault(r[0], []).append({"id": r[1], "code": r[2]})
    for o in out:
        o["programs"] = progs.get(o["id"], [])
    return out


def _lecturer(db: Session, lid: int) -> Lecturer:
    lec = db.get(Lecturer, lid)
    if not lec:
        raise HTTPException(404, "Không tìm thấy giảng viên")
    return lec


def _moodle_account(lec: Lecturer, u: User) -> dict:
    if not lms.configured():
        return {"status": "skipped", "message": "Chưa cấu hình kết nối Moodle – tài khoản Moodle sẽ được tạo khi đồng bộ lớp"}
    try:
        r = lms.ensure_users([lms.person(lec.lecturer_code, lec.full_name, u.username, u.email or "")])
    except lms.MoodleWSError as ex:
        return {"status": "error", "message": str(ex)}
    return {"status": "ok", "created": r.get("created", 0)}


def _moodle_active(username: str, active: bool) -> dict:
    if not lms.configured():
        return {"status": "skipped", "message": "Chưa cấu hình kết nối Moodle – chỉ đổi trạng thái trên hệ thống"}
    try:
        r = lms.set_user_suspended(username, not active)
    except lms.MoodleWSError as ex:
        return {"status": "error", "message": str(ex)}
    if not r.get("found"):
        return {"status": "none", "message": "Chưa có tài khoản Moodle cùng tên đăng nhập"}
    return {"status": "ok", "suspended": bool(r.get("suspended"))}


@router.get("/departments")
def list_departments(_=Depends(require("admin"))):
    return list(departments.DEPARTMENTS)


@router.get("")
def list_lecturers(db: Session = Depends(get_db), _=Depends(require("admin"))):
    return _row(db)


@router.post("", status_code=201)
def create_lecturer(body: LecturerIn, db: Session = Depends(get_db), _=Depends(require("admin"))):
    code = body.lecturer_code.strip()
    if not re.fullmatch(r"[A-Za-z0-9._-]{2,20}", code):
        raise HTTPException(422, "Mã GV chỉ gồm chữ, số, dấu . _ - (2–20 ký tự)")
    if db.query(Lecturer).filter(Lecturer.lecturer_code == code).first():
        raise HTTPException(409, f"Mã GV {code} đã tồn tại")
    lec = Lecturer(lecturer_code=code, full_name=" ".join(body.full_name.split()), department=_department(body.department))
    db.add(lec)
    try:
        db.flush()
        accounts.set_programs(db, lec, body.program_ids)
        u, pw, how = accounts.ensure_account(db, lec, body.email)
    except accounts.AccountError as ex:
        db.rollback()
        raise HTTPException(409, str(ex))
    db.commit()
    return {"id": lec.id, "username": u.username, "password": pw, "account": how, "moodle_account": _moodle_account(lec, u)}


@router.put("/{lid}")
def update_lecturer(lid: int, body: LecturerEdit, db: Session = Depends(get_db), me: User = Depends(require("admin"))):
    lec = _lecturer(db, lid)
    lec.full_name = " ".join(body.full_name.split())
    if body.department is not None:
        lec.department = _department(body.department, lec.department)
    if body.program_ids is not None:
        try:
            accounts.set_programs(db, lec, body.program_ids)
        except accounts.AccountError as ex:
            db.rollback()
            raise HTTPException(422, str(ex))
    u = db.get(User, lec.user_id) if lec.user_id else None
    changed = False
    if u:
        if u.role != "lecturer":
            raise HTTPException(409, "Tài khoản gắn với giảng viên này không phải tài khoản giảng viên")
        u.full_name = lec.full_name
        try:
            accounts.set_email(db, u, body.email)
        except accounts.AccountError as ex:
            db.rollback()
            raise HTTPException(409, str(ex))
        changed = u.is_active != body.is_active
        u.is_active = body.is_active
    elif body.email or not body.is_active:
        raise HTTPException(409, "Giảng viên chưa có tài khoản – bấm \"Cấp tài khoản\" trước")
    db.commit()
    row = _row(db, lid)[0]
    if changed:
        row["moodle"] = _moodle_active(u.username, body.is_active)
    return row


@router.post("/{lid}/account", status_code=201)
def create_account(lid: int, body: AccountIn, db: Session = Depends(get_db), _=Depends(require("admin"))):
    lec = _lecturer(db, lid)
    if lec.user_id:
        raise HTTPException(409, "Giảng viên đã có tài khoản")
    try:
        u, pw, how = accounts.ensure_account(db, lec, body.email)
    except accounts.AccountError as ex:
        db.rollback()
        raise HTTPException(409, str(ex))
    db.commit()
    return {"username": u.username, "password": pw, "account": how, "moodle_account": _moodle_account(lec, u)}


@router.post("/{lid}/reset-password")
def reset_password(lid: int, db: Session = Depends(get_db), _=Depends(require("admin"))):
    lec = _lecturer(db, lid)
    u = db.get(User, lec.user_id) if lec.user_id else None
    if not u or u.role != "lecturer":
        raise HTTPException(409, "Giảng viên chưa có tài khoản đăng nhập")
    pw = accounts.new_password()
    u.password_hash = hash_password(pw)
    db.commit()
    return {"username": u.username, "password": pw}


@router.post("/{lid}/moodle-sync")
def moodle_sync(lid: int, db: Session = Depends(get_db), _=Depends(require("admin"))):
    from .courses import _auto_provision
    lec = _lecturer(db, lid)
    if not lec.user_id:
        raise HTTPException(409, "Giảng viên chưa có tài khoản đăng nhập – cấp tài khoản trước khi đồng bộ Moodle")
    out = []
    for cs in db.query(ClassSection).filter(ClassSection.lecturer_id == lid).order_by(ClassSection.section_code).all():
        out.append({"section_id": cs.id, "section_code": cs.section_code, **_auto_provision(db, cs)})
    return {"sections": out, "n_ok": sum(1 for r in out if r["status"] == "ok"), "n_error": sum(1 for r in out if r["status"] == "error"),
            "skipped": any(r["status"] == "skipped" for r in out)}
