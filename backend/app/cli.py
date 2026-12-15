from __future__ import annotations

import math
import random
import sys
from datetime import date, datetime
from pathlib import Path
from urllib.parse import unquote, urlparse

import pymysql
from sqlalchemy import text

from . import demo_data as D
from .config import settings
from .database import SessionLocal
from .demo_kho_du_lieu import seed_kho_du_lieu
from .models import (CLO, CLOAssessmentPlan, CLOPLOMapping, ClassSection, Course, CourseOutline, Enrollment, Exam,
                     ExamQuestion, Lecturer, PIAssessmentPlan, PIPlanCLO, Question, QuestionCLO, QuestionOption, Student, User)
from .security import hash_password
from .services import moodle, results

DB_DIR = Path(__file__).resolve().parents[2] / "database"
LABELS = "ABCDEFGHIJ"


def _raw_conn(database: str | None = None):
    u = urlparse(settings.database_url.replace("mysql+pymysql", "mysql"))
    return pymysql.connect(host=u.hostname or "127.0.0.1", port=u.port or 3306, user=unquote(u.username or "root"),
                           password=unquote(u.password or ""), database=database, charset="utf8mb4", autocommit=True)


def run_sql_file(path: Path, database: str | None = None) -> None:
    conn = _raw_conn(database)
    try:
        cur = conn.cursor()
        for stmt in moodle.split_statements(path.read_text(encoding="utf-8")):
            head = stmt.lstrip().upper()
            if head.startswith("CREATE DATABASE") or (database and head.startswith("USE ")):
                continue
            cur.execute(stmt)
    finally:
        conn.close()


def init_db() -> None:
    name = settings.app_db_name
    conn = _raw_conn(); conn.cursor().execute(f"CREATE DATABASE IF NOT EXISTS `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"); conn.close()
    run_sql_file(DB_DIR / "01_schema.sql", name)
    run_sql_file(DB_DIR / "03_seed_reference.sql", name)
    run_sql_file(DB_DIR / "04_ctdt_2026.sql", name)
    run_sql_file(DB_DIR / "05_ctdt_attt_2026.sql", name)
    run_sql_file(DB_DIR / "06_attt_dieu_chinh_theo_bm3.sql", name)
    run_sql_file(DB_DIR / "07_ctdt_cntt_viet_nhat_2026.sql", name)
    from .database import engine
    from .migrate import _upgrade_departments
    from .services.units import classify_courses, seed_measurement_plans
    with engine.begin() as conn:
        _upgrade_departments(conn, [])
        classify_courses(conn)
        seed_measurement_plans(conn)
    print(f"Đã tạo CSDL {name} (60 bảng), nạp dữ liệu tham chiếu và bốn CTĐT khóa 2026 (CNTT, KTDL, ATTT, CNTT Việt – Nhật).")


