"""Audit and import approved CLO definitions and PI mappings for one curriculum."""
from collections import defaultdict
from io import BytesIO
from re import fullmatch
from zipfile import BadZipFile, ZipFile

from fastapi import HTTPException
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from sqlalchemy import select, text

from ..models import CLO, CLOPIMapping, CLOPLOMapping, Course, Program, ProgramCourse
from . import clo_sources, outcomes, results

CLO_HEADER = ("Mã học phần", "Mã CLO", "Mô tả CLO", "Minh chứng đã duyệt")
PI_HEADER = ("Mã học phần", "Mã PI", "Mã CLO", "Mức CLO", "Minh chứng đã duyệt")
MAX_ROWS = 4000


def program_data(db, program_id):
    courses = db.execute(text("""
        SELECT c.id, c.course_code, c.course_name, c.managing_unit, pc.semester_no,
               (SELECT COUNT(*) FROM question_bank q WHERE q.course_id=c.id AND q.is_cancelled=0) AS questions,
               (SELECT COUNT(*) FROM question_bank q WHERE q.course_id=c.id AND q.is_cancelled=0
                AND q.bloom_level_id IS NOT NULL AND EXISTS (
                  SELECT 1 FROM question_clo_mapping m WHERE m.question_id=q.id)) AS tagged_questions
        FROM program_courses pc JOIN courses c ON c.id=pc.course_id
        WHERE pc.program_id=:p ORDER BY pc.semester_no IS NULL, pc.semester_no, c.course_code
    """), {"p": program_id}).mappings().all()
    clos = db.execute(text("""
        SELECT k.id, k.course_id, k.clo_code, k.description, k.source_reference FROM clos k
        JOIN program_courses pc ON pc.course_id=k.course_id WHERE pc.program_id=:p
        ORDER BY k.course_id, k.clo_code
    """), {"p": program_id}).mappings().all()
    pis = db.execute(text("""
        SELECT m.course_id, i.id, i.plo_id, i.pi_code, i.description, m.level FROM pi_courses m
        JOIN performance_indicators i ON i.id=m.pi_id JOIN plos pl ON pl.id=i.plo_id
        JOIN program_courses pc ON pc.course_id=m.course_id AND pc.program_id=pl.program_id
        WHERE pl.program_id=:p ORDER BY m.course_id, i.pi_code
    """), {"p": program_id}).mappings().all()
    links = db.execute(text("""
        SELECT k.course_id, k.clo_code, m.pi_id, m.level, m.source_reference FROM clo_pi_mapping m
        JOIN clos k ON k.id=m.clo_id JOIN performance_indicators i ON i.id=m.pi_id
        JOIN plos pl ON pl.id=i.plo_id JOIN pi_courses x ON x.pi_id=i.id AND x.course_id=k.course_id
        JOIN program_courses pc ON pc.course_id=k.course_id AND pc.program_id=pl.program_id
        WHERE pl.program_id=:p ORDER BY k.course_id, m.pi_id, k.clo_code
    """), {"p": program_id}).mappings().all()
    return courses, clos, pis, links


def review(db, program_id):
    courses, clos, pis, links = program_data(db, program_id)
    program_code = db.get(Program, program_id).code
    by_course = defaultdict(list)
    for clo in clos:
        by_course[clo["course_id"]].append(dict(clo))
    by_pi = defaultdict(list)
    for link in links:
        by_pi[link["course_id"], link["pi_id"]].append(dict(link))
    course_pis = defaultdict(list)
    for pi in pis:
        attached = by_pi[pi["course_id"], pi["id"]]
        course_pis[pi["course_id"]].append({**pi, "covered": bool(attached), "links": attached})
    rows = []
    for course in courses:
        cid = course["id"]
        curriculum = course_pis[cid]
        source = clo_sources.attach_evidence(course["course_code"], [{"code": program_code, "pis": curriculum}], by_course[cid])
        rows.append({**course, "clos": by_course[cid], "pis": curriculum, "source": source,
                     "linked_pis": sum(pi["covered"] for pi in curriculum)})
    return rows


