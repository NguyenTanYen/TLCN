import io

import pytest
from openpyxl import Workbook, load_workbook
from sqlalchemy import text

from app.database import engine

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
P = "ZP-2099"


def book(**sheets):
    wb = Workbook()
    wb.remove(wb.active)
    for name, rows in sheets.items():
        ws = wb.create_sheet(name.replace("_", " "))
        for r in rows:
            ws.append(r)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def send(client, headers, data, dry=True):
    return client.post(f"/api/import/catalog?scope=program&dry_run={'true' if dry else 'false'}", headers=headers,
                       files={"file": ("ctdt.xlsx", data, XLSX)}).json()


def one(sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).scalar()


def rows(sql, **p):
    with engine.connect() as c:
        return [tuple(r) for r in c.execute(text(sql), p)]


@pytest.fixture(autouse=True, scope="module")
def cleanup():
    yield
    with engine.begin() as c:
        c.execute(text("DELETE FROM courses WHERE course_code LIKE 'ZPC%'"))
        c.execute(text("DELETE FROM programs WHERE code IN (:p, 'ZP-NEW', 'ZP-TWO')"), {"p": P})


CTDT = [["Mã CTĐT", "Tên CTĐT", "Khóa áp dụng", "Tổng tín chỉ", "Số quyết định", "Chỉ tiêu PLO mặc định (%)"],
        [P, "Chương trình thử nghiệm", 2099, 120, "99/QĐ-TEST", 70]]
PLO = [["Mã CTĐT", "Mã PLO", "Nhóm", "Nội dung", "Chỉ tiêu đạt (%)", "Trình độ năng lực (1–6)", "Loại"],
       [P, "PLO1", 1, "Áp dụng kiến thức nền tảng", 70, 3, "CĐR chung"], [P, "PLO2", 2, "Thiết kế giải pháp", None, 4, "CĐR chuyên biệt"]]
PI = [["Mã CTĐT", "Mã PLO", "Mã PI", "Nội dung", "Trình độ năng lực (1–6)"],
      [P, "PLO1", "PI1.1", "Vận dụng toán", 3], [P, "PLO1", "PI1.2", "Vận dụng lập trình", 3], [P, "PLO2", "PI2.1", "Phân tích yêu cầu", 4]]
HP = [["Mã CTĐT", "Mã môn", "Tên môn (điền khi môn chưa có)", "Số tín chỉ (điền khi môn chưa có)", "Học kỳ trong CTĐT (1–12)", "Khối kiến thức", "Loại (Bắt buộc / Tự chọn)"],
      [P, "ZPC101", "Môn thử một", 3, 1, "Đại cương", "Bắt buộc"], [P, "ZPC102", "Môn thử hai", 2, 2, "Chuyên ngành", "Tự chọn"]]
DG = [["Mã CTĐT", "Mã môn", "Mã PI", "Mức (I, R, M hoặc 1–6)"], [P, "ZPC101", "PI1.1", "I"], [P, "ZPC102", "PI1.2", 3], [P, "ZPC102", "PI2.1", "R"]]
CLO = [["Mã môn", "Mã CLO", "Nội dung", "Mức Bloom"], ["ZPC102", "G1.1", "Giải thích khái niệm", "Hiểu"], ["ZPC102", "G1.2", "Cài đặt thuật toán", "Vận dụng"]]
CP = [["Mã môn", "Mã CLO", "Mã CTĐT", "Mã PI", "Mức đóng góp (I, R, M)"], ["ZPC102", "G1.1", P, "PI1.2", "R"], ["ZPC102", "G1.2", None, "PI2.1", "M"],
      ["ZPC102", "G1.2", P, "PI1.2", "R"]]


def full():
    return book(CTĐT=CTDT, PLO=PLO, PI=PI, Học_phần_CTĐT=HP, Đóng_góp_PI=DG, CLO=CLO, CLO_PI=CP)


def test_chi_admin_duoc_nhap(client, gv):
    assert client.post("/api/import/catalog?scope=program", headers=gv, files={"file": ("a.xlsx", full(), XLSX)}).status_code == 403
    assert client.get("/api/import/template.xlsx?scope=program", headers=gv).status_code == 403


