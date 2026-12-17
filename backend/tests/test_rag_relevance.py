import pytest
from sqlalchemy import text

from app.database import SessionLocal
from app.models import SectionMaterial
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


def test_previously_blocked_material_is_restored_by_upgrade(db, cs, client, gv):
    from app.database import engine
    from app.migrate import _upgrade_new_tables

    rows = [
        SectionMaterial(class_section_id=cs, source="moodle", title="ETL", status="rejected", error="Cảnh báo cũ",
                        file_name="test_rel.pdf", n_pages=4, content_hash="7c" * 20, moodle_cmid=9901),
        SectionMaterial(class_section_id=cs, source="moodle", title="Bản chưa có trang", status="rejected",
                        file_name="test_rel_pending.pdf", content_hash="8c" * 20, moodle_cmid=9902),
        SectionMaterial(class_section_id=cs, source="moodle", title="Đã bỏ chọn", status="excluded",
                        file_name="test_rel_excluded.pdf", content_hash="9c" * 20, moodle_cmid=9903),
    ]
    db.add_all(rows)
    db.flush()
    ids = [m.id for m in rows]
    db.commit()
    try:
        with engine.begin() as conn:
            done = []
            _upgrade_new_tables(conn, done)
            assert any("Khôi phục 2 học liệu" in line for line in done)
            done.clear()
            _upgrade_new_tables(conn, done)
            assert not any("Khôi phục" in line for line in done)
        db.expire_all()
        assert [m.status for m in rows] == ["ready", "pending", "excluded"]
        assert rows[0].error is None
        res = client.get(f"/api/class-sections/{cs}/materials", headers=gv)
        assert res.status_code == 200
        found = next(m for m in res.json()["materials"] if m["id"] == ids[0])
        assert "relevance" not in found
    finally:
        db.query(SectionMaterial).filter(SectionMaterial.id.in_(ids)).delete()
        db.commit()


def test_upload_posts_pdf_without_topic_confirmation(db, cs, client, gv, monkeypatch):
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
    assert not r.json().get("needs_confirm") and r.json()["results"][0]["ok"]
    assert posted == [1]
