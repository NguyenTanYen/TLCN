from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import check_course_access, check_moodle_identity, check_section_access, require
from ..models import CLO, CLOPLOMapping, ClassSection, Course, CourseOutline, Lecturer, PLO, Semester, User
from ..services import outcomes
from ..services.rag import synonyms
from ..services.semesters import TERM_VI, ensure_semester
from ..services.units import FACULTY_UNIT

router = APIRouter(prefix="/api", tags=["UC-12 Học phần, chương, CLO, lớp học phần"])


class CourseIn(BaseModel):
    course_code: str = Field(min_length=2, max_length=20)
    course_name: str = Field(min_length=2, max_length=255)
    credits: int = Field(ge=1, le=20)
    clo_target_pct: float = Field(default=75, ge=0, le=100)
    credits_theory: Optional[int] = Field(default=None, ge=0, le=20)
    credits_practice: Optional[int] = Field(default=None, ge=0, le=20)
    course_structure: Optional[str] = Field(default=None, max_length=30)
    prerequisites: Optional[str] = Field(default=None, max_length=255)
    description: Optional[str] = None
    managing_unit: str = Field(default=FACULTY_UNIT, min_length=2, max_length=150)
    program_ids: Optional[list[int]] = None


class CourseUpd(BaseModel):
    course_name: Optional[str] = Field(default=None, min_length=2, max_length=255)
    credits: Optional[int] = Field(default=None, ge=1, le=20)
    clo_target_pct: Optional[float] = Field(default=None, ge=0, le=100)
    credits_theory: Optional[int] = Field(default=None, ge=0, le=20)
    credits_practice: Optional[int] = Field(default=None, ge=0, le=20)
    course_structure: Optional[str] = Field(default=None, max_length=30)
    prerequisites: Optional[str] = Field(default=None, max_length=255)
    description: Optional[str] = None
    managing_unit: Optional[str] = Field(default=None, min_length=2, max_length=150)


class CourseSynonymsIn(BaseModel):
    content: str = Field(max_length=synonyms.MAX_BYTES)
    previous: str | None = Field(max_length=synonyms.MAX_BYTES)


class OutlineIn(BaseModel):
    chapter_number: int = Field(ge=1, le=99)
    chapter_name: str = Field(min_length=1, max_length=255)
    content: Optional[str] = None
    theory_hours: Optional[int] = Field(default=None, ge=0, le=500)
    practice_hours: Optional[int] = Field(default=None, ge=0, le=500)
    teaching_activities: Optional[str] = None
    clo_ids: Optional[list[int]] = None


def _outline_detail(db: Session, o: CourseOutline, body: OutlineIn) -> None:
    for k in ("content", "theory_hours", "practice_hours", "teaching_activities"):
        if k in body.model_fields_set:
            v = getattr(body, k)
            setattr(o, k, (v.strip() or None) if isinstance(v, str) else v)
    if body.clo_ids is not None:
        clos = db.query(CLO).filter(CLO.id.in_(set(body.clo_ids))).all() if body.clo_ids else []
        if len(clos) != len(set(body.clo_ids)) or any(x.course_id != o.course_id for x in clos):
            raise HTTPException(422, "CLO không thuộc môn học này")
        o.clos = clos


class PLOMapIn(BaseModel):
    plo_id: int
    level: Literal["I", "R", "M"] = "R"


class PIMapIn(BaseModel):
    pi_id: int
    level: Literal["I", "R", "M"] = "R"


class CLOUpd(BaseModel):
    clo_code: str = Field(min_length=1, max_length=10)
    description: str = Field(min_length=3)
    bloom_level_id: Optional[int] = Field(default=None, ge=1, le=6)
    plos: list[PLOMapIn] = []
    pis: list[PIMapIn] = []


class SectionIn(BaseModel):
    course_id: int
    semester_id: int
    lecturer_id: int
    section_code: str = Field(min_length=2, max_length=30)


def _course(db: Session, cid: int) -> Course:
    c = db.get(Course, cid)
    if not c:
        raise HTTPException(404, "Không tìm thấy môn học")
    return c


