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
