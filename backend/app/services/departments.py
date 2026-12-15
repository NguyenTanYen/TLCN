import re
import unicodedata

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Department

DEPARTMENTS = ("Công nghệ phần mềm", "Hệ thống thông tin", "Mạng và An ninh mạng", "Trí tuệ nhân tạo")


def _fold(s: str) -> str:
    s = unicodedata.normalize("NFD", (s or "").replace("đ", "d").replace("Đ", "D"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


_BY_KEY = {_fold(d): d for d in DEPARTMENTS}


def normalize(value: str | None) -> str | None:
    raw = (value or "").strip()
    if not raw:
        return None
    key = re.sub(r"^bo mon\s+", "", _fold(raw))
    if key in _BY_KEY:
        return _BY_KEY[key]
    raise ValueError(f"Bộ môn '{raw}' không hợp lệ – chọn một trong: " + ", ".join(DEPARTMENTS))


def resolve(db: Session, value: str | None) -> Department | None:
    raw = (value or "").strip()
    if not raw:
        return None
    match = db.scalar(select(Department).where(Department.name == raw))
    if match is None:
        name = normalize(raw)
        match = db.scalar(select(Department).where(Department.name == name))
    if match is None:
        raise ValueError(f"Bộ môn '{raw}' chưa có trong danh mục")
    return match
