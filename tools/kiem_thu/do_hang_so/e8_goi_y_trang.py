import itertools
import json
import random
import re

from chung import *
from app.services.rag import chunk, ingest, relevance, search, suggest

qs = json.load(open(DATA + "/cau_hoi.json", encoding="utf-8"))
SENT = re.compile(r"(?<=[.!?])\s+|\n")
rnd = random.Random(3)


def build(f, maxp=120):
    pages = ingest.read_pdf(f)[:maxp]
    ps = chunk.build_passages(pages)
    ix = search.Index.build([(i, search._doc_text(x.title, x.breadcrumb, x.caption, x.body, x.vlm_desc)) for i, x in enumerate(ps)])
    return pages, ps, ix


pos_docs = [build(f) for f in first("Chuong_2_-_DWH", "C2.pdf", "Kimball")]
neg_docs = {k: build(pdf(k)) for k in ("CTDT_CNTT", "CTDT_KTDL", "Slide_BigData", "Database-System-Concepts", "Beerepoot", "Hall_2020") if pdf(k)}
pos = []
for di, (pages, ps, ix) in enumerate(pos_docs):
    for p in pages:
        ss = [s for s in SENT.split(p.text) if len(s.split()) >= 8]
        if not ss:
            continue
        ws = [w for w in re.findall(r"\w+", rnd.choice(ss)) if len(w) > 2 and w.lower() not in search.STOP]
        if len(ws) < 4:
            continue
        k = max(3, min(6, len(ws)))
        pos.append((di, p.no, " ".join(ws[i] for i in sorted(rnd.sample(range(len(ws)), k)))))
print(len(pos), "truy vấn dương tính tổng hợp;", len(qs), "câu hỏi thật x", len(neg_docs), "tài liệu ngoài môn")


def kept(ix, ps, q, depth, mt, lr, k):
    suggest.MIN_TERMS, suggest.LEX_RATIO = mt, lr
    pg = {i: x.page for i, x in enumerate(ps)}
    ranked = [pid for pid, _, _ in ix.score(q, depth)]
    pages = suggest.pages_of(ranked, lambda pid: pg[pid])[:k]
    wanted = frozenset(t for t in search.tokens(q) if relevance.specific(t))
    return [p for p, _ in suggest.lexical_gate(ix.score(q, depth), pages, lambda pid: pg[pid], wanted)]


def correct_text(x):
    d = x["dap_an"]
    i = d if isinstance(d, int) else "ABCDEF".find(str(d).strip().upper()[:1])
    return x["noi_dung"] + "\n" + (x["phuong_an"][i] if 0 <= i < len(x["phuong_an"]) else "")


res = []
for depth, k in ((10, 3), (30, 1), (30, 3), (30, 5), (50, 3)):
    for mt, lr in itertools.product((1, 2, 3, 4), (0.3, 0.6, 0.9)):
        hit = n_kept = 0
        for d, p, q in pos:
            r = kept(pos_docs[d][2], pos_docs[d][1], q, depth, mt, lr, k)
            hit += p in r
            n_kept += len(r)
        fp = tot = 0
        for _, (pg, ps, ix) in neg_docs.items():
            for x in qs:
                tot += 1
                fp += bool(kept(ix, ps, correct_text(x), depth, mt, lr, k))
        r = {"depth": depth, "pages": k, "min_terms": mt, "lex_ratio": lr, "recall_trang_dung": round(hit / len(pos), 3),
             "trang_tra_ve_tb": round(n_kept / len(pos), 2), "goi_y_nham_ngoai_mon": round(fp / tot, 3)}
        res.append(r)
        print(r, flush=True)
suggest.MIN_TERMS, suggest.LEX_RATIO = 2, 0.6
save("e8_goi_y_trang.json", res)
