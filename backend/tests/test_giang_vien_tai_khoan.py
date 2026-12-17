import io

import pytest
from openpyxl import Workbook
from sqlalchemy import text

from app.config import settings
from app.database import engine
from app.security import hash_password
from app.services import lms

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
P = "ZU"


def book(name, rows):
    wb = Workbook()
    wb.active.title = name
    for r in rows:
        wb.active.append(r)
    buf = io.BytesIO(); wb.save(buf)
    return buf.getvalue()


def send(client, admin, scope, data, dry=True):
    return client.post(f"/api/import/catalog?scope={scope}&dry_run={'true' if dry else 'false'}", headers=admin,
                       files={"file": ("a.xlsx", data, XLSX)}).json()


def q(sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).fetchall()


def login(client, u, p):
    return client.post("/api/auth/login", json={"username": u, "password": p})


@pytest.fixture(autouse=True, scope="module")
def cleanup():
    yield
    with engine.begin() as c:
        c.execute(text("DELETE FROM enrollments WHERE class_section_id IN (SELECT id FROM class_sections WHERE section_code LIKE :p)"), {"p": P + "%"})
        c.execute(text("DELETE FROM students WHERE student_code LIKE 'ZUS%'"))
        c.execute(text("DELETE FROM class_sections WHERE section_code LIKE :p"), {"p": P + "%"})
        c.execute(text("DELETE FROM program_courses WHERE course_id IN (SELECT id FROM courses WHERE course_code LIKE :p)"), {"p": P + "%"})
        c.execute(text("DELETE FROM courses WHERE course_code LIKE :p"), {"p": P + "%"})
        c.execute(text("DELETE FROM lecturers WHERE lecturer_code LIKE :p"), {"p": P + "%"})
        c.execute(text("DELETE FROM users WHERE username LIKE :p"), {"p": P.lower() + "%"})
        c.execute(text("DELETE FROM semesters WHERE academic_year='2093-2094'"))


GV = ["Mã GV", "Họ và tên", "Mã CTĐT", "Email"]


def test_import_lecturers_creates_login_accounts_and_dry_run_leaves_nothing(client, admin):
    data = book("Giảng viên", [GV, ["ZU01", "Nguyễn Zu Một", "KTDL-2026", "zu01@example.edu"], ["ZU02", "Trần Zu Hai", None, None]])
    pre = send(client, admin, "lecturers", data)
    assert pre["ok"] and pre["changes"] == 2 and pre["new_accounts"] == 2 and pre["accounts"] == []
    assert q("SELECT COUNT(*) FROM users WHERE username LIKE 'zu%'")[0][0] == 0
    assert q("SELECT COUNT(*) FROM lecturers WHERE lecturer_code LIKE 'ZU%'")[0][0] == 0
    done = send(client, admin, "lecturers", data, dry=False)
    assert done["applied"] and len(done["accounts"]) == 2
    acc = {a["username"]: a for a in done["accounts"]}
    assert set(acc) == {"zu01", "zu02"}
    r = login(client, "zu01", acc["zu01"]["password"])
    assert r.status_code == 200 and r.json()["user"]["role"] == "lecturer" and r.json()["user"]["lecturer_id"]
    assert q("SELECT email FROM users WHERE username='zu01'")[0][0] == "zu01@example.edu"
    again = send(client, admin, "lecturers", data, dry=False)
    assert again["ok"] and again["changes"] == 0 and again["accounts"] == []
    assert login(client, "zu01", acc["zu01"]["password"]).status_code == 200


def test_existing_lecturer_without_account_gets_one_and_existing_login_is_linked(client, admin):
    with engine.begin() as c:
        c.execute(text("INSERT INTO lecturers (lecturer_code, full_name) VALUES ('ZU03', 'Lê Zu Ba')"))
        c.execute(text("INSERT INTO users (username, password_hash, full_name, role) VALUES ('zu04', :h, 'Phạm Zu Bốn', 'lecturer')"),
                  {"h": hash_password("Co-San@123")})
        c.execute(text("INSERT INTO lecturers (lecturer_code, full_name) VALUES ('ZU04', 'Phạm Zu Bốn')"))
    d = send(client, admin, "lecturers", book("Giảng viên", [GV, ["ZU03", "Lê Zu Ba", None, None], ["ZU04", "Phạm Zu Bốn", None, None]]), dry=False)
    assert d["ok"] and d["changes"] == 2 and [a["username"] for a in d["accounts"]] == ["zu03"]
    assert q("SELECT u.username FROM lecturers l JOIN users u ON u.id=l.user_id WHERE l.lecturer_code='ZU04'")[0][0] == "zu04"
    assert login(client, "zu04", "Co-San@123").status_code == 200


