from __future__ import annotations

import json
import logging
from contextlib import contextmanager
from datetime import datetime
from typing import Iterator
from urllib.parse import urlencode

import httpx
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..config import settings
from ..models import Exam
from . import xml_export


logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger(__name__)


class MoodleWSError(RuntimeError):
    pass


def configured() -> bool:
    return bool(settings.moodle_url and settings.moodle_ws_token)


def _flatten(prefix: str, value, out: list[tuple[str, str]]) -> None:
    if isinstance(value, dict):
        for k, v in value.items():
            _flatten(f"{prefix}[{k}]" if prefix else k, v, out)
    elif isinstance(value, (list, tuple)):
        for i, v in enumerate(value):
            _flatten(f"{prefix}[{i}]", v, out)
    elif isinstance(value, bool):
        out.append((prefix, "1" if value else "0"))
    elif value is not None:
        out.append((prefix, str(value)))


def call(function: str, params: dict | None = None, timeout: float = 60) -> dict:
    if not configured():
        raise MoodleWSError("Chưa cấu hình kết nối Moodle (MOODLE_URL, MOODLE_WS_TOKEN trong cau_hinh.env)")
    form: list[tuple[str, str]] = []
    _flatten("", params or {}, form)
    url = settings.moodle_url.rstrip("/") + "/webservice/rest/server.php"
    query = {"wstoken": settings.moodle_ws_token, "wsfunction": function, "moodlewsrestformat": "json"}
    try:
        with httpx.Client(timeout=timeout, trust_env=False) as client:
            r = client.post(url, params=query, content=urlencode(form).encode(),
                            headers={"Content-Type": "application/x-www-form-urlencoded"})
    except httpx.HTTPError as ex:
        raise MoodleWSError(f"Lỗi kết nối LMS: {ex}") from ex
    try:
        data = r.json()
    except ValueError:
        raise MoodleWSError(f"Lỗi kết nối LMS: Moodle trả về HTTP {r.status_code} không phải JSON")
    if isinstance(data, dict) and data.get("exception"):
        msg = data.get("message") or data.get("errorcode")
        if data.get("debuginfo"):
            log.warning("Moodle debuginfo: %s", data["debuginfo"])
        raise MoodleWSError(f"Moodle báo lỗi: {msg}")
    return data


def site_info() -> dict:
    return call("core_webservice_get_site_info")


def delete_exam_activity(exam: Exam, course_id: int, *, confirmed: bool = False) -> dict:
    result = call("local_clo_delete_exam_activity", {"examref": exam.id, "courseid": course_id,
                  "quizid": exam.moodle_quiz_id or 0, "offlinequizid": exam.moodle_offlinequiz_id or 0,
                  **({"confirmed": 1} if confirmed else {})}, **({"timeout": 180} if confirmed else {}))
    if not isinstance(result, dict):
        raise MoodleWSError("Phản hồi xóa bài từ Moodle không hợp lệ")
    return result


def create_quiz(db: Session, exam: Exam, moodle_course_id: int, *, shuffle_questions: bool = False, shuffle_answers: bool = True, makeup_users: list[int] | None = None) -> dict:
    xml = xml_export.exam_to_moodle_xml(exam)
    if exam.source_exam_id and exam.target_students and not makeup_users:
        raise MoodleWSError("Thiếu nhóm sinh viên thi bù.")
    res = call("local_clo_create_quiz", {
        **({"makeupusers": ",".join(map(str, makeup_users))} if makeup_users else {}),
        "courseid": moodle_course_id, "examref": exam.id, "name": exam.exam_title, "questionsxml": xml,
        "grade": float(exam.max_score), "timelimit": int(exam.duration_minutes or 0) * 60,
        "reviewmode": exam.review_mode or "full",
        "timeopen": int(exam.quiz_timeopen or 0), "timeclose": int(exam.quiz_timeclose or 0),
        "shufflequestions": shuffle_questions, "shuffleanswers": shuffle_answers,
    }, timeout=180)
    return res


