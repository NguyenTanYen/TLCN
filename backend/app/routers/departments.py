from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import head_department, require
from ..models import Department, User

router = APIRouter(prefix="/api/departments", tags=["Bộ môn"])


def _department(db: Session, department_id: int) -> Department:
    department = db.get(Department, department_id)
    if not department:
        raise HTTPException(404, "Không tìm thấy bộ môn")
    return department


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