def test_username_taken_by_another_kind_of_account_is_reported_not_overwritten(client, admin):
    with engine.begin() as c:
        c.execute(text("INSERT INTO users (username, password_hash, full_name, role) VALUES ('zu05', :h, 'Quản trị', 'admin')"), {"h": hash_password("x")})
    d = send(client, admin, "lecturers", book("Giảng viên", [GV, ["ZU05", "Hồ Zu Năm", None, None], ["ZU06", "Võ Zu Sáu", None, None]]), dry=False)
    assert not d["ok"] and d["n_errors"] == 1 and "không phải giảng viên" in d["errors"][0]["message"]
    assert q("SELECT COUNT(*) FROM lecturers WHERE lecturer_code IN ('ZU05','ZU06')")[0][0] == 0
    d = send(client, admin, "lecturers", book("Giảng viên", [GV, ["ZU06", "Võ Zu Sáu", None, "zu01@example.edu"]]))
    assert not d["ok"] and "đã được dùng" in d["errors"][0]["message"]


SEC = ["Mã lớp HP", "Mã môn", "Tên môn (tự hiện)", "Năm học", "Học kỳ", "Mã GV", "Họ tên GV (tự hiện)", "Số lớp (khi để trống Mã lớp HP)",
       "Số tín chỉ (môn mới)", "Email GV (GV mới)", "Mã CTĐT của GV (GV mới)"]


def test_teaching_import_creates_missing_course_lecturer_account_and_numbered_sections(client, admin):
    rows = [SEC, [None, "ZU201", "Môn Zu hai trăm", "2093-2094", 1, "ZU07", "Đỗ Zu Bảy", 3, 3, "zu07@example.edu", "CNTT-2026"]]
    pre = send(client, admin, "teaching", book("Lớp học phần", rows))
    assert pre["ok"] and pre["counts"]["Lớp học phần"]["tạo"] == 3 and pre["new_courses"] == ["ZU201 – Môn Zu hai trăm"] and pre["new_accounts"] == 1
    assert q("SELECT COUNT(*) FROM courses WHERE course_code='ZU201'")[0][0] == 0
    d = send(client, admin, "teaching", book("Lớp học phần", rows), dry=False)
    assert d["applied"] and len(d["new_section_ids"]) == 3 and [a["username"] for a in d["accounts"]] == ["zu07"]
    codes = [r[0] for r in q("SELECT section_code FROM class_sections WHERE section_code LIKE 'ZU201%' ORDER BY section_code")]
    assert codes == ["ZU201_01", "ZU201_02", "ZU201_03"]
    got = q("""SELECT DISTINCT l.lecturer_code, u.username, c.credits, (SELECT GROUP_CONCAT(p.code) FROM lecturer_programs lp JOIN programs p ON p.id=lp.program_id WHERE lp.lecturer_id=l.id) FROM class_sections cs JOIN lecturers l ON l.id=cs.lecturer_id
               JOIN users u ON u.id=l.user_id JOIN courses c ON c.id=cs.course_id WHERE cs.section_code LIKE 'ZU201%'""")
    assert [tuple(r) for r in got] == [("ZU07", "zu07", 3, "CNTT-2026")]
    assert q("SELECT COUNT(*) FROM program_courses pc JOIN courses c ON c.id=pc.course_id WHERE c.course_code='ZU201'")[0][0] > 0
    again = send(client, admin, "teaching", book("Lớp học phần", rows), dry=False)
    assert again["ok"] and again["changes"] == 0 and again["accounts"] == [] and again["new_courses"] == []
    assert len(again["unsynced_section_ids"]) == 3
    more = send(client, admin, "teaching", book("Lớp học phần", [SEC, [None, "ZU201", None, "2093-2094", 1, "ZU07", None, 4, None, None, None]]), dry=False)
    assert more["ok"] and more["counts"]["Lớp học phần"]["tạo"] == 1 and more["counts"]["Lớp học phần"]["giữ nguyên"] == 3


