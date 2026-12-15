
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import Response
from sqlalchemy import bindparam, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import check_course_access, check_section_access, academic_user, require
from ..models import (AssessmentAssignment, CLO, CLOAssessmentPlan, CLOPLOMapping, Course, Enrollment, PIAssessmentPlan,
                      PIPlanCLO, PLO, Program, Student, User)
from ..http_utils import XLSX, attachment
from ..services import outcomes, results
from ..services.catalog_import import ImportFileError, read_students, students_from_csv, students_template
from . import syllabi
from ..services.units import FACULTY_UNIT
from ..schemas import AssignmentIn, CLOIn, CLOPlanIn, PIPlanIn, PLOIn, StudentProgramIn

router = APIRouter(prefix="/api", tags=["Danh mục & kế hoạch đo lường"])


def rows(db: Session, sql: str, **p) -> list[dict]:
    return [dict(r) for r in db.execute(text(sql), p).mappings()]


@router.get("/semesters")
def semesters(db: Session = Depends(get_db), _=Depends(academic_user)):
    return rows(db, "SELECT * FROM semesters ORDER BY academic_year DESC, term DESC")


@router.get("/bloom-levels")
def bloom(db: Session = Depends(get_db), _=Depends(academic_user)):
    return rows(db, "SELECT * FROM bloom_levels ORDER BY id")


@router.get("/lecturers")
def lecturers(program_id: int | None = None, include: int | None = None, db: Session = Depends(get_db), _=Depends(academic_user)):
    sql = "SELECT l.id, l.lecturer_code, l.full_name, l.department FROM lecturers l ORDER BY l.department IS NULL, l.department, l.full_name"
    if program_id is not None:
        mine = rows(db, """SELECT l.id, l.lecturer_code, l.full_name, l.department FROM lecturers l
                           JOIN lecturer_programs lp ON lp.lecturer_id = l.id WHERE lp.program_id = :p ORDER BY l.full_name""", p=program_id)
        if mine:
            if include and include not in {m["id"] for m in mine}:
                mine += rows(db, "SELECT id, lecturer_code, full_name, department FROM lecturers WHERE id = :i", i=include)
            return mine
    return rows(db, sql)


@router.put("/plos/{plo_id}")
def update_plo(plo_id: int, body: PLOIn, db: Session = Depends(get_db), _=Depends(require("admin"))):
    plo = db.get(PLO, plo_id)
    if not plo:
        raise HTTPException(404, "Không tìm thấy CĐR")
    if body.description is not None:
        plo.description = body.description
    changed = body.target_pct is not None and float(plo.target_pct) != float(body.target_pct)
    if body.target_pct is not None:
        plo.target_pct = body.target_pct
    db.commit()
    if changed:
        results.recompute_plo_all_years(db, plo_id)
    return {"ok": True}


@router.get("/pi-plans")
def pi_plans(program_id: int, academic_year: str | None = None, db: Session = Depends(get_db), _=Depends(academic_user)):
    if not db.get(Program, program_id):
        raise HTTPException(404, "Không tìm thấy CTĐT")
    data = rows(db, """
        SELECT pl.id, pl.pi_id, pi.pi_code, pi.description AS pi_description, p.id AS plo_id, p.plo_code,
               pl.course_id, c.course_code, c.course_name, pl.semester_id, s.name AS semester, s.academic_year,
               pl.method, pl.cycle, pl.target_pct, pl.lecturer_id, l.full_name AS lecturer,
               r.n_evaluated, r.n_achieved, r.achieved_pct, r.is_achieved,
               (SELECT GROUP_CONCAT(cl.clo_code ORDER BY cl.clo_code) FROM pi_plan_clos x JOIN clos cl ON cl.id=x.clo_id
                 WHERE x.plan_id=pl.id) AS clo_codes
        FROM pi_assessment_plans pl JOIN performance_indicators pi ON pi.id=pl.pi_id JOIN plos p ON p.id=pi.plo_id
        JOIN courses c ON c.id=pl.course_id JOIN semesters s ON s.id=pl.semester_id
        LEFT JOIN lecturers l ON l.id=pl.lecturer_id LEFT JOIN pi_results r ON r.plan_id=pl.id
        WHERE p.program_id=:p AND (:y IS NULL OR s.academic_year=:y)
        ORDER BY p.plo_code, pi.pi_code""", p=program_id, y=academic_year)
    return data