def _plos(db: Session, maps: list[PLOMapIn]):
    seen = set()
    for m in maps:
        if m.plo_id in seen:
            raise HTTPException(422, "Mỗi PLO chỉ được ánh xạ một lần")
        seen.add(m.plo_id)
        if not db.get(PLO, m.plo_id):
            raise HTTPException(422, f"PLO {m.plo_id} không tồn tại")


@router.post("/courses", status_code=201)
def create_course(body: CourseIn, db: Session = Depends(get_db), _=Depends(require("admin"))):
    if db.query(Course).filter_by(course_code=body.course_code.strip()).first():
        raise HTTPException(409, f"Đã có môn học mã {body.course_code}")
    c = Course(**{**body.model_dump(exclude={"program_ids"}), "course_code": body.course_code.strip(), "course_name": body.course_name.strip()})
    db.add(c); db.flush()
    if body.program_ids is None:
        db.execute(text("INSERT IGNORE INTO program_courses (program_id, course_id) SELECT id, :c FROM programs"), {"c": c.id})
    for pid in body.program_ids or []:
        if not db.execute(text("SELECT 1 FROM programs WHERE id=:p"), {"p": pid}).scalar():
            raise HTTPException(422, f"CTĐT {pid} không tồn tại")
        db.execute(text("INSERT IGNORE INTO program_courses (program_id, course_id) VALUES (:p, :c)"), {"p": pid, "c": c.id})
    db.commit()
    return {"id": c.id}


@router.put("/courses/{cid}")
def update_course(cid: int, body: CourseUpd, db: Session = Depends(get_db), _=Depends(require("admin"))):
    c = _course(db, cid)
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(c, k, v)
    db.commit()
    return {"ok": True}


@router.get("/courses/{cid}/synonyms")
def course_synonyms(cid: int, db: Session = Depends(get_db), u: User = Depends(require("admin", "lecturer"))):
    check_course_access(db, u, cid)
    c = _course(db, cid)
    can_edit = _can_edit_course_synonyms(db, u, cid)
    if c.rag_synonyms is not None:
        return {"content": c.rag_synonyms, "source": "custom", "can_edit": can_edit}
    content = synonyms.default_text(c.course_code)
    return {"content": content, "source": "default" if content is not None else "none", "can_edit": can_edit}


def _can_edit_course_synonyms(db: Session, u: User, cid: int) -> bool:
    if u.role == "admin":
        return True
    if not u.lecturer:
        return False
    return db.query(ClassSection.id).filter_by(course_id=cid, lecturer_id=u.lecturer.id).first() is not None


@router.put("/courses/{cid}/synonyms")
def save_course_synonyms(cid: int, body: CourseSynonymsIn, db: Session = Depends(get_db),
                         u: User = Depends(require("admin", "lecturer"))):
    check_course_access(db, u, cid)
    if not _can_edit_course_synonyms(db, u, cid):
        raise HTTPException(403, "Chỉ quản trị viên hoặc giảng viên đứng lớp thuộc học phần mới được sửa từ điển.")
    c = db.query(Course).filter_by(id=cid).with_for_update().one_or_none()
    if c is None:
        raise HTTPException(404, "Không tìm thấy môn học")
    current = c.rag_synonyms if c.rag_synonyms is not None else synonyms.default_text(c.course_code)
    try:
        content = synonyms.validate(body.content, previous=current)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    if current != body.previous and current != content:
        raise HTTPException(409, "Từ điển đã thay đổi. Hãy đóng trình sửa, tải lại từ điển và thử lại.")
    c.rag_synonyms = content
    db.commit()
    return {"content": content, "source": "custom", "can_edit": True}