def sync_review_mode(db: Session, exam: Exam) -> dict:
    return call("local_clo_push_results", {"examref": exam.id, "courseid": exam.class_section.moodle_course_id,
                                          "quizid": exam.moodle_quiz_id or 0, "title": exam.exam_title,
                                          "published": bool(exam.publish_flag), "results": [],
                                          "reviewmode": exam.review_mode or "full"}, timeout=60)


def sync_quiz_times(db: Session, exam: Exam) -> dict:
    return call("local_clo_push_results", {"examref": exam.id, "courseid": exam.class_section.moodle_course_id,
                                          "quizid": exam.moodle_quiz_id or 0, "title": exam.exam_title,
                                          "published": bool(exam.publish_flag), "results": [],
                                          "timeopen": int(exam.quiz_timeopen or 0),
                                          "timeclose": int(exam.quiz_timeclose or 0)}, timeout=60)


def add_resource(moodle_course_id: int, name: str, filename: str, data: bytes, section: int = 0) -> dict:
    import base64
    return call("local_clo_add_resource", {"courseid": moodle_course_id, "name": name[:250], "filename": filename,
                                           "content": base64.b64encode(data).decode("ascii"), "section": section},
                timeout=600)


def restrict_users(moodle_course_id: int, quizid: int, groupname: str, userids: list[int], cmid: int = 0) -> dict:
    return call("local_clo_restrict_users", {"courseid": moodle_course_id, "cmid": cmid, "quizid": quizid,
                                             "groupname": groupname[:250], "userids": userids})


def create_offlinequiz(exam: Exam, moodle_course_id: int, numgroups: int = 2, shuffle_questions: bool = True,
                       shuffle_answers: bool = True, docx: bool = False, intro: str = "") -> dict:
    xml = xml_export.exam_to_moodle_xml(exam)
    examdate = int(datetime.combine(exam.exam_date, datetime.min.time()).timestamp()) if exam.exam_date else 0
    return call("local_clo_create_offlinequiz", {
        "courseid": moodle_course_id, "examref": exam.id, "name": exam.exam_title, "questionsxml": xml,
        "grade": float(exam.max_score), "numgroups": numgroups, "shufflequestions": shuffle_questions,
        "shuffleanswers": shuffle_answers, "examdate": examdate, "fileformat": 1 if docx else 0, "pdfintro": intro,
    }, timeout=300)


def get_offlinequiz(exam: Exam) -> dict:
    return call("local_clo_get_offlinequiz", {"examref": exam.id})


def process_scans(exam: Exam) -> dict:
    return call("local_clo_process_scans", {"examref": exam.id}, timeout=600)


def download(url: str) -> tuple[bytes, str]:
    _check_url(url)
    try:
        with httpx.Client(timeout=120, trust_env=False) as client:
            r = client.get(url, params={"token": settings.moodle_ws_token})
    except httpx.HTTPError as ex:
        raise MoodleWSError(f"Lỗi kết nối LMS: {ex}") from ex
    ctype = r.headers.get("content-type", "application/octet-stream")
    if r.status_code != 200 or "json" in ctype:
        raise MoodleWSError(f"Moodle không trả tệp (HTTP {r.status_code})")
    return r.content, ctype


def _check_url(url: str) -> None:
    if not url.startswith(settings.moodle_url.rstrip("/") + "/webservice/pluginfile.php/"):
        raise MoodleWSError("Đường dẫn tệp không thuộc Moodle đã cấu hình")


@contextmanager
def stream(url: str, chunk: int = 1 << 20) -> Iterator[Iterator[bytes]]:
    _check_url(url)
    try:
        with httpx.Client(timeout=120, trust_env=False) as client:
            with client.stream("GET", url, params={"token": settings.moodle_ws_token}) as r:
                ctype = r.headers.get("content-type", "application/octet-stream")
                if r.status_code != 200 or "json" in ctype:
                    r.read()
                    raise MoodleWSError(f"Moodle không trả tệp (HTTP {r.status_code})")
                yield r.iter_bytes(chunk)
    except httpx.HTTPError as ex:
        raise MoodleWSError(f"Lỗi kết nối LMS: {ex}") from ex


