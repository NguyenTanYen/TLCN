from datetime import datetime

import pytest
from sqlalchemy import text

from app.database import SessionLocal
from app.models import MaterialPage, MaterialPassage, Question, SectionMaterial
from app.services import lms
from app.services.rag import search, suggest
from app.services.rag.search import Index

EXAM = 2
PITR, INSTEAD_OF = 29, 14
URL = "http://moodle.test/pluginfile.php/1810/mod_resource/content/1/test_suggest.pdf"


def test_pages_of_groups_passages_by_page_keeping_best_rank():
    page = {1: "a", 2: "b", 3: "a", 4: "c"}
    assert suggest.pages_of([1, 2, 3, 4], page.get) == [("a", 1), ("b", 2), ("c", 4)]


def test_fuse_rrf_by_rank_with_weights():
    assert suggest.fuse([([1, 2, 3], 1.0), ([3, 9], 1.0)]) == [3, 1, 2, 9]
    assert suggest.fuse([([1, 2, 3], 1.0), ([9], 0.1)]) == [1, 2, 3, 9]
    assert suggest.fuse([([1, 2, 3], 1.0), ([3, 9], 0.1)])[0] == 3


def test_rank_uses_stem_and_correct_answer_wrong_option_off_by_default():
    ix = Index.build([(1, "Recovery model FULL cho phép phục hồi về một thời điểm (point-in-time)."),
                      (2, "Recovery model SIMPLE tự cắt nhật ký giao tác."),
                      (3, "Trigger INSTEAD OF thay thế thao tác INSERT.")])
    stem = "Để phục hồi CSDL về một thời điểm cụ thể, CSDL phải dùng recovery model:"
    assert suggest.rank_passages(ix, stem, ["FULL"])[0] == 1
    assert suggest.rank_passages(ix, stem, ["FULL"], "SIMPLE") == suggest.rank_passages(ix, stem, ["FULL"])


@pytest.fixture()
def material():
    db = SessionLocal()
    cs = db.execute(text("SELECT class_section_id FROM exams WHERE id = :e"), {"e": EXAM}).scalar()
    m = SectionMaterial(class_section_id=cs, source="moodle", title="Slide sao lưu và trigger", status="ready",
                        file_name="test_suggest.pdf", content_hash="5a" * 20, moodle_cmid=1810, moodle_file_url=URL,
                        indexed_at=datetime.now().replace(microsecond=0), n_pages=3)
    db.add(m)
    db.flush()
    for no, (title, body) in enumerate([
            ("Recovery model", "Recovery model FULL ghi đầy đủ nhật ký, cho phép phục hồi CSDL về một thời điểm cụ thể "
                               "(point-in-time recovery). SIMPLE và BULK_LOGGED không bảo đảm điều này."),
            ("Trigger INSTEAD OF", "Trigger INSTEAD OF thay thế thao tác INSERT/UPDATE/DELETE, thường dùng trên view."),
            ("Giới thiệu", "Nội dung học phần.")], 1):
        pg = MaterialPage(material_id=m.id, page_no=no, width=720, height=540)
        db.add(pg)
        db.flush()
        db.add(MaterialPassage(material_id=m.id, page_id=pg.id, seq=no, kind="text", title=title, breadcrumb=title,
                               body=body, bboxes=[[40, 80, 600, 200]]))
    db.commit()
    search.warm(db, cs)
    yield m.id, cs
    db.execute(text("DELETE FROM section_materials WHERE file_name = 'test_suggest.pdf'"))
    db.commit()
    db.close()


def _ours(pages, mid):
    return [p for p in pages if p.get("material_id") == mid or p.get("material") == "Slide sao lưu và trigger"]