def test_xem_truoc_khong_luu(client, admin):
    d = send(client, admin, full())
    assert d["ok"] and d["dry_run"] and not d["applied"], d["errors"]
    assert d["counts"]["CTĐT"]["tạo"] == 1 and d["counts"]["PLO"]["tạo"] == 2 and d["counts"]["PI"]["tạo"] == 3
    assert d["counts"]["Học phần CTĐT"]["tạo"] == 2 and d["counts"]["Đóng góp PI"]["tạo"] == 3
    assert d["counts"]["CLO"]["tạo"] == 2 and d["counts"]["CLO-PI"]["tạo"] == 2
    assert one("SELECT COUNT(*) FROM programs WHERE code=:p", p=P) == 0
    assert one("SELECT COUNT(*) FROM courses WHERE course_code='ZPC101'") == 0


def test_nhap_that_va_nhap_lai(client, admin):
    d = send(client, admin, full(), dry=False)
    assert d["ok"] and d["applied"], d["errors"]
    assert sorted(d["new_courses"]) == ["ZPC101", "ZPC102"]
    pid = one("SELECT id FROM programs WHERE code=:p", p=P)
    assert rows("SELECT name, cohort_year, total_credits, decision_no, target_pct FROM programs WHERE id=:i", i=pid) == [
        ("Chương trình thử nghiệm", 2099, 120, "99/QĐ-TEST", 70)]
    assert rows("SELECT plo_code, group_no, target_pct, competency_level, plo_type FROM plos WHERE program_id=:i ORDER BY plo_code", i=pid) == [
        ("PLO1", 1, 70, 3, "CĐR chung"), ("PLO2", 2, 75, 4, "CĐR chuyên biệt")]
    assert one("SELECT COUNT(*) FROM performance_indicators pi JOIN plos p ON p.id=pi.plo_id WHERE p.program_id=:i", i=pid) == 3
    assert rows("""SELECT c.course_code, x.semester_no, x.knowledge_block, x.is_elective FROM program_courses x JOIN courses c ON c.id=x.course_id
                   WHERE x.program_id=:i ORDER BY c.course_code""", i=pid) == [("ZPC101", 1, "Đại cương", 0), ("ZPC102", 2, "Chuyên ngành", 1)]
    assert rows("""SELECT c.course_code, pi.pi_code, x.level FROM pi_courses x JOIN courses c ON c.id=x.course_id JOIN performance_indicators pi ON pi.id=x.pi_id
                   JOIN plos p ON p.id=pi.plo_id WHERE p.program_id=:i ORDER BY c.course_code, pi.pi_code""", i=pid) == [
        ("ZPC101", "PI1.1", "I"), ("ZPC102", "PI1.2", "3"), ("ZPC102", "PI2.1", "R")]
    assert rows("""SELECT k.clo_code, b.name_vi FROM clos k JOIN courses c ON c.id=k.course_id JOIN bloom_levels b ON b.id=k.bloom_level_id
                   WHERE c.course_code='ZPC102' ORDER BY k.clo_code""") == [("G1.1", "Hiểu"), ("G1.2", "Vận dụng")]
    assert rows("""SELECT k.clo_code, pi.pi_code, m.level FROM clo_pi_mapping m JOIN clos k ON k.id=m.clo_id JOIN courses c ON c.id=k.course_id
                   JOIN performance_indicators pi ON pi.id=m.pi_id WHERE c.course_code='ZPC102' ORDER BY k.clo_code, pi.pi_code""") == [
        ("G1.1", "PI1.2", "R"), ("G1.2", "PI1.2", "R"), ("G1.2", "PI2.1", "M")]
    assert rows("""SELECT k.clo_code, pl.plo_code, m.level FROM clo_plo_mapping m JOIN clos k ON k.id=m.clo_id JOIN plos pl ON pl.id=m.plo_id
                   JOIN courses c ON c.id=k.course_id WHERE c.course_code='ZPC102' ORDER BY k.clo_code, pl.plo_code""") == [
        ("G1.1", "PLO1", "R"), ("G1.2", "PLO1", "R"), ("G1.2", "PLO2", "M")]
    again = send(client, admin, full(), dry=False)
    assert again["ok"] and again["changes"] == 0, again["rows"]
    assert one("SELECT COUNT(*) FROM courses WHERE course_code LIKE 'ZPC%'") == 2