def test_teaching_import_rejects_inconsistent_rows(client, admin):
    def err(row):
        d = send(client, admin, "teaching", book("Lớp học phần", [SEC, row]))
        assert not d["ok"] and d["n_errors"] == 1, d
        return d["errors"][0]["message"]
    assert "không điền cả hai" in err(["ZU301_01", "ZU201", None, "2093-2094", 1, "ZU07", None, 2, None, None, None])
    assert "Thiếu Mã lớp HP" in err([None, "ZU201", None, "2093-2094", 1, "ZU07", None, None, None, None, None])
    assert "CTĐT" in err([None, "ZU201", None, "2093-2094", 1, "ZU98", "Người mới", 1, None, None, "KHONGCO"])
    assert "chưa có" in err([None, "ZU999", None, "2093-2094", 1, "ZU07", None, 1, None, None, None])
    assert "không phải" in err([None, "ZU201", "Tên khác hẳn", "2093-2094", 1, "ZU07", None, 1, None, None, None])
    assert "không phải" in err([None, "ZU201", None, "2093-2094", 1, "ZU07", "Người khác", 1, None, None, None])
    assert "chưa có" in err([None, "ZU201", None, "2093-2094", 1, "ZU77", None, 1, None, None, None])
    assert "từ 1 đến 60" in err([None, "ZU201", None, "2093-2094", 1, "ZU07", None, 99, None, None, None])
    assert q("SELECT COUNT(*) FROM lecturers WHERE lecturer_code='ZU77'")[0][0] == 0


def test_account_management_api(client, admin, gv):
    assert client.get("/api/lecturer-accounts", headers=gv).status_code == 403
    rows = client.get("/api/lecturer-accounts", headers=admin).json()
    assert {"zu01", "zu07"} <= {r["username"] for r in rows if r["username"]}
    mine = next(r for r in rows if r["lecturer_code"] == "ZU07")
    assert mine["n_sections"] == 4 and mine["n_moodle"] == 0 and mine["is_active"]

    r = client.post("/api/lecturer-accounts", headers=admin, json={"lecturer_code": "ZU08", "full_name": "Bùi Zu Tám", "email": "zu08@example.edu"})
    assert r.status_code == 201 and r.json()["username"] == "zu08"
    pw = r.json()["password"]
    assert login(client, "zu08", pw).status_code == 200
    assert client.post("/api/lecturer-accounts", headers=admin, json={"lecturer_code": "zu08", "full_name": "Trùng mã"}).status_code == 409
    assert client.post("/api/lecturer-accounts", headers=admin, json={"lecturer_code": "ZU09", "full_name": "Trùng mail", "email": "zu08@example.edu"}).status_code == 409
    assert q("SELECT COUNT(*) FROM lecturers WHERE lecturer_code='ZU09'")[0][0] == 0
    assert client.post("/api/lecturer-accounts", headers=admin, json={"lecturer_code": "Z U", "full_name": "Sai mã"}).status_code == 422

    lid = q("SELECT id FROM lecturers WHERE lecturer_code='ZU08'")[0][0]
    r = client.post(f"/api/lecturer-accounts/{lid}/reset-password", headers=admin)
    assert r.status_code == 200 and r.json()["password"] != pw
    assert login(client, "zu08", pw).status_code == 401 and login(client, "zu08", r.json()["password"]).status_code == 200

    r = client.put(f"/api/lecturer-accounts/{lid}", headers=admin, json={"full_name": "Bùi Zu Tám B", "program_ids": [2, 3], "email": "zu08b@example.edu", "is_active": False})
    assert r.status_code == 200 and r.json()["full_name"] == "Bùi Zu Tám B" and not r.json()["is_active"]
    assert sorted(p["code"] for p in r.json()["programs"]) == ["ATTT-2026", "KTDL-2026"]
    assert client.put(f"/api/lecturer-accounts/{lid}", headers=admin, json={"full_name": "Bùi Zu Tám B", "program_ids": [999], "is_active": False}).status_code == 422
    assert [x["id"] for x in client.get("/api/lecturers?program_id=3", headers=admin).json()] == [lid]
    assert [x["lecturer_code"] for x in client.get("/api/lecturers?program_id=1", headers=admin).json()] == ["ZU07"]
    assert {x["id"] for x in client.get(f"/api/lecturers?program_id=1&include={lid}", headers=admin).json()} == {lid, q("SELECT id FROM lecturers WHERE lecturer_code='ZU07'")[0][0]}
    assert len(client.get("/api/lecturers", headers=admin).json()) >= 7
    assert q("SELECT full_name FROM users WHERE username='zu08'")[0][0] == "Bùi Zu Tám B"
    tok = client.post(f"/api/lecturer-accounts/{lid}/reset-password", headers=admin).json()["password"]
    assert login(client, "zu08", tok).status_code == 401
    r = client.put(f"/api/lecturer-accounts/{lid}", headers=admin, json={"full_name": "Bùi Zu Tám B", "email": "zu01@example.edu", "is_active": True})
    assert r.status_code == 409
    r = client.put(f"/api/lecturer-accounts/{lid}", headers=admin, json={"full_name": "Bùi Zu Tám B", "is_active": True})
    assert r.status_code == 200 and login(client, "zu08", tok).status_code == 200

    with engine.begin() as c:
        c.execute(text("INSERT INTO lecturers (lecturer_code, full_name) VALUES ('ZU10', 'Không tài khoản')"))
    lid2 = q("SELECT id FROM lecturers WHERE lecturer_code='ZU10'")[0][0]
    assert client.post(f"/api/lecturer-accounts/{lid2}/reset-password", headers=admin).status_code == 409
    assert client.post(f"/api/lecturer-accounts/{lid2}/moodle-sync", headers=admin).status_code == 409
    r = client.post(f"/api/lecturer-accounts/{lid2}/account", headers=admin, json={})
    assert r.status_code == 201 and r.json()["username"] == "zu10"
    assert client.post(f"/api/lecturer-accounts/{lid2}/account", headers=admin, json={}).status_code == 409
    assert client.post("/api/lecturer-accounts/99999/reset-password", headers=admin).status_code == 404


