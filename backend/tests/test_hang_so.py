import json
import math
import os
import random

import numpy as np
import pandas as pd
import pytest

from app.services import analysis, blueprint
from app.services.rag import chunk, duplicate, ocr, relevance, search, suggest

EVID = os.environ.get("HANG_SO_OUT") or os.path.join(os.path.dirname(__file__), "..", "..", "docs", "kiem_thu", "hang_so")


def evid(name):
    p = os.path.join(EVID, name)
    if not os.path.exists(p):
        pytest.skip("chưa có kết quả đo " + name)
    return json.load(open(p, encoding="utf-8"))


def test_hang_so_duoc_ghim():
    assert (relevance.MAX_DF, relevance.PAGE_HITS, relevance.OK_SHARE, relevance.OFF_SHARE, relevance.MIN_DOCS) == (0.15, 4, 0.5, 0.3, 100)
    assert (duplicate.N, duplicate.MIN_SHINGLES, duplicate.DUP_SHARE) == (5, 60, 0.9)
    assert (chunk.TARGET, chunk.MAX, chunk.MIN) == (400, 800, 80)
    assert (ocr.DPI, ocr.MIN_CONF) == (200, 30)
    assert (search.K1, search.B, search.TITLE_WEIGHT, search.SYN_WEIGHT) == (1.2, 0.75, 2, 0.8)
    assert (suggest.RRF_K, suggest.MIN_TERMS, suggest.LEX_RATIO) == (60, 2, 0.6)
    from app.services import omr
    assert (omr.FILL_MIN, omr.FILL_GAP) == (0.30, 0.18)


def test_min_docs_du_lon_de_khong_bao_nham_tai_lieu_dung_mon():
    rows = {r["n"]: r for r in evid("e1_min_docs.json")}
    assert relevance.MIN_DOCS >= 100
    assert rows[100]["on_off"] <= 2 and rows[100]["off_ok"] == 0
    assert rows[60]["on_off"] >= rows[100]["on_off"]
    assert rows[15]["on_off"] > 3 * max(rows[100]["on_off"], 1)


def test_nguong_4_thuat_ngu_moi_trang_tach_duoc_dung_mon_va_ngoai_mon():
    d = evid("e1_tai_lieu_dung_mon.json")
    row = {r[1]: r for r in d["grid"] if r[0] == relevance.MAX_DF}
    assert row[1][5] > 0.5 and row[3][5] > row[4][5]
    assert row[4][3] >= relevance.OK_SHARE and row[4][5] < relevance.OK_SHARE


def test_max_df_15_la_gia_tri_lon_nhat_chua_tang_nham_ngoai_mon():
    rows = {(r["n"], r["max_df"]): r for r in evid("e1_max_df.json")}
    full = max(r["n"] for r in rows.values())
    cur = rows[(full, relevance.MAX_DF)]
    assert rows[(full, 0.20)]["off_max"] >= cur["off_max"]
    assert rows[(full, 0.02)]["on_min"] < 0.8 * cur["on_min"]
    assert cur["on_min"] >= relevance.OK_SHARE and cur["off_max"] < relevance.OK_SHARE


def test_n5_it_nham_tai_lieu_khac_va_van_bat_ban_sao_sua_nhe():
    r = evid("e2_trung_lap.json")
    assert max(v["5"] for v in r["fp"].values()) <= 0.01
    assert max(v["3"] for v in r["fp"].values()) > 0.04
    assert r["edit"]["0.02"]["5"] >= duplicate.DUP_SHARE
    assert r["edit"]["0.1"]["5"] < duplicate.DUP_SHARE


def test_trung_lap_tong_hop():
    rnd = random.Random(0)
    words = [f"w{rnd.randint(0, 5000)}" for _ in range(2000)]
    other = [f"w{rnd.randint(0, 5000)}" for _ in range(2000)]
    a = duplicate.shingles([" ".join(words)])
    cp = [w if rnd.random() > 0.01 else "zz" for w in words]
    assert duplicate.overlap(a, duplicate.shingles([" ".join(cp)])) >= duplicate.DUP_SHARE
    assert duplicate.overlap(a, duplicate.shingles([" ".join(other)])) < 0.01
    assert duplicate.overlap(duplicate.shingles(["a b c"]), a) is None


def test_ocr_200dpi_dat_hon_95_phan_tram_recall_cua_300dpi():
    r = evid("e3_ocr.json")
    assert r["200|30"]["recall"] >= 0.95 * r["300|30"]["recall"]
    assert r["150|30"]["recall"] < 0.9 * r["300|30"]["recall"]
    assert r["200|30"]["s_per_page"] < r["300|30"]["s_per_page"]


