import hashlib
import io
import zipfile

import pymupdf
import pytest
from sqlalchemy import bindparam, text

from app.database import SessionLocal
from app.models import ClassSection, SectionMaterial
from app.services import lms
from app.services.rag import convert, index, moodle_files, publish, relevance

needs_office = pytest.mark.skipif(not convert.available(), reason="chưa cài LibreOffice")
LINE = "Khóa chính xác định duy nhất mỗi dòng của bảng, mỗi giá trị của khóa ngoại tham chiếu tới khóa chính."


@pytest.fixture(autouse=True)
def _small_bank(monkeypatch):
    monkeypatch.setattr(relevance, "MIN_DOCS", 15)


def _pptx(slides: list[tuple[str, str]]) -> bytes:
    pptx = pytest.importorskip("pptx")
    p = pptx.Presentation()
    for title, body in slides:
        s = p.slides.add_slide(p.slide_layouts[1])
        s.shapes.title.text, s.placeholders[1].text = title, body
    buf = io.BytesIO()
    p.save(buf)
    return buf.getvalue()


def _docx(text_: str) -> bytes:
    import docx
    d = docx.Document()
    d.add_heading("Khóa chính và khóa ngoại", 1)
    d.add_paragraph(text_)
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


def _text(pdf: bytes) -> str:
    with pymupdf.open(stream=pdf, filetype="pdf") as d:
        return " ".join(" ".join(p.get_text().split()) for p in d)


def test_extension_and_content_checks():
    assert convert.is_office("Bài 1.PPTX") and convert.is_office("a.doc") and not convert.is_office("a.pdf")
    assert not convert.is_office("a.xlsx") and not convert.is_office("a")
    with pytest.raises(convert.ConvertError, match="không đúng định dạng"):
        convert.check_input(b"hello", "x.pptx")
    with pytest.raises(convert.ConvertError, match="không đúng định dạng"):
        convert.check_input(b"PK\x03\x04", "x.doc")
    with pytest.raises(convert.ConvertError, match="rtf"):
        convert.check_input(b"hello", "x.rtf")
    with pytest.raises(convert.ConvertError, match="rỗng"):
        convert.check_input(b"", "x.docx")
    bad = b"PK\x03\x04" + b"0" * 50
    with pytest.raises(convert.ConvertError, match="hỏng"):
        convert.check_input(bad, "x.docx")


def test_zip_bomb_is_refused_before_libreoffice(monkeypatch):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("a.xml", b"0" * 4096)
    monkeypatch.setattr(convert, "MAX_UNZIPPED", 1000)
    with pytest.raises(convert.ConvertError, match="quá lớn"):
        convert.check_input(buf.getvalue(), "x.docx")


def test_pdf_name_is_distinct_from_original():
    assert convert.pdf_name("Bài 1.pptx") == "Bài 1 (bản PDF).pdf"


@needs_office
def test_pptx_becomes_one_page_per_slide_with_vietnamese_text_intact():
    pdf = convert.to_pdf(_pptx([("Mô hình quan hệ", LINE), ("Chuẩn hóa dữ liệu", "Dạng chuẩn thứ nhất loại bỏ thuộc tính đa trị.")]),
                         "bai1.pptx")
    with pymupdf.open(stream=pdf, filetype="pdf") as d:
        assert d.page_count == 2
        assert "Mô hình quan hệ" in d[0].get_text() and "Chuẩn hóa dữ liệu" in d[1].get_text()
    assert LINE in _text(pdf)


@needs_office
def test_docx_text_keeps_every_vietnamese_letter_and_lines_are_not_shredded():
    pdf = convert.to_pdf(_docx(LINE), "van_ban.docx")
    flat = _text(pdf)
    assert LINE in flat
    assert convert.quality_note(pdf) is None


@needs_office
def test_unreadable_and_slow_conversions_fail_cleanly(monkeypatch):
    junk = b"PK\x03\x04" + b"\x00" * 200
    with pytest.raises(convert.ConvertError):
        convert.to_pdf(junk, "x.pptx")
    with pytest.raises(convert.ConvertError, match="quá"):
        convert.to_pdf(_docx(LINE), "x.docx", timeout=0.01)
    import glob, tempfile, os
    assert not glob.glob(os.path.join(tempfile.gettempdir(), "doi_pdf_*"))


DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


@pytest.mark.skipif(not __import__("os").path.exists(DEJAVU), reason="không có phông DejaVu")
def test_quality_note_flags_shredded_vietnamese_lines():
    d = pymupdf.open()
    page = d.new_page()
    page.insert_font(fontname="dj", fontfile=DEJAVU)
    for i in range(30):
        page.insert_text((40, 40 + 14 * i), "\u1ecb", fontsize=9, fontname="dj")
    note = convert.quality_note(d.tobytes())
    assert note and "tách rời" in note


def test_missing_libreoffice_is_a_clear_message(monkeypatch):
    monkeypatch.setattr(convert, "soffice_path", lambda: None)
    with pytest.raises(convert.ConvertError, match="chưa cài LibreOffice"):
        convert.to_pdf(_docx(LINE), "x.docx")


