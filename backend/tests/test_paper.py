import io
import random
import zipfile

import fitz
import numpy as np
import cv2
from sqlalchemy import text

from app.database import engine
from app.services import paper as P


def _q(sql, **p):
    with engine.connect() as c:
        return c.execute(text(sql), p).fetchall()


def test_system_paper_exam_end_to_end(client, gv, gv_other):
    qs = [q for q in client.get("/api/questions?course_id=5", headers=gv).json() if q["tagged"] is not False][:12]
    r = client.post("/api/exams", headers=gv, json={"class_section_id": 1, "exam_title": "Kiểm tra giấy chấm trên hệ thống", "exam_type": "paper",
                                                    "assessment_type": "process", "max_score": 10,
                                                    "items": [{"question_id": q["id"], "points": 1} for q in qs]})
    assert r.status_code == 201, r.text
    eid = r.json()["id"]
    assert client.get(f"/api/exams/{eid}/paper", headers=gv).json()["mode"] is None
    assert client.post(f"/api/exams/{eid}/paper/versions", headers=gv_other, json={"n_versions": 2}).status_code == 403
    r = client.post(f"/api/exams/{eid}/paper/versions", headers=gv, json={"n_versions": 3, "seed": 5})
    assert r.status_code == 200, r.text
    st = client.get(f"/api/exams/{eid}/paper", headers=gv).json()
    assert st["mode"] == "system" and [v["version_code"] for v in st["versions"]] == ["01", "02", "03"]
    v1, v2 = st["versions"][0], st["versions"][1]
    assert {q["question_id"] for q in v1["questions"]} == {q["question_id"] for q in v2["questions"]}
    assert all(q["answer"] and [o["label"] for o in q["options"]] == list("ABCDEF"[:len(q["options"])]) for q in v2["questions"])
    assert client.post(f"/api/exams/{eid}/moodle/create-offlinequiz", headers=gv, json={"moodle_course_id": 1}).status_code == 409
    assert client.put(f"/api/exams/{eid}/paper/settings", headers=gv, json={"paper": {"columns": 2, "font_size": 11, "duration": "30 phút"},
                                                                          "sheet": {"student_digits": 8, "essay_lines": 0}}).status_code == 200
    pdf = client.get(f"/api/exams/{eid}/paper/exam.pdf", headers=gv)
    assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF"
    doc = fitz.open(stream=pdf.content, filetype="pdf")
    txt = "".join(p.get_text() for p in doc)
    assert all(f"MÃ ĐỀ: {c}" in txt for c in ("01", "02", "03")) and "Câu 12." in txt
    one = fitz.open(stream=client.get(f"/api/exams/{eid}/paper/exam.pdf?version=02&columns=1", headers=gv).content, filetype="pdf")
    assert "MÃ ĐỀ: 02" in one[0].get_text() and "MÃ ĐỀ: 01" not in "".join(p.get_text() for p in one)
    docx = client.get(f"/api/exams/{eid}/paper/exam.docx?version=01", headers=gv)
    assert docx.status_code == 200 and docx.content[:2] == b"PK"
    png = client.get(f"/api/exams/{eid}/paper/answer-sheet.png?student_digits=9", headers=gv)
    assert png.status_code == 200 and png.content[:4] == b"\x89PNG"
    key = fitz.open(stream=client.get(f"/api/exams/{eid}/paper/answer-key.pdf", headers=gv).content, filetype="pdf")[0].get_text()
    assert f"1.{v2['questions'][0]['answer']}" in key
    z = zipfile.ZipFile(io.BytesIO(client.get(f"/api/exams/{eid}/paper/package.zip", headers=gv).content))
    assert {"phieu_tra_loi.pdf", "dap_an.pdf", "de_ma_01.pdf", "de_ma_03.docx"} <= set(z.namelist())
    assert client.get(f"/api/exams/{eid}/paper", headers=gv).json()["sheet_printed"]
    r = client.post(f"/api/exams/{eid}/paper/versions", headers=gv, json={"n_versions": 3, "shuffle_options": False})
    assert r.status_code == 200, r.text
    st = client.get(f"/api/exams/{eid}/paper", headers=gv).json()
    assert not st["sheet_printed"] and not st["versions_locked"]
    assert st["paper"]["duration"] == "30 phút"
    assert st["version_settings"] == {"n_versions": 3, "shuffle_questions": True, "shuffle_options": False}
    assert st["versions"][0]["questions"] == v1["questions"]
    assert st["versions"][1]["questions"] != v2["questions"]

    studs = [r[0] for r in _q("""SELECT s.student_code FROM enrollments e JOIN students s ON s.id=e.student_id
                                 WHERE e.class_section_id=1 ORDER BY s.student_code LIMIT 6""")]
    rng = random.Random(2)
    fills, truth = [], {}
    for i, code in enumerate(studs):
        v = st["versions"][i % 3]
        ans = {q["position"]: (q["answer"] if rng.random() < 0.7 else rng.choice([o["label"] for o in q["options"]])) for q in v["questions"]}
        ans[1] = ""
        fills.append({"student": code, "version": v["version_code"], "answers": ans})
        truth[code] = sum(1 for q in v["questions"] if ans[q["position"]] == q["answer"])
    from app.database import SessionLocal
    from app.models import Exam
    db = SessionLocal()
    o = P.sheet_options_for(db, db.get(Exam, eid), student_digits=8, essay_lines=0)
    db.close()
    filled = fitz.open(stream=P.sheet_pdf(o, prefills=fills), filetype="pdf")
    files = []
    for k, page in enumerate(filled):
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), colorspace=fitz.csGRAY)
        img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width).copy()
        if k % 2:
            h, w = img.shape
            M = cv2.getRotationMatrix2D((w / 2, h / 2), 5, 0.9)
            img = cv2.warpAffine(img, M, (w, h), borderValue=120)
        files.append(("files", (f"phieu_{k}.jpg", cv2.imencode(".jpg", img)[1].tobytes(), "image/jpeg")))
    sc = client.post(f"/api/exams/{eid}/scan", headers=gv, files=files)
    assert sc.status_code == 200, sc.text
    sheets = sc.json()["sheets"]
    assert len(sheets) == 6 and all("error" not in s for s in sheets)
    assert [s["student_code"] for s in sheets] == studs
    assert all(s["score"] == truth[s["student_code"]] for s in sheets)
    s0 = sheets[0]
    v0 = next(v for v in st["versions"] if v["version_code"] == s0["version_code"])
    s0["answers"]["1"] = v0["questions"][0]["answer"]
    r = client.post(f"/api/exams/{eid}/scan/commit", headers=gv, json={"sheets": [{k: s[k] for k in ("student_code", "version_code", "answers", "source_name")}
                                                                                  for s in sheets]})
    assert r.status_code == 200, r.text
    roster = _q("SELECT COUNT(*) FROM enrollments WHERE class_section_id=1")[0][0]
    assert r.json()["saved"] == 6 and r.json()["absent"] == roster - 6 and r.json()["analysis"]["n_students"] == 6
    tot = dict(_q("""SELECT s.student_code, a.total_score FROM exam_attempts a JOIN students s ON s.id=a.student_id
                     WHERE a.exam_id=:e AND a.status='finished'""", e=eid))
    assert float(tot[studs[0]]) == truth[studs[0]] + 1 and all(float(tot[c]) == truth[c] for c in studs[1:])
    assert client.get(f"/api/exams/{eid}", headers=gv).json()["status"] == "Analyzed"
    assert client.get(f"/api/exams/{eid}/paper", headers=gv).json()["versions_locked"]
    assert client.post(f"/api/exams/{eid}/paper/versions", headers=gv, json={"n_versions": 2}).status_code == 409
    assert client.delete(f"/api/exams/{eid}/paper/versions", headers=gv).status_code == 409
    with engine.begin() as c:
        c.execute(text("DELETE FROM exam_attempts WHERE exam_id=:e"), {"e": eid})
        c.execute(text("DELETE FROM exams WHERE id=:e"), {"e": eid})
    from app.services import results
    db = SessionLocal(); results.recompute_class_section(db, 1); db.close()


