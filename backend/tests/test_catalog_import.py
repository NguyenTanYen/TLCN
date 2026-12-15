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


def send(client, headers, data, scope, dry=True):
    return client.post(f"/api/import/catalog?scope={scope}&dry_run={'true' if dry else 'false'}", headers=headers,
                       files={"file": ("nhap.xlsx", data, XLSX[2])})


def seed(client, admin):
    for scope, data in (("lecturers", book(Giảng_viên=GV)), ("courses", book(Môn_học=MON))):
        d = send(client, admin, data, scope, dry=False).json()
        assert d["ok"], d["errors"]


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
        c.execute(text("DELETE FROM users WHERE username LIKE :p"), {"p": PREFIX.lower() + "%"})
        c.execute(text("DELETE FROM semesters WHERE academic_year='2091-2092'"))


GV = [["Mã GV", "Họ và tên", "Bộ môn"], ["ZT01", "Nguyễn Zeta Một", "Hệ thống thông tin"], ["ZT02", "Trần Zeta Hai", "bộ môn Trí tuệ nhân tạo"]]
MON = [["Mã môn", "Tên môn", "Số tín chỉ", "Chỉ tiêu đạt CĐR (%)"], ["ZT101", "Môn thử một", 3, 80], ["ZT102", "Môn thử hai", 2, None]]
LOP = [["Mã lớp HP", "Mã môn", "Năm học", "Học kỳ", "Mã GV", "Họ tên GV"], ["ZT101_01", "ZT101", "2091-2092", 1, "ZT01", None],
       ["ZT102_01", "ZT102", "2091-2092", "HKII", None, "Trần Zeta Hai"]]
PC = [["Mã môn", "Năm học", "Học kỳ", "Mã GV", "Tất cả GV hướng dẫn (x)", "Ghi chú"], ["ZT101", "2091-2092", 1, "ZT01", None, "Ghi chú A"],
      ["ZT102", "2091-2092", 1, None, "x", None]]


def test_only_admin_can_use_import(client, admin, gv):
    assert client.get("/api/import/template.xlsx?scope=teaching", headers=gv).status_code == 403
    assert send(client, gv, book(Giảng_viên=GV), "lecturers").status_code == 403
    assert client.get("/api/import/template.xlsx?scope=teaching", headers=admin).status_code == 200
    assert client.get("/api/import/template.xlsx?scope=khac", headers=admin).status_code == 422


def test_rejects_bad_files_and_sheets_of_another_kind(client, admin):
    assert send(client, admin, b"khong phai excel", "lecturers").status_code == 422
    assert send(client, admin, book(Khác=[["a", "b"], [1, 2]]), "lecturers").status_code == 422
    r = send(client, admin, book(Môn_học=[["Tên", "Số"], ["A1", "B"]]), "courses")
    assert r.status_code == 422 and "Số tín chỉ" not in r.json()["detail"]
    r = send(client, admin, book(Giảng_viên=GV, Môn_học=MON), "lecturers")
    assert r.status_code == 422 and "mục nhập khác" in r.json()["detail"]
    assert send(client, admin, book(Giảng_viên=GV), "teaching").status_code == 422


def test_lecturers_and_courses_are_imported_separately(client, admin):
    d = send(client, admin, book(Giảng_viên=GV), "lecturers").json()
    assert d["ok"] and d["dry_run"] and d["counts"] == {"Giảng viên": {"tạo": 2, "cập nhật": 0, "giữ nguyên": 0, "lỗi": 0}}
    assert scalar("SELECT COUNT(*) FROM lecturers WHERE lecturer_code LIKE 'ZT%'") == 0
    seed(client, admin)
    assert scalar("SELECT COUNT(*) FROM lecturers WHERE lecturer_code LIKE 'ZT%'") == 2
    assert scalar("SELECT clo_target_pct FROM courses WHERE course_code='ZT101'") == 80
    assert scalar("SELECT clo_target_pct FROM courses WHERE course_code='ZT102'") == 75
    assert scalar("SELECT managing_unit FROM courses WHERE course_code='ZT101'") == "Khoa Công nghệ Thông tin"
    assert scalar("SELECT COUNT(*) FROM program_courses pc JOIN courses c ON c.id=pc.course_id WHERE c.course_code='ZT101'") == scalar("SELECT COUNT(*) FROM programs")