@pytest.fixture(scope="module")
def section():
    db = SessionLocal()
    src = db.query(ClassSection).filter(ClassSection.moodle_course_id == 50).first()
    c = ClassSection(course_id=src.course_id, semester_id=src.semester_id, lecturer_id=src.lecturer_id,
                     section_code="CNV_A", moodle_course_id=961)
    db.add(c)
    db.commit()
    cid = c.id
    db.close()
    yield cid
    db = SessionLocal()
    db.execute(text("DELETE FROM section_materials WHERE class_section_id = :i"), {"i": cid})
    db.execute(text("DELETE FROM class_sections WHERE id = :i"), {"i": cid})
    db.commit()
    db.close()


@pytest.fixture
def moodle(monkeypatch):
    posted = []

    def add_resource(cid, name, filename, data, section_=0):
        posted.append({"name": name, "filename": filename, "data": data, "section": section_})
        return {"cmid": 8000 + len(posted), "created": True}

    def list_files(db, cid):
        return [{"cmid": 8000 + i, "module": "resource", "activity": p["name"], "section": "", "path": "/",
                 "file_name": p["filename"], "mimetype": "application/pdf" if p["filename"].endswith(".pdf") else "application/x-office",
                 "file_size": len(p["data"]), "content_hash": hashlib.sha1(p["data"]).hexdigest(), "timemodified": 1,
                 "url": f"http://moodle.test/pluginfile.php/1/mod_resource/content/1/{p['filename']}",
                 "supported": p["filename"].endswith(".pdf")} for i, p in enumerate(posted, 1)]

    monkeypatch.setattr(lms, "add_resource", add_resource)
    monkeypatch.setattr(lms, "configured", lambda: True)
    monkeypatch.setattr(moodle_files, "list_course_files", list_files)
    monkeypatch.setattr(index, "enqueue", lambda *a, **k: None)
    return posted


def _up(client, gv, cs, data, name, **f):
    return client.post(f"/api/class-sections/{cs}/materials/upload", headers=gv,
                       files={"file": (name, data, "application/octet-stream")}, data=f)


@needs_office
def test_off_topic_office_file_waits_for_the_lecturer_and_is_posted_only_when_confirmed(client, gv, section, moodle):
    data = _pptx([("Giải tích", "Đạo hàm và tích phân của hàm một biến.")])
    r = _up(client, gv, section, data, "toan.pptx")
    body = r.json()
    assert r.status_code == 200 and body["needs_confirm"] and "không thuộc môn" in body["warnings"][0], r.text
    assert moodle == []
    r = _up(client, gv, section, data, "toan.pptx", confirm="true")
    res = r.json()["results"][0]
    assert r.status_code == 200 and res["ok"], r.text
    assert [p["filename"] for p in moodle] == ["toan (bản PDF).pdf", "toan.pptx"]


@pytest.fixture(scope="module")
def deck():
    return _pptx([("Mô hình quan hệ", LINE), ("Chuẩn hóa", "Nội dung chuẩn hóa dữ liệu quan hệ.")])


@pytest.fixture
def on_topic(monkeypatch):
    monkeypatch.setattr(relevance, "check_upload", lambda *a, **k: None)


@needs_office
def test_upload_pptx_posts_pdf_then_original_and_records_origin(client, gv, section, moodle, on_topic, deck):
    r = _up(client, gv, section, deck, "Bài 1.pptx", title="Bài 1 – Mô hình quan hệ")
    assert r.status_code == 200, r.text
    res = r.json()["results"][0]
    assert res["ok"] and "đã đổi sang PDF, kèm tệp gốc" in res["message"], res
    assert [p["filename"] for p in moodle] == ["Bài 1 (bản PDF).pdf", "Bài 1.pptx"]
    assert moodle[0]["name"] == "Bài 1 – Mô hình quan hệ (bản PDF)" and moodle[1]["name"] == "Bài 1 – Mô hình quan hệ"
    assert moodle[0]["data"][:4] == b"%PDF" and moodle[1]["data"] == deck
    db = SessionLocal()
    m = db.query(SectionMaterial).filter_by(class_section_id=section).one()
    assert (m.title, m.origin_name, m.origin_hash, m.status) == ("Bài 1 – Mô hình quan hệ", "Bài 1.pptx", hashlib.sha1(deck).hexdigest(), "pending")
    assert m.content_hash == hashlib.sha1(moodle[0]["data"]).hexdigest()
    db.close()
    listed = client.get(f"/api/class-sections/{section}/materials", headers=gv).json()["materials"]
    assert listed[0]["origin_name"] == "Bài 1.pptx"


@needs_office
def test_same_office_file_is_not_posted_twice(client, gv, section, moodle, on_topic, deck):
    r = _up(client, gv, section, deck, "Bài 1 bản sao.pptx")
    res = r.json()["results"][0]
    assert r.status_code == 200 and not res["ok"], res
    assert "cùng tệp gốc" in res["message"] or "đã có học liệu" in res["message"], res
    assert moodle == []


def test_unsupported_formats_and_broken_office_files_are_422(client, gv, section, moodle):
    assert _up(client, gv, section, b"a,b\n1,2\n", "bang.csv").status_code == 422
    assert _up(client, gv, section, b"hello", "gia.pptx").status_code == 422
    assert _up(client, gv, section, b"MZ\x90\x00", "x.exe").status_code == 422
    assert moodle == []


def test_office_without_libreoffice_is_422_and_posts_nothing(client, gv, section, moodle, monkeypatch):
    monkeypatch.setattr(convert, "soffice_path", lambda: None)
    r = _up(client, gv, section, _docx(LINE), "van_ban.docx")
    assert r.status_code == 422 and "chưa cài LibreOffice" in r.text
    assert moodle == []