def _require_faculty_course(db: Session, course_id: int) -> None:
    unit = db.execute(text("SELECT managing_unit FROM courses WHERE id=:c"), {"c": course_id}).scalar()
    if unit is not None and unit != FACULTY_UNIT:
        raise HTTPException(422, f"Học phần do {unit} quản lý, không lấy minh chứng đo PI tại khoa")


@router.post("/pi-plans")
def create_pi_plan(body: PIPlanIn, db: Session = Depends(get_db), _=Depends(require("admin"))):
    _require_faculty_course(db, body.course_id)
    plan = PIAssessmentPlan(**body.model_dump(exclude={"clo_ids"}))
    db.add(plan); db.flush()
    for cid in body.clo_ids:
        clo = db.get(CLO, cid)
        if not clo or clo.course_id != body.course_id:
            raise HTTPException(422, "CLO không thuộc môn học lấy minh chứng")
        db.add(PIPlanCLO(plan_id=plan.id, clo_id=cid))
    db.commit()
    results.recompute_pi_plans(db)
    return {"id": plan.id}


def _plan_plo_year(db: Session, plan_id: int):
    return db.execute(text("""SELECT pi.plo_id, s.academic_year FROM pi_assessment_plans p JOIN performance_indicators pi ON pi.id=p.pi_id
                              JOIN semesters s ON s.id=p.semester_id WHERE p.id=:p"""), {"p": plan_id}).first()


@router.put("/pi-plans/{plan_id}")
def update_pi_plan(plan_id: int, body: PIPlanIn, db: Session = Depends(get_db), _=Depends(require("admin"))):
    _require_faculty_course(db, body.course_id)
    plan = db.get(PIAssessmentPlan, plan_id)
    if not plan:
        raise HTTPException(404, "Không tìm thấy kế hoạch")
    old = _plan_plo_year(db, plan_id)
    for k, v in body.model_dump(exclude={"clo_ids"}).items():
        setattr(plan, k, v)
    db.execute(text("DELETE FROM pi_plan_clos WHERE plan_id=:p"), {"p": plan_id})
    for cid in body.clo_ids:
        clo = db.get(CLO, cid)
        if not clo or clo.course_id != body.course_id:
            raise HTTPException(422, "CLO không thuộc môn học lấy minh chứng")
        db.add(PIPlanCLO(plan_id=plan_id, clo_id=cid))
    db.commit()
    results.recompute_pi_plans(db)
    results.recompute_plo(db, *old)
    return {"ok": True}


@router.delete("/pi-plans/{plan_id}")
def delete_pi_plan(plan_id: int, db: Session = Depends(get_db), _=Depends(require("admin"))):
    old = _plan_plo_year(db, plan_id)
    if not old:
        raise HTTPException(404, "Không tìm thấy kế hoạch")
    db.execute(text("DELETE FROM pi_assessment_plans WHERE id=:p"), {"p": plan_id}); db.commit()
    results.recompute_plo(db, *old)
    return {"ok": True}


ALL_SUPERVISORS = "Tất cả thầy/cô có hướng dẫn"


@router.get("/assignments")
def assignments(semester_id: int | None = None, program_id: int | None = None, db: Session = Depends(get_db), _=Depends(academic_user)):
    return rows(db, f"""SELECT a.id, a.semester_id, a.course_id, a.lecturer_id, a.all_supervisors, a.note,
                       s.name AS semester, c.course_code, c.course_name,
                       (SELECT GROUP_CONCAT(p.code ORDER BY p.code SEPARATOR ', ') FROM program_courses pc JOIN programs p ON p.id=pc.program_id
                        WHERE pc.course_id=a.course_id) AS programs,
                       IF(a.all_supervisors=1, '{ALL_SUPERVISORS}', l.full_name) AS lecturer
                       FROM assessment_assignments a JOIN semesters s ON s.id=a.semester_id JOIN courses c ON c.id=a.course_id
                       LEFT JOIN lecturers l ON l.id=a.lecturer_id WHERE (:s IS NULL OR a.semester_id=:s)
                       AND (:p IS NULL OR EXISTS (SELECT 1 FROM program_courses pc WHERE pc.course_id=a.course_id AND pc.program_id=:p))
                       ORDER BY s.academic_year DESC, s.term DESC, c.course_code, a.all_supervisors DESC, l.full_name""", s=semester_id, p=program_id)


