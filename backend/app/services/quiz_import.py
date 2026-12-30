import re
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import text, bindparam
from sqlalchemy.exc import IntegrityError

from ..models import ClassSection, Exam, ExamQuestion, Question
from . import qsync
from .moodle import _t


def discover(db, course, quiz_id=None):
    rows = db.execute(text(f"""
        SELECT q.id, q.name, q.grade, q.timeopen, q.timeclose, q.timelimit,
            (SELECT COUNT(*) FROM {_t('quiz_slots')} s WHERE s.quizid=q.id) AS slots,
            (SELECT COUNT(DISTINCT a.userid) FROM {_t('quiz_attempts')} a
             WHERE a.quiz=q.id AND a.preview=0 AND a.state='finished') AS submitted
        FROM {_t('quiz')} q
        JOIN {_t('course_modules')} cm ON cm.instance=q.id AND cm.course=q.course
        JOIN {_t('modules')} m ON m.id=cm.module AND m.name='quiz'
        WHERE q.course=:course AND cm.deletioninprogress=0
          AND (:qid IS NULL OR q.id=:qid)
          AND NOT EXISTS (SELECT 1 FROM exams e WHERE e.moodle_quiz_id=q.id)
        ORDER BY q.id DESC"""), {"course": course, "qid": quiz_id})
    return [dict(r) for r in rows.mappings()]


def questions(db, quiz):
    slots = db.execute(text(f"""
        SELECT s.slot, s.maxmark, b.idnumber, v.questionid, q.questiontext, opts.single
        FROM {_t('quiz_slots')} s
        LEFT JOIN {_t('question_references')} r ON r.itemid=s.id AND r.component='mod_quiz' AND r.questionarea='slot'
        LEFT JOIN {_t('question_bank_entries')} b ON b.id=r.questionbankentryid
        LEFT JOIN {_t('question_versions')} v ON v.questionbankentryid=b.id AND v.status='ready'
            AND v.version=COALESCE(r.version,(SELECT MAX(v2.version) FROM {_t('question_versions')} v2
                WHERE v2.questionbankentryid=b.id AND v2.status='ready'))
        LEFT JOIN {_t('question')} q ON q.id=v.questionid AND q.qtype='multichoice' AND q.parent=0
        LEFT JOIN {_t('qtype_multichoice_options')} opts ON opts.questionid=q.id
        WHERE s.quizid=:quiz ORDER BY s.slot"""), {"quiz": quiz["id"]}).mappings().all()
    if not slots or len(slots) != quiz["slots"]:
        raise HTTPException(422, "Quiz chưa có đề cố định. Kiểm tra lại các câu trên Moodle.")
    ids = [s.questionid for s in slots]
    if not all(s.single and s.questionid for s in slots):
        raise HTTPException(422, "Chỉ nhận đề cố định gồm các câu trắc nghiệm một đáp án. Kiểm tra câu ngẫu nhiên hoặc loại câu khác.")
    if len(set(ids)) != len(ids):
        raise HTTPException(422, "Đề có câu trùng. Kiểm tra lại Quiz.")
    answers = {i: [] for i in ids}
    for a in db.execute(text(f"""SELECT question, answer, fraction FROM {_t('question_answers')}
        WHERE question IN :ids ORDER BY id""").bindparams(bindparam("ids", expanding=True)), {"ids": ids}):
        answers[a.question].append({"text": a.answer, "fraction": float(a.fraction)})
    for s in slots:
        opts = answers[s.questionid]
        if (not 2 <= len(opts) <= 10 or sum(a["fraction"] == 1 for a in opts) != 1
                or any(a["fraction"] not in (0, 1) for a in opts)
                or not qsync.norm(s.questiontext) or any(not qsync.norm(a["text"]) for a in opts)
                or re.search(r'<(?:img|audio|video|math)\b', ' '.join([s.questiontext]+[a["text"] for a in opts]), re.I)):
            raise HTTPException(422, f"Câu {s.slot}: cần 2–10 phương án văn bản và đúng một đáp án trọn điểm.")
        if not 0 < s.maxmark < 1000 or s.maxmark != s.maxmark.quantize(Decimal('0.01')):
            raise HTTPException(422, f"Điểm câu {s.slot} không phù hợp với thang điểm hệ thống.")
    return slots, answers