def test_teaching_assignment_needs_lecturers_and_courses_already_in_the_system(client, admin):
    d = send(client, admin, book(Lớp_học_phần=LOP), "teaching").json()
    assert d["ok"], d["errors"]
    assert d["counts"]["Lớp học phần"]["tạo"] == 2
    assert d["new_semesters"] == ["HKI 91-92", "HKII 91-92"]
    assert scalar("SELECT COUNT(*) FROM semesters WHERE academic_year='2091-2092'") == 0
    d = send(client, admin, book(Lớp_học_phần=LOP), "teaching", dry=False).json()
    assert d["ok"] and d["applied"] and len(d["new_section_ids"]) == 2
    preview = send(client, admin, book(Lớp_học_phần=LOP), "teaching").json()
    assert preview["changes"] == 0 and preview["n_unsynced_sections"] == 2 and not preview["unsynced_section_ids"]
    resume = send(client, admin, book(Lớp_học_phần=LOP), "teaching", dry=False).json()
    assert resume["applied"] and resume["changes"] == 0
    assert sorted(resume["unsynced_section_ids"]) == sorted(d["new_section_ids"])
    assert scalar("SELECT l.lecturer_code FROM class_sections cs JOIN lecturers l ON l.id=cs.lecturer_id WHERE cs.section_code='ZT102_01'") == "ZT02"
    assert scalar("SELECT name FROM semesters WHERE academic_year='2091-2092' AND term=2") == "HKII 91-92"
    unknown = send(client, admin, book(Lớp_học_phần=[LOP[0], ["ZT101_09", "ZT101", "2091-2092", 1, "ZT77", None]]), "teaching").json()
    assert not unknown["ok"] and "ZT77" in unknown["errors"][0]["message"] and "mục nhập" in unknown["errors"][0]["message"]


def test_assessment_assignment_is_a_separate_import(client, admin):
    d = send(client, admin, book(Phân_công=PC), "assessment", dry=False).json()
    assert d["ok"] and d["applied"] and d["counts"]["Phân công"]["tạo"] == 2, d["errors"]
    assert scalar("SELECT COUNT(*) FROM assessment_assignments a JOIN courses c ON c.id=a.course_id WHERE c.course_code='ZT102' AND a.all_supervisors=1 AND a.lecturer_id IS NULL") == 1
    assert scalar("SELECT note FROM assessment_assignments a JOIN courses c ON c.id=a.course_id WHERE c.course_code='ZT101'") == "Ghi chú A"
    bad = send(client, admin, book(Phân_công=[PC[0], ["ZT101", "2091-2092", 1, "ZT01", "x", None], ["ZT101", "2091-2092", 1, None, None, None]]), "assessment").json()
    msgs = {e["row"]: e["message"] for e in bad["errors"]}
    assert not bad["ok"] and "cả hai" in msgs[2] and "Thiếu giảng viên" in msgs[3]


def test_importing_the_same_file_again_changes_nothing(client, admin):
    for scope, data in (("lecturers", book(Giảng_viên=GV)), ("courses", book(Môn_học=MON)),
                        ("teaching", book(Lớp_học_phần=LOP)), ("assessment", book(Phân_công=PC))):
        d = send(client, admin, data, scope, dry=False).json()
        assert d["ok"] and d["changes"] == 0 and d["new_section_ids"] == [], (scope, d)


