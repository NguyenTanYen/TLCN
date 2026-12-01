import os

import pymupdf
import pytest

from app.services.rag import chunk, ingest, ocr

FONT = os.path.join(os.path.dirname(__file__), "..", "app", "assets", "fonts", "DejaVuSans.ttf")

pytestmark = pytest.mark.skipif(not ocr.available(), reason="chưa cài tesseract")


def _scan(lines: list[tuple[float, str, int]]) -> bytes:
    src = pymupdf.open()
    pg = src.new_page(width=595, height=842)
    for y, s, size in lines:
        pg.insert_text((60, y), s, fontsize=size, fontfile=FONT, fontname="dv")
    png = pg.get_pixmap(dpi=200).tobytes("png")
    doc = pymupdf.open()
    out = doc.new_page(width=595, height=842)
    out.insert_image(out.rect, stream=png)
    return doc.tobytes()


def test_scanned_page_is_read_by_ocr_and_chunked_under_its_heading():
    pdf = _scan([(100, "4.2. Câu lệnh DELETE", 18),
                 (140, "Để xoá dữ liệu trong một bảng, ta sử dụng câu lệnh DELETE.", 12),
                 (160, "Mệnh đề WHERE chỉ định điều kiện đối với các dòng cần xoá.", 12)])
    pages = ingest.read_pdf(pdf)
    assert pages[0].ocr and not pages[0].scanned
    ps = chunk.build_passages(pages)
    assert ps and ps[0].kind == "text" and ps[0].title.startswith("4.2.")
    assert "DELETE" in ps[0].body and "WHERE" in ps[0].body


def test_blank_scan_stays_a_scanned_figure():
    pdf = _scan([])
    pages = ingest.read_pdf(pdf)
    assert not pages[0].ocr and pages[0].scanned


def test_ocr_can_be_turned_off(monkeypatch):
    monkeypatch.setenv("RAG_OCR", "0")
    pages = ingest.read_pdf(_scan([(100, "Câu lệnh DELETE xoá dữ liệu", 14)]))
    assert not pages[0].ocr and pages[0].scanned


def test_upload_precheck_skips_ocr():
    """Kiểm tra sơ bộ lúc tải lên không OCR (giáo trình quét mất nhiều phút → 504); nạp chỉ mục thì vẫn OCR."""
    from app.services.rag import index
    pdf = _scan([(100, "Câu lệnh DELETE xoá dữ liệu trong bảng", 14)])
    _, passages = index.parse_isolated(pdf, target=index._child_text_only)
    assert not any(p.body.strip() for p in passages)
    _, passages = index.parse_isolated(pdf)
    assert any("DELETE" in p.body for p in passages)


def test_has_text_layer_tells_scans_from_text_pdfs():
    doc = pymupdf.open()
    doc.new_page().insert_text((50, 80), "Trigger INSTEAD OF thay the INSERT UPDATE DELETE tren view", fontsize=11)
    assert ingest.has_text_layer(doc.tobytes())
    assert not ingest.has_text_layer(_scan([(100, "Câu lệnh DELETE xoá dữ liệu", 14)]))
