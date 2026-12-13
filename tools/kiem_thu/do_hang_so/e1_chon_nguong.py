import glob
import itertools
import json
import os
import statistics
from collections import defaultdict

import pymupdf

from chung import *
from app.services.rag import relevance as R
from app.services.rag.search import tokens

D = DATA + os.sep
qs = json.load(open(D + "cau_hoi.json", encoding="utf-8"))
dc = json.load(open(D + "de_cuong.json", encoding="utf-8"))
DOCS = [c[1] for c in dc["clos"]] + [q["noi_dung"] + "\n" + "\n".join(q["phuong_an"]) for q in qs]
for xl in [x for x in os.environ.get("CAU_HOI_THEM", os.path.join(REPO, "docs", "kiem_thu", "cau_hoi_G4", "cau_hoi_G4.xlsx")).split(os.pathsep) if x]:
    if os.path.exists(xl):
        import openpyxl
        for r in list(openpyxl.load_workbook(xl, read_only=True).active.iter_rows(values_only=True))[1:]:
            if r and r[0]:
                DOCS.append("\n".join(str(c) for c in r[:11] if c))
N = len(DOCS)

LABELS = {
    "on": ["C2_Tong_quan", "Chuong2_Thiet_ke", "Kimball_DM", "Kimball_Lifecycle", "Rainardi", "ETL", "Chuong_4_OLAP", "OLAP QUERIES"],
    "off_vi": ["QD3052", "QD3050", "AnToanThongTin.2026", "CongNgheThongTin_Viet-Nhat.2026", "CongNgheThongTin.2026", "Kythuatdulieu.2026", "14_NganhAnToan", "15_NganhCNTT", "16_NganhKyThuat", "Xay_Dung_He_Thong"],
    "off_en": ["Beerepoot", "Hall_2020", "Han_2024", "LeThiBichHang", "Malhotra", "Pham_2025a", "Pham_2025b", "PhamDucMinh", "Quaigrain", "VoThiKimAnh"],
}
MAX_PAGES = 400


def find(fragment):
    for d in [x for x in PDF_DIR.split(os.pathsep) if x]:
        for f in glob.glob(os.path.join(d, "*")):
            if f.lower().endswith((".pdf", ".pptx")) and fragment.lower() in os.path.basename(f).lower():
                return f
    return None


def pages_of(f):
    if f.lower().endswith(".pptx"):
        import pptx
        out = []
        for s in pptx.Presentation(f).slides:
            out.append(set(tokens("\n".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame))))
        return out[:MAX_PAGES]
    d = pymupdf.open(f)
    return [set(tokens(d[i].get_text())) for i in range(min(len(d), MAX_PAGES))]


FILES = {}
PAGES = {}
RAW = {}
for lab, frs in LABELS.items():
    for fr in frs:
        f = find(fr)
        if not f:
            print("thiếu tệp:", fr)
            continue
        FILES[f] = lab
        RAW[f] = pages_of(f)
        PAGES[f] = R.strip_boilerplate(RAW[f])
        print(lab, len(PAGES[f]), os.path.basename(f), flush=True)
name = lambda f: os.path.basename(f)

DF = defaultdict(int)
for d in DOCS:
    for t in set(tokens(d)):
        DF[t] += 1


def fingerprint(max_df, min_df):
    return frozenset(t for t, c in DF.items() if R.specific(t) and min_df <= c and c / N <= max_df)


def share(f, terms, hits):
    p = PAGES[f]
    return sum(len(x & terms) >= hits for x in p) / len(p) if p else 0.0


def share_raw(f, terms, hits):
    p = RAW[f]
    return sum(len(x & terms) >= hits for x in p) / len(p) if p else 0.0


MAX_DFS = (0.02, 0.05, 0.10, 0.15, 0.20, 0.30, 0.50, 1.0)
HITS = (1, 2, 3, 4, 5, 6, 8)
MIN_DFS = (1, 2, 3)
GRID = list(itertools.product(MAX_DFS, HITS, MIN_DFS))
SH = {}
for md, h, mn in GRID:
    t = fingerprint(md, mn)
    SH[(md, h, mn)] = {f: share(f, t, h) for f in FILES}


