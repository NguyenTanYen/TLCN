from __future__ import annotations

import logging
import os
import re
import shutil
import statistics
import subprocess
from collections import defaultdict

import pymupdf

log = logging.getLogger(__name__)

LANG = os.environ.get("RAG_OCR_LANG", "vie")
DPI = 200
MIN_CONF = 30
TIMEOUT = 120
_LEADER = re.compile(r"[.·…\-_=~]{4,}")
_JUNK = re.compile(r"^[^\w]+$")


def available() -> bool:
    return shutil.which("tesseract") is not None and os.environ.get("RAG_OCR", "1") != "0"


def _tsv(png: bytes) -> list[dict]:
    env = {**os.environ, "OMP_THREAD_LIMIT": "1"}
    r = subprocess.run(["tesseract", "stdin", "stdout", "-l", LANG, "--psm", "3", "-c", "preserve_interword_spaces=0", "-c", "tessedit_create_tsv=1"],
                       input=png, capture_output=True, timeout=TIMEOUT, env=env)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode("utf-8", "replace")[:300])
    rows = r.stdout.decode("utf-8-sig", "replace").splitlines()
    start = next((i for i, line in enumerate(rows) if line.lstrip("﻿ \t").startswith("level\t")), None)
    if start is None:
        if rows:
            raise RuntimeError("Đầu ra tesseract không phải TSV: " + repr(rows[0][:120]))
        return []
    head = [h.strip().lstrip("﻿") for h in rows[start].split("\t")]
    out = []
    for line in rows[start + 1:]:
        cells = line.split("\t")
        if len(cells) < len(head):
            continue
        d = dict(zip(head, cells))
        if d["level"] == "5" and d["text"].strip():
            out.append({"key": (int(d["block_num"]), int(d["par_num"]), int(d["line_num"])), "x": int(d["left"]),
                        "y": int(d["top"]), "w": int(d["width"]), "h": int(d["height"]), "conf": float(d["conf"]),
                        "text": d["text"].strip()})
    return out


def read_page(page: pymupdf.Page, dpi: int = DPI) -> list[tuple[str, tuple[float, float, float, float], float]]:
    png = page.get_pixmap(dpi=dpi).tobytes("png")
    words = [w for w in _tsv(png) if w["conf"] >= MIN_CONF and not _JUNK.match(w["text"])]
    k = 72.0 / dpi
    lines: dict[tuple, list[dict]] = defaultdict(list)
    for w in words:
        lines[w["key"]].append(w)
    paras: dict[tuple, list[tuple[str, tuple, float]]] = defaultdict(list)
    for key, ws in sorted(lines.items(), key=lambda kv: (min(w["y"] for w in kv[1]), min(w["x"] for w in kv[1]))):
        ws.sort(key=lambda w: w["x"])
        text = _LEADER.sub(" ", " ".join(w["text"] for w in ws)).strip()
        if not text:
            continue
        x0, y0 = min(w["x"] for w in ws), min(w["y"] for w in ws)
        x1, y1 = max(w["x"] + w["w"] for w in ws), max(w["y"] + w["h"] for w in ws)
        size = statistics.median(w["h"] for w in ws) * k
        paras[key[:2]].append((text, (x0 * k, y0 * k, x1 * k, y1 * k), size))
    out = []
    for ls in sorted(paras.values(), key=lambda v: (min(l[1][1] for l in v), min(l[1][0] for l in v))):
        bbox = (min(l[1][0] for l in ls), min(l[1][1] for l in ls), max(l[1][2] for l in ls), max(l[1][3] for l in ls))
        out.append(("\n".join(l[0] for l in ls), bbox, statistics.median(l[2] for l in ls)))
    return out
