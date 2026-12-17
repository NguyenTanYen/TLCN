from dataclasses import asdict

import csv
import hashlib
import io

import pandas as pd
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..deps import check_section_access, get_exam_for, require
from ..models import CLOResult, ExamQuestion, MaterialPage, MaterialPageReview, MaterialPassage, SectionMaterial, User
from ..schemas import ExplanationReviewIn, NarrativeIn, PageReviewIn
from ..services import analysis, lms, results, timing
from ..services.rag import explain, ocr, semantic, suggest
from ..http_utils import attachment
from fastapi.responses import Response
from typing import Optional

router = APIRouter(prefix="/api", tags=["UC-04 Thống kê lớp học"])


def rows(db, sql, **p):
    return [dict(r) for r in db.execute(text(sql), p).mappings()]


def classify(p, di):
    if p is None:
        return "Chưa đủ dữ liệu"
    p, di = float(p), (None if di is None else float(di))
    if di is not None and di < 0:
        return "Cần loại bỏ/kiểm tra đáp án"
    if di is not None and di < 0.2:
        return "Cần xem lại (DI thấp)"
    if p > 0.85:
        return "Quá dễ"
    if p < 0.25:
        return "Quá khó"
    return "Tốt" if di is None or di >= 0.3 else "Chấp nhận được"