def bring_in(db, cs, quiz_id, kind, user):
    course = cs.moodle_course_id
    locked = db.query(ClassSection).filter_by(id=cs.id).populate_existing().with_for_update().one()
    if locked.moodle_course_id != course or (user.role == "lecturer" and user.lecturer.id != locked.lecturer_id):
        raise HTTPException(409, "Phân công lớp đã thay đổi. Hãy tải lại.")
    found = discover(db, course, quiz_id)
    if len(found) != 1:
        raise HTTPException(409, "Quiz đã được liên kết hoặc không còn trong khóa học này.")
    quiz = found[0]
    slots, answers = questions(db, quiz)
    if not 0 < quiz["grade"] < 1000 or quiz["grade"] != quiz["grade"].quantize(Decimal('0.01')):
        raise HTTPException(422, "Quiz cần thang điểm dương và tối đa hai chữ số thập phân.")
    if quiz["timelimit"] > 32767 * 60:
        raise HTTPException(422, "Thời lượng Quiz vượt giới hạn của hệ thống.")
    start = quiz["timeopen"] or None
    exam = Exam(class_section_id=cs.id, exam_type="online", exam_title=quiz["name"][:255],
                assessment_type=kind, status="Published", moodle_quiz_id=quiz_id, counts_for_clo=False,
                quiz_timeopen=start, quiz_timeclose=quiz["timeclose"] or None,
                exam_date=datetime.fromtimestamp(start, timezone(timedelta(hours=7))).date() if start else None,
                duration_minutes=((quiz["timelimit"] + 59) // 60 or None), max_score=quiz["grade"], created_by=user.id)
    db.add(exam)
    try:
        db.flush()
        seen = set()
        missing = 0
        for s in slots:
            tagged = re.fullmatch(r"QB-(\d+)", s.idnumber or "")
            mid = int(s.questionid)
            q = db.get(Question, int(tagged[1])) if tagged else None
            if not tagged:
                linked = db.execute(text("""SELECT DISTINCT question_id FROM question_moodle_links
                    WHERE moodle_question_id=:mid"""), {"mid": mid}).scalars().all()
                if len(linked) > 1:
                    raise HTTPException(409, f"Câu {s.slot} có nhiều liên kết. Kiểm tra ngân hàng câu hỏi.")
                if linked:
                    q = db.get(Question, linked[0])
                else:
                    q = Question(course_id=cs.course_id, question_type="multichoice",
                                 content=qsync.norm(s.questiontext), moodle_question_id=mid, created_by=user.id)
                    db.add(q)
                    db.flush()
                    qsync._set_options(db, q, answers[mid])
                    db.flush()
                    qsync._save_link(db, q.id, course, mid, qsync.sys_hash(q))
            if (not q or q.course_id != cs.course_id or q.question_type != "multichoice" or q.is_cancelled
                    or q.id in seen or not qsync._same(q, {"questiontext": s.questiontext, "answers": answers[mid]})):
                raise HTTPException(409, f"Câu {s.slot} trùng, khác học phần hoặc khác ngân hàng. Hãy đối chiếu trước khi nhập.")
            seen.add(q.id)
            missing += int(not q.clo_links)
            exam.questions.append(ExamQuestion(question_id=q.id, order_index=s.slot, points=s.maxmark))
        db.flush()
        result = {"id": exam.id, "missing_clo": missing}
        db.commit()
        return result
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Quiz đã được nhập hoặc dữ liệu không hợp lệ. Tải lại danh sách.") from exc
    except HTTPException:
        db.rollback()
        raise
