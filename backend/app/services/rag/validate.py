from __future__ import annotations

import argparse
import csv
import math
import random
import sys
from pathlib import Path

METRICS = ("hit@1", "hit@3", "mrr", "p@3", "pages")
GRID = tuple(round(0.40 + 0.01 * i, 2) for i in range(31))


def outcomes(result: dict) -> dict[str, dict]:
    by_q: dict[str, list[dict]] = {}
    for d in result["detail"]:
        by_q.setdefault(d["id"], []).append(d)
    out = {}
    for qid, items in by_q.items():
        rows = []
        for d in items:
            flags = [p["relevant"] for p in d["pages"]]
            rank = next((r for r, f in enumerate(flags, 1) if f), None)
            rows.append({"negative": d["type"] == "negative", "shown": bool(flags), "hit@1": float(rank == 1),
                         "hit@3": float(rank is not None), "mrr": 1 / rank if rank else 0.0,
                         "p@3": sum(flags) / len(flags) if flags else 0.0, "pages": float(len(flags))})
        n = len(rows)
        out[qid] = {"type": items[0]["type"], "negative": rows[0]["negative"],
                    "wrong": sum(r["shown"] for r in rows) / n,
                    **{m: sum(r[m] for r in rows) / n for m in METRICS}}
    return out


def summary(o: dict[str, dict]) -> dict:
    pos = [v for v in o.values() if not v["negative"]]
    neg = [v for v in o.values() if v["negative"]]
    s = {m: sum(v[m] for v in pos) / len(pos) if pos else 0.0 for m in METRICS}
    s["fpr_neg"] = sum(v["wrong"] for v in neg) / len(neg) if neg else 0.0
    s["n"], s["n_negative"] = len(pos), len(neg)
    return s


def bootstrap(o: dict[str, dict], b: int = 2000, seed: int = 0, level: float = 0.95) -> dict:
    rng = random.Random(seed)
    pos = [v for v in o.values() if not v["negative"]]
    neg = [v for v in o.values() if v["negative"]]
    draws: dict[str, list[float]] = {m: [] for m in (*METRICS, "fpr_neg")}
    for _ in range(b):
        ps = [rng.choice(pos) for _ in pos] if pos else []
        ns = [rng.choice(neg) for _ in neg] if neg else []
        for m in METRICS:
            draws[m].append(sum(v[m] for v in ps) / len(ps) if ps else 0.0)
        draws["fpr_neg"].append(sum(v["wrong"] for v in ns) / len(ns) if ns else 0.0)
    point = summary(o)
    lo_q, hi_q = (1 - level) / 2, 1 - (1 - level) / 2
    out = {}
    for m, xs in draws.items():
        xs.sort()
        out[m] = {"value": round(point[m], 4), "lo": round(xs[int(lo_q * (b - 1))], 4),
                  "hi": round(xs[int(math.ceil(hi_q * (b - 1)))], 4)}
    out["n"], out["n_negative"] = point["n"], point["n_negative"]
    return out


def mcnemar(a: dict[str, dict], b: dict[str, dict], metric: str = "hit@3") -> dict:
    ids = [q for q in a if q in b and not a[q]["negative"]]
    only_a = sum(1 for q in ids if a[q][metric] >= 0.5 > b[q][metric])
    only_b = sum(1 for q in ids if b[q][metric] >= 0.5 > a[q][metric])
    n, k = only_a + only_b, min(only_a, only_b)
    p = 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)
    return {"only_a": only_a, "only_b": only_b, "p": round(p, 4)}


def objective(o: dict[str, dict]) -> float:
    s = summary(o)
    return s["hit@3"] - s["fpr_neg"]


def folds(questions: list[dict], k: int = 5, seed: int = 0) -> list[list[dict]]:
    rng = random.Random(seed)
    by_type: dict[str, list[dict]] = {}
    for q in questions:
        by_type.setdefault(q["type"], []).append(q)
    parts: list[list[dict]] = [[] for _ in range(k)]
    i = 0
    for t in sorted(by_type):
        qs = by_type[t][:]
        rng.shuffle(qs)
        for q in qs:
            parts[i % k].append(q)
            i += 1
    return parts


def cross_validate(run, questions: list[dict], k: int = 5, grid=GRID, seed: int = 0) -> dict:
    cache = {}

    def scored(tau, qs):
        key = (tau, tuple(q["id"] for q in qs))
        if key not in cache:
            cache[key] = outcomes(run(qs, tau))
        return cache[key]
    held: dict[str, dict] = {}
    chosen = []
    for i, test in enumerate(folds(questions, k, seed)):
        train = [q for j, part in enumerate(folds(questions, k, seed)) if j != i for q in part]
        tau = max(grid, key=lambda t: (round(objective(scored(t, train)), 6), -abs(t - 0.55)))
        chosen.append(tau)
        held.update(scored(tau, test))
    return {"taus": chosen, "summary": summary(held), "ci": bootstrap(held), "outcomes": held}


def cohen_kappa(a: list[int], b: list[int]) -> float:
    n = len(a)
    if n == 0 or n != len(b):
        raise ValueError("hai danh sách nhãn phải cùng độ dài và không rỗng")
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def kappa_csv(path: Path) -> dict:
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    a = [int(r["nhan_a"]) for r in rows]
    b = [int(r["nhan_b"]) for r in rows]
    return {"n": len(rows), "agree": sum(x == y for x, y in zip(a, b)) / len(rows), "kappa": round(cohen_kappa(a, b), 4)}


def fmt(ci: dict, m: str) -> str:
    x = ci[m]
    return f"{x['value']:.2f} [{x['lo']:.2f}; {x['hi']:.2f}]"


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Hệ số đồng thuận Cohen's kappa giữa hai người gán nhãn trang đúng/sai")
    ap.add_argument("csv", type=Path, help="tệp CSV có cột cau,tep,trang,nhan_a,nhan_b (nhãn 1 = đúng, 0 = sai)")
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    r = kappa_csv(a.csv)
    print(f"{r['n']} cặp (câu, trang): đồng ý {r['agree']:.0%}, Cohen's kappa = {r['kappa']:.3f}")


if __name__ == "__main__":
    main()
