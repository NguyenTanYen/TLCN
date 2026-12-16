import html
import json
import os
import time
import uuid
from urllib.parse import quote

import jwt
from fastapi import APIRouter, Body, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..deps import current_user
from ..models import ClassSection, Lecturer, User
from ..schemas import LoginIn
from ..security import create_token, hash_password, verify_password

router = APIRouter(prefix="/api/auth", tags=["Xác thực"])
STUDENT_MSG = "Sinh viên làm bài và xem kết quả phân tích trên Moodle – hệ thống này dành cho giảng viên"


def user_info(u: User) -> dict:
    return {"id": u.id, "username": u.username, "full_name": u.full_name, "role": u.role,
            "lecturer_id": u.lecturer.id if u.lecturer else None,
            "student_id": u.student.id if u.student else None}


def _token(u: User) -> dict:
    return {"access_token": create_token(u.id, u.role), "token_type": "bearer", "user": user_info(u)}


_login_fails: dict[str, list[float]] = {}
LOGIN_MAX_FAILS = 10
LOGIN_WINDOW_S = 900


def _login_recent(key: str) -> list[float]:
    now = time.time()
    hits = [t for t in _login_fails.get(key, []) if now - t < LOGIN_WINDOW_S]
    if hits:
        _login_fails[key] = hits
    else:
        _login_fails.pop(key, None)
    return hits


@router.post("/login")
def login(body: LoginIn, request: Request, db: Session = Depends(get_db)):
    username = body.username.strip()
    key = f"{request.client.host if request.client else '-'}|{username.lower()}"
    if len(_login_recent(key)) >= LOGIN_MAX_FAILS:
        raise HTTPException(429, "Đăng nhập sai quá nhiều lần, hãy thử lại sau 15 phút")
    u = db.query(User).filter_by(username=username).first()
    if not u or not u.is_active or not verify_password(body.password, u.password_hash):
        if len(_login_fails) > 10000:
            _login_fails.clear()
        _login_fails.setdefault(key, []).append(time.time())
        raise HTTPException(401, "Sai tên đăng nhập hoặc mật khẩu")
    _login_fails.pop(key, None)
    if u.role == "student":
        raise HTTPException(403, STUDENT_MSG)
    return _token(u)


@router.get("/me")
def me(u: User = Depends(current_user)):
    return user_info(u)


class ChangePasswordIn(BaseModel):
    old_password: str = Field(min_length=1, max_length=200)
    new_password: str = Field(min_length=8, max_length=200)


@router.post("/change-password")
def change_password(body: ChangePasswordIn, u: User = Depends(current_user), db: Session = Depends(get_db)):
    if not verify_password(body.old_password, u.password_hash):
        raise HTTPException(403, "Mật khẩu hiện tại không đúng")
    if body.new_password == body.old_password:
        raise HTTPException(422, "Mật khẩu mới phải khác mật khẩu hiện tại")
    u.password_hash = hash_password(body.new_password)
    db.commit()
    return {"ok": True}


_used_jti: dict[str, int] = {}


class SSOError(Exception):
    pass


def verify_moodle_ticket(token: str) -> dict:
    if len(settings.moodle_sso_secret) < 32:
        raise SSOError("Hệ thống chưa cấu hình MOODLE_SSO_SECRET")
    try:
        claims = jwt.decode(token, settings.moodle_sso_secret, algorithms=["HS256"], audience="clo-analytics",
                            options={"require": ["exp", "iat", "sub", "jti", "role"]}, leeway=30)
    except jwt.ExpiredSignatureError:
        raise SSOError("Vé đăng nhập đã hết hạn – hãy bấm lại nút trên Moodle")
    except jwt.PyJWTError:
        raise SSOError("Vé đăng nhập không hợp lệ")
    if settings.moodle_url and claims.get("iss", "").rstrip("/") != settings.moodle_url.rstrip("/"):
        raise SSOError("Vé đăng nhập không phải do Moodle đã cấu hình phát hành")
    now = int(time.time())
    for k in [k for k, exp in _used_jti.items() if exp < now - 60]:
        del _used_jti[k]
    if claims["jti"] in _used_jti:
        raise SSOError("Vé đăng nhập đã được sử dụng")
    _used_jti[claims["jti"]] = int(claims["exp"])
    if claims["role"] not in ("teacher", "admin"):
        raise SSOError(STUDENT_MSG)
    return claims


def sso_user(db: Session, claims: dict) -> User:
    username = claims["sub"]
    u = db.query(User).filter_by(moodle_username=username).first()
    if not u:
        u = db.query(User).filter_by(username=username, moodle_username=None).first()
    if u:
        if not u.is_active:
            raise SSOError("Tài khoản đã bị khóa")
        if u.role == "student":
            raise SSOError(STUDENT_MSG)
        if u.role == "department_head":
            raise SSOError("Tài khoản Trưởng bộ môn đăng nhập trực tiếp vào hệ thống.")
        if u.role == "admin" and claims["role"] != "admin":
            raise SSOError("Tài khoản quản trị chỉ đăng nhập được từ tài khoản quản trị Moodle")
        if u.lecturer and u.lecturer.moodle_identity_verified is not None:
            if (not u.lecturer.moodle_identity_verified or claims["role"] != "teacher"
                    or (claims.get("idnumber") or "").strip().casefold() != u.lecturer.lecturer_code.casefold()
                    or (claims.get("email") or "").strip().casefold() != (u.email or "").casefold()):
                raise SSOError("Định danh tài khoản giảng viên chưa được Moodle xác minh.")
        return u
    if db.query(User.id).filter_by(username=username).first():
        raise SSOError("Tên đăng nhập Moodle không khớp với tài khoản đã liên kết.")
    codes = [c for c in (claims.get("idnumber"), username) if c]
    lec = db.query(Lecturer).filter(Lecturer.lecturer_code.in_(codes), Lecturer.user_id.is_(None)).first()
    if not lec:
        raise SSOError(f"Tài khoản Moodle “{claims['sub']}” chưa được bộ môn khai báo là giảng viên trong hệ thống "
                       "(mã giảng viên phải trùng tên đăng nhập hoặc mã số trên Moodle)")
    email = (claims.get("email") or "").strip() or None
    if lec.contact_email and (claims["role"] != "teacher" or not email
            or email.casefold() != lec.contact_email.casefold()
            or (claims.get("idnumber") or "").strip().casefold() != lec.lecturer_code.casefold()
            or claims["sub"].casefold() != lec.lecturer_code.casefold()):
        raise SSOError("Tài khoản Moodle không khớp với hồ sơ giảng viên đã xác nhận.")
    if email and db.query(User).filter_by(email=email).first():
        email = None
    u = User(username=claims["sub"], password_hash=hash_password(os.urandom(24).hex()), full_name=lec.full_name,
             email=email, role="lecturer")
    db.add(u); db.flush()
    lec.user_id = u.id
    if lec.contact_email and email:
        lec.moodle_identity_verified = True
    db.commit(); db.refresh(u)
    return u