@router.get("/courses/{cid}/setup")
def course_setup(cid: int, db: Session = Depends(get_db), u: User = Depends(require("admin", "lecturer"))):
    _course(db, cid)
    check_course_access(db, u, cid)
    q = lambda sql: db.execute(text(sql), {"c": cid}).scalar()
    n_ch = q("SELECT COUNT(*) FROM course_outlines WHERE course_id=:c")
    n_clo = q("SELECT COUNT(*) FROM clos WHERE course_id=:c")
    n_clo_noplo = q("SELECT COUNT(*) FROM clos c WHERE c.course_id=:c AND NOT EXISTS (SELECT 1 FROM clo_plo_mapping m WHERE m.clo_id=c.id)")
    n_cs = q("SELECT COUNT(*) FROM class_sections WHERE course_id=:c")
    n_plan = q("""SELECT COUNT(DISTINCT p.clo_id) FROM clo_assessment_plans p JOIN clos c ON c.id=p.clo_id WHERE c.course_id=:c""")
    syl = db.execute(text("""SELECT MAX(CASE WHEN status='approved' THEN version_no END), MAX(version_no)
                             FROM course_syllabi WHERE course_id=:c"""), {"c": cid}).one()
    n_q = q("SELECT COUNT(*) FROM question_bank WHERE course_id=:c AND question_type='multichoice' AND is_cancelled=0")
    n_tag = q("""SELECT COUNT(*) FROM question_bank q WHERE q.course_id=:c AND q.question_type='multichoice' AND q.is_cancelled=0 AND q.bloom_level_id IS NOT NULL
                 AND EXISTS (SELECT 1 FROM question_clo_mapping m WHERE m.question_id=q.id)""")
    n_clo_noq = q("""SELECT COUNT(*) FROM clos c WHERE c.course_id=:c AND NOT EXISTS (SELECT 1 FROM question_clo_mapping m
                     JOIN question_bank b ON b.id=m.question_id AND b.is_cancelled=0 WHERE m.clo_id=c.id)""")
    steps = [
        {"key": "section", "label": "Lớp học phần và GV phụ trách", "ok": n_cs > 0, "detail": f"{n_cs} lớp HP"},
        {"key": "chapters", "label": "Đề cương: các chương", "ok": n_ch > 0, "detail": f"{n_ch} chương"},
        {"key": "clos", "label": "CLO và ánh xạ PLO (I/R/M)", "ok": n_clo > 0 and n_clo_noplo == 0,
         "detail": f"{n_clo} CLO" + (f", {n_clo_noplo} CLO chưa ánh xạ PLO" if n_clo_noplo else "")},
        {"key": "plans", "label": "Kế hoạch đánh giá CLO", "ok": n_clo > 0 and n_plan >= n_clo,
         "detail": f"{n_plan}/{n_clo} CLO có kế hoạch (thiếu thì dùng ngưỡng 60%, chỉ tiêu của môn)"},
        {"key": "questions", "label": "Ngân hàng câu hỏi đã gán CLO/Bloom", "ok": n_tag > 0 and n_clo_noq == 0,
         "detail": f"{n_tag}/{n_q} câu đã gán" + (f"; {n_clo_noq} CLO chưa có câu hỏi" if n_clo_noq else "")},
        {"key": "syllabus", "label": "Đề cương chi tiết đã được quản trị viên duyệt", "ok": syl[0] is not None,
         "detail": f"đang áp dụng phiên bản {syl[0]}" + (f", có bản nháp {syl[1]}" if syl[1] != syl[0] else "") if syl[0]
                   else (f"bản nháp {syl[1]} chưa duyệt" if syl[1] else "chưa soạn")},
    ]
    return {"course_id": cid, "steps": steps, "ready": all(s["ok"] for s in steps if s["key"] not in ("plans", "syllabus"))}


@router.post("/courses/{cid}/outlines", status_code=201)
def create_outline(cid: int, body: OutlineIn, db: Session = Depends(get_db), _=Depends(require("admin"))):
    _course(db, cid)
    if db.query(CourseOutline).filter_by(course_id=cid, chapter_number=body.chapter_number).first():
        raise HTTPException(409, f"Môn học đã có chương {body.chapter_number}")
    o = CourseOutline(course_id=cid, chapter_number=body.chapter_number, chapter_name=body.chapter_name.strip())
    _outline_detail(db, o, body)
    db.add(o); db.commit()
    return {"id": o.id}


