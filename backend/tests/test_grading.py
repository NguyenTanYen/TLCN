import io

from openpyxl import Workbook, load_workbook
from sqlalchemy import text

import pytest

from app.database import SessionLocal, engine
from app.services import results


@pytest.fixture(scope="module", autouse=True)
def _cleanup():
    yield
    with engine.begin() as c:
        c.execute(text("DELETE a FROM exam_attempts a JOIN exams e ON e.id=a.exam_id WHERE e.exam_type='manual' AND e.class_section_id=1"))
        c.execute(text("DELETE FROM exams WHERE exam_type='manual' AND class_section_id=1"))
        c.execute(text("DELETE e FROM enrollments e JOIN students s ON s.id=e.student_id WHERE s.student_code='99999901'"))
    db = SessionLocal()
    results.recompute_class_section(db, 1)
    db.close()


def _q(sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).fetchall()


def test_online_makeup_survives_sync(client, gv, gv_other):
    from app.services import moodle, timing

    eid = _q("SELECT id FROM exams WHERE class_section_id=1 AND exam_type='online' AND moodle_quiz_id IS NOT NULL ORDER BY id LIMIT 1")[0][0]
    url = f"/api/exams/{eid}/grades"
    assert client.get(url + "?makeup=true", headers=gv_other).status_code == 403
    book = client.get(url + "?makeup=true", headers=gv).json()
    sid = next(s["student_id"] for s in book["students"] if s["status"] == "absent")
    present = next(s["student_id"] for s in book["students"] if s["status"] == "finished")
    marks = {str(i["question_id"]): i["points"] for i in book["items"]}

    def save(student, scores, makeup=True, headers=gv):
        return client.put(url, headers=headers, json={"rows": [
            {"student_id": student, "scores": scores, "is_makeup": makeup, "grading_note": "Thi bù"}
        ]})

    with SessionLocal() as db:
        before = timing.report(db, eid)
        try:
            assert save(sid, marks, headers=gv_other).status_code == 403
            assert save(present, marks).status_code == 422
            assert save(sid, marks, False).status_code == 422
            assert save(sid, {}).status_code == 422
            assert save(sid, {next(iter(marks)): 999}).status_code == 422
            assert save(sid, marks).status_code == 200
            assert moodle.sync_exam(db, eid)["status"] == "success"
            results.analyze_exam(db, eid)
            after = client.get(url + "?makeup=true", headers=gv).json()
            row = next(s for s in after["students"] if s["student_id"] == sid)
            assert row["scores"] == marks and row["grading_note"] == "Thi bù"
            assert row["status"] == "finished"
            if before["available"]:
                assert timing.report(db, eid)["summary"]["n_attempts"] == before["summary"]["n_attempts"]
            assert save(sid, {key: 0 for key in marks}).status_code == 200
        finally:
            db.execute(text("DELETE FROM exam_attempts WHERE exam_id=:e AND student_id=:s AND is_makeup=1"), {"e": eid, "s": sid})
            moodle.sync_exam(db, eid)
            results.analyze_exam(db, eid)


