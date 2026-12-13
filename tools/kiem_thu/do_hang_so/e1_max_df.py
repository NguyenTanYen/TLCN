import os
import pickle
import random
from collections import defaultdict

from chung import *
from app.services.rag import relevance as R
from app.services.rag.search import tokens

docs, files, PAGES = pickle.load(open(os.path.join(TMP, "e1.pkl"), "rb"))
rnd = random.Random(21)


def fp(sub, maxdf):
    df = defaultdict(int)
    for d in sub:
        for t in set(tokens(d)):
            df[t] += 1
    return frozenset(t for t, c in df.items() if R.specific(t) and c / len(sub) <= maxdf)


def share(f, terms):
    p = PAGES[f]
    return sum(len(x & terms) >= R.PAGE_HITS for x in p) / len(p)


out = []
print("n_văn_bản | MAX_DF | cỡ dấu vân tay | đúng môn thấp nhất | ngoài môn cao nhất | cùng lĩnh vực TB")
for n in (60, 100, len(docs)):
    for maxdf in (0.02, 0.05, 0.10, 0.15, 0.20, 0.30, 0.50, 1.0):
        trials = 30 if n < len(docs) else 1
        acc = {"size": 0, "on_min": 0, "off_max": 0, "adj": 0}
        for _ in range(trials):
            sub = rnd.sample(docs, n) if n < len(docs) else docs
            t = fp(sub, maxdf)
            on = [share(f, t) for f, l in files.items() if l == "on"]
            off = [share(f, t) for f, l in files.items() if l == "off"]
            adj = [share(f, t) for f, l in files.items() if l == "adj"]
            acc["size"] += len(t)
            acc["on_min"] += min(on)
            acc["off_max"] += max(off)
            acc["adj"] += sum(adj) / max(1, len(adj))
        r = {"n": n, "max_df": maxdf, **{k: round(v / trials, 3) for k, v in acc.items()}}
        out.append(r)
        print(r["n"], r["max_df"], round(r["size"]), r["on_min"], r["off_max"], r["adj"])
save("e1_max_df.json", out)