@router.put("/outlines/{oid}")
def update_outline(oid: int, body: OutlineIn, db: Session = Depends(get_db), _=Depends(require("admin"))):
    o = db.get(CourseOutline, oid)
    if not o:
        raise HTTPException(404, "Không tìm thấy chương")
    dup = db.query(CourseOutline).filter(CourseOutline.course_id == o.course_id, CourseOutline.chapter_number == body.chapter_number,
                                         CourseOutline.id != oid).first()
    if dup:
        raise HTTPException(409, f"Môn học đã có chương {body.chapter_number}")
    o.chapter_number, o.chapter_name = body.chapter_number, body.chapter_name.strip()
    _outline_detail(db, o, body)
    db.commit()
    return {"ok": True}


@router.delete("/outlines/{oid}")
def delete_outline(oid: int, db: Session = Depends(get_db), _=Depends(require("admin"))):
    o = db.get(CourseOutline, oid)
    if not o:
        raise HTTPException(404, "Không tìm thấy chương")
    n = db.execute(text("SELECT COUNT(*) FROM question_bank WHERE outline_id=:o"), {"o": oid}).scalar()
    if n:
        raise HTTPException(409, f"Chương đang được {n} câu hỏi sử dụng – chuyển các câu sang chương khác trước khi xóa")
    db.delete(o); db.commit()
    return {"deleted": oid}


@router.put("/clos/{clo_id}")
def update_clo(clo_id: int, body: CLOUpd, db: Session = Depends(get_db), _=Depends(require("admin"))):
    clo = db.get(CLO, clo_id)
    if not clo:
        raise HTTPException(404, "Không tìm thấy CLO")
    if db.query(CLO).filter(CLO.course_id == clo.course_id, CLO.clo_code == body.clo_code.strip(), CLO.id != clo_id).first():
        raise HTTPException(409, f"Môn học đã có {body.clo_code}")
    clo.clo_code, clo.description, clo.bloom_level_id = body.clo_code.strip(), body.description.strip(), body.bloom_level_id
    if body.pis:
        try:
            outcomes.set_clo_pis(db, clo, [(m.pi_id, m.level) for m in body.pis])
        except ValueError as ex:
            raise HTTPException(422, str(ex))
    else:
        _plos(db, body.plos)
        clo.pi_links.clear()
        db.query(CLOPLOMapping).filter_by(clo_id=clo_id).delete()
        for m in body.plos:
            db.add(CLOPLOMapping(clo_id=clo_id, plo_id=m.plo_id, level=m.level))
    db.commit()
    return {"ok": True}


@router.delete("/clos/{clo_id}")
def delete_clo(clo_id: int, db: Session = Depends(get_db), _=Depends(require("admin"))):
    clo = db.get(CLO, clo_id)
    if not clo:
        raise HTTPException(404, "Không tìm thấy CLO")
    used = db.execute(text("""SELECT (SELECT COUNT(*) FROM question_clo_mapping WHERE clo_id=:c)
                                   + (SELECT COUNT(*) FROM attempt_clo_results WHERE clo_id=:c)
                                   + (SELECT COUNT(*) FROM pi_plan_clos WHERE clo_id=:c)"""), {"c": clo_id}).scalar()
    if used:
        raise HTTPException(409, "CLO đã được gán cho câu hỏi, có kết quả đo hoặc là minh chứng của kế hoạch PI – không xóa được (có thể sửa nội dung)")
    db.delete(clo); db.commit()
    return {"deleted": clo_id}


def _auto_provision(db: Session, cs: ClassSection) -> dict:
    from ..services import lms
    if not lms.configured():
        return {"status": "skipped", "message": "Chưa cấu hình kết nối Moodle – lớp chỉ có trên hệ thống"}
    try:
        r = lms.provision_section(db, cs)
        db.commit()
        return {"status": "ok", **r}
    except lms.MoodleWSError as ex:
        db.rollback()
        return {"status": "error", "message": str(ex)}


@router.post("/class-sections/{cs_id}/moodle-provision")
def provision_moodle_course(cs_id: int, db: Session = Depends(get_db), u: User = Depends(require("admin", "lecturer"))):
    from ..services import lms
    cs = check_section_access(db, u, cs_id)
    if not lms.configured():
        raise HTTPException(503, "Chưa cấu hình kết nối Moodle (MOODLE_URL, MOODLE_WS_TOKEN)")
    try:
        r = lms.provision_section(db, cs)
    except lms.MoodleWSError as ex:
        db.rollback()
        raise HTTPException(502, str(ex))
    db.commit()
    return r


