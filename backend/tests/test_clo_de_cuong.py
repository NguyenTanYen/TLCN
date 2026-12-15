from sqlalchemy import text

from app.database import engine


import pytest


@pytest.fixture(scope="module", autouse=True)
def _loaded():
    from app import migrate
    migrate.upgrade_schema()


def _q(sql, **p):
    with engine.begin() as c:
        return c.execute(text(sql), p).fetchall()


def test_clos_loaded_from_syllabi():
    n_courses = _q("SELECT COUNT(DISTINCT course_id) FROM clos k JOIN courses c ON c.id = k.course_id WHERE c.course_code NOT LIKE 'TST%'")[0][0]
    assert n_courses >= 40
    rows = _q("SELECT k.clo_code, k.description FROM clos k JOIN courses c ON c.id = k.course_id WHERE c.course_code = 'SOEN330679' ORDER BY k.clo_code")
    codes = [r[0] for r in rows]
    assert {"G1.1", "G2.2", "G3.1", "G3.2"} <= set(codes)
    assert all(len(r[1]) >= 12 for r in rows)


def test_clo_pi_mapping_stays_inside_program_matrix():
    bad = _q("""SELECT COUNT(*) FROM clo_pi_mapping m JOIN clos k ON k.id = m.clo_id JOIN courses c ON c.id = k.course_id
                JOIN performance_indicators pi ON pi.id = m.pi_id JOIN plos pl ON pl.id = pi.plo_id
                WHERE c.course_code NOT LIKE 'TST%' AND k.clo_code LIKE 'G%'
                  AND NOT EXISTS (SELECT 1 FROM pi_courses x WHERE x.course_id = c.id AND x.pi_id = pi.id)
                  AND c.course_code NOT IN ('DBMS330284', 'DAWH430784')""")[0][0]
    assert bad == 0


def test_teamwork_and_communication_clos_map_to_soft_plos():
    rows = _q("""SELECT k.clo_code, pl.plo_code FROM clo_pi_mapping m JOIN clos k ON k.id = m.clo_id JOIN courses c ON c.id = k.course_id
                 JOIN performance_indicators pi ON pi.id = m.pi_id JOIN plos pl ON pl.id = pi.plo_id JOIN programs p ON p.id = pl.program_id
                 WHERE c.course_code = 'SOEN330679' AND p.code = 'CNTT-2026'""")
    got = {r[0]: r[1] for r in rows}
    assert got["G3.1"] == "PLO4"
    assert got["G3.2"] == "PLO5"
    assert got["G2.2"] in ("PLO1", "PLO6", "PLO7")


def test_clo_plo_mapping_derived_from_pi_mapping():
    miss = _q("""SELECT COUNT(*) FROM clo_pi_mapping m JOIN performance_indicators pi ON pi.id = m.pi_id JOIN clos k ON k.id = m.clo_id
                 JOIN courses c ON c.id = k.course_id
                 WHERE c.course_code = 'SOEN330679'
                   AND NOT EXISTS (SELECT 1 FROM clo_plo_mapping x WHERE x.clo_id = m.clo_id AND x.plo_id = pi.plo_id)""")[0][0]
    assert miss == 0


def test_upgrade_does_not_reload_clos():
    from app import migrate
    before = _q("SELECT COUNT(*) FROM clos")[0][0]
    assert not any(x.startswith("đối chiếu đề cương:") for x in migrate.upgrade_schema())
    assert before > 300
    assert _q("SELECT COUNT(*) FROM clos")[0][0] == before