def test_makeup_updates_weighted_process_grade(client, gv, gv_other):
    def create(title, points, kind="process"):
        response = client.post("/api/class-sections/1/manual-exams", headers=gv, json={
            "exam_title": title, "assessment_type": kind, "max_score": 20,
            "items": [{"title": title, "points": points, "clos": [{"clo_id": 1}]}],
        })
        assert response.status_code == 201, response.text
        eid = response.json()["id"]
        book = client.get(f"/api/exams/{eid}/grades", headers=gv).json()
        return eid, str(book["items"][0]["question_id"]), book["students"][0]["student_id"]

    quiz, q1, sid = create("Kiểm tra quá trình", 20)
    talk, q2, _ = create("Thuyết trình quá trình", 10)
    final, q_final, _ = create("Thi cuối kỳ", 20, "final")
    endpoint = "/api/class-sections/1/process-grades"
    process_export = f"{endpoint}.xlsx"
    final_export = f"/api/class-sections/1/final-grades/{final}.xlsx"

    def grade(eid, **row):
        response = client.put(f"/api/exams/{eid}/grades", headers=gv, json={"rows": [{"student_id": sid, **row}]})
        assert response.status_code == 200, response.text
        return response.json()

    def weighted():
        return next(row for row in client.get(endpoint, headers=gv).json()["students"] if row["id"] == sid)

    def result():
        return next(row for row in client.get(f"/api/exams/{talk}/students", headers=gv).json() if row["student_id"] == sid)

    def exported(path):
        response = client.get(path, headers=gv)
        assert response.status_code == 200, response.text
        return load_workbook(io.BytesIO(response.content), data_only=True).active

    weights = [{"exam_id": quiz, "weight_pct": 60}, {"exam_id": talk, "weight_pct": 40}]
    assert client.put(endpoint, headers=gv_other, json={"weights": weights}).status_code == 403
    assert client.put(endpoint, headers=gv, json={"weights": weights[:1]}).status_code == 422
    assert client.put(endpoint, headers=gv, json={"weights": [{"exam_id": final, "weight_pct": 100}]}).status_code == 422
    try:
        assert client.put(endpoint, headers=gv, json={"weights": weights}).status_code == 200
        assert weighted()["process_score"] is None
        assert weighted()["provisional_score"] is None
        grade(quiz, scores={q1: 16})
        grade(talk, absent=True)
        assert weighted()["scores"][str(talk)]["status"] == "absent"
        assert weighted()["process_score"] is None
        assert weighted()["provisional_score"] == 8
        assert weighted()["graded_weight_pct"] == 60
        assert client.get(process_export, headers=gv_other).status_code == 403
        assert client.get(final_export, headers=gv_other).status_code == 403
        assert client.get(f"/api/class-sections/1/final-grades/{quiz}.xlsx", headers=gv).status_code == 404
        code = weighted()["student_code"]
        process_sheet = exported(process_export)
        process_row = next(row for row in process_sheet.values if row[0] == code)
        assert process_row[1:] == (8, "Vắng", None, 8, 60, "Vắng 1 bài")
        grade(final, scores={q_final: 17.5})
        final_sheet = exported(final_export)
        assert next(row for row in final_sheet.values if row[0] == code) == (code, 8.75, "Đã có điểm")
        assert not any("Thi cuối kỳ" in str(value) for row in process_sheet.values for value in row)
        assert client.get(endpoint, headers=gv).json()["minimum_components"] == 3
        assert grade(talk, scores={q2: 9}, is_makeup=True, grading_note=" Làm bù ngày 18/12 ")["analysis"]["n_students"] == 1
        row = result()
        assert row["is_makeup"] and row["status"] == "finished" and row["grading_note"] == "Làm bù ngày 18/12"
        assert weighted()["process_score"] == 8.4
        assert weighted()["provisional_score"] is None
        assert weighted()["graded_weight_pct"] == 100
        assert weighted()["scores"][str(talk)]["grading_note"] == "Làm bù ngày 18/12"
        process_sheet = exported(process_export)
        assert next(row for row in process_sheet.values if row[0] == code)[3:] == (8.4, None, 100, "Làm bù 1 bài")
        assert not any("Làm bù ngày 18/12" == value for row in process_sheet.values for value in row)
        grade(talk, scores={q2: 9.13})
        assert weighted()["process_score"] == 8.5
        grade(talk, scores={q2: 0})
        assert result()["grading_note"] == "Làm bù ngày 18/12"
        assert weighted()["process_score"] == 4.8
        grade(talk, scores={q2: 8}, grading_note=None)
        assert result()["is_makeup"] and result()["grading_note"] is None
        assert weighted()["process_score"] == 8
        response = client.put(f"/api/exams/{talk}/grades", headers=gv, json={"rows": [
            {"student_id": sid, "expected_status": "absent", "scores": {q2: 0}},
        ]})
        assert response.status_code == 422 and weighted()["process_score"] == 8
        grade(talk, absent=True)
        grade(talk, scores={q2: 0}, expected_status="absent", grading_note="Vắng không có lý do")
        assert not result()["is_makeup"] and weighted()["process_score"] == 4.8
    finally:
        client.put(endpoint, headers=gv, json={"weights": []})