@router.post("/class-sections", status_code=201)
def create_section(body: SectionIn, db: Session = Depends(get_db), _=Depends(require("admin"))):
    _course(db, body.course_id)
    for t, i, msg in (("semesters", body.semester_id, "Học kỳ"), ("lecturers", body.lecturer_id, "Giảng viên")):
        if not db.execute(text(f"SELECT 1 FROM {t} WHERE id=:i"), {"i": i}).scalar():
            raise HTTPException(422, f"{msg} không tồn tại")
    if db.query(ClassSection).filter_by(semester_id=body.semester_id, section_code=body.section_code.strip()).first():
        raise HTTPException(409, f"Học kỳ này đã có lớp {body.section_code}")
    cs = ClassSection(course_id=body.course_id, semester_id=body.semester_id, lecturer_id=body.lecturer_id,
                      section_code=body.section_code.strip())
    db.add(cs); db.commit()
    return {"id": cs.id, "moodle": _auto_provision(db, cs)}


@router.put("/class-sections/{cs_id}")
def update_section(cs_id: int, body: SectionIn, db: Session = Depends(get_db), u: User = Depends(require("admin"))):
    cs = check_section_access(db, u, cs_id)
    has_exams = db.execute(text("SELECT COUNT(*) FROM exams WHERE class_section_id=:c"), {"c": cs_id}).scalar()
    if has_exams and (body.course_id != cs.course_id or body.semester_id != cs.semester_id):
        raise HTTPException(409, "Lớp HP đã có bài kiểm tra – không đổi được môn học hoặc học kỳ")
    if db.query(ClassSection).filter(ClassSection.semester_id == body.semester_id, ClassSection.section_code == body.section_code.strip(),
                                     ClassSection.id != cs_id).first():
        raise HTTPException(409, f"Học kỳ này đã có lớp {body.section_code}")
    _course(db, body.course_id)
    if not db.get(Semester, body.semester_id):
        raise HTTPException(422, "Học kỳ không tồn tại")
    if not db.get(Lecturer, body.lecturer_id):
        raise HTTPException(422, "Giảng viên không tồn tại")
    old_lec = cs.lecturer_id
    cs.course_id, cs.semester_id, cs.lecturer_id, cs.section_code = body.course_id, body.semester_id, body.lecturer_id, body.section_code.strip()
    db.commit()
    return {"ok": True, "moodle": _auto_provision(db, cs) if (old_lec != cs.lecturer_id or not cs.moodle_course_id) else None}


@router.delete("/class-sections/{cs_id}")
def delete_section(cs_id: int, confirmed: bool = False, db: Session = Depends(get_db), u: User = Depends(require("admin"))):
    from ..services import lms
    cs = check_section_access(db, u, cs_id)
    db.refresh(cs, with_for_update=True)
    if not confirmed and db.execute(text("SELECT COUNT(*) FROM exams WHERE class_section_id=:c"), {"c": cs_id}).scalar():
        raise HTTPException(409, "Lớp HP đã có bài kiểm tra – không xóa được")
    moodle = None
    mid = cs.moodle_course_id
    if confirmed:
        from ..services.results import recompute_pi_plans
        db.execute(text("SELECT id FROM exams WHERE class_section_id=:c FOR UPDATE"), {"c": cs_id}).all()
        db.execute(text("""DELETE a FROM exam_attempts a JOIN exams e ON e.id=a.exam_id
                           WHERE e.class_section_id=:c"""), {"c": cs_id})
        db.execute(text("DELETE FROM exams WHERE class_section_id=:c"), {"c": cs_id})
        db.execute(text("DELETE FROM class_sections WHERE id=:c"), {"c": cs_id})
        recompute_pi_plans(db, course_id=cs.course_id, semester_id=cs.semester_id, commit=False)
    if mid:
        if db.execute(text("SELECT COUNT(*) FROM class_sections WHERE moodle_course_id=:m AND id<>:c"), {"m": mid, "c": cs_id}).scalar():
            moodle = {"status": "kept", "message": "Khóa học Moodle còn gắn với lớp khác nên được giữ nguyên"}
        elif not lms.configured():
            moodle = {"status": "skipped", "message": "Chưa cấu hình kết nối Moodle – khóa học trên Moodle chưa bị xóa"}
        else:
            try:
                r = lms.delete_course(mid, cs.section_code)
            except lms.MoodleWSError as ex:
                raise HTTPException(502, f"Không xóa được khóa học trên Moodle nên chưa xóa lớp: {ex}")
            if r.get("deleted"):
                moodle = {"status": "ok", "message": "Đã xóa khóa học trên Moodle"}
            elif r.get("reason") == "missing":
                moodle = {"status": "ok", "message": "Khóa học không còn trên Moodle"}
            else:
                moodle = {"status": "kept", "message": "Khóa học Moodle không do hệ thống tạo (mã khác mã lớp) nên được giữ nguyên"}
    if confirmed and moodle and moodle["status"] != "ok":
        raise HTTPException(409, moodle["message"] + ". Chưa xóa lớp trên hệ thống.")
    if not confirmed:
        db.execute(text("DELETE FROM enrollments WHERE class_section_id=:c"), {"c": cs_id})
        db.execute(text("DELETE FROM class_sections WHERE id=:c"), {"c": cs_id})
    db.commit()
    return {"deleted": cs_id, "moodle": moodle}