def test_approved_links_retry_when_assignment_is_restored():
    from app.services.clo_pi_approved import MIGRATION, seed_approved_links
    from app.services.clo_sources import source_for

    with engine.connect() as conn:
        transaction = conn.begin()
        try:
            course = conn.execute(text("SELECT id FROM courses WHERE course_code='DBMS330284'")).scalar_one()
            for clo in source_for("DBMS330284")["clos"]:
                if clo["code"] in {"G2.1", "G4.1", "G4.2"}:
                    conn.execute(text("INSERT IGNORE INTO clos (course_id, clo_code, description) VALUES (:course,:code,:description)"),
                                 {"course": course, "code": clo["code"], "description": clo["text"]})
            conn.execute(text("DELETE FROM data_migrations WHERE name=:name"), {"name": MIGRATION})
            assert seed_approved_links(conn)[1] == 0
            pid, cid, kid, level = conn.execute(text("""
                SELECT pi.id, c.id, k.id, x.level
                FROM pi_courses x JOIN courses c ON c.id=x.course_id
                JOIN clos k ON k.course_id=c.id AND k.clo_code='G4.1'
                JOIN performance_indicators pi ON pi.id=x.pi_id AND pi.pi_code='PI3.1'
                JOIN plos pl ON pl.id=pi.plo_id JOIN programs p ON p.id=pl.program_id
                WHERE c.course_code='NSEC430880' AND p.code='ATTT-2026'
            """)).one()
            excluded = {"pi": pid, "course": cid, "clo": kid, "level": level}
            conn.execute(text("INSERT IGNORE INTO data_migrations (name) VALUES ('clo-pi-approved-2026-v1')"))
            conn.execute(text("DELETE FROM data_migrations WHERE name=:name"), {"name": MIGRATION})
            conn.execute(text("DELETE FROM clo_pi_mapping WHERE pi_id=:pi AND clo_id=:clo"), excluded)
            conn.execute(text("DELETE FROM pi_courses WHERE pi_id=:pi AND course_id=:course"), excluded)
            assert seed_approved_links(conn) == (0, 1)
            assert not conn.execute(text("SELECT 1 FROM data_migrations WHERE name=:name"), {"name": MIGRATION}).scalar()
            conn.execute(text("INSERT INTO pi_courses (pi_id,course_id,level) VALUES (:pi,:course,:level)"), excluded)
            assert seed_approved_links(conn) == (1, 0)
            assert conn.execute(text("SELECT level FROM clo_pi_mapping WHERE pi_id=:pi AND clo_id=:clo"), excluded).scalar_one() == "M"
            assert seed_approved_links(conn) == (0, 0)
        finally:
            transaction.rollback()


def test_clo_source_preserves_the_table_and_page_continuation():
    from app.services.clo_sources import source_for
    source = source_for("DBSY230184")
    assert len(source["clos"]) == 8
    first = source["clos"][0]
    assert first["code"] == "G1.1" and first["pages"] == [1, 2]
    assert "siêu khóa, khóa chính" in first["text"]
    assert first["refs"] == ["ELO2(1.2)"]
    assert source_for("LEBU202979")["clos"] == []
    assert source_for("ARIN330585") is None


def test_approved_clo_pi_links_are_available_only_in_their_program(client, admin):
    cid = _q("SELECT id FROM courses WHERE course_code='NSEC430880'")[0][0]
    course = client.get(f"/api/courses/{cid}/syllabus", headers=admin).json()
    pi = next(i for p in course["programs"] if p["code"] == "ATTT-2026"
              for i in p["pis"] if i["pi_code"] == "PI3.1")
    evidence = pi["reviewed_evidence"]
    assert [r["code"] for r in evidence["clos"]] == ["G4.1"]
    assert evidence["clos"][0]["pages"] == [2]
    assert pi["covered"] is True
    assert _q("""SELECT m.level, m.source_reference FROM clo_pi_mapping m
                 JOIN clos k ON k.id=m.clo_id WHERE k.course_id=:c AND k.clo_code='G4.1' AND m.pi_id=:p""",
              c=cid, p=pi["id"])[0][0] == "M"
    assert all("reviewed_evidence" not in i for p in course["programs"] if p["code"] != "ATTT-2026"
               for i in p["pis"] if i["pi_code"] == "PI3.1")
    arin = _q("SELECT id FROM courses WHERE course_code='ARIN330585'")[0][0]
    reference = client.get(f"/api/courses/{arin}/syllabus", headers=admin).json()
    assert reference["clo_reference_outline"]["url"].endswith("6-DeCuong_TTNT_2014.pdf#page=2")
    assert reference["clo_source"] is None


