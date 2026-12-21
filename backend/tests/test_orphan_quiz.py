import pytest
from sqlalchemy import text

from app.database import engine
from app.services import lms, moodle


@pytest.mark.parametrize("status", ["missing", "deleted"])
def test_orphan_quiz_absences(client, gv, gv_other, monkeypatch, status):
    created = client.post("/api/exams", headers=gv, json={
        "exam_type": "online", "class_section_id": 1, "exam_title": "Orphan Quiz",
        "items": [{"question_id": 1, "points": 1}]})
    eid = created.json()["id"]
    path = f"/api/exams/{eid}"

    def sql(statement):
        with engine.begin() as c:
            return c.execute(text(statement), {"e": eid})

    sql("UPDATE exams SET moodle_quiz_id=998877 WHERE id=:e")
    sql("""INSERT INTO exam_attempts (exam_id,student_id,source,status)
           SELECT :e,student_id,'moodle','absent' FROM enrollments WHERE class_section_id=1""")
    sql("""INSERT INTO item_level_results (attempt_id,question_id,response_status)
           SELECT id,1,'absent' FROM exam_attempts WHERE exam_id=:e""")
    state = None
    monkeypatch.setattr(moodle, "quiz_state", lambda *args: state)
    assert client.delete(path, headers=gv_other).status_code == 403
    assert client.delete(path, headers=gv).status_code == 409
    state = {"exists": True, "name": ""}
    assert client.delete(path, headers=gv).status_code == 409
    state = {"exists": False}
    for col, value, reset in [
        ("status", "'finished'", "'absent'"), ("is_makeup", "1", "0"),
        ("source", "'manual'", "'moodle'"), ("moodle_attempt_id", "9999", "NULL")
    ]:
        sql(f"UPDATE exam_attempts SET {col}={value} WHERE exam_id=:e ORDER BY id LIMIT 1")
        assert client.delete(path, headers=gv).status_code == 409
        sql(f"UPDATE exam_attempts SET {col}={reset} WHERE exam_id=:e ORDER BY id LIMIT 1")
    monkeypatch.setattr(lms, "delete_exam_activity", lambda *args: {"status": "haswork"})
    assert client.delete(path, headers=gv).status_code == 409
    info = client.get(path, headers=gv).json()
    assert info["n_absent"] == 40 and info["delete_block_reason"] is None
    monkeypatch.setattr(lms, "delete_exam_activity", lambda *args: {"status": status})
    assert client.delete(path, headers=gv).status_code == 200
    assert client.get(path, headers=gv).status_code == 404
    assert not sql("SELECT id FROM exam_attempts WHERE exam_id=:e").first()


def test_graded_delete_confirmation(client, gv, gv_other, monkeypatch):
    eid = client.post("/api/exams", headers=gv, json={
        "exam_type": "online", "class_section_id": 1, "exam_title": "Grade test",
        "items": [{"question_id": 1, "points": 1}]}).json()["id"]
    path = f"/api/exams/{eid}"
    with engine.begin() as db:
        db.execute(text("""INSERT INTO exam_attempts (exam_id,student_id,source,status,total_score)
            SELECT :e,student_id,'manual','finished',1 FROM enrollments
            WHERE class_section_id=1 LIMIT 1"""), {"e": eid})

    def ws(exam, course, *, confirmed):
        assert confirmed and exam.id == eid and course == 50
        return {"status": status}

    monkeypatch.setattr(lms, "delete_exam_activity", ws)
    status = "mismatch"
    assert client.delete(path, headers=gv).status_code == 409
    assert client.delete(path + "?confirmed=true", headers=gv_other).status_code == 403
    assert client.delete(path + "?confirmed=true", headers=gv).status_code == 409
    assert client.get(path, headers=gv).json()["n_attempts"] == 1
    status = "deleted"
    assert client.delete(path + "?confirmed=true", headers=gv).status_code == 200
    assert client.get(path, headers=gv).status_code == 404
