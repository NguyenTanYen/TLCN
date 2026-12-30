import math
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from fastapi.responses import Response
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..database import get_db
from ..http_utils import attachment
from ..deps import check_course_access, check_moodle_course, check_section_access, get_exam_for, require, lecturer_only, require_reviewed_paper
from ..models import ClassSection, Exam, ExamQuestion, Question, User
from ..schemas import BlueprintIn, ExamIn, LinkQuizIn, PublishIn, QuizShuffleIn, QuizTimesIn, ReviewModeIn
from ..services import blueprint as bp, lms, moodle, quiz_import, xml_export
from .lms import exam_moodle_lock

router = APIRouter(prefix="/api", tags=["UC-02 Đề thi"])


def exam_dict(db: Session, e: Exam) -> dict:
    cs = e.class_section
    course = cs.course if cs else e.course
    return {"id": e.id, "exam_title": e.exam_title, "assessment_type": e.assessment_type, "exam_type": e.exam_type,
            "exam_date": e.exam_date, "duration_minutes": e.duration_minutes, "max_score": float(e.max_score),
            "moodle_quiz_id": e.moodle_quiz_id, "moodle_offlinequiz_id": e.moodle_offlinequiz_id, "status": e.status, "publish_flag": e.publish_flag, "review_mode": e.review_mode or "full", "quiz_timeopen": e.quiz_timeopen, "quiz_timeclose": e.quiz_timeclose,
            "last_synced_at": e.last_synced_at, "class_section_id": e.class_section_id, "section_code": cs.section_code if cs else None,
            "moodle_results_state": e.moodle_results_state,
            "is_template": cs is None, "source_exam_id": e.source_exam_id,
            "counts_for_clo": e.counts_for_clo, "parent_exam_id": e.parent_exam_id, "target_students": e.target_students,
            "moodle_course_id": cs.moodle_course_id if cs else None,
            "rubric_id": db.execute(text("SELECT rubric_id FROM exam_rubrics WHERE exam_id=:e"), {"e": e.id}).scalar(),
            "course_id": course.id, "course_code": course.course_code, "course_name": course.course_name,
            "semester": cs.semester.name if cs else None,
            "deployments": deployments(db, e.id) if cs is None else None,
            "questions": [{"question_id": q.question_id, "order_index": q.order_index, "points": float(q.points),
                           "content": q.question.content, "is_cancelled": q.question.is_cancelled,
                           "question_type": q.question.question_type, "n_options": len(q.question.options),
                           "outline_id": q.question.outline_id, "bloom_level_id": q.question.bloom_level_id,
                           "chapter": q.question.outline.chapter_number if q.question.outline else None,
                           "bloom": q.question.bloom.name_vi if q.question.bloom else None,
                           "clos": ", ".join(c.clo.clo_code for c in q.question.clo_links)} for q in e.questions],
            "versions": [{"id": v.id, "version_code": v.version_code} for v in e.versions],
            "n_attempts": db.execute(text("SELECT COUNT(*) FROM exam_attempts WHERE exam_id=:e AND status='finished'"), {"e": e.id}).scalar(),
            "n_absent": db.execute(text("SELECT COUNT(*) FROM exam_attempts WHERE exam_id=:e AND status='absent'"), {"e": e.id}).scalar(),
            "n_enrolled": db.execute(text("SELECT COUNT(*) FROM enrollments WHERE class_section_id=:c AND status='active'"),
                                     {"c": e.class_section_id}).scalar() if cs else 0}


def deployments(db: Session, exam_id: int) -> list[dict]:
    return [dict(r) for r in db.execute(text("""
        SELECT e.id AS exam_id, e.class_section_id, cs.section_code, s.name AS semester, e.status, e.exam_type, e.moodle_quiz_id,
               (SELECT COUNT(*) FROM exam_attempts a WHERE a.exam_id=e.id AND a.status='finished') AS n_attempts
        FROM exams e JOIN class_sections cs ON cs.id=e.class_section_id JOIN semesters s ON s.id=cs.semester_id
        WHERE e.source_exam_id=:e ORDER BY s.start_date DESC, cs.section_code"""), {"e": exam_id}).mappings()]