class NewSemesterIn(BaseModel):
    academic_year: str = Field(pattern=r"^[0-9]{4}-[0-9]{4}$")
    term: Literal[1, 2, 3]


class MoodleImportIn(BaseModel):
    course_id: int
    semester_id: Optional[int] = None
    new_semester: Optional[NewSemesterIn] = None
    section_code: str = Field(min_length=2, max_length=30)
    lecturer_id: Optional[int] = None


def _norm(s) -> str:
    import unicodedata
    return " ".join(unicodedata.normalize("NFC", str(s or "")).lower().split())


def _semester_of(ts: int) -> dict:
    import datetime as dt
    d = dt.date.fromtimestamp(ts)
    y0 = d.year if d.month >= 8 else d.year - 1
    term = 1 if (d.month >= 8 or d.month == 1) else 2 if d.month <= 6 else 3
    return {"academic_year": f"{y0}-{y0 + 1}", "term": term, "name": f"{TERM_VI[term]} {str(y0)[2:]}-{str(y0 + 1)[2:]}"}


def _get_or_create_semester(db: Session, s: "NewSemesterIn") -> int:
    try:
        return ensure_semester(db, s.academic_year, s.term)[0]
    except ValueError as ex:
        raise HTTPException(422, str(ex))


def _sync_roster(db: Session, cs_id: int, moodle_course_id: int) -> int:
    from ..services import moodle
    n = 0
    for r in moodle.course_roster(db, moodle_course_id):
        sid = db.execute(text("SELECT id FROM students WHERE moodle_user_id=:m"), {"m": r["mdl_user_id"]}).scalar()
        if not sid:
            row = db.execute(text("SELECT id, moodle_user_id FROM students WHERE student_code=:c"), {"c": r["student_code"]}).first()
            if row:
                sid = row[0]
                if row[1] is None:
                    db.execute(text("UPDATE students SET moodle_user_id=:m WHERE id=:i"), {"m": r["mdl_user_id"], "i": sid})
            else:
                sid = db.execute(text("INSERT INTO students (student_code, full_name, moodle_user_id) VALUES (:c, :n, :m)"),
                                 {"c": r["student_code"][:100], "n": (r["full_name"] or r["student_code"])[:100], "m": r["mdl_user_id"]}).lastrowid
        n += db.execute(text("INSERT IGNORE INTO enrollments (class_section_id, student_id) VALUES (:cs, :s)"), {"cs": cs_id, "s": sid}).rowcount
    return n


def _need_moodle():
    from ..services import moodle
    if not moodle.moodle_available():
        raise HTTPException(502, "Lỗi kết nối LMS: không đọc được CSDL Moodle")
    return moodle


