def test_trac_nghiem_chon_hinh_thuc_sau_va_dung_lai_de(client, gv, gv_other):
    def path(exam_id, suffix=""):
        return f"/api/exams/{exam_id}{suffix}"

    original = client.get(path(2), headers=gv).json()
    items = [{"question_id": q["question_id"], "points": q["points"]} for q in original["questions"][:4]]
    common = {"exam_title": "Chọn hình thức sau", "exam_type": "unassigned", "items": items}
    section = original["class_section_id"]
    created = client.post("/api/exams", headers=gv, json={**common, "class_section_id": section})
    assert created.status_code == 201, created.text
    draft = created.json()
    assert draft["exam_type"] == "unassigned" and draft["status"] == "Draft"
    assert client.get(path(draft["id"], "/print.pdf"), headers=gv).status_code == 200
    assert client.post(path(draft["id"], "/sync"), headers=gv).status_code == 422
    pick = path(draft["id"], "/format")
    assert client.patch(pick, headers=gv_other, json={"exam_type": "paper"}).status_code == 403
    assert client.patch(pick, headers=gv, json={"exam_type": "paper"}).status_code == 200
    assert client.patch(pick, headers=gv, json={"exam_type": "online"}).status_code == 409
    assert client.post(path(draft["id"], "/paper/versions"), headers=gv, json={"n_versions": 2}).status_code == 200

    copied = path(original["id"], "/copy")
    body = {"class_section_ids": [section], "exam_type": "paper", "create_moodle": False}
    res = client.post(copied, headers=gv, json=body)
    assert res.status_code == 200, res.text
    paper_id = res.json()["copies"][0]["exam_id"]
    assert paper_id != original["id"]
    paper = client.get(path(paper_id), headers=gv).json()
    assert paper["exam_type"] == "paper" and paper["class_section_id"] == section
    assert paper["n_attempts"] == 0 and not paper["moodle_quiz_id"] and not paper["counts_for_clo"]
    assert paper["questions"] == original["questions"]
    replay = client.post(copied, headers=gv, json=body).json()["copies"][0]
    assert replay["skipped"] and replay["exam_id"] == paper_id
    current = client.get(path(original["id"]), headers=gv).json()
    for key in ("exam_type", "moodle_quiz_id", "n_attempts", "status", "counts_for_clo"):
        assert current[key] == original[key]

    template = client.post("/api/exams", headers=gv, json={**common, "course_id": original["course_id"]}).json()
    copied = path(template["id"], "/copy")
    assert client.post(copied, headers=gv, json={"class_section_ids": [section]}).status_code == 422
    first = client.post(copied, headers=gv, json={**body, "exam_type": "online"})
    second = client.post(copied, headers=gv, json=body)
    assert first.status_code == second.status_code == 200
    assert first.json()["copies"][0]["exam_id"] != second.json()["copies"][0]["exam_id"]
    versions = client.get(path(template["id"]), headers=gv).json()["deployments"]
    assert {v["exam_type"] for v in versions} == {"online", "paper"}