def test_moodle_sync_sends_the_lecturer_account_as_course_teacher(client, admin, monkeypatch):
    lid = q("SELECT id FROM lecturers WHERE lecturer_code='ZU07'")[0][0]
    r = client.post(f"/api/lecturer-accounts/{lid}/moodle-sync", headers=admin)
    assert r.status_code == 200 and r.json()["skipped"] and r.json()["n_ok"] == 0
    sent = []

    def fake(function, params=None, timeout=60):
        sent.append((function, params))
        return {"courseid": 880000 + len(sent), "created": True, "usersmade": 1, "enrolled": 1, "users": []}
    monkeypatch.setattr(settings, "moodle_url", "http://moodle.test")
    monkeypatch.setattr(settings, "moodle_ws_token", "t")
    monkeypatch.setattr(lms, "call", fake)
    r = client.post(f"/api/lecturer-accounts/{lid}/moodle-sync", headers=admin).json()
    assert r["n_ok"] == 4 and r["n_error"] == 0
    assert all(f == "local_clo_provision_course" for f, _ in sent)
    one = sent[0][1]
    assert one["teachers"] == [{"username": "zu07", "firstname": "Bảy", "lastname": "Đỗ Zu", "email": "zu07@example.edu", "idnumber": "ZU07"}]
    assert one["shortname"] == "ZU201_01" and one["idnumber"] == "ZU201_01"
    assert q("SELECT COUNT(*) FROM class_sections WHERE section_code LIKE 'ZU201%' AND moodle_course_id IS NOT NULL")[0][0] == 4
    r = client.post(f"/api/lecturer-accounts/{lid}/moodle-sync", headers=admin).json()
    assert r["n_ok"] == 4
    d = client.post("/api/import/catalog?scope=teaching&dry_run=true", headers=admin,
                    files={"file": ("a.xlsx", book("Lớp học phần", [SEC, [None, "ZU201", None, "2093-2094", 1, "ZU07", None, 4, None, None, None]]), XLSX)}).json()
    assert d["ok"] and d["moodle_configured"]


