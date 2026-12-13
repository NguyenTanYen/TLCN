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
    assert not any("CLO" in x for x in migrate.upgrade_schema())
    assert before > 300
    assert _q("SELECT COUNT(*) FROM clos")[0][0] == before