def student_results(db: Session, exam_id: int, student_code: str | None = None, with_scans: bool = True) -> list[dict]:
    e = db.execute(text("""SELECT e.id, e.max_score, e.class_section_id, cs.course_id,
                                  (SELECT SUM(points) FROM exam_questions WHERE exam_id=e.id) AS raw_max
                           FROM exams e JOIN class_sections cs ON cs.id=e.class_section_id WHERE e.id=:e"""),
                   {"e": exam_id}).mappings().first()
    if not e:
        return []
    only = None
    if student_code:
        only = db.execute(text("""SELECT a.id FROM exam_attempts a JOIN students s ON s.id=a.student_id
                                 WHERE a.exam_id=:e AND s.student_code=:c"""), {"e": exam_id, "c": student_code}).scalar()
        if only is None:
            return []
    raw_max = float(e["raw_max"] or 1)
    clo_desc = {r[0]: r[1] for r in db.execute(text("SELECT clo_code, description FROM clos WHERE course_id=:c"),
                                                 {"c": e["course_id"]})}
    class_avg = {r[0]: float(r[1]) for r in db.execute(text("""
        SELECT c.clo_code, ROUND(AVG(r.score_pct), 2) FROM attempt_clo_results r
        JOIN exam_attempts a ON a.id=r.attempt_id JOIN clos c ON c.id=r.clo_id
        WHERE a.exam_id=:e AND a.status='finished' GROUP BY c.clo_code"""), {"e": exam_id})}
    radar: dict[int, list] = {}
    for r in db.execute(text("""SELECT attempt_id, clo_code, score_pct, is_achieved, pass_threshold_pct
                                FROM v_student_clo_radar WHERE exam_id=:e ORDER BY clo_code"""), {"e": exam_id}).mappings():
        radar.setdefault(r["attempt_id"], []).append({
            "code": r["clo_code"], "description": clo_desc.get(r["clo_code"], ""), "pct": float(r["score_pct"]),
            "threshold": float(r["pass_threshold_pct"]), "class_avg": class_avg.get(r["clo_code"]),
            "achieved": bool(r["is_achieved"])})
    paths = {r["attempt_id"]: r for r in db.execute(text("""
        SELECT p.id, p.attempt_id, p.diagnostic_summary, p.recommended_study_plan FROM personalized_learning_paths p
        JOIN exam_attempts a ON a.id=p.attempt_id WHERE a.exam_id=:e"""), {"e": exam_id}).mappings()}
    items: dict[int, list] = {}
    for r in db.execute(text("""
        SELECT p.attempt_id, i.priority, c.clo_code, c.description, i.gap_pct, o.chapter_number, o.chapter_name
        FROM learning_path_items i JOIN personalized_learning_paths p ON p.id=i.path_id
        JOIN exam_attempts a ON a.id=p.attempt_id JOIN clos c ON c.id=i.clo_id
        LEFT JOIN course_outlines o ON o.id=i.outline_id
        WHERE a.exam_id=:e ORDER BY i.priority, o.chapter_number"""), {"e": exam_id}).mappings():
        chap = f"Chương {r['chapter_number']}. {r['chapter_name']}" if r["chapter_number"] else None
        items.setdefault(r["attempt_id"], []).append({"priority": r["priority"], "clo": r["clo_code"],
                                                      "clo_description": r["description"], "chapter": chap,
                                                      "gap": float(r["gap_pct"])})
    materials = material_suggestions(db, exam_id, e["class_section_id"], only)
    wrong_by: dict[int, list] = {}
    for attempt_id, _qid, no in wrong_items(db, exam_id, only):
        wrong_by.setdefault(attempt_id, []).append(int(no))
    answers: dict[int, list] = {}
    for r in db.execute(text("""
        SELECT r.attempt_id, COALESCE(vq.position, eq.order_index) AS no, r.is_correct, r.response_status, r.selected_option_id,
               r.score_earned, eq.points, st.p_value, b.name_vi AS bloom,
               (SELECT CONCAT('Chương ', o.chapter_number) FROM course_outlines o WHERE o.id=q.outline_id) AS chapter,
               (SELECT GROUP_CONCAT(c.clo_code ORDER BY c.clo_code) FROM question_clo_mapping m JOIN clos c ON c.id=m.clo_id
                 WHERE m.question_id=q.id) AS clos
        FROM item_level_results r JOIN exam_attempts a ON a.id=r.attempt_id
        JOIN exam_questions eq ON eq.exam_id=a.exam_id AND eq.question_id=r.question_id
        JOIN question_bank q ON q.id=r.question_id JOIN bloom_levels b ON b.id=q.bloom_level_id
        LEFT JOIN exam_version_questions vq ON vq.version_id=a.version_id AND vq.question_id=r.question_id
        LEFT JOIN item_statistics st ON st.exam_id=a.exam_id AND st.question_id=q.id
        WHERE a.exam_id=:e AND a.status='finished' AND (:o IS NULL OR a.id=:o) ORDER BY r.attempt_id, no"""), {"e": exam_id, "o": only}).mappings():
        res = "blank" if r["response_status"] == "blank" or not r["selected_option_id"] else ("correct" if r["is_correct"] else "wrong")
        answers.setdefault(r["attempt_id"], []).append({
            "no": int(r["no"]), "result": res, "chapter": r["chapter"], "clos": r["clos"], "bloom": r["bloom"],
            "score": float(r["score_earned"] or 0), "points": float(r["points"] or 0),
            "p": None if r["p_value"] is None else round(float(r["p_value"]) * 100)})
    chapters: dict[int, list] = {}
    counts: dict[int, dict] = {}
    for att, lst in answers.items():
        by: dict[str, list] = {}
        for x in lst:
            by.setdefault(x["chapter"] or "Chưa gắn chương", []).append(x["result"] == "correct")
        chapters[att] = [{"name": k, "n": len(v), "ok": sum(v), "pct": round(100 * sum(v) / len(v))} for k, v in by.items()]
        counts[att] = {r: sum(1 for x in lst if x["result"] == r) for r in ("correct", "wrong", "blank")}
    paper_review = _paper_review(db, exam_id, only, with_scans)
    finished_scores = [float(x[0]) for x in db.execute(text(
        "SELECT total_score FROM exam_attempts WHERE exam_id=:e AND status='finished'"), {"e": exam_id})]
    class_mean = round(sum(finished_scores) / len(finished_scores) * float(e["max_score"]) / raw_max, 2) if finished_scores else None
    out = []
    for a in db.execute(text("""SELECT a.id, a.status, a.total_score, s.student_code, s.full_name, s.moodle_user_id
                                FROM exam_attempts a JOIN students s ON s.id=a.student_id
                                WHERE a.exam_id=:e AND (:o IS NULL OR a.id=:o) ORDER BY s.student_code"""), {"e": exam_id, "o": only}).mappings():
        absent = a["status"] == "absent"
        p = paths.get(a["id"])
        data = {} if absent else {"clos": radar.get(a["id"], []), "summary": p["diagnostic_summary"] if p else None,
                                  "study_plan": p["recommended_study_plan"] if p else None, "items": items.get(a["id"], []),
                                  "materials": materials.get(a["id"], []),
                                  "wrong": sorted(set(wrong_by.get(a["id"], []))),
                                  "chapters": sorted(chapters.get(a["id"], []), key=lambda c: c["pct"]),
                                  "counts": counts.get(a["id"], {"correct": 0, "wrong": 0, "blank": 0}),
                                  "answers": answers.get(a["id"], []),
                                  "class_mean": class_mean, **paper_review.get(a["id"], {})}
        out.append({"student_code": a["student_code"], "full_name": a["full_name"], "moodle_user_id": a["moodle_user_id"],
                    "status": "absent" if absent else "finished",
                    "score": None if absent else round(float(a["total_score"]) * float(e["max_score"]) / raw_max, 2),
                    "max_score": float(e["max_score"]), "data": data})
    return out