@router.post("/assignments", status_code=201)
def create_assignment(body: AssignmentIn, db: Session = Depends(get_db), _=Depends(require("admin"))):
    if body.all_supervisors == (body.lecturer_id is not None):
        raise HTTPException(422, "Chọn một giảng viên hoặc \"Tất cả thầy/cô có hướng dẫn\" (không chọn cả hai)")
    for t, i, msg in (("semesters", body.semester_id, "Học kỳ"), ("courses", body.course_id, "Môn học"), ("lecturers", body.lecturer_id, "Giảng viên")):
        if i is not None and not db.execute(text(f"SELECT 1 FROM {t} WHERE id=:i"), {"i": i}).scalar():
            raise HTTPException(422, f"{msg} không tồn tại")
    a = AssessmentAssignment(semester_id=body.semester_id, course_id=body.course_id, lecturer_id=body.lecturer_id,
                             all_supervisors=body.all_supervisors, note=(body.note or "").strip() or None)
    db.add(a)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Môn học đã có phân công này trong học kỳ")
    return {"id": a.id}


@router.delete("/assignments/{aid}")
def delete_assignment(aid: int, db: Session = Depends(get_db), _=Depends(require("admin"))):
    a = db.get(AssessmentAssignment, aid)
    if not a:
        raise HTTPException(404, "Không tìm thấy phân công")
    db.delete(a); db.commit()
    return {"deleted": aid}


@router.get("/courses")
def courses(program_id: int | None = None, db: Session = Depends(get_db), _=Depends(academic_user)):
    return rows(db, """SELECT c.*, (SELECT GROUP_CONCAT(p.code ORDER BY p.code SEPARATOR ', ') FROM program_courses pc
                                    JOIN programs p ON p.id=pc.program_id WHERE pc.course_id=c.id) AS programs
                       FROM courses c WHERE :p IS NULL OR EXISTS (SELECT 1 FROM program_courses pc WHERE pc.course_id=c.id AND pc.program_id=:p)
                       ORDER BY c.course_code""", p=program_id)


@router.get("/courses/{cid}")
def course_detail(cid: int, semester_id: int | None = None, db: Session = Depends(get_db), _=Depends(academic_user)):
    c = db.get(Course, cid)
    if not c:
        raise HTTPException(404, "Không tìm thấy môn học")
    clos = rows(db, "SELECT c.*, b.name_vi AS bloom FROM clos c LEFT JOIN bloom_levels b ON b.id=c.bloom_level_id WHERE course_id=:c ORDER BY clo_code", c=cid)
    maps = rows(db, """SELECT m.clo_id, m.plo_id, m.level, p.plo_code, pg.code AS program_code FROM clo_plo_mapping m JOIN plos p ON p.id=m.plo_id
                       JOIN programs pg ON pg.id=p.program_id JOIN clos c ON c.id=m.clo_id WHERE c.course_id=:c""", c=cid)
    plans = rows(db, "SELECT p.* FROM clo_assessment_plans p JOIN clos c ON c.id=p.clo_id WHERE c.course_id=:c AND (:s IS NULL OR p.semester_id=:s)",
                 c=cid, s=semester_id)
    pimaps = rows(db, """SELECT m.clo_id, m.pi_id, m.level, i.pi_code, p.id AS plo_id, p.plo_code, pr.code AS program_code
                         FROM clo_pi_mapping m JOIN performance_indicators i ON i.id=m.pi_id JOIN plos p ON p.id=i.plo_id
                         JOIN programs pr ON pr.id=p.program_id JOIN clos c ON c.id=m.clo_id WHERE c.course_id=:c
                         ORDER BY pr.code, LENGTH(p.plo_code), p.plo_code, i.pi_code""", c=cid)
    for x in clos:
        x["plos"] = [m for m in maps if m["clo_id"] == x["id"]]
        x["pis"] = [m for m in pimaps if m["clo_id"] == x["id"]]
        x["plan"] = next((p for p in plans if p["clo_id"] == x["id"]), None)
    return {"id": c.id, "course_code": c.course_code, "course_name": c.course_name, "credits": c.credits,
            "credits_theory": c.credits_theory, "credits_practice": c.credits_practice, "course_structure": c.course_structure,
            "prerequisites": c.prerequisites, "description": c.description,
            "clo_target_pct": float(c.clo_target_pct), "clos": clos,
            "outlines": syllabi.outlines(db, cid)}


