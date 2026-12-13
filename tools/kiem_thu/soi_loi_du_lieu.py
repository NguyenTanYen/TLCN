import os
import sys
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))
env = ROOT / "backend" / "cau_hinh.env"
base = os.environ.get("TEST_DATABASE_URL") or os.environ.get("DATABASE_URL", "")
if not base and env.exists():
    lines = [x.strip() for x in env.read_text(encoding="utf-8").splitlines()]
    for key in ("DATABASE_ADMIN_URL=", "DATABASE_URL="):
        hit = [x.split("=", 1)[1].strip() for x in lines if x.startswith(key) and x.split("=", 1)[1].strip()]
        if hit:
            base = hit[0]
            break
os.environ["DATABASE_URL"] = urlunsplit(urlsplit(base)._replace(path="/assessment_test"))
os.environ["MOODLE_DB_NAME"] = "moodle_sim"

from sqlalchemy import text

from app.database import engine


def show(title, sql):
    print("\n== " + title)
    with engine.connect() as c:
        for r in c.execute(text(sql)).fetchall():
            print("  ", tuple(r))


show("Phiên bản máy chủ CSDL, múi giờ", "SELECT VERSION(), @@global.time_zone, @@session.time_zone, NOW()")
show("Số SV từng lớp", "SELECT cs.id, cs.section_code, COUNT(e.student_id) FROM class_sections cs LEFT JOIN enrollments e ON e.class_section_id=cs.id GROUP BY cs.id, cs.section_code ORDER BY cs.id")
show("SV của lớp 1 không thuộc nhóm 40 SV đầu", "SELECT s.id, s.student_code, s.full_name, e.status, e.enrolled_at FROM enrollments e JOIN students s ON s.id=e.student_id WHERE e.class_section_id=1 ORDER BY e.enrolled_at DESC, s.id DESC LIMIT 5")
show("Các bài kiểm tra", "SELECT id, class_section_id, exam_type, exam_title, moodle_quiz_id, status, created_at FROM exams ORDER BY id")
show("Bài #32 và các bài sau #28", "SELECT e.id, e.exam_title, e.exam_type, e.class_section_id, e.source_exam_id, e.parent_exam_id, COUNT(a.id) FROM exams e LEFT JOIN exam_attempts a ON a.exam_id=e.id WHERE e.id>=28 GROUP BY e.id, e.exam_title, e.exam_type, e.class_section_id, e.source_exam_id, e.parent_exam_id")
