from __future__ import annotations

import hashlib
import re
import threading
import unicodedata
from collections import defaultdict

from sqlalchemy.orm import Session

from ...models import CLO, ClassSection, Course, MaterialPassage, Question, SectionMaterial
from .search import tokens

MIN_FINGERPRINT = 20
MIN_DOCS = 100
MAX_DF = 0.15
PAGE_HITS = 4
OK_SHARE = 0.5
OFF_SHARE = 0.3
BOILER_SHARE = 0.8
BOILER_MIN_PAGES = 8
MAX_PAGES = 400
# Narrow concepts from the DAWH430784 syllabus (G1–G4) and its bilingual glossary.
# Keep the check course-specific until other courses have a validated glossary.
_SYLLABUS_ANCHORS = {
    "DAWH430784": (
        "kho dữ liệu", "data warehouse", "data warehousing", "data mart",
        "mô hình chiều", "mô hình đa chiều", "mô hình hóa nhiều chiều", "dimensional modeling",
        "dimensional modelling", "dimensional model", "multidimensional model", "dimension table",
        "fact table", "star schema", "snowflake schema", "slowly changing dimension",
        "etl", "extract transform load", "trích xuất biến đổi nạp", "data staging", "staging area",
        "olap", "mdx", "online analytical processing", "data cube", "khối dữ liệu",
        "grouping sets", "materialized view",
    ),
}
GENERIC = frozenset(
    "where while after allow system master output instead public simple default return check model error message "
    "point manager import export function process result value values number list type data user users name names "
    "time order group join using other same first second their there which would could should about between within "
    "without".split())

_cache: dict[tuple, tuple[float | None, bool | None]] = {}
_lock = threading.Lock()


def specific(t: str) -> bool:
    parts = t.split("_")
    return (all(w.isascii() and w.isalpha() and w.islower() and len(w) >= 3 for w in parts) and len(t) >= 5
            and not all(w in GENERIC for w in parts))


def fingerprint(db: Session, course_id: int) -> frozenset[str]:
    docs = [c.description for c in db.query(CLO).filter_by(course_id=course_id)]
    for q in db.query(Question).filter_by(course_id=course_id, is_cancelled=False):
        docs.append(q.content + "\n" + "\n".join(o.content for o in q.options))
    if len(docs) < MIN_DOCS:
        return frozenset()
    df: dict[str, int] = defaultdict(int)
    for d in docs:
        for t in set(tokens(d)):
            df[t] += 1
    return frozenset(t for t, c in df.items() if specific(t) and c / len(docs) <= MAX_DF)


def strip_boilerplate(pages: list[set[str]]) -> list[set[str]]:
    n = len(pages)
    if n < BOILER_MIN_PAGES:
        return pages
    seen: dict[str, int] = defaultdict(int)
    for p in pages:
        for t in p:
            seen[t] += 1
    bad = {t for t, c in seen.items() if c / n > BOILER_SHARE}
    return [p - bad for p in pages] if bad else pages


def share_of(pages: list[set[str]], terms: frozenset[str]) -> float | None:
    sample = strip_boilerplate(pages[:MAX_PAGES])
    return sum(len(p & terms) >= PAGE_HITS for p in sample) / len(sample) if sample else None


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFD", text.casefold()).replace("đ", "d")
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(re.findall(r"[^\W_]+", text))


_ANCHOR_PATTERNS = {
    code: re.compile(r"\b(?:" + "|".join(re.escape(_normalize(anchor)) for anchor in anchors) + r")\b")
    for code, anchors in _SYLLABUS_ANCHORS.items()
}


def syllabus_hit(course_code: str, pages: list[str]) -> bool | None:
    pattern = _ANCHOR_PATTERNS.get((course_code or "").strip().upper())
    if pattern is None or not pages:
        return None
    return any(pattern.search(_normalize(page)) for page in pages[:MAX_PAGES])