def test_two_lecturers_teaching_same_course_get_distinct_section_codes(client, admin, monkeypatch):
    rows = [SEC,
            [None, "ZU401", "Môn Zu bốn trăm", "2093-2094", 1, "ZU07", None, 2, 3, None, None],
            [None, "ZU401", None, "2093-2094", 1, "ZU09", "Mã Zu Chín", 2, None, "zu09@example.edu", None]]
    pre = send(client, admin, "teaching", book("Lớp học phần", rows))
    assert pre["ok"] and pre["counts"]["Lớp học phần"]["tạo"] == 4
    d = send(client, admin, "teaching", book("Lớp học phần", rows), dry=False)
    assert d["ok"] and d["applied"]
    got = {r[0]: r[1] for r in q("""SELECT cs.section_code, l.lecturer_code FROM class_sections cs JOIN lecturers l ON l.id=cs.lecturer_id
                                    WHERE cs.section_code LIKE 'ZU401%'""")}
    assert got == {"ZU401_01": "ZU07", "ZU401_02": "ZU07", "ZU401_03": "ZU09", "ZU401_04": "ZU09"}
    again = send(client, admin, "teaching", book("Lớp học phần", rows), dry=False)
    assert again["ok"] and again["changes"] == 0
    later = send(client, admin, "teaching", book("Lớp học phần", [SEC, [None, "ZU401", None, "2093-2094", 1, "ZU09", None, 3, None, None, None]]), dry=False)
    assert later["ok"] and later["counts"]["Lớp học phần"]["tạo"] == 1
    assert q("SELECT lecturer_id=(SELECT id FROM lecturers WHERE lecturer_code='ZU09') FROM class_sections WHERE section_code='ZU401_05'")[0][0] == 1

    sent = []

    def fake(function, params=None, timeout=60):
        sent.append((function, params))
        if function == "local_clo_set_user_suspended":
            return {"found": params["username"] == "zu09", "userid": 5, "suspended": params["suspended"]}
        return {"courseid": 890000 + len(sent), "created": True, "usersmade": 0, "enrolled": 1, "unenrolled": 1, "users": []}
    monkeypatch.setattr(settings, "moodle_url", "http://moodle.test")
    monkeypatch.setattr(settings, "moodle_ws_token", "t")
    monkeypatch.setattr(lms, "call", fake)
    lid = q("SELECT id FROM lecturers WHERE lecturer_code='ZU09'")[0][0]
    r = client.post(f"/api/lecturer-accounts/{lid}/moodle-sync", headers=admin).json()
    assert r["n_ok"] == 3
    first = sent[0][1]
    assert [t["username"] for t in first["teachers"]] == ["zu09"] and "zu07" in first["removeteachers"] and "zu09" not in first["removeteachers"]

    base = {"full_name": "Mã Zu Chín", "department": None, "email": "zu09@example.edu"}
    off = client.put(f"/api/lecturer-accounts/{lid}", headers=admin, json={**base, "is_active": False}).json()
    assert not off["is_active"] and off["moodle"] == {"status": "ok", "suspended": True}
    assert sent[-1] == ("local_clo_set_user_suspended", {"username": "zu09", "suspended": True})
    same = client.put(f"/api/lecturer-accounts/{lid}", headers=admin, json={**base, "is_active": False}).json()
    assert "moodle" not in same
    on = client.put(f"/api/lecturer-accounts/{lid}", headers=admin, json={**base, "is_active": True}).json()
    assert on["moodle"]["suspended"] is False and on["is_active"]
    monkeypatch.setattr(lms, "call", lambda *a, **k: (_ for _ in ()).throw(lms.MoodleWSError("hỏng")))
    bad = client.put(f"/api/lecturer-accounts/{lid}", headers=admin, json={**base, "is_active": False}).json()
    assert not bad["is_active"] and bad["moodle"]["status"] == "error"
    client.put(f"/api/lecturer-accounts/{lid}", headers=admin, json={**base, "is_active": True})


