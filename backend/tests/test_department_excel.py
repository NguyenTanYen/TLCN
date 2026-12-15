import io

from openpyxl import load_workbook
from sqlalchemy import text

from app.database import engine
from app.services import lms


def test_department_excel_previews_then_applies_atomically(client, admin, gv, monkeypatch):
    def unexpected_moodle(*args, **kwargs):
        raise AssertionError("Nhập phân quyền không gọi Moodle")

    monkeypatch.setattr(lms, "configured", lambda: True)
    monkeypatch.setattr(lms, "ensure_users", unexpected_moodle)
    with engine.begin() as db:
        db.execute(text("INSERT INTO courses(course_code,course_name,credits) VALUES('ExcelDept','Demo Excel',3)"))
    template = client.get("/api/import/template.xlsx?scope=departments", headers=admin)
    assert template.status_code == 200
    wb = load_workbook(io.BytesIO(template.content))
    wb["Bộ môn"].append(["Bộ môn demo Excel"])
    wb["Trưởng bộ môn"].append(["excel-head", "Trưởng bộ môn Demo", "Bộ môn demo Excel"])
    wb["Học phần của bộ môn"].append(["ExcelDept", "Bộ môn demo Excel"])
    roster_sheet = wb["Hồ sơ giảng viên"]
    roster_sheet.append(["excel-gv", "Giảng viên Demo", "Bộ môn demo Excel", "excel-gv@example.invalid"])
    roster_row = roster_sheet.max_row

    def submit(*, dry_run=True, headers=admin):
        upload = io.BytesIO()
        wb.save(upload)
        return client.post("/api/import/catalog", headers=headers, params={"scope": "departments", "dry_run": dry_run},
                           files={"file": ("demo.xlsx", upload.getvalue(), template.headers["content-type"])})

    assert submit(headers=gv).status_code == 403
    pre = submit().json()
    assert pre["ok"] and pre["changes"] == 4 and pre["new_head_accounts"] == 1 and not pre["head_accounts"]
    assert all(r["name"] != "Bộ môn demo Excel" for r in client.get("/api/departments", headers=admin).json())
    roster_sheet.cell(roster_row, 3, "Bộ môn không tồn tại")
    invalid = submit(dry_run=False).json()
    assert invalid["n_errors"] == 1 and not invalid["applied"] and not invalid["head_accounts"], invalid["errors"]
    assert invalid["errors"][0]["key"] == "department_lecturers", invalid["errors"]
    assert all(r["name"] != "Bộ môn demo Excel" for r in client.get("/api/departments", headers=admin).json())
    roster_sheet.cell(roster_row, 3, "Bộ môn demo Excel")
    done = submit(dry_run=False).json()
    assert done["applied"] and done["changes"] == 4 and not done["accounts"], done["errors"]
    account = done["head_accounts"][0]
    login = client.post("/api/auth/login", json={k: account[k] for k in ("username", "password")}).json()
    head_auth = {"Authorization": "Bearer " + login["access_token"]}
    overview = client.get("/api/departments/overview", headers=head_auth).json()
    assert overview["n_courses"] == 1
    roster = client.get("/api/lecturer-accounts", headers=head_auth).json()
    assert len(roster) == 1 and roster[0]["has_contact_email"] and roster[0]["user_id"] is None
    assert submit(headers=head_auth).status_code == 403
    repeat = submit(dry_run=False).json()
    assert repeat["ok"] and repeat["changes"] == 0 and not repeat["head_accounts"]