def test_syllabus_keeps_pdf_suggestions_separate_and_requires_admin_to_link(client, admin, gv):
    cid = _q("SELECT id FROM courses WHERE course_code='CAAL230180'")[0][0]
    url = f"/api/courses/{cid}/syllabus"
    course = client.get(url, headers=admin).json()
    source = course["clo_source"]
    assert source["file"].startswith("CAAL230180") and len(source["clos"]) == 12
    for program in course["programs"]:
        for pi in program["pis"]:
            assert pi["covered"] is bool(pi["clos"])
    pi = next(pi for p in course["programs"] if p["code"] == "CNTT-2026"
              for pi in p["pis"] if pi["pi_code"] == "PI1.2")
    assert pi["suggested_clos"]
    mapped = {m["clo_id"] for m in pi["clos"]}
    clo_id = next(c["id"] for c in course["clos"] if c["id"] not in mapped)
    invalid_pi = _q("""SELECT id FROM performance_indicators WHERE NOT EXISTS (
                       SELECT 1 FROM pi_courses WHERE course_id=:c AND pi_id=performance_indicators.id) LIMIT 1""", c=cid)[0][0]
    payload = {"clo_id": clo_id, "pi_id": pi["id"], "level": "R"}
    assert client.post(url + "/pi-links", headers=gv, json=payload).status_code == 403
    assert client.post(url + "/pi-links", headers=admin, json={**payload, "pi_id": invalid_pi}).status_code == 422
    saved = client.post(url + "/pi-links", headers=admin, json=payload)
    assert saved.status_code == 200 and saved.json()["added"]
    assert not client.post(url + "/pi-links", headers=admin, json=payload).json()["added"]
    assert _q("""SELECT 1 FROM clo_plo_mapping m JOIN performance_indicators i ON i.plo_id=m.plo_id
                WHERE m.clo_id=:c AND i.id=:p""", c=clo_id, p=pi["id"])

def test_program_outcomes_workbook_import_is_scoped_atomic_and_replayable(client, admin, gv):
    from io import BytesIO

    from openpyxl import load_workbook

    pid = _q("SELECT id FROM programs WHERE code='CNTT-2026'")[0][0]
    other = _q("SELECT id FROM programs WHERE code='KTDL-2026'")[0][0]
    url = f"/api/programs/{pid}/outcomes-review"
    assert client.get(url, headers=gv).status_code == 403
    audit = client.get(url, headers=admin)
    assert audit.status_code == 200, audit.text
    total = _q("SELECT COUNT(*) FROM program_courses WHERE program_id=:p", p=pid)[0][0]
    assert len(audit.json()) == total
    arin = next(row for row in audit.json() if row["course_code"] == "ARIN330585")
    assert arin["pis"] == 4 and arin["linked_pis"] == 0 and not arin["source_file"]

    template = client.get(url + ".xlsx", headers=admin)
    assert template.status_code == 200
    wb = load_workbook(BytesIO(template.content))
    assert set(wb.sheetnames) == {"HuongDan", "CLO", "CLO_PI", "HocPhan", "PI_RaSoat", "CLO_RaSoat"}
    wb["CLO"].append(["ARIN330585", "TST1", "Mô tả dữ liệu kiểm thử", "Tài liệu demo, trang 1"])
    wb["CLO_PI"].append(["ARIN330585", "PI1.2", "TST1", "R", "Ma trận demo, trang 2"])
    wb["CLO_PI"].append(["ARIN330585", "PI9.9", "TST1", "R", "Ma trận demo, trang 2"])

    def send(path=url, *, dry_run=True, headers=admin):
        data = BytesIO()
        wb.save(data)
        return client.post(path + "/import", params={"dry_run": dry_run}, headers=headers,
                           files={"file": ("backup.xlsx", data.getvalue())})

    assert send(headers=gv).status_code == 403
    assert send(path=f"/api/programs/{other}/outcomes-review").status_code == 422
    blocked = send(dry_run=False)
    assert blocked.status_code == 200, blocked.text
    assert blocked.json()["errors"] == 1 and not blocked.json()["applied"]
    wb["CLO_PI"].delete_rows(wb["CLO_PI"].max_row)
    preview = send()
    assert preview.status_code == 200, preview.text
    assert preview.json()["clos"] == preview.json()["links"] == 1
    assert not _q("SELECT 1 FROM clos WHERE course_id=:c AND clo_code='TST1'", c=arin["id"])
    saved = send(dry_run=False)
    assert saved.status_code == 200, saved.text
    assert saved.json()["applied"]
    rows = _q("""SELECT c.source_reference, m.source_reference, x.level FROM clos c
                 JOIN clo_pi_mapping m ON m.clo_id=c.id JOIN performance_indicators i ON i.id=m.pi_id
                 JOIN clo_plo_mapping x ON x.clo_id=c.id AND x.plo_id=i.plo_id
                 WHERE c.course_id=:c AND c.clo_code='TST1'""", c=arin["id"])
    assert [tuple(row) for row in rows] == [("Tài liệu demo, trang 1", "Ma trận demo, trang 2", "R")]
    replay = send(dry_run=False)
    assert replay.status_code == 200 and not replay.json()["applied"]
    assert all(row["status"] == "unchanged" for row in replay.json()["rows"])
