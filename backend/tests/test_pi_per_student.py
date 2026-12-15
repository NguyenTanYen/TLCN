import pandas as pd
from sqlalchemy import text

from app.database import engine
from app.services import results


def _ev(rows):
    df = pd.DataFrame(rows, columns=["student_id", "clo_id", "earned", "smax", "thr"])
    df["need"] = df.smax * df.thr / 100
    return df


def test_student_counted_once_per_pi_across_clos():
    ev = _ev([(1, 10, 3, 5, 60), (1, 11, 2, 5, 60), (2, 10, 5, 5, 60), (2, 11, 4, 5, 60), (3, 10, 1, 5, 60), (3, 11, 1, 5, 60)])
    assert results._student_counts(ev, [10, 11]) == (3, 1)
    assert results._student_counts(ev, [10]) == (3, 2)
    assert results._student_counts(ev, [11]) == (3, 1)


def test_student_threshold_is_weighted_by_clo_threshold():
    ev = _ev([(1, 10, 4, 10, 40), (1, 11, 8, 10, 80), (2, 10, 3, 10, 40), (2, 11, 8, 10, 80)])
    assert results._student_counts(ev, [10, 11]) == (2, 1)


def test_boundary_exactly_at_threshold_is_achieved():
    ev = _ev([(1, 10, 3, 5, 60), (2, 10, 2.99, 5, 60)])
    assert results._student_counts(ev, [10]) == (2, 1)


def test_empty_and_unmatched_clos():
    assert results._student_counts(pd.DataFrame(), [1]) == (0, 0)
    assert results._student_counts(_ev([(1, 10, 3, 5, 60)]), [99]) == (0, 0)


def test_pi_result_counts_each_student_once():
    with engine.connect() as c:
        rows = c.execute(text("""SELECT r.plan_id, r.n_evaluated, pl.course_id, pl.semester_id
                                 FROM pi_results r JOIN pi_assessment_plans pl ON pl.id=r.plan_id""")).all()
        assert rows
        for plan_id, n, course_id, sem in rows:
            n_students = c.execute(text("""SELECT COUNT(DISTINCT a.student_id) FROM exam_attempts a JOIN exams e ON e.id=a.exam_id
                                           JOIN class_sections cs ON cs.id=e.class_section_id
                                           WHERE cs.course_id=:c AND cs.semester_id=:s AND a.status='finished'"""),
                                   {"c": course_id, "s": sem}).scalar()
            assert n <= n_students


import json
from pathlib import Path

from app.services import analysis

_BM = json.loads((Path(__file__).parent / "data" / "bieu_mau_goc.json").read_text(encoding="utf-8"))


def _form_ids():
    return [k for k in _BM if not k.startswith("_")]


def test_reproduce_counts_of_real_form_sheets():
    for key in _form_ids():
        sh = _BM[key]
        thr = 100 * sh["diem_can_dat"] / sh["diem_toi_da"]
        ev = _ev([(i, 1, s, sh["diem_toi_da"], thr) for i, s in enumerate(sh["diem"])])
        n_eval, n_ok = results._student_counts(ev, [1])
        assert (n_ok, n_eval) == (sh["bieu_mau_ghi"]["dat"], sh["bieu_mau_ghi"]["danh_gia"]), (key, sh["nguon"])


def test_pooling_matches_form_totals():
    for key, sh in _BM["_tong_hop"].items():
        rows = sh.get("cdr") or sh.get("luot") or sh["pi"]
        agg = analysis.aggregate([(b, a) for a, b in rows], sh["chi_tieu"])
        assert (agg.n_achieved, agg.n_evaluated) == tuple(sh["tong"]), (key, sh["nguon"])
    f = _BM["_tong_hop"]["BM3f_attt_ctdt"]
    agg = analysis.aggregate([(b, a) for a, b in f["pi"]], f["chi_tieu"])
    assert agg.achieved_pct == 90.61 and agg.is_achieved


