from __future__ import annotations

import json
import random
from datetime import date, datetime, timedelta
from pathlib import Path

from sqlalchemy import text

from .database import SessionLocal
from .models import (CLO, ClassSection, Course, CourseOutline, CourseSyllabus, CLOAssessmentPlan, Enrollment, Exam, ExamQuestion,
                     Lecturer, Question, QuestionCLO, QuestionOption, Student, SyllabusAssessment, SyllabusReference)
from .services import clo_sources, manual, outcomes, results

COURSE_CODE = "DAWH430784"
SECTION_CODE = "DAWH430784_01"
LECTURER = "Trần Trọng Bình"
LABELS = "ABCDEFGHIJ"
DATA = Path(__file__).resolve().parent / "data" / "kho_du_lieu"

PROCESS_ITEMS = (
    ("Thuyết trình (40%)", "tt", 4, {"G1.2": 0.5, "G5.2": 0.5}),
    ("Trắc nghiệm (20%)", "tn", 2, {"G1.1": 0.5, "G1.3": 0.5}),
    ("Khảo sát (20%)", "ks", 2, {"G3.1": 1}),
    ("SSAS (20%)", "ss", 2, {"G2.3": 1}),
)
FINAL_ITEM = ("Project cuối kỳ", 10, {"G5.2": 0.1, "G5.1": 0.1, "G2.2": 0.3, "G3.2": 0.2, "G4.2": 0.15, "G1.3": 0.15})
QUIZ_TITLES = {1: "Kiểm tra trắc nghiệm Chương 1", 2: "Kiểm tra trắc nghiệm Chương 2", 3: "Bài trắc nghiệm số 3", 4: "Bài tập trắc nghiệm ETL"}
QUIZ_DATES = {1: date(2026, 8, 24), 2: date(2026, 8, 26), 3: date(2026, 9, 7), 4: date(2026, 9, 21)}
QUIZ_SEED = 20260824


def _load(name: str):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def _semester(db) -> int:
    sid = db.execute(text("SELECT id FROM semesters WHERE academic_year='2026-2027' AND term=1")).scalar()
    if sid:
        return sid
    return db.execute(text("""INSERT INTO semesters (academic_year, term, name, start_date, end_date)
                              VALUES ('2026-2027', 1, 'HKI 26-27', '2026-08-24', '2026-12-31')""")).lastrowid


def _outline(db, course, spec) -> dict[int, CourseOutline]:
    rows = {}
    for n, name, content, lt, th, act, _clos in spec["chapters"]:
        rows[n] = CourseOutline(course_id=course.id, chapter_number=n, chapter_name=name, content=content, theory_hours=lt,
                                practice_hours=th, teaching_activities=act)
    db.add_all(rows.values())
    db.flush()
    return rows


def _clos(db, course, spec, sem, outlines, existing) -> dict[str, CLO]:
    added = {code: CLO(course_id=course.id, clo_code=code, description=desc, bloom_level_id=bloom)
             for code, desc, bloom in spec["clos"] if code not in existing}
    db.add_all(added.values())
    db.flush()
    rows = {**existing, **added}
    for n, *_rest, codes in spec["chapters"]:
        outlines[n].clos = [rows[c] for c in codes]
    db.add_all(CLOAssessmentPlan(clo_id=rows[code].id, semester_id=sem, assessments_text=txt, evidence_type="any", method=method,
                                 cycle="1 lần/HK", pass_threshold_pct=60, target_pct=70) for code, txt, method in spec["clo_plans"])
    return rows


def _syllabus(db, course, spec, sem, clos, admin_id) -> None:
    syl = CourseSyllabus(course_id=course.id, version_no=1, status="approved", effective_semester_id=sem, approved_by=admin_id,
                         approved_at=datetime(2026, 8, 15), updated_by=admin_id, **spec["syllabus"])
    for i, (code, name, method, timing, weight, codes) in enumerate(spec["assessments"], 1):
        syl.assessments.append(SyllabusAssessment(component_code=code, name=name, method=method, timing=timing, weight_pct=weight,
                                                  sort_order=i, clos=[clos[c] for c in codes]))
    for i, (kind, citation) in enumerate(spec["references"], 1):
        syl.references.append(SyllabusReference(ref_type=kind, citation=citation, sort_order=i))
    db.add(syl)


