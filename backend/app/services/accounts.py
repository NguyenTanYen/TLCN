import re
import secrets
import string

from sqlalchemy import bindparam, text
from sqlalchemy.orm import Session

from ..models import DepartmentHead, Lecturer, User
from ..security import hash_password

ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789"
USERNAME_OK = re.compile(r"^[a-z0-9][a-z0-9._-]{1,48}$")
EMAIL_OK = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
DRY_HASH = "!dry-run"


class AccountError(ValueError):
    pass


def new_password() -> str:
    while True:
        pw = "".join(secrets.choice(ALPHABET) for _ in range(10))
        if any(c.islower() for c in pw) and any(c.isupper() for c in pw) and any(c.isdigit() for c in pw):
            return pw + "@1"


def username_for(code: str) -> str:
    u = re.sub(r"[^a-z0-9._-]+", "", (code or "").strip().lower())
    if not USERNAME_OK.match(u):
        raise AccountError(f"Mã GV '{code}' không dùng được làm tên đăng nhập (chỉ gồm chữ, số, dấu . _ -, từ 2 ký tự)")
    return u


def new_department_head(db: Session, department_id: int, username: str, full_name: str,
                        *, active: bool = True, dry: bool = False) -> tuple[User, str | None]:
    if not USERNAME_OK.fullmatch(username) or not 2 <= len(full_name) <= 100:
        raise AccountError("Kiểm tra tên đăng nhập và họ tên Trưởng bộ môn")
    if db.query(User.id).filter_by(username=username).first():
        raise AccountError("Tên đăng nhập đã tồn tại")
    password = None if dry else new_password()
    user = User(username=username, full_name=full_name, role="department_head", is_active=active,
                password_hash=hash_password(password) if password else DRY_HASH)
    db.add(user)
    db.flush()
    db.add(DepartmentHead(user_id=user.id, department_id=department_id))
    return user, password


def clean_email(email: str | None) -> str | None:
    e = (email or "").strip()
    if not e:
        return None
    if len(e) > 150 or not EMAIL_OK.match(e):
        raise AccountError(f"Email '{e}' không hợp lệ")
    return e


def set_email(db: Session, u: User, email: str | None) -> bool:
    email = clean_email(email)
    if not email or (u.email or "").lower() == email.lower():
        return False
    other = db.query(User).filter(User.email == email, User.id != u.id).first()
    if other:
        raise AccountError(f"Email '{email}' đã được dùng bởi tài khoản '{other.username}'")
    u.email = email
    return True


def ensure_account(db: Session, lec: Lecturer, email: str | None = None, dry: bool = False, *, allow_link: bool = True) -> tuple[User, str | None, str]:
    email = clean_email(email)
    if lec.user_id:
        u = db.get(User, lec.user_id)
        if u:
            if email and not u.email:
                set_email(db, u, email)
            return u, None, "đã có"
    name = username_for(lec.lecturer_code)
    u = db.query(User).filter_by(username=name).first()
    if u:
        if not allow_link:
            raise AccountError("Tên đăng nhập đã tồn tại. Nhờ quản lý kiểm tra định danh trước khi liên kết.")
        if u.role != "lecturer":
            raise AccountError(f"Tên đăng nhập '{name}' đang thuộc tài khoản không phải giảng viên")
        if u.moodle_username and u.moodle_username != name:
            raise AccountError(f"Tên đăng nhập '{name}' đã được dùng bởi tài khoản khác")
        owner = db.query(Lecturer).filter(Lecturer.user_id == u.id, Lecturer.id != lec.id).first()
        if owner:
            raise AccountError(f"Tên đăng nhập '{name}' đã gắn với giảng viên {owner.lecturer_code}")
        lec.user_id = u.id
        if email and not u.email:
            set_email(db, u, email)
        db.flush()
        return u, None, "liên kết"
    if email and db.query(User).filter(User.email == email).first():
        raise AccountError(f"Email '{email}' đã được dùng bởi tài khoản khác")
    if db.query(User.id).filter_by(moodle_username=name).first():
        raise AccountError(f"Tên đăng nhập '{name}' đang được dùng trên Moodle")
    pw = new_password()
    u = User(username=name, password_hash=DRY_HASH if dry else hash_password(pw), full_name=lec.full_name, email=email, role="lecturer")
    db.add(u)
    db.flush()
    lec.user_id = u.id
    db.flush()
    return u, pw, "tạo"


def program_map(db: Session) -> dict[str, int]:
    return {r[0].upper(): r[1] for r in db.execute(text("SELECT code, id FROM programs"))}


def program_ids_valid(db: Session, ids: list[int]) -> list[int]:
    ids = sorted(set(int(i) for i in ids))
    if ids:
        have = {r[0] for r in db.execute(text("SELECT id FROM programs WHERE id IN :ids").bindparams(bindparam("ids", expanding=True)), {"ids": ids})}
        missing = [i for i in ids if i not in have]
        if missing:
            raise AccountError(f"Chương trình đào tạo không tồn tại: {missing}")
    return ids


def set_programs(db: Session, lec: Lecturer, ids: list[int]) -> bool:
    ids = program_ids_valid(db, ids)
    cur = {r[0] for r in db.execute(text("SELECT program_id FROM lecturer_programs WHERE lecturer_id=:l"), {"l": lec.id})}
    if cur == set(ids):
        return False
    db.execute(text("DELETE FROM lecturer_programs WHERE lecturer_id=:l"), {"l": lec.id})
    for i in ids:
        db.execute(text("INSERT INTO lecturer_programs (lecturer_id, program_id) VALUES (:l, :p)"), {"l": lec.id, "p": i})
    return True


def add_programs(db: Session, lec: Lecturer, ids: list[int]) -> list[int]:
    cur = {r[0] for r in db.execute(text("SELECT program_id FROM lecturer_programs WHERE lecturer_id=:l"), {"l": lec.id})}
    new = [i for i in ids if i not in cur]
    for i in new:
        db.execute(text("INSERT INTO lecturer_programs (lecturer_id, program_id) VALUES (:l, :p)"), {"l": lec.id, "p": i})
    return new