def stats(cfg, files, neg):
    s = SH[cfg]
    on = [s[f] for f in files if FILES[f] == "on"]
    off = [s[f] for f in files if FILES[f] in neg]
    return (min(on) if on else None), (max(off) if off else None)


def margin(cfg, files, neg):
    a, b = stats(cfg, files, neg)
    return None if a is None or b is None else a - b


ALL = list(FILES)
NEG_VI = ("off_vi",)
NEG_ALL = ("off_vi", "off_en")
rows = []
for cfg in GRID:
    a, b = stats(cfg, ALL, NEG_VI)
    a2, b2 = stats(cfg, ALL, NEG_ALL)
    rows.append({"max_df": cfg[0], "hits": cfg[1], "min_df": cfg[2], "fp": len(fingerprint(cfg[0], cfg[2])),
                 "on_min": round(a, 3), "off_vi_max": round(b, 3), "off_en_max": round(max(SH[cfg][f] for f in ALL if FILES[f] == "off_en"), 3),
                 "off_en_tb": round(statistics.mean(SH[cfg][f] for f in ALL if FILES[f] == "off_en"), 3),
                 "margin_vi": round(a - b, 3), "margin_all": round(a2 - b2, 3)})

feasible = [r for r in rows if r["off_vi_max"] <= 0.05]
best_vi = max(feasible, key=lambda r: (r["on_min"], -r["max_df"])) if feasible else None
best_all = max(rows, key=lambda r: r["margin_all"])
_t = fingerprint(0.15, 1)
TRUOC_SAU = [{"tep": name(f), "nhan": FILES[f], "so_trang": len(RAW[f]), "truoc": round(share_raw(f, _t, 4), 3), "sau": round(share(f, _t, 4), 3)} for f in ALL]
print("\nTRƯỚC/SAU lọc tiêu đề lặp (max_df=0.15, hits=4)")
for r in TRUOC_SAU:
    print(f"  {r['nhan']:7s} {r['so_trang']:4d} trang  trước={r['truoc']:.3f} sau={r['sau']:.3f}  {r['tep']}")
print("\nTIÊU CHÍ A (viết trước): ngoài môn tiếng Việt <= 5% trang; chọn cấu hình có on_min lớn nhất")
print(" ", best_vi)
print("TIÊU CHÍ B: tối đa hóa on_min - max(ngoài môn, kể cả bài báo tiếng Anh)")
print(" ", best_all)

print("\nQUÉT max_df × hits (min_df=1): on_min | off_vi_max | off_en_tb | off_en_max")
for md in MAX_DFS:
    for h in HITS:
        r = next(x for x in rows if x["max_df"] == md and x["hits"] == h and x["min_df"] == 1)
        print(f"max_df={md:<5} hits={h} fp={r['fp']:4d} on_min={r['on_min']:.3f} off_vi={r['off_vi_max']:.3f} en_tb={r['off_en_tb']:.3f} en_max={r['off_en_max']:.3f}")

print("\nẢNH HƯỞNG min_df tại max_df=0.15, hits=4")
for mn in MIN_DFS:
    r = next(x for x in rows if x["max_df"] == 0.15 and x["hits"] == 4 and x["min_df"] == mn)
    print(" ", r)

loo = []
for held in ALL:
    rest = [f for f in ALL if f != held]
    cand = [c for c in GRID if (margin(c, rest, NEG_VI) is not None)]
    ok = [c for c in cand if stats(c, rest, NEG_VI)[1] <= 0.05]
    pick = max(ok, key=lambda c: (stats(c, rest, NEG_VI)[0], -c[0])) if ok else max(cand, key=lambda c: margin(c, rest, NEG_VI))
    s = SH[pick][held]
    pred = "ok" if s >= R.OK_SHARE else "low" if s >= R.OFF_SHARE else "off"
    cur = SH[(0.15, 4, 1)][held]
    loo.append({"tep": name(held), "nhan": FILES[held], "cau_hinh_chon": list(pick), "share": round(s, 3), "du_doan": pred,
                "share_hien_tai": round(cur, 3)})
