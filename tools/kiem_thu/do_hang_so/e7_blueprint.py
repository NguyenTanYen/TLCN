import json
import random

from chung import *
from app.services import blueprint as B

qs = json.load(open(DATA + "/cau_hoi.json", encoding="utf-8"))
rnd = random.Random(2)
CLOS = {}
pool = []
for i, q in enumerate(qs):
    bad = rnd.random() < 0.3
    di = round(rnd.uniform(-0.1, 0.19), 2) if bad else round(rnd.uniform(0.2, 0.6), 2)
    p = round(rnd.uniform(0.15, 0.95), 2)
    pool.append(B.Q(id=i, outline_id=q["chuong"], bloom=int(q["bloom"]), clos={CLOS.setdefault(q["clo"], len(CLOS) + 1): 1.0}, avg_p=p, avg_di=di, n_exams=rnd.randint(0, 3)))
by = {q.id: q for q in pool}
clos = sorted({c for q in pool for c in q.clos})
print(len(pool), "câu;", len(clos), "CLO")


def metric(ids, k_min):
    cov = {c: 0 for c in clos}
    for i in ids:
        for c in by[i].clos:
            cov[c] += 1
    return sum(v < k_min for v in cov.values()), sum(1 for i in ids if (by[i].avg_di or 0) < 0.2), sum(1 for i in ids if by[i].n_exams > 0)


def random_pick(res, seed):
    r = random.Random(seed)
    cells = {}
    for i in res.items:
        q = by[i]
        cells[(q.outline_id, q.bloom)] = cells.get((q.outline_id, q.bloom), 0) + 1
    out = []
    for k, n in cells.items():
        cand = [q.id for q in pool if (q.outline_id, q.bloom) == k]
        out += r.sample(cand, n)
    return out


def run(n, runs=300):
    k_min = 1 if n < 2 * len(clos) else 2
    rows = {"ứng dụng (đủ trọng số)": [0, 0, 0], "ứng dụng bỏ điểm chất lượng": [0, 0, 0], "ngẫu nhiên trong cùng ô ma trận": [0, 0, 0]}
    orig = B._quality
    for s in range(runs):
        res = B.generate(pool, n=n, seed=s)
        if res.errors:
            continue
        for name, ids in (("ứng dụng (đủ trọng số)", res.items), ("ngẫu nhiên trong cùng ô ma trận", random_pick(res, s))):
            m = metric(ids, k_min)
            for j in range(3):
                rows[name][j] += m[j]
        B._quality = lambda q, pu: 0.0
        r2 = B.generate(pool, n=n, seed=s)
        B._quality = orig
        m = metric(r2.items, k_min)
        for j in range(3):
            rows["ứng dụng bỏ điểm chất lượng"][j] += m[j]
    return {k: {"CLO_thiếu_TB": round(v[0] / runs, 2), "câu_DI<0,2_TB": round(v[1] / runs, 2), "câu_đã_dùng_TB": round(v[2] / runs, 2)} for k, v in rows.items()}


out = {}
for n in (20, 30, 40):
    out[n] = run(n)
    print("đề", n, "câu:")
    for k, v in out[n].items():
        print("  ", k, v)
save("e7_blueprint.json", out)
