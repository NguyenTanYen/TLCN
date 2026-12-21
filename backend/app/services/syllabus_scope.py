from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import ClassSection, CourseSyllabus, Semester


def for_section(db: Session, section: ClassSection) -> CourseSyllabus | None:
    return db.scalars(select(CourseSyllabus)
        .outerjoin(Semester, CourseSyllabus.effective_semester_id == Semester.id)
        .where(CourseSyllabus.course_id == section.course_id, CourseSyllabus.status.in_(("approved", "archived")),
               CourseSyllabus.effective_semester_id.is_(None) | (Semester.start_date <= section.semester.start_date))
        .order_by(CourseSyllabus.version_no.desc()).limit(1)).first()