def seed_demo() -> None:
    db = SessionLocal()
    sem = db.execute(text("SELECT id FROM semesters WHERE academic_year='2024-2025' AND term=1")).scalar()
    course = db.query(Course).filter_by(course_code="DBMS330284").one()
    son = db.query(Lecturer).filter_by(full_name="Nguyễn Thành Sơn").one()
    binh = db.query(Lecturer).filter_by(full_name="Trần Trọng Bình").one()
    admin = User(username="admin", password_hash=hash_password("Admin@123"), full_name="Quản trị hệ thống", role="admin")
    u_son = User(username="gv.son", password_hash=hash_password("Gv@123456"), full_name=son.full_name, role="lecturer")
    u_binh = User(username="gv.binh", password_hash=hash_password("Gv@123456"), full_name=binh.full_name, role="lecturer")
    db.add_all([admin, u_son, u_binh]); db.flush()
    son.user_id, binh.user_id = u_son.id, u_binh.id
    outlines = {}
    for n, name in D.CHAPTERS:
        o = CourseOutline(course_id=course.id, chapter_number=n, chapter_name=name); db.add(o); db.flush(); outlines[n] = o.id
    clo_ids = {}
    for code, desc, bloom, _maps in D.CLOS:
        c = CLO(course_id=course.id, clo_code=code, description=desc, bloom_level_id=bloom); db.add(c); db.flush(); clo_ids[code] = c.id
    for code, txt, ev, method, thr, tgt in D.CLO_PLANS:
        db.add(CLOAssessmentPlan(clo_id=clo_ids[code], semester_id=sem, assessments_text=txt, evidence_type=ev, method=method,
                                 cycle="1 lần/HK", pass_threshold_pct=thr, target_pct=tgt))
    course.clo_target_pct = 75
    db.execute(text("""INSERT IGNORE INTO assessment_assignments (semester_id, course_id, lecturer_id, note)
                       VALUES (:s, :c, :l, 'Đánh giá theo 4 CĐR môn học')"""), {"s": sem, "c": course.id, "l": son.id})
    for prog in ("CNTT-2026", "KTDL-2026"):
        pid = db.execute(text("SELECT id FROM programs WHERE code=:c"), {"c": prog}).scalar()
        if not pid:
            continue
        p26 = dict(db.execute(text("SELECT plo_code, id FROM plos WHERE program_id=:p"), {"p": pid}).fetchall())
        for clo, plo, lv in (("CLO1", "PLO1", "R"), ("CLO2", "PLO6", "R"), ("CLO3", "PLO6", "M"), ("CLO4", "PLO7", "M")):
            if plo in p26:
                db.add(CLOPLOMapping(clo_id=clo_ids[clo], plo_id=p26[plo], level=lv))
        if prog == "KTDL-2026":
            for pi_code, clos in (("PI6.2", ["CLO2", "CLO3"]), ("PI7.1", ["CLO4"])):
                pi = db.execute(text("""SELECT pi.id FROM performance_indicators pi JOIN plos p ON p.id=pi.plo_id
                                        WHERE p.program_id=:p AND pi.pi_code=:c"""), {"p": pid, "c": pi_code}).scalar()
                plan = PIAssessmentPlan(pi_id=pi, course_id=course.id, semester_id=sem, method="Bài thi trắc nghiệm + bài tập lớn",
                                        cycle="2 năm/lần", target_pct=75, lecturer_id=son.id)
                db.add(plan); db.flush()
                for c in clos:
                    db.add(PIPlanCLO(plan_id=plan.id, clo_id=clo_ids[c]))
    db.flush()
    from .services.outcomes import backfill_clo_pi
    backfill_clo_pi(db.connection(), course.id)
    from .models import CourseSyllabus, SyllabusAssessment, SyllabusReference
    clo_obj = {c.clo_code: c for c in db.query(CLO).filter_by(course_id=course.id)}
    for o in db.query(CourseOutline).filter_by(course_id=course.id):
        content, lt, th, act, cl = D.CHAPTER_DETAIL[o.chapter_number]
        o.content, o.theory_hours, o.practice_hours, o.teaching_activities = content, lt, th, act
        o.clos = [clo_obj[x] for x in cl]
    syl = CourseSyllabus(course_id=course.id, version_no=1, status="approved", effective_semester_id=sem,
                         approved_by=admin.id, approved_at=datetime(2024, 8, 15), updated_by=admin.id, **D.SYLLABUS)
    for i, (code, name, method, timing, w, cl) in enumerate(D.SYL_ASSESS, 1):
        syl.assessments.append(SyllabusAssessment(component_code=code, name=name, method=method, timing=timing, weight_pct=w,
                                                  sort_order=i, clos=[clo_obj[x] for x in cl]))
    for i, (t, cit) in enumerate(D.SYL_REFS, 1):
        syl.references.append(SyllabusReference(ref_type=t, citation=cit, sort_order=i))
    db.add(syl)
    if not course.description:
        course.description = ("Học phần trình bày kiến trúc và hoạt động của hệ quản trị CSDL SQL Server: lập trình T-SQL, trigger, "
                              "giao tác và điều khiển đồng thời, chỉ mục và tối ưu truy vấn, bảo mật, sao lưu và phục hồi.")
    cs = ClassSection(course_id=course.id, semester_id=sem, lecturer_id=son.id, section_code="DBMS330284_01"); db.add(cs); db.flush()
    pw = hash_password("Sv@123456")
    demo_program = db.execute(text("SELECT id FROM programs WHERE code='KTDL-2026'")).scalar()
    for code, name in D.student_list(40):
        u = User(username=code, password_hash=pw, full_name=name, role="student"); db.add(u); db.flush()
        s = Student(user_id=u.id, student_code=code, full_name=name, class_name="22133A", program_id=demo_program); db.add(s); db.flush()
        db.add(Enrollment(class_section_id=cs.id, student_id=s.id))
    qids = []
    for ch, bloom, clo, content, opts, correct, _b in D.Q:
        q = Question(course_id=course.id, outline_id=outlines[ch], bloom_level_id=bloom, content=content, created_by=u_son.id)
        for i, o in enumerate(opts):
            q.options.append(QuestionOption(position=i + 1, opt_label=LABELS[i], content=o, is_correct=(i == correct)))
        q.clo_links.append(QuestionCLO(clo_id=clo_ids[clo], weight=1))
        db.add(q); db.flush(); qids.append(q.id)
    e1 = Exam(class_section_id=cs.id, exam_title="Kiểm tra quá trình (giấy)", assessment_type="process", exam_type="paper",
              exam_date=date(2024, 10, 15), duration_minutes=30, max_score=10, created_by=u_son.id)
    for i, qi in enumerate([0, 1, 2, 3, 5, 6, 7, 10, 11, 14], 1):
        e1.questions.append(ExamQuestion(question_id=qids[qi], order_index=i, points=1))
    e2 = Exam(class_section_id=cs.id, exam_title="Thi cuối kỳ (Moodle)", assessment_type="final", exam_type="online",
              exam_date=date(2025, 1, 8), duration_minutes=60, max_score=10, created_by=u_son.id)
    for i, qi in enumerate([4, 8, 9, 12, 13, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29], 1):
        e2.questions.append(ExamQuestion(question_id=qids[qi], order_index=i, points=0.5))
    db.add_all([e1, e2]); db.commit()
    cs2 = _seed_second_section(db, course, sem, son, clo_ids, u_son.id)
    print(f"Đã tạo dữ liệu minh họa: lớp HP {cs.section_code}, 40 SV, {len(qids)} câu hỏi, bài KT #{e1.id} (giấy) và #{e2.id} (Moodle); "
          f"lớp {cs2} (cùng GV, cùng môn) có bài nhập điểm.")


def _seed_second_section(db, course, sem, lecturer, clo_ids, user_id) -> str:
    from .services import manual
    cs = ClassSection(course_id=course.id, semester_id=sem, lecturer_id=lecturer.id, section_code="DBMS330284_02"); db.add(cs); db.flush()
    rng = random.Random(23)
    for i, (_, name) in enumerate(D.student_list(75)[40:]):
        s = Student(student_code=f"2213{101 + i:04d}", full_name=name, class_name="22133B", program_id=db.execute(text("SELECT id FROM programs WHERE code='KTDL-2026'")).scalar()); db.add(s); db.flush()
        db.add(Enrollment(class_section_id=cs.id, student_id=s.id))
    e = Exam(class_section_id=cs.id, exam_title="Bài tập lớn: thiết kế và cài đặt CSDL (tự luận)", assessment_type="process",
             exam_type="manual", exam_date=date(2024, 11, 20), max_score=10, status="Published", created_by=user_id)
    db.add(e); db.flush()
    items = [("Câu 1 – Mô hình hóa yêu cầu, lược đồ quan hệ", 3, {"CLO1": 1}), ("Câu 2 – Cài đặt ràng buộc, chỉ mục", 3, {"CLO2": 1}),
             ("Câu 3 – Thủ tục, trigger và giao tác", 4, {"CLO3": 0.5, "CLO4": 0.5})]
    manual.add_items(db, e, course.id, [{"title": t, "points": p, "clos": [{"clo_id": clo_ids[c], "weight": w} for c, w in m.items()]}
                                         for t, p, m in items], user_id)
    db.flush()
    qids = [q.question_id for q in sorted(e.questions, key=lambda q: q.order_index)]
    rows = []
    for k, (sid,) in enumerate(db.execute(text("SELECT student_id FROM enrollments WHERE class_section_id=:c ORDER BY student_id"), {"c": cs.id})):
        if k in (5, 21):
            rows.append({"student_id": sid, "absent": True, "scores": {}}); continue
        ab = rng.gauss(0.68, 0.18)
        rows.append({"student_id": sid, "scores": {str(q): round(max(0, min(p, p * (ab + rng.gauss(0, 0.12)))) * 4) / 4
                                                   for q, (_, p, _m) in zip(qids, items)}})
    manual.save_grades(db, e, rows)
    results.analyze_exam(db, e.id)
    return cs.section_code


