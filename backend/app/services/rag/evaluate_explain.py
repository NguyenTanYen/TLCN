from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

from . import explain
from . import synonyms as synonym_files
from .evaluate import Doc, load_corpus, query_text
from .explain import REFUSAL, Source

TOP_PAGES = 3
_CJK = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")


def page_text(docs: list[Doc], file: str, page: int) -> str:
    return "\n".join(d.text for d in docs if d.file == file and d.page == page)


def retrieved_pages(q: dict, docs: list[Doc], ix, syn) -> list[tuple[str, int]]:
    seen: list[tuple[str, int]] = []
    for i, _, _ in ix.score(query_text(q, "stem+answer"), 30, syn):
        key = (docs[i].file, docs[i].page)
        if key not in seen:
            seen.append(key)
        if len(seen) == TOP_PAGES:
            break
    return seen


def gold_pages(q: dict) -> list[tuple[str, int]]:
    return [(f, p) for f, pages in q["relevant"].items() for p in pages][:TOP_PAGES]


def outcome(answer: str, n_sources: int, correct_texts: list[str]) -> str:
    if REFUSAL.lower() in answer.lower():
        return "từ chối"
    return "giải thích" if explain.check(answer, n_sources, correct_texts) else "bị loại"


def run_one(q: dict, pages: list[tuple[str, int]], docs: list[Doc], gen) -> dict:
    sources = [Source(f, p, page_text(docs, f, p)) for f, p in pages]
    context, used = explain.build_context(sources)
    correct = [c.strip() for c in str(q["answer"]).split(",") if c.strip()]
    t = time.monotonic()
    answer = gen(explain.build_prompt(q["stem"], q["options"], correct, context))
    seconds = time.monotonic() - t
    texts = [q["options"][c] for c in correct if c in q["options"]]
    ok = explain.check(answer, len(used), texts)
    plain = explain.check(answer, len(used))
    rel = {(f, p) for f, ps in q["relevant"].items() for p in ps}
    cited = [(used[n - 1].material_title, used[n - 1].page_no) for n in (ok[1] if ok else [])]
    return {"id": q["id"], "type": q["type"], "kết quả": outcome(answer, len(used), texts), "số nguồn": len(used),
            "trích đúng trang": bool(rel and any(c in rel for c in cited)),
            "chép lại đáp án": bool(plain and not ok),
            "lẫn chữ Hán/Nhật": bool(_CJK.search(answer)), "giây": round(seconds, 1), "văn bản": answer}


def summarize(rows: list[dict]) -> dict:
    inside = [r for r in rows if r["type"] != "negative"]
    neg = [r for r in rows if r["type"] == "negative"]

    def rate(xs, pred):
        return round(sum(pred(r) for r in xs) / len(xs), 3) if xs else None
    return {"câu trong môn": len(inside), "câu ngoài môn": len(neg),
            "trong môn: có lời giải thích hợp lệ": rate(inside, lambda r: r["kết quả"] == "giải thích"),
            "trong môn: trích đúng trang gán nhãn": rate(inside, lambda r: r["trích đúng trang"]),
            "trong môn: từ chối": rate(inside, lambda r: r["kết quả"] == "từ chối"),
            "trong môn: bị loại do thiếu trích dẫn hợp lệ": rate(inside, lambda r: r["kết quả"] == "bị loại"),
            "trong môn: chỉ chép lại đáp án": rate(inside, lambda r: r["chép lại đáp án"]),
            "ngoài môn: chỉ chép lại đáp án": rate(neg, lambda r: r["chép lại đáp án"]),
            "lẫn chữ Hán/Nhật": rate(rows, lambda r: r["lẫn chữ Hán/Nhật"]),
            "ngoài môn: từ chối": rate(neg, lambda r: r["kết quả"] == "từ chối"),
            "ngoài môn: vẫn viết lời giải thích": rate(neg, lambda r: r["kết quả"] == "giải thích"),
            "giây mỗi câu (trung vị)": round(statistics.median(r["giây"] for r in rows), 1) if rows else None}


def evaluate(questions: list[dict], docs: list[Doc], ix, syn, gen=explain.generate, log=print) -> dict:
    result: dict[str, list[dict]] = defaultdict(list)
    for q in questions:
        has_gold = bool(q["relevant"])
        for cond, pages in (("trang gán nhãn", gold_pages(q) if has_gold else None),
                            ("trang tìm được", retrieved_pages(q, docs, ix, syn))):
            if not pages:
                continue
            r = run_one(q, pages, docs, gen)
            result[cond].append(r)
            log(f"  {cond:15} {q['id']:5} {q['type']:13} {r['kết quả']:11} đúng trang={r['trích đúng trang']!s:5} {r['giây']:>5} s")
    return {c: {"tóm tắt": summarize(rows), "chi tiết": rows} for c, rows in result.items()}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Đo bước G8: mô hình ngôn ngữ cục bộ viết lời giải thích có trích nguồn")
    ap.add_argument("pdf_dir", type=Path)
    ap.add_argument("gold", type=Path)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    if not explain.available():
        print(f"Không gọi được mô hình {explain.model_name()!r} trên Ollama: bật Ollama và chạy `ollama pull {explain.model_name()}`.")
        return 2
    gold = json.loads(a.gold.read_text(encoding="utf-8"))
    docs, ix = load_corpus(a.pdf_dir, gold["corpus"])
    syn = synonym_files.for_course(gold.get("course_code"))
    print(f"Mô hình {explain.model_name()}, {len(docs)} đoạn, {len(gold['questions'])} câu")
    report = {"started_at": time.strftime("%Y-%m-%d %H:%M:%S"), "model": explain.model_name(),
              "gold": str(a.gold), **evaluate(gold["questions"], docs, ix, syn)}
    for cond in ("trang gán nhãn", "trang tìm được"):
        if cond in report:
            print(f"\n[{cond}]")
            for k, v in report[cond]["tóm tắt"].items():
                print(f"  {k}: {v}")
    if a.out:
        a.out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