def wrong_items(db: Session, exam_id: int, attempt_id: int | None = None) -> list:
    return db.execute(text("""
        SELECT r.attempt_id, r.question_id, COALESCE(vq.position, eq.order_index) AS no
        FROM item_level_results r JOIN exam_attempts a ON a.id=r.attempt_id
        JOIN exam_questions eq ON eq.exam_id=a.exam_id AND eq.question_id=r.question_id
        JOIN question_bank q ON q.id=r.question_id
        LEFT JOIN exam_version_questions vq ON vq.version_id=a.version_id AND vq.question_id=r.question_id
        WHERE a.exam_id=:e AND a.status='finished' AND r.is_correct=0 AND q.is_cancelled=0 AND (:o IS NULL OR a.id=:o)
        ORDER BY r.attempt_id, no"""), {"e": exam_id, "o": attempt_id}).fetchall()


def material_suggestions(db: Session, exam_id: int, cs_id: int | None, attempt_id: int | None = None) -> dict[int, list]:
    from ..models import SectionMaterial
    from .rag import suggest

    if not cs_id or not db.query(SectionMaterial.id).filter_by(class_section_id=cs_id, status="ready").first():
        return {}
    wrong = wrong_items(db, exam_id, attempt_id)
    if not wrong:
        return {}
    try:
        pages = suggest.for_questions(db, cs_id, sorted({q for _, q, _ in wrong}))
    except Exception:
        log.exception("Gợi ý học liệu cho bài KT %s lỗi – gửi kết quả không kèm gợi ý", exam_id)
        return {}
    explanations = _stored_explanations(db, exam_id, cs_id, pages)
    out: dict[int, list] = {}
    for attempt_id, qid, no in wrong:
        if pages.get(qid):
            item = {"question": int(no), "question_id": int(qid),
                    "pages": [{"material": p.material_title, "page": p.page_no, "heading": p.title, "url": p.url}
                              for p in pages[qid]]}
            if qid in explanations:
                item["explanation"] = explanations[qid]
            out.setdefault(attempt_id, []).append(item)
    return out


