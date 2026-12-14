import json
import os
import subprocess
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
GOC = os.environ.get("GOC_TAI_LIEU") or os.path.dirname(REPO)


def thu_muc(ten):
    for n in os.listdir(GOC):
        if unicodedata.normalize("NFC", n) == unicodedata.normalize("NFC", ten) and os.path.isdir(os.path.join(GOC, n)):
            return os.path.join(GOC, n)
    sys.exit(f"Không thấy thư mục {ten} trong {GOC}")


dirs = [thu_muc(t) for t in ("tai_lieu_kho_du_lieu", "nguon_tham_khao", "CTĐT")]
TAT_CA = "--tat-ca" in sys.argv
out = os.path.join(REPO, "docs", "kiem_thu", "hang_so_kiem_lai" if TAT_CA else "hang_so_kho_du_lieu")
os.makedirs(out, exist_ok=True)
env = {**os.environ, "PDF_DIR": os.pathsep.join(dirs), "HANG_SO_OUT": out, "PYTHONUTF8": "1",
       "CAU_HOI_THEM": os.path.join(REPO, "docs", "kiem_thu", "cau_hoi_G4", "cau_hoi_G4.xlsx")}

try:
    import pptx  # noqa: F401
except ImportError:
    print("Cài python-pptx để đọc slide .pptx ...", flush=True)
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-pptx"])

if TAT_CA:
    print("=== Đo lại toàn bộ hằng số (có thể mất 10-30 phút) ===", flush=True)
    subprocess.run([sys.executable, os.path.join(HERE, "chay_tat_ca.py")], env=env, cwd=HERE)
    print("\n=== Kiểm tra bằng chứng bằng pytest ===", flush=True)
    r = subprocess.run([sys.executable, "-m", "pytest", "tests/test_hang_so.py", "-q", "-p", "no:cacheprovider", "-rs"],
                       cwd=os.path.join(REPO, "backend"), env=env)
    print("\nKết quả chi tiết: " + out)
    sys.exit(r.returncode)

print("=== Đo ngưỡng trên tài liệu môn Kho dữ liệu ===", flush=True)
r = subprocess.run([sys.executable, os.path.join(HERE, "e1_chon_nguong.py")], env=env, cwd=HERE)
if r.returncode:
    sys.exit("Bước đo lỗi, xem thông báo phía trên")

d = json.load(open(os.path.join(out, "e1_chon_nguong.json"), encoding="utf-8"))
print("\n=== Tóm tắt (MAX_DF 0,15; PAGE_HITS 4; ngưỡng ok >= 0,5) ===")
for nhan, ten in (("on", "Đúng môn"), ("off_vi", "Ngoài môn tiếng Việt"), ("off_en", "Bài báo tiếng Anh")):
    rows = [x for x in d["truoc_sau_loc_tieu_de"] if x["nhan"] == nhan]
    if rows:
        print(f"{ten:24s} {len(rows):2d} tệp  sau lọc: thấp nhất {min(x['sau'] for x in rows):.3f}, cao nhất {max(x['sau'] for x in rows):.3f}")

print("\n=== Kiểm tra bằng chứng bằng pytest ===", flush=True)
env.pop("HANG_SO_OUT")
r = subprocess.run([sys.executable, "-m", "pytest", "tests/test_rag_relevance.py", "tests/test_hang_so.py", "-q", "-p", "no:cacheprovider"],
                   cwd=os.path.join(REPO, "backend"), env=env)
print("\nKết quả chi tiết: " + os.path.join(out, "e1_chon_nguong.json"))
sys.exit(r.returncode)
