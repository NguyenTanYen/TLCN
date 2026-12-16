import re

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import head_department, require
from ..models import ClassSection, Department, Lecturer, User
from ..security import hash_password
from ..services import accounts, departments, lms

router = APIRouter(prefix="/api/lecturer-accounts", tags=["Giảng viên và tài khoản"])


class LecturerIn(BaseModel):
    lecturer_code: str = Field(min_length=2, max_length=20)
    full_name: str = Field(min_length=2, max_length=100)
    department: str | None = Field(default=None, max_length=150)
    email: str | None = Field(default=None, max_length=150)
    program_ids: list[int] = []
    create_account: bool = True


class LecturerEdit(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    department: str | None = Field(default=None, max_length=150)
    email: str | None = Field(default=None, max_length=150)
    is_active: bool = True
    program_ids: list[int] | None = None


class AccountIn(BaseModel):
    email: str | None = Field(default=None, max_length=150)


class CredentialsEdit(BaseModel):
    username: str | None = Field(default=None, max_length=50)
    password: str | None = Field(default=None, min_length=8, max_length=200)


def _department(db: Session, value: str | None) -> Department | None:
    try:
        return departments.resolve(db, value)
    except ValueError as ex:
        raise HTTPException(422, str(ex))


def _row(db: Session, lid: int | None = None, department_id: int | None = None) -> list[dict]:
    sql = """SELECT l.id, l.lecturer_code, l.full_name, l.department, l.user_id, u.username, u.is_active,
                    l.moodle_identity_verified, l.contact_email IS NOT NULL AS has_contact_email
             FROM lecturers l LEFT JOIN users u ON u.id=l.user_id """
    if department_id is not None:
        return [dict(r) for r in db.execute(text(sql + "WHERE l.department_id=:d ORDER BY l.lecturer_code"),
                                            {"d": department_id}).mappings()]
    sql = """SELECT t.*, u.email, l.contact_email, issuer.username AS issued_by,
                    (SELECT COUNT(*) FROM class_sections cs WHERE cs.lecturer_id=l.id) AS n_sections,
                    (SELECT COUNT(*) FROM class_sections cs WHERE cs.lecturer_id=l.id AND cs.moodle_course_id IS NOT NULL) AS n_moodle
             FROM (""" + sql + """) t JOIN lecturers l ON l.id=t.id
             LEFT JOIN users u ON u.id=l.user_id LEFT JOIN users issuer ON issuer.id=l.account_issued_by """
    out = [dict(r) for r in db.execute(text(sql + ("WHERE l.id=:i " if lid else "") + "ORDER BY l.lecturer_code"),
                                      {"i": lid} if lid else {}).mappings()]
    progs: dict[int, list[dict]] = {}
    for r in db.execute(text("""SELECT lp.lecturer_id, p.id, p.code FROM lecturer_programs lp JOIN programs p ON p.id=lp.program_id
                                ORDER BY p.cohort_year IS NULL, p.cohort_year DESC, p.code""")).all():
        progs.setdefault(r[0], []).append({"id": r[1], "code": r[2]})
    for o in out:
        o["programs"] = progs.get(o["id"], [])
    return out


def _lecturer(db: Session, lid: int, *, lock: bool = False) -> Lecturer:
    lec = db.get(Lecturer, lid, with_for_update=lock)
    if not lec:
        raise HTTPException(404, "Không tìm thấy giảng viên")
    return lec


def _moodle_account(lec: Lecturer, u: User) -> dict:
    if not lms.configured():
        return {"status": "skipped", "message": "Chưa cấu hình kết nối Moodle – tài khoản Moodle sẽ được tạo khi đồng bộ lớp"}
    try:
        r = lms.ensure_users([lms.person(lec.lecturer_code, lec.full_name, u.lms_username, u.email or "")])
    except lms.MoodleWSError as ex:
        return {"status": "error", "message": str(ex)}
    return {"status": "ok", "created": r.get("created", 0)}


def _verify_moodle_account(db: Session, lec: Lecturer, u: User) -> dict:
    db.refresh(lec, with_for_update=True)
    db.refresh(u, with_for_update=True)
    if not u.is_active or lec.user_id != u.id:
        return {"status": "error", "message": "Tài khoản không còn hoạt động hoặc đã đổi liên kết."}
    if not lms.configured():
        return {"status": "skipped", "message": "Chưa cấu hình Moodle. Tài khoản đã lưu trên hệ thống và chờ xác minh Moodle."}
    try:
        result = lms.ensure_lecturer_identity(lec, u.lms_username, u.email)
    except lms.MoodleWSError as ex:
        return {"status": "error", "message": str(ex)}
    lec.moodle_identity_verified = True
    db.commit()
    return {"status": "ok", "created": result.get("created", 0)}


def _moodle_active(lec: Lecturer, u: User) -> dict:
    if not lms.configured():
        return {"status": "skipped", "message": "Chưa cấu hình kết nối Moodle – chỉ đổi trạng thái trên hệ thống"}
    if lec.moodle_identity_verified is False:
        return {"status": "skipped", "message": "Định danh Moodle chưa được xác minh – chỉ đổi trạng thái trên hệ thống."}
    identity = {"idnumber": lec.lecturer_code, "email": u.email or ""} if lec.moodle_identity_verified else {}
    try:
        r = lms.set_user_suspended(u.lms_username, not u.is_active, **identity)
    except lms.MoodleWSError as ex:
        return {"status": "error", "message": str(ex)}
    if not r.get("found"):
        return {"status": "none", "message": "Chưa có tài khoản Moodle cùng tên đăng nhập"}
    return {"status": "ok", "suspended": bool(r.get("suspended"))}


@router.get("/departments")
def list_departments(db: Session = Depends(get_db), me: User = Depends(require("admin", "department_head"))):
    if me.role == "department_head":
        return [db.get(Department, head_department(db, me)).name]
    return [d.name for d in db.query(Department).order_by(Department.name)]


@router.get("")
def list_lecturers(db: Session = Depends(get_db), me: User = Depends(require("admin", "department_head"))):
    return _row(db, department_id=head_department(db, me) if me.role == "department_head" else None)


@router.post("", status_code=201)
def create_lecturer(body: LecturerIn, db: Session = Depends(get_db), me: User = Depends(require("admin"))):
    code = body.lecturer_code.strip()
    if not re.fullmatch(r"[A-Za-z0-9._-]{2,20}", code):
        raise HTTPException(422, "Mã GV chỉ gồm chữ, số, dấu . _ - (2–20 ký tự)")
    if db.query(Lecturer).filter(Lecturer.lecturer_code == code).first():
        raise HTTPException(409, f"Mã GV {code} đã tồn tại")
    dept = _department(db, body.department)
    try:
        lec = Lecturer(lecturer_code=code, full_name=" ".join(body.full_name.split()), department=dept.name if dept else None,
                       department_id=dept.id if dept else None, contact_email=accounts.clean_email(body.email))
        db.add(lec)
        db.flush()
        accounts.set_programs(db, lec, body.program_ids)
        if not body.create_account:
            db.commit()
            return {"id": lec.id}
        u, pw, how = accounts.ensure_account(db, lec, body.email)
        lec.account_issued_by = me.id
    except accounts.AccountError as ex:
        db.rollback()
        raise HTTPException(409, str(ex))
    db.commit()
    return {"id": lec.id, "username": u.username, "password": pw, "account": how, "moodle_account": _moodle_account(lec, u)}


@router.put("/{lid}")
def update_lecturer(lid: int, body: LecturerEdit, db: Session = Depends(get_db), me: User = Depends(require("admin"))):
    lec = _lecturer(db, lid, lock=True)
    lec.full_name = " ".join(body.full_name.split())
    if body.department is not None and body.department.strip() != (lec.department or ""):
        dept = _department(db, body.department)
        lec.department, lec.department_id = (dept.name, dept.id) if dept else (None, None)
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
            changed_email = accounts.set_email(db, u, body.email)
            if changed_email and lec.moodle_identity_verified is not None:
                lec.moodle_identity_verified = False
        except accounts.AccountError as ex:
            db.rollback()
            raise HTTPException(409, str(ex))
        changed = u.is_active != body.is_active
        u.is_active = body.is_active
    else:
        try:
            lec.contact_email = accounts.clean_email(body.email)
        except accounts.AccountError as ex:
            raise HTTPException(422, str(ex))
    db.commit()
    row = _row(db, lid)[0]
    if changed:
        row["moodle"] = _moodle_active(lec, u)
    return row


@router.post("/{lid}/account", status_code=201)
def create_account(lid: int, body: AccountIn, db: Session = Depends(get_db), me: User = Depends(require("admin", "department_head"))):
    delegated = me.role == "department_head"
    department_id = head_department(db, me, lock=True) if delegated else None
    lec = db.get(Lecturer, lid, with_for_update=True)
    if lec is None or (delegated and lec.department_id != department_id):
        raise HTTPException(404, "Không tìm thấy giảng viên trong phạm vi quản lý")
    if lec.user_id:
        raise HTTPException(409, "Giảng viên đã có tài khoản")
    if delegated and body.email is not None:
        raise HTTPException(422, "Cấp tài khoản theo email do quản lý xác nhận trong hồ sơ")
    if delegated and not lec.contact_email:
        raise HTTPException(409, "Hồ sơ chưa có email định danh do quản lý xác nhận")
    try:
        u, pw, how = accounts.ensure_account(db, lec, body.email or lec.contact_email, allow_link=not delegated)
        lec.account_issued_by = me.id
        if delegated:
            lec.moodle_identity_verified = False
    except accounts.AccountError as ex:
        db.rollback()
        raise HTTPException(409, str(ex))
    db.commit()
    if delegated:
        return {"username": u.username, "account": how, "moodle_account": _verify_moodle_account(db, lec, u)}
    return {"username": u.username, "password": pw, "account": how, "moodle_account": _moodle_account(lec, u)}


@router.post("/{lid}/moodle-account")
def verify_moodle_account(lid: int, db: Session = Depends(get_db), me: User = Depends(require("admin", "department_head"))):
    delegated = me.role == "department_head"
    department_id = head_department(db, me, lock=True) if delegated else None
    lec = db.get(Lecturer, lid, with_for_update=True)
    if lec is None or (delegated and lec.department_id != department_id):
        raise HTTPException(404, "Không tìm thấy giảng viên trong phạm vi quản lý")
    u = lec.user
    if lec.moodle_identity_verified is None or not u or u.role != "lecturer" or not u.is_active:
        raise HTTPException(409, "Chỉ xác minh tài khoản đang hoạt động thuộc luồng cấp của Trưởng bộ môn")
    return _verify_moodle_account(db, lec, u)


@router.patch("/{lid}/credentials")
def update_credentials(lid: int, body: CredentialsEdit, db: Session = Depends(get_db), _=Depends(require("admin"))):
    lec = _lecturer(db, lid, lock=True)
    u = db.get(User, lec.user_id, with_for_update=True) if lec.user_id else None
    if not u or u.role != "lecturer":
        raise HTTPException(409, "Giảng viên chưa có tài khoản đăng nhập")
    if body.username is None and body.password is None:
        raise HTTPException(422, "Nhập tên đăng nhập hoặc mật khẩu mới")
    if body.username is not None:
        username = body.username.strip().lower()
        if not accounts.USERNAME_OK.fullmatch(username):
            raise HTTPException(422, "Tên đăng nhập gồm 2–49 ký tự, bắt đầu bằng chữ hoặc số và chỉ dùng chữ, số, dấu . _ -")
        if username != u.username:
            if db.query(User.id).filter(User.id != u.id,
                                       (User.username == username) | (User.moodle_username == username)).first():
                raise HTTPException(409, "Tên đăng nhập đã được sử dụng")
            u.moodle_username = u.lms_username
            u.username = username
    if body.password is not None:
        if not body.password.strip():
            raise HTTPException(422, "Mật khẩu không được chỉ gồm khoảng trắng")
        u.password_hash = hash_password(body.password)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Tên đăng nhập đã được sử dụng")
    return {"username": u.username}


@router.post("/{lid}/reset-password")
def reset_password(lid: int, db: Session = Depends(get_db), _=Depends(require("admin"))):
    lec = _lecturer(db, lid, lock=True)
    u = db.get(User, lec.user_id, with_for_update=True) if lec.user_id else None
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