def _questions(db, course, outlines, clos, user_id) -> dict[int, list[int]]:
    by_quiz: dict[int, list[int]] = {}
    for row in _load("cau_hoi.json"):
        q = Question(course_id=course.id, outline_id=outlines[row["chuong"]].id, bloom_level_id=row["bloom"], content=row["noi_dung"],
                     created_by=user_id)
        right = LABELS.index(row["dap_an"])
        q.options = [QuestionOption(position=i + 1, opt_label=LABELS[i], content=o, is_correct=i == right)
                     for i, o in enumerate(row["phuong_an"])]
        q.clo_links = [QuestionCLO(clo_id=clos[row["clo"]].id, weight=1)]
        db.add(q)
        db.flush()
        by_quiz.setdefault(row["bai"], []).append(q.id)
    return by_quiz


def _points(n: int) -> list[float]:
    base, extra = divmod(1000, n)
    return [round((base + (i < extra)) / 100, 2) for i in range(n)]


def _quiz_exams(db, cs, by_quiz, user_id) -> dict[int, Exam]:
    exams = {}
    for bai, title in QUIZ_TITLES.items():
        ids = by_quiz.get(bai, [])
        if not ids:
            continue
        exam = Exam(class_section_id=cs.id, exam_title=title, assessment_type="process", exam_type="online", exam_date=QUIZ_DATES[bai],
                    duration_minutes=45, max_score=10, created_by=user_id)
        exam.questions = [ExamQuestion(question_id=qid, order_index=i, points=pts)
                          for i, (qid, pts) in enumerate(zip(ids, _points(len(ids))), 1)]
        db.add(exam)
        exams[bai] = exam
    return exams


def _wrong_set(rng: random.Random, weights: list[float], count: int) -> set[int]:
    keys = sorted(range(len(weights)), key=lambda i: rng.random() ** (1 / weights[i]), reverse=True)
    return set(keys[:count])


def _quiz_attempts(db, exam, bai, roster) -> None:
    rng = random.Random(QUIZ_SEED + bai)
    items = db.execute(text("""SELECT eq.question_id, eq.points FROM exam_questions eq WHERE eq.exam_id=:e ORDER BY eq.order_index"""),
                       {"e": exam.id}).fetchall()
    qids = [q for q, _p in items]
    options = {}
    for qid, oid, ok in db.execute(text("""SELECT o.question_id, o.id, o.is_correct FROM question_options o
                                           JOIN exam_questions eq ON eq.question_id=o.question_id WHERE eq.exam_id=:e ORDER BY o.position"""),
                                   {"e": exam.id}):
        options.setdefault(qid, {"right": None, "wrong": []})
        if ok:
            options[qid]["right"] = oid
        else:
            options[qid]["wrong"].append(oid)
    weights = [rng.uniform(0.2, 3.0) for _ in qids]
    finished = datetime.combine(exam.exam_date, datetime.min.time()) + timedelta(hours=9)
    rows = []
    for r in roster:
        score = r["tn_bai"][bai - 1]
        if score is None:
            db.execute(text("INSERT INTO exam_attempts (exam_id, student_id, source, status, total_score) VALUES (:e, :s, 'manual', 'absent', 0)"),
                       {"e": exam.id, "s": r["student_id"]})
            continue
        wrong = _wrong_set(rng, weights, len(qids) - round(score / 10 * len(qids)))
        total = round(sum(float(p) for i, (_q, p) in enumerate(items) if i not in wrong), 2)
        aid = db.execute(text("""INSERT INTO exam_attempts (exam_id, student_id, source, finished_at, status, total_score)
                                 VALUES (:e, :s, 'manual', :t, 'finished', :tot)"""),
                         {"e": exam.id, "s": r["student_id"], "t": finished, "tot": total}).lastrowid
        for i, (qid, pts) in enumerate(items):
            ok = i not in wrong
            rows.append({"a": aid, "q": qid, "o": options[qid]["right"] if ok else rng.choice(options[qid]["wrong"]), "ok": ok,
                         "v": float(pts) if ok else 0.0})
    db.execute(text("""INSERT INTO item_level_results (attempt_id, question_id, selected_option_id, response_status, is_correct, score_earned)
                       VALUES (:a, :q, :o, 'answered', :ok, :v)"""), rows)
    exam.status, exam.last_synced_at = "Synced", datetime.now()
    db.commit()
    results.analyze_exam(db, exam.id)