def test_manual_exam_grid_excel_and_analysis(client, gv, gv_other):
    items = [{"title": "Câu 1 – Thiết kế lược đồ", "points": 4, "clos": [{"clo_id": 1, "weight": 1}]},
             {"title": "Câu 2 – Viết truy vấn", "points": 6, "clos": [{"clo_id": 2, "weight": 0.5}, {"clo_id": 3, "weight": 0.5}]}]
    body = {"exam_title": "Bài tập lớn (tự luận)", "assessment_type": "process", "max_score": 10, "items": items}
    assert client.post("/api/class-sections/1/manual-exams", headers=gv_other, json=body).status_code == 403
    bad = {**body, "items": [{**items[0], "clos": [{"clo_id": 1, "weight": 0.5}]}]}
    assert client.post("/api/class-sections/1/manual-exams", headers=gv, json=bad).status_code == 422
    r = client.post("/api/class-sections/1/manual-exams", headers=gv, json=body)
    assert r.status_code == 201, r.text
    eid = r.json()["id"]
    gb = client.get(f"/api/exams/{eid}/grades", headers=gv).json()
    assert len(gb["items"]) == 2 and gb["raw_max"] == 10 and len(gb["students"]) == 40
    q1, q2 = (str(i["question_id"]) for i in gb["items"])
    studs = gb["students"]
    assert not any(q["id"] == int(q1) for q in client.get("/api/questions?course_id=5", headers=gv).json())
    assert client.put(f"/api/exams/{eid}/grades", headers=gv, json={"rows": [{"student_id": studs[0]["student_id"], "scores": {q1: 5}}]}).status_code == 422
    rows = [{"student_id": s["student_id"], "absent": i == 0, "scores": {q1: (i % 5), q2: (i % 7)}} for i, s in enumerate(studs[:20])]
    r = client.put(f"/api/exams/{eid}/grades", headers=gv, json={"rows": rows})
    assert r.status_code == 200, r.text
    assert r.json()["saved"] == 19 and r.json()["absent"] == 1 and r.json()["analysis"]["n_students"] == 19
    e = client.get(f"/api/exams/{eid}", headers=gv).json()
    assert e["status"] == "Analyzed" and e["exam_type"] == "manual"
    st = {s["student_code"]: s for s in client.get(f"/api/exams/{eid}/students", headers=gv).json()}
    assert "clos" not in st[studs[1]["student_code"]]
    cs = client.get(f"/api/exams/{eid}/clo-summary", headers=gv).json()
    assert cs and all({"clo_code", "n_evaluated", "n_achieved"} <= set(x) for x in cs)
    ov = client.get(f"/api/exams/{eid}/overview", headers=gv).json()
    assert ov["reliability"] == "Cronbach alpha" and ov["n_students"] == 19 and ov["n_absent"] == 1
    items_st = client.get(f"/api/exams/{eid}/item-stats", headers=gv).json()
    assert all(0 <= float(x["p_value"]) <= 1 for x in items_st)
    x = client.get(f"/api/exams/{eid}/grades.xlsx", headers=gv)
    wb = load_workbook(io.BytesIO(x.content))
    ws = wb["NhapDiem"]
    assert ws["B3"].value == "MSSV" and ws.cell(6, 5).value == f"QB-{q1}"
    ws.cell(7 + 25, 5).value = 3.5; ws.cell(7 + 25, 6).value = "4,5"
    ws.cell(7 + 26, 4).value = "x"
    buf = io.BytesIO(); wb.save(buf)
    files = {"file": ("bd.xlsx", buf.getvalue(), "application/octet-stream")}
    pre = client.post(f"/api/exams/{eid}/grades/import?dry_run=true", headers=gv, files=files).json()
    assert pre["n_matched"] == 40 and not pre["missing_students"] and not pre["errors"]
    r = client.post(f"/api/exams/{eid}/grades/import?dry_run=false", headers=gv, files=files)
    assert r.status_code == 200, r.text
    gb = client.get(f"/api/exams/{eid}/grades", headers=gv).json()
    s26 = gb["students"][25]
    assert s26["status"] == "finished" and s26["total"] == 8.0 and gb["students"][26]["status"] == "absent"
    assert client.put(f"/api/exams/{eid}/manual-items", headers=gv, json={"items": items}).status_code == 409