def _abilities(n: int, seed: int = 7) -> list[float]:
    rng = random.Random(seed)
    return [rng.gauss(0.75, 0.9) for _ in range(n)]


def _answer(rng: random.Random, theta: float, b: float, n_opts: int, correct: int, trap: bool) -> int | None:
    if rng.random() < 0.03:
        return None
    p = 1 / (1 + math.exp(-1.7 * (theta - b)))
    if trap:
        if theta > 0.8 and rng.random() < 0.92:
            return 0
    if rng.random() < p:
        return correct
    wrong = [i for i in range(n_opts) if i != correct]
    return rng.choice(wrong)


QUIZ_TIME_LIMIT = 45 * 60
RAPID_GUESSERS = (16, 17)
IDLE_UNTIL_TIMEOUT = (5, 22)


def timing_plan(trng: random.Random, i: int, n_answered: int, limit: int = QUIZ_TIME_LIMIT, last_attempt: bool = True):
    t, offs = 0.0, []
    if last_attempt and i in RAPID_GUESSERS:
        for _ in range(n_answered):
            t += trng.uniform(1.5, 4.0); offs.append(round(t))
        return offs, round(t + trng.uniform(5, 20)), "chon_dai"
    if last_attempt and i in IDLE_UNTIL_TIMEOUT:
        for _ in range(n_answered):
            t += trng.uniform(10, 25); offs.append(round(t))
        return offs, limit, "treo_may"
    gaps = [min(300.0, max(12.0, trng.lognormvariate(math.log(70), 0.5))) for _ in range(n_answered)]
    scale = min(1.0, limit * 0.85 / max(1.0, sum(gaps)))
    for g in gaps:
        t += g * scale; offs.append(round(t))
    return offs, min(limit - 30, round(t + trng.uniform(20, 240))), "binh_thuong"