def test_cong_tu_khoa_min_terms_la_don_bay_goi_y_nham():
    r = {(x["depth"], x["pages"], x["min_terms"], x["lex_ratio"]): x for x in evid("e8_goi_y_trang.json")}
    a, b = r[(30, 3, 1, 0.6)], r[(30, 3, 4, 0.6)]
    assert a["goi_y_nham_ngoai_mon"] > 1.2 * b["goi_y_nham_ngoai_mon"]
    assert a["recall_trang_dung"] - b["recall_trang_dung"] < 0.05
    cur = r[(suggest.DEPTH, suggest.PAGES, suggest.MIN_TERMS, suggest.LEX_RATIO)]
    assert cur["recall_trang_dung"] >= 0.95
    d10, d30 = r[(10, 3, 2, 0.6)], r[(30, 3, 2, 0.6)]
    assert d10["recall_trang_dung"] == d30["recall_trang_dung"] and d10["goi_y_nham_ngoai_mon"] == d30["goi_y_nham_ngoai_mon"]
    assert abs(d10["trang_tra_ve_tb"] - d30["trang_tra_ve_tb"]) < 0.05
    assert r[(30, 3, 2, 0.3)]["trang_tra_ve_tb"] >= r[(30, 3, 2, 0.6)]["trang_tra_ve_tb"] - 0.05


def test_bm25_k1_b_nam_tren_cao_nguyen_phang():
    r = {x["cfg"]: x for x in evid("e5_bm25_chunk.json")}
    base = r["mặc định"]["hit3"]
    assert all(abs(x["hit3"] - base) <= 0.03 for x in r.values())


def test_omr_hai_nguong_cho_ket_qua_dung_voi_net_to_dam_va_phieu_trang():
    r = evid("e6_omr.json")["0.3|0.18"]
    acc = r["acc"]
    assert acc["tô đậm kín (gray40,cov0.9)"] == 1.0 and acc["bút chì vừa (gray110,cov0.9)"] == 1.0
    assert acc["bút chì nhạt (gray170,cov0.9)"] == 1.0
    assert r["blank_false_marks"] == 0
    assert evid("e6_omr.json")["0.5|0.18"]["acc"]["bút chì nhạt (gray170,cov0.9)"] < 0.5


def test_blueprint_diem_chat_luong_loai_cau_phan_biet_kem():
    r = evid("e7_blueprint.json")
    for n in ("20", "30", "40"):
        assert r[n]["ứng dụng (đủ trọng số)"]["câu_DI<0,2_TB"] == 0
        assert r[n]["ngẫu nhiên trong cùng ô ma trận"]["câu_DI<0,2_TB"] > 5


def test_blueprint_quality_thu_tu():
    Q = blueprint.Q
    bad = Q(1, 1, 1, {1: 1}, 0.5, -0.1)
    low = Q(2, 1, 1, {1: 1}, 0.5, 0.1)
    mid = Q(3, 1, 1, {1: 1}, 0.5, 0.25)
    good = Q(4, 1, 1, {1: 1}, 0.5, 0.35)
    s = [blueprint._quality(x, False) for x in (bad, low, mid, good)]
    assert s == [-3, -1, 0, 0.5]
    assert blueprint._quality(Q(5, 1, 1, {1: 1}, 0.95, 0.35), False) == 0.0
    assert blueprint._quality(Q(6, 1, 1, {1: 1}, 0.5, 0.35, 2), True) == pytest.approx(-0.1)


def ref_items(n_students, rng):
    rows = []
    for a in range(n_students):
        ability = rng.gauss(0, 1)
        total = 0
        for q in range(1, 21):
            c = 1 if rng.random() < 1 / (1 + math.exp(-(ability - (q - 10) / 5))) else 0
            rows.append((a, q, c))
            total += c
    df = pd.DataFrame(rows, columns=["attempt_id", "question_id", "is_correct"])
    df["total_score"] = df.attempt_id.map(df.groupby("attempt_id").is_correct.sum())
    return df


def test_p_va_di_khop_cai_dat_doc_lap_theo_kelley_27():
    rng = random.Random(4)
    df = ref_items(100, rng)
    st = analysis.item_statistics(df).set_index("question_id")
    scores = df.drop_duplicates("attempt_id").sort_values(["total_score", "attempt_id"], ascending=[False, True])
    k = math.ceil(0.27 * 100)
    up, lo = set(scores.attempt_id[:k]), set(scores.attempt_id[-k:])
    for q in (1, 7, 15, 20):
        g = df[df.question_id == q]
        p = g.is_correct.mean()
        di = g[g.attempt_id.isin(up)].is_correct.mean() - g[g.attempt_id.isin(lo)].is_correct.mean()
        assert st.loc[q, "p_value"] == pytest.approx(p, abs=1e-4)
        assert st.loc[q, "di_value"] == pytest.approx(di, abs=1e-4)
        assert -1 <= st.loc[q, "di_value"] <= 1


def test_kelley_27_la_phan_tram_toi_uu_cho_phan_phoi_chuan():
    from statistics import NormalDist
    nd = NormalDist()
    best = max((f / 1000 for f in range(50, 500)), key=lambda f: nd.pdf(nd.inv_cdf(1 - f)) / math.sqrt(f))
    assert 0.25 <= best <= 0.29