def test_omr_crossed_out_and_scribbles():
    from app.services import omr
    o = P.SheetOptions(n_questions=10, student_digits=8, version_codes=["01", "02"])
    L = P.sheet_layout(o)
    page = fitz.open(stream=P.sheet_pdf(o, prefills=[{"student": "22130007", "version": "02", "answers": {}}]), filetype="pdf")[0]
    pix = page.get_pixmap(matrix=fitz.Matrix(150 / 72, 150 / 72), colorspace=fitz.csGRAY)
    g = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width).copy()
    s = 150 / 25.4
    pos = {(b["q"], b["label"]): (int(b["x"] * s), int(b["y"] * s)) for b in L["answers"]}
    r = int(L["r"] * s)
    fill = lambda q, l: cv2.circle(g, pos[(q, l)], int(r * .9), 40, -1)
    for q, l in [(1, "A"), (2, "B"), (3, "C"), (4, "D"), (5, "A"), (5, "C")]:
        fill(q, l)
    x, y = pos[(1, "C")]
    cv2.line(g, (x - r, y - r), (x + r, y + r), 30, 2); cv2.line(g, (x - r, y + r), (x + r, y - r), 30, 2)
    for (fx, fy) in P.fid_centers():
        cx, cy = int(fx * s), int(fy * s)
        cv2.line(g, (cx - 60, cy - 25), (cx + 60, cy + 30), 20, 3)
    res = omr.read_sheet(g, o)
    assert res["student_code"] == "22130007" and res["version_code"] == "02"
    assert [res["answers"][q] for q in range(1, 7)] == ["A", "B", "C", "D", "AC", ""]
    assert any(i.startswith("Câu 5:") for i in res["issues"]) and not any(i.startswith("Câu 1:") for i in res["issues"])


