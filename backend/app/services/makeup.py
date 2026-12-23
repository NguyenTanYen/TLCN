from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from io import BytesIO

from fastapi import HTTPException
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from sqlalchemy import text

from ..deps import require_reviewed_paper
from ..models import Exam, ExamQuestion
from . import manual

VN = timezone(timedelta(hours=7))


def check_exam(db, exam):
    if exam.target_students or exam.exam_type not in ("manual", "online", "paper"):
        raise HTTPException(422, "Chọn bài kiểm tra gốc của lớp.")
    items = manual.items_of(db, exam.id)
    if not items:
        raise HTTPException(422, "Bài chưa có câu hỏi.")
    return items


def roster(db, exam):
    return {r.student_code: r for r in db.execute(text("""
        SELECT s.id, s.student_code, s.full_name FROM exam_attempts a
        JOIN students s ON s.id=a.student_id
        JOIN enrollments en ON en.student_id=s.id AND en.class_section_id=:cs
        WHERE a.exam_id=:e AND a.status='absent' AND en.status='active'
        ORDER BY s.student_code"""), {"cs": exam.class_section_id, "e": exam.id})}


def headers(exam, items):
    return [f"MSSV · #{exam.id}", "Họ tên"] + [
        f"Câu {i['order_index']} · #{i['question_id']} ({i['points']:g}đ)" for i in items]


def template(exam, items, students):
    book = Workbook()
    sheet = book.active
    sheet.title = "Làm bù"
    sheet.append(headers(exam, items))
    for cell in sheet[1]:
        cell.fill = PatternFill("solid", fgColor="00578B")
        cell.font = Font(color="FFFFFF", bold=True)
        sheet.column_dimensions[cell.column_letter].width = max(22, len(cell.value) + 4)
    sheet.column_dimensions["B"].width = 32
    sheet.freeze_panes = "C2"
    for code, student in students.items():
        sheet.append([code, student.full_name])
        for cell in sheet[sheet.max_row][:2]:
            cell.data_type = "s"
    guide = book.create_sheet("Hướng dẫn")
    guide.column_dimensions["A"].width = 105
    guide.append(["Giữ tiêu đề. Dán điểm theo câu. Nhập 0 cho câu không đạt. Bỏ trống cả dòng điểm nếu chưa thi."])
    for i in items:
        guide.append([f"Câu {i['order_index']} · {i['points']:g} điểm · {i['clos'] or '—'} · {i['title']}"])
    out = BytesIO()
    book.save(out)
    return out.getvalue()


def parse(data, exam, items, students):
    try:
        book = load_workbook(BytesIO(data), read_only=True)
        sheet = book.worksheets[0]
        if (sheet.max_row or 0) > 10001 or sheet.max_column != len(items) + 2:
            raise HTTPException(422, "Sai số cột hoặc quá 10.000 dòng. Hãy dùng mẫu của bài này.")
        rows = sheet.iter_rows(values_only=True)
        if list(next(rows)) != headers(exam, items):
            raise HTTPException(422, "Mẫu không khớp bài hoặc thứ tự câu. Hãy tải lại mẫu.")
        out = {}
        for n, (raw, _, *values) in enumerate(rows, 2):
            if all(v is None for v in values):
                continue
            code = str(raw).strip()
            if code not in students or code in out:
                raise HTTPException(422, f"Dòng {n}: MSSV {code} trùng hoặc không thuộc nhóm vắng.")
            scores = {}
            for i, v in zip(items, values):
                try:
                    x = Decimal(str(v).strip().replace(",", "."))
                    if not x.is_finite() or not 0 <= x <= Decimal(str(i["points"])) or x != x.quantize(Decimal("0.01")):
                        raise ValueError
                except (InvalidOperation, ValueError):
                    raise HTTPException(422, f"Dòng {n}, câu {i['order_index']}: nhập điểm từ 0 đến {i['points']:g}, tối đa 2 số lẻ.")
                scores[str(i["question_id"])] = float(x)
            out[code] = scores
        if not out:
            raise HTTPException(422, "Chưa có dòng điểm nào.")
        return out
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(422, "Không đọc được tệp. Hãy dùng tệp .xlsx theo mẫu.")