def _page_evidence(db: Session, material_id: int, terms: frozenset[str], course_code: str) -> tuple[float | None, bool | None]:
    rows = (db.query(MaterialPassage.page_id, MaterialPassage.title, MaterialPassage.body)
            .filter_by(material_id=material_id).order_by(MaterialPassage.page_id, MaterialPassage.seq))
    pages: dict[int, set[str]] = defaultdict(set)
    bodies: dict[int, list[str]] = defaultdict(list)
    for pid, title, body in rows:
        if pid not in pages and len(pages) == MAX_PAGES:
            break
        pages[pid].update(tokens(f"{title} {body}"))
        if body and body.strip():
            bodies[pid].append(body)
    return share_of(list(pages.values()), terms), syllabus_hit(course_code, [" ".join(parts) for parts in bodies.values()])


def level(share: float | None) -> str | None:
    if share is None:
        return None
    return "ok" if share >= OK_SHARE else "low" if share >= OFF_SHARE else "off"


def assess(db: Session, cs_id: int) -> dict[int, dict]:
    course_id, course_code, terms = _terms(db, cs_id)
    mats = (db.query(SectionMaterial.id, SectionMaterial.indexed_at, SectionMaterial.relevance_ok)
            .filter_by(class_section_id=cs_id, status="ready").all())
    if not course_id or not mats:
        return {}
    if not terms:
        return {}
    digest = hashlib.sha1("\n".join(sorted(terms)).encode()).hexdigest()
    out: dict[int, dict] = {}
    for mid, at, accepted in mats:
        key = (mid, str(at), course_code, digest)
        with _lock:
            evidence = _cache.get(key)
        if evidence is None:
            evidence = _page_evidence(db, mid, terms, course_code)
            with _lock:
                _cache[key] = evidence
        share, hit = evidence
        lv = _level(share, hit)
        if lv:
            out[mid] = {"share": round(share, 3), "level": "ok" if accepted else lv, "accepted": bool(accepted)}
            if hit is not None:
                out[mid]["syllabus_hit"] = hit
    return out


def off_topic_ids(db: Session, cs_id: int) -> set[int]:
    return {mid for mid, r in assess(db, cs_id).items() if r["level"] == "off"}


def _level(share: float | None, hit: bool | None) -> str | None:
    return "off" if share is not None and hit is False else level(share)


def _reason(code: str, share: float | None, hit: bool | None, hint: str) -> str | None:
    if _level(share, hit) != "off":
        return None
    if hit is False:
        return f"Tài liệu có vẻ không thuộc môn {code}: chưa thấy thuật ngữ đặc trưng trong nội dung. {hint}"
    return (f"Tài liệu có vẻ không thuộc môn {code}: chỉ {share:.0%} số trang chứa nội dung liên quan đến CLO và "
            f"ngân hàng câu hỏi của môn. {hint}")


def _terms(db: Session, cs_id: int) -> tuple[int | None, str, frozenset[str]]:
    course = (db.query(Course.id, Course.course_code).join(ClassSection, ClassSection.course_id == Course.id)
              .filter(ClassSection.id == cs_id).one_or_none())
    if course is None:
        return None, "", frozenset()
    terms = fingerprint(db, course.id)
    return course.id, course.course_code, (terms if len(terms) >= MIN_FINGERPRINT else frozenset())


def verdict(db: Session, m: SectionMaterial) -> str | None:
    if m.relevance_ok:
        return None
    _, code, terms = _terms(db, m.class_section_id)
    if not terms:
        return None
    share, hit = _page_evidence(db, m.id, terms, code)
    return _reason(code, share, hit,
                   'Hãy kiểm tra lại tệp; nếu đúng là tài liệu của môn, bấm "Vẫn dùng".')


def check_upload(db: Session, cs_id: int, pages: list[str], *, body_pages: list[str] | None = None) -> str | None:
    _, code, terms = _terms(db, cs_id)
    if not terms:
        return None
    share = share_of([set(tokens(t)) for t in pages[:MAX_PAGES]], terms)
    hit = syllabus_hit(code, pages if body_pages is None else body_pages)
    return _reason(code, share, hit,
                   "Hãy kiểm tra lại đã chọn đúng tệp của môn này chưa.")