def test_updates_are_reported_and_blank_cells_keep_old_values(client, admin):
    d = send(client, admin, book(Giảng_viên=[GV[0], ["ZT01", "Nguyễn Zeta Mới", None], GV[2]]), "lecturers", dry=False).json()
    assert d["ok"] and d["changes"] == 1
    assert scalar("SELECT full_name FROM lecturers WHERE lecturer_code='ZT01'") == "Nguyễn Zeta Mới"
    assert scalar("SELECT department FROM lecturers WHERE lecturer_code='ZT02'") == "Trí tuệ nhân tạo"
    assert scalar("SELECT department FROM lecturers WHERE lecturer_code='ZT01'") == "Hệ thống thông tin"
    d = send(client, admin, book(Môn_học=[MON[0], ["ZT101", "Môn thử một (đổi tên)", None, None], MON[2]]), "courses", dry=False).json()
    assert d["ok"] and d["changes"] == 1
    assert scalar("SELECT credits FROM courses WHERE course_code='ZT101'") == 3
    assert scalar("SELECT course_name FROM courses WHERE course_code='ZT101'") == "Môn thử một (đổi tên)"
    d = send(client, admin, book(Lớp_học_phần=[LOP[0], ["ZT101_01", "ZT101", "2091-2092", 1, "ZT02", None], LOP[2]]), "teaching", dry=False).json()
    assert d["ok"] and d["changes"] == 1 and d["new_section_ids"] == [] and len(d["lecturer_changed_ids"]) == 1
    assert scalar("SELECT l.lecturer_code FROM class_sections cs JOIN lecturers l ON l.id=cs.lecturer_id WHERE cs.section_code='ZT101_01'") == "ZT02"


def test_one_bad_row_saves_nothing_and_reports_every_error_with_row_number(client, admin):
    before = scalar("SELECT COUNT(*) FROM courses")
    mon = [MON[0], ["ZT103", "Tín chỉ sai", 99, None], ["ZT101", "Dòng lặp", 3, None], ["ZT101", "Dòng lặp 2", 3, None]]
    d = send(client, admin, book(Môn_học=mon), "courses", dry=False).json()
    msgs = {e["row"]: e["message"] for e in d["errors"]}
    assert not d["ok"] and not d["applied"] and d["changes"] == 0
    assert "tín chỉ" in msgs[2] and "lặp" in msgs[4]
    assert scalar("SELECT COUNT(*) FROM courses") == before
    lop = [LOP[0], ["ZT101_02", "ZT101", "2091-2092", 7, "ZT02", None], ["ZT101_03", "ZT101", "2091-92", 1, "KHONGCO", None],
           ["ZT101_04", "ZT101", "2091-2092", 1, "ZT02", "Sai Tên"], ["ZT101_05", "KHONGMON", "2091-2092", 1, "ZT02", None],
           ["ZT101_06", "ZT101", "2091-2093", 1, "ZT02", None]]
    d = send(client, admin, book(Lớp_học_phần=lop), "teaching", dry=False).json()
    msgs = {e["row"]: e["message"] for e in d["errors"]}
    assert not d["ok"] and not d["applied"] and d["changes"] == 0
    assert "Học kỳ" in msgs[2] and "KHONGCO" in msgs[3] and "Sai Tên" in msgs[4] and "KHONGMON" in msgs[5] and "2091-2093" in msgs[6]
    assert scalar("SELECT COUNT(*) FROM class_sections WHERE section_code LIKE 'ZT101_0%' AND section_code <> 'ZT101_01'") == 0


def test_lecturer_can_be_given_by_name_and_ambiguous_names_need_a_code(client, admin):
    by_name = book(Lớp_học_phần=[LOP[0], ["ZT102_09", "ZT102", "2091-2092", 1, None, "trần zeta hai"]])
    d = send(client, admin, by_name, "teaching").json()
    assert d["ok"] and d["rows"][0]["label"].endswith("ZT02 Trần Zeta Hai")
    send(client, admin, book(Giảng_viên=[GV[0], ["ZT04", "Trần Zeta Hai", None]]), "lecturers", dry=False)
    d = send(client, admin, by_name, "teaching").json()
    assert not d["ok"] and "ZT02" in d["errors"][0]["message"] and "ZT04" in d["errors"][0]["message"]


def test_class_with_exams_cannot_change_course(client, admin):
    cs = scalar("SELECT id FROM class_sections WHERE section_code='ZT102_01'")
    with engine.begin() as c:
        c.execute(text("INSERT INTO exams (class_section_id, exam_title, exam_type, status) VALUES (:c, 'Bài thử ZT', 'online', 'Draft')"), {"c": cs})
    try:
        d = send(client, admin, book(Lớp_học_phần=[LOP[0], ["ZT102_01", "ZT101", "2091-2092", "2", "ZT02", None]]), "teaching").json()
        assert not d["ok"] and "bài kiểm tra" in d["errors"][0]["message"]
    finally:
        with engine.begin() as c:
            c.execute(text("DELETE FROM exams WHERE class_section_id=:c"), {"c": cs})