def test_new_lecturer_gets_moodle_account_and_deleting_section_removes_moodle_course(client, admin, monkeypatch):
    sent = []
    state = {"deleted": True, "fail": False}

    def fake(function, params=None, timeout=60):
        sent.append((function, params))
        if function == "local_clo_ensure_users":
            return {"created": len(params["users"]), "users": []}
        if function == "local_clo_delete_course":
            if state["fail"]:
                raise lms.MoodleWSError("Moodle báo lỗi: hỏng")
            return {"deleted": state["deleted"], "reason": "" if state["deleted"] else "idnumber"}
        return {"courseid": 895000 + len(sent), "created": True, "usersmade": 0, "enrolled": 1, "unenrolled": 0, "users": []}
    r = client.post("/api/lecturer-accounts", headers=admin, json={"lecturer_code": "ZU20", "full_name": "Lê Zu Hai Mươi", "email": "zu20@example.edu"}).json()
    assert "moodle_account" in r, r
    assert r["moodle_account"]["status"] == "skipped"
    monkeypatch.setattr(settings, "moodle_url", "http://moodle.test")
    monkeypatch.setattr(settings, "moodle_ws_token", "t")
    monkeypatch.setattr(lms, "call", fake)
    r = client.post("/api/lecturer-accounts", headers=admin, json={"lecturer_code": "ZU21", "full_name": "Phạm Zu Hai Mốt"}).json()
    assert r["moodle_account"] == {"status": "ok", "created": 1}
    f, p = sent[-1]
    assert f == "local_clo_ensure_users" and p["users"] == [{"username": "zu21", "firstname": "Mốt", "lastname": "Phạm Zu Hai", "email": "", "idnumber": "ZU21"}]

    rows = [SEC, [None, "ZU501", "Môn Zu năm trăm", "2093-2094", 2, "ZU21", None, 2, 3, None, None]]
    d = send(client, admin, "teaching", book("Lớp học phần", rows), dry=False)
    assert d["ok"] and len(d["new_section_ids"]) == 2
    a, b = sorted(d["new_section_ids"])
    for sid in (a, b):
        assert client.post(f"/api/class-sections/{sid}/moodle-provision", headers=admin).status_code == 200
    mid = q("SELECT moodle_course_id FROM class_sections WHERE id=:i", i=a)[0][0]
    assert mid

    state["fail"] = True
    bad = client.delete(f"/api/class-sections/{a}", headers=admin)
    assert bad.status_code == 502 and q("SELECT COUNT(*) FROM class_sections WHERE id=:i", i=a)[0][0] == 1
    state["fail"] = False
    ok = client.delete(f"/api/class-sections/{a}", headers=admin).json()
    assert ok["moodle"]["status"] == "ok" and q("SELECT COUNT(*) FROM class_sections WHERE id=:i", i=a)[0][0] == 0
    assert sent[-1] == ("local_clo_delete_course", {"courseid": mid, "idnumber": "ZU501_01"})

    state["deleted"] = False
    kept = client.delete(f"/api/class-sections/{b}", headers=admin).json()
    assert kept["moodle"]["status"] == "kept" and q("SELECT COUNT(*) FROM class_sections WHERE id=:i", i=b)[0][0] == 0
    gone = client.delete(f"/api/class-sections/{b}", headers=admin)
    assert gone.status_code == 404