def _page(title: str, body: str, script: str = "") -> HTMLResponse:
    back = f'<a href="{html.escape(settings.moodle_url or "/")}">← Quay lại Moodle</a>' if settings.moodle_url else ""
    return HTMLResponse(f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{{font-family:Segoe UI,Roboto,Arial,sans-serif;background:#f4f6fb;display:grid;place-items:center;min-height:100vh;margin:0}}
.box{{background:#fff;border-radius:14px;padding:28px 32px;max-width:520px;box-shadow:0 10px 30px rgba(16,24,40,.08)}}
h1{{font-size:20px;color:#0b3d91;margin:0 0 10px}}p{{color:#475467;line-height:1.5}}a{{color:#0b3d91}}</style></head>
<body><div class="box"><h1>{html.escape(title)}</h1><p>{html.escape(body)}</p>{back}</div>{script}</body></html>""",
                        status_code=200 if script else 403)


@router.get("/moodle-sso", response_class=HTMLResponse, include_in_schema=True)
def moodle_sso(token: str, db: Session = Depends(get_db)):
    try:
        claims = verify_moodle_ticket(token)
        u = sso_user(db, claims)
    except SSOError as ex:
        return _page("Không thể đăng nhập từ Moodle", str(ex))
    t = _token(u)
    target = "/"
    if claims.get("courseid"):
        q = db.query(ClassSection).filter_by(moodle_course_id=int(claims["courseid"]))
        if u.role == "lecturer" and u.lecturer:
            q = q.filter_by(lecturer_id=u.lecturer.id)
        cs = q.first()
        if not cs:
            from ..services import moodle as _m
            code = db.execute(text(f"SELECT shortname, idnumber FROM {_m._t('course')} WHERE id=:c"), {"c": int(claims["courseid"])}).first() \
                if _m.moodle_available() else None
            if code:
                cand = db.query(ClassSection).filter(ClassSection.moodle_course_id.is_(None),
                                                     ClassSection.section_code.in_([x for x in code if x]))
                if u.role == "lecturer" and u.lecturer:
                    cand = cand.filter_by(lecturer_id=u.lecturer.id)
                cands = cand.all()
                if len(cands) == 1:
                    cs = cands[0]; cs.moodle_course_id = int(claims["courseid"]); db.commit()
        if cs:
            target = f"/sections/{cs.id}"
        else:
            target = f"/?moodle={int(claims['courseid'])}"
    js = lambda v: json.dumps(v).replace("</", "<\\/")
    script = ("<script>localStorage.setItem('tlcn_token'," + json.dumps(t["access_token"]) + ");"
              "localStorage.setItem('tlcn_user'," + js(json.dumps(t["user"], ensure_ascii=False)) + ");"
              "location.replace(" + js(target) + ");</script>")
    return _page("Đang chuyển tới hệ thống phân tích CĐR…", f"Xin chào {u.full_name}.", script)


@router.post("/moodle-ticket")
def moodle_ticket(next: str = Body("/", embed=True), u: User = Depends(current_user)):
    if u.role == "department_head":
        raise HTTPException(403, "Vai trò Trưởng bộ môn không được cấp phiên Moodle.")
    if u.lecturer and u.lecturer.moodle_identity_verified is False:
        raise HTTPException(409, "Tài khoản giảng viên đang chờ xác minh định danh Moodle.")
    base = (settings.moodle_url or "").rstrip("/")
    if not base:
        raise HTTPException(409, "Hệ thống chưa cấu hình địa chỉ Moodle")
    if len(settings.moodle_sso_secret) < 32:
        return {"url": base + next if next.startswith("/") and not next.startswith("//") else base, "sso": False}
    if not next.startswith("/") or next.startswith("//") or "\\" in next or len(next) > 300:
        next = "/"
    now = int(time.time())
    claims = {"iss": "clo-analytics", "aud": "moodle-clo", "sub": u.lms_username, "role": "admin" if u.role == "admin" else "teacher",
              "iat": now, "exp": now + 120, "jti": uuid.uuid4().hex}
    if u.lecturer and u.lecturer.moodle_identity_verified is True:
        claims.update(idnumber=u.lecturer.lecturer_code, email=u.email or "")
    tok = jwt.encode(claims, settings.moodle_sso_secret, algorithm="HS256")
    return {"url": f"{base}/local/clo/sso_in.php?token={quote(tok)}&next={quote(next, safe='')}", "sso": True}
