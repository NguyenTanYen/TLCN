import glob
import os
import sys
import tempfile
import warnings

warnings.filterwarnings("ignore")
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backend"))
DATA = os.path.join(REPO, "backend", "app", "data", "kho_du_lieu")
OUT = os.environ.get("HANG_SO_OUT") or os.path.join(REPO, "docs", "kiem_thu", "hang_so")
TMP = os.path.join(tempfile.gettempdir(), "hang_so")
os.makedirs(TMP, exist_ok=True)
PDF_DIR = os.environ.get("PDF_DIR") or (sys.argv[1] if len(sys.argv) > 1 else "")


ALIAS = {
    "C2.pdf": ["C2.pdf", "C2_Tong_quan"],
    "Chuong_2_-_DWH": ["Chuong_2_-_DWH", "Chuong2_Thiet_ke"],
    "Kimball-Dimensional": ["Kimball-Dimensional", "Kimball_DM"],
    "Kimball": ["Kimball-Dimensional", "Kimball_DM"],
    "Becker": ["Becker", "Kimball_Lifecycle"],
    "CTDT_CNTT": ["CTDT_CNTT", "QD3052"],
    "CTDT_KTDL": ["CTDT_KTDL", "QD3050"],
}


def pdf(fragment):
    dirs = [d for d in PDF_DIR.split(os.pathsep) if d]
    for frag in ALIAS.get(fragment, [fragment]):
        for d in dirs:
            hits = [f for f in glob.glob(os.path.join(d, "*.pdf")) if frag.lower() in os.path.basename(f).lower()]
            if hits:
                return hits[0]
    return None


def first(*fragments):
    return [f for f in (pdf(x) for x in fragments) if f]


def save(name, obj):
    import json
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
