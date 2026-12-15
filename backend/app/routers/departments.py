from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import head_department, require
from ..models import Course, Department, DepartmentHead, User
from ..security import hash_password
from ..services import accounts

router = APIRouter(prefix="/api/departments", tags=["Bộ môn"])
admin_only = require("admin")


class DepartmentIn(BaseModel):
    name: str = Field(min_length=2, max_length=150)


class HeadScope(BaseModel):
    department_id: int
    is_active: bool = True


class HeadIn(HeadScope):
    username: str = Field(min_length=2, max_length=50)
    full_name: str = Field(min_length=2, max_length=100)


class CourseScope(BaseModel):
    department_id: int | None


def _department(db: Session, department_id: int) -> Department:
    department = db.get(Department, department_id)
    if not department:
        raise HTTPException(404, "Không tìm thấy bộ môn")
    return department


@router.get("")
def departments(db: Session = Depends(get_db), _=Depends(admin_only)):
    return [{"id": d.id, "name": d.name} for d in db.scalars(select(Department).order_by(Department.name))]


@router.post("", status_code=201)
def create_department(body: DepartmentIn, db: Session = Depends(get_db), _=Depends(admin_only)):
    name = " ".join(body.name.split())
    if len(name) < 2:
        raise HTTPException(422, "Tên bộ môn cần ít nhất 2 ký tự")
    if db.scalar(select(Department.id).where(Department.name == name)):
        raise HTTPException(409, "Tên bộ môn đã có trong danh mục")
    department = Department(name=name)
    db.add(department)
    db.commit()
    return {"id": department.id, "name": department.name}


@router.get("/heads")
def heads(db: Session = Depends(get_db), _=Depends(admin_only)):
    rows = db.execute(text("""SELECT u.id, u.username, u.full_name, u.is_active, h.department_id
                              FROM department_heads h JOIN users u ON u.id=h.user_id
                              ORDER BY u.username""")).mappings()
    return [dict(row) for row in rows]


@router.post("/heads", status_code=201)
def create_head(body: HeadIn, db: Session = Depends(get_db), _=Depends(admin_only)):
    _department(db, body.department_id)
    username, full_name = body.username.strip().lower(), " ".join(body.full_name.split())
    if not accounts.USERNAME_OK.fullmatch(username) or len(full_name) < 2:
        raise HTTPException(422, "Kiểm tra tên đăng nhập và họ tên Trưởng bộ môn")
    if db.scalar(select(User.id).where(User.username == username)):
        raise HTTPException(409, "Tên đăng nhập đã tồn tại")
    password = accounts.new_password()
    user = User(username=username, full_name=full_name, role="department_head",
                is_active=body.is_active, password_hash=hash_password(password))
    db.add(user)
    db.flush()
    db.add(DepartmentHead(user_id=user.id, department_id=body.department_id))
    db.commit()
    return {"id": user.id, "username": username, "password": password}


@router.put("/heads/{user_id}")
def update_head(user_id: int, body: HeadScope, db: Session = Depends(get_db), _=Depends(admin_only)):
    _department(db, body.department_id)
    assignment = db.get(DepartmentHead, user_id)
    user = db.get(User, user_id)
    if not assignment or not user or user.role != "department_head":
        raise HTTPException(404, "Không tìm thấy tài khoản Trưởng bộ môn")
    assignment.department_id = body.department_id
    user.is_active = body.is_active
    db.commit()
    return {"ok": True}


@router.get("/courses")
def department_courses(db: Session = Depends(get_db), _=Depends(admin_only)):
    rows = db.execute(select(Course.id, Course.course_code, Course.course_name, Course.department_id)
                      .order_by(Course.course_code)).mappings()
    return [dict(row) for row in rows]


@router.put("/courses/{course_id}")
def assign_course(course_id: int, body: CourseScope, db: Session = Depends(get_db), _=Depends(admin_only)):
    course = db.get(Course, course_id)
    if not course:
        raise HTTPException(404, "Không tìm thấy học phần")
    if body.department_id is not None:
        _department(db, body.department_id)
    course.department_id = body.department_id
    db.commit()
    return {"ok": True}


@router.get("/overview")
def overview(db: Session = Depends(get_db), user: User = Depends(require("department_head"))):
    department_id = head_department(db, user)
    dept = _department(db, department_id)
    rows = db.execute(text("""
        SELECT cs.id, cs.section_code, co.course_code, co.course_name, l.full_name AS lecturer,
               s.name AS semester, (cs.moodle_course_id IS NOT NULL) AS moodle_linked,
               (SELECT COUNT(*) FROM exams e WHERE e.class_section_id=cs.id) AS n_exams,
               (SELECT COUNT(*) FROM exams e WHERE e.class_section_id=cs.id AND e.status='Analyzed') AS n_analyzed,
               (SELECT COUNT(*) FROM exams e WHERE e.class_section_id=cs.id AND e.publish_flag=1
                    AND e.moodle_results_state='synced') AS n_published,
               (SELECT COUNT(*) FROM clo_results r WHERE r.class_section_id=cs.id AND r.is_achieved=0) AS n_clo_below,
               (SELECT COUNT(*) FROM improvement_actions a WHERE a.class_section_id=cs.id
                    AND a.status IN ('open','doing')) AS n_improvements_open
        FROM courses co JOIN class_sections cs ON cs.course_id=co.id
        JOIN lecturers l ON l.id=cs.lecturer_id JOIN semesters s ON s.id=cs.semester_id
        WHERE co.department_id=:d ORDER BY s.academic_year DESC, s.term DESC, cs.section_code
    """), {"d": department_id}).mappings().all()
    n_courses = db.execute(text("SELECT COUNT(*) FROM courses WHERE department_id=:d"), {"d": department_id}).scalar_one()
    clos_by_section: dict[int, list] = {}
    for clo in db.execute(text("""
        SELECT r.class_section_id, k.clo_code, r.n_achieved, r.n_evaluated, r.achieved_pct, r.target_pct
        FROM clo_results r JOIN clos k ON k.id=r.clo_id
        JOIN class_sections cs ON cs.id=r.class_section_id JOIN courses co ON co.id=cs.course_id
        WHERE co.department_id=:d ORDER BY k.clo_code
    """), {"d": department_id}).mappings():
        clos_by_section.setdefault(clo["class_section_id"], []).append(dict(clo))
    return {"department": dept.name, "n_courses": n_courses,
            "sections": [{**row, "clos": clos_by_section.get(row["id"], [])} for row in rows]}