def _write_sheet(book, name, headers, rows, widths):
    sheet = book.create_sheet(name)
    sheet.append(headers)
    for row in rows:
        sheet.append(row)
        for cell in sheet[sheet.max_row]:
            if cell.data_type == "f":
                cell.data_type = "s"
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for cell, width in zip(sheet[1], widths):
        sheet.column_dimensions[cell.column_letter].width = width
        cell.fill = PatternFill("solid", fgColor="0D537D")
        cell.font = Font(bold=True, color="FFFFFF")
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)


def workbook(db, program):
    rows = review(db, program.id)
    book = Workbook()
    del book["Sheet"]
    _write_sheet(book, "HuongDan", ("Nội dung", "Hướng dẫn"), [
        ("CTĐT", program.code),
        ("Điền CLO", "Chép đúng mã và mô tả CLO từ đề cương đã duyệt vào tab CLO. Ghi tên hoặc số quyết định và trang."),
        ("Điền CLO–PI", "Điền mã CLO, mức I/R/M của liên kết và nguồn đã duyệt. Thêm dòng nếu một PI có nhiều CLO."),
        ("Các ô có sẵn ở CLO_PI", "Mã học phần và PI ghi sẵn theo Phụ lục II. Chỉ điền các dòng có minh chứng. Dòng chưa điền được bỏ qua."),
        ("Đối chiếu", "Tab PI_RaSoat có ánh xạ đã lưu và gợi ý từ tài liệu để kiểm tra. Gợi ý không được nhập tự động."),
        ("Dữ liệu đã lưu", "Giữ nguyên mô tả hoặc mức đang có nếu có khác biệt. Các ô sai chặn cả lượt nhập."),
        ("Ngân hàng câu hỏi", "Mở ngân hàng câu hỏi của từng học phần bằng tài khoản giảng viên được phân công."),
    ], (27, 110))
    _write_sheet(book, "CLO", CLO_HEADER, [
        (r["course_code"], None, None, None) for r in rows
    ], (18, 14, 77, 63))
    _write_sheet(book, "CLO_PI", PI_HEADER, [
        (r["course_code"], pi["pi_code"], None, None, None)
        for r in rows for pi in r["pis"] if not pi["covered"]
    ], (18, 14, 14, 14, 67))
    _write_sheet(book, "HocPhan", ("Mã học phần", "Tên học phần", "Đơn vị", "Kỳ", "Số CLO", "PI đã gắn",
                                "PI được giao", "Câu hỏi", "Câu có CLO và Bloom", "Đề cương trong bộ nguồn"), [
        (r["course_code"], r["course_name"], r["managing_unit"], r["semester_no"], len(r["clos"]),
         r["linked_pis"], len(r["pis"]), r["questions"], r["tagged_questions"],
         r["source"]["file"] if r["source"] and r["source"]["clos"] else
         "Bảng CLO trống" if r["source"] else "Chưa có đề cương đúng mã trong bộ nguồn")
        for r in rows
    ], (18, 40, 37, 9, 10, 13, 14, 11, 23, 66))
    _write_sheet(book, "PI_RaSoat", ("Mã học phần", "PI", "Mô tả PI", "Mức Phụ lục II", "CLO đã lưu",
                                    "Nguồn đã lưu", "Đối chiếu nội dung đã rà", "Gợi ý cần duyệt"), [
        (r["course_code"], pi["pi_code"], pi["description"], pi["level"],
         ", ".join(f'{m["clo_code"]} ({m["level"]})' for m in pi["links"]),
         "\n".join(f'{m["clo_code"]} · {m["source_reference"]}' for m in pi["links"] if m["source_reference"]),
         _review_text(pi.get("reviewed_evidence")),
         "\n".join(f'{c["code"]} · trang {", ".join(map(str, c["pages"]))} · {c["reason"]}'
                   for c in pi.get("suggested_clos", [])))
        for r in rows for pi in r["pis"]
    ], (17, 12, 68, 16, 26, 54, 75, 75))
    _write_sheet(book, "CLO_RaSoat", ("Mã học phần", "CLO", "Mô tả đã lưu", "Nguồn nhập",
                                     "CLO trong PDF", "Trang PDF", "Tham chiếu trên PDF"), [
        (r["course_code"], code, stored.get(code, {}).get("description"),
         stored.get(code, {}).get("source_reference"), original.get(code, {}).get("text"),
         ", ".join(map(str, original.get(code, {}).get("pages", []))),
         ", ".join(original.get(code, {}).get("refs", [])))
        for r in rows
        for stored, original in [({c["clo_code"]: c for c in r["clos"]},
                                  {c["code"]: c for c in (r["source"] or {}).get("clos", [])})]
        for code in sorted(stored.keys() | original.keys())
    ], (17, 12, 65, 45, 65, 15, 21))
    output = BytesIO()
    book.save(output)
    return output.getvalue()