def test_create_exam_from_any_excel(client, gv):
    codes = [r[0] for r in _q("""SELECT s.student_code FROM enrollments e JOIN students s ON s.id=e.student_id
                                 WHERE e.class_section_id=1 ORDER BY s.student_code LIMIT 6""")]
    wb = Workbook(); ws = wb.active
    ws.append(["DANH SÁCH ĐIỂM THỰC HÀNH"]); ws.append([])
    ws.append(["STT", "Mã SV", "Họ tên", "Bài 1 (5đ) [CLO3]", "Bài 2 (5đ) [CLO4]", "Tổng"])
    for i, c in enumerate(codes):
        ws.append([i + 1, c, f"SV {i}", i % 6, 5 - (i % 6), 5])
    ws.append([7, "99999901", "Sinh viên ngoài danh sách", 4, 4, 8])
    buf = io.BytesIO(); wb.save(buf)
    f = lambda: {"file": ("th.xlsx", buf.getvalue(), "application/octet-stream")}
    form = {"exam_title": "Thực hành tuần 1–5", "assessment_type": "process", "max_score": "10"}
    pre = client.post("/api/class-sections/1/manual-exams/import?dry_run=true", headers=gv, files=f(), data=form).json()
    assert [i["points"] for i in pre["items"]] == [5, 5] and not pre["problems"] and pre["n_rows"] == 7
    assert [m["student_code"] for m in pre["missing_students"]] == ["99999901"]
    r = client.post("/api/class-sections/1/manual-exams/import?dry_run=false&enroll_missing=true", headers=gv, files=f(), data=form)
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["saved"] == 7 and d["analysis"]["n_students"] == 7
    assert _q("SELECT COUNT(*) FROM enrollments e JOIN students s ON s.id=e.student_id WHERE s.student_code='99999901' AND e.class_section_id=1")[0][0] == 1
    wb2 = Workbook(); w2 = wb2.active
    w2.append(["MSSV", "Họ tên", "Điểm thuyết trình"]); w2.append(["", "Điểm tối đa", 10])
    for c in codes[:3]:
        w2.append([c, "x", 8])
    b2 = io.BytesIO(); wb2.save(b2)
    pre = client.post("/api/class-sections/1/manual-exams/import?dry_run=false", headers=gv,
                      files={"file": ("tt.xlsx", b2.getvalue(), "application/octet-stream")}, data=form).json()
    assert pre["dry_run"] and pre["problems"][0]["need_clos"] and pre["items"][0]["points"] == 10
    r = client.post("/api/class-sections/1/manual-exams/import?dry_run=false", headers=gv,
                    files={"file": ("tt.xlsx", b2.getvalue(), "application/octet-stream")},
                    data={**form, "clo_map": '{"%d": [1, 2]}' % pre["items"][0]["col"]})
    assert r.status_code == 200 and r.json()["saved"] == 3, r.text
    w = _q("SELECT m.weight FROM question_clo_mapping m JOIN exam_questions eq ON eq.question_id=m.question_id WHERE eq.exam_id=:e",
           e=r.json()["exam_id"])
    assert sorted(float(x[0]) for x in w) == [0.5, 0.5]