def simulate_moodle() -> None:
    conn = _raw_conn(); cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=%s AND table_name=%s",
                (settings.moodle_db_name, f"{settings.moodle_prefix}config"))
    if cur.fetchone()[0]:
        conn.close()
        raise SystemExit(f"CSDL `{settings.moodle_db_name}` là Moodle thật – đặt MOODLE_DB_NAME khác để chạy mô phỏng.")
    cur.execute(f"DROP DATABASE IF EXISTS `{settings.moodle_db_name}`")
    cur.execute(f"CREATE DATABASE `{settings.moodle_db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"); conn.close()
    run_sql_file(DB_DIR / "00_moodle_subset_for_test.sql", settings.moodle_db_name)
    db = SessionLocal()
    exam = db.query(Exam).filter_by(exam_type="online").order_by(Exam.id).first()
    studs = db.execute(text("""SELECT s.student_code, s.full_name FROM enrollments e JOIN students s ON s.id=e.student_id
                               WHERE e.class_section_id=:cs ORDER BY s.student_code"""), {"cs": exam.class_section_id}).fetchall()
    theta = _abilities(len(studs))
    rng = random.Random(99)
    conn = _raw_conn(settings.moodle_db_name); cur = conn.cursor()
    cur.execute("SET SESSION sql_mode=''")
    cur.execute("INSERT INTO mdl_course (id, category, fullname, shortname, summary) VALUES (50,1,'Hệ quản trị CSDL','DBMS330284_01','')")
    cur.execute("INSERT INTO mdl_context (id, contextlevel, instanceid, path, depth) VALUES (70,50,50,'/1/70',2)")
    cur.execute("INSERT INTO mdl_role (id,name,shortname,description,sortorder,archetype) VALUES (3,'','editingteacher','',3,'editingteacher'),(5,'','student','',5,'student')")
    cur.execute("INSERT INTO mdl_enrol (id, enrol, status, courseid) VALUES (60,'manual',0,50)")
    for i, (code, name) in enumerate(studs):
        uid = 100 + i
        last, first = name.rsplit(" ", 1)
        cur.execute("INSERT INTO mdl_user (id, username, idnumber, firstname, lastname, email, deleted, description) VALUES (%s,%s,'',%s,%s,%s,0,'')",
                    (uid, code, first, last, f"{code}@student.hcmute.edu.vn"))
        cur.execute("INSERT INTO mdl_user_enrolments (status, enrolid, userid) VALUES (0,60,%s)", (uid,))
        cur.execute("INSERT INTO mdl_role_assignments (roleid, contextid, userid) VALUES (5,70,%s)", (uid,))
    cur.execute("INSERT INTO mdl_user (id, username, idnumber, firstname, lastname, email, deleted, description) VALUES (99,'gv.son','','Sơn','Nguyễn Thành','son@hcmute.edu.vn',0,'')")
    cur.execute("INSERT INTO mdl_question_categories (id,name,contextid,info,stamp,parent) VALUES (80,'Thi cuối kỳ',70,'','s',0)")
    pexam = db.query(Exam).filter_by(exam_type="paper").order_by(Exam.id).first()
    qmap, ans_ids = {}, {}
    next_ans = 5000
    allq = {eq.question_id: eq.question for eq in list(exam.questions) + list(pexam.questions)}
    for k, q in enumerate(allq.values()):
        be, mq = 300 + k, 1000 + k
        cur.execute("INSERT INTO mdl_question_bank_entries (id, questioncategoryid, idnumber) VALUES (%s,80,%s)", (be, f"QB-{q.id}"))
        cur.execute("INSERT INTO mdl_question (id,name,questiontext,generalfeedback,qtype,stamp) VALUES (%s,%s,%s,'','multichoice',%s)",
                    (mq, f"QB-{q.id}", q.content, f"st{mq}"))
        cur.execute("INSERT INTO mdl_question_versions (questionbankentryid, version, questionid, status) VALUES (%s,1,%s,'ready')", (be, mq))
        cur.execute("INSERT INTO mdl_qtype_multichoice_options (questionid, single, correctfeedback, partiallycorrectfeedback, incorrectfeedback) "
                    "VALUES (%s,1,'','','')", (mq,))
        ids = []
        for o in sorted(q.options, key=lambda o: o.position):
            cur.execute("INSERT INTO mdl_question_answers (id, question, answer, fraction, feedback) VALUES (%s,%s,%s,%s,'')",
                        (next_ans, mq, o.content, 1 if o.is_correct else 0)); ids.append(next_ans); next_ans += 1
        qmap[q.id] = mq; ans_ids[q.id] = ids
    cur.execute("INSERT INTO mdl_quiz (id, course, name, intro, grade, sumgrades, timelimit, overduehandling) "
                "VALUES (900,50,'Thi cuối kỳ HQTCSDL','',10,10,%s,'autosubmit')", (QUIZ_TIME_LIMIT,))
    meta = {c: (b, corr) for ch, bl, clo, c, opts, corr, b in D.Q}
    trap_content = D.Q[D.TRAP_QUESTION_INDEX][3]
    step = 100000
    t0 = int(datetime(2025, 1, 8, 7, 30).timestamp())
    trng = random.Random(4242)
    for i, (code, name) in enumerate(studs):
        if i in (3, 29):
            continue
        uid, usage = 100 + i, 7000 + i
        attempts = 2 if i % 13 == 0 else 1
        for att_no in range(1, attempts + 1):
            usage_id = usage * 10 + att_no
            cur.execute("INSERT INTO mdl_question_usages (id, contextid, component, preferredbehaviour) VALUES (%s,70,'mod_quiz','deferredfeedback')", (usage_id,))
            tstart = t0 + att_no * 4000
            cur.execute("""INSERT INTO mdl_quiz_attempts (quiz, userid, attempt, uniqueid, layout, preview, state, timestart, timefinish, sumgrades)
                           VALUES (900,%s,%s,%s,'',0,'finished',%s,%s,0)""", (uid, att_no, usage_id, tstart, tstart))
            qa_id = cur.lastrowid; sumgrades = 0.0
            answer_steps = []
            for slot, eq in enumerate(exam.questions, 1):
                q = eq.question
                b, corr = meta[q.content]
                ids = ans_ids[q.id][:]
                order = ids[:]; rng.shuffle(order)
                pick = _answer(rng, theta[i] - (0.4 if att_no < attempts else 0), b, len(ids), corr, q.content == trap_content)
                cur.execute("""INSERT INTO mdl_question_attempts (questionusageid, slot, behaviour, questionid, maxmark, minfraction, flagged,
                               questionsummary, rightanswer, responsesummary, timemodified) VALUES (%s,%s,'deferredfeedback',%s,0.5,0,0,'','','',0)""",
                            (usage_id, slot, qmap[q.id]))
                qa = cur.lastrowid
                cur.execute("INSERT INTO mdl_question_attempt_steps (id, questionattemptid, sequencenumber, state, timecreated) VALUES (%s,%s,0,'todo',0)", (step, qa))
                cur.execute("INSERT INTO mdl_question_attempt_step_data (attemptstepid, name, value) VALUES (%s,'_order',%s)", (step, ",".join(map(str, order))))
                step += 1
                if pick is not None:
                    cur.execute("INSERT INTO mdl_question_attempt_steps (id, questionattemptid, sequencenumber, state, timecreated) VALUES (%s,%s,1,'complete',0)", (step, qa))
                    cur.execute("INSERT INTO mdl_question_attempt_step_data (attemptstepid, name, value) VALUES (%s,'answer',%s)", (step, str(order.index(ids[pick]))))
                    answer_steps.append((step, qa, len(ids), order.index(ids[pick])))
                    step += 1
                    if pick == corr:
                        sumgrades += 0.5
            offs, finish, kind = timing_plan(trng, i, len(answer_steps), last_attempt=att_no == attempts)
            for (st, qa, nopt, idx), off in zip(answer_steps, offs):
                if kind == "binh_thuong" and trng.random() < 0.12 and off > 20:
                    cur.execute("UPDATE mdl_question_attempt_steps SET sequencenumber=2 WHERE id=%s", (st,))
                    cur.execute("INSERT INTO mdl_question_attempt_steps (id, questionattemptid, sequencenumber, state, timecreated) VALUES (%s,%s,1,'complete',%s)",
                                (step, qa, tstart + off - trng.randint(5, 15)))
                    cur.execute("INSERT INTO mdl_question_attempt_step_data (attemptstepid, name, value) VALUES (%s,'answer',%s)",
                                (step, str((idx + 1) % nopt)))
                    step += 1
                    off += trng.randint(30, 400) if trng.random() < 0.5 else 0
                cur.execute("UPDATE mdl_question_attempt_steps SET timecreated=%s WHERE id=%s", (tstart + min(off, finish), st))
            cur.execute("UPDATE mdl_question_attempt_steps s JOIN mdl_question_attempts q ON q.id=s.questionattemptid SET s.timecreated=%s "
                        "WHERE q.questionusageid=%s AND s.sequencenumber=0", (tstart, usage_id))
            cur.execute("UPDATE mdl_quiz_attempts SET sumgrades=%s, timefinish=%s WHERE id=%s", (sumgrades, tstart + finish, qa_id))
    cur.execute("INSERT INTO mdl_question_usages (id, contextid, component, preferredbehaviour) VALUES (999999,70,'mod_quiz','deferredfeedback')")
    cur.execute("INSERT INTO mdl_quiz_attempts (quiz, userid, attempt, uniqueid, layout, preview, state, timestart, timefinish) VALUES (900,99,1,999999,'',1,'finished',%s,%s)", (t0, t0 + 60))
    _simulate_offlinequiz(cur, pexam, studs, qmap, ans_ids, meta, step + 1000, t0)
    _simulate_materials(cur, t0)
    conn.close()
    exam.moodle_quiz_id = 900; pexam.moodle_offlinequiz_id = 910; db.commit()
    print("Cài cầu nối:", moodle.install_bridge(), "câu lệnh")
    for e in (pexam, exam):
        print(f"Đồng bộ bài #{e.id}:", moodle.sync_exam(db, e.id))
        print("Phân tích:", results.analyze_exam(db, e.id))