@router.post("/clos")
def create_clo(body: CLOIn, db: Session = Depends(get_db), u: User = Depends(require("admin"))):
    if not db.get(Course, body.course_id):
        raise HTTPException(404, "Không tìm thấy môn học")
    if db.query(CLO).filter_by(course_id=body.course_id, clo_code=body.clo_code).first():
        raise HTTPException(409, f"Môn học đã có {body.clo_code}")
    for m in body.plos:
        if not db.get(PLO, int(m["plo_id"])):
            raise HTTPException(422, f"PLO {m['plo_id']} không tồn tại")
        if m.get("level", "R") not in ("I", "R", "M"):
            raise HTTPException(422, "Mức đóng góp CLO–PLO phải là I, R hoặc M")
    clo = CLO(course_id=body.course_id, clo_code=body.clo_code, description=body.description, bloom_level_id=body.bloom_level_id)
    db.add(clo); db.flush()
    if body.pis:
        try:
            outcomes.set_clo_pis(db, clo, [(int(m["pi_id"]), m.get("level", "R")) for m in body.pis])
        except (ValueError, KeyError, TypeError) as ex:
            db.rollback()
            raise HTTPException(422, str(ex) if isinstance(ex, ValueError) else "Ánh xạ PI không hợp lệ")
    else:
        for m in body.plos:
            db.add(CLOPLOMapping(clo_id=clo.id, plo_id=int(m["plo_id"]), level=m.get("level", "R")))
    db.commit()
    return {"id": clo.id}


@router.put("/clo-plans")
def upsert_clo_plan(body: CLOPlanIn, db: Session = Depends(get_db), u: User = Depends(require("admin", "lecturer"))):
    clo = db.get(CLO, body.clo_id)
    if not clo:
        raise HTTPException(404, "Không tìm thấy CLO")
    check_course_access(db, u, clo.course_id)
    plan = db.query(CLOAssessmentPlan).filter_by(clo_id=body.clo_id, semester_id=body.semester_id).first()
    if not plan:
        plan = CLOAssessmentPlan(clo_id=body.clo_id, semester_id=body.semester_id); db.add(plan)
    for k, v in body.model_dump().items():
        setattr(plan, k, v)
    db.commit()
    n = results.reanalyze_course(db, clo.course_id, body.semester_id)
    return {"id": plan.id, "reanalyzed_exams": n}