def _stored_explanations(db: Session, exam_id: int, cs_id: int, pages: dict[int, list]) -> dict[int, dict]:
    from ..models import Question
    from .rag import explain

    try:
        out = {}
        for q in db.query(Question).filter(Question.id.in_([q for q, p in pages.items() if p])).all():
            e = explain.for_question(db, cs_id, q, pages[q.id], generate_missing=False)
            if e["status"] == "ready":
                out[q.id] = {"text": e["text"], "sources": [{"material": s["title"], "page": s["page_no"], "url": s["url"]}
                                                            for s in e["sources"]]}
        return out
    except Exception:
        log.exception("Đọc lời giải thích cho bài KT %s lỗi – gửi kết quả không kèm lời giải thích", exam_id)
        return {}


def _paper_review(db: Session, exam_id: int, attempt_id: int | None = None, with_scans: bool = True) -> dict[int, dict]:
    from .paper import plain

    out: dict[int, dict] = {}
    for r in db.execute(text("""
        SELECT a.id AS attempt_id, v.version_code, vq.position, q.content, vo.displayed_label, vo.option_id AS vopt, o.content AS opt, o.is_correct,
               i.selected_option_id, i.is_correct AS got
        FROM exam_attempts a JOIN exam_versions v ON v.id=a.version_id
        JOIN exam_version_questions vq ON vq.version_id=v.id
        JOIN question_bank q ON q.id=vq.question_id
        JOIN exam_version_options vo ON vo.version_id=vq.version_id AND vo.question_id=vq.question_id
        JOIN question_options o ON o.id=vo.option_id
        LEFT JOIN item_level_results i ON i.attempt_id=a.id AND i.question_id=q.id
        WHERE a.exam_id=:e AND a.status='finished' AND a.source='scan' AND (:o IS NULL OR a.id=:o)
        ORDER BY a.id, vq.position, vo.displayed_label"""), {"e": exam_id, "o": attempt_id}).mappings():
        d = out.setdefault(r["attempt_id"], {"version": r["version_code"], "review": []})
        if not d["review"] or d["review"][-1]["no"] != int(r["position"]):
            d["review"].append({"no": int(r["position"]), "text": plain(r["content"]), "options": [], "chosen": None, "correct": None,
                                "result": "blank" if not r["selected_option_id"] else ("correct" if r["got"] else "wrong")})
        q = d["review"][-1]
        q["options"].append({"label": r["displayed_label"], "text": plain(r["opt"])})
        if r["is_correct"]:
            q["correct"] = r["displayed_label"]
        if r["selected_option_id"] and r["selected_option_id"] == r["vopt"]:
            q["chosen"] = r["displayed_label"]
    if not with_scans:
        return out
    for aid, img in db.execute(text("""SELECT attempt_id, image FROM scan_sheets
                                    WHERE exam_id=:e AND status='saved' AND attempt_id IS NOT NULL AND (:o IS NULL OR attempt_id=:o)"""),
                               {"e": exam_id, "o": attempt_id}):
        if aid in out and img:
            out[aid]["scan"] = img
    return out


