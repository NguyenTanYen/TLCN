import json
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "do_hang_so"))
from chung import DATA, PDF_DIR, pdf  # noqa: E402

import kiem_tra_chu_de_cu as relevance
from app.services.rag import chunk, duplicate, ingest, search, suggest


def bank():
    qs = json.load(open(os.path.join(DATA, "cau_hoi.json"), encoding="utf-8"))
    dc = json.load(open(os.path.join(DATA, "de_cuong.json"), encoding="utf-8"))
    docs = [c[1] for c in dc["clos"]] + [q["noi_dung"] + "\n" + "\n".join(q["phuong_an"]) for q in qs]
    return qs, docs


def fingerprint(docs):
    from collections import defaultdict
    df = defaultdict(int)
    for d in docs:
        for t in set(search.tokens(d)):
            df[t] += 1
    return frozenset(t for t, c in df.items() if relevance.specific(t) and c / len(docs) <= relevance.MAX_DF)


def g4(name, pages, terms):
    sets = [set(search.tokens(p.text)) for p in pages[:relevance.MAX_PAGES]]
    hit = [len(s & terms) for s in sets]
    share = relevance.share_of(sets, terms)
    best = max(range(len(sets)), key=lambda i: hit[i])
    print(f"  G4 {name}: {sum(h >= relevance.PAGE_HITS for h in hit)}/{len(sets)} trang có ≥{relevance.PAGE_HITS} thuật ngữ đặc trưng "
          f"→ share={share:.1%} → mức '{relevance.level(share)}' (ok≥{relevance.OK_SHARE:.0%}, off<{relevance.OFF_SHARE:.0%})")
    print(f"     trang nhiều thuật ngữ nhất: trang {pages[best].no} ({hit[best]} thuật ngữ): {sorted(sets[best] & terms)[:6]}")


def main():
    if not PDF_DIR:
        sys.exit("Cách dùng: python demo_rag_tung_buoc.py <thư mục PDF>")
    qs, docs = bank()
    terms = fingerprint(docs)
    print(f"[G4 chuẩn bị] Dấu vân tay môn Kho dữ liệu: {len(docs)} văn bản (CLO + 200 câu hỏi) → {len(terms)} thuật ngữ đặc trưng "
          f"(MIN_DOCS={relevance.MIN_DOCS}, MAX_DF={relevance.MAX_DF:.0%})")
    samples = {"Chuong_2_-_DWH": "slide đúng môn (tiếng Việt)", "Slide_BigData": "slide Hadoop tiếng Việt, cùng lĩnh vực nhưng ít thuật ngữ tiếng Anh của môn",
               "CTDT_CNTT": "chương trình đào tạo, ngoài môn"}
    loaded = {}
    for key, mota in samples.items():
        f = pdf(key)
        if not f:
            print(f"\n=== {key}: thiếu tệp, bỏ qua")
            continue
        pages = ingest.read_pdf(f)
        ps = chunk.build_passages(pages)
        loaded[key] = (pages, ps)
        print(f"\n=== {key} ({mota})")
        print(f"  G2 đọc PDF: {len(pages)} trang, {sum(len(p.blocks) for p in pages)} khối văn bản, trang quét: {sum(p.scanned for p in pages)}")
        print(f"  G3 chia đoạn: {len(ps)} đoạn (TARGET={chunk.TARGET}, MAX={chunk.MAX}, MIN={chunk.MIN})")
        g4(key, pages, terms)
    if "Chuong_2_-_DWH" in loaded:
        pages, ps = loaded["Chuong_2_-_DWH"]
        words = [w for p in pages for w in duplicate._WORD.findall(p.text.lower())]
        rnd = random.Random(1)
        for rate in (0.0, 0.02, 0.10):
            cp = [("zz%d" % rnd.randint(0, 999) if rnd.random() < rate else w) for w in words]
            s = duplicate.overlap(duplicate.shingles([" ".join(words)]), duplicate.shingles([" ".join(cp)]))
            print(f"\n[G5 trùng lặp] bản sao thay {rate:.0%} số từ → độ chồng {s:.1%} → {'TRÙNG (≥%.0f%%)' % (duplicate.DUP_SHARE * 100) if s >= duplicate.DUP_SHARE else 'không coi là trùng'}")
        ix = search.Index.build([(i, search._doc_text(x.title, x.breadcrumb, x.caption, x.body, x.vlm_desc)) for i, x in enumerate(ps)])
        print("\n[G7 tìm kiếm BM25 + lexical_gate] 5 câu hỏi ngẫu nhiên của ngân hàng, trên Chuong_2_-_DWH")
        rnd = random.Random(7)
        for q in rnd.sample(qs, 5):
            sc = ix.score(q["noi_dung"], suggest.DEPTH)
            pg_of = {pid: ps[pid].page for pid, _, _ in sc}
            pages_ = [(pg_of[pid], pid) for pid, _, _ in sc]
            kept = suggest.lexical_gate(sc, pages_, lambda pid: pg_of[pid])
            top = sc[0] if sc else None
            print(f"  Q: {q['noi_dung'][:90]}")
            if top:
                print(f"     BM25 top1: trang {pg_of[top[0]]} điểm {top[1]:.1f}, thuật ngữ khớp {len({t for t in top[2] if '_' not in t})}")
            print(f"     lexical_gate (≥{suggest.MIN_TERMS} thuật ngữ, ≥{suggest.LEX_RATIO:.0%} điểm cao nhất) giữ trang: {sorted({p for p, _ in kept})[:3] or 'không gợi ý'}")


if __name__ == "__main__":
    main()