def test_doc_anh_chup_that_phieu_ban_cu():
    import os
    import cv2
    from app.services import omr, paper as pp
    g = cv2.imread(os.path.join(os.path.dirname(__file__), "data", "anh_phieu_cu_chup_that.jpg"), cv2.IMREAD_GRAYSCALE)
    o = pp.SheetOptions(n_questions=10, student_digits=8, version_digits=2, version_codes=["01", "02"])
    r = omr.read_sheet(g, o)
    assert r["student_code"] == "23110369" and r["version_code"] == "01"
    assert "".join(r["answers"][q] for q in range(1, 11)) == "ABACDACACD"


def test_quet_la_cham_luon_phieu_sai_cho_gv_xu_ly(client, gv, gv_other):
    from app.database import SessionLocal
    from app.models import Exam
    qs = [q for q in client.get("/api/questions?course_id=5", headers=gv).json() if q["tagged"] is not False][:6]
    eid = client.post("/api/exams", headers=gv, json={"class_section_id": 1, "exam_title": "Quét là chấm", "exam_type": "paper", "assessment_type": "process",
                                                      "max_score": 10, "items": [{"question_id": q["id"], "points": 1} for q in qs]}).json()["id"]
    assert client.post(f"/api/exams/{eid}/paper/versions", headers=gv, json={"n_versions": 2, "seed": 3}).status_code == 200
    st = client.get(f"/api/exams/{eid}/paper", headers=gv).json()
    studs = [r[0] for r in _q("""SELECT s.student_code FROM enrollments e JOIN students s ON s.id=e.student_id
                                 WHERE e.class_section_id=1 ORDER BY s.student_code LIMIT 4""")]
    v = st["versions"][0]
    right = {q["position"]: q["answer"] for q in v["questions"]}
    fills = [{"student": studs[0], "version": "01", "answers": right},
             {"student": studs[1], "version": "01", "answers": {**right, 1: ""}},
             {"student": "99999999", "version": "01", "answers": right},
             {"student": studs[2][:-1], "version": "01", "answers": right}]
    db = SessionLocal()
    o = P.sheet_options_for(db, db.get(Exam, eid), student_digits=8, essay_lines=0)
    db.close()
    filled = fitz.open(stream=P.sheet_pdf(o, prefills=fills), filetype="pdf")
    files = []
    for k, page in enumerate(filled):
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), colorspace=fitz.csGRAY)
        img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width).copy()
        files.append(("files", (f"p{k}.jpg", cv2.imencode(".jpg", img)[1].tobytes(), "image/jpeg")))
    assert client.post(f"/api/exams/{eid}/scan/save", headers=gv_other, files=files).status_code == 403
    sheet_jpg = files[0][1][1]
    assert client.post(f"/api/exams/{eid}/scan/probe", headers=gv_other, files={"file": ("p.jpg", sheet_jpg, "image/jpeg")}).status_code == 403
    found = client.post(f"/api/exams/{eid}/scan/probe", headers=gv, files={"file": ("p.jpg", sheet_jpg, "image/jpeg")})
    assert found.status_code == 200 and found.json()["found"] is True
    blank_jpg = cv2.imencode(".jpg", np.full((600, 450), 255, np.uint8))[1].tobytes()
    assert client.post(f"/api/exams/{eid}/scan/probe", headers=gv, files={"file": ("b.jpg", blank_jpg, "image/jpeg")}).json()["found"] is False
    r = client.post(f"/api/exams/{eid}/scan/save", headers=gv, files=files)
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["saved"] == 2 and d["review"] == 2 and d["errors"] == 0
    tot = dict(_q("""SELECT s.student_code, a.total_score FROM exam_attempts a JOIN students s ON s.id=a.student_id
                     WHERE a.exam_id=:e AND a.status='finished'""", e=eid))
    assert float(tot[studs[0]]) == 6 and float(tot[studs[1]]) == 5 and len(tot) == 2
    lst = client.get(f"/api/exams/{eid}/scan/sheets", headers=gv).json()
    assert lst["n_saved"] == 2 and lst["n_review"] == 2 and lst["sheets"][0]["status"] == "review" and len(lst["roster"]) >= 4
    base = f"/api/exams/{eid}"
    for path in ("/scan/finish", "/analyze"):
        assert client.post(base + path, headers=gv).status_code == 409
    assert client.patch(base + "/publish", headers=gv, json={"publish": True}).status_code == 409
    assert client.get(f"/api/reports/exams/{eid}/bm6c.xlsx", headers=gv).status_code == 409
    assert not _q("SELECT id FROM exam_attempts WHERE exam_id=:e AND status='absent'", e=eid)
    bad_out = next(s for s in lst["sheets"] if s["student_code"] == "99999999")
    short = next(s for s in lst["sheets"] if s["status"] == "review" and s["student_code"] != "99999999")
    assert any("không có trong danh sách lớp" in t or "chưa đủ" in t for t in bad_out["issues"])
    assert studs[2] in [x["student_code"] for x in short["suggest"]]
    detail = client.get(f"/api/exams/{eid}/scan/sheets/{short['id']}", headers=gv).json()
    assert detail["image"].startswith("data:image/jpeg") and len(detail["answers"]) == 6
    assert client.patch(f"/api/exams/{eid}/scan/sheets/{short['id']}", headers=gv, json={"student_code": "12345678"}).json()["status"] == "review"
    fx = client.patch(f"/api/exams/{eid}/scan/sheets/{short['id']}", headers=gv, json={"student_code": studs[2]}).json()
    assert fx["status"] == "saved" and not fx["issues"]
    assert client.delete(f"/api/exams/{eid}/scan/sheets/{bad_out['id']}", headers=gv).json() == {"deleted": bad_out["id"]}
    ok0 = next(s for s in lst["sheets"] if s["student_code"] == studs[1])
    assert client.patch(f"/api/exams/{eid}/scan/sheets/{ok0['id']}", headers=gv, json={"answers": {**{str(k): a for k, a in right.items()}}}).json()["status"] == "saved"
    tot = dict(_q("""SELECT s.student_code, a.total_score FROM exam_attempts a JOIN students s ON s.id=a.student_id
                     WHERE a.exam_id=:e AND a.status='finished'""", e=eid))
    assert float(tot[studs[1]]) == 6 and studs[2] in tot and len(tot) == 3
    again = client.post(f"/api/exams/{eid}/scan/save", headers=gv, files=files[:1]).json()
    assert again["saved"] == 1
    assert client.get(f"/api/exams/{eid}/scan/sheets", headers=gv).json()["n_saved"] == 3
    fin = client.post(f"/api/exams/{eid}/scan/finish", headers=gv, json={}).json()
    assert fin["saved"] == 3 and fin["review"] == 0 and fin["absent"] > 0 and fin["analysis"]["n_students"] == 3
    assert client.get(f"/api/exams/{eid}", headers=gv).json()["status"] == "Analyzed"
    assert client.post(f"/api/exams/{eid}/scan/save", headers=gv, files=files[:1]).json()["saved"] == 1
    assert client.get(f"/api/exams/{eid}", headers=gv).json()["status"] == "Analyzed"
    last = client.get(f"/api/exams/{eid}/scan/sheets", headers=gv).json()["sheets"]
    drop = next(s for s in last if s["status"] == "saved")
    assert client.delete(f"/api/exams/{eid}/scan/sheets/{drop['id']}", headers=gv).status_code == 200
    assert client.get(f"/api/exams/{eid}", headers=gv).json()["status"] == "Analyzed"
    with engine.begin() as c:
        c.execute(text("DELETE FROM exam_attempts WHERE exam_id=:e"), {"e": eid})
        c.execute(text("DELETE FROM exams WHERE id=:e"), {"e": eid})
    from app.services import results
    db = SessionLocal(); results.recompute_class_section(db, 1); db.close()