def _simulate_materials(cur, t0: int) -> None:
    now = int(datetime.now().timestamp())
    cur.execute("INSERT INTO mdl_modules (id, name) VALUES (17,'resource'),(8,'folder')")
    cur.execute("INSERT INTO mdl_course_sections (id, course, section, name, visible) VALUES "
                "(500,50,1,'Chương 1. Tổng quan',1),(501,50,2,'Kiểm tra',1)")
    cur.execute("INSERT INTO mdl_resource (id, course, name, revision, timemodified) VALUES "
                "(300,50,'Slide Chương 1 - Tổng quan CSDL',3,%s),(301,50,'Đề ôn tập giữa kỳ',1,%s),"
                "(302,50,'Slide bản nháp',1,%s),(303,50,'Đáp án đề thi giữa kỳ',1,%s),"
                "(304,50,'Slide Chương 2 - Mô hình quan hệ',1,%s),(305,50,'Bài đọc thêm',1,%s)", (t0,) * 6)
    cur.execute("INSERT INTO mdl_folder (id, course, name, revision, timemodified) VALUES (310,50,'Tài liệu tham khảo',2,%s)",
                (t0,))
    cur.execute("INSERT INTO mdl_course_modules (id, course, module, instance, section, visible) VALUES "
                "(800,50,17,300,500,1),(801,50,17,301,501,1),(802,50,17,302,500,0),(810,50,8,310,500,1)")
    cur.execute("INSERT INTO mdl_course_modules (id, course, module, instance, section, visible, availability) VALUES "
                "(803,50,17,303,501,1,%s),(804,50,17,304,500,1,%s),(805,50,17,305,500,1,%s)",
                ('{"op":"&","c":[{"type":"date","d":">=","t":%d}],"showc":[true]}' % (now + 86400 * 30),
                 '{"op":"&","c":[{"type":"date","d":">=","t":%d}],"showc":[true]}' % (now - 86400 * 7),
                 '{"op":"&","c":[{"type":"completion","cm":800,"e":1}],"showc":[true]}'))
    cur.execute("INSERT INTO mdl_context (id, contextlevel, instanceid, path, depth) VALUES "
                "(1800,70,800,'/1/70/1800',3),(1801,70,801,'/1/70/1801',3),(1802,70,802,'/1/70/1802',3),"
                "(1810,70,810,'/1/70/1810',3),(1803,70,803,'/1/70/1803',3),(1804,70,804,'/1/70/1804',3),"
                "(1805,70,805,'/1/70/1805',3)")
    files = [(1800, "mod_resource", "/", ".", 0, None), (1800, "mod_resource", "/", "slide_ch1.pdf", 524288, "application/pdf"),
             (1801, "mod_resource", "/", "de_on_tap_giua_ky.pdf", 120000, "application/pdf"),
             (1802, "mod_resource", "/", "nhap.pdf", 1000, "application/pdf"),
             (1810, "mod_folder", "/", "giao_trinh csdl.pdf", 2097152, "application/pdf"),
             (1810, "mod_folder", "/bai_tap/", "bai_tap_ch1.docx", 30000,
              "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
             (1803, "mod_resource", "/", "dap_an_giua_ky.pdf", 80000, "application/pdf"),
             (1804, "mod_resource", "/", "slide_ch2.pdf", 400000, "application/pdf"),
             (1805, "mod_resource", "/", "bai_doc_them.pdf", 90000, "application/pdf")]
    for i, (ctx, comp, path, name, size, mime) in enumerate(files):
        cur.execute("INSERT INTO mdl_files (contenthash, pathnamehash, contextid, component, filearea, itemid, filepath, filename,"
                    " filesize, mimetype, timemodified, sortorder) VALUES (%s,%s,%s,%s,'content',0,%s,%s,%s,%s,%s,%s)",
                    (("da39a3ee5e6b4b0d3255bfef95601890afd80709" if name == "." else f"{i:02d}" + "ab" * 19),
                     f"{i:040d}", ctx, comp, path, name, size, mime, t0 + i, 1 if name != "." else 0))


def _simulate_offlinequiz(cur, pexam, studs, qmap, ans_ids, meta, step, t0) -> None:
    rng = random.Random(11)
    theta = _abilities(len(studs))
    cur.execute("""INSERT INTO mdl_offlinequiz (id, course, name, intro, grade, numgroups, shufflequestions, shuffleanswers, docscreated)
                   VALUES (910, 50, %s, '', 10, 2, 1, 1, 1)""", (pexam.exam_title,))
    layouts = {}
    for g in (1, 2):
        cur.execute("INSERT INTO mdl_offlinequiz_groups (id, offlinequizid, groupnumber, sumgrades, numberofpages, templateusageid) VALUES (%s,910,%s,10,1,0)",
                    (90 + g, g))
        eqs = list(pexam.questions); rng.shuffle(eqs)
        layouts[g] = [(eq, rng.sample(ans_ids[eq.question_id], len(ans_ids[eq.question_id]))) for eq in eqs]
    t1 = int(datetime(2024, 10, 15, 9, 0).timestamp())

    def result(uid, g, picks, status, when):
        nonlocal step
        usage = 60000 + uid * 10 + (1 if status == 'complete' else 2) + (5 if when < t1 else 0)
        cur.execute("INSERT INTO mdl_question_usages (id, contextid, component, preferredbehaviour) VALUES (%s,70,'mod_offlinequiz','immediatefeedback')", (usage,))
        total = 0.0
        for slot, ((eq, order), pick) in enumerate(zip(layouts[g], picks), 1):
            cur.execute("""INSERT INTO mdl_question_attempts (questionusageid, slot, behaviour, questionid, maxmark, minfraction, flagged,
                           questionsummary, rightanswer, responsesummary, timemodified) VALUES (%s,%s,'immediatefeedback',%s,%s,0,0,'','','',0)""",
                        (usage, slot, qmap[eq.question_id], float(eq.points)))
            qa = cur.lastrowid
            cur.execute("INSERT INTO mdl_question_attempt_steps (id, questionattemptid, sequencenumber, state, timecreated) VALUES (%s,%s,0,'todo',0)", (step, qa))
            cur.execute("INSERT INTO mdl_question_attempt_step_data (attemptstepid, name, value) VALUES (%s,'_order',%s)", (step, ",".join(map(str, order))))
            step += 1
            if pick is not None:
                cur.execute("INSERT INTO mdl_question_attempt_steps (id, questionattemptid, sequencenumber, state, timecreated) VALUES (%s,%s,1,'complete',0)", (step, qa))
                cur.execute("INSERT INTO mdl_question_attempt_step_data (attemptstepid, name, value) VALUES (%s,'answer',%s)",
                            (step, str(order.index(ans_ids[eq.question_id][pick]))))
                step += 1
                if pick == meta[eq.question.content][1]:
                    total += float(eq.points)
        cur.execute("""INSERT INTO mdl_offlinequiz_results (offlinequizid, offlinegroupid, userid, sumgrades, usageid, teacherid, attendant,
                       status, timestart, timefinish, timemodified) VALUES (910,%s,%s,%s,%s,99,'scanonly',%s,%s,%s,%s)""",
                    (90 + g, uid, total if status == 'complete' else None, usage, status, when, when, when))

    for k, _ in enumerate(studs):
        if k in (5, 17):
            continue
        g = 1 if k % 2 == 0 else 2
        picks = [_answer(rng, theta[k], meta[eq.question.content][0], len(order), meta[eq.question.content][1], False)
                 for eq, order in layouts[g]]
        if k == 1:
            result(100 + k, g, [0] * len(picks), 'complete', t1 - 3600)
        result(100 + k, g, picks, 'complete', t1)
        if k == 2:
            result(100 + k, g, [None] * len(picks), 'partial', t1 + 60)


PAPER_PICKS = Path(__file__).resolve().parents[2] / "tools" / "moodle_e2e" / "lua_chon_bai_giay.json"


def cham_bai_giay_tren_he_thong(exam_id: int | None = None, picks: dict | None = None, n_versions: int = 2, seed: int = 20261127) -> dict:
    import json
    import cv2
    import fitz
    import numpy as np
    from fastapi.testclient import TestClient
    from .main import app
    from .routers.paper_exam import _sheet_opts
    from .security import create_token
    from .services import paper as P

    picks = picks if picks is not None else json.loads(PAPER_PICKS.read_text(encoding="utf-8"))
    db = SessionLocal()
    exam = db.get(Exam, exam_id) if exam_id else db.query(Exam).filter_by(exam_type="paper").order_by(Exam.id).first()
    exam_id = exam.id
    hdr = {"Authorization": "Bearer " + create_token(exam.class_section.lecturer.user_id, "lecturer")}
    studs = [r[0] for r in db.execute(text("""SELECT s.student_code FROM enrollments e JOIN students s ON s.id=e.student_id
                                              WHERE e.class_section_id=:c ORDER BY s.student_code"""), {"c": exam.class_section_id})]
    db.execute(text("DELETE FROM exam_attempts WHERE exam_id=:e"), {"e": exam_id})
    db.execute(text("DELETE FROM scan_sheets WHERE exam_id=:e"), {"e": exam_id})
    exam.moodle_offlinequiz_id = None
    exam.status = "Draft" if exam.status in ("Synced", "Analyzed") else exam.status
    exam.publish_flag = False
    db.commit()
    c = TestClient(app)
    r = c.post(f"/api/exams/{exam_id}/paper/versions", headers=hdr, json={"n_versions": n_versions, "seed": seed})
    assert r.status_code == 200, r.text
    versions = c.get(f"/api/exams/{exam_id}/paper", headers=hdr).json()["versions"]
    opt_order = {}
    for q in db.query(Question).filter(Question.id.in_([eq.question_id for eq in exam.questions])).all():
        opt_order[q.id] = [o.id for o in sorted(q.options, key=lambda o: o.position)]
    label_of = {v["version_code"]: {(q["question_id"], o["option_id"]): o["label"] for q in v["questions"] for o in q["options"]} for v in versions}
    pos_of = {v["version_code"]: {q["question_id"]: q["position"] for q in v["questions"]} for v in versions}

    def fill(code: str, vcode: str, chosen: dict) -> dict:
        ans = {}
        for qid, pos in pos_of[vcode].items():
            pk = chosen.get(qid)
            ans[pos] = "" if pk is None else label_of[vcode][(qid, opt_order[qid][pk])]
        return {"student": code, "version": vcode, "answers": ans}

    plan = []
    for k, code in enumerate(studs):
        if code not in picks:
            continue
        vcode = versions[0 if k % 2 == 0 else 1]["version_code"] if n_versions > 1 else versions[0]["version_code"]
        final = {int(q): (None if v is None else ord(v) - 65) for q, v in picks[code].items()}
        if k == 1:
            plan.append((code, vcode, {qid: 0 for qid in pos_of[vcode]}, "lan1", 0))
        plan.append((code, vcode, final, "", k))
    o = _sheet_opts(db, exam)
    pdf = fitz.open(stream=P.sheet_pdf(o, prefills=[fill(code, vc, ch) for code, vc, ch, _t, _k in plan]), filetype="pdf")
    files = []
    for (code, vc, ch, tag, k), page in zip(plan, pdf):
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), colorspace=fitz.csGRAY)
        img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width).copy()
        if k % 3 == 1:
            h, w = img.shape
            img = cv2.warpAffine(img, cv2.getRotationMatrix2D((w / 2, h / 2), 2.5, 0.96), (w, h), borderValue=120)
        files.append(("files", (f"phieu_{code}{'_' + tag if tag else ''}.jpg", cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 88])[1].tobytes(), "image/jpeg")))
    saved = review = errors = 0
    for i in range(0, len(files), 10):
        r = c.post(f"/api/exams/{exam_id}/scan/save", headers=hdr, files=files[i:i + 10])
        assert r.status_code == 200, r.text
        j = r.json(); saved += j["saved"]; review += j["review"]; errors += j["errors"]
    fin = c.post(f"/api/exams/{exam_id}/scan/finish", headers=hdr, json={"mark_absent": True, "analyze": True})
    assert fin.status_code == 200, fin.text
    db.commit()
    got = {(r[0], r[1]): r[2] for r in db.execute(text("""SELECT s.student_code, r.question_id, o.position - 1 FROM item_level_results r
                  JOIN exam_attempts a ON a.id=r.attempt_id JOIN students s ON s.id=a.student_id
                  LEFT JOIN question_options o ON o.id=r.selected_option_id WHERE a.exam_id=:e AND a.status='finished'"""), {"e": exam_id})}
    want = {(code, int(q)): (None if v is None else ord(v) - 65) for code, pk in picks.items() for q, v in pk.items()}
    bad = [k for k in want if got.get(k) != want[k]]
    n_abs = db.execute(text("SELECT COUNT(*) FROM exam_attempts WHERE exam_id=:e AND status='absent'"), {"e": exam_id}).scalar()
    out = {"bai_thi": exam_id, "ma_de": [v["version_code"] for v in versions], "phieu_quet": len(files), "phieu_da_cham": saved,
           "phieu_cho_xu_ly": review, "phieu_loi": errors, "sv_vang": n_abs, "lech_phuong_an_so_voi_phieu_to": len(bad),
           "phan_tich": fin.json().get("analysis")}
    db.close()
    assert not bad and not review and not errors and n_abs == len(studs) - len(picks), out
    return out