def test_year_and_term_formats_and_students_never_create_semesters(client, admin):
    forms = [("2091-2092", 1), ("2091-92", "1"), ("2091/2092", "HKI"), ("2091", "hoc ky 1")]
    for y, t in forms:
        d = send(client, admin, book(Lớp_học_phần=[LOP[0], ["ZT101_01", "ZT101", y, t, "ZT02", None]]), "teaching").json()
        assert d["ok"] and d["rows"][0]["action"] == "giữ nguyên", (y, t, d)
    for y, t, msg in (("2091-2093", 1, "năm sau"), ("20x1", 1, "không hợp lệ"), ("2091-2092", 4, "Học kỳ"), ("", 1, "Thiếu Năm học")):
        d = send(client, admin, book(Lớp_học_phần=[LOP[0], ["ZT101_01", "ZT101", y, t, "ZT02", None]]), "teaching").json()
        assert not d["ok"] and msg in d["errors"][0]["message"], (y, t, d)
    before = scalar("SELECT COUNT(*) FROM semesters")
    d = send(client, admin, book(Sinh_viên=[SV[0] + ["Năm học", "Học kỳ"], ["ZT020", "Sinh viên Hai Mươi", "ZT23A", "ZT101_01", "2092-2093", 1]]), "students", dry=False).json()
    assert not d["ok"] and "Chưa có học kỳ" in d["errors"][0]["message"]
    assert scalar("SELECT COUNT(*) FROM semesters") == before
    d = send(client, admin, book(Sinh_viên=[SV[0] + ["Năm học", "Học kỳ"], ["ZT021", "Sinh viên Hai Mốt", "ZT23A", "ZT101_01", "2091-2092", None]]), "students").json()
    assert not d["ok"] and "Thiếu Học kỳ" in d["errors"][0]["message"]


def test_students_can_be_given_a_program_that_contains_the_class_course(client, admin):
    prog = scalar("SELECT code FROM programs ORDER BY id LIMIT 1")
    head = SV[0] + ["Năm học", "Học kỳ", "Mã CTĐT"]
    bad = send(client, admin, book(Sinh_viên=[head, ["ZT931", "Sinh viên Ba Mốt", "ZT23A", "ZT101_01", None, None, "KHONGCO"]]), "students").json()
    assert not bad["ok"] and "KHONGCO" in bad["errors"][0]["message"]
    ok = send(client, admin, book(Sinh_viên=[head, ["ZT931", "Sinh viên Ba Mốt", "ZT23A", "ZT101_01", None, None, prog]]), "students", dry=False).json()
    assert ok["ok"] and ok["applied"], ok["errors"]
    assert scalar("SELECT p.code FROM students s JOIN programs p ON p.id=s.program_id WHERE s.student_code='ZT931'") == prog
    again = send(client, admin, book(Sinh_viên=[head, ["ZT931", "Sinh viên Ba Mốt", "ZT23A", "ZT101_01", None, None, prog]]), "students").json()
    assert again["ok"] and again["changes"] == 0


def test_templates_are_per_kind_and_round_trip_without_changes(client, admin):
    names = {"lecturers": ["Hướng dẫn", "Giảng viên"], "courses": ["Hướng dẫn", "Môn học"],
             "teaching": ["Hướng dẫn", "Lớp học phần", "Tra cứu GV", "Tra cứu môn", "Tra cứu học kỳ"],
             "assessment": ["Hướng dẫn", "Phân công", "Tra cứu GV", "Tra cứu môn", "Tra cứu học kỳ"],
             "students": ["Hướng dẫn", "Sinh viên", "Tra cứu lớp HP", "Tra cứu học kỳ"]}
    n_lec = scalar("SELECT COUNT(*) FROM lecturers")
    for scope, sheets in names.items():
        r = client.get(f"/api/import/template.xlsx?scope={scope}", headers=admin)
        assert r.status_code == 200 and "attachment" in r.headers["content-disposition"]
        wb = load_workbook(io.BytesIO(r.content))
        assert wb.sheetnames == sheets, scope
        d = send(client, admin, r.content, scope).json()
        assert d["ok"], (scope, d["errors"])
        assert d["changes"] == (scalar("SELECT COUNT(*) FROM lecturers WHERE user_id IS NULL") if scope == "lecturers" else 0), scope
        if scope == "lecturers":
            assert wb["Giảng viên"].max_row == n_lec + 1 and d["counts"]["Giảng viên"]["giữ nguyên"] + d["changes"] == n_lec
        if scope == "teaching":
            assert "VLOOKUP" in wb["Lớp học phần"]["G2"].value and "Tra cứu GV" in wb["Lớp học phần"]["G2"].value