def _roster(db, cs) -> list[dict]:
    rows = _load("lop.json")
    students = []
    for r in rows:
        s = Student(student_code=r["ma"], full_name=f"{r['ho_lot']} {r['ten']}".strip())
        students.append(s)
    db.add_all(students)
    db.flush()
    db.add_all(Enrollment(class_section_id=cs.id, student_id=s.id) for s in students)
    return [{**r, "student_id": s.id} for r, s in zip(rows, students)]


PI_PROGRAM = "KTDL-2026"
PI_MAP = (
    ("PI1.2", "R", ("G1.1", "G1.2", "G1.3"), "Bài kiểm tra trắc nghiệm; câu hỏi"),
    ("PI5.2", "M", ("G5.2",), "Trình bày nhóm; vấn đáp; rubric"),
    ("PI6.1", "M", ("G2.2", "G3.1"), "Bài tập - thực hành; bài kiểm tra"),
    ("PI6.2", "M", ("G2.1", "G2.3", "G3.2", "G4.1", "G4.2", "G4.3"), "Bài tập - thực hành; bài kiểm tra"),
)


def _pi_plans(db, course, clos, existing, sem, lecturer) -> None:
    pis = dict(db.execute(text("""SELECT pi.pi_code, pi.id FROM performance_indicators pi JOIN plos pl ON pl.id=pi.plo_id
                                  JOIN programs p ON p.id=pl.program_id WHERE p.code=:p"""), {"p": PI_PROGRAM}).all())
    by_clo: dict[str, list[tuple[int, str]]] = {}
    for code, level, codes, _method in PI_MAP:
        if code in pis:
            for c in codes:
                if c not in existing:
                    by_clo.setdefault(c, []).append((pis[code], level))
    for c, maps in by_clo.items():
        outcomes.set_clo_pis(db, clos[c], maps)
    planned = set(db.execute(text("SELECT pi_id FROM pi_assessment_plans WHERE course_id=:c AND semester_id=:s"),
                             {"c": course.id, "s": sem}).scalars())
    for code, _level, codes, method in PI_MAP:
        if code not in pis or pis[code] in planned:
            continue
        pid = db.execute(text("""INSERT INTO pi_assessment_plans (pi_id, course_id, semester_id, method, cycle, target_pct, lecturer_id)
                                 VALUES (:pi, :c, :s, :m, '1 lần/HK', 75, :l)"""),
                         {"pi": pis[code], "c": course.id, "s": sem, "m": method, "l": lecturer.id}).lastrowid
        db.execute(text("INSERT INTO pi_plan_clos (plan_id, clo_id) VALUES (:p, :c)"), [{"p": pid, "c": clos[c].id} for c in codes])


def _chapter_of(spec, outlines, mapping) -> int:
    main = max(mapping, key=lambda c: (mapping[c], -sorted(mapping).index(c)))
    n = next(ch[0] for ch in spec["chapters"] if main in ch[-1])
    return outlines[n].id


def _manual_exam(db, cs, course, title, kind, when, items, clos, user_id, spec, outlines) -> Exam:
    exam = Exam(class_section_id=cs.id, exam_title=title, assessment_type=kind, exam_type="manual", exam_date=when, max_score=10,
                status="Published", created_by=user_id)
    db.add(exam)
    db.flush()
    manual.add_items(db, exam, course.id, [{"title": t, "points": p, "outline_id": _chapter_of(spec, outlines, m),
                                             "clos": [{"clo_id": clos[c].id, "weight": w} for c, w in m.items()]}
                                            for t, p, m in items], user_id)
    db.flush()
    return exam


def _grades(db, exam, roster, scorer) -> None:
    qids = [i["question_id"] for i in manual.items_of(db, exam.id)]
    rows = []
    for r in roster:
        scores = scorer(r)
        rows.append({"student_id": r["student_id"], "absent": scores is None,
                     "scores": {} if scores is None else {str(q): v for q, v in zip(qids, scores)}})
    manual.save_grades(db, exam, rows)
    results.analyze_exam(db, exam.id)


def _process_scores(r):
    if r["rut"]:
        return None
    return [round((r[key] or 0) * pts / 10, 2) for _t, key, pts, _m in PROCESS_ITEMS]


def _final_scores(r):
    return None if r["ck"] is None else [r["ck"]]


