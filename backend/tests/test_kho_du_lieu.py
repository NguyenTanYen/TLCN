import contextlib
import io

import pytest
from sqlalchemy import text

from app import cli, migrate
from app.database import SessionLocal


@pytest.fixture(scope="module")
def seeded():
    migrate.upgrade_schema()
    with SessionLocal() as db:
        baseline = reference_clos(db)
    assert len(baseline) == 13
    with contextlib.redirect_stdout(io.StringIO()) as out:
        cli.seed_kho_du_lieu()
        first = out.getvalue()
    with contextlib.redirect_stdout(io.StringIO()) as out:
        cli.seed_kho_du_lieu()
        second = out.getvalue()
    db = SessionLocal()
    yield first, second, db, baseline
    db.close()


def scalar(db, sql, **p):
    return db.execute(text(sql), p).scalar()


def reference_clos(db):
    return db.execute(text("""SELECT k.id, k.clo_code, k.description, k.source_reference
                              FROM clos k JOIN courses c ON c.id=k.course_id
                              WHERE c.course_code='DAWH430784' ORDER BY k.clo_code""")).all()


def test_seeds_once_and_skips_second_run(seeded):
    first, second, db, _ = seeded
    assert "DAWH430784_01" in first and "40 SV" in first
    assert "bỏ qua" in second
    assert scalar(db, "SELECT COUNT(*) FROM class_sections WHERE section_code='DAWH430784_01'") == 1


def test_course_data_matches_syllabus(seeded):
    db = seeded[2]
    cid = scalar(db, "SELECT id FROM courses WHERE course_code='DAWH430784'")
    assert scalar(db, "SELECT COUNT(*) FROM clos WHERE course_id=:c", c=cid) == 13
    assert reference_clos(db) == seeded[3]
    assert scalar(db, "SELECT COUNT(*) FROM course_outlines WHERE course_id=:c", c=cid) == 6
    assert scalar(db, "SELECT SUM(a.weight_pct) FROM syllabus_assessments a JOIN course_syllabi s ON s.id=a.syllabus_id WHERE s.course_id=:c", c=cid) == 100
    assert scalar(db, "SELECT COUNT(*) FROM syllabus_references r JOIN course_syllabi s ON s.id=r.syllabus_id WHERE s.course_id=:c", c=cid) == 7
    assert scalar(db, """SELECT COUNT(*) FROM assessment_assignments a JOIN lecturers l ON l.id=a.lecturer_id
                         WHERE a.course_id=:c AND l.full_name='Trần Trọng Bình'""", c=cid) == 1


def test_question_bank_is_complete_and_well_formed(seeded):
    db = seeded[2]
    cid = scalar(db, "SELECT id FROM courses WHERE course_code='DAWH430784'")
    assert scalar(db, "SELECT COUNT(*) FROM question_bank WHERE course_id=:c AND question_type='multichoice'", c=cid) == 200
    bad = scalar(db, """SELECT COUNT(*) FROM question_bank q WHERE q.course_id=:c AND q.question_type='multichoice' AND
                        ((SELECT COUNT(*) FROM question_options o WHERE o.question_id=q.id) <> 4 OR
                         (SELECT SUM(o.is_correct) FROM question_options o WHERE o.question_id=q.id) <> 1 OR
                         (SELECT COUNT(*) FROM question_clo_mapping m WHERE m.question_id=q.id) <> 1)""", c=cid)
    assert bad == 0


def test_class_roster_and_grades(seeded):
    db = seeded[2]
    cs = scalar(db, "SELECT id FROM class_sections WHERE section_code='DAWH430784_01'")
    assert scalar(db, "SELECT COUNT(*) FROM enrollments WHERE class_section_id=:c", c=cs) == 40
    assert scalar(db, "SELECT COUNT(*) FROM students s JOIN enrollments e ON e.student_id=s.id WHERE e.class_section_id=:c AND s.user_id IS NOT NULL", c=cs) == 0
    rows = db.execute(text("""SELECT e.exam_title, a.status, COUNT(*) n FROM exams e JOIN exam_attempts a ON a.exam_id=e.id
                              WHERE e.class_section_id=:c GROUP BY e.exam_title, a.status"""), {"c": cs}).fetchall()
    got = {(t, s): n for t, s, n in rows}
    assert got[("Điểm quá trình (50%)", "finished")] == 39 and got[("Điểm quá trình (50%)", "absent")] == 1
    assert got[("Project cuối kỳ (50%)", "finished")] == 39
    total = scalar(db, """SELECT a.total_score FROM exam_attempts a JOIN exams e ON e.id=a.exam_id JOIN students s ON s.id=a.student_id
                          WHERE e.exam_title='Điểm quá trình (50%)' AND s.student_code='23110175'""")
    assert abs(float(total) - 8.6) < 0.06
    final = scalar(db, """SELECT a.total_score FROM exam_attempts a JOIN exams e ON e.id=a.exam_id JOIN students s ON s.id=a.student_id
                          WHERE e.exam_title='Project cuối kỳ (50%)' AND s.student_code='23110175'""")
    assert float(final) == 9.3


