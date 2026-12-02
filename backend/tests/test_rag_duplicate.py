import os

import pymupdf
import pytest
from sqlalchemy import text

from app.database import SessionLocal
from app.models import MaterialPage, MaterialPassage, SectionMaterial
from app.services.rag import duplicate, relevance

COURSE = 5
FONT = os.path.join(os.path.dirname(__file__), "..", "app", "assets", "fonts", "DejaVuSans.ttf")
LINES = [
    "Trigger INSTEAD OF thay thế các lệnh INSERT UPDATE DELETE trên view và kiểm tra ràng buộc dữ liệu",
    "Giao tác có bốn tính chất atomicity consistency isolation durability và ROLLBACK khi có lỗi xảy ra",
    "Deadlock xảy ra khi hai giao tác chờ khoá của nhau; mức cô lập READ COMMITTED và SERIALIZABLE khác nhau",
    "Clustered index sắp xếp dữ liệu theo khoá; execution plan cho biết cách truy vấn được thực thi",
    "Stored procedure nhận tham số, trả về kết quả và dùng TRY CATCH để xử lý lỗi trong giao tác",
    "Sao lưu full differential và transaction log giúp phục hồi cơ sở dữ liệu về thời điểm bất kỳ",
]


@pytest.fixture()
def db():
    s = SessionLocal()
    yield s
    s.close()


@pytest.fixture()
def cs(db):
    return db.execute(text("SELECT id FROM class_sections WHERE course_id = :c ORDER BY id LIMIT 1"), {"c": COURSE}).scalar()


def _material(db, cs, name, lines, mid_hash):
    m = SectionMaterial(class_section_id=cs, source="moodle", title=name, status="ready", file_name=name + ".pdf",
                        content_hash=mid_hash * 20, n_pages=len(lines), moodle_cmid=9900 + len(name))
    db.add(m)
    db.flush()
    for no, ln in enumerate(lines, 1):
        pg = MaterialPage(material_id=m.id, page_no=no, width=720, height=540)
        db.add(pg)
        db.flush()
        db.add(MaterialPassage(material_id=m.id, page_id=pg.id, seq=no, kind="text", title="", breadcrumb="", body=ln,
                               bboxes=[[0, 0, 10, 10]]))
    db.commit()
    return m


@pytest.fixture()
def clean(db):
    yield
    db.execute(text("DELETE FROM section_materials WHERE file_name LIKE 'dup_test_%'"))
    db.commit()


def test_overlap_is_containment_and_ignores_tiny_texts():
    a = duplicate.shingles(LINES * 2)
    b = duplicate.shingles(LINES[:4])
    assert duplicate.overlap(a, b) == 1.0
    assert duplicate.overlap(a, duplicate.shingles([" ".join(f"khác{i}" for i in range(200))])) < 0.1
    assert duplicate.overlap(a, duplicate.shingles(["Trigger INSTEAD OF"])) is None


def test_later_copy_with_other_bytes_is_flagged_and_excluded(db, cs, clean):
    first = _material(db, cs, "dup_test_a", LINES, "a1")
    other = _material(db, cs, "dup_test_b", [" ".join(f"erd{k}x{i}" for i in range(40)) for k in range(4)], "b2")
    copy = _material(db, cs, "dup_test_c", LINES, "c3")
    d = duplicate.duplicates(db, cs)
    assert d[copy.id]["of"] == first.id and d[copy.id]["share"] == 1.0
    assert first.id not in d and other.id not in d
    hit = duplicate.find(db, cs, duplicate.shingles(LINES))
    assert hit and hit[0].id == first.id


def test_upload_with_same_text_asks_the_lecturer_and_is_published_only_when_confirmed(db, cs, client, gv, clean, monkeypatch):
    _material(db, cs, "dup_test_a", LINES, "a1")
    doc = pymupdf.open()
    for ln in LINES:
        doc.new_page().insert_text((40, 80), ln, fontsize=9, fontfile=FONT, fontname="dv")
    monkeypatch.setattr(relevance, "check_upload", lambda *a, **k: None)
    called = []
    monkeypatch.setattr("app.services.rag.publish.push_to_class", lambda *a, **k: called.append(1) or {"material_id": 1, "note": "Đã đăng lên Moodle và đang nạp"})
    pdf = doc.tobytes()
    r = client.post(f"/api/class-sections/{cs}/materials/upload", headers=gv, files={"file": ("x.pdf", pdf, "application/pdf")})
    assert r.status_code == 200, r.text
    assert r.json()["needs_confirm"] and "nội dung trùng" in r.json()["warnings"][0] and not called
    r = client.post(f"/api/class-sections/{cs}/materials/upload", headers=gv, data={"confirm": "true"},
                    files={"file": ("x.pdf", pdf, "application/pdf")})
    assert r.status_code == 200, r.text
    assert r.json()["results"][0]["ok"] and called
