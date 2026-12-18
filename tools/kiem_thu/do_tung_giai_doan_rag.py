from __future__ import annotations

import argparse
import io
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "tools" / "moodle_e2e"))

import numpy as np
import pymupdf

import hoc_lieu_mau
from app.services.rag import chunk, convert, duplicate, evaluate, ingest, search
from do_hang_so import kiem_tra_chu_de_cu as relevance
from app.services.rag import synonyms as synonym_files

SAMPLE = hoc_lieu_mau.FILENAME


def office_samples() -> dict[str, bytes]:
    from docx import Document
    from pptx import Presentation
    doc = Document()
    prs = Presentation()
    for chapter, title, lines in hoc_lieu_mau.SLIDES:
        doc.add_heading(f"{chapter} - {title}", level=2)
        for ln in lines:
            doc.add_paragraph(ln, style="List Bullet")
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        slide.shapes.title.text = title
        tf = slide.placeholders[1].text_frame
        tf.text = lines[0]
        for ln in lines[1:]:
            tf.add_paragraph().text = ln
    out = {}
    for name, obj in (("bai_giang.docx", doc), ("bai_giang.pptx", prs)):
        buf = io.BytesIO()
        obj.save(buf)
        out[name] = buf.getvalue()
    return out


def stage_convert(sample_text: frozenset[int]) -> list[dict]:
    rows = []
    if not convert.available():
        return [{"bỏ qua": "máy chưa cài LibreOffice (soffice) nên chưa đo được bước đổi Office sang PDF"}]
    for name, data in office_samples().items():
        t = time.monotonic()
        pdf = convert.to_pdf(data, name)
        seconds = time.monotonic() - t
        passages = chunk.build_passages(ingest.read_pdf(pdf))
        shingles = duplicate.shingles([f"{p.title} {p.body}" for p in passages])
        rows.append({"tệp": name, "byte": len(data), "trang": pymupdf.open(stream=pdf, filetype="pdf").page_count,
                     "giây": round(seconds, 1), "đoạn": len(passages), "cảnh báo phông": convert.quality_note(pdf),
                     "trùng nội dung với PDF gốc": round(duplicate.overlap(sample_text, shingles) or 0, 3)})
    rejected = {}
    for label, data, name in (("rỗng", b"", "a.pptx"), ("sai định dạng", b"hello", "a.pptx"),
                              ("zip hỏng", b"PK\x03\x04xxxx", "a.docx"), ("đuôi lạ", b"abc", "a.exe")):
        try:
            convert.check_input(data, name)
            rejected[label] = "chấp nhận"
        except convert.ConvertError as ex:
            rejected[label] = str(ex)
    rows.append({"từ chối": rejected})
    return rows


def stage_read_chunk(pdf_dir: Path, files: list[str]) -> list[dict]:
    rows = []
    for f in files:
        t = time.monotonic()
        pages = ingest.read_pdf(str(pdf_dir / f))
        read_s = time.monotonic() - t
        t = time.monotonic()
        passages = chunk.build_passages(pages)
        chunk_s = time.monotonic() - t
        lens = [len(p.body) for p in passages]
        kinds: dict[str, int] = {}
        for p in passages:
            kinds[p.kind] = kinds.get(p.kind, 0) + 1
        rows.append({"tệp": f, "trang": len(pages), "đoạn": len(passages), "loại": kinds,
                     "độ dài trung vị": int(statistics.median(lens)), "trên 800": sum(n > 800 for n in lens),
                     "dưới 80": sum(n < 80 for n in lens),
                     "có đường dẫn mục": round(sum(bool(p.breadcrumb) for p in passages) / len(passages), 3),
                     "đọc (giây)": round(read_s, 2), "chia đoạn (giây)": round(chunk_s, 3)})
    return rows


def stage_relevance(pdf_dir: Path, files: list[str], course_code: str) -> list[dict]:
    from app.database import SessionLocal
    from app.models import Course
    db = SessionLocal()
    try:
        course_id = db.query(Course.id).filter_by(course_code=course_code).scalar()
        terms = relevance.fingerprint(db, course_id)
    finally:
        db.close()
    rows = []
    for f in files:
        by_page: dict[int, set[str]] = {}
        for p in chunk.build_passages(ingest.read_pdf(str(pdf_dir / f))):
            by_page.setdefault(p.page, set()).update(search.tokens(f"{p.title} {p.body}"))
        share = relevance.share_of(list(by_page.values()), terms)
        rows.append({"tệp": f, "trang": len(by_page), "tỷ lệ trang liên quan": None if share is None else round(share, 3),
                     "mức": relevance.level(share), "số thuật ngữ đặc trưng của môn": len(terms)})
    return rows


