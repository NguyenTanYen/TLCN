from __future__ import annotations

import re
import unicodedata
from collections import defaultdict

from sqlalchemy.orm import Session

from ...models import CLO, Question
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


def level(share: float | None) -> str | None:
    if share is None:
        return None
    return "ok" if share >= OK_SHARE else "low" if share >= OFF_SHARE else "off"