def test_kr20_bang_cronbach_voi_du_lieu_nhi_phan_va_khop_tinh_tay():
    rng = random.Random(9)
    df = ref_items(80, rng)
    df["score_earned"] = df.is_correct.astype(float)
    kr = analysis.kr20(df)
    al = analysis.cronbach_alpha(df)
    assert kr == pytest.approx(al, abs=1e-4)
    m = df.pivot(index="attempt_id", columns="question_id", values="is_correct").to_numpy(float)
    k = m.shape[1]
    p = m.mean(0)
    hand = k / (k - 1) * (1 - (p * (1 - p)).sum() / m.sum(1).var())
    assert kr == pytest.approx(hand, abs=1e-4)
    assert 0 < kr < 1


def test_phan_loai_cau_hoi_theo_nguong_p_va_di():
    from app.routers.analytics import classify
    assert classify(0.5, -0.01) == "Cần loại bỏ/kiểm tra đáp án"
    assert classify(0.5, 0.19) == "Cần xem lại (DI thấp)"
    assert classify(0.86, 0.4) == "Quá dễ"
    assert classify(0.24, 0.4) == "Quá khó"
    assert classify(0.5, 0.2) == "Chấp nhận được"
    assert classify(0.5, 0.3) == "Tốt"
    assert classify(0.85, 0.4) == "Tốt"


def test_clo_dat_khi_du_nguong_va_dung_dung_sai():
    items = pd.DataFrame({"attempt_id": [1, 1], "question_id": [1, 2], "score_earned": [0.6, 0.0], "points": [1.0, 0.0]})
    mp = pd.DataFrame({"question_id": [1, 2], "clo_id": [1, 1], "weight": [1.0, 1.0]})
    r = analysis.attempt_clo_scores(items, mp, {1: 60.0})
    assert bool(r.is_achieved.iloc[0]) is True
    r = analysis.attempt_clo_scores(items, mp, {1: 60.1})
    assert bool(r.is_achieved.iloc[0]) is False


def test_pbkdf2_nghiem_thu_va_doc_lai_so_vong_tu_chuoi_luu():
    from app import security
    h = security.hash_password("x") if hasattr(security, "hash_password") else None
    if h is None:
        pytest.skip("không có hash_password")
    assert h.startswith("pbkdf2_sha256$" + str(security.ITER) + "$")
    assert security.ITER >= 240_000


def test_chon_nguong_theo_tieu_chi_va_on_dinh_theo_co_ngan_hang():
    d = evid("e1_chon_nguong.json")
    g = {(r["max_df"], r["hits"], r["min_df"]): r for r in d["luoi"]}
    cur = g[(relevance.MAX_DF, relevance.PAGE_HITS, 1)]
    assert cur["on_min"] >= relevance.OK_SHARE and cur["off_vi_max"] < relevance.OK_SHARE
    assert g[(relevance.MAX_DF, relevance.PAGE_HITS - 1, 1)]["off_vi_max"] > cur["off_vi_max"]
    assert g[(relevance.MAX_DF, 1, 1)]["off_vi_max"] > 0.5
    assert g[(1.0, relevance.PAGE_HITS, 1)]["off_vi_max"] >= cur["off_vi_max"]
    assert abs(g[(0.1, relevance.PAGE_HITS, 1)]["on_min"] - cur["on_min"]) < 0.05
    rb = {(r["max_df"], r["hits"], r["min_df"]): r for r in d["on_dinh"]}
    assert rb[(relevance.MAX_DF, relevance.PAGE_HITS, 1)]["off_vi_xau_nhat"] < relevance.OK_SHARE
    loo = [x for x in d["bo_lan_luot"] if x["nhan"] != "off_en"]
    assert sum((x["du_doan"] == "ok") == (x["nhan"] == "on") for x in loo) >= 0.85 * len(loo)


def _kho():
    p = os.path.join(os.path.dirname(__file__), "..", "..", "docs", "kiem_thu", "hang_so_kho_du_lieu", "e1_chon_nguong.json")
    if not os.path.exists(p):
        pytest.skip("chưa có kết quả đo trên tài liệu môn Kho dữ liệu")
    return json.load(open(p, encoding="utf-8"))


def test_loc_tieu_de_lap_khong_lam_hong_tai_lieu_dung_mon_va_ha_bai_sai_mon_tieng_viet():
    d = _kho()["truoc_sau_loc_tieu_de"]
    on = [r for r in d if r["nhan"] == "on"]
    vi = [r for r in d if r["nhan"] == "off_vi"]
    assert len(on) >= 8 and len(vi) >= 8
    assert all(r["sau"] >= relevance.OK_SHARE for r in on)
    assert all(r["sau"] < relevance.OK_SHARE for r in vi)
    assert max(r["truoc"] for r in vi) >= relevance.OK_SHARE
    assert all(r["sau"] <= r["truoc"] + 1e-9 for r in d)
    assert all(abs(r["sau"] - r["truoc"]) < 1e-9 for r in d if r["so_trang"] < relevance.BOILER_MIN_PAGES)
    assert max(r["sau"] for r in vi if r["so_trang"] >= relevance.BOILER_MIN_PAGES and r["sau"] < r["truoc"]) < relevance.OK_SHARE
