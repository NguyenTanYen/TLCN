from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import bindparam, select, text
from sqlalchemy.orm import Session

from ..models import ClassSection, CourseSyllabus, Semester


def components(db: Session, section_id: int) -> dict:
    rows = db.execute(text("""SELECT e.id, e.exam_title, e.exam_type,
                                    (SELECT SUM(points) FROM exam_questions WHERE exam_id=e.id) AS raw_max
                             FROM exams e WHERE e.class_section_id=:cs AND e.assessment_type='process'
                             AND e.exam_type<>'unassigned' AND e.parent_exam_id IS NULL ORDER BY e.id"""),
                      {"cs": section_id}).mappings()
    return {row["id"]: dict(row) for row in rows}


def _round(value: Decimal) -> float:
    return float(value.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def _syllabus(db: Session, section: ClassSection) -> dict | None:
    version = db.scalars(select(CourseSyllabus)
        .outerjoin(Semester, CourseSyllabus.effective_semester_id == Semester.id)
        .where(CourseSyllabus.course_id == section.course_id, CourseSyllabus.status == "approved",
               (CourseSyllabus.effective_semester_id.is_(None)) | (Semester.start_date <= section.semester.start_date))
        .order_by(CourseSyllabus.version_no.desc()).limit(1)).first()
    if not version:
        return None
    return {"version_no": version.version_no, "assessments": [
        {"id": item.id, "code": item.component_code, "name": item.name, "method": item.method, "weight_pct": float(item.weight_pct)}
        for item in version.assessments]}


def report(db: Session, section: ClassSection) -> dict:
    available = components(db, section.id)
    weights = section.process_grade_weights or []
    selected = {row["exam_id"]: Decimal(row["weight_pct"]) for row in weights}
    maxima = {exam_id: available[exam_id]["raw_max"] for exam_id in selected if exam_id in available}
    missing = [exam_id for exam_id in selected if not maxima.get(exam_id)]
    out = {"components": list(available.values()), "weights": weights, "unavailable_exam_ids": missing, "students": [],
           "minimum_components": 3 if section.course.credits >= 2 else 1, "syllabus": _syllabus(db, section)}
    if not selected or missing:
        return out

    query = text("""SELECT student_id, exam_id, status, total_score FROM exam_attempts WHERE exam_id IN :ids""").bindparams(
        bindparam("ids", expanding=True))
    attempts = {(row["student_id"], row["exam_id"]): row for row in db.execute(query, {"ids": list(selected)}).mappings()}
    roster = db.execute(text("""SELECT s.id, s.student_code, s.full_name FROM enrollments en
                               JOIN students s ON s.id=en.student_id WHERE en.class_section_id=:cs AND en.status='active'
                               ORDER BY s.student_code"""), {"cs": section.id}).mappings()
    for student in roster:
        scores = {}
        total = Decimal(0)
        for exam_id, weight in selected.items():
            attempt = attempts.get((student["id"], exam_id))
            status = attempt["status"] if attempt else "missing"
            score = attempt["total_score"] * 10 / maxima[exam_id] if status == "finished" else None
            scores[exam_id] = {"score": float(score.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)) if score is not None else None,
                               "status": status}
            if score is not None:
                total += score * weight / 100
        complete = all(item["status"] == "finished" for item in scores.values())
        out["students"].append({**student, "scores": scores, "process_score": _round(total) if complete else None})
    return out