def copies(db, exam):
    return db.query(Exam).filter_by(class_section_id=exam.class_section_id, source_exam_id=exam.id).filter(
        Exam.target_students.isnot(None)).order_by(Exam.id.desc()).all()


def create(db, exam, user, kind, ids, when):
    db.query(Exam).filter_by(id=exam.id).with_for_update().one()
    students = roster(db, exam)
    codes = [code for code, s in students.items() if s.id in ids]
    if not codes or len(codes) != len(ids):
        raise HTTPException(409, "Danh sách vắng thay đổi hoặc có MSSV trùng. Hãy tải lại.")
    if not exam.questions or any(q.question.question_type != "multichoice" or q.question.is_cancelled for q in exam.questions):
        raise HTTPException(422, "Đề phải gồm các câu trắc nghiệm còn hiệu lực. Hãy dùng Excel cho bài khác.")
    for old in copies(db, exam):
        if old.status == "Draft" and set(codes).intersection(old.target_students.split(",")):
            raise HTTPException(409, f"Đã có đề nháp #{old.id} cho sinh viên trong nhóm. Mở lại đề đó trước.")
    label = "Moodle" if kind == "online" else "Giấy"
    child = Exam(class_section_id=exam.class_section_id, source_exam_id=exam.id,
                 exam_title=f"Bù #{exam.id} · {label} · {when:%d/%m/%Y %H:%M} · {exam.exam_title}"[:255],
                 exam_type=kind, assessment_type=exam.assessment_type, exam_date=when.date(),
                 quiz_timeopen=int(when.timestamp()) if kind == "online" else None,
                 duration_minutes=exam.duration_minutes, max_score=exam.max_score, counts_for_clo=False,
                 target_students=",".join(codes), created_by=user.id, status="Draft")
    for q in exam.questions:
        child.questions.append(ExamQuestion(question_id=q.question_id, order_index=q.order_index, points=q.points))
    db.add(child)
    db.flush()
    if kind == "online":
        from ..routers.remedial import target_moodle_users
        target_moodle_users(db, child)
    result = {"id": child.id}
    db.commit()
    return result


def collect(db, exam, items, students, source_id):
    child = next((c for c in copies(db, exam) if c.id == source_id), None)
    if not child or child.counts_for_clo or child.exam_type not in ("online", "paper"):
        raise HTTPException(422, "Chọn đúng đợt làm bù của bài này.")
    require_reviewed_paper(db, child)
    if child.status not in ("Synced", "Analyzed"):
        raise HTTPException(422, "Hãy hoàn tất chấm hoặc đồng bộ bài bù trước khi nhận điểm.")
    expected = {q["question_id"]: q["points"] for q in items}
    if {q.question_id: float(q.points) for q in child.questions} != expected:
        raise HTTPException(409, "Câu hỏi hoặc thang điểm của hai đề đã khác nhau.")
    out = {}
    targets = set(child.target_students.split(","))
    sources = ("moodle",) if child.exam_type == "online" or child.moodle_offlinequiz_id else ("scan", "paper")
    for r in db.execute(text("""SELECT s.student_code, a.source, i.question_id, i.score_earned,
            i.selected_option_id, i.response_status, i.is_correct
        FROM exam_attempts a JOIN students s ON s.id=a.student_id
        JOIN item_level_results i ON i.attempt_id=a.id
        WHERE a.exam_id=:e AND a.status='finished' ORDER BY s.student_code, i.question_id FOR UPDATE"""), {"e": child.id}):
        if r.student_code not in students or r.student_code not in targets:
            continue
        if r.source not in sources:
            raise HTTPException(422, "Nguồn điểm không khớp hình thức làm bù.")
        out.setdefault(r.student_code, {})[r.question_id] = r
    if not out:
        raise HTTPException(422, "Chưa có bài bù hợp lệ. Đồng bộ Quiz hoặc hoàn tất chấm phiếu trước.")
    if any(set(v) != set(expected) for v in out.values()):
        raise HTTPException(422, "Bài bù thiếu kết quả theo câu. Kiểm tra lại trước khi lưu.")
    method = "Quiz Moodle" if child.exam_type == "online" else "Moodle Offline Quiz" if child.moodle_offlinequiz_id else "Phiếu giấy"
    return out, method
