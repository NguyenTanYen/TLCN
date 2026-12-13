from sqlalchemy import text

from app.database import engine

CS = 1
PLAN = 1


def _q(sql, **p):
    with engine.begin() as c:
        r = c.execute(text(sql), p)
        return r.fetchall() if r.returns_rows else None


def _ids():
    program = _q("SELECT pl.program_id FROM pi_assessment_plans p JOIN performance_indicators pi ON pi.id=p.pi_id JOIN plos pl ON pl.id=pi.plo_id WHERE p.id=1")[0][0]
    other = _q("""SELECT p.id FROM programs p JOIN program_courses pc ON pc.program_id=p.id JOIN class_sections cs ON cs.course_id=pc.course_id
                  WHERE cs.id=1 AND p.id<>:p ORDER BY p.id""", p=program)[0][0]
    return program, other


def _n_eval():
    r = _q("SELECT n_evaluated FROM pi_results WHERE plan_id=:p", p=PLAN)
    return r[0][0] if r else 0


def _assign(client, headers, program_id, student_ids=None):
    r = client.put(f"/api/class-sections/{CS}/students/program", headers=headers, json={"program_id": program_id, "student_ids": student_ids})
    assert r.status_code == 200, r.text
    return r.json()["updated"]


def test_pi_results_follow_student_program(client, admin):
    PROGRAM, OTHER = _ids()
    try:
        progs = {p["id"] for p in client.get(f"/api/class-sections/{CS}/programs", headers=admin).json()}
        assert {PROGRAM, OTHER} <= progs
        students = client.get(f"/api/class-sections/{CS}/students", headers=admin).json()
        ids = [s["id"] for s in students]
        assert all(s["program_id"] == PROGRAM for s in students)
        base = _n_eval()
        assert base > 1
        assert _assign(client, admin, OTHER) == len(ids)
        assert _n_eval() == 0
        assert _assign(client, admin, PROGRAM) == len(ids)
        assert _n_eval() == base
        half = ids[: len(ids) // 2]
        _assign(client, admin, None)
        assert _n_eval() == 0
        _assign(client, admin, PROGRAM)
        assert _assign(client, admin, OTHER, half) == len(half)
        assert 0 < _n_eval() < base
        listed = client.get(f"/api/class-sections/{CS}/students", headers=admin).json()
        assert {s["program_code"] for s in listed if s["id"] in half} == {_q("SELECT code FROM programs WHERE id=:o", o=OTHER)[0][0]}
    finally:
        _q("UPDATE students SET program_id=:p WHERE class_name IN ('22133A', '22133B')", p=PROGRAM)
        from app.services import results
        from app.database import SessionLocal
        db = SessionLocal()
        try:
            results.recompute_pi_plans(db, course_id=5, semester_id=7)
        finally:
            db.close()


def test_assign_program_rejects_foreign_program_and_students(client, admin):
    r = client.put(f"/api/class-sections/{CS}/students/program", headers=admin, json={"program_id": 99999999})
    assert r.status_code == 422
    r = client.put(f"/api/class-sections/{CS}/students/program", headers=admin, json={"program_id": None, "student_ids": [99999999]})
    assert r.status_code == 422

