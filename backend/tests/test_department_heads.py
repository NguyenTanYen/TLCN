from sqlalchemy import text

from app.database import SessionLocal, engine
from app.services import accounts, lms


def test_department_head_reports_and_account_delegation(client, admin, monkeypatch):
    calls = []

    def moodle_identity(lecturer, username, email):
        calls.append((lecturer.lecturer_code, username, email))
        if username == "dept-test-gv-b":
            raise lms.MoodleWSError("Moodle trùng tên nhưng khác định danh")
        return {"created": 1}

    monkeypatch.setattr(lms, "configured", lambda: True)
    monkeypatch.setattr(lms, "ensure_lecturer_identity", moodle_identity)
    department_ids, lecturer_ids, heads, head_ids, course_ids, section_ids = [], [], [], [], [], []
    for suffix in ("a", "b"):
        name = f"Bộ môn kiểm thử {suffix}"
        with SessionLocal() as db:
            department_id = db.execute(text("INSERT INTO departments(name) VALUES (:name)"), {"name": name}).lastrowid
            user, password = accounts.new_department_head(db, department_id, f"dept-test-head-{suffix}", f"Kiểm thử {suffix}")
            db.commit()
            department_ids.append(department_id)
            head_ids.append(user.id)
            credentials = {"username": user.username, "password": password}
        signed_in = client.post("/api/auth/login", json=credentials)
        assert signed_in.status_code == 200
        heads.append({"Authorization": "Bearer " + signed_in.json()["access_token"]})
        lecturer = client.post("/api/lecturer-accounts", headers=admin, json={
            "lecturer_code": f"dept-test-gv-{suffix}", "full_name": f"Giảng viên {suffix}", "department": name,
            "email": f"dept-test-gv-{suffix}@example.invalid", "create_account": False,
        })
        assert lecturer.status_code == 201
        lecturer_ids.append(lecturer.json()["id"])
        with engine.begin() as c:
            course_ids.append(c.execute(text("INSERT INTO courses(course_code,course_name,credits) VALUES(:code,:code,3)"),
                                        {"code": f"dept-test-{suffix}"}).lastrowid)
            c.execute(text("UPDATE courses SET department_id=:dept WHERE id=:id"), {"dept": department_id, "id": course_ids[-1]})
    for i, head in enumerate(heads):
        with engine.begin() as c:
            section_ids.append(c.execute(text("""INSERT INTO class_sections(course_id,semester_id,lecturer_id,section_code)
                SELECT :course, MIN(id), :lecturer, :code FROM semesters"""),
                {"course": course_ids[i], "lecturer": lecturer_ids[1 - i], "code": f"dept-test-section-{i}"}).lastrowid)
            clo = c.execute(text("INSERT INTO clos(course_id,clo_code,description,bloom_level_id) VALUES(:course,:code,'Demo',2)"),
                            {"course": course_ids[i], "code": f"CLO{i+1}"}).lastrowid
            c.execute(text("""INSERT INTO clo_results
                (class_section_id,clo_id,n_evaluated,n_achieved,achieved_pct,target_pct,is_achieved)
                VALUES(:section,:clo,2,1,50,70,0)"""), {"section": section_ids[i], "clo": clo})
        own = client.get("/api/departments/overview", headers=head).json()
        assert own["n_courses"] == 1
        assert [(row["id"], row["lecturer"]) for row in own["sections"]] == [(section_ids[i], f"Giảng viên {'ba'[i]}")]
        assert own["sections"][0]["clos"][0]["clo_code"] == f"CLO{i+1}"
        assert own["sections"][0]["clos"][0]["n_achieved"] == 1
        staff = client.get("/api/lecturer-accounts", headers=head).json()
        assert [row["id"] for row in staff] == [lecturer_ids[i]]
        assert "contact_email" not in staff[0]
        assert client.post(f"/api/lecturer-accounts/{lecturer_ids[1-i]}/account", headers=head, json={}).status_code == 404
        assert client.post(f"/api/lecturer-accounts/{lecturer_ids[i]}/moodle-sync", headers=head).status_code == 403
        assert client.post(f"/api/lecturer-accounts/{lecturer_ids[i]}/reset-password", headers=head).status_code == 403
        assert client.post("/api/auth/moodle-ticket", headers=head, json={"next": "/"}).status_code == 403
        assert client.get("/api/reports/programs/1/plo-summary", headers=head, params={"academic_year": "2026"}).status_code == 403
        assert client.post(f"/api/lecturer-accounts/{lecturer_ids[i]}/account", headers=head,
                           json={"email": "changed@example.invalid"}).status_code == 422
        issued = client.post(f"/api/lecturer-accounts/{lecturer_ids[i]}/account", headers=head, json={})
        assert issued.status_code == 201
        assert "password" not in issued.json()
        assert issued.json()["moodle_account"]["status"] == ("ok" if i == 0 else "error")
    rows = {row["id"]: row for row in client.get("/api/lecturer-accounts", headers=admin).json()}
    assert [rows[i]["moodle_identity_verified"] for i in lecturer_ids] == [1, 0]
    assert [rows[i]["issued_by"] for i in lecturer_ids] == ["dept-test-head-a", "dept-test-head-b"]
    assert len(calls) == 2 and calls[0] == ("dept-test-gv-a", "dept-test-gv-a", "dept-test-gv-a@example.invalid")
    for i, head in enumerate(heads):
        assert client.get(f"/api/class-sections/{section_ids[1-i]}/students", headers=head).status_code == 403
    with engine.begin() as c:
        c.execute(text("UPDATE department_heads SET department_id=:dept WHERE user_id=:id"), {"dept": department_ids[1], "id": head_ids[0]})
    assert [row["id"] for row in client.get("/api/lecturer-accounts", headers=heads[0]).json()] == [lecturer_ids[1]]
    with engine.begin() as c:
        c.execute(text("UPDATE users SET is_active=0 WHERE id=:id"), {"id": head_ids[0]})
    assert client.get("/api/departments/overview", headers=heads[0]).status_code == 401
    assert client.post("/api/departments", headers=admin, json={"name": "Bộ môn mới"}).status_code in (404, 405)
    assert client.post("/api/departments/heads", headers=admin, json={}).status_code in (404, 405)
    assert client.put(f"/api/departments/courses/{course_ids[0]}", headers=admin, json={}).status_code in (404, 405)