def _review_text(review):
    if not review:
        return ""
    codes = ", ".join(r["code"] for r in review["clos"])
    return f'{codes} · {review["file"]}\n{review["reason"]}\nCần xác nhận mức đóng góp và phê duyệt ánh xạ.'


def read_inputs(data, program_code):
    try:
        with ZipFile(BytesIO(data)) as archive:
            if sum(x.file_size for x in archive.infolist()) > 24 * 1024 * 1024:
                raise ValueError("Tệp Excel vượt giới hạn sau giải nén")
        with_workbook = load_workbook(BytesIO(data), read_only=True, keep_links=False)
    except (BadZipFile, OSError, KeyError, ValueError, SyntaxError) as exc:
        raise HTTPException(422, "Không đọc được tệp Excel theo mẫu") from exc
    try:
        if "HuongDan" not in with_workbook or with_workbook["HuongDan"]["B2"].value != program_code:
            raise HTTPException(422, "Tệp Excel không thuộc CTĐT đang mở")
        output = {}
        for name, header, prefix in (("CLO", CLO_HEADER, 1), ("CLO_PI", PI_HEADER, 2)):
            if name not in with_workbook:
                raise HTTPException(422, f"Thiếu tab {name}")
            sheet = with_workbook[name]
            if (sheet.max_row or 0) > MAX_ROWS + 1:
                raise HTTPException(422, f"Tab {name} vượt {MAX_ROWS} dòng")
            sheet.reset_dimensions()
            rows = sheet.iter_rows(max_col=len(header))
            if tuple(cell.value for cell in next(rows, [])) != header:
                raise HTTPException(422, f"Các cột trong tab {name} không đúng mẫu")
            payload = []
            for index, cells in enumerate(rows, 2):
                if index > MAX_ROWS + 1:
                    raise HTTPException(422, f"Tab {name} vượt {MAX_ROWS} dòng")
                values = tuple(str(cell.value).strip() if cell.value is not None else "" for cell in cells)
                formula = any(cell.data_type == "f" for cell in cells)
                if formula or any(values[prefix:]):
                    payload.append((index, values, formula))
            output[name] = payload
        return output
    finally:
        with_workbook.close()


