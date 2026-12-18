import json
from pathlib import Path

from sqlalchemy import text

from .clo_sources import source_for


MIGRATION = "clo-pi-approved-2026-v2"
RECONCILIATION = f"{MIGRATION}-reconciled"
APPROVED_LINKS = Path(__file__).resolve().parents[1] / "data" / "clo_pi_approved_2026.json"


def _restore_dbms_clos(conn) -> None:
    document = source_for("DBMS330284")
    if not document:
        return
    insert = text("""
        INSERT INTO clos (course_id, clo_code, description, source_reference)
        SELECT id, :code, :description, :reference FROM courses WHERE course_code = 'DBMS330284'
        ON DUPLICATE KEY UPDATE clo_code = clos.clo_code
    """)
    for clo in document["clos"]:
        if clo["code"] in {"G2.1", "G4.1", "G4.2"}:
            pages = ", ".join(map(str, clo["pages"]))
            refs = ", ".join(clo["refs"])
            conn.execute(insert, {"code": clo["code"], "description": clo["text"],
                                  "reference": f'{document["file"]}, tr. {pages}. {refs}.'})


def seed_approved_links(conn) -> tuple[int, int]:
    claim = text("INSERT IGNORE INTO data_migrations (name) VALUES (:name)")
    if not conn.execute(claim, {"name": RECONCILIATION}).rowcount:
        return 0, 0

    _restore_dbms_clos(conn)
    programs = json.loads(APPROVED_LINKS.read_text(encoding="utf-8"))
    lookup = text("""
        SELECT k.id AS clo_id, pi.id AS pi_id, pl.id AS plo_id, m.level, m.source_reference
        FROM programs p JOIN program_courses pc ON pc.program_id = p.id
        JOIN courses co ON co.id = pc.course_id AND co.course_code = :course
        JOIN clos k ON k.course_id = co.id AND k.clo_code = :clo
        JOIN plos pl ON pl.program_id = p.id
        JOIN performance_indicators pi ON pi.plo_id = pl.id AND pi.pi_code = :pi
        JOIN pi_courses assigned ON assigned.course_id = co.id AND assigned.pi_id = pi.id
        LEFT JOIN clo_pi_mapping m ON m.clo_id = k.id AND m.pi_id = pi.id
        WHERE p.code = :program
    """)
    save_link = text("""
        INSERT INTO clo_pi_mapping (clo_id, pi_id, level, source_reference)
        VALUES (:clo_id, :pi_id, :level, :reference)
        ON DUPLICATE KEY UPDATE level = :level, source_reference = :reference
    """)
    parent_level = text("""
        SELECT ELT(MAX(FIELD(m.level, 'I', 'R', 'M')), 'I', 'R', 'M')
        FROM clo_pi_mapping m JOIN performance_indicators pi ON pi.id = m.pi_id
        WHERE m.clo_id = :clo_id AND pi.plo_id = :plo_id
    """)
    save_parent = text("""
        INSERT INTO clo_plo_mapping (clo_id, plo_id, level)
        VALUES (:clo_id, :plo_id, :level)
        ON DUPLICATE KEY UPDATE level = :level
    """)
    changed = missing = 0
    parents = set()
    for program, rows in programs.items():
        for course, pi, clo, level, reference in rows:
            row = conn.execute(lookup, {"program": program, "course": course, "pi": pi, "clo": clo}).one_or_none()
            if row is None:
                missing += 1
                continue
            if (row.level, row.source_reference) != (level, reference):
                conn.execute(save_link, {"clo_id": row.clo_id, "pi_id": row.pi_id, "level": level, "reference": reference})
                changed += 1
            parents.add((row.clo_id, row.plo_id))

    for clo_id, plo_id in sorted(parents):
        keys = {"clo_id": clo_id, "plo_id": plo_id}
        conn.execute(save_parent, {**keys, "level": conn.execute(parent_level, keys).scalar_one()})

    if missing:
        conn.execute(text("DELETE FROM data_migrations WHERE name IN (:v2, :reconciliation)"),
                     {"v2": MIGRATION, "reconciliation": RECONCILIATION})
    else:
        conn.execute(claim, {"name": MIGRATION})
    return changed, missing