@router.get("/courses/{course_id}/exams")
def course_exams(course_id: int, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    check_course_access(db, u, course_id)
    exams = db.query(Exam).filter(Exam.course_id == course_id, Exam.class_section_id.is_(None)).order_by(Exam.id.desc()).all()
    q = db.query(ClassSection).filter(ClassSection.course_id == course_id)
    if u.role == "lecturer":
        q = q.filter(ClassSection.lecturer_id == (u.lecturer.id if u.lecturer else -1))
    secs = sorted(q.all(), key=lambda c: (c.semester.start_date, c.section_code), reverse=True)
    return {"exams": [exam_dict(db, e) for e in exams],
            "sections": [{"id": c.id, "section_code": c.section_code, "semester": c.semester.name, "moodle_course_id": c.moodle_course_id,
                          "n_students": db.execute(text("SELECT COUNT(*) FROM enrollments WHERE class_section_id=:c AND status='active'"),
                                                   {"c": c.id}).scalar()} for c in secs]}


@router.get("/class-sections/{cs_id}/moodle-quizzes")
def pending_quizzes(cs_id: int, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    cs = check_section_access(db, u, cs_id)
    if not cs.moodle_course_id:
        return []
    check_moodle_course(db, u, cs, cs.moodle_course_id)
    return quiz_import.discover(db, cs.moodle_course_id)


@router.post("/class-sections/{cs_id}/moodle-quizzes/{quiz_id}")
def import_moodle_quiz(cs_id: int, quiz_id: int, kind: Literal["process", "final"],
                       u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    cs = check_section_access(db, u, cs_id)
    if not cs.moodle_course_id:
        raise HTTPException(409, "Lớp chưa liên kết Moodle.")
    check_moodle_course(db, u, cs, cs.moodle_course_id)
    return quiz_import.bring_in(db, cs, quiz_id, kind, u)


@router.get("/class-sections/{cs_id}/exams")
def list_exams(cs_id: int, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    check_section_access(db, u, cs_id)
    from ..services.timing import alerts_for_exams
    exams = db.query(Exam).filter_by(class_section_id=cs_id).order_by(Exam.id).all()
    alerts = alerts_for_exams(db, [e.id for e in exams if e.exam_type == "online"])
    states = {}
    changed = False
    for e in exams:
        st = moodle.quiz_state(db, e.moodle_quiz_id) if e.exam_type == "online" and e.moodle_quiz_id else None
        states[e.id] = st
        if st and st["exists"] and st["name"] and st["name"] != e.exam_title:
            e.exam_title = st["name"][:255]
            changed = True
    if changed:
        db.commit()
    return [{**exam_dict(db, e), "timing_alerts": alerts.get(e.id),
             "moodle_pending_delete": bool(states[e.id] and states[e.id].get("pending_delete")),
             "moodle_missing": bool(states[e.id] and not states[e.id]["exists"])} for e in exams]


def _pool(db: Session, course_id: int, outline_ids: list[int]):
    rows = db.execute(text("""
        SELECT q.id, q.outline_id, q.bloom_level_id,
               (SELECT AVG(p_value) FROM item_statistics s WHERE s.question_id=q.id) AS avg_p,
               (SELECT AVG(di_value) FROM item_statistics s WHERE s.question_id=q.id) AS avg_di,
               (SELECT COUNT(*) FROM exam_questions eq JOIN exams x ON x.id=eq.exam_id WHERE eq.question_id=q.id AND x.class_section_id IS NOT NULL) AS n_exams
        FROM question_bank q WHERE q.course_id=:c AND q.question_type='multichoice' AND q.is_cancelled=0 AND q.bloom_level_id IS NOT NULL"""),
                      {"c": course_id}).mappings().all()
    links = {}
    for qid, cid, w in db.execute(text("""SELECT m.question_id, m.clo_id, m.weight FROM question_clo_mapping m
                                          JOIN question_bank q ON q.id=m.question_id WHERE q.course_id=:c"""), {"c": course_id}):
        links.setdefault(qid, {})[cid] = float(w)
    pool = [bp.Q(id=r["id"], outline_id=r["outline_id"], bloom=r["bloom_level_id"], clos=links[r["id"]],
                 avg_p=None if r["avg_p"] is None else float(r["avg_p"]), avg_di=None if r["avg_di"] is None else float(r["avg_di"]),
                 n_exams=int(r["n_exams"])) for r in rows if r["id"] in links]
    if outline_ids:
        pool = [q for q in pool if q.outline_id in outline_ids]
    untagged = db.execute(text("""SELECT COUNT(*) FROM question_bank q WHERE q.course_id=:c AND q.question_type='multichoice' AND q.is_cancelled=0 AND
             (q.bloom_level_id IS NULL OR NOT EXISTS (SELECT 1 FROM question_clo_mapping m WHERE m.question_id=q.id))"""),
                          {"c": course_id}).scalar()
    return pool, int(untagged)


def _refs(db: Session, course_id: int):
    chapters = [dict(r) for r in db.execute(text("""SELECT id AS outline_id, chapter_number, chapter_name FROM course_outlines
                                                    WHERE course_id=:c ORDER BY chapter_number"""), {"c": course_id}).mappings()]
    blooms = [dict(r) for r in db.execute(text("SELECT id AS bloom_level_id, name_vi FROM bloom_levels ORDER BY id")).mappings()]
    clos = [dict(r) for r in db.execute(text("SELECT id AS clo_id, clo_code, description FROM clos WHERE course_id=:c ORDER BY clo_code"),
                                        {"c": course_id}).mappings()]
    return chapters, blooms, clos


def _avail_view(pool, chapters, blooms, clos):
    cell = {}
    for q in pool:
        cell[(q.outline_id, q.bloom)] = cell.get((q.outline_id, q.bloom), 0) + 1
    return {"cells": [{"outline_id": o, "bloom_level_id": b, "available": n} for (o, b), n in sorted(cell.items(), key=lambda x: (x[0][0] or 0, x[0][1]))],
            "chapters": [{**c, "available": sum(1 for q in pool if q.outline_id == c["outline_id"])} for c in chapters],
            "blooms": [{**b, "available": sum(1 for q in pool if q.bloom == b["bloom_level_id"])} for b in blooms],
            "clos": [{**c, "available": sum(1 for q in pool if c["clo_id"] in q.clos)} for c in clos],
            "pool_size": len(pool)}


@router.get("/class-sections/{cs_id}/exam-blueprint/pool")
def blueprint_pool(cs_id: int, outline_ids: str = "", u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    return _blueprint_pool(db, check_section_access(db, u, cs_id).course_id, outline_ids)


@router.get("/courses/{course_id}/exam-blueprint/pool")
def course_blueprint_pool(course_id: int, outline_ids: str = "", u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    check_course_access(db, u, course_id)
    return _blueprint_pool(db, course_id, outline_ids)


def _blueprint_pool(db: Session, course_id: int, outline_ids: str):
    ids = [int(x) for x in outline_ids.split(",") if x.strip().isdigit()]
    pool, untagged = _pool(db, course_id, ids)
    chapters, blooms, clos = _refs(db, course_id)
    if ids:
        chapters = [c for c in chapters if c["outline_id"] in ids]
    return {**_avail_view(pool, chapters, blooms, clos), "untagged": untagged, "presets": bp.PRESETS}


@router.post("/class-sections/{cs_id}/exam-blueprint")
def blueprint_generate(cs_id: int, body: BlueprintIn, u: User = Depends(lecturer_only), db: Session = Depends(get_db)):
    return _blueprint_generate(db, check_section_access(db, u, cs_id).course_id, body)


@router.post("/courses/{course_id}/exam-blueprint")
def course_blueprint_generate(course_id: int, body: BlueprintIn, u: User = Depends(lecturer_only), db: Session = Depends(get_db)):
    check_course_access(db, u, course_id)
    return _blueprint_generate(db, course_id, body)


def _blueprint_generate(db: Session, course_id: int, body: BlueprintIn):
    chapters_all, blooms, clos = _refs(db, course_id)
    valid_ch = {c["outline_id"] for c in chapters_all}
    if any(o not in valid_ch for o in body.outline_ids):
        raise HTTPException(422, "Chương không thuộc môn học của lớp")
    if any(c not in {x["clo_id"] for x in clos} for c in body.clo_ids):
        raise HTTPException(422, "CLO không thuộc môn học của lớp")
    pool, untagged = _pool(db, course_id, body.outline_ids)
    chapters = [c for c in chapters_all if not body.outline_ids or c["outline_id"] in body.outline_ids]
    ch_label = {c["outline_id"]: f"chương {c['chapter_number']}" for c in chapters_all}
    bl_label = {b["bloom_level_id"]: b["name_vi"] for b in blooms}
    clo_label = {c["clo_id"]: c["clo_code"] for c in clos}
    names = {"chapter": lambda o: ch_label.get(o, "câu chưa gán chương"), "bloom": lambda b: bl_label.get(b, str(b)),
             "clo": lambda c: clo_label.get(c, str(c))}
    mix = {int(k): float(v) for k, v in body.bloom_mix.items()} if body.bloom_preset == "custom" else bp.PRESETS[body.bloom_preset]
    matrix = {(c.outline_id, c.bloom_level_id): c.n for c in body.matrix if c.n > 0}
    if matrix and body.outline_ids and any(k[0] not in body.outline_ids for k in matrix):
        raise HTTPException(422, "Ma trận có ô thuộc chương ngoài phạm vi bài kiểm tra")
    scope = body.clo_ids or [c["clo_id"] for c in clos]
    r = bp.generate(pool, n=body.n_questions, matrix=matrix or None, scope_clos=scope, bloom_mix=mix, min_per_clo=body.min_per_clo,
                    fixed=body.fixed_ids, prefer_unused=body.prefer_unused, seed=body.seed, names=names)
    if untagged:
        r.info.append(f"{untagged} câu trong ngân hàng chưa gán đủ CLO/Bloom nên không được dùng để ra đề")
    if body.outline_ids:
        r.info.append("Kiểm tra theo chương: chỉ lấy câu thuộc " + ", ".join(ch_label[o] for o in body.outline_ids))
    n = len(r.items)
    pts = []
    if n:
        base = math.floor(body.total_points / n * 100) / 100
        pts = [base] * n
        pts[-1] = round(body.total_points - base * (n - 1), 2)
    by_id = {q.id: q for q in pool}
    sel = {}
    for qid in r.items:
        k = (by_id[qid].outline_id, by_id[qid].bloom)
        sel[k] = sel.get(k, 0) + 1
    keys = sorted(set(sel) | set(r.target) | set(matrix), key=lambda k: (k[0] or 0, k[1]))
    view = _avail_view(pool, chapters, blooms, clos)
    av = {(c["outline_id"], c["bloom_level_id"]): c["available"] for c in view["cells"]}
    clo_cov = []
    for c in clos:
        qs = [qid for qid in r.items if c["clo_id"] in by_id[qid].clos]
        p = sum(pts[i] * by_id[qid].clos[c["clo_id"]] for i, qid in enumerate(r.items) if c["clo_id"] in by_id[qid].clos)
        clo_cov.append({**c, "available": sum(1 for q in pool if c["clo_id"] in q.clos), "selected": len(qs), "points": round(p, 2),
                        "in_scope": c["clo_id"] in scope and any(c["clo_id"] in q.clos for q in pool)})
    return {"ok": not r.errors, "errors": r.errors, "warnings": r.warnings, "info": r.info,
            "n_questions": n, "total_points": round(sum(pts), 2),
            "items": [{"question_id": qid, "points": pts[i]} for i, qid in enumerate(r.items)],
            "matrix": [{"outline_id": k[0], "bloom_level_id": k[1], "available": av.get(k, 0), "target": matrix.get(k, r.target.get(k, 0)),
                        "selected": sel.get(k, 0)} for k in keys],
            "chapters": view["chapters"], "blooms": view["blooms"], "clos": clo_cov, "pool_size": len(pool)}


@router.post("/exams", status_code=201)
def create_exam(body: ExamIn, u: User = Depends(lecturer_only), db: Session = Depends(get_db)):
    if body.class_section_id is not None:
        cs = check_section_access(db, u, body.class_section_id); course_id = cs.course_id
    else:
        check_course_access(db, u, body.course_id); cs = None; course_id = body.course_id
    e = Exam(class_section_id=cs.id if cs else None, course_id=None if cs else course_id, exam_title=body.exam_title, assessment_type=body.assessment_type, exam_type=body.exam_type,
             exam_date=body.exam_date, duration_minutes=body.duration_minutes, max_score=body.max_score, created_by=u.id)
    for i, it in enumerate(body.items, 1):
        q = db.get(Question, it.question_id)
        if not q or q.course_id != course_id:
            raise HTTPException(422, f"Câu hỏi {it.question_id} không thuộc môn học" + (" của lớp" if cs else ""))
        if q.is_cancelled:
            raise HTTPException(422, f"Câu hỏi {it.question_id} đã bị Hủy, không được đưa vào đề mới")
        if q.bloom_level_id is None or not q.clo_links:
            raise HTTPException(422, f"Câu hỏi {it.question_id} chưa gán đủ CLO và mức Bloom – hãy gán trước khi đưa vào đề")
        e.questions.append(ExamQuestion(question_id=q.id, order_index=i, points=it.points))
    db.add(e); db.commit(); db.refresh(e)
    return exam_dict(db, e)


def _has_makeup_batches(db: Session, exam_id: int, *, lock: bool = False) -> bool:
    query = db.query(Exam.id).filter(Exam.source_exam_id == exam_id, Exam.target_students.isnot(None))
    if lock:
        query = query.with_for_update()
    return query.first() is not None


def _exam_delete_block(db: Session, exam: Exam, *, missing: bool = False, lock: bool = False) -> str | None:
    params = {"e": exam.id}
    locking = " FOR UPDATE" if lock else ""
    # Only orphaned Moodle Quiz placeholders can be discarded. Lock all rows on DELETE.
    attempts = db.execute(text("""SELECT id, source, status, is_makeup, moodle_attempt_id, version_id,
        started_at, finished_at, last_answer_at, total_score, grading_note
        FROM exam_attempts WHERE exam_id=:e""" + locking), params).all()
    if missing:
        if exam.publish_flag:
            return "Hãy thu hồi công bố trước khi xóa."
        if exam.class_section and any(row["exam_id"] == exam.id for row in exam.class_section.process_grade_weights or []):
            return "Hãy bỏ bài khỏi cấu hình điểm quá trình trước khi xóa."
    if attempts:
        if any(a.status != "absent" or a.source != "moodle" or a.is_makeup or a.moodle_attempt_id is not None
               or a.version_id is not None or a.started_at or a.finished_at or a.last_answer_at
               or a.total_score or a.grading_note for a in attempts):
            return "Bài kiểm tra đã có bài làm, điểm hoặc dữ liệu nhập tay."
        if not (missing and exam.exam_type == "online" and exam.moodle_quiz_id and not exam.moodle_offlinequiz_id):
            return "Chỉ có thể dọn bản ghi vắng tự động sau khi Quiz đã bị xóa trên Moodle."
        if db.execute(text("""SELECT r.id FROM item_level_results r JOIN exam_attempts a ON a.id=r.attempt_id
                              WHERE a.exam_id=:e AND (r.response_status <> 'absent' OR r.first_answer_at IS NOT NULL
                              OR r.last_answer_at IS NOT NULL OR r.n_answer_saves > 0) LIMIT 1""" + locking), params).first():
            return "Bài kiểm tra đã có dữ liệu trả lời."
        for table in ("attempt_clo_results", "personalized_learning_paths"):
            if db.execute(text(f"""SELECT a.id FROM {table} r JOIN exam_attempts a ON a.id=r.attempt_id
                                   WHERE a.exam_id=:e LIMIT 1""" + locking), params).first():
                return "Bài kiểm tra đã có kết quả phân tích."
    if (exam.exam_type == "paper" or attempts) and db.execute(
        text("SELECT id FROM scan_sheets WHERE exam_id=:e LIMIT 1" + locking), params
    ).scalar():
        return "Bài kiểm tra đã có phiếu quét."
    if (exam.moodle_quiz_id or exam.moodle_offlinequiz_id) and not (
        exam.class_section and exam.class_section.moodle_course_id
    ):
        return "Chưa xác định được khóa học Moodle của bài kiểm tra."
    return None


@router.get("/exams/{exam_id}")
def get_exam(exam_id: int, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    from ..services.timing import alerts_for_exams
    e = get_exam_for(db, u, exam_id, allow_template=True)
    st = moodle.quiz_state(db, e.moodle_quiz_id) if e.exam_type == "online" and e.moodle_quiz_id else None
    if st and st["exists"] and st["name"] and st["name"] != e.exam_title:
        e.exam_title = st["name"][:255]
        db.commit()
    return {**exam_dict(db, e), "timing_alerts": alerts_for_exams(db, [e.id]).get(e.id) if e.exam_type == "online" else None,
            "has_makeup_batches": _has_makeup_batches(db, e.id),
            "weighted": bool(e.class_section and any(row["exam_id"] == e.id for row in e.class_section.process_grade_weights or [])),
            "moodle_pending_delete": bool(st and st.get("pending_delete")),
            "moodle_missing": bool(st and not st["exists"]),
            "delete_block_reason": _exam_delete_block(db, e, missing=bool(st and not st["exists"])) if u.role == "lecturer" and e.class_section_id else None}


@router.delete("/exams/{exam_id}")
def delete_exam(exam_id: int, confirmed: bool = False, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    with exam_moodle_lock(exam_id):
        db.rollback()
        e = get_exam_for(db, u, exam_id, allow_template=True)
        quiz_id = e.moodle_quiz_id
        st = moodle.quiz_state(db, quiz_id) if e.exam_type == "online" and quiz_id else None
        db.refresh(e, with_for_update=True)
        missing = bool(st and not st["exists"] and quiz_id == e.moodle_quiz_id)
        # quiz_state can roll back on connection errors, so never call it after acquiring row locks.
        if u.role == "admin" and (not confirmed or not e.class_section_id):
            raise HTTPException(403, "Quản trị viên cần xác nhận xóa bài của lớp.")
        if _has_makeup_batches(db, exam_id, lock=True):
            raise HTTPException(409, "Bài gốc còn đợt thi bù. Hãy kiểm tra điểm và xóa các đợt thi bù trước khi xóa bài gốc.")
        if not confirmed and (reason := _exam_delete_block(db, e, missing=missing, lock=True)):
            raise HTTPException(409, reason)
        moodle_status = None
        section = e.class_section
        mid = section.moodle_course_id if section else None
        if confirmed and section:
            db.refresh(section, with_for_update=True)
            mid = section.moodle_course_id
            # Stage the local changes first. Roll back if Moodle refuses deletion.
            db.execute(text("DELETE FROM exam_attempts WHERE exam_id=:e"), {"e": exam_id})
            if any(row["exam_id"] == exam_id for row in section.process_grade_weights or []):
                section.process_grade_weights = None
            db.execute(text("DELETE FROM exams WHERE id=:e"), {"e": exam_id})
            db.flush()
            from ..services.results import recompute_class_section
            recompute_class_section(db, section.id, commit=False)
        if e.moodle_quiz_id or e.moodle_offlinequiz_id or (confirmed and (e.publish_flag or e.moodle_results_state is not None)):
            if not mid:
                raise HTTPException(409, "Chưa xác định được khóa học Moodle.")
            try:
                opts = {"confirmed": True} if confirmed else {}
                moodle_status = lms.delete_exam_activity(e, mid, **opts).get("status")
            except lms.MoodleWSError:
                raise HTTPException(502, "Chưa xác nhận được việc xóa bài trên Moodle. Bài vẫn được giữ trên hệ thống, hãy thử lại.")
            if moodle_status == "haswork":
                raise HTTPException(409, "Bài đã có lượt làm hoặc phiếu thi trên Moodle, không thể xóa.")
            if moodle_status == "mismatch":
                raise HTTPException(409, "Liên kết bài kiểm tra không khớp với Moodle, không thể xóa.")
            if moodle_status not in ("deleted", "missing"):
                raise HTTPException(502, "Moodle chưa xác nhận xóa bài. Bài vẫn được giữ trên hệ thống.")
        if missing and moodle_status in ("missing", "deleted"):
            db.execute(text("""DELETE FROM exam_attempts WHERE exam_id=:e AND source='moodle'
                               AND status='absent' AND is_makeup=0"""), {"e": exam_id})
        if not (confirmed and section):
            db.delete(e)
        db.commit()
        return {"deleted": exam_id, "moodle_status": moodle_status}


@router.get("/exams/{exam_id}/moodle-xml")
def moodle_xml(exam_id: int, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    e = get_exam_for(db, u, exam_id, allow_template=True)
    if e.exam_type != "online":
        raise HTTPException(422, "Chỉ bài KT trực tuyến mới xuất Moodle XML")
    xml = xml_export.exam_to_moodle_xml(e)
    if e.status == "Draft" and e.class_section_id is not None:
        e.status = "Published"; db.commit()
    return Response(xml, media_type="application/xml",
                    headers=attachment(f"exam_{exam_id}_moodle.xml"))


@router.patch("/exams/{exam_id}/link-quiz")
def link_quiz(exam_id: int, body: LinkQuizIn, u: User = Depends(lecturer_only), db: Session = Depends(get_db)):
    e = get_exam_for(db, u, exam_id)
    db.refresh(e, with_for_update=True)
    if e.target_students and e.source_exam_id:
        raise HTTPException(422, "Hãy phát hành Quiz làm bù theo nhóm đã chọn.")
    if e.exam_type != "online":
        raise HTTPException(422, "Chỉ bài KT trực tuyến mới liên kết Moodle Quiz (bài giấy dùng Offline Quiz)")
    other = db.execute(text("SELECT id FROM exams WHERE moodle_quiz_id=:q AND id<>:e"), {"q": body.moodle_quiz_id, "e": exam_id}).scalar()
    if other:
        raise HTTPException(409, f"Quiz {body.moodle_quiz_id} đã được gắn với bài KT #{other}")
    course = moodle.activity_course(db, "quiz", body.moodle_quiz_id) if moodle.moodle_available() else None
    if not course:
        raise HTTPException(404, f"Không có Quiz id = {body.moodle_quiz_id} trên Moodle")
    cs = e.class_section
    check_moodle_course(db, u, cs, course)
    cs.moodle_course_id = course
    e.moodle_quiz_id = body.moodle_quiz_id
    db.commit()
    return {"id": exam_id, "moodle_quiz_id": body.moodle_quiz_id}


@router.patch("/exams/{exam_id}/publish")
def publish(exam_id: int, body: PublishIn, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    e = get_exam_for(db, u, exam_id)
    if body.publish:
        require_reviewed_paper(db, e)
    if body.publish and e.status != "Analyzed":
        raise HTTPException(409, "Chỉ công bố được bài KT đã phân tích")
    if not body.publish and e.status != "Analyzed" and not e.publish_flag and e.moodle_results_state is None:
        return {"id": exam_id, "publish_flag": False, "moodle_results_state": None}
    out = {"id": exam_id}
    try:
        out["moodle"] = lms.push_results(db, e, publish=body.publish)
    except lms.MoodleWSError as ex:
        out["moodle_error"] = str(ex)
    return {**out, "publish_flag": e.publish_flag, "moodle_results_state": e.moodle_results_state}


@router.patch("/exams/{exam_id}/review-mode")
def set_review_mode(exam_id: int, body: ReviewModeIn, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    e = get_exam_for(db, u, exam_id)
    if e.exam_type == "manual":
        raise HTTPException(422, "Bài nhập điểm không có phần xem lại của sinh viên")
    e.review_mode = body.review_mode
    db.commit()
    out = {"id": exam_id, "review_mode": e.review_mode}
    if not lms.configured():
        out["moodle_error"] = "chưa cấu hình Web Service Moodle (MOODLE_URL, MOODLE_WS_TOKEN)"
    elif not e.class_section.moodle_course_id:
        out["moodle_error"] = "lớp học phần chưa gắn khóa học Moodle"
    elif e.moodle_quiz_id or (e.status == "Analyzed" and e.publish_flag):
        try:
            if e.moodle_quiz_id:
                out["quiz"] = lms.sync_review_mode(db, e)
            if e.status == "Analyzed" and e.publish_flag:
                out["moodle"] = lms.push_results(db, e)
        except lms.MoodleWSError as ex:
            out["moodle_error"] = str(ex)
    return out


@router.patch("/exams/{exam_id}/quiz-times")
def set_quiz_times(exam_id: int, body: QuizTimesIn, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    e = get_exam_for(db, u, exam_id)
    if e.exam_type != "online":
        raise HTTPException(422, "Chỉ bài KT trực tuyến có giờ mở và giờ đóng Quiz")
    e.quiz_timeopen = body.timeopen or None
    e.quiz_timeclose = body.timeclose or None
    db.commit()
    out = {"id": exam_id, "quiz_timeopen": e.quiz_timeopen, "quiz_timeclose": e.quiz_timeclose}
    if e.moodle_quiz_id:
        if not lms.configured():
            out["moodle_error"] = "chưa cấu hình Web Service Moodle (MOODLE_URL, MOODLE_WS_TOKEN)"
        elif not e.class_section.moodle_course_id:
            out["moodle_error"] = "lớp học phần chưa gắn khóa học Moodle"
        else:
            try:
                out["quiz"] = lms.sync_quiz_times(db, e)
            except lms.MoodleWSError as ex:
                out["moodle_error"] = str(ex)
    return out


class CopyIn(QuizShuffleIn):
    class_section_ids: list[int] = Field(min_length=1, max_length=30)
    create_moodle: bool = True
    exam_type: Literal["online", "paper"] | None = None


class ExamFormatIn(BaseModel):
    exam_type: Literal["online", "paper"]


@router.patch("/exams/{exam_id}/format")
def select_exam_format(exam_id: int, body: ExamFormatIn, u: User = Depends(lecturer_only), db: Session = Depends(get_db)):
    e = get_exam_for(db, u, exam_id)
    db.refresh(e, with_for_update=True)
    if e.exam_type == body.exam_type:
        return {"exam_type": e.exam_type}
    if e.exam_type != "unassigned" or e.status != "Draft":
        raise HTTPException(409, "Bài đã chọn hình thức thi. Dùng đề này cho lượt thi mới nếu cần hình thức khác.")
    _check_format_questions(e, body.exam_type)
    e.exam_type = body.exam_type
    db.commit()
    return {"exam_type": e.exam_type}


def _check_format_questions(exam: Exam, exam_type: str) -> None:
    questions = [row.question for row in exam.questions if not row.question.is_cancelled]
    if not questions or any(q.question_type != "multichoice" for q in questions):
        raise HTTPException(422, "Đề cần có câu trắc nghiệm đang sử dụng")
    if exam_type == "paper" and any(not 2 <= len(q.options) <= 6 for q in questions):
        raise HTTPException(422, "Thi giấy cần từ 2 đến 6 phương án mỗi câu")


@router.post("/exams/{exam_id}/copy")
def copy_exam(exam_id: int, body: CopyIn, u: User = Depends(lecturer_only), db: Session = Depends(get_db)):
    e = get_exam_for(db, u, exam_id, allow_template=True)
    src_cs = e.class_section
    src_course = src_cs.course_id if src_cs else e.course_id
    exam_type = body.exam_type or e.exam_type
    if exam_type == "unassigned":
        raise HTTPException(422, "Chọn thi trực tuyến hoặc thi trên giấy trước khi giao đề")
    if body.exam_type and e.exam_type == "manual":
        raise HTTPException(422, "Bài nhập điểm không thể chuyển sang đề trắc nghiệm")
    if exam_type != e.exam_type:
        _check_format_questions(e, exam_type)
    targets = [check_section_access(db, u, cs_id) for cs_id in dict.fromkeys(body.class_section_ids)
               if not src_cs or cs_id != src_cs.id or exam_type != e.exam_type]
    if any(cs.course_id != src_course for cs in targets):
        raise HTTPException(422, "Lớp nhận đề phải cùng môn học với đề gốc")
    out = []
    for cs in targets:
        db.refresh(e, with_for_update=True)
        previous = db.query(Exam).filter_by(source_exam_id=e.id, class_section_id=cs.id, target_students=None).with_for_update().all()
        dup = next((row.id for row in previous if row.exam_type == exam_type), None)
        if dup:
            out.append({"class_section_id": cs.id, "section_code": cs.section_code, "exam_id": dup, "skipped": True,
                        "moodle": f"lớp đã được giao đề này (bài #{dup}) – không tạo thêm"})
            continue
        alternate = bool((src_cs and src_cs.id == cs.id) or previous)
        n = Exam(class_section_id=cs.id, exam_title=e.exam_title, assessment_type=e.assessment_type, exam_type=exam_type,
                 exam_date=e.exam_date, duration_minutes=e.duration_minutes, max_score=e.max_score, counts_for_clo=e.counts_for_clo and not alternate,
                 paper_settings=e.paper_settings if exam_type == e.exam_type else None, status="Published" if exam_type == "manual" else "Draft", created_by=u.id,
                 source_exam_id=e.id, review_mode=e.review_mode or "full",
                 quiz_timeopen=e.quiz_timeopen, quiz_timeclose=e.quiz_timeclose)
        questions = [q for q in e.questions if exam_type == e.exam_type or not q.question.is_cancelled]
        for i, q in enumerate(questions, 1):
            n.questions.append(ExamQuestion(question_id=q.question_id, order_index=i, points=q.points))
        db.add(n); db.commit(); db.refresh(n)
        r = {"class_section_id": cs.id, "section_code": cs.section_code, "exam_id": n.id, "moodle": None}
        if body.create_moodle and exam_type == "online":
            if not cs.moodle_course_id:
                r["moodle"] = "lớp chưa gắn khóa học Moodle – tạo Quiz sau"
            elif not lms.configured():
                r["moodle"] = "chưa cấu hình Web Service Moodle"
            else:
                try:
                    check_moodle_course(db, u, cs, int(cs.moodle_course_id))
                    res = lms.create_quiz(db, n, int(cs.moodle_course_id), shuffle_questions=body.shuffle_questions,
                                          shuffle_answers=body.shuffle_answers)
                    n.moodle_quiz_id = res["quizid"]; n.status = "Published"; db.commit()
                    r["moodle"] = f"đã tạo Quiz {res['quizid']}"
                except (lms.MoodleWSError, HTTPException) as ex:
                    db.rollback()
                    r["moodle"] = f"chưa tạo được Quiz: {getattr(ex, 'detail', None) or ex}"
        out.append(r)
    return {"copies": out}
