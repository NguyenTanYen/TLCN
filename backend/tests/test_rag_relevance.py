import pytest
from sqlalchemy import text

from app.database import SessionLocal
from app.models import MaterialPage, MaterialPassage, SectionMaterial
from app.services.rag import relevance

COURSE = 5


@pytest.fixture(autouse=True)
def _small_bank(monkeypatch):
    monkeypatch.setattr(relevance, "MIN_DOCS", 15)


@pytest.fixture()
def db():
    s = SessionLocal()
    yield s
    s.close()


@pytest.fixture()
def cs(db):
    return db.execute(text("SELECT id FROM class_sections WHERE course_id = :c ORDER BY id LIMIT 1"), {"c": COURSE}).scalar()


def test_level_thresholds():
    assert relevance.level(None) is None
    assert relevance.level(0.78) == "ok"
    assert relevance.level(0.4) == "low"
    assert relevance.level(0.25) == "off"


def test_syllabus_requires_a_whole_phrase_or_acronym_for_data_warehouse():
    code = "DAWH430784"
    assert relevance.syllabus_hit(code, ["Phân tích MÔ HÌNH\nĐA CHIỀU"])
    assert relevance.syllabus_hit(code, ["Run an ETL-based job"])
    assert not relevance.syllabus_hit(code, ["Footnote about retention and a star-shaped logo"])
    assert not relevance.syllabus_hit(code, ["Athletic assessment and data analysis"])
    assert relevance.syllabus_hit("OTHER", ["General assessment"]) is None
    assert relevance._level(0.9, False) == "off"
    assert relevance._level(0.9, None) == "ok"


def test_generic_english_words_are_not_course_specific_terms():
    for t in ("where", "while", "system", "allow", "error_message"):
        assert not relevance.specific(t)
    for t in ("deadlock", "clustered", "recovery_model", "execution_plan"):
        assert relevance.specific(t)


def test_share_counts_pages_with_enough_distinct_terms():
    terms = frozenset({"commit", "rollback", "deadlock", "trigger", "index"})
    pages = [{"commit", "rollback", "deadlock", "trigger"}, {"commit", "rollback"}, {"dimension", "fact"}, set()]
    assert relevance.share_of(pages, terms) == 0.25
    assert relevance.share_of([], terms) is None


def test_running_header_terms_do_not_count_as_topic_evidence():
    terms = frozenset({"email", "website", "index", "deadlock"})
    pages = [{"email", "website", "index", f"x{i}"} for i in range(10)]
    assert relevance.share_of(pages, terms) == 0.0
    pages[0].add("deadlock")
    assert relevance.share_of(pages, terms) == 0.0


def test_short_documents_keep_every_term():
    terms = frozenset({"email", "website", "index", "deadlock"})
    pages = [{"email", "website", "index", "deadlock"} for _ in range(relevance.BOILER_MIN_PAGES - 1)]
    assert relevance.share_of(pages, terms) == 1.0
    assert relevance.strip_boilerplate(pages) is pages


def test_terms_on_a_minority_of_pages_survive_the_filter():
    pages = [{"commit", "rollback", "deadlock", "trigger"} if i < 3 else {"x%d" % i} for i in range(10)]
    assert relevance.strip_boilerplate(pages)[0] == pages[0]


def test_upload_of_unrelated_file_gets_a_warning(db, cs):
    etl = ["Data warehouse lưu dữ liệu lịch sử phục vụ phân tích, khác với hệ thống tác nghiệp.",
           "Bảng fact và dimension trong mô hình hình sao, staging area, quy trình extract transform load."] * 6
    reason = relevance.check_upload(db, cs, etl)
    assert reason and "không thuộc môn" in reason and "đúng tệp của môn" in reason


def test_upload_of_course_content_is_accepted(db, cs):
    slides = ["Trigger INSTEAD OF thay thế INSERT UPDATE DELETE trên view.",
              "Giao tác: atomicity, isolation, durability; ROLLBACK khi lỗi.",
              "Deadlock và mức cô lập READ COMMITTED, SERIALIZABLE.",
              "Clustered index và execution plan.", "Giới thiệu môn học."]
    assert relevance.check_upload(db, cs, slides) is None


def test_indexed_unrelated_material_is_rejected_and_can_be_accepted(db, cs, client, gv, monkeypatch):
    queued = []
    monkeypatch.setattr("app.services.rag.index.enqueue", lambda c: queued.append(c))
    m = SectionMaterial(class_section_id=cs, source="moodle", title="ETL", status="ready", file_name="test_rel.pdf",
                        content_hash="7c" * 20, n_pages=4, moodle_cmid=9901)
    db.add(m)
    db.flush()
    for no in range(1, 5):
        pg = MaterialPage(material_id=m.id, page_no=no, width=720, height=540)
        db.add(pg)
        db.flush()
        db.add(MaterialPassage(material_id=m.id, page_id=pg.id, seq=no, kind="text", title="Kho dữ liệu",
                               breadcrumb="", body="Data warehouse, bảng fact, dimension, staging area.", bboxes=[[40, 80, 600, 200]]))
    db.commit()
    try:
        reason = relevance.verdict(db, m)
        assert reason and "Vẫn dùng" in reason
        assert relevance.assess(db, cs)[m.id]["level"] == "off"
        assert relevance.off_topic_ids(db, cs) == {m.id}
        m.status, m.error = "rejected", reason
        db.commit()
        r = client.post(f"/api/class-sections/{cs}/materials/{m.id}/accept", headers=gv)
        assert r.status_code == 200 and r.json()["status"] == "ready"
        assert queued == [cs]
        assert client.post(f"/api/class-sections/{cs}/materials/{m.id}/accept", headers=gv).status_code == 409
        db.expire_all()
        assert relevance.assess(db, cs)[m.id] == {"share": 0.0, "level": "ok", "accepted": True}
        assert relevance.off_topic_ids(db, cs) == set()
        assert relevance.verdict(db, db.get(SectionMaterial, m.id)) is None
    finally:
        db.execute(text("DELETE FROM section_materials WHERE file_name = 'test_rel.pdf'"))
        db.commit()


def test_upload_endpoint_asks_the_lecturer_before_posting_an_unrelated_file(db, cs, client, gv, monkeypatch):
    import pymupdf
    posted = []
    monkeypatch.setattr("app.services.rag.publish.push_to_class", lambda *a, **k: posted.append(1) or {"material_id": 1, "note": "Đã đăng lên Moodle và đang nạp"})
    doc = pymupdf.open()
    for _ in range(6):
        pg = doc.new_page()
        pg.insert_text((50, 80), "Data warehouse luu du lieu lich su phuc vu phan tich, bang fact va dimension,", fontsize=11)
        pg.insert_text((50, 100), "mo hinh hinh sao, staging area, quy trinh extract transform load.", fontsize=11)
    r = client.post(f"/api/class-sections/{cs}/materials/upload", headers=gv,
                    files={"file": ("etl.pdf", doc.tobytes(), "application/pdf")})
    assert r.status_code == 200, r.text
    assert r.json()["needs_confirm"] and "không thuộc môn" in r.json()["warnings"][0] and not posted
    r = client.post(f"/api/class-sections/{cs}/materials/upload", headers=gv, data={"confirm": "true"},
                    files={"file": ("etl.pdf", doc.tobytes(), "application/pdf")})
    assert r.status_code == 200 and r.json()["results"][0]["ok"] and posted