def test_master_file_imports_every_sheet_in_one_pass_with_defaults_for_blanks(client, admin):
    wb = Workbook(); wb.remove(wb.active)
    for name, rows in (("Giảng viên", [["Mã GV", "Họ và tên", "Mã CTĐT", "Email"], ["ZU30", "Vũ Zu Ba Mươi", "ATTT-2026", None]]),
                       ("Môn học", [["Mã môn", "Tên môn", "Số tín chỉ"], ["ZU601", "Môn Zu sáu trăm", None], ["ZU602", None, 2]]),
                       ("Lớp học phần", [SEC, [None, "ZU601", None, "2093-2094", 2, "ZU30", None, 2, None, None, None],
                                         ["ZU602_A", "ZU602", None, "2093-2094", 2, "ZU30", None, None, None, None, None]]),
                       ("Sinh viên", [["MSSV", "Họ và tên", "Lớp sinh hoạt", "Mã lớp HP", "Năm học", "Học kỳ"], ["ZUS01", "Sinh viên Zu", None, "ZU601_02", "2093-2094", 2]])):
        ws = wb.create_sheet(name)
        for r in rows:
            ws.append(r)
    buf = io.BytesIO(); wb.save(buf)
    pre = send(client, admin, "all", buf.getvalue())
    assert pre["ok"] and pre["dry_run"] and pre["changes"] > 0, pre["errors"]
    assert any("Số tín chỉ" in w for w in pre["warnings"]) and any("Tên môn" in w for w in pre["warnings"])
    assert q("SELECT COUNT(*) FROM courses WHERE course_code='ZU601'")[0][0] == 0
    d = send(client, admin, "all", buf.getvalue(), dry=False)
    assert d["ok"] and d["applied"], d["errors"]
    assert q("SELECT credits, course_name FROM courses WHERE course_code='ZU601'")[0] == (3, "Môn Zu sáu trăm")
    assert q("SELECT credits, course_name FROM courses WHERE course_code='ZU602'")[0] == (2, "ZU602")
    assert sorted(r[0] for r in q("SELECT section_code FROM class_sections WHERE section_code LIKE 'ZU60%'")) == ["ZU601_01", "ZU601_02", "ZU602_A"]
    assert [a["username"] for a in d["accounts"]] == ["zu30"]
    assert q("SELECT COUNT(*) FROM enrollments e JOIN class_sections cs ON cs.id=e.class_section_id WHERE cs.section_code='ZU601_02'")[0][0] == 1
    again = send(client, admin, "all", buf.getvalue(), dry=False)
    assert again["ok"] and again["changes"] == 0 and again["accounts"] == []


def test_master_template_has_every_sheet_and_looks_up_inside_the_file(client, admin):
    from openpyxl import load_workbook
    r = client.get("/api/import/template.xlsx?scope=all", headers=admin)
    assert r.status_code == 200
    wb = load_workbook(io.BytesIO(r.content))
    for name in ("Hướng dẫn", "Giảng viên", "Môn học", "Lớp học phần", "Phân công", "Sinh viên"):
        assert name in wb.sheetnames
    assert "Giảng viên" in str(wb["Lớp học phần"]["G2"].value) and "Môn học" in str(wb["Lớp học phần"]["C2"].value)
    assert "Tra cứu GV" not in wb.sheetnames


def test_lecturer_department_must_be_registered_and_is_listed(client, admin):
    custom = "Bộ môn kiểm thử hồ sơ giảng viên"
    with engine.begin() as db:
        department_id = db.execute(text("INSERT INTO departments(name) VALUES (:name)"), {"name": custom}).lastrowid
    r = client.get("/api/lecturer-accounts/departments", headers=admin)
    assert {"Công nghệ phần mềm", "Hệ thống thông tin", "Mạng và An ninh mạng", "Trí tuệ nhân tạo", custom} <= set(r.json())
    bad = client.post("/api/lecturer-accounts", headers=admin, json={"lecturer_code": "ZV01", "full_name": "Zv Một", "department": "Khoa học dữ liệu"})
    assert bad.status_code == 422
    ok = client.post("/api/lecturer-accounts", headers=admin, json={"lecturer_code": "ZV01", "full_name": "Zv Một", "department": "bộ môn công nghệ phần mềm"})
    assert ok.status_code == 201
    lid = ok.json()["id"]
    assert client.get("/api/lecturer-accounts", headers=admin).json() and next(x for x in client.get("/api/lecturer-accounts", headers=admin).json() if x["id"] == lid)["department"] == "Công nghệ phần mềm"
    assert client.put(f"/api/lecturer-accounts/{lid}", headers=admin, json={"full_name": "Zv Một", "department": "Linh tinh", "is_active": True}).status_code == 422
    assert client.put(f"/api/lecturer-accounts/{lid}", headers=admin, json={"full_name": "Zv Một", "department": custom, "is_active": True}).json()["department"] == custom
    ids = [x["id"] for x in client.get("/api/lecturers", headers=admin).json()]
    assert lid in ids
    with engine.begin() as c:
        c.execute(text("DELETE FROM users WHERE username='zv01'"))
        c.execute(text("DELETE FROM lecturers WHERE lecturer_code='ZV01'"))
        c.execute(text("DELETE FROM departments WHERE id=:id"), {"id": department_id})