def test_exams_have_clo_results_and_draft_quizzes(seeded):
    db = seeded[2]
    cs = scalar(db, "SELECT id FROM class_sections WHERE section_code='DAWH430784_01'")
    assert scalar(db, "SELECT COUNT(*) FROM exams WHERE class_section_id=:c AND exam_type='online' AND status='Analyzed'", c=cs) == 4
    assert scalar(db, "SELECT COUNT(*) FROM exams WHERE class_section_id=:c AND exam_type='manual' AND status='Analyzed'", c=cs) == 2
    assert scalar(db, """SELECT COUNT(DISTINCT m.clo_id) FROM exam_questions eq JOIN exams e ON e.id=eq.exam_id
                         JOIN question_clo_mapping m ON m.question_id=eq.question_id WHERE e.class_section_id=:c AND e.exam_type='manual'""", c=cs) == 10


def test_quiz_exams_total_ten_points_with_all_questions(seeded):
    db = seeded[2]
    cs = scalar(db, "SELECT id FROM class_sections WHERE section_code='DAWH430784_01'")
    rows = db.execute(text("""SELECT e.exam_title, COUNT(*), SUM(eq.points) FROM exams e JOIN exam_questions eq ON eq.exam_id=e.id
                              WHERE e.class_section_id=:c AND e.exam_type='online' GROUP BY e.id, e.exam_title"""), {"c": cs}).fetchall()
    assert sorted(n for _t, n, _s in rows) == [40, 40, 60, 60]
    assert all(abs(float(s) - 10) < 1e-9 for _t, _n, s in rows)
    assert {t for t, _n, _s in rows} >= {"Bài trắc nghiệm số 3", "Bài tập trắc nghiệm ETL"}


def test_quiz_attempts_follow_the_scores_of_the_class_workbook(seeded):
    db = seeded[2]
    cs = scalar(db, "SELECT id FROM class_sections WHERE section_code='DAWH430784_01'")
    rows = db.execute(text("""SELECT e.exam_title, SUM(a.status='finished'), SUM(a.status='absent') FROM exams e
                              JOIN exam_attempts a ON a.exam_id=e.id WHERE e.class_section_id=:c AND e.exam_type='online'
                              GROUP BY e.id, e.exam_title, e.exam_date ORDER BY e.exam_date"""), {"c": cs}).fetchall()
    assert [(int(f), int(a)) for _t, f, a in rows] == [(38, 2), (38, 2), (35, 5), (34, 6)]
    got = db.execute(text("""SELECT a.total_score FROM exam_attempts a JOIN exams e ON e.id=a.exam_id JOIN students s ON s.id=a.student_id
                            WHERE s.student_code='23110181' AND e.exam_type='online' ORDER BY e.exam_date"""), {}).fetchall()
    for (g,), want in zip(got, (9.75, 6.0, 10.0, 10.0)):
        assert abs(float(g) - want) < 0.21
    assert scalar(db, """SELECT COUNT(*) FROM item_statistics i JOIN exams e ON e.id=i.exam_id
                         WHERE e.class_section_id=:c AND e.exam_type='online'""", c=cs) == 200
    assert scalar(db, """SELECT COUNT(*) FROM item_level_results r JOIN exam_attempts a ON a.id=r.attempt_id JOIN exams e ON e.id=a.exam_id
                         WHERE e.class_section_id=:c AND r.selected_option_id IS NULL AND e.exam_type='online'""", c=cs) == 0


def test_rubric_is_complete(seeded):
    db = seeded[2]
    cid = scalar(db, "SELECT id FROM courses WHERE course_code='DAWH430784'")
    rid = scalar(db, "SELECT id FROM rubrics WHERE course_id=:c", c=cid)
    assert scalar(db, "SELECT SUM(points) FROM rubric_criteria WHERE rubric_id=:r", r=rid) == 100
    assert scalar(db, "SELECT COUNT(*) FROM rubric_levels l JOIN rubric_criteria c ON c.id=l.criterion_id WHERE c.rubric_id=:r", r=rid) == 24
    assert scalar(db, """SELECT COUNT(*) FROM rubric_criteria c WHERE c.rubric_id=:r AND
                         NOT EXISTS (SELECT 1 FROM rubric_levels l WHERE l.criterion_id=c.id AND l.score_pct=100)""", r=rid) == 0


def test_dbms_demo_is_untouched(seeded):
    db = seeded[2]
    cs = scalar(db, "SELECT id FROM class_sections WHERE section_code='DBMS330284_01'")
    assert scalar(db, "SELECT COUNT(*) FROM enrollments WHERE class_section_id=:c", c=cs) == 40
    assert scalar(db, "SELECT COUNT(*) FROM question_bank q JOIN courses c ON c.id=q.course_id WHERE c.course_code='DBMS330284' AND q.question_type='multichoice'") >= 30