def test_threshold_decision_is_greater_or_equal_with_zero_scores_counted():
    ev = _ev([(1, 1, 0.0, 2.0, 60), (2, 1, 1.2, 2.0, 60), (3, 1, 1.19, 2.0, 60), (4, 1, 2.0, 2.0, 60)])
    assert results._student_counts(ev, [1]) == (4, 2)

def test_pi_and_plo_recompute_from_intended_evidence_only(client, admin):
    year = "2096-2097"
    with engine.begin() as c:
        def run(sql, **params):
            return c.execute(text(sql), params)

        def add(sql, **params):
            return run(sql, **params).lastrowid

        program = add("INSERT INTO programs(code,name,target_pct) VALUES ('TST-IRM-A','CTĐT demo A',60)")
        other = add("INSERT INTO programs(code,name) VALUES ('TST-IRM-B','CTĐT demo B')")
        plo = add("""INSERT INTO plos(program_id,group_no,plo_code,description,target_pct)
                     VALUES (:p,1,'PLO1','PLO demo',75)""", p=program)
        run("INSERT INTO plo_measurement_plans VALUES (:p,1,:y,60)", p=plo, y=year)
        pi_a, pi_b, no_evidence_pi = [
            add("INSERT INTO performance_indicators(plo_id,pi_code,description) VALUES (:p,:code,'PI demo')",
                p=plo, code=f"PI1.{i}") for i in (1, 2, 3)
        ]
        semester = add("""INSERT INTO semesters(academic_year,term,name,start_date,end_date)
                          VALUES (:y,1,'HK demo I/R/M','2096-08-01','2096-12-01')""", y=year)
        later_semester = add("""INSERT INTO semesters(academic_year,term,name,start_date,end_date)
                                VALUES (:y,2,'HK sau','2097-01-01','2097-05-01')""", y=year)
        lecturer = run("SELECT MIN(id) FROM lecturers").scalar_one()
        shared, single = [
            add("INSERT INTO courses(course_code,course_name,credits) VALUES (:code,'Học phần demo',3)", code=code)
            for code in ("TSTIRM01", "TSTIRM02")
        ]
        for p, course in ((program, shared), (program, single), (other, shared)):
            run("INSERT INTO program_courses(program_id,course_id) VALUES (:p,:c)", p=p, c=course)
        clo_a, clo_b, clo_c = [
            add("INSERT INTO clos(course_id,clo_code,description) VALUES (:c,:code,'CLO demo')", c=course, code=code)
            for course, code in ((shared, "CLO1"), (shared, "CLO2"), (single, "CLO1"))
        ]
        for clo, level, threshold in ((clo_a, "I", 50), (clo_b, "M", 80), (clo_c, "R", 60)):
            run("""INSERT INTO clo_assessment_plans(clo_id,semester_id,evidence_type,pass_threshold_pct)
                   VALUES (:c,:s,'final',:t)""", c=clo, s=later_semester if clo == clo_c else semester, t=threshold)
            run("INSERT INTO clo_plo_mapping(clo_id,plo_id,level) VALUES (:c,:p,:l)", c=clo, p=plo, l=level)
            if clo != clo_c:
                run("INSERT INTO clo_pi_mapping(clo_id,pi_id,level) VALUES (:c,:p,:l)", c=clo, p=pi_a, l=level)

        plan_a, plan_b, plan_c = [
            add("""INSERT INTO pi_assessment_plans(pi_id,course_id,semester_id,method,target_pct)
                   VALUES (:p,:c,:s,'Bài KT demo',:t)""", p=pi, c=course,
                s=later_semester if course == single else semester, t=target)
            for pi, course, target in ((pi_a, shared, 50), (pi_b, single, 100), (no_evidence_pi, shared, 75))
        ]
        run("INSERT INTO pi_plan_clos(plan_id,clo_id) VALUES (:p,:c)", p=plan_b, c=clo_c)

        student_ids = [
            add("INSERT INTO students(student_code,full_name,program_id) VALUES (:code,'Sinh viên demo',:p)",
                code=f"TSTIRMS{i}", p=p) for i, p in enumerate((program, program, program, program, other, None), 1)
        ]

        def exam(course, code, kind, section=None):
            section = section or add("""INSERT INTO class_sections(course_id,semester_id,lecturer_id,section_code)
                                        VALUES (:c,:s,:l,:code)""", c=course,
                                     s=later_semester if course == single else semester, l=lecturer, code=code)
            return section, add("""INSERT INTO exams(class_section_id,exam_title,exam_type,assessment_type,status)
                                   VALUES (:s,:title,'manual',:kind,'Analyzed')""", s=section, title=code, kind=kind)

        def evidence(exam_id, student, scores, status="finished"):
            attempt = add("""INSERT INTO exam_attempts(exam_id,student_id,source,status)
                             VALUES (:e,:s,'manual',:status)""", e=exam_id, s=student, status=status)
            for clo, points in scores:
                run("""INSERT INTO attempt_clo_results(attempt_id,clo_id,score_earned,score_max,score_pct,is_achieved)
                       VALUES (:a,:c,:v,10,:pct,0)""", a=attempt, c=clo, v=points, pct=10 * points)

        section, final_a = exam(shared, "TSTIRM-A", "final")
        run("INSERT INTO enrollments(class_section_id,student_id) VALUES (:c,:s)", c=section, s=student_ids[0])
        _, process_a = exam(shared, "TSTIRM-A-PROCESS", "process", section)
        _, final_b = exam(single, "TSTIRM-B", "final")
        for i, (s, scores) in enumerate(zip(student_ids, ((5,8),(7,5),(0,0),(),(10,10),(10,10)))):
            evidence(final_a, s, list(zip((clo_a,clo_b),scores)), status="absent" if i == 3 else "finished")
        evidence(process_a, student_ids[1], [(clo_a,10),(clo_b,10)])
        evidence(final_b, student_ids[0], [(clo_c,6)])
        evidence(final_b, student_ids[-1], [(clo_c,7)])

    def check():
        response = client.post(f"/api/reports/programs/{program}/recompute", headers=admin)
        assert response.status_code == 200, response.text
        response = client.get("/api/pi-plans", headers=admin, params={"program_id": program, "academic_year": year})
        assert response.status_code == 200, response.text
        rows = {r["id"]: r for r in response.json()}
        for pid, expected in (
            (plan_a, (1, 3, 33.33, 0)), (plan_b, (2, 2, 100, 1)), (plan_c, (None, None, None, None)),
        ):
            assert tuple(rows[pid][k] for k in ("n_achieved","n_evaluated","achieved_pct","is_achieved")) == expected
        summary = client.get(f"/api/reports/programs/{program}/plo-summary", headers=admin,
                             params={"academic_year": year})
        assert summary.status_code == 200, summary.text
        measured = summary.json()["plos"][0]
        assert (measured["n_achieved"], measured["n_evaluated"], measured["achieved_pct"], measured["is_achieved"]) == (3,5,60,1)
        assert summary.json()["program_result"]["achieved_pct"] == 60

    try:
        check()
        with engine.begin() as c:
            c.execute(text("UPDATE clo_pi_mapping SET level='R' WHERE pi_id=:p"), {"p":pi_a})
        check()
        def check_transfer(expected_count, expected_pct):
            response = client.get("/api/pi-plans", headers=admin, params={"program_id": program, "academic_year": year})
            assert response.status_code == 200, response.text
            plans = {row["id"]: row for row in response.json()}
            assert plans[plan_b]["n_evaluated"] == expected_count
            summary = client.get(f"/api/reports/programs/{program}/plo-summary", headers=admin,
                                 params={"academic_year": year})
            assert summary.status_code == 200, summary.text
            assert summary.json()["program_result"]["achieved_pct"] == expected_pct

        response = client.put(f"/api/class-sections/{section}/students/program", headers=admin,
                              json={"program_id": other, "student_ids": [student_ids[0]]})
        assert response.status_code == 200, response.text
        check_transfer(1, 33.33)
        csv = "student_code,full_name,class_name,program_code\nTSTIRMS1,,,TST-IRM-A\n"
        response = client.post(f"/api/class-sections/{section}/students/import", headers=admin,
                               files={"file": ("students.csv", csv.encode())})
        assert response.status_code == 200, response.text
        check_transfer(2, 60)

        from io import BytesIO
        from openpyxl import Workbook

        workbook = Workbook()
        workbook.active.title = "Sinh viên"
        workbook.active.append(["MSSV", "Mã CTĐT"])
        workbook.active.append(["TSTIRMS1", "TST-IRM-B"])
        output = BytesIO()
        workbook.save(output)
        response = client.post("/api/import/catalog", params={"scope": "students", "dry_run": False}, headers=admin,
                               files={"file": ("students.xlsx", output.getvalue())})
        assert response.status_code == 200 and response.json()["applied"], response.text
        check_transfer(1, 33.33)
    finally:
        with engine.begin() as c:
            statements = (
                """DELETE r FROM attempt_clo_results r JOIN exam_attempts a ON a.id=r.attempt_id
                   JOIN exams e ON e.id=a.exam_id JOIN class_sections cs ON cs.id=e.class_section_id
                   WHERE cs.semester_id IN (:s,:later)""",
                """DELETE a FROM exam_attempts a JOIN exams e ON e.id=a.exam_id
                   JOIN class_sections cs ON cs.id=e.class_section_id WHERE cs.semester_id IN (:s,:later)""",
                """DELETE e FROM exams e JOIN class_sections cs ON cs.id=e.class_section_id WHERE cs.semester_id IN (:s,:later)""",
                """DELETE en FROM enrollments en JOIN class_sections cs ON cs.id=en.class_section_id WHERE cs.semester_id=:s""",
                "DELETE FROM class_sections WHERE semester_id IN (:s,:later)",
                "DELETE FROM pi_results WHERE plan_id IN (:pa,:pb,:pc)",
                "DELETE FROM pi_plan_clos WHERE plan_id IN (:pa,:pb,:pc)",
                "DELETE FROM pi_assessment_plans WHERE id IN (:pa,:pb,:pc)",
                "DELETE FROM clo_pi_mapping WHERE pi_id IN (:pia,:pib,:pic)",
                "DELETE FROM clo_plo_mapping WHERE plo_id=:plo",
                "DELETE FROM clo_assessment_plans WHERE semester_id IN (:s,:later)",
                "DELETE FROM plo_results WHERE plo_id=:plo",
                "DELETE FROM plo_measurement_plans WHERE plo_id=:plo",
                "DELETE FROM clos WHERE course_id IN (:a,:b)",
                "DELETE FROM performance_indicators WHERE id IN (:pia,:pib,:pic)",
                "DELETE FROM plos WHERE id=:plo",
                "DELETE FROM program_courses WHERE program_id IN (:p,:q)",
                "DELETE FROM programs WHERE id IN (:p,:q)",
                "DELETE FROM courses WHERE id IN (:a,:b)",
                "DELETE FROM semesters WHERE id IN (:s,:later)",
                "DELETE FROM students WHERE student_code LIKE 'TSTIRMS%'",
            )
            params = {"s": semester, "later": later_semester, "pia": pi_a, "pib": pi_b, "pic": no_evidence_pi,
                      "pa": plan_a, "pb": plan_b, "pc": plan_c, "plo": plo,
                      "p": program, "q": other, "a": shared, "b": single}
            for statement in statements:
                c.execute(text(statement), params)
