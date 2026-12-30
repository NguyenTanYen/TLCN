import argparse
import os
import shutil
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "backend"))
os.chdir(os.path.join(ROOT, "backend"))
BACKUP = os.path.join(ROOT, "_sao_luu_hoc_lieu")
FILES = os.path.join(ROOT, "backend", "du_lieu_hoc_lieu")
TABLES = ["section_materials", "material_pages", "material_passages", "material_explanations", "material_page_reviews"]
DELETE_ORDER = ["material_page_reviews", "material_explanations", "material_passages", "material_pages", "section_materials"]


def status():
    from app.config import settings
    print("CSDL:", settings.database_url.rsplit("@", 1)[-1])
    from sqlalchemy import text
    from app.database import engine
    with engine.connect() as c:
        print("Dòng trong CSDL:")
        for t in TABLES:
            print(f"  {t}: {c.execute(text(f'SELECT COUNT(*) FROM {t}')).scalar()}")
        print("Tài liệu đang có:")
        for r in c.execute(text("SELECT id, class_section_id, title, status FROM section_materials ORDER BY id")):
            print("  ", tuple(r))
    n = sum(len(f) for _, _, f in os.walk(FILES)) if os.path.isdir(FILES) else 0
    print(f"Tệp trong {FILES}: {n}")


def xoa():
    import pickle
    from sqlalchemy import text
    from app.database import engine
    ts = time.strftime("%Y%m%d_%H%M%S")
    dest = os.path.join(BACKUP, ts)
    os.makedirs(dest)
    data = {}
    with engine.connect() as c:
        for t in TABLES:
            data[t] = [dict(r) for r in c.execute(text(f"SELECT * FROM {t}")).mappings()]
    pk = os.path.join(dest, "hoc_lieu.pkl")
    with open(pk, "wb") as f:
        pickle.dump(data, f)
    with open(pk, "rb") as f:
        check = pickle.load(f)
    if {t: len(v) for t, v in check.items()} != {t: len(v) for t, v in data.items()}:
        shutil.rmtree(dest, ignore_errors=True)
        sys.exit("Sao lưu lỗi, chưa xoá gì.")
    if os.path.isdir(FILES):
        shutil.move(FILES, os.path.join(dest, "du_lieu_hoc_lieu"))
    os.makedirs(FILES, exist_ok=True)
    with engine.begin() as c:
        c.execute(text("SET FOREIGN_KEY_CHECKS=0"))
        for t in DELETE_ORDER:
            c.execute(text(f"DELETE FROM {t}"))
        c.execute(text("SET FOREIGN_KEY_CHECKS=1"))
    print("Đã xoá học liệu:", {t: len(v) for t, v in data.items()})
    print("Bản sao lưu:", dest)
    print("Khôi phục: python tools/xoa_hoc_lieu_demo.py --khoi-phuc", dest)


def khoi_phuc(path):
    import pickle
    from sqlalchemy import text
    from app.database import engine
    pk = os.path.join(path, "hoc_lieu.pkl")
    if not os.path.exists(pk):
        sys.exit("Không thấy hoc_lieu.pkl trong " + path)
    with open(pk, "rb") as f:
        data = pickle.load(f)
    with engine.begin() as c:
        c.execute(text("SET FOREIGN_KEY_CHECKS=0"))
        for t in DELETE_ORDER:
            c.execute(text(f"DELETE FROM {t}"))
        for t in TABLES:
            rows = data.get(t, [])
            if rows:
                cols = list(rows[0])
                c.execute(text(f"INSERT INTO {t} ({', '.join('`' + k + '`' for k in cols)}) VALUES ({', '.join(':' + k for k in cols)})"), rows)
        c.execute(text("SET FOREIGN_KEY_CHECKS=1"))
    src = os.path.join(path, "du_lieu_hoc_lieu")
    if os.path.isdir(src):
        if os.path.isdir(FILES):
            shutil.rmtree(FILES)
        shutil.copytree(src, FILES)
    print("Đã khôi phục học liệu từ", path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Xoá/khôi phục toàn bộ học liệu (PDF đã nạp) để thử lại từ đầu")
    ap.add_argument("--thuc-hien", action="store_true", help="xoá thật (mặc định chỉ liệt kê)")
    ap.add_argument("--khoi-phuc", metavar="THU_MUC_SAO_LUU")
    a = ap.parse_args()
    if a.khoi_phuc:
        khoi_phuc(a.khoi_phuc)
    elif a.thuc_hien:
        xoa()
    else:
        status()
        print("\nChỉ liệt kê. Thêm --thuc-hien để sao lưu rồi xoá.")