@router.get("/class-sections")
def class_sections(u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    if u.role == "lecturer" and not u.lecturer:
        return []
    lid = u.lecturer.id if u.role == "lecturer" else None
    return rows(db, """SELECT cs.id, cs.section_code, cs.course_id, c.course_code, c.course_name, cs.semester_id, s.name AS semester,
                              s.academic_year, l.full_name AS lecturer, cs.moodle_course_id,
                              (SELECT COUNT(*) FROM enrollments e WHERE e.class_section_id=cs.id AND e.status='active') AS n_students,
                              (SELECT COUNT(*) FROM exams x WHERE x.class_section_id=cs.id) AS n_exams
                       FROM class_sections cs JOIN courses c ON c.id=cs.course_id JOIN semesters s ON s.id=cs.semester_id
                       JOIN lecturers l ON l.id=cs.lecturer_id WHERE (:l IS NULL OR cs.lecturer_id=:l)
                       ORDER BY s.academic_year DESC, s.term DESC, cs.section_code""", l=lid)


@router.get("/class-sections/{cs_id}/students")
def section_students(cs_id: int, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    check_section_access(db, u, cs_id)
    return rows(db, """SELECT s.id, s.student_code, s.full_name, s.class_name, s.moodle_user_id, s.program_id, p.code AS program_code, e.status
                       FROM enrollments e JOIN students s ON s.id=e.student_id LEFT JOIN programs p ON p.id=s.program_id
                       WHERE e.class_section_id=:cs ORDER BY s.student_code""", cs=cs_id)


@router.get("/class-sections/{cs_id}/programs")
def section_programs(cs_id: int, u: User = Depends(require("admin", "lecturer")), db: Session = Depends(get_db)):
    check_section_access(db, u, cs_id)
    return rows(db, """SELECT p.id, p.code, p.name, p.cohort_year FROM programs p JOIN program_courses pc ON pc.program_id=p.id
                       JOIN class_sections cs ON cs.course_id=pc.course_id WHERE cs.id=:cs
                       ORDER BY p.cohort_year IS NULL, p.cohort_year DESC, p.code""", cs=cs_id)


@router.put("/class-sections/{cs_id}/students/program")
def assign_students_program(cs_id: int, body: StudentProgramIn, u: User = Depends(require("admin", "lecturer")),
                            db: Session = Depends(get_db)):
    check_section_access(db, u, cs_id)
    if body.program_id is not None and body.program_id not in {p["id"] for p in section_programs(cs_id, u, db)}:
        raise HTTPException(422, "CTĐT này không có học phần của lớp")
    ids = {r[0] for r in db.execute(text("SELECT student_id FROM enrollments WHERE class_section_id=:cs"), {"cs": cs_id})}
    chosen = ids if body.student_ids is None else set(body.student_ids)
    if chosen - ids:
        raise HTTPException(422, "Có sinh viên không thuộc lớp")
    if chosen:
        db.execute(text("UPDATE students SET program_id=:p WHERE id IN :ids").bindparams(bindparam("ids", expanding=True)),
                   {"p": body.program_id, "ids": sorted(chosen)})
    cs = db.execute(text("SELECT course_id, semester_id FROM class_sections WHERE id=:cs"), {"cs": cs_id}).one()
    db.commit()
    results.recompute_pi_plans(db, course_id=cs.course_id, semester_id=cs.semester_id)
    return {"updated": len(chosen)}


@router.get("/students/template.xlsx")
def students_template_file(u: User = Depends(require("admin", "lecturer"))):
    return Response(students_template(), media_type=XLSX, headers=attachment("Mau_danh_sach_sinh_vien.xlsx"))


@router.post("/class-sections/{cs_id}/students/import")
async def import_students(cs_id: int, file: UploadFile = File(...), u: User = Depends(require("admin", "lecturer")),
                          db: Session = Depends(get_db)):
    check_section_access(db, u, cs_id)
    raw = await file.read()
    if len(raw) > 5 * 1024 * 1024:
        raise HTTPException(413, "File quá lớn (tối đa 5 MB)")
    try:
        records = read_students(raw) if raw[:2] == b"PK" else students_from_csv(raw)
    except ImportFileError as ex:
        raise HTTPException(422, str(ex))
    n = 0
    programs = {p["code"]: p["id"] for p in section_programs(cs_id, u, db)}
    unknown = {r["program_code"] for r in records if r.get("program_code") and r["program_code"] not in programs}
    if unknown:
        raise HTTPException(422, f"Mã CTĐT không có học phần của lớp: {', '.join(sorted(unknown))}")
    for r in records:
        code = r["student_code"]
        if not code:
            continue
        if len(code) > 100:
            raise HTTPException(422, f"Mã SV quá dài: {code[:30]}…")
        s = db.query(Student).filter_by(student_code=code).first()
        if not s:
            s = Student(student_code=code, full_name=(r.get("full_name") or code)[:100], class_name=(r.get("class_name") or None),
                        program_id=programs.get(r.get("program_code") or ""))
            db.add(s); db.flush()
        elif r.get("program_code"):
            s.program_id = programs[r["program_code"]]
        if not db.get(Enrollment, (cs_id, s.id)):
            db.add(Enrollment(class_section_id=cs_id, student_id=s.id)); n += 1
    db.commit()
    if any(r.get("program_code") for r in records):
        cs = db.execute(text("SELECT course_id, semester_id FROM class_sections WHERE id=:cs"), {"cs": cs_id}).one()
        results.recompute_pi_plans(db, course_id=cs.course_id, semester_id=cs.semester_id)
    return {"added": n}