def test_wrong_answers_get_material_pages_in_results_sent_to_moodle(material):
    mid, _ = material
    db = SessionLocal()
    try:
        wrong = {(a, q): no for a, q, no in lms.wrong_items(db, EXAM)}
        rows = lms.student_results(db, EXAM)
        attempts = {a for a, _ in wrong}
        no_pitr = {wrong[(a, q)] for a, q in wrong if q == PITR}
        assert len(no_pitr) == 1
        n_with, n_without = 0, 0
        ids = dict(db.execute(text("SELECT s.student_code, a.id FROM exam_attempts a JOIN students s "
                                   "ON s.id = a.student_id WHERE a.exam_id = :e"), {"e": EXAM}).fetchall())
        for r in rows:
            att = ids[r["student_code"]]
            mats = {m["question"]: m["pages"] for m in r["data"].get("materials", [])}
            if (att, PITR) in wrong:
                pages = _ours(mats[wrong[(att, PITR)]], mid)
                assert PITR in {m["question_id"] for m in r["data"]["materials"]}
                assert pages[0]["page"] == 1 and pages[0]["url"] == URL + "#page=1"
                assert pages[0]["heading"] == "Recovery model"
                n_with += 1
            elif att in attempts:
                assert next(iter(no_pitr)) not in mats
                n_without += 1
        assert n_with == 25 and n_without > 0
        done = [r for r in rows if r["status"] == "finished"]
        assert all(lms.public_data(r["data"]).get("clos") for r in done)
        assert all("clo" not in i for r in done for i in lms.public_data(r["data"]).get("items", []))
        assert any(lms.public_data(r["data"]).get("materials") for r in rows)
    finally:
        db.close()