def public_data(data: dict) -> dict:
    d = dict(data)
    if "items" in d:
        d["items"] = [{k: v for k, v in i.items() if k not in ("clo", "clo_description")} for i in d["items"]]
    return d


def student_view(data: dict, review_mode: str | None) -> dict:
    d = public_data(data)
    mode = review_mode or "full"
    if mode == "full" or not d:
        return d
    if mode == "score":
        keep = ("clos", "class_mean", "scan", "version")
        out = {k: d[k] for k in keep if k in d}
    else:
        out = dict(d)
        if out.get("review"):
            out["review"] = [{**q, "correct": None} for q in out["review"]]
        if out.get("materials"):
            out["materials"] = [{k: v for k, v in m.items() if k != "explanation"} for m in out["materials"]]
    out["review_mode"] = mode
    return out


def push_results(db: Session, exam: Exam, *, publish: bool | None = None) -> dict:
    # Serialize sends and withdrawals for the same exam. Otherwise an earlier
    # request can reach Moodle after a later one and undo its visibility change.
    db.refresh(exam, with_for_update=True)
    if publish is not None:
        exam.publish_flag = publish
    try:
        res = _send_results(db, exam)
    except MoodleWSError:
        exam.moodle_results_state = "failed"
        db.commit()
        raise
    # The Moodle plugin updates visibility for the whole exam even when some
    # student accounts could not be matched. That still confirms a withdrawal.
    exam.moodle_results_state = (
        "partial" if exam.publish_flag and (res["saved"] < res["sent"] or res["notfound"]) else "synced"
    )
    state = exam.moodle_results_state
    db.commit()
    return {**res, "moodle_results_state": state}


def _send_results(db: Session, exam: Exam) -> dict:
    cs = exam.class_section
    if not cs.moodle_course_id:
        raise MoodleWSError("Lớp học phần chưa gắn với khóa học Moodle (moodle_course_id)")
    rows = student_results(db, exam.id)
    payload = [{"userid": r["moodle_user_id"] or 0, "username": r["student_code"], "status": r["status"],
                "score": r["score"], "maxscore": r["max_score"],
                "data": json.dumps(student_view(r["data"], exam.review_mode), ensure_ascii=False)} for r in rows]
    res = call("local_clo_push_results", {"examref": exam.id, "courseid": cs.moodle_course_id,
                                          "quizid": exam.moodle_quiz_id or 0, "title": exam.exam_title,
                                          "published": bool(exam.publish_flag), "results": payload}, timeout=120)
    res["sent"] = len(payload)
    return res


def _split_name(full: str) -> tuple[str, str]:
    parts = (full or "").split()
    return (parts[-1], " ".join(parts[:-1])) if len(parts) > 1 else ((parts[0] if parts else "-"), "-")