@router.get("/exams/{exam_id}/overview")
def overview(exam_id: int, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    e = get_exam_for(db, u, exam_id)
    raw_max = float(db.execute(text("SELECT COALESCE(SUM(points),0) FROM exam_questions WHERE exam_id=:e"), {"e": exam_id}).scalar() or 0)
    scores = [float(r[0]) for r in db.execute(text("SELECT total_score FROM exam_attempts WHERE exam_id=:e AND status='finished'"), {"e": exam_id})]
    scale = float(e.max_score) / raw_max if raw_max else 1
    conv = [round(s * scale, 2) for s in scores]
    bins = [0] * 10
    for s in conv:
        bins[min(9, int(s / float(e.max_score) * 10))] += 1
    n_abs = db.execute(text("SELECT COUNT(*) FROM exam_attempts WHERE exam_id=:e AND status='absent'"), {"e": exam_id}).scalar()
    corr = pd.DataFrame(db.execute(text("""SELECT r.attempt_id, r.question_id, r.is_correct, r.score_earned FROM item_level_results r
        JOIN exam_attempts a ON a.id = r.attempt_id JOIN question_bank q ON q.id = r.question_id
        WHERE a.exam_id = :e AND a.status = 'finished' AND q.is_cancelled = 0"""), {"e": exam_id}).fetchall(),
        columns=["attempt_id", "question_id", "is_correct", "score_earned"])
    if not corr.empty:
        corr["is_correct"] = corr.is_correct.astype(int)
    rel = analysis.cronbach_alpha(corr) if e.exam_type == "manual" else analysis.kr20(corr)
    return {"n_students": len(conv), "n_absent": n_abs, "max_score": float(e.max_score), "kr20": rel,
            "reliability": "Cronbach alpha" if e.exam_type == "manual" else "KR-20",
            "warnings": (["Mẫu nhỏ (dưới 30 SV dự thi): độ phân biệt DI và độ tin cậy chỉ mang tính tham khảo"] if 0 < len(conv) < 30 else []), "exam_type": e.exam_type,
            "mean": round(sum(conv) / len(conv), 2) if conv else None,
            "min": min(conv) if conv else None, "max": max(conv) if conv else None,
            "pass_rate": round(100 * sum(1 for s in conv if s >= float(e.max_score) / 2) / len(conv), 2) if conv else None,
            "histogram": [{"range": f"{i * float(e.max_score) / 10:g}–{(i + 1) * float(e.max_score) / 10:g}", "count": c} for i, c in enumerate(bins)],
            "status": e.status, "publish_flag": e.publish_flag}


@router.get("/exams/{exam_id}/material-suggestions")
def material_suggestions(exam_id: int, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    e = get_exam_for(db, u, exam_id)
    eqs = db.query(ExamQuestion).filter_by(exam_id=exam_id).order_by(ExamQuestion.order_index).all()
    n_wrong: dict[int, int] = {}
    for _, qid, _ in lms.wrong_items(db, exam_id):
        n_wrong[qid] = n_wrong.get(qid, 0) + 1
    found = suggest.scan_questions(db, e.class_section_id, [q.question_id for q in eqs])
    pages = {qid: x[0] for qid, x in found.items()}
    titles = dict(db.query(SectionMaterial.id, SectionMaterial.title).filter_by(class_section_id=e.class_section_id).all())
    return [{"question_no": q.order_index, "question_id": q.question_id, "content": q.question.content[:300],
             "n_wrong": n_wrong.get(q.question_id, 0), "pages": [asdict(p) for p in pages.get(q.question_id, [])],
             "closest": found[q.question_id][1] if q.question_id in found else None,
             "rejected_pages": [{"material_id": r.material_id, "page_no": r.page_no, "material_title": titles.get(r.material_id, "")}
                                for r in suggest.reviews(db, e.class_section_id, q.question_id).values() if r.verdict == "reject"],
             "explanation": explain.for_question(db, e.class_section_id, q.question, pages.get(q.question_id, []),
                                                 generate_missing=False)}
            for q in eqs]


def _exam_question(db: Session, exam_id: int, question_id: int) -> ExamQuestion:
    eq = db.query(ExamQuestion).filter_by(exam_id=exam_id, question_id=question_id).one_or_none()
    if eq is None:
        raise HTTPException(404, "Câu hỏi không thuộc bài kiểm tra này")
    return eq


@router.post("/exams/{exam_id}/questions/{question_id}/explanation")
def generate_explanation(exam_id: int, question_id: int, u: User = Depends(require("admin", "lecturer")),
                         db: Session = Depends(get_db)):
    e = get_exam_for(db, u, exam_id)
    eq = _exam_question(db, exam_id, question_id)
    if e.class_section_id is None:
        return {"status": "none"}
    out = explain.for_question(db, e.class_section_id, eq.question)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        out = explain.for_question(db, e.class_section_id, eq.question, generate_missing=False)
    if out["status"] == "error":
        raise HTTPException(503, "Không gọi được mô hình ngôn ngữ (Ollama chưa chạy hoặc chưa tải model) – thử lại sau")
    return out


@router.patch("/exams/{exam_id}/questions/{question_id}/explanation")
def review_explanation(exam_id: int, question_id: int, body: ExplanationReviewIn,
                       u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    e = get_exam_for(db, u, exam_id)
    eq = _exam_question(db, exam_id, question_id)
    out = explain.set_rejected(db, e.class_section_id, eq.question, body.rejected, u.id) if e.class_section_id else None
    if out is None:
        raise HTTPException(409, "Câu này chưa có lời giải thích (hoặc học liệu đã đổi) – tải lại trang")
    db.commit()
    return out


@router.put("/exams/{exam_id}/questions/{question_id}/page-review")
def review_page(exam_id: int, question_id: int, body: PageReviewIn, u: User = Depends(require("admin", "lecturer")),
                db: Session = Depends(get_db)):
    e = get_exam_for(db, u, exam_id)
    eq = _exam_question(db, exam_id, question_id)
    if db.query(SectionMaterial.id).filter_by(id=body.material_id, class_section_id=e.class_section_id).first() is None:
        raise HTTPException(404, "Học liệu không thuộc lớp của bài kiểm tra")
    key = dict(class_section_id=e.class_section_id, question_id=question_id, material_id=body.material_id, page_no=body.page_no)
    row = db.query(MaterialPageReview).filter_by(**key).one_or_none()
    if body.verdict is None:
        if row is not None:
            db.delete(row)
        db.commit()
        return {"verdict": None}
    shown = {(p.material_id, p.page_no): p for p in suggest.for_question(db, e.class_section_id, eq.question)}
    if row is None:
        if (body.material_id, body.page_no) not in shown:
            raise HTTPException(409, "Trang này không còn nằm trong gợi ý của câu – tải lại trang")
        row = MaterialPageReview(**key)
        db.add(row)
    row.verdict, row.reviewed_by = body.verdict, u.id
    p = shown.get((body.material_id, body.page_no))
    if p is not None:
        row.cosine = p.cosine
    db.commit()
    return {"verdict": row.verdict}


@router.get("/class-sections/{cs_id}/page-reviews")
def page_reviews(cs_id: int, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    check_section_access(db, u, cs_id)
    rows = (db.query(MaterialPageReview, SectionMaterial.title)
            .join(SectionMaterial, SectionMaterial.id == MaterialPageReview.material_id)
            .filter(MaterialPageReview.class_section_id == cs_id).order_by(MaterialPageReview.question_id).all())
    ok = sum(r.verdict == "ok" for r, _ in rows)
    return {"n_reviewed": len(rows), "n_ok": ok, "n_reject": len(rows) - ok,
            "precision": round(ok / len(rows), 3) if rows else None,
            "items": [{"question_id": r.question_id, "material_id": r.material_id, "material_title": t, "page_no": r.page_no,
                       "verdict": r.verdict, "cosine": r.cosine} for r, t in rows]}


@router.get("/rag/status")
def rag_status(u: User = Depends(require("admin", "lecturer"))):
    return {"retrieval": {"bm25": True, "embedding_model": semantic.model_name() or None,
                          "embedding_ready": semantic.enabled(), "min_similarity": settings.rag_min_similarity,
                          "page_margin": settings.rag_page_margin},
            "generation": explain.status(),
            "figure_description": {"model": settings.rag_vlm_model or None},
            "ingest": {"ocr": ocr.available(), "ocr_lang": ocr.LANG}}


@router.get("/exams/{exam_id}/item-stats")
def item_stats(exam_id: int, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    get_exam_for(db, u, exam_id)
    data = rows(db, """
        SELECT eq.order_index, q.id AS question_id, LEFT(q.content, 160) AS content, q.is_cancelled, eq.points,
               st.n_students, st.p_value, st.di_value,
               (SELECT GROUP_CONCAT(c.clo_code ORDER BY c.clo_code) FROM question_clo_mapping m JOIN clos c ON c.id=m.clo_id
                 WHERE m.question_id=q.id) AS clos,
               (SELECT CONCAT('Chương ', o.chapter_number) FROM course_outlines o WHERE o.id=q.outline_id) AS chapter
        FROM exam_questions eq JOIN question_bank q ON q.id=eq.question_id
        LEFT JOIN item_statistics st ON st.exam_id=eq.exam_id AND st.question_id=eq.question_id
        WHERE eq.exam_id=:e ORDER BY eq.order_index""", e=exam_id)
    dist = rows(db, """
        SELECT o.question_id, o.opt_label AS label, o.is_correct,
               (SELECT COUNT(*) FROM item_level_results r JOIN exam_attempts a ON a.id=r.attempt_id
                 WHERE a.exam_id=:e AND a.status='finished' AND r.selected_option_id=o.id) AS n
        FROM question_options o JOIN exam_questions eq ON eq.question_id=o.question_id AND eq.exam_id=:e
        UNION ALL
        SELECT r.question_id, '(bỏ trống)', 0, COUNT(*) FROM item_level_results r JOIN exam_attempts a ON a.id=r.attempt_id
        WHERE a.exam_id=:e AND a.status='finished' AND r.response_status='blank' GROUP BY r.question_id
        ORDER BY label""", e=exam_id)
    import statistics
    rt = {}
    for r in db.execute(text("""SELECT r.question_id, r.response_time_sec FROM item_level_results r JOIN exam_attempts a ON a.id=r.attempt_id
                                 WHERE a.exam_id=:e AND r.response_status='answered' AND r.response_time_sec IS NOT NULL"""), {"e": exam_id}):
        rt.setdefault(r[0], []).append(float(r[1]))
    for d in data:
        d["median_time_sec"] = round(statistics.median(rt[d["question_id"]]), 1) if d["question_id"] in rt else None
        d["classification"] = classify(d["p_value"], d["di_value"])
        d["distribution"] = [{"label": x["label"], "n": x["n"], "is_correct": bool(x["is_correct"])} for x in dist if x["question_id"] == d["question_id"]]
    return data


@router.get("/exams/{exam_id}/students")
def exam_students(exam_id: int, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    get_exam_for(db, u, exam_id)
    data = rows(db, """SELECT a.id AS attempt_id, s.id AS student_id, s.student_code, s.full_name, a.status, a.source, a.total_score,
                              a.is_makeup, a.grading_note,
                              (SELECT version_code FROM exam_versions v WHERE v.id=a.version_id) AS version_code
                       FROM exam_attempts a JOIN students s ON s.id=a.student_id WHERE a.exam_id=:e ORDER BY s.student_code""", e=exam_id)
    return data


@router.get("/exams/{exam_id}/clo-summary")
def exam_clo_summary(exam_id: int, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    exam = get_exam_for(db, u, exam_id)
    thresholds, _, _ = results.clo_thresholds(db, exam.class_section_id)
    summary = rows(db, """SELECT c.id AS clo_id, c.clo_code, COUNT(*) AS n_evaluated, SUM(r.is_achieved) AS n_achieved
                       FROM attempt_clo_results r JOIN exam_attempts a ON a.id=r.attempt_id JOIN clos c ON c.id=r.clo_id
                       WHERE a.exam_id=:e AND a.status='finished' GROUP BY c.id, c.clo_code ORDER BY c.clo_code""", e=exam_id)
    for row in summary:
        row["pass_threshold_pct"] = thresholds.get(row.pop("clo_id"), settings.default_pass_threshold)
    return summary


@router.get("/class-sections/{cs_id}/clo-results")
def clo_results(cs_id: int, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    cs = check_section_access(db, u, cs_id)
    data = rows(db, """
        SELECT c.id AS clo_id, c.clo_code, c.description, r.n_evaluated, r.n_achieved, r.achieved_pct,
               COALESCE(r.target_pct, p.target_pct, co.clo_target_pct) AS target_pct, r.is_achieved, r.analysis, r.improvement,
               COALESCE(p.pass_threshold_pct, :thr0) AS pass_threshold_pct, p.evidence_type,
               (SELECT GROUP_CONCAT(CONCAT(pg.code, ' · ', pl.plo_code, ' (', m.level, ')') ORDER BY pg.code, pl.plo_code SEPARATOR '; ')
                  FROM clo_plo_mapping m JOIN plos pl ON pl.id=m.plo_id JOIN programs pg ON pg.id=pl.program_id
                 WHERE m.clo_id=c.id) AS plos
        FROM clos c JOIN courses co ON co.id=c.course_id
        LEFT JOIN clo_results r ON r.clo_id=c.id AND r.class_section_id=:cs
        LEFT JOIN clo_assessment_plans p ON p.clo_id=c.id AND p.semester_id=:s
        WHERE c.course_id=:c ORDER BY c.clo_code""", cs=cs_id, s=cs.semester_id, c=cs.course_id,
        thr0=settings.default_pass_threshold)
    measured = [d for d in data if d["n_evaluated"]]
    ok = sum(d["n_achieved"] for d in measured); n = sum(d["n_evaluated"] for d in measured)
    target = float(cs.course.clo_target_pct)
    return {"class_section_id": cs_id, "course": f"{cs.course.course_code} – {cs.course.course_name}", "semester": cs.semester.name,
            "clos": data, "has_data": bool(measured),
            "course_result": {"n_achieved": ok, "n_evaluated": n, "achieved_pct": round(100 * ok / n, 2) if n else None,
                              "target_pct": target, "is_achieved": bool(n) and 100 * ok / n + 1e-9 >= target}}


@router.get("/class-sections/{cs_id}/clo-results/{clo_id}/evidence")
def clo_evidence(cs_id: int, clo_id: int, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    check_section_access(db, u, cs_id)
    ev = rows(db, """SELECT e.id AS exam_id, e.exam_title, e.assessment_type, s.student_code, s.full_name,
                            r.score_earned, r.score_max, r.score_pct, r.is_achieved
                     FROM attempt_clo_results r JOIN exam_attempts a ON a.id=r.attempt_id JOIN exams e ON e.id=a.exam_id
                     JOIN students s ON s.id=a.student_id
                     WHERE e.class_section_id=:cs AND r.clo_id=:c ORDER BY e.id, s.student_code""", cs=cs_id, c=clo_id)
    questions = rows(db, """SELECT e.exam_title, eq.order_index, q.id AS question_id, LEFT(q.content, 140) AS content,
                                   m.weight, st.p_value, st.di_value
                            FROM question_clo_mapping m JOIN question_bank q ON q.id=m.question_id
                            JOIN exam_questions eq ON eq.question_id=q.id JOIN exams e ON e.id=eq.exam_id
                            LEFT JOIN item_statistics st ON st.exam_id=e.id AND st.question_id=q.id
                            WHERE e.class_section_id=:cs AND m.clo_id=:c ORDER BY st.di_value IS NULL, st.di_value""", cs=cs_id, c=clo_id)
    for q in questions:
        q["classification"] = classify(q["p_value"], q["di_value"])
    return {"evidence": ev, "questions": questions}


@router.put("/class-sections/{cs_id}/clo-results/{clo_id}")
def clo_narrative(cs_id: int, clo_id: int, body: NarrativeIn, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    check_section_access(db, u, cs_id)
    r = db.get(CLOResult, (cs_id, clo_id))
    if not r:
        raise HTTPException(404, "CLO chưa có kết quả đo")
    r.analysis, r.improvement = body.analysis, body.improvement
    db.commit()
    return {"ok": True}


def _th(min_sec_per_q, rapid_sec, rapid_share, idle_min, idle_share):
    return {"min_sec_per_q": min_sec_per_q, "rapid_sec": rapid_sec, "rapid_share": rapid_share, "idle_min": idle_min, "idle_share": idle_share}


@router.get("/exams/{exam_id}/timing")
def exam_timing(exam_id: int, min_sec_per_q: Optional[float] = None, rapid_sec: Optional[float] = None, rapid_share: Optional[float] = None,
                idle_min: Optional[float] = None, idle_share: Optional[float] = None,
                u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    get_exam_for(db, u, exam_id)
    for v, lo, hi, name in ((min_sec_per_q, 0, 600, "giây/câu"), (rapid_sec, 0, 60, "ngưỡng chớp nhoáng"), (rapid_share, 0, 1, "tỷ lệ câu chớp nhoáng"),
                            (idle_min, 0, 600, "số phút không thao tác"), (idle_share, 0, 1, "tỷ lệ thời gian không thao tác")):
        if v is not None and not lo <= v <= hi:
            raise HTTPException(422, f"Ngưỡng {name} phải trong khoảng {lo}–{hi}")
    return timing.report(db, exam_id, _th(min_sec_per_q, rapid_sec, rapid_share, idle_min, idle_share))


@router.get("/exams/{exam_id}/timing/students/{student_id}")
def exam_timing_student(exam_id: int, student_id: int, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    get_exam_for(db, u, exam_id)
    d = timing.student_timeline(db, exam_id, student_id)
    if not d:
        raise HTTPException(404, "SV không có lượt làm bài trong bài KT này")
    return d


@router.get("/exams/{exam_id}/timing.xlsx")
def exam_timing_xlsx(exam_id: int, min_sec_per_q: Optional[float] = None, rapid_sec: Optional[float] = None, rapid_share: Optional[float] = None,
                     idle_min: Optional[float] = None, idle_share: Optional[float] = None,
                     u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    e = get_exam_for(db, u, exam_id)
    rep = timing.report(db, exam_id, _th(min_sec_per_q, rapid_sec, rapid_share, idle_min, idle_share))
    if not rep.get("available"):
        raise HTTPException(409, rep["reason"])
    data = timing.report_xlsx(rep, f"Thời gian làm bài – {e.exam_title} – lớp {e.class_section.section_code}")
    return Response(data, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers=attachment(f"ThoiGianLamBai_{e.class_section.section_code}_bai{e.id}.xlsx"))


@router.get("/class-sections/{cs_id}/rag/chunks")
def rag_chunks(cs_id: int, material_id: Optional[int] = None, offset: int = 0, limit: int = 40,
               u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    check_section_access(db, u, cs_id)
    limit = max(1, min(limit, 200))
    mats = db.query(SectionMaterial).filter_by(class_section_id=cs_id).order_by(SectionMaterial.id).all()
    summary = []
    for m in mats:
        lens = [n for (n,) in db.query(func.char_length(MaterialPassage.body)).filter_by(material_id=m.id).all()]
        pages = db.query(MaterialPage).filter_by(material_id=m.id).all()
        summary.append({"id": m.id, "title": m.title, "file_name": m.file_name, "status": m.status, "error": m.error,
                        "n_pages": m.n_pages, "n_chunks": len(lens), "n_empty_chunks": sum(1 for n in lens if n == 0),
                        "n_scanned_pages": sum(1 for p in pages if p.is_scanned),
                        "n_visual_pages": sum(1 for p in pages if p.is_visual),
                        "n_embedded": db.query(MaterialPassage).filter(MaterialPassage.material_id == m.id,
                                                                       MaterialPassage.embedding.isnot(None)).count(),
                        "chars_mean": round(sum(lens) / len(lens)) if lens else 0,
                        "chars_min": min(lens) if lens else 0, "chars_max": max(lens) if lens else 0})
    chosen = material_id or (mats[0].id if mats else None)
    items, total = [], 0
    if chosen and any(m.id == chosen for m in mats):
        q = (db.query(MaterialPassage, MaterialPage).join(MaterialPage, MaterialPage.id == MaterialPassage.page_id)
             .filter(MaterialPassage.material_id == chosen))
        total = q.count()
        for p, pg in q.order_by(MaterialPage.page_no, MaterialPassage.seq).offset(max(0, offset)).limit(limit).all():
            items.append({"page_no": pg.page_no, "seq": p.seq, "kind": p.kind, "title": p.title, "breadcrumb": p.breadcrumb,
                          "caption": p.caption, "body": p.body, "vlm_desc": p.vlm_desc, "n_chars": len(p.body),
                          "is_code": p.is_code, "is_scanned": pg.is_scanned, "is_visual": pg.is_visual})
    return {"materials": summary, "material_id": chosen, "total": total, "offset": max(0, offset), "chunks": items}


def _check_rows(db: Session, e, limit: int = suggest.CHECK_PAGES, sheet: bool = False):
    eqs = db.query(ExamQuestion).filter_by(exam_id=e.id).order_by(ExamQuestion.order_index).all()
    return [(q, suggest.diagnose(db, e.class_section_id, q.question, limit, sheet=sheet)) for q in eqs]


@router.get("/exams/{exam_id}/rag/check")
def rag_check(exam_id: int, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    e = get_exam_for(db, u, exam_id)
    return {"settings": {"min_similarity": settings.rag_min_similarity, "page_margin": settings.rag_page_margin,
                         "pages": suggest.PAGES, "depth": suggest.DEPTH},
            "questions": [{"question_no": q.order_index, **d} for q, d in _check_rows(db, e)]}


@router.get("/exams/{exam_id}/rag/label-sheet")
def rag_label_sheet(exam_id: int, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    e = get_exam_for(db, u, exam_id)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["question_id", "cau", "noi_dung_cau_hoi", "dap_an_dung", "material_id", "tai_lieu", "trang", "tieu_de",
                "lien_ket", "noi_dung_trich", "nhan_1", "nhan_2", "chot"])
    for q, d in _check_rows(db, e, 8, sheet=True):
        pages = sorted(d["pages"] + d.get("pool", []),
                       key=lambda p: hashlib.sha1(f"{q.question_id}:{p['material_id']}:{p['page_no']}".encode()).hexdigest())
        for p in pages:
            w.writerow([q.question_id, q.order_index, d["content"], " | ".join(d["correct"]), p["material_id"],
                        p["material_title"], p["page_no"], p["title"], p.get("url") or "",
                        (p.get("excerpt") or p["snippet"]).replace("\n", " "), "", "", ""])
    return Response(("\ufeff" + buf.getvalue()).encode("utf-8"), media_type="text/csv; charset=utf-8",
                    headers=attachment(f"PhieuGanNhan_{e.class_section.section_code}_bai{e.id}.csv"))