def _rubric(db, course, spec, clos, user_id) -> None:
    r = spec["rubric"]
    rid = db.execute(text("INSERT INTO rubrics (course_id, name, description, created_by) VALUES (:c, :n, :d, :u)"),
                     {"c": course.id, "n": r["name"], "d": r["description"], "u": user_id}).lastrowid
    for i, (name, points, clo, descriptors) in enumerate(r["criteria"], 1):
        cid = db.execute(text("INSERT INTO rubric_criteria (rubric_id, order_no, name, points, clo_id) VALUES (:r, :o, :n, :p, :c)"),
                         {"r": rid, "o": i, "n": name, "p": points, "c": clos[clo].id}).lastrowid
        db.execute(text("""INSERT INTO rubric_levels (criterion_id, order_no, label, descriptor, score_pct)
                           VALUES (:c, :o, :l, :d, :p)"""),
                   [{"c": cid, "o": j, "l": f"{lab} ({rng})", "d": desc, "p": pct}
                    for j, ((lab, rng, pct), desc) in enumerate(zip(r["levels"], descriptors), 1)])


def seed_kho_du_lieu() -> None:
    db = SessionLocal()
    try:
        course = db.query(Course).filter_by(course_code=COURSE_CODE).with_for_update().one_or_none()
        lecturer = db.query(Lecturer).filter_by(full_name=LECTURER).one_or_none()
        if course is None or lecturer is None or lecturer.user_id is None:
            raise SystemExit("Chưa có môn Kho dữ liệu hoặc tài khoản giảng viên Trần Trọng Bình: chạy init-db và seed-demo trước.")
        if db.query(ClassSection).filter_by(section_code=SECTION_CODE).count():
            print(f"Lớp {SECTION_CODE} đã có dữ liệu minh họa, bỏ qua.")
            return
        spec = _load("de_cuong.json")
        existing = {clo.clo_code: clo for clo in db.query(CLO).filter_by(course_id=course.id).all()}
        demo_texts = {code: desc for code, desc, _ in spec["clos"]}
        source = clo_sources.source_for(COURSE_CODE)
        source_texts = {row["code"]: row["text"] for row in source["clos"]} if source else {}
        if any(code not in demo_texts or clo.description not in (demo_texts[code], source_texts.get(code))
               for code, clo in existing.items()):
            raise SystemExit("Chuẩn đầu ra môn Kho dữ liệu đã thay đổi, không nạp dữ liệu minh họa.")
        admin_id = db.execute(text("SELECT id FROM users WHERE role='admin' ORDER BY id LIMIT 1")).scalar()
        user_id = lecturer.user_id
        sem = _semester(db)
        outlines = _outline(db, course, spec)
        clos = _clos(db, course, spec, sem, outlines, existing)
        course.clo_target_pct = 70
        course.description = course.description or spec["course_description"]
        db.execute(text("""INSERT IGNORE INTO assessment_assignments (semester_id, course_id, lecturer_id, note)
                           VALUES (:s, :c, :l, 'Đánh giá theo 13 CĐR môn học')"""), {"s": sem, "c": course.id, "l": lecturer.id})
        _syllabus(db, course, spec, sem, clos, admin_id)
        cs = ClassSection(course_id=course.id, semester_id=sem, lecturer_id=lecturer.id, section_code=SECTION_CODE)
        db.add(cs)
        db.flush()
        by_quiz = _questions(db, course, outlines, clos, user_id)
        quizzes = _quiz_exams(db, cs, by_quiz, user_id)
        _rubric(db, course, spec, clos, user_id)
        _pi_plans(db, course, clos, existing, sem, lecturer)
        roster = _roster(db, cs)
        process = _manual_exam(db, cs, course, "Điểm quá trình (50%)", "process", date(2026, 11, 20),
                               [(t, p, m) for t, _k, p, m in PROCESS_ITEMS], clos, user_id, spec, outlines)
        final = _manual_exam(db, cs, course, "Project cuối kỳ (50%)", "final", date(2026, 12, 1), [FINAL_ITEM], clos, user_id, spec, outlines)
        db.commit()
        for bai, exam in quizzes.items():
            _quiz_attempts(db, exam, bai, roster)
        _grades(db, process, roster, _process_scores)
        _grades(db, final, roster, _final_scores)
        n_q = sum(len(v) for v in by_quiz.values())
        print(f"Đã tạo dữ liệu minh họa môn Kho dữ liệu: lớp {SECTION_CODE} ({len(roster)} SV), {len(clos)} CĐR, {n_q} câu hỏi trong ngân hàng, "
              f"bài {process.id} (điểm quá trình), {final.id} (project cuối kỳ), rubric 6 tiêu chí.")
    finally:
        db.close()