def test_combine_exams_and_evidence_flag(client, gv, gv_other):
    ex = client.get("/api/courses/5/analyzed-exams", headers=gv).json()
    ids = [e["id"] for e in ex if e["exam_type"] in ("paper", "online")]
    assert len(ids) == 2
    assert client.post("/api/combined-analysis", headers=gv_other, json={"exam_ids": ids}).status_code == 403
    m = client.post("/api/combined-analysis", headers=gv, json={"exam_ids": ids, "mode": "merge"}).json()
    cu = client.post("/api/combined-analysis", headers=gv, json={"exam_ids": ids, "mode": "cumulative"}).json()
    c1 = next(c for c in m["clos"] if c["clo_code"] == "CLO1")
    assert c1["n_evaluated"] <= 40 and next(c for c in cu["clos"] if c["clo_code"] == "CLO1")["n_evaluated"] == sum(b["n"] for b in c1["by_exam"])
    s = m["students"][0]
    rows = _q("""SELECT SUM(r.score_earned), SUM(r.score_max) FROM attempt_clo_results r JOIN exam_attempts a ON a.id=r.attempt_id
                 JOIN students s ON s.id=a.student_id JOIN clos c ON c.id=r.clo_id
                 WHERE s.student_code=:s AND c.clo_code='CLO1' AND a.exam_id IN (1, 2) AND a.status='finished'""", s=s["student_code"])
    assert abs(s["clos"]["CLO1"]["pct"] - round(100 * float(rows[0][0]) / float(rows[0][1]), 2)) < 0.01
    assert m["programs"] and all(p["plos"] for p in m["programs"])
    x = client.get(f"/api/combined-analysis.xlsx?ids={','.join(map(str, ids))}", headers=gv)
    assert x.status_code == 200 and load_workbook(io.BytesIO(x.content)).sheetnames == ["TongHop_CLO", "TungSinhVien"]
    before = {r[0]: r[1] for r in _q("SELECT clo_id, n_evaluated FROM clo_results WHERE class_section_id=1")}
    assert client.patch(f"/api/exams/{ids[0]}/evidence", headers=gv, json={"counts_for_clo": False}).status_code == 200
    after = {r[0]: r[1] for r in _q("SELECT clo_id, n_evaluated FROM clo_results WHERE class_section_id=1")}
    assert sum(after.values()) < sum(before.values())
    assert client.patch(f"/api/exams/{ids[0]}/evidence", headers=gv, json={"counts_for_clo": True}).status_code == 200
    assert {r[0]: r[1] for r in _q("SELECT clo_id, n_evaluated FROM clo_results WHERE class_section_id=1")} == before


def test_remedial_flow(client, gv, gv_other):
    ov = client.get("/api/class-sections/1/remedial", headers=gv).json()
    assert client.get("/api/class-sections/1/remedial", headers=gv_other).status_code == 403
    assert ov["students"] and ov["questions"]
    worst = ov["students"][0]
    assert worst["n_wrong"] == max(s["n_wrong"] for s in ov["students"]) and worst["n_wrong"] > 0
    d = client.get(f"/api/class-sections/1/remedial/students/{worst['student_id']}", headers=gv).json()
    assert len(d["wrong"]) == worst["n_wrong"]
    assert all(w["score_earned"] < w["points"] for w in d["wrong"])
    assert all(w["chosen_label"] != w["correct_label"] for w in d["wrong"] if w["question_type"] == "multichoice")
    q0 = ov["questions"][0]
    n = _q("""SELECT COUNT(*) FROM item_level_results r JOIN exam_attempts a ON a.id=r.attempt_id WHERE a.exam_id=:e
              AND r.question_id=:q AND a.status='finished' AND NOT r.is_correct""", e=q0["exam_id"], q=q0["question_id"])[0][0]
    assert q0["n_wrong"] == n
    two = [s["student_id"] for s in ov["students"][:2]]
    r = client.post("/api/class-sections/1/remedial-exams", headers=gv, json={"student_ids": two, "similar_per_question": 1, "seed": 3})
    assert r.status_code == 201, r.text
    res = r.json()
    e = client.get(f"/api/exams/{res['id']}", headers=gv).json()
    assert e["counts_for_clo"] is False and e["parent_exam_id"] and len(e["target_students"].split(",")) == 2
    assert len(e["questions"]) == res["n_questions"] and abs(sum(q["points"] for q in e["questions"]) - 10) < 0.01
    wrong_ids = {w["question_id"] for sid in two for w in client.get(f"/api/class-sections/1/remedial/students/{sid}", headers=gv).json()["wrong"]}
    assert {q["question_id"] for q in e["questions"]} >= set(list(wrong_ids)[:1])
    assert client.post("/api/class-sections/1/remedial-exams", headers=gv, json={"student_ids": [999999]}).status_code == 422
    assert client.delete(f"/api/exams/{res['id']}", headers=gv).status_code == 200