def test_cap_nhat_va_thay_the_clo_pi(client, admin):
    pi2 = [r[:] for r in PI]
    pi2[1][3] = "Vận dụng toán rời rạc"
    cp2 = [CP[0], CP[1], ["ZPC102", "G1.2", None, "PI2.1", "M"]]
    hp2 = [HP[0], [P, "ZPC102", None, None, 4, None, "Bắt buộc"]]
    d = send(client, admin, book(PI=pi2, Học_phần_CTĐT=hp2, CLO_PI=cp2), dry=False)
    assert d["ok"], d["errors"]
    assert d["counts"]["PI"]["cập nhật"] == 1 and d["counts"]["PI"]["giữ nguyên"] == 2
    assert d["counts"]["Học phần CTĐT"]["cập nhật"] == 1
    assert d["counts"]["CLO-PI"]["cập nhật"] == 1 and d["counts"]["CLO-PI"]["giữ nguyên"] == 1
    assert one("SELECT description FROM performance_indicators WHERE pi_code='PI1.1' AND plo_id IN (SELECT id FROM plos WHERE program_id=(SELECT id FROM programs WHERE code=:p))", p=P) == "Vận dụng toán rời rạc"
    assert rows("""SELECT x.semester_no, x.knowledge_block, x.is_elective FROM program_courses x JOIN courses c ON c.id=x.course_id
                   WHERE c.course_code='ZPC102'""") == [(4, "Chuyên ngành", 0)]
    assert rows("""SELECT pi.pi_code FROM clo_pi_mapping m JOIN clos k ON k.id=m.clo_id JOIN performance_indicators pi ON pi.id=m.pi_id
                   WHERE k.clo_code='G1.2' AND k.course_id=(SELECT id FROM courses WHERE course_code='ZPC102')""") == [("PI2.1",)]
    assert rows("""SELECT pl.plo_code FROM clo_plo_mapping m JOIN clos k ON k.id=m.clo_id JOIN plos pl ON pl.id=m.plo_id
                   WHERE k.clo_code='G1.2' AND k.course_id=(SELECT id FROM courses WHERE course_code='ZPC102')""") == [("PLO2",)]


@pytest.mark.parametrize("sheets,needle", [
    (dict(CTĐT=[["Mã CTĐT", "Tên CTĐT"], ["ZP-NEW", None]]), "cần có Tên"),
    (dict(PLO=[["Mã CTĐT", "Mã PLO", "Nhóm", "Nội dung"], ["KHONG-CO", "PLO9", 1, "x"]]), "Chưa có CTĐT"),
    (dict(PLO=[["Mã CTĐT", "Mã PLO", "Nhóm", "Nội dung"], [P, "PLO9", None, "x"]]), "Nhóm"),
    (dict(PI=[["Mã CTĐT", "Mã PLO", "Mã PI", "Nội dung"], [P, "PLO9", "PI9.1", "x"]]), "Chưa có PLO"),
    (dict(PI=[["Mã CTĐT", "Mã PLO", "Mã PI", "Nội dung"], [P, "PLO2", "PI1.1", "x"]]), "đang thuộc PLO1"),
    (dict(Học_phần_CTĐT=[["Mã CTĐT", "Mã môn"], [P, "ZPC999"]]), "Chưa có môn"),
    (dict(Đóng_góp_PI=[["Mã CTĐT", "Mã môn", "Mã PI", "Mức"], [P, "ZPC101", "PI1.1", "X"]]), "không hợp lệ"),
    (dict(Đóng_góp_PI=[["Mã CTĐT", "Mã môn", "Mã PI", "Mức"], [P, "ZPC102", "PI9.9", "I"]]), "Chưa có PI"),
    (dict(CLO=[["Mã môn", "Mã CLO", "Nội dung", "Mức Bloom"], ["ZPC102", "G1.1", "x", "Khác"]]), "Bloom"),
    (dict(CLO_PI=[["Mã môn", "Mã CLO", "Mã PI", "Mức"], ["ZPC102", "G9.9", "PI1.2", "R"]]), "chưa có CLO"),
    (dict(CLO_PI=[["Mã môn", "Mã CLO", "Mã PI", "Mức"], ["ZPC102", "G1.1", "PI1.2", "R"], ["ZPC102", "G1.1", "PI1.2", "M"]]), "đã có PI"),
    (dict(CTĐT=[["Mã CTĐT", "Tên CTĐT"], [P, "A"], [P, "B"]]), "bị lặp"),
])
def test_dong_loi_khong_luu_gi(client, admin, sheets, needle):
    before = one("SELECT COUNT(*) FROM programs") + one("SELECT COUNT(*) FROM plos") + one("SELECT COUNT(*) FROM performance_indicators")
    d = send(client, admin, book(**sheets), dry=False)
    assert not d["ok"] and not d["applied"]
    assert any(needle in e["message"] for e in d["errors"]), d["errors"]
    assert all(e["row"] for e in d["errors"])
    after = one("SELECT COUNT(*) FROM programs") + one("SELECT COUNT(*) FROM plos") + one("SELECT COUNT(*) FROM performance_indicators")
    assert before == after
    assert one("SELECT COUNT(*) FROM programs WHERE code='ZP-NEW'") == 0