def test_suggestion_failure_does_not_block_sending_results(material, monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("chỉ mục hỏng")
    monkeypatch.setattr(suggest, "for_questions", boom)
    db = SessionLocal()
    try:
        rows = lms.student_results(db, EXAM)
        assert rows and all(not r["data"].get("materials") for r in rows)
    finally:
        db.close()


def test_lecturer_previews_suggestions_per_question(client, gv, gv_other, material):
    mid, _ = material
    r = client.get(f"/api/exams/{EXAM}/material-suggestions", headers=gv)
    assert r.status_code == 200, r.text
    by_q = {x["question_id"]: x for x in r.json()}
    assert by_q[PITR]["n_wrong"] == 25 and by_q[INSTEAD_OF]["n_wrong"] == 22
    assert _ours(by_q[PITR]["pages"], mid)[0]["page_no"] == 1
    assert _ours(by_q[INSTEAD_OF]["pages"], mid)[0]["page_no"] == 2
    assert client.get(f"/api/exams/{EXAM}/material-suggestions", headers=gv_other).status_code == 403


def test_close_pages_drops_pages_far_below_the_closest():
    pages = [("a", 0.60), ("b", 0.70), ("c", 0.56), ("d", 0.40)]
    assert suggest.close_pages(pages, 0.15) == ["a", "b", "c"]
    assert suggest.close_pages(pages, None, 0.58) == ["a", "b"]
    assert suggest.close_pages([("x", 0.1)], 0.15) == ["x"]
    assert suggest.close_pages([], 0.15) == []


def test_weak_pages_are_trimmed_after_the_gate(material, monkeypatch):
    from app.services.rag import semantic
    _, cs = material
    db = SessionLocal()
    try:
        q = db.get(Question, PITR)
        monkeypatch.setattr(semantic, "scores", lambda query, embs: [0.8] * len(embs))
        full = suggest.for_question(db, cs, q)
        assert len(full) >= 2
        monkeypatch.setattr(semantic, "scores", lambda query, embs: [0.8] + [0.5] * (len(embs) - 1))
        trimmed = suggest.for_question(db, cs, q)
        assert [(p.material_id, p.page_no) for p in trimmed] == [(full[0].material_id, full[0].page_no)]
        monkeypatch.setattr(semantic, "scores", lambda query, embs: [0.4] * len(embs))
        assert suggest.for_question(db, cs, q) == []
    finally:
        db.close()


def test_gated_out_question_reports_the_closest_page_and_its_cosine(material, monkeypatch):
    from app.services.rag import semantic
    mid, cs = material
    db = SessionLocal()
    try:
        q = db.get(Question, PITR)
        monkeypatch.setattr(semantic, "scores", lambda query, embs: [0.8] * len(embs))
        pages, closest = suggest.scan(db, cs, q)
        assert pages and closest is None
        monkeypatch.setattr(semantic, "scores", lambda query, embs: [0.5] * len(embs))
        pages, closest = suggest.scan(db, cs, q)
        assert pages == []
        assert closest["cosine"] == 0.5 and closest["threshold"] == 0.55
        assert closest["page_no"] >= 1 and closest["material_id"]
        monkeypatch.setattr(semantic, "scores", lambda query, embs: None)
        assert suggest.scan(db, cs, q)[1] is None
    finally:
        db.close()


def test_material_suggestions_lists_the_closest_page_for_empty_questions(client, gv, material, monkeypatch):
    from app.services.rag import semantic
    monkeypatch.setattr(semantic, "scores", lambda query, embs: [0.5] * len(embs))
    r = client.get(f"/api/exams/{EXAM}/material-suggestions", headers=gv)
    assert r.status_code == 200, r.text
    by_q = {x["question_id"]: x for x in r.json()}
    assert by_q[PITR]["pages"] == [] and by_q[PITR]["closest"]["cosine"] == 0.5
    monkeypatch.setattr(semantic, "scores", lambda query, embs: [0.8] * len(embs))
    r = client.get(f"/api/exams/{EXAM}/material-suggestions", headers=gv)
    assert {x["question_id"]: x for x in r.json()}[PITR]["closest"] is None


def test_lexical_gate_without_embeddings():
    key = lambda i: ("m", i)
    pages = [(key(1), 1), (key(2), 2), (key(3), 3)]
    scored = [(1, 10.0, ["giao", "tac"]), (2, 7.0, ["giao", "tac"]), (3, 3.0, ["giao"])]
    assert [pid for _, pid in suggest.lexical_gate(scored, pages, key)] == [1, 2]
    assert suggest.lexical_gate([(1, 10.0, ["giao"])], pages, key) == []
    assert suggest.lexical_gate([], [], key) == []
    scored = [(1, 10.0, ["giao", "tac", "commit"]), (2, 9.0, ["giao", "tac", "log"])]
    assert [pid for _, pid in suggest.lexical_gate(scored, pages[:2], key, frozenset({"commit"}))] == [1]
    assert suggest.lexical_gate(scored, pages[:2], key, frozenset({"atomicity"})) == []


def test_gate_checks_the_pages_that_are_shown_not_deeper_candidates():
    pages = [(("m", 1), 1), (("m", 2), 2)]
    best = {("m", 1): 0.40, ("m", 2): 0.50, ("m", 9): 0.90}
    assert suggest.gate_pages(pages, best, 0.55, 0.15) == []
    best[("m", 2)] = 0.60
    assert suggest.gate_pages(pages, best, 0.55, 0.15) == [(("m", 2), 2)]
    best[("m", 1)] = 0.50
    assert suggest.gate_pages(pages, best, 0.55, 0.15) == pages
    assert suggest.gate_pages([], best, 0.55, 0.15) == []


def test_each_page_says_how_it_was_found_and_checked(material, monkeypatch):
    from app.services.rag import semantic
    mid, cs = material
    db = SessionLocal()
    try:
        q = db.get(Question, PITR)
        monkeypatch.setattr(semantic, "scores", lambda query, embs: [0.8] * len(embs))
        p = [x for x in suggest.for_question(db, cs, q) if x.material_id == mid][0]
        assert (p.page_no, p.found_by, p.gate, p.cosine, p.verdict) == (1, "bm25", "cosine", 0.8, None)
        monkeypatch.setattr(semantic, "scores", lambda query, embs: None)
        p = [x for x in suggest.for_question(db, cs, q) if x.material_id == mid][0]
        assert (p.gate, p.cosine) == ("lexical", None)
    finally:
        db.close()


def test_lecturer_labels_pages_and_rejected_pages_are_not_suggested(client, gv, gv_other, material):
    mid, cs = material
    url = f"/api/exams/{EXAM}/questions/{PITR}/page-review"

    def shown():
        rows = {x["question_id"]: x for x in client.get(f"/api/exams/{EXAM}/material-suggestions", headers=gv).json()}
        return rows[PITR]
    assert (1 in [p["page_no"] for p in _ours(shown()["pages"], mid)])
    assert client.put(url, json={"material_id": mid, "page_no": 3, "verdict": "ok"}, headers=gv).status_code == 409
    assert client.put(url, json={"material_id": mid, "page_no": 1, "verdict": "ok"}, headers=gv_other).status_code == 403
    r = client.put(url, json={"material_id": mid, "page_no": 1, "verdict": "ok"}, headers=gv)
    assert r.status_code == 200 and r.json() == {"verdict": "ok"}
    assert _ours(shown()["pages"], mid)[0]["verdict"] == "ok"
    s = client.get(f"/api/class-sections/{cs}/page-reviews", headers=gv).json()
    assert (s["n_reviewed"], s["n_ok"], s["precision"]) == (1, 1, 1.0)
    assert client.put(url, json={"material_id": mid, "page_no": 1, "verdict": "reject"}, headers=gv).json() == {"verdict": "reject"}
    row = shown()
    assert 1 not in [p["page_no"] for p in _ours(row["pages"], mid)]
    assert {"material_id": mid, "page_no": 1, "material_title": "Slide sao lưu và trigger"} in row["rejected_pages"]
    s = client.get(f"/api/class-sections/{cs}/page-reviews", headers=gv).json()
    assert (s["n_reviewed"], s["n_reject"], s["precision"]) == (1, 1, 0.0)
    db = SessionLocal()
    try:
        sent = lms.material_suggestions(db, EXAM, cs)
        assert all(not (p["material"] == "Slide sao lưu và trigger" and p["page"] == 1)
                   for items in sent.values() for i in items if i["question_id"] == PITR for p in i["pages"])
    finally:
        db.close()
    assert client.put(url, json={"material_id": mid, "page_no": 1, "verdict": None}, headers=gv).json() == {"verdict": None}
    assert 1 in [p["page_no"] for p in _ours(shown()["pages"], mid)] and not shown()["rejected_pages"]
    assert client.get(f"/api/class-sections/{cs}/page-reviews", headers=gv_other).status_code == 403


def test_rag_status_separates_retrieval_from_generation(client, gv):
    r = client.get("/api/rag/status", headers=gv)
    assert r.status_code == 200
    j = r.json()
    assert j["retrieval"]["bm25"] is True and "embedding_ready" in j["retrieval"]
    assert j["generation"] == {"model": None, "enabled": False, "available": False}


def test_evaluation_scores_each_pair_and_gates_on_the_shown_pages():
    import numpy as np
    from app.services.rag import evaluate
    docs = [evaluate.Doc("a.pdf", 1), evaluate.Doc("a.pdf", 2), evaluate.Doc("b.pdf", 1)]
    ix = Index.build([(0, "Khóa ngoại tham chiếu khóa chính của bảng khác."), (1, "Khóa ngoại và ràng buộc tham chiếu."),
                      (2, "Chỉ mục B-tree tìm kiếm nhanh.")])
    qs = [{"id": "1", "type": "lexical", "stem": "Khóa ngoại tham chiếu tới đâu?", "options": {"A": "khóa chính", "B": "chỉ mục"},
           "answer": "A", "relevant": {"a.pdf": [1]}}]
    r = evaluate.run_suggest(qs, docs, ix)
    assert r["n"] == 1 and r["hit@1"] == 1.0 and r["detail"][0]["pages"][0] == {"file": "a.pdf", "page": 1, "cos": None,
                                                                               "relevant": True}
    D = np.array([[1.0, 0.0], [0.3, 0.95], [0.0, 1.0]])
    Q = {"1": np.array([0.5, 0.0])}
    assert evaluate.run_suggest(qs, docs, ix, gate=(D, Q, 0.55, False))["hit@3"] == 0.0
    Q = {"1": np.array([0.6, 0.0])}
    out = evaluate.run_suggest(qs, docs, ix, gate=(D, Q, 0.55, False))
    assert out["hit@1"] == 1.0 and out["detail"][0]["pages"][0]["cos"] == 0.6


def _detail(qid, typ, flags_per_pair):
    return [{"id": qid, "type": typ, "wrong": w, "pages": [{"file": "a.pdf", "page": i, "cos": None, "relevant": f}
                                                         for i, f in enumerate(flags)]}
            for w, flags in zip("BCD", flags_per_pair)]


def test_validation_counts_questions_not_pairs_and_gives_intervals():
    from app.services.rag import validate as V
    detail = (_detail("1", "lexical", [[True, False]] * 3) + _detail("2", "lexical", [[False, True, False]] * 3)
              + _detail("3", "paraphrase", [[]] * 3) + _detail("9", "negative", [[False]] * 3))
    o = V.outcomes({"detail": detail})
    s = V.summary(o)
    assert (s["n"], s["n_negative"]) == (3, 1)
    assert s["hit@3"] == pytest.approx(2 / 3) and s["hit@1"] == pytest.approx(1 / 3)
    assert s["p@3"] == pytest.approx((0.5 + 1 / 3 + 0) / 3) and s["fpr_neg"] == 1.0
    ci = V.bootstrap(o, b=500)
    assert ci["hit@3"]["lo"] <= ci["hit@3"]["value"] <= ci["hit@3"]["hi"]
    assert ci["hit@3"] == V.bootstrap(o, b=500)["hit@3"]


def test_mcnemar_and_kappa():
    from app.services.rag import validate as V
    a = {str(i): {"negative": False, "hit@3": 1.0} for i in range(10)}
    b = {str(i): {"negative": False, "hit@3": 1.0 if i < 2 else 0.0} for i in range(10)}
    r = V.mcnemar(a, b)
    assert (r["only_a"], r["only_b"]) == (8, 0) and r["p"] == pytest.approx(2 / 256, abs=1e-4)
    assert V.mcnemar(a, a)["p"] == 1.0
    assert V.cohen_kappa([1, 1, 0, 0], [1, 1, 0, 0]) == 1.0
    assert V.cohen_kappa([1, 0, 1, 0], [1, 1, 0, 0]) == pytest.approx(0.0)


def test_cross_validation_picks_threshold_on_training_folds_only():
    from app.services.rag import validate as V
    qs = [{"id": str(i), "type": "lexical"} for i in range(10)] + [{"id": f"n{i}", "type": "negative"} for i in range(5)]

    def run(sub, tau):
        detail = []
        for q in sub:
            if q["type"] == "negative":
                detail += _detail(q["id"], "negative", [[False]] * 3 if tau < 0.6 else [[]] * 3)
            else:
                detail += _detail(q["id"], "lexical", [[True]] * 3 if tau <= 0.65 else [[]] * 3)
        return {"detail": detail}
    cv = V.cross_validate(run, qs, k=5)
    assert len(cv["taus"]) == 5 and all(0.6 <= t <= 0.65 for t in cv["taus"])
    assert cv["summary"]["hit@3"] == 1.0 and cv["summary"]["fpr_neg"] == 0.0
    assert sorted(cv["outcomes"]) == sorted(q["id"] for q in qs)


def test_evaluation_mirrors_production_dense_candidates_and_lexical_fallback():
    import numpy as np
    from app.services.rag import evaluate
    docs = [evaluate.Doc("a.pdf", 1), evaluate.Doc("a.pdf", 2), evaluate.Doc("b.pdf", 1)]
    ix = Index.build([(0, "Khóa ngoại tham chiếu khóa chính."), (1, "Ràng buộc toàn vẹn giữa hai quan hệ."),
                      (2, "Chỉ mục B-tree tìm kiếm nhanh.")])
    qs = [{"id": "1", "type": "paraphrase", "stem": "Khóa ngoại dùng để làm gì?", "options": {"A": "giữ toàn vẹn tham chiếu",
           "B": "tăng tốc"}, "answer": "A", "relevant": {"a.pdf": [2]}}]
    D = np.array([[0.2, 0.0], [0.9, 0.0], [0.0, 1.0]])
    Q = {"1": np.array([1.0, 0.0])}
    without = evaluate.run_suggest(qs, docs, ix, gate=(D, Q, 0.55, False), dense=False)
    with_dense = evaluate.run_suggest(qs, docs, ix, gate=(D, Q, 0.55, False))
    assert with_dense["hit@3"] == 1.0 and with_dense["hit@3"] >= without["hit@3"]
    plain_q = [dict(qs[0], id="2", stem="khoa ngoai dung de lam gi", options={"A": "rang buoc", "B": "x"})]
    Q["2"] = np.array([1.0, 0.0])
    r = evaluate.run_suggest(plain_q, docs, ix, gate=(D, Q, 0.55, False), lex_gate=True)
    assert all(p["cos"] is None for d in r["detail"] for p in d["pages"])


def test_diagnose_lists_candidates_and_agrees_with_what_is_shown(material, monkeypatch):
    from app.services.rag import semantic
    mid, cs = material
    monkeypatch.setattr(semantic, "scores", lambda query, embs: [0.8] * len(embs))
    db = SessionLocal()
    try:
        q = db.get(Question, PITR)
        d = suggest.diagnose(db, cs, q)
        shown = {(p.material_id, p.page_no) for p in suggest.scan(db, cs, q)[0]}
    finally:
        db.close()
    assert d["mode"] == "cosine" and d["correct"]
    first = d["pages"][0]
    assert first["rank"] == 1 and first["page_no"] == 1 and first["bm25"] > 0 and first["cosine"] == 0.8
    assert {(p["material_id"], p["page_no"]) for p in d["pages"] if p["shown"]} == shown == {(mid, 1), (mid, 2)}


def test_diagnose_marks_gated_out_pages(material, monkeypatch):
    from app.services.rag import semantic
    mid, cs = material
    monkeypatch.setattr(semantic, "scores", lambda query, embs: [0.5] * len(embs))
    db = SessionLocal()
    try:
        d = suggest.diagnose(db, cs, db.get(Question, PITR))
    finally:
        db.close()
    assert d["shown"] == [] and not any(p["shown"] for p in d["pages"]) and d["pages"][0]["cosine"] == 0.5


def test_rag_check_chunks_and_label_sheet_endpoints(client, gv, material, monkeypatch):
    from app.services.rag import semantic
    mid, cs = material
    monkeypatch.setattr(semantic, "scores", lambda query, embs: [0.8] * len(embs))
    r = client.get(f"/api/exams/{EXAM}/rag/check", headers=gv)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["settings"]["min_similarity"] == 0.55 and body["settings"]["pages"] == 3
    by_q = {x["question_id"]: x for x in body["questions"]}
    assert by_q[PITR]["pages"][0]["page_no"] == 1 and by_q[PITR]["question_no"] >= 1
    r = client.get(f"/api/class-sections/{cs}/rag/chunks", params={"material_id": mid, "limit": 2}, headers=gv)
    assert r.status_code == 200, r.text
    c = r.json()
    summary = next(m for m in c["materials"] if m["id"] == mid)
    assert summary["n_chunks"] == 3 and summary["n_pages"] == 3 and c["total"] == 3 and len(c["chunks"]) == 2
    assert c["chunks"][0]["page_no"] == 1 and "Recovery model" in c["chunks"][0]["body"]
    r = client.get(f"/api/exams/{EXAM}/rag/label-sheet", headers=gv)
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/csv")
    text_ = r.content.decode("utf-8-sig")
    header = text_.splitlines()[0].split(",")
    assert header[-3:] == ["nhan_1", "nhan_2", "chot"] and "cosine" not in text_.splitlines()[0] and "bm25" not in header
    assert str(PITR) in text_


def test_rag_endpoints_need_a_lecturer_or_admin(client, material):
    assert client.get(f"/api/exams/{EXAM}/rag/check").status_code in (401, 403)
    assert client.get(f"/api/exams/{EXAM}/rag/label-sheet").status_code in (401, 403)


def test_diagnose_keeps_pages_the_lecturer_rejected_but_suggestions_do_not(material, monkeypatch):
    from app.models import MaterialPageReview
    from app.services.rag import semantic
    mid, cs = material
    monkeypatch.setattr(semantic, "scores", lambda query, embs: [0.8] * len(embs))
    db = SessionLocal()
    rv = MaterialPageReview(class_section_id=cs, question_id=PITR, material_id=mid, page_no=1, verdict="reject")
    db.add(rv)
    db.commit()
    try:
        q = db.get(Question, PITR)
        raw = suggest.diagnose(db, cs, q)
        tuned = suggest.diagnose(db, cs, q, raw=False)
        real = {(p.material_id, p.page_no) for p in suggest.scan(db, cs, q)[0]}
    finally:
        db.delete(db.get(MaterialPageReview, rv.id))
        db.commit()
        db.close()
    first = next(p for p in raw["pages"] if p["page_no"] == 1 and p["material_id"] == mid)
    assert first["verdict"] == "reject" and first["shown"]
    assert not any(p["page_no"] == 1 and p["material_id"] == mid for p in tuned["pages"])
    assert (mid, 1) not in real


def test_label_sheet_has_page_links_and_pages_only_embedding_found(client, gv, material, monkeypatch):
    import csv
    import io
    from app.services.rag import semantic
    mid, cs = material
    monkeypatch.setattr(semantic, "scores", lambda query, embs: [0.8] * len(embs))
    db = SessionLocal()
    try:
        far = db.query(MaterialPassage).join(MaterialPage, MaterialPage.id == MaterialPassage.page_id).filter(
            MaterialPassage.material_id == mid, MaterialPage.page_no == 3).one().id
    finally:
        db.close()
    monkeypatch.setattr(semantic, "dense_top", lambda db, cs_id, q, k=30, margin=None, floor=None:
                        [] if margin is None else [(far, 0.2)])
    r = client.get(f"/api/exams/{EXAM}/rag/label-sheet", headers=gv)
    assert r.status_code == 200, r.text
    rows = list(csv.DictReader(io.StringIO(r.content.decode("utf-8-sig"))))
    mine = [x for x in rows if x["question_id"] == str(PITR) and x["material_id"] == str(mid)]
    by_page = {int(x["trang"]): x for x in mine}
    assert by_page[1]["lien_ket"] == URL + "#page=1" and "point-in-time" in by_page[1]["noi_dung_trich"]
    assert 3 in by_page and by_page[3]["lien_ket"] == URL + "#page=3"
    assert set(rows[0]) >= {"lien_ket", "nhan_1", "nhan_2", "chot"} and not {"bm25", "cosine"} & set(rows[0])