def _tao_admin_tu_moi_truong() -> None:
    import os
    mat_khau = os.getenv("ADMIN_PASSWORD", "")
    if len(mat_khau) < 12:
        return
    db = SessionLocal()
    try:
        if db.query(User).filter_by(role="admin").count():
            return
        db.add(User(username=os.getenv("ADMIN_USERNAME", "admin"), password_hash=hash_password(mat_khau),
                    full_name=os.getenv("ADMIN_FULL_NAME", "Quản trị hệ thống"), role="admin"))
        db.commit()
        print("Đã tạo tài khoản quản trị từ biến môi trường.")
    finally:
        db.close()


def bootstrap() -> None:
    import os, time
    for _ in range(60):
        try:
            _raw_conn().close(); break
        except pymysql.err.OperationalError:
            print("Chờ MySQL…"); time.sleep(3)
    conn = _raw_conn(); cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=%s AND table_name='exams'", (settings.app_db_name,))
    fresh = cur.fetchone()[0] == 0; conn.close()
    if fresh:
        init_db()
        if os.getenv("DEMO_DATA", "0") == "1":
            seed_demo()
    _tao_admin_tu_moi_truong()
    if moodle.moodle_available():
        print("Cài cầu nối Moodle:", moodle.install_bridge(), "câu lệnh")
    else:
        print(f"Chưa thấy CSDL Moodle `{settings.moodle_db_name}` – cài cầu nối sau tại trang Kết nối Moodle.")