def import_approved(db, program_id, data, *, dry_run):
    program = db.get(Program, program_id)
    if not program:
        raise HTTPException(404, "Không tìm thấy CTĐT")
    inputs = read_inputs(data, program.code)
    if not dry_run:
        # Shared courses may appear in multiple curricula. Lock in one order.
        member = select(ProgramCourse.course_id).where(ProgramCourse.program_id == program_id)
        db.scalars(select(Course.id).where(Course.id.in_(member))
                   .order_by(Course.id).with_for_update()).all()
    courses, clos, pis, links = program_data(db, program_id)
    course_ids = {c["course_code"].upper(): c["id"] for c in courses}
    known_clos = {(c["course_id"], c["clo_code"].upper()): c for c in clos}
    known_pis = {(p["course_id"], p["pi_code"].upper()): p for p in pis}
    saved = {(m["course_id"], m["pi_id"], m["clo_code"].upper()): m["level"] for m in links}
    reports, create_clos, create_links = [], {}, {}
    for number, (course, code, description, ref), formula in inputs["CLO"]:
        cid = course_ids.get(course.upper())
        key = (cid, code.upper())
        old = known_clos.get(key) or create_clos.get(key)
        error = ("Không dùng công thức" if formula else
                 "Học phần không thuộc CTĐT" if cid is None else
                 "Mã CLO cần có 1–10 ký tự chữ, số, dấu chấm, gạch ngang hoặc gạch dưới"
                 if not fullmatch(r"[A-Z0-9][A-Z0-9._-]{0,9}", code.upper()) else
                 "Thiếu mô tả CLO hoặc nội dung quá dài" if not description or len(description) > 12000 else
                 "Cần ghi nguồn đã duyệt (tối đa 500 ký tự)" if not ref or len(ref) > 500 else
                 "Mã CLO đã có mô tả khác" if old and old["description"] != description else None)
        status = "error" if error else "unchanged" if old else "create"
        reports.append({"sheet": "CLO", "row": number, "course": course, "item": code, "status": status, "message": error})
        if status == "create":
            create_clos[key] = {"course_id": cid, "clo_code": code.upper(), "description": description, "source_reference": ref}
    for number, (course, pi_code, clo_code, level, ref), formula in inputs["CLO_PI"]:
        cid = course_ids.get(course.upper())
        clo_key = (cid, clo_code.upper())
        pi = known_pis.get((cid, pi_code.upper()))
        pi_id = pi["id"] if pi else None
        key = (cid, pi_id, clo_key[1])
        old = saved.get(key) or (create_links[key][1] if key in create_links else None)
        level = level.upper()
        error = ("Không dùng công thức" if formula else
                 "Học phần không thuộc CTĐT" if cid is None else
                 "PI không được giao cho học phần trong CTĐT này" if pi is None else
                 "Không tìm thấy mã CLO của học phần" if clo_key not in known_clos and clo_key not in create_clos else
                 "Mức đóng góp CLO phải là I, R hoặc M" if level not in outcomes.LEVEL_ORDER else
                 "Cần ghi nguồn đã duyệt (tối đa 500 ký tự)" if not ref or len(ref) > 500 else
                 "Ánh xạ đã có mức khác" if old and old != level else None)
        status = "error" if error else "unchanged" if old else "create"
        reports.append({"sheet": "CLO_PI", "row": number, "course": course, "item": f"{clo_code} → {pi_code}",
                        "status": status, "message": error})
        if status == "create":
            create_links[key] = (pi["plo_id"], level, ref)
    errors = sum(r["status"] == "error" for r in reports)
    applied = not dry_run and not errors and bool(create_clos or create_links)
    if applied:
        saved_clos = {key: value["id"] for key, value in known_clos.items()}
        new_clos = {key: CLO(**value) for key, value in create_clos.items()}
        db.add_all(list(new_clos.values()))
        db.flush()
        saved_clos.update({key: obj.id for key, obj in new_clos.items()})
        parents = {}
        for (cid, pi, code), (plo, level, ref) in create_links.items():
            clo_id = saved_clos[cid, code]
            db.add(CLOPIMapping(clo_id=clo_id, pi_id=pi, level=level, source_reference=ref))
            parent_key = (clo_id, plo)
            if parent_key not in parents:
                parent = db.get(CLOPLOMapping, parent_key)
                if parent is None:
                    parent = CLOPLOMapping(clo_id=clo_id, plo_id=plo, level=level)
                    db.add(parent)
                parents[parent_key] = parent
            parent = parents[parent_key]
            if outcomes.LEVEL_ORDER[level] > outcomes.LEVEL_ORDER[parent.level]:
                parent.level = level
        db.flush()
        if create_links:
            results.recompute_pi_plans(db, program_id=program_id, commit=False)
        db.commit()
    return {"applied": applied, "clos": len(create_clos), "links": len(create_links), "errors": errors, "rows": reports}