def test_loi_o_dong_sau_khong_luu_dong_truoc(client, admin):
    data = book(CTĐT=[["Mã CTĐT", "Tên CTĐT"], ["ZP-NEW", "Chương trình mới"]], PLO=[["Mã CTĐT", "Mã PLO", "Nhóm", "Nội dung"], ["ZP-NEW", "PLO1", None, "x"]])
    d = send(client, admin, data, dry=False)
    assert not d["ok"] and d["counts"]["CTĐT"]["tạo"] == 1
    assert one("SELECT COUNT(*) FROM programs WHERE code='ZP-NEW'") == 0


def test_mon_ngoai_ctdt_khong_ghi_nhan_dong_gop(client, admin):
    with engine.begin() as c:
        c.execute(text("INSERT INTO courses (course_code, course_name, credits) VALUES ('ZPC103', 'Môn ngoài CTĐT', 3)"))
    d = send(client, admin, book(Đóng_góp_PI=[["Mã CTĐT", "Mã môn", "Mã PI", "Mức"], [P, "ZPC103", "PI1.1", "I"]]))
    assert not d["ok"] and "chưa thuộc" in d["errors"][0]["message"]


def test_clo_pi_khong_ro_ctdt_va_pi_trung(client, admin):
    two = book(CTĐT=[["Mã CTĐT", "Tên CTĐT"], ["ZP-TWO", "CTĐT thứ hai"]], PLO=[["Mã CTĐT", "Mã PLO", "Nhóm", "Nội dung"], ["ZP-TWO", "PLO1", 1, "x"]],
               PI=[["Mã CTĐT", "Mã PLO", "Mã PI", "Nội dung"], ["ZP-TWO", "PLO1", "PI1.2", "Trùng mã với CTĐT khác"]],
               Học_phần_CTĐT=[["Mã CTĐT", "Mã môn"], ["ZP-TWO", "ZPC102"]])
    try:
        assert send(client, admin, two, dry=False)["ok"]
        d = send(client, admin, book(CLO_PI=[["Mã môn", "Mã CLO", "Mã PI", "Mức"], ["ZPC102", "G1.1", "PI1.2", "R"]]))
        assert not d["ok"] and "nhiều CTĐT" in d["errors"][0]["message"]
        d = send(client, admin, book(CLO_PI=[["Mã môn", "Mã CLO", "Mã CTĐT", "Mã PI", "Mức"], ["ZPC102", "G1.1", "ZP-TWO", "PI1.2", "M"]]))
        assert d["ok"] and d["counts"]["CLO-PI"]["cập nhật"] == 1
    finally:
        with engine.begin() as c:
            c.execute(text("DELETE FROM programs WHERE code='ZP-TWO'"))


def test_file_mau_nhap_lai_khong_doi_gi(client, admin):
    r = client.get("/api/import/template.xlsx?scope=program", headers=admin)
    assert r.status_code == 200
    wb = load_workbook(io.BytesIO(r.content))
    assert {"Hướng dẫn", "CTĐT", "PLO", "PI", "Học phần CTĐT", "Đóng góp PI", "CLO", "CLO-PI"} <= set(wb.sheetnames)
    d = send(client, admin, r.content)
    assert d["ok"] and d["changes"] == 0, d["errors"] or d["rows"][:5]
    assert d["counts"]["CTĐT"]["giữ nguyên"] >= 1 and d["counts"]["CLO-PI"]["giữ nguyên"] >= 1


def test_file_khong_hop_le(client, admin):
    assert client.post("/api/import/catalog?scope=program", headers=admin, files={"file": ("a.xlsx", b"khong phai excel", XLSX)}).status_code == 422
    r = client.post("/api/import/catalog?scope=program", headers=admin, files={"file": ("a.xlsx", book(Sheet_khác=[["a"], [1]]), XLSX)})
    assert r.status_code == 422 and "sheet" in r.json()["detail"].lower()
    r = client.post("/api/import/catalog?scope=program", headers=admin, files={"file": ("a.xlsx", book(PLO=[["Cột lạ"], [1]]), XLSX)})
    assert r.status_code == 422 and "tiêu đề" in r.json()["detail"]