SV = [["MSSV", "Họ và tên", "Lớp sinh hoạt", "Mã lớp HP"], ["ZT001", "Sinh viên Zeta Một", "ZT23A", "ZT101_01"],
      ["ZT002", "Sinh viên Zeta Hai", "ZT23A", "ZT101_01"], ["ZT002", "Sinh viên Zeta Hai", "ZT23A", "ZT102_01"],
      ["ZT003", "Sinh viên Zeta Ba", None, None]]


def with_students(rows):
    return book(Sinh_viên=rows)


def test_students_import_creates_students_and_enrolls_them_in_existing_sections(client, admin):
    d = send(client, admin, with_students(SV), "students").json()
    assert d["ok"], d["errors"]
    assert d["counts"]["Sinh viên"]["tạo"] == 3 and d["counts"]["Sinh viên"]["cập nhật"] == 1
    assert scalar("SELECT COUNT(*) FROM students WHERE student_code LIKE 'ZT0%'") == 0
    d = send(client, admin, with_students(SV), "students", dry=False).json()
    assert d["applied"], d["errors"]
    assert scalar("SELECT COUNT(*) FROM students WHERE student_code LIKE 'ZT0%'") == 3
    assert scalar("SELECT COUNT(*) FROM enrollments e JOIN class_sections cs ON cs.id=e.class_section_id WHERE cs.section_code LIKE 'ZT10%' AND e.student_id IN (SELECT id FROM students WHERE student_code LIKE 'ZT0%')") == 3
    again = send(client, admin, with_students(SV), "students").json()
    assert again["ok"] and again["changes"] == 0


def test_students_sheet_reports_unknown_section_and_updates_names(client, admin):
    bad = with_students([SV[0], ["ZT004", "Sinh viên Bốn", "ZT23A", "ZT999_01"], ["ZT005", "Sinh viên Năm", "ZT23A", "ZT101_01"]])
    d = send(client, admin, bad, "students").json()
    assert not d["ok"] and d["n_errors"] == 1 and "ZT999_01" in d["errors"][0]["message"] and d["errors"][0]["row"] == 2
    renamed = with_students([["MSSV", "Họ và tên", "Lớp sinh hoạt", "Mã lớp HP"], ["ZT001", "Sinh viên Zeta Một (đổi)", "ZT23B", "ZT101_01"]])
    r = send(client, admin, renamed, "students", dry=False).json()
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


def test_lecturer_import_rejects_unknown_department_and_updates_existing(client, admin):
    bad = send(client, admin, book(Giảng_viên=[GV[0], ["ZT03", "Lê Zeta Ba", "Khoa học dữ liệu"]]), "lecturers").json()
    assert not bad["ok"] and "Bộ môn" in bad["errors"][0]["message"]
    send(client, admin, book(Giảng_viên=GV), "lecturers", dry=False)
    send(client, admin, book(Giảng_viên=[GV[0], ["ZT01", "Nguyễn Zeta Một", "CNPM"]]), "lecturers", dry=False)
    assert scalar("SELECT department FROM lecturers WHERE lecturer_code='ZT01'") == "Hệ thống thông tin"
    send(client, admin, book(Giảng_viên=[GV[0], ["ZT01", "Nguyễn Zeta Một", "Mạng và An ninh mạng"]]), "lecturers", dry=False)
    assert scalar("SELECT department FROM lecturers WHERE lecturer_code='ZT01'") == "Mạng và An ninh mạng"
