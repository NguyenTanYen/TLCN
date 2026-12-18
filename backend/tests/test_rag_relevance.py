import pytest
from sqlalchemy import text

from app.database import SessionLocal
from app.models import SectionMaterial
from app.services.rag import relevance

COURSE = 5


@pytest.fixture()
def db():
    s = SessionLocal()
    yield s
    s.close()


@pytest.fixture()
def cs(db):
    return db.execute(text("SELECT id FROM class_sections WHERE course_id = :c ORDER BY id LIMIT 1"), {"c": COURSE}).scalar()


def test_generic_english_words_are_not_course_specific_terms():
    for t in ("where", "while", "system", "allow", "error_message"):
        assert not relevance.specific(t)
    for t in ("deadlock", "clustered", "recovery_model", "execution_plan"):
        assert relevance.specific(t)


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
        pg.insert_text((50, 80), "Lich tap luyen va quy tac thi dau bong chuyen cua cau lac bo sinh vien.", fontsize=11)
        pg.insert_text((50, 100), "Tai lieu huong dan khoi dong va xep doi hinh truoc tran dau.", fontsize=11)
    r = client.post(f"/api/class-sections/{cs}/materials/upload", headers=gv,
                    files={"file": ("etl.pdf", doc.tobytes(), "application/pdf")})
    assert r.status_code == 200, r.text
    assert not r.json().get("needs_confirm") and r.json()["results"][0]["ok"]
    assert posted == [1]
