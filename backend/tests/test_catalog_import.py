import io

import pytest
from openpyxl import Workbook, load_workbook
from sqlalchemy import text

from app.database import engine

XLSX = ("file.xlsx", None, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
PREFIX = "ZT"


def book(**sheets):
    wb = Workbook()
    wb.remove(wb.active)
    for name, rows in sheets.items():
        ws = wb.create_sheet(name.replace("_", " "))
        for r in rows:
            ws.append(r)
    buf = io.BytesIO(); wb.save(buf)
    return buf.getvalue()


def send(client, headers, data, dry=True):
    return client.post(f"/api/import/catalog?dry_run={'true' if dry else 'false'}", headers=headers,
                       files={"file": ("nhap.xlsx", data, XLSX[2])})


def scalar(sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).scalar()


@pytest.fixture(autouse=True, scope="module")
def cleanup():
    yield
    with engine.begin() as c:
        c.execute(text("DELETE FROM assessment_assignments WHERE course_id IN (SELECT id FROM courses WHERE course_code LIKE :p)"), {"p": PREFIX + "%"})
        c.execute(text("DELETE FROM class_sections WHERE section_code LIKE :p"), {"p": PREFIX + "%"})
        c.execute(text("DELETE FROM program_courses WHERE course_id IN (SELECT id FROM courses WHERE course_code LIKE :p)"), {"p": PREFIX + "%"})
        c.execute(text("DELETE FROM courses WHERE course_code LIKE :p"), {"p": PREFIX + "%"})
        c.execute(text("DELETE FROM students WHERE student_code LIKE :p"), {"p": PREFIX + "%"})
        c.execute(text("DELETE FROM lecturers WHERE lecturer_code LIKE :p"), {"p": PREFIX + "%"})
        c.execute(text("DELETE FROM semesters WHERE academic_year='2091-2092'"))


GV = [["Mã GV", "Họ và tên", "Bộ môn"], ["ZT01", "Nguyễn Zeta Một", "Bộ môn Thử"], ["ZT02", "Trần Zeta Hai", "Bộ môn Thử"]]
MON = [["Mã môn", "Tên môn", "Số tín chỉ", "Chỉ tiêu đạt CĐR (%)"], ["ZT101", "Môn thử một", 3, 80], ["ZT102", "Môn thử hai", 2, None]]
LOP = [["Mã lớp HP", "Mã môn", "Năm học", "Học kỳ", "Mã GV", "Họ tên GV"], ["ZT101_01", "ZT101", "2091-2092", 1, "ZT01", None],
       ["ZT102_01", "ZT102", "2091-2092", "HKII", None, "Trần Zeta Hai"]]
PC = [["Mã môn", "Năm học", "Học kỳ", "Mã GV", "Tất cả GV hướng dẫn (x)", "Ghi chú"], ["ZT101", "2091-2092", 1, "ZT01", None, "Ghi chú A"],
      ["ZT102", "2091-2092", 1, None, "x", None]]


def full():
    return book(Giảng_viên=GV, Môn_học=MON, Lớp_học_phần=LOP, Phân_công=PC)


def test_only_admin_can_use_import(client, admin, gv):
    assert client.get("/api/import/template.xlsx", headers=gv).status_code == 403
    assert send(client, gv, full()).status_code == 403
    assert client.get("/api/import/template.xlsx", headers=admin).status_code == 200


def test_rejects_bad_files(client, admin):
    assert send(client, admin, b"khong phai excel").status_code == 422
    assert send(client, admin, book(Khác=[["a", "b"], [1, 2]])).status_code == 422
    r = send(client, admin, book(Môn_học=[["Mã môn", "Tên"], ["A1", "B"]]))
    assert r.status_code == 422 and "Số tín chỉ" not in r.json()["detail"]


def test_preview_changes_nothing_then_apply_creates_everything(client, admin):
    r = send(client, admin, full())
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["ok"] and d["dry_run"] and not d["applied"], d["errors"]
    assert d["counts"]["Giảng viên"]["tạo"] == 2 and d["counts"]["Môn học"]["tạo"] == 2
    assert d["counts"]["Lớp học phần"]["tạo"] == 2 and d["counts"]["Phân công"]["tạo"] == 2
    assert d["new_semesters"] == ["HKI 91-92", "HKII 91-92"]
    assert scalar("SELECT COUNT(*) FROM lecturers WHERE lecturer_code LIKE 'ZT%'") == 0
    assert scalar("SELECT COUNT(*) FROM semesters WHERE academic_year='2091-2092'") == 0
    d = send(client, admin, full(), dry=False).json()
    assert d["ok"] and d["applied"] and len(d["new_section_ids"]) == 2
    assert scalar("SELECT COUNT(*) FROM lecturers WHERE lecturer_code LIKE 'ZT%'") == 2
    assert scalar("SELECT clo_target_pct FROM courses WHERE course_code='ZT101'") == 80
    assert scalar("SELECT clo_target_pct FROM courses WHERE course_code='ZT102'") == 75
    assert scalar("SELECT managing_unit FROM courses WHERE course_code='ZT101'") == "Khoa Công nghệ Thông tin"
    assert scalar("SELECT COUNT(*) FROM program_courses pc JOIN courses c ON c.id=pc.course_id WHERE c.course_code='ZT101'") == scalar("SELECT COUNT(*) FROM programs")
    assert scalar("SELECT l.lecturer_code FROM class_sections cs JOIN lecturers l ON l.id=cs.lecturer_id WHERE cs.section_code='ZT102_01'") == "ZT02"
    assert scalar("SELECT COUNT(*) FROM assessment_assignments a JOIN courses c ON c.id=a.course_id WHERE c.course_code='ZT102' AND a.all_supervisors=1 AND a.lecturer_id IS NULL") == 1
    assert scalar("SELECT note FROM assessment_assignments a JOIN courses c ON c.id=a.course_id WHERE c.course_code='ZT101'") == "Ghi chú A"
    assert scalar("SELECT name FROM semesters WHERE academic_year='2091-2092' AND term=2") == "HKII 91-92"


def test_importing_the_same_file_again_changes_nothing(client, admin):
    d = send(client, admin, full(), dry=False).json()
    assert d["ok"] and d["changes"] == 0 and d["new_section_ids"] == []
    assert all(c["tạo"] == 0 and c["cập nhật"] == 0 for c in d["counts"].values())


def test_updates_are_reported_and_blank_cells_keep_old_values(client, admin):
    gv = [GV[0], ["ZT01", "Nguyễn Zeta Mới", None], GV[2]]
    mon = [MON[0], ["ZT101", "Môn thử một (đổi tên)", None, None], MON[2]]
    lop = [LOP[0], ["ZT101_01", "ZT101", "2091-2092", 1, "ZT02", None], LOP[2]]
    d = send(client, admin, book(Giảng_viên=gv, Môn_học=mon, Lớp_học_phần=lop), dry=False).json()
    assert d["ok"] and d["changes"] == 3, d
    assert scalar("SELECT full_name FROM lecturers WHERE lecturer_code='ZT01'") == "Nguyễn Zeta Mới"
    assert scalar("SELECT department FROM lecturers WHERE lecturer_code='ZT01'") == "Bộ môn Thử"
    assert scalar("SELECT credits FROM courses WHERE course_code='ZT101'") == 3
    assert scalar("SELECT course_name FROM courses WHERE course_code='ZT101'") == "Môn thử một (đổi tên)"
    assert d["new_section_ids"] == [] and len(d["lecturer_changed_ids"]) == 1
    assert scalar("SELECT l.lecturer_code FROM class_sections cs JOIN lecturers l ON l.id=cs.lecturer_id WHERE cs.section_code='ZT101_01'") == "ZT02"


def test_one_bad_row_saves_nothing_and_reports_every_error_with_row_number(client, admin):
    before = scalar("SELECT COUNT(*) FROM lecturers")
    gv = [GV[0], ["ZT03", "Người mới", None]]
    mon = [MON[0], ["ZT103", "Thiếu tín chỉ", None, None], ["ZT101", "Dòng lặp", 3, None], ["ZT101", "Dòng lặp 2", 3, None]]
    lop = [LOP[0], ["ZT103_01", "ZT103", "2091-2092", 1, "ZT03", None], ["ZT101_02", "ZT101", "2091-2092", 7, "ZT03", None],
           ["ZT101_03", "ZT101", "2091-92", 1, "KHONGCO", None], ["ZT101_04", "ZT101", "2091-2092", 1, "ZT03", "Sai Tên"],
           ["ZT101_05", "KHONGMON", "2091-2092", 1, "ZT03", None], ["ZT101_06", "ZT101", "2091-2093", 1, "ZT03", None]]
    pc = [PC[0], ["ZT101", "2091-2092", 1, "ZT03", "x", None], ["ZT101", "2091-2092", 1, None, None, None]]
    d = send(client, admin, book(Giảng_viên=gv, Môn_học=mon, Lớp_học_phần=lop, Phân_công=pc), dry=False).json()
    assert not d["ok"] and not d["applied"] and d["changes"] == 0
    msgs = {(e["sheet"], e["row"]): e["message"] for e in d["errors"]}
    assert "tín chỉ" in msgs[("Môn học", 2)]
    assert "lặp" in msgs[("Môn học", 4)]
    assert "Học kỳ" in msgs[("Lớp học phần", 3)]
    assert "KHONGCO" in msgs[("Lớp học phần", 4)]
    assert "Sai Tên" in msgs[("Lớp học phần", 5)]
    assert "KHONGMON" in msgs[("Lớp học phần", 6)]
    assert "2091-2093" in msgs[("Lớp học phần", 7)]
    assert "cả hai" in msgs[("Phân công", 2)]
    assert "Thiếu giảng viên" in msgs[("Phân công", 3)]
    assert scalar("SELECT COUNT(*) FROM lecturers") == before
    assert scalar("SELECT COUNT(*) FROM courses WHERE course_code='ZT103'") == 0


def test_lecturer_can_be_given_by_name_and_ambiguous_names_need_a_code(client, admin):
    by_name = book(Lớp_học_phần=[LOP[0], ["ZT102_09", "ZT102", "2091-2092", 1, None, "trần zeta hai"]])
    d = send(client, admin, by_name).json()
    assert d["ok"] and d["rows"][0]["label"].endswith("ZT02 Trần Zeta Hai")
    send(client, admin, book(Giảng_viên=[GV[0], ["ZT04", "Trần Zeta Hai", None]]), dry=False)
    d = send(client, admin, by_name).json()
    assert not d["ok"] and "ZT02" in d["errors"][0]["message"] and "ZT04" in d["errors"][0]["message"]


def test_class_with_exams_cannot_change_course(client, admin):
    cs = scalar("SELECT id FROM class_sections WHERE section_code='ZT102_01'")
    with engine.begin() as c:
        c.execute(text("INSERT INTO exams (class_section_id, exam_title, exam_type, status) VALUES (:c, 'Bài thử ZT', 'online', 'Draft')"), {"c": cs})
    try:
        d = send(client, admin, book(Lớp_học_phần=[LOP[0], ["ZT102_01", "ZT101", "2091-2092", "2", "ZT02", None]])).json()
        assert not d["ok"] and "bài kiểm tra" in d["errors"][0]["message"]
    finally:
        with engine.begin() as c:
            c.execute(text("DELETE FROM exams WHERE class_section_id=:c"), {"c": cs})


def test_template_is_complete_and_round_trips_without_changes(client, admin):
    r = client.get("/api/import/template.xlsx", headers=admin)
    assert r.status_code == 200 and "attachment" in r.headers["content-disposition"]
    wb = load_workbook(io.BytesIO(r.content))
    assert wb.sheetnames == ["Hướng dẫn", "Giảng viên", "Môn học", "Lớp học phần", "Phân công", "Sinh viên"]
    n_lec = scalar("SELECT COUNT(*) FROM lecturers")
    assert wb["Giảng viên"].max_row == n_lec + 1
    assert "VLOOKUP" in wb["Lớp học phần"]["G2"].value and "VLOOKUP" in wb["Lớp học phần"]["C2"].value
    assert {dv.type for dv in wb["Lớp học phần"].data_validations.dataValidation} == {"list"}
    d = send(client, admin, r.content).json()
    assert d["ok"], d["errors"]
    assert d["changes"] == 0
    assert d["counts"]["Giảng viên"]["giữ nguyên"] == n_lec
    assert d["counts"]["Lớp học phần"] == {"tạo": 0, "cập nhật": 0, "giữ nguyên": 0, "lỗi": 0}


SV = [["MSSV", "Họ và tên", "Lớp sinh hoạt", "Mã lớp HP"], ["ZT001", "Sinh viên Zeta Một", "ZT23A", "ZT101_01"],
      ["ZT002", "Sinh viên Zeta Hai", "ZT23A", "ZT101_01"], ["ZT002", "Sinh viên Zeta Hai", "ZT23A", "ZT102_01"],
      ["ZT003", "Sinh viên Zeta Ba", None, None]]


def with_students(rows):
    lop = [LOP[0], LOP[1], ["ZT102_01", "ZT102", "2091-2092", "HKII", "ZT02", None]]
    return book(Giảng_viên=GV, Môn_học=MON, Lớp_học_phần=lop, Sinh_viên=rows)


def test_students_sheet_creates_students_and_enrolls_them_in_sections_of_the_same_file(client, admin):
    d = send(client, admin, with_students(SV)).json()
    assert d["ok"], d["errors"]
    assert d["counts"]["Sinh viên"]["tạo"] == 3 and d["counts"]["Sinh viên"]["cập nhật"] == 1
    assert scalar("SELECT COUNT(*) FROM students WHERE student_code LIKE 'ZT0%'") == 0
    d = send(client, admin, with_students(SV), dry=False).json()
    assert d["applied"], d["errors"]
    assert scalar("SELECT COUNT(*) FROM students WHERE student_code LIKE 'ZT0%'") == 3
    assert scalar("SELECT COUNT(*) FROM enrollments e JOIN class_sections cs ON cs.id=e.class_section_id WHERE cs.section_code LIKE 'ZT10%'") == 3
    again = send(client, admin, with_students(SV)).json()
    assert again["ok"] and again["changes"] == 0


def test_students_sheet_reports_unknown_section_and_updates_names(client, admin):
    bad = with_students([SV[0], ["ZT004", "Sinh viên Bốn", "ZT23A", "ZT999_01"], ["ZT005", "Sinh viên Năm", "ZT23A", "ZT101_01"]])
    d = send(client, admin, bad).json()
    assert not d["ok"] and d["n_errors"] == 1 and "ZT999_01" in d["errors"][0]["message"] and d["errors"][0]["row"] == 2
    renamed = with_students([["MSSV", "Họ và tên", "Lớp sinh hoạt", "Mã lớp HP"], ["ZT001", "Sinh viên Zeta Một (đổi)", "ZT23B", "ZT101_01"]])
    r = send(client, admin, renamed, dry=False).json()
    assert r["ok"] and r["counts"]["Sinh viên"]["cập nhật"] == 1
    assert scalar("SELECT full_name FROM students WHERE student_code='ZT001'") == "Sinh viên Zeta Một (đổi)"
    assert scalar("SELECT class_name FROM students WHERE student_code='ZT001'") == "ZT23B"


def test_class_page_accepts_xlsx_and_csv_and_offers_a_template(client, admin, gv):
    cs = scalar("SELECT id FROM class_sections WHERE section_code='ZT101_01'")
    assert cs
    wb = book(Sinh_viên=[["MSSV", "Họ tên", "Lớp"], ["ZT010", "Sinh viên Mười", "ZT23C"], ["ZT011", "Sinh viên Mười Một", "ZT23C"]])
    r = client.post(f"/api/class-sections/{cs}/students/import", headers=admin, files={"file": ("ds.xlsx", wb, XLSX[2])})
    assert r.status_code == 200 and r.json()["added"] == 2, r.text
    r = client.post(f"/api/class-sections/{cs}/students/import", headers=admin, files={"file": ("ds.csv", "student_code,full_name,class_name\nZT012,Mười Hai,ZT23C\nZT010,Mười,ZT23C\n".encode(), "text/csv")})
    assert r.json()["added"] == 1
    bad = client.post(f"/api/class-sections/{cs}/students/import", headers=admin, files={"file": ("x.xlsx", book(Khác=[["a"], [1]]), XLSX[2])})
    assert bad.status_code == 422
    t = client.get("/api/students/template.xlsx", headers=gv)
    assert t.status_code == 200 and load_workbook(io.BytesIO(t.content)).sheetnames == ["Sinh viên"]