@router.get("/moodle/my-courses")
def my_moodle_courses(db: Session = Depends(get_db), u: User = Depends(require("admin", "lecturer"))):
    check_moodle_identity(db, u)
    moodle = _need_moodle()
    rows = moodle.teacher_courses(db, None if u.role == "admin" else u.lms_username)
    linked = {r[0]: r for r in db.execute(text("""SELECT cs.moodle_course_id, cs.id, cs.section_code, l.full_name FROM class_sections cs
                                                  JOIN lecturers l ON l.id=cs.lecturer_id WHERE cs.moodle_course_id IS NOT NULL"""))}
    courses = db.execute(text("SELECT id, course_code, course_name FROM courses")).all()
    sems = db.execute(text("SELECT id, UNIX_TIMESTAMP(start_date), UNIX_TIMESTAMP(end_date) FROM semesters ORDER BY start_date DESC")).all()
    lecs = db.execute(text("SELECT l.id, l.lecturer_code, COALESCE(u.moodle_username, u.username) FROM lecturers l LEFT JOIN users u ON u.id=l.user_id")).all()
    out = []
    for r in rows:
        hay = " ".join(str(r[k] or "") for k in ("shortname", "idnumber", "fullname")).upper()
        sug_course = next((c[0] for c in sorted(courses, key=lambda c: -len(c[1])) if c[1].upper() in hay), None)
        if not sug_course:
            full = _norm(r["fullname"])
            sug_course = next((c[0] for c in courses if _norm(c[2]) and (_norm(c[2]) == full or full.startswith(_norm(c[2]) + " "))), None)
        st = int(r["startdate"] or 0)
        sug_sem = next((s[0] for s in sems if st and s[1] and s[2] and s[1] - 30 * 86400 <= st <= s[2]), None)
        new_sem = None
        if not sug_sem and st > 0:
            new_sem = _semester_of(st)
            sug_sem = next((s[0] for s in db.execute(text("SELECT id FROM semesters WHERE academic_year=:y AND term=:t"),
                                                    {"y": new_sem["academic_year"], "t": new_sem["term"]})), None)
            new_sem = None if sug_sem else new_sem
        if not sug_sem and not new_sem and sems:
            sug_sem = sems[0][0]
        names = {t["username"] for t in r["teachers"]} | {t["idnumber"] for t in r["teachers"] if t["idnumber"]}
        sug_lec = next((l[0] for l in lecs if l[2] in names or l[1] in names), None)
        cs = linked.get(r["id"])
        out.append({"moodle_course_id": r["id"], "shortname": r["shortname"], "fullname": r["fullname"], "category": r["category"],
                    "visible": bool(r["visible"]), "teachers": r["teachers"], "n_students": r["n_students"],
                    "section": {"id": cs[1], "section_code": cs[2], "lecturer": cs[3]} if cs else None,
                    "suggest": {"course_id": sug_course, "semester_id": sug_sem, "new_semester": new_sem, "lecturer_id": sug_lec,
                                "section_code": (r["shortname"] or f"MOODLE_{r['id']}")[:30]}})
    return out


@router.post("/moodle/courses/{mid}/import", status_code=201)
def import_moodle_course(mid: int, body: MoodleImportIn, db: Session = Depends(get_db), u: User = Depends(require("admin", "lecturer"))):
    check_moodle_identity(db, u)
    moodle = _need_moodle()
    if not moodle.course_exists(db, mid):
        raise HTTPException(404, f"Không có khóa học Moodle id = {mid}")
    other = db.execute(text("SELECT section_code FROM class_sections WHERE moodle_course_id=:m"), {"m": mid}).scalar()
    if other:
        raise HTTPException(409, f"Khóa học Moodle {mid} đã gắn với lớp học phần {other}")
    if u.role == "admin":
        if not body.lecturer_id:
            raise HTTPException(422, "Chọn giảng viên phụ trách")
        lecturer_id = body.lecturer_id
    else:
        if not u.lecturer:
            raise HTTPException(403, "Tài khoản chưa được khai báo là giảng viên")
        if not moodle.is_course_teacher(db, u.lms_username, mid):
            raise HTTPException(403, "Bạn không phải giảng viên của khóa học này trên Moodle")
        lecturer_id = u.lecturer.id
    _course(db, body.course_id)
    if body.semester_id is None and body.new_semester is None:
        raise HTTPException(422, "Chọn học kỳ")
    for t, i, msg in (("semesters", body.semester_id, "Học kỳ"), ("lecturers", lecturer_id, "Giảng viên")):
        if i is not None and not db.execute(text(f"SELECT 1 FROM {t} WHERE id=:i"), {"i": i}).scalar():
            raise HTTPException(422, f"{msg} không tồn tại")
    semester_id = body.semester_id or _get_or_create_semester(db, body.new_semester)
    if db.query(ClassSection).filter_by(semester_id=semester_id, section_code=body.section_code.strip()).first():
        raise HTTPException(409, f"Học kỳ này đã có lớp {body.section_code}")
    cs = ClassSection(course_id=body.course_id, semester_id=semester_id, lecturer_id=lecturer_id,
                      section_code=body.section_code.strip(), moodle_course_id=mid)
    db.add(cs); db.flush()
    n = _sync_roster(db, cs.id, mid)
    db.commit()
    return {"id": cs.id, "n_students": n}