def provision_section(db: Session, cs) -> dict:
    lec = cs.lecturer
    lec_user = db.execute(text("SELECT COALESCE(moodle_username, username) AS username, email FROM users WHERE id=:i"), {"i": lec.user_id}).first() if lec.user_id else None
    if not lec_user:
        raise MoodleWSError("Giảng viên phụ trách chưa có tài khoản đăng nhập – không tạo được giáo viên trên Moodle")
    if lec.moodle_identity_verified is not None:
        if not lec.moodle_identity_verified:
            raise MoodleWSError("Cần xác minh định danh Moodle của giảng viên trước khi đồng bộ lớp")
        ensure_lecturer_identity(lec, lec_user.username, lec_user.email)
    fn, ln = _split_name(lec.full_name)
    teachers = [{"username": lec_user.username, "firstname": fn, "lastname": ln, "email": lec_user.email or "",
                 "idnumber": lec.lecturer_code}]
    rows = db.execute(text("""SELECT s.id, s.student_code, s.full_name, u.username, u.email FROM enrollments e
                              JOIN students s ON s.id = e.student_id LEFT JOIN users u ON u.id = s.user_id
                              WHERE e.class_section_id=:c AND e.status='active' ORDER BY s.student_code"""), {"c": cs.id}).all()
    students, by_name = [], {}
    for r in rows:
        uname = (r.username or r.student_code).strip().lower()
        f, l = _split_name(r.full_name)
        students.append({"username": uname, "firstname": f, "lastname": l, "email": r.email or "", "idnumber": r.student_code})
        by_name[uname] = r.id
    c = cs.course
    others = [r[0] for r in db.execute(text("""
        SELECT COALESCE(u.moodle_username, u.username) FROM users u LEFT JOIN lecturers l ON l.user_id=u.id
        WHERE u.role='lecturer' AND COALESCE(u.moodle_username, u.username)<>:u
          AND (l.moodle_identity_verified IS NULL OR l.moodle_identity_verified=1)
    """), {"u": lec_user.username})]
    res = call("local_clo_provision_course", {
        "shortname": cs.section_code, "idnumber": cs.section_code,
        "fullname": f"{c.course_name} – {cs.section_code}", "newuserpassword": settings.moodle_new_user_password,
        "teachers": teachers, "students": students, "removeteachers": others,
        "forcepasswordchange": 0 if settings.demo_mode else 1}, timeout=300)
    mid = int(res["courseid"])
    clash = db.execute(text("SELECT id FROM class_sections WHERE moodle_course_id=:m AND id<>:c"), {"m": mid, "c": cs.id}).scalar()
    if clash:
        raise MoodleWSError(f"Khóa học Moodle #{mid} (mã {cs.section_code}) đang gắn với lớp học phần khác (id {clash})")
    cs.moodle_course_id = mid
    for u in res.get("users", []):
        sid = by_name.get(u["username"])
        if sid and not db.execute(text("SELECT 1 FROM students WHERE moodle_user_id=:m AND id<>:s"), {"m": u["userid"], "s": sid}).scalar():
            db.execute(text("UPDATE students SET moodle_user_id=:m WHERE id=:s AND moodle_user_id IS NULL"), {"m": u["userid"], "s": sid})
    db.flush()
    return {"moodle_course_id": mid, "created": bool(res.get("created")), "users_created": res.get("usersmade", 0),
            "enrolled": res.get("enrolled", 0), "teachers_removed": res.get("unenrolled", 0), "n_students": len(students)}


def person(lec_code: str, full_name: str, username: str, email: str = "") -> dict:
    fn, ln = _split_name(full_name)
    return {"username": username, "firstname": fn, "lastname": ln, "email": email or "", "idnumber": lec_code}


def ensure_users(people: list[dict]) -> dict:
    return call("local_clo_ensure_users", {"users": people, "newuserpassword": settings.moodle_new_user_password,
                                           "forcepasswordchange": 0 if settings.demo_mode else 1}, timeout=120)


def ensure_lecturer_identity(lecturer, username: str, email: str | None) -> dict:
    from .accounts import new_password

    if not email:
        raise MoodleWSError("Hồ sơ chưa có email định danh")
    result = call("local_clo_ensure_users", {
        "users": [person(lecturer.lecturer_code, lecturer.full_name, username, email)],
        "newuserpassword": new_password(),
        "forcepasswordchange": 1,
        "strictidentity": True,
    }, timeout=120)
    if not any(u["username"] == username for u in result.get("users", [])):
        raise MoodleWSError("Moodle chưa xác nhận tài khoản giảng viên")
    return result


def delete_course(moodle_course_id: int, section_code: str) -> dict:
    return call("local_clo_delete_course", {"courseid": moodle_course_id, "idnumber": section_code}, timeout=300)


def set_user_suspended(username: str, suspended: bool, *, idnumber: str = "", email: str = "") -> dict:
    payload = {"username": username, "suspended": suspended}
    if idnumber:
        payload.update(idnumber=idnumber, email=email)
    return call("local_clo_set_user_suspended", payload)