def _install_bridge() -> None:
    from . import migrate
    migrate.upgrade_schema()
    print(moodle.install_bridge(), "câu lệnh" + ("" if moodle.offlinequiz_available()
          else " (Moodle chưa có Offline Quiz: phần bài thi giấy sẽ được cài khi chạy hệ thống sau bước 3)"))


def kiem_tra_ket_qua() -> None:
    from .models import Exam
    from .services import lms
    db = SessionLocal()
    for e in db.query(Exam).filter_by(status="Analyzed").order_by(Exam.id).all():
        rows = [r for r in lms.student_results(db, e.id) if r["status"] == "finished"]
        n = len(rows)
        has = lambda k: sum(1 for r in rows if r["data"].get(k))
        ready = db.execute(text("SELECT COUNT(*) FROM section_materials WHERE class_section_id=:c AND status='ready'"),
                           {"c": e.class_section_id}).scalar()
        clo_rows = db.execute(text("""SELECT COUNT(*) FROM attempt_clo_results r JOIN exam_attempts a ON a.id=r.attempt_id
                                      WHERE a.exam_id=:e"""), {"e": e.id}).scalar()
        print(f"Bai {e.id} '{e.exam_title}' lop {e.class_section_id}: cong bo={int(bool(e.publish_flag))}, "
              f"moodle_course={e.class_section.moodle_course_id}, quiz={e.moodle_quiz_id}, SV={n}, "
              f"attempt_clo_results={clo_rows}, co CLO={has('clos')}, co chuong={has('chapters')}, "
              f"co cau sai={has('wrong')}, co hoc lieu={has('materials')}, hoc lieu san sang cua lop={ready}")


