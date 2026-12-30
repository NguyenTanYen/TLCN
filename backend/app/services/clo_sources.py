"""CLO definitions from the supplied outlines and review-only PI suggestions."""
from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

from sqlalchemy import text

SOURCE = Path(__file__).resolve().parents[1] / "data" / "clo_sources_2026.json"
REVIEW = SOURCE.with_name("clo_pi_review_2026.json")
LEGACY = Path(__file__).resolve().parents[3] / "database" / "08_clo_tu_de_cuong.sql"


@lru_cache(maxsize=1)
def sources() -> dict:
    return json.loads(SOURCE.read_text(encoding="utf-8"))["courses"]


def source_for(course_code: str) -> dict | None:
    documents = sources().get(course_code.strip().upper(), [])
    return documents[0] if len(documents) == 1 else None


@lru_cache(maxsize=1)
def _review_index() -> tuple[dict, dict]:
    data = json.loads(REVIEW.read_text(encoding="utf-8"))
    return ({(row["program"], row["course"], row["pi"]): row for row in data["rows"]},
            data["reference_outlines"])


def reference_outline(course_code: str) -> dict | None:
    return _review_index()[1].get(course_code)


def normalized(value: str) -> str:
    return " ".join(re.findall(r"[^\W_]+", "".join(
        char for char in unicodedata.normalize("NFD", value.casefold().replace("đ", "d"))
        if not unicodedata.combining(char)
    )))


def _legacy_rows() -> dict:
    first_statement = LEGACY.read_text(encoding="utf-8").split("INSERT IGNORE INTO clo_pi_mapping", 1)[0]
    return {(course, clo): description.replace("''", "'") for course, clo, description in re.findall(
        r"SELECT '([^']+)' AS cc, '([^']+)' AS code, '((?:''|[^'])*)' AS d", first_statement
    )}


def seed_clos(conn) -> tuple[int, int]:
    """Complete untouched source imports without overwriting an edited syllabus."""
    marker = "clo-sources-2026-v1"
    if not conn.execute(text("INSERT IGNORE INTO data_migrations (name) VALUES (:name)"), {"name": marker}).rowcount:
        return 0, 0
    legacy = _legacy_rows()
    courses = conn.execute(text("""
        SELECT DISTINCT c.id, c.course_code FROM courses c
        JOIN program_courses pc ON pc.course_id=c.id JOIN programs p ON p.id=pc.program_id
        WHERE p.code IN ('CNTT-2026','CNTT-VN-2026','KTDL-2026','ATTT-2026')
    """)).all()
    created = corrected = 0
    for course_id, code in courses:
        source = source_for(code)
        if not source or not source["clos"]:
            continue
        existing = {r.clo_code: r for r in conn.execute(text(
            "SELECT id, clo_code, description FROM clos WHERE course_id=:c"), {"c": course_id})}
        source_codes = {row["code"]: row for row in source["clos"]}
        safe_to_complete = all(
            clo_code in source_codes and (
                old.description == legacy.get((code, clo_code))
                or normalized(old.description) == normalized(source_codes[clo_code]["text"])
            )
            for clo_code, old in existing.items()
        )
        missing = [row for row in source["clos"] if row["code"] not in existing]
        if safe_to_complete and missing:
            conn.execute(text("INSERT INTO clos(course_id, clo_code, description) VALUES (:course, :code, :text)"),
                         [{"course": course_id, "code": row["code"], "text": row["text"]} for row in missing])
            created += len(missing)
        for row in source["clos"]:
            old = existing.get(row["code"])
            if not old or old.description != legacy.get((code, row["code"])):
                continue
            before, after = normalized(old.description), normalized(row["text"])
            if len(before) >= 30 and after.startswith(before + " "):
                conn.execute(text("UPDATE clos SET description=:new WHERE id=:id AND description=:old"),
                             {"id": old.id, "old": old.description, "new": row["text"]})
                corrected += 1
    return created, corrected


_STOPWORDS = set("va cua cho cua duoc the trong den voi mot cac nhung khi de ve hoc sinh co tu su tinh dung".split())


def _signals(source_row: dict, pi: dict) -> tuple[int, str]:
    references = [ref.replace(" ", "").upper() for ref in source_row["refs"]]
    if pi["pi_code"] in references:
        return 10, "Trùng mã PI trên đề cương; cần đối chiếu phiên bản CTĐT."
    target = normalized(pi["description"])
    for elo, pattern in (
        ("ELO2", r"toan hoc|thuat toan|khoa hoc co ban"),
        ("ELO9", r"lam viec nhom|trong mot nhom|thanh vien.*nhom"),
        ("ELO10", r"thuyet trinh|giao tiep|trinh bay|viet bao cao"),
        ("ELO11", r"tieng anh"),
    ):
        if any(re.match(elo + r"(?:\(|$)", ref) for ref in references) and re.search(pattern, target):
            return 6, f"{elo} trong đề cương có chủ đề tương ứng với mô tả PI."
    tokens = set(normalized(source_row["text"]).split()) - _STOPWORDS
    shared = (set(target.split()) - _STOPWORDS) & tokens
    if len(shared) >= 4:
        return min(5, len(shared) - 3), "Mô tả CLO và PI có thuật ngữ chung; cần duyệt nội dung."
    return 0, ""


def attach_evidence(course_code: str, programs: list[dict], clos: list[dict]) -> dict | None:
    document = source_for(course_code)
    if document is None:
        return None
    existing = {row["clo_code"]: row for row in clos}
    rows = []
    for row in document["clos"]:
        clo = existing.get(row["code"])
        aligned = bool(clo and normalized(row["text"]) == normalized(clo["description"]))
        rows.append({**row, "clo_id": clo["id"] if aligned else None,
                     "state": "matched" if aligned else "different" if clo else "missing"})
    source_rows = {r["code"]: r for r in rows}
    reviews, _ = _review_index()
    for program in programs:
        for pi in program["pis"]:
            review = reviews.get((program.get("code"), course_code, pi["pi_code"]))
            if review and normalized(pi["description"]) == normalized(review["pi_description"]):
                verified = []
                for witness in review["clo"]:
                    current = source_rows.get(witness["code"])
                    if current and current["text"] == witness["text"] and current["pages"] == witness["pages"]:
                        verified.append(current)
                if len(verified) == len(review["clo"]):
                    pi["reviewed_evidence"] = {"reason": review["cause"], "clos": verified, "file": document["file"]}
            ranked = []
            for row in rows:
                score, reason = _signals(row, pi)
                if score and row["clo_id"]:
                    ranked.append((score, {**row, "reason": reason}))
            pi["suggested_clos"] = [row for _, row in sorted(ranked, key=lambda item: (-item[0], item[1]["code"]))[:4]]
    return {**document, "clos": rows}