@router.post("/class-sections/{cs_id}/moodle-roster")
def refresh_roster(cs_id: int, db: Session = Depends(get_db), u: User = Depends(require("admin", "lecturer"))):
    cs = check_section_access(db, u, cs_id)
    if not cs.moodle_course_id:
        raise HTTPException(422, "Lớp học phần chưa gắn khóa học Moodle")
    _need_moodle()
    n = _sync_roster(db, cs.id, int(cs.moodle_course_id))
    db.commit()
    total = db.execute(text("SELECT COUNT(*) FROM enrollments WHERE class_section_id=:c AND status='active'"), {"c": cs_id}).scalar()
    return {"added": n, "n_students": total}


def _autolink(db: Session, u: User, cs: ClassSection) -> dict:
    from ..deps import check_moodle_course
    from ..services import moodle
    if cs.moodle_course_id:
        return {"id": cs.id, "section_code": cs.section_code, "moodle_course_id": cs.moodle_course_id, "status": "đã gắn"}
    found = moodle.find_course_by_code(db, cs.section_code)
    if not found:
        return {"id": cs.id, "section_code": cs.section_code, "moodle_course_id": None,
                "status": "không có khóa học Moodle trùng mã lớp (shortname hoặc mã khóa học)"}
    if len(found) > 1:
        return {"id": cs.id, "section_code": cs.section_code, "moodle_course_id": None,
                "status": f"có {len(found)} khóa học Moodle trùng mã lớp – gắn thủ công"}
    try:
        check_moodle_course(db, u, cs, found[0])
    except HTTPException as ex:
        return {"id": cs.id, "section_code": cs.section_code, "moodle_course_id": None, "status": ex.detail}
    cs.moodle_course_id = found[0]
    db.flush()
    return {"id": cs.id, "section_code": cs.section_code, "moodle_course_id": found[0], "status": "vừa gắn theo mã lớp"}


@router.post("/class-sections/{cs_id}/moodle-autolink")
def moodle_autolink(cs_id: int, db: Session = Depends(get_db), u: User = Depends(require("admin", "lecturer"))):
    cs = check_section_access(db, u, cs_id)
    _need_moodle()
    r = _autolink(db, u, cs)
    db.commit()
    if not r["moodle_course_id"]:
        raise HTTPException(404, r["status"])
    return r


@router.post("/courses/{cid}/moodle-sync-sections")
def sync_course_sections(cid: int, db: Session = Depends(get_db), u: User = Depends(require("admin", "lecturer"))):
    _course(db, cid)
    check_course_access(db, u, cid)
    _need_moodle()
    q = db.query(ClassSection).filter_by(course_id=cid)
    if u.role == "lecturer":
        q = q.filter_by(lecturer_id=u.lecturer.id if u.lecturer else 0)
    out = []
    for cs in q.order_by(ClassSection.section_code).all():
        r = _autolink(db, u, cs)
        if cs.moodle_course_id:
            r["added_students"] = _sync_roster(db, cs.id, int(cs.moodle_course_id))
        out.append(r)
    db.commit()
    return {"sections": out}
