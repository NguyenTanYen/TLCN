import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = ["e1_tao_kho_du_lieu.py", "e1_tham_so_tai_lieu_dung_mon.py", "e1_chon_nguong.py", "e1_max_df.py", "e1_min_docs.py", "e2_trung_lap.py", "e3_ocr.py",
         "e5_bm25_chunk.py", "e6_omr.py", "e7_blueprint.py", "e8_goi_y_trang.py"]

if __name__ == "__main__":
    if len(sys.argv) < 2 and not os.environ.get("PDF_DIR"):
        sys.exit("Cách dùng: python chay_tat_ca.py <thư mục chứa các PDF>")
    env = {**os.environ, "PDF_DIR": sys.argv[1] if len(sys.argv) > 1 else os.environ["PDF_DIR"]}
    loi = []
    for s in STEPS:
        print("=== " + s, flush=True)
        r = subprocess.run([sys.executable, os.path.join(HERE, s)], env=env)
        if r.returncode:
            loi.append(s)
            print(f"!!! {s} lỗi (mã {r.returncode}), chạy tiếp", flush=True)
    print("Xong. Kết quả ở thư mục HANG_SO_OUT hoặc docs/kiem_thu/hang_so/")
    if loi:
        sys.exit("Bước lỗi: " + ", ".join(loi))