def stage_retrieval(pdf_dir: Path, gold_path: Path) -> dict:
    gold = json.loads(gold_path.read_text(encoding="utf-8"))
    docs, ix = evaluate.load_corpus(pdf_dir, gold["corpus"])
    syn = synonym_files.for_course(gold.get("course_code"))
    out = {"đoạn": len(docs), "câu hỏi": len(gold["questions"]), "xếp hạng": {}, "gợi ý": {}}
    for name, kw in (("BM25 thân câu", {"mode": "stem"}), ("BM25 thân câu + đáp án", {}),
                     ("+ đồng nghĩa", {"synonyms": True})):
        r = evaluate.run(gold["questions"], docs, ix, kw.get("mode", "stem+answer"), syn if kw.get("synonyms") else None)
        out["xếp hạng"][name] = {"all": {k: round(v, 3) for k, v in r["all"].items()}, "negative": r["negative"]}
    for name, kw in (("không cổng", {}), ("cổng từ khóa", {"lex_gate": True})):
        r = evaluate.run_suggest(gold["questions"], docs, ix, syn, **kw)
        out["gợi ý"][name] = {k: round(v, 3) if isinstance(v, float) else v for k, v in r.items() if k != "detail"}
    return out


def stage_vector_search() -> list[dict]:
    rng = np.random.default_rng(0)
    rows = []
    for n in (1_600, 10_000, 100_000):
        x = rng.normal(size=(n, 384)).astype("float32")
        x /= np.linalg.norm(x, axis=1, keepdims=True)
        qs = x[rng.integers(0, n, 100)]
        t = time.perf_counter()
        for q in qs:
            np.argsort(-(x @ q))[:10]
        rows.append({"số vectơ": n, "ms mỗi truy vấn": round((time.perf_counter() - t) / len(qs) * 1000, 3),
                     "MB (float16)": round(x.nbytes / 2e6, 1)})
    return rows


def guarded(fn, *args):
    try:
        return fn(*args)
    except Exception as ex:
        return [{"lỗi": f"{type(ex).__name__}: {str(ex)[:300]}",
                 "gợi ý": "chạy từ thư mục backend (để đọc cau_hinh.env) và bật MariaDB có môn " + args[-1]}]


def main() -> None:
    ap = argparse.ArgumentParser(description="Đo từng giai đoạn của chuỗi RAG trên tài liệu mẫu")
    ap.add_argument("pdf_dir", type=Path, help="thư mục chứa PDF nhiễu; PDF bài giảng mẫu được dựng thêm vào đây")
    ap.add_argument("--gold", type=Path, default=ROOT / "backend" / "eval" / "rag_gold_mau.json")
    ap.add_argument("--course", default="DBMS330284")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    a.pdf_dir.mkdir(parents=True, exist_ok=True)
    sample = a.pdf_dir / SAMPLE
    sample.write_bytes(hoc_lieu_mau.build_pdf())
    gold = json.loads(a.gold.read_text(encoding="utf-8"))
    files = [f for f in gold["corpus"] if (a.pdf_dir / f).exists()]
    sample_passages = chunk.build_passages(ingest.read_pdf(str(sample)))
    report = {
        "G1. tiếp nhận và đổi định dạng": stage_convert(duplicate.shingles([f"{p.title} {p.body}" for p in sample_passages])),
        "G2-G3. đọc PDF và chia đoạn": stage_read_chunk(a.pdf_dir, files),
        "G4. kiểm tra đúng môn": guarded(stage_relevance, a.pdf_dir, files, a.course),
        "G6-G7. truy hồi từ khóa và cổng từ khóa": stage_retrieval(a.pdf_dir, a.gold),
        "G5-G6. tìm vectơ vét cạn": stage_vector_search(),
    }
    text = json.dumps(report, ensure_ascii=False, indent=1)
    print(text)
    if a.out:
        a.out.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