def test_demo_bai_giay_cham_tren_he_thong_va_sinh_vien_xem_lai(client, gv):
    from app import cli
    from app.database import SessionLocal
    from app.services import lms, results

    base = {r[0]: float(r[1]) for r in _q("""SELECT s.student_code, a.total_score FROM exam_attempts a JOIN students s ON s.id=a.student_id
                                              WHERE a.exam_id=1 AND a.status='finished'""")}
    qids = [r[0] for r in _q("SELECT question_id FROM exam_questions WHERE exam_id=1 ORDER BY order_index")]
    r = client.post("/api/exams", headers=gv, json={"class_section_id": 1, "exam_title": "Bài giấy chấm trên hệ thống (demo)", "exam_type": "paper",
                                                    "assessment_type": "process", "max_score": 10,
                                                    "items": [{"question_id": q, "points": 1} for q in qids]})
    assert r.status_code == 201, r.text
    eid = r.json()["id"]
    rep = cli.cham_bai_giay_tren_he_thong(eid)
    assert rep["ma_de"] == ["01", "02"] and rep["phieu_quet"] == 39 and rep["phieu_da_cham"] == 39 and rep["sv_vang"] == 2
    assert rep["lech_phuong_an_so_voi_phieu_to"] == 0 and rep["phan_tich"]["n_students"] == 38
    got = {r[0]: float(r[1]) for r in _q("""SELECT s.student_code, a.total_score FROM exam_attempts a JOIN students s ON s.id=a.student_id
                                             WHERE a.exam_id=:e AND a.status='finished'""", e=eid)}
    assert got == base
    sheets = client.get(f"/api/exams/{eid}/scan/sheets", headers=gv).json()
    assert sheets["n_saved"] == 38 and sheets["n_review"] == 0
    assert {s["version_code"] for s in sheets["sheets"]} == {"01", "02"}
    assert _q("SELECT COUNT(*) FROM scan_sheets WHERE exam_id=:e AND status='superseded'", e=eid)[0][0] == 1
    db = SessionLocal()
    rows = {x["student_code"]: x for x in lms.student_results(db, eid)}
    one = lms.student_results(db, eid, "22130002")
    light = lms.student_results(db, eid, with_scans=False)
    db.close()
    assert len(one) == 1 and one[0] == rows["22130002"] and lms.student_results(SessionLocal(), eid, "00000000") == []
    assert all("scan" not in r["data"] for r in light) and all("review" in r["data"] for r in light if r["status"] == "finished")
    a, b = rows["22130002"]["data"], rows["22130001"]["data"]
    assert (b["version"], a["version"]) == ("01", "02")
    assert len(a["review"]) == 10 and a["scan"].startswith("data:image/jpeg")
    wrong = [q["no"] for q in a["review"] if q["result"] == "wrong"]
    assert wrong == a["wrong"] and wrong
    for q in a["review"]:
        assert q["correct"] and len(q["options"]) >= 2 and (q["result"] == "correct") == (q["chosen"] == q["correct"])
        assert (q["result"] == "blank") == (q["chosen"] is None)
    assert [q["no"] for q in a["review"]] == [x["no"] for x in a["answers"]]
    assert [q["text"] for q in a["review"]] != [q["text"] for q in b["review"]]
    assert rows["22130006"]["status"] == "absent" and not rows["22130006"]["data"]
    v = lms.student_view(a, "score")
    assert set(v) == {"clos", "class_mean", "scan", "version", "review_mode"} and v["review_mode"] == "score"
    assert v["clos"] == a["clos"] and v["scan"] == a["scan"] and v["version"] == a["version"]
    for k in ("review", "wrong", "answers", "chapters", "counts", "materials", "items", "summary", "study_plan"):
        assert k not in v
    m = lms.student_view(a, "result")
    assert m["review_mode"] == "result" and m["wrong"] == a["wrong"] and m["answers"] == a["answers"]
    assert all(q["correct"] is None and q["chosen"] == o["chosen"] for q, o in zip(m["review"], a["review"]))
    assert all("explanation" not in x for x in m.get("materials", []))
    assert "review_mode" not in lms.student_view(a, "full") and "review_mode" not in lms.student_view(a, None)
    assert all(q["correct"] for q in a["review"])
    sid = {r["student_code"]: r["student_id"] for r in sheets["roster"]}
    prof = client.get(f"/api/class-sections/1/students/{sid['22130002']}/profile", headers=gv).json()
    ex = next(x for x in prof["exams"] if x["id"] == eid)
    assert ex["version"] == "02" and ex["scan"].startswith("data:image/jpeg")
    assert [(x["order_index"], x["chosen"], x["correct"]) for x in ex["answers"]] == [(q["no"], q["chosen"], q["correct"]) for q in a["review"]]
    with engine.begin() as c:
        c.execute(text("DELETE FROM exam_attempts WHERE exam_id=:e"), {"e": eid})
        c.execute(text("DELETE FROM exams WHERE id=:e"), {"e": eid})
    db = SessionLocal(); results.recompute_class_section(db, 1); db.close()
def test_print_original_template_before_assigning_a_class(client, gv, gv_other):
    source = client.get("/api/exams/2", headers=gv).json()
    res = client.post("/api/exams", headers=gv, json={
        "course_id": source["course_id"], "exam_title": "Đề in trước khi giao lớp", "exam_type": "paper",
        "duration_minutes": 35, "items": [{"question_id": q["question_id"], "points": 1} for q in source["questions"][:2]],
    })
    assert res.status_code in (200, 201), res.text
    path = f"/api/exams/{res.json()['id']}/print.pdf"
    assert client.get(path, headers=gv_other).status_code == 403
    pdf = client.get(path, headers=gv)
    assert pdf.status_code == 200 and pdf.headers["content-type"] == "application/pdf"
    with fitz.open(stream=pdf.content, filetype="pdf") as doc:
        page = doc[0].get_text()
        assert source["course_code"] in page and "35 phút" in page
        assert "Câu 1" in page and "A." in page and "MÃ ĐỀ:" not in page
