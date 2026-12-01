"""Phát hiện học liệu trùng nội dung (khác với trùng từng byte đã chặn bằng mã SHA-1 khi đăng).

PDF xuất lại, nén lại hay bản "bannop" và bản đầy đủ của cùng một tệp có byte khác nhau nhưng chữ giống nhau. Mỗi học liệu
được rút thành tập "dấu vết" = băm của mọi cụm 5 từ liền nhau; hai học liệu trùng khi phần chung chiếm ≥ DUP_SHARE
của tập nhỏ hơn (độ chứa – bắt được cả trường hợp tệp này nằm trọn trong tệp kia). Tệp càng ít chữ càng dễ trùng giả,
nên dưới MIN_SHINGLES cụm thì không kết luận.
"""
from __future__ import annotations

import re
import threading
import zlib

from sqlalchemy.orm import Session

from ...models import MaterialPassage, SectionMaterial

N = 5
MIN_SHINGLES = 60
DUP_SHARE = 0.9

_WORD = re.compile(r"\w+", re.UNICODE)
_cache: dict[tuple, frozenset[int]] = {}
_lock = threading.Lock()


def shingles(texts: list[str]) -> frozenset[int]:
    words = [w for t in texts for w in _WORD.findall(t.lower())]
    return frozenset(zlib.crc32(" ".join(words[i:i + N]).encode()) for i in range(max(0, len(words) - N + 1)))


def overlap(a: frozenset[int], b: frozenset[int]) -> float | None:
    if min(len(a), len(b)) < MIN_SHINGLES:
        return None
    return len(a & b) / min(len(a), len(b))


def of_material(db: Session, m: SectionMaterial) -> frozenset[int]:
    key = (m.id, str(m.indexed_at))
    with _lock:
        if key in _cache:
            return _cache[key]
    rows = (db.query(MaterialPassage.title, MaterialPassage.body).filter_by(material_id=m.id)
            .order_by(MaterialPassage.page_id, MaterialPassage.seq).all())
    sh = shingles([f"{t} {b}" for t, b in rows])
    with _lock:
        for k in [k for k in _cache if k[0] == m.id]:
            del _cache[k]
        _cache[key] = sh
    return sh


def _ready(db: Session, cs_id: int) -> list[SectionMaterial]:
    return (db.query(SectionMaterial).filter_by(class_section_id=cs_id, status="ready")
            .order_by(SectionMaterial.id).all())


def find(db: Session, cs_id: int, sh: frozenset[int]) -> tuple[SectionMaterial, float] | None:
    """Học liệu đã có trong lớp mà `sh` (tệp sắp đăng) trùng nội dung nhất, nếu đủ ngưỡng."""
    best = None
    for m in _ready(db, cs_id):
        s = overlap(sh, of_material(db, m))
        if s is not None and s >= DUP_SHARE and (best is None or s > best[1]):
            best = (m, s)
    return best


def duplicates(db: Session, cs_id: int) -> dict[int, dict]:
    """{id học liệu: {"of": id, "title": …, "share": …}} – bản nạp sau bị coi là trùng bản nạp trước."""
    mats = _ready(db, cs_id)
    keep: list[SectionMaterial] = []
    out: dict[int, dict] = {}
    for m in mats:
        sh = of_material(db, m)
        hit = None
        for k in keep:
            s = overlap(sh, of_material(db, k))
            if s is not None and s >= DUP_SHARE and (hit is None or s > hit[1]):
                hit = (k, s)
        if hit:
            out[m.id] = {"of": hit[0].id, "title": hit[0].title, "share": round(hit[1], 3)}
        else:
            keep.append(m)
    return out
