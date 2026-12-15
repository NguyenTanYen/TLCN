import json
from pathlib import Path

from sqlalchemy import text


MIGRATION = "clo-pi-approved-2026-v2"


def seed_approved_links(conn) -> tuple[int, int]:
    claimed = conn.execute(text("INSERT IGNORE INTO data_migrations (name) VALUES (:name)"), {"name": MIGRATION})
    if not claimed.rowcount:
        return 0, 0

    source = Path(__file__).resolve().parents[1] / "data" / "clo_pi_approved_2026.json"
    programs = json.loads(source.read_text(encoding="utf-8"))
    lookup = text("""
        SELECT k.id AS clo_id, pi.id AS pi_id, pl.id AS plo_id
        FROM programs p JOIN program_courses pc ON pc.program_id = p.id
        JOIN courses co ON co.id = pc.course_id AND co.course_code = :course
        JOIN clos k ON k.course_id = co.id AND k.clo_code = :clo
        JOIN plos pl ON pl.program_id = p.id
        JOIN performance_indicators pi ON pi.plo_id = pl.id AND pi.pi_code = :pi
        JOIN pi_courses assigned ON assigned.course_id = co.id AND assigned.pi_id = pi.id
        WHERE p.code = :program
    """)
    insert_link = text("""
        INSERT IGNORE INTO clo_pi_mapping (clo_id, pi_id, level, source_reference)
        VALUES (:clo_id, :pi_id, :level, :reference)
    """)
    raise_parent = text("""
        INSERT INTO clo_plo_mapping (clo_id, plo_id, level)
        VALUES (:clo_id, :plo_id, :level)
        ON DUPLICATE KEY UPDATE level = IF(
            FIELD(:level, 'I', 'R', 'M') > FIELD(level, 'I', 'R', 'M'), :level, level
        )
    """)
    added = missing = 0
    for program, rows in programs.items():
        for course, pi, clo, level, reference in rows:
            keys = conn.execute(lookup, {"program": program, "course": course, "pi": pi, "clo": clo}).mappings().one_or_none()
            if keys is None:
                missing += 1
                continue
            values = {**keys, "level": level, "reference": reference}
            if conn.execute(insert_link, values).rowcount:
                added += 1
                conn.execute(raise_parent, values)
    if missing:
        conn.execute(text("DELETE FROM data_migrations WHERE name = :name"), {"name": MIGRATION})
    return added, missing