print("\nBỎ LẦN LƯỢT TỪNG TÀI LIỆU: chọn cấu hình trên phần còn lại, dự đoán tài liệu bị bỏ")
for r in loo:
    print(f"{r['nhan']:7} {r['tep'][:36]:36} chọn={tuple(r['cau_hinh_chon'])} share={r['share']:.3f} -> {r['du_doan']}")
picks = defaultdict(int)
for r in loo:
    picks[tuple(r["cau_hinh_chon"])] += 1
print("tần suất cấu hình được chọn:", dict(picks))
dung = sum((r["du_doan"] == "ok") == (r["nhan"] == "on") for r in loo if r["nhan"] != "off_en")
print(f"đúng {dung}/{sum(r['nhan'] != 'off_en' for r in loo)} (không tính bài báo tiếng Anh)")

cur = {f"{name(f)}": round(SH[(0.15, 4, 1)][f], 3) for f in ALL}
import random
TOK = [set(tokens(d)) for d in DOCS]


def fp_sub(sub, md, mn):
    df = defaultdict(int)
    for i in sub:
        for t in TOK[i]:
            df[t] += 1
    return frozenset(t for t, c in df.items() if R.specific(t) and c >= mn and c / len(sub) <= md)


SIZES = (60, 100, 150, N)
rnd = random.Random(7)
SUBS = {n: ([list(range(N))] if n == N else [rnd.sample(range(N), n) for _ in range(20)]) for n in SIZES}
robust = []
for md, h, mn in GRID:
    per = {}
    for n in SIZES:
        on, vi, en = [], [], []
        for sub in SUBS[n]:
            t = fp_sub(sub, md, mn)
            sc = {f: share(f, t, h) for f in ALL}
            on.append(min(v for f, v in sc.items() if FILES[f] == "on"))
            vi.append(max(v for f, v in sc.items() if FILES[f] == "off_vi"))
            en.append(statistics.mean(v for f, v in sc.items() if FILES[f] == "off_en"))
        per[n] = (statistics.mean(on), max(vi), statistics.mean(en))
    robust.append({"max_df": md, "hits": h, "min_df": mn, "on_min_tb": round(statistics.mean(v[0] for v in per.values()), 3),
                   "off_vi_xau_nhat": round(max(v[1] for v in per.values()), 3), "off_en_tb": round(statistics.mean(v[2] for v in per.values()), 3),
                   "theo_n": {str(n): [round(x, 3) for x in v] for n, v in per.items()}})
ok10 = [r for r in robust if r["off_vi_xau_nhat"] <= 0.10]
ok10.sort(key=lambda r: (-r["on_min_tb"], r["max_df"]))
print("\nTIÊU CHÍ C (ổn định theo cỡ ngân hàng 60/100/150/%d): ngoài môn tiếng Việt xấu nhất <= 10%%; xếp theo on_min trung bình" % N)
for r in ok10[:8]:
    print(f"  max_df={r['max_df']:<5} hits={r['hits']} min_df={r['min_df']} on_min_tb={r['on_min_tb']:.3f} off_vi_xau_nhat={r['off_vi_xau_nhat']:.3f} off_en_tb={r['off_en_tb']:.3f}")
cur_r = next(r for r in robust if (r["max_df"], r["hits"], r["min_df"]) == (0.15, 4, 1))
print("  hiện tại (0.15, 4, 1):", {k: cur_r[k] for k in ("on_min_tb", "off_vi_xau_nhat", "off_en_tb")})
save("e1_chon_nguong.json", {"truoc_sau_loc_tieu_de": TRUOC_SAU, "n_cau_hoi": N, "luoi": rows, "tieu_chi_a": best_vi, "tieu_chi_b": best_all, "bo_lan_luot": loo,
                              "hien_tai": cur, "on_dinh": robust, "tieu_chi_c": ok10[:8], "nhan": {name(f): FILES[f] for f in ALL}})