def kiem_tra_gan_clo_pi() -> None:
    db = SessionLocal()
    rows = db.execute(text("""
        SELECT co.course_code, c.clo_code, l.program_id, l.plo_code, p.pi_code,
               EXISTS(SELECT 1 FROM pi_courses x WHERE x.pi_id=p.id AND x.course_id=c.course_id) AS in_matrix
        FROM clo_pi_mapping m JOIN clos c ON c.id=m.clo_id JOIN courses co ON co.id=c.course_id
        JOIN performance_indicators p ON p.id=m.pi_id JOIN plos l ON l.id=p.plo_id
        ORDER BY co.course_code, l.program_id, c.clo_code""")).all()
    bad = [r for r in rows if not r.in_matrix]
    for r in bad:
        print(f"{r.course_code} {r.clo_code} -> {r.plo_code}/{r.pi_code} (chuong trinh {r.program_id}): PI khong nam trong ma tran PI-hoc phan")
    print(f"Tong {len(rows)} lien ket CLO-PI, lech ma tran: {len(bad)}")


def dong_bo_hoc_lieu() -> None:
    from .models import ClassSection
    from .services.rag import index, sync
    db = SessionLocal()
    for cs in db.query(ClassSection).filter(ClassSection.moodle_course_id.isnot(None)).order_by(ClassSection.id).all():
        try:
            out = sync.sync_section(db, cs, None)
            db.commit()
            res = index.index_pending(db, cs.id)
            print(f"Lop {cs.id}: dong bo {({k: len(v) for k, v in out.items() if v})}, nap {res}")
        except Exception as ex:
            db.rollback()
            print(f"Lop {cs.id}: LOI {ex}")


def day_ket_qua() -> None:
    from .models import Exam
    from .services import lms
    db = SessionLocal()
    for e in db.query(Exam).filter_by(status="Analyzed", publish_flag=True).order_by(Exam.id).all():
        if not e.class_section.moodle_course_id:
            continue
        try:
            print(f"Bai {e.id}:", lms.push_results(db, e))
        except Exception as ex:
            print(f"Bai {e.id}: LOI {ex}")


def do_lien_quan_hoc_lieu() -> None:
    from collections import Counter, defaultdict
    from .database import SessionLocal
    from .models import ClassSection, MaterialPassage, SectionMaterial
    from .services.rag import relevance
    from .services.rag.search import tokens
    with SessionLocal() as db:
        for cs in db.query(ClassSection).all():
            terms = relevance.fingerprint(db, cs.course_id)
            for m in db.query(SectionMaterial).filter_by(class_section_id=cs.id, status="ready"):
                pages = defaultdict(set)
                for pid, title, body in db.query(MaterialPassage.page_id, MaterialPassage.title, MaterialPassage.body).filter_by(material_id=m.id):
                    pages[pid].update(tokens(f"{title} {body}"))
                hits = [p & terms for p in pages.values()]
                n = max(len(hits), 1)
                share = " ".join(f">={k}:{sum(len(h) >= k for h in hits) / n:.0%}" for k in (1, 2, 3, 4, 6))
                top = Counter(t for h in hits for t in h).most_common(8)
                print(f"Lop {cs.section_code} #{m.id} {m.title} ({len(hits)} trang, {len(terms)} thuat ngu): {share}")
                print("   hay gap:", ", ".join(f"{t}({c})" for t, c in top))


def chuan_bi_rag() -> None:
    from . import migrate
    from .config import settings
    from .models import ClassSection, SectionMaterial
    from .services.rag import explain, semantic
    try:
        done = migrate.upgrade_schema()
        print("CSDL:", "; ".join(done) if done else "da cap nhat")
    except Exception as ex:
        print(f"[!] Khong ket noi duoc CSDL ({ex}) - bat MySQL trong XAMPP roi chay lai")
        return
    if semantic.enabled():
        print(f"Embedding: BAT ({semantic.model_name()}), cong cos >= {settings.rag_min_similarity}")
        db = SessionLocal()
        try:
            ids = [i for (i,) in db.query(SectionMaterial.class_section_id).filter_by(status="ready").distinct()]
            n = 0
            for cs_id in ids:
                n += semantic.embed_missing(db, cs_id) or 0
            print(f"  Tinh vector cho {n} doan hoc lieu moi ({len(ids)} lop co hoc lieu)")
        finally:
            db.close()
    else:
        print("Embedding: TAT - goi y chi dung BM25 + cong tu khoa (de goi y sai trang)")
    st = explain.status()
    if not st["enabled"]:
        print("Ollama (sinh loi giai thich): TAT trong cau hinh")
    elif st["available"]:
        print(f"Ollama (sinh loi giai thich): SAN SANG ({st['model']})")
    else:
        print(f"Ollama (sinh loi giai thich): CHUA CHAY ({st['model']}) - SV van nhan danh sach trang")


def main(argv: list[str]) -> None:
    cmds = {"kiem-tra-ket-qua": kiem_tra_ket_qua, "dong-bo-hoc-lieu": dong_bo_hoc_lieu, "kiem-tra-gan-clo-pi": kiem_tra_gan_clo_pi, "day-ket-qua": day_ket_qua, "do-lien-quan-hoc-lieu": do_lien_quan_hoc_lieu, "bootstrap": bootstrap, "init-db": init_db, "seed-demo": seed_demo, "seed-kho-du-lieu": seed_kho_du_lieu,
            "simulate-moodle": simulate_moodle, "cham-bai-giay": lambda: print(cham_bai_giay_tren_he_thong()), "install-bridge": _install_bridge, "chuan-bi-rag": chuan_bi_rag}
    if len(argv) < 2 or argv[1] not in cmds:
        print(__doc__); sys.exit(1)
    cmds[argv[1]]()


if __name__ == "__main__":
    main(sys.argv)
