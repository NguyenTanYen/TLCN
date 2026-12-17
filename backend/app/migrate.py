import logging

from sqlalchemy import text

from .config import settings
from .database import engine


log = logging.getLogger(__name__)


def _col(c, table, col):
    return c.execute(text("""SELECT IS_NULLABLE FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE()
                             AND TABLE_NAME=:t AND COLUMN_NAME=:c"""), {"t": table, "c": col}).scalar()


def _ddl(name: str) -> str:
    from pathlib import Path
    import re
    sql = (Path(__file__).resolve().parents[2] / "database" / "01_schema.sql").read_text(encoding="utf-8")
    return re.search(rf"CREATE TABLE {name} \(.*?\) ENGINE=InnoDB[^;]*;", sql, re.S).group(0).rstrip(";")


NEW_COLUMNS = [
    ("class_sections", "process_grade_weights", "JSON NULL"),
    ("exam_attempts", "is_makeup", "BOOLEAN NOT NULL DEFAULT FALSE"),
    ("exam_attempts", "grading_note", "VARCHAR(500) NULL"),
    ("students", "program_id", "INT NULL COMMENT 'CTĐT áp dụng cho sinh viên (NULL = chưa gán, được tính cho mọi CTĐT)'"),
    ("programs", "name_en", "VARCHAR(255) NULL COMMENT 'Tên CTĐT tiếng Anh'"),
    ("programs", "faculty", "VARCHAR(150) NULL COMMENT 'Khoa quản lý'"),
    ("programs", "major_code", "VARCHAR(20) NULL COMMENT 'Mã ngành, VD 7480201'"),
    ("programs", "cohort_year", "SMALLINT NULL COMMENT 'Áp dụng từ khóa tuyển sinh, VD 2026'"),
    ("programs", "total_credits", "SMALLINT NULL COMMENT 'Khối lượng học tập (tín chỉ)'"),
    ("programs", "decision_no", "VARCHAR(100) NULL COMMENT 'Số quyết định ban hành CTĐT'"),
    ("programs", "objective", "TEXT NULL COMMENT 'Mục tiêu chung của CTĐT'"),
    ("plos", "competency_level", "TINYINT NULL COMMENT 'Trình độ năng lực của PLO (thang 1–6)'"),
    ("plos", "plo_type", "VARCHAR(30) NULL COMMENT 'CĐR chung hoặc CĐR chuyên biệt'"),
    ("performance_indicators", "competency_level", "TINYINT NULL COMMENT 'Trình độ năng lực của PI (thang 1–6)'"),
    ("courses", "credits_theory", "TINYINT NULL COMMENT 'Số tín chỉ lý thuyết'"),
    ("courses", "credits_practice", "TINYINT NULL COMMENT 'Số tín chỉ thí nghiệm/thực hành/thực tập'"),
    ("courses", "course_structure", "VARCHAR(30) NULL COMMENT 'Cấu trúc học phần, VD 3(2:1:6)'"),
    ("courses", "prerequisites", "VARCHAR(255) NULL COMMENT 'Mã học phần trước, tiên quyết'"),
    ("courses", "description", "TEXT NULL COMMENT 'Mô tả vắn tắt học phần (đề cương)'"),
    ("courses", "managing_unit", "VARCHAR(150) NOT NULL DEFAULT 'Khoa Công nghệ Thông tin' COMMENT 'Đơn vị quản lý học phần (khác Khoa CNTT = học phần do đơn vị khác phụ trách)'"),
    ("program_courses", "semester_no", "TINYINT NULL COMMENT 'Học kỳ trong kế hoạch giảng dạy (1–8)'"),
    ("program_courses", "knowledge_block", "VARCHAR(150) NULL COMMENT 'Khối kiến thức, VD Kiến thức cơ sở ngành'"),
    ("program_courses", "is_elective", "BOOLEAN NOT NULL DEFAULT FALSE COMMENT '1 = học phần tự chọn'"),
    ("pi_courses", "level", "VARCHAR(2) NULL COMMENT 'Mức đáp ứng của học phần với PI: I, R, M hoặc trình độ 1–6 (Phụ lục II)'"),
    ("exams", "moodle_results_state", "VARCHAR(10) NULL AFTER publish_flag"),
    ("exams", "review_mode", "VARCHAR(10) NOT NULL DEFAULT 'full' COMMENT 'Sau khi làm xong SV được xem: full = đủ (đúng/sai, đáp án, lời giải); result = điểm và đúng/sai; score = chỉ điểm' AFTER publish_flag"),
    ("exams", "quiz_timeopen", "BIGINT NULL COMMENT 'Giờ mở Quiz trên Moodle (unix, NULL = không giới hạn)' AFTER review_mode"),
    ("exams", "quiz_timeclose", "BIGINT NULL COMMENT 'Giờ đóng Quiz trên Moodle (unix, NULL = không đóng)' AFTER quiz_timeopen"),
    ("exams", "counts_for_clo", "BOOLEAN NOT NULL DEFAULT TRUE COMMENT '1 = dùng làm minh chứng tổng hợp CLO của lớp (gộp các bài được chọn)' AFTER last_synced_at"),
    ("exams", "parent_exam_id", "INT NULL COMMENT 'Bài phụ đạo: bài KT gốc' AFTER counts_for_clo"),
    ("exams", "target_students", "TEXT NULL COMMENT 'Bài phụ đạo: MSSV các SV được giao (cách nhau dấu phẩy)' AFTER parent_exam_id"),
    ("exam_attempts", "time_limit_sec", "INT NULL COMMENT 'Giới hạn thời gian của Quiz khi làm bài (giây; NULL = không giới hạn)'"),
    ("exam_attempts", "last_answer_at", "DATETIME NULL COMMENT 'Lần cuối SV chọn/đổi một đáp án (từ các bước question engine của Moodle)'"),
    ("exam_attempts", "finished_by_timeout", "BOOLEAN NULL COMMENT '1 = bài được nộp khi hết giờ (Moodle tự nộp), không do SV bấm nộp'"),
    ("item_level_results", "first_answer_at", "DATETIME NULL COMMENT 'Lần đầu SV chọn đáp án câu này (bài trên Moodle Quiz)'"),
    ("item_level_results", "last_answer_at", "DATETIME NULL COMMENT 'Lần cuối SV chọn/đổi đáp án câu này'"),
    ("item_level_results", "n_answer_saves", "SMALLINT NULL COMMENT 'Số lần lưu đáp án của câu (> 1 = có đổi đáp án)'"),
    ("item_level_results", "response_time_sec", "DECIMAL(8,1) NULL COMMENT 'Thời gian trả lời câu (giây) = khoảng cách tới lần chọn đáp án liền trước trong lượt làm'"),
    ("exams", "course_id", "INT NULL COMMENT 'Đề của môn (tạo ở trang môn học): môn học; giao cho lớp HP khi xuất' AFTER class_section_id"),
    ("exams", "paper_settings", "TEXT NULL COMMENT 'Bài giấy chấm trên hệ thống: JSON tùy chọn in đề và bố cục phiếu (phiếu quét được đọc theo đúng bố cục đã in)' AFTER target_students"),
    ("exams", "source_exam_id", "INT NULL COMMENT 'Bài được giao/sao từ đề này (đề của môn hoặc bài của lớp khác)' AFTER paper_settings"),
    ("course_outlines", "content", "TEXT NULL COMMENT 'Nội dung chi tiết của chương' AFTER chapter_name"),
    ("course_outlines", "theory_hours", "SMALLINT NULL COMMENT 'Số tiết lý thuyết' AFTER content"),
    ("course_outlines", "practice_hours", "SMALLINT NULL COMMENT 'Số tiết thực hành' AFTER theory_hours"),
    ("course_outlines", "teaching_activities", "TEXT NULL COMMENT 'Hoạt động dạy và học' AFTER practice_hours"),
]

NEW_TABLES = ("question_moodle_links", "course_syllabi", "syllabus_references", "syllabus_assessments", "syllabus_assessment_clos", "outline_clos",
              "scan_sheets", "improvement_actions", "rubrics", "rubric_criteria", "rubric_levels", "exam_rubrics",
              "exam_rubric_items", "rubric_grades", "section_materials", "material_pages", "material_passages",
              "material_explanations", "material_page_reviews", "lecturer_programs", "data_migrations")

NEW_CHECKS = [
    ("question_bank", "ck_qb_type", "question_type IN ('multichoice','manual')", "manual"),
    ("exams", "ck_exam_type", "exam_type IN ('online','paper','manual','unassigned')", "unassigned"),
    ("exam_attempts", "ck_att_source", "source IN ('moodle','paper','scan','manual')", "scan"),
    ("item_level_results", "ck_ilr_status", "response_status IN ('answered','blank','absent','graded')", "graded"),
    ("item_level_results", "ck_ilr_consistency",
     "(response_status = 'answered' AND selected_option_id IS NOT NULL) "
     "OR (response_status = 'graded' AND selected_option_id IS NULL AND score_earned >= 0) "
     "OR (response_status IN ('blank','absent') AND selected_option_id IS NULL AND is_correct = FALSE AND score_earned = 0)", "graded"),
    ("sync_runs", "ck_sync_kind", "kind IN ('moodle','paper','scan','manual','analyze')", "scan"),
    ("clo_results", "ck_cr_pct", "achieved_pct BETWEEN 0 AND 100 AND target_pct BETWEEN 0 AND 100", "achieved_pct"),
    ("pi_results", "ck_pr_pct", "achieved_pct BETWEEN 0 AND 100 AND target_pct BETWEEN 0 AND 100", "achieved_pct"),
    ("plo_results", "ck_plr_pct", "achieved_pct BETWEEN 0 AND 100 AND target_pct BETWEEN 0 AND 100", "achieved_pct"),
    ("exams", "ck_exam_maxscore", "max_score > 0", "max_score"),
    ("scan_sheets", "ck_scansheet_score", "score IS NULL OR score >= 0", "score"),
]


def _check_clause(c, table, name):
    return c.execute(text("""SELECT cc.CHECK_CLAUSE FROM information_schema.CHECK_CONSTRAINTS cc
                             JOIN information_schema.TABLE_CONSTRAINTS tc ON tc.CONSTRAINT_SCHEMA = cc.CONSTRAINT_SCHEMA
                               AND tc.CONSTRAINT_NAME = cc.CONSTRAINT_NAME
                             WHERE cc.CONSTRAINT_SCHEMA = DATABASE() AND tc.TABLE_NAME = :t AND cc.CONSTRAINT_NAME = :n"""),
                     {"t": table, "n": name}).scalar()


def _upgrade_clo_pi(c, done: list) -> None:
    from .services.outcomes import backfill_clo_pi
    if not c.execute(text("SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='clo_pi_mapping'")).scalar():
        c.execute(text(_ddl("clo_pi_mapping")))
        c.execute(text("CREATE INDEX ix_cpi_pi ON clo_pi_mapping (pi_id)"))
        n = backfill_clo_pi(c)
        done.append(f"clo_pi_mapping (sinh {n} ánh xạ CLO → PI từ CLO → PLO)")


def _upgrade_new_tables(c, done: list) -> None:
    for t in NEW_TABLES:
        if not c.execute(text("SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=:t"), {"t": t}).scalar():
            c.execute(text(_ddl(t)))
            done.append(f"bảng {t}")
            if t == "lecturer_programs":
                n = c.execute(text("""INSERT IGNORE INTO lecturer_programs (lecturer_id, program_id)
                                      SELECT DISTINCT pap.lecturer_id, plo.program_id FROM pi_assessment_plans pap
                                      JOIN performance_indicators pi ON pi.id = pap.pi_id JOIN plos plo ON plo.id = pi.plo_id
                                      WHERE pap.lecturer_id IS NOT NULL""")).rowcount
                done.append(f"lecturer_programs: gắn {n} giảng viên vào CTĐT theo kế hoạch đo PI hiện có")
    cur = _check_clause(c, "section_materials", "ck_sm_status")
    if cur is not None and "rejected" not in cur:
        c.execute(text("ALTER TABLE section_materials DROP CONSTRAINT ck_sm_status"))
        c.execute(text("ALTER TABLE section_materials ADD CONSTRAINT ck_sm_status "
                       "CHECK (status IN ('pending','indexing','ready','failed','excluded','missing','rejected'))"))
        done.append("section_materials.ck_sm_status (indexing, excluded, missing, rejected)")
    cur = _check_clause(c, "section_materials", "ck_sm_type")
    if cur is not None and "textbook" not in cur:
        c.execute(text("ALTER TABLE section_materials DROP CONSTRAINT ck_sm_type"))
        c.execute(text("ALTER TABLE section_materials ADD CONSTRAINT ck_sm_type "
                       "CHECK (material_type IN ('slide','textbook','reference'))"))
        done.append("section_materials.ck_sm_type (textbook)")
    if _col(c, "section_materials", "title_custom") is None:
        c.execute(text("ALTER TABLE section_materials ADD COLUMN title_custom TINYINT(1) NOT NULL DEFAULT 0 "
                       "COMMENT '1 = GV tự đặt tên – đồng bộ không ghi đè bằng tên hoạt động Moodle' AFTER title"))
        done.append("section_materials.title_custom")
    if _col(c, "section_materials", "relevance_ok") is None:
        c.execute(text("ALTER TABLE section_materials ADD COLUMN relevance_ok TINYINT(1) NOT NULL DEFAULT 0 "
                       "COMMENT '1 = GV bấm Vẫn dùng: bỏ qua kiểm tra tài liệu có thuộc môn hay không' AFTER title_custom"))
        done.append("section_materials.relevance_ok")
    if _col(c, "section_materials", "origin_name") is None:
        c.execute(text("ALTER TABLE section_materials ADD COLUMN origin_name VARCHAR(255) NULL "
                       "COMMENT 'Tên tệp gốc (PowerPoint/Word…) khi học liệu này là bản PDF do hệ thống đổi ra' AFTER relevance_ok"))
        done.append("section_materials.origin_name")
    if _col(c, "section_materials", "origin_hash") is None:
        c.execute(text("ALTER TABLE section_materials ADD COLUMN origin_hash CHAR(40) NULL "
                       "COMMENT 'SHA-1 của tệp gốc – chống đăng lại cùng một tệp Office (bản PDF đổi ra khác nhau mỗi lần)' AFTER origin_name"))
        done.append("section_materials.origin_hash")
    if _col(c, "section_materials", "claimed_at") is None:
        c.execute(text("ALTER TABLE section_materials ADD COLUMN claimed_at DATETIME NULL "
                       "COMMENT 'Thời điểm bắt đầu nạp (status indexing) – quá hạn thì coi như bỏ dở, nạp lại' AFTER indexed_at"))
        done.append("section_materials.claimed_at")
    restored = c.execute(text("""UPDATE section_materials
        SET status = CASE WHEN n_pages > 0 THEN 'ready' ELSE 'pending' END, error = NULL, claimed_at = NULL
        WHERE status = 'rejected'""")).rowcount
    if restored:
        done.append(f"Khôi phục {restored} học liệu bị chặn theo chủ đề")
    for table, col, ddl in (
            ("section_materials", "embed_model", "VARCHAR(120) NULL COMMENT 'Model đã tính vector các đoạn (NULL = chưa "
             "tính; đổi model thì tính lại)' AFTER claimed_at"),
            ("section_materials", "vlm_model", "VARCHAR(120) NULL COMMENT 'Model VLM đã mô tả các đoạn hình (NULL = "
             "chưa mô tả; đổi model thì mô tả lại)' AFTER embed_model"),
            ("material_passages", "embedding", "BLOB NULL COMMENT 'Vector MiniLM float16 của đoạn (cổng ngữ nghĩa của "
             "gợi ý học liệu)' AFTER bboxes")):
        if _col(c, table, col) is None:
            c.execute(text(f"ALTER TABLE {table} ADD COLUMN {col} {ddl}"))
            done.append(f"{table}.{col}")


def _retire_legacy_program(c, done: list) -> None:
    pid = c.execute(text("SELECT id FROM programs WHERE code='KTDL'")).scalar()
    if not pid or not c.execute(text("SELECT 1 FROM programs WHERE code='KTDL-2026'")).scalar():
        return
    c.execute(text("""DELETE m FROM clo_pi_mapping m JOIN performance_indicators pi ON pi.id=m.pi_id
                       JOIN plos p ON p.id=pi.plo_id WHERE p.program_id=:p"""), {"p": pid})
    c.execute(text("DELETE FROM programs WHERE id=:p"), {"p": pid})
    done.append("bỏ CTĐT KTDL cũ (giữ KTDL-2026)")


def _upgrade_fk_gaps(c, done: list) -> None:
    has = lambda t, n: c.execute(text("""SELECT 1 FROM information_schema.TABLE_CONSTRAINTS WHERE CONSTRAINT_SCHEMA=DATABASE()
                                     AND TABLE_NAME=:t AND CONSTRAINT_NAME=:n"""), {"t": t, "n": n}).scalar()
    if not has("scan_sheets", "fk_scansheet_att"):
        c.execute(text("UPDATE scan_sheets SET attempt_id = NULL WHERE attempt_id IS NOT NULL "
                       "AND attempt_id NOT IN (SELECT id FROM exam_attempts)"))
        c.execute(text("ALTER TABLE scan_sheets ADD CONSTRAINT fk_scansheet_att "
                       "FOREIGN KEY (attempt_id) REFERENCES exam_attempts(id) ON DELETE SET NULL"))
        done.append("scan_sheets.fk_scansheet_att")
    if not has("exam_rubric_items", "fk_eri_eq"):
        c.execute(text("DELETE FROM exam_rubric_items WHERE (exam_id, question_id) NOT IN "
                       "(SELECT exam_id, question_id FROM exam_questions)"))
        c.execute(text("ALTER TABLE exam_rubric_items ADD CONSTRAINT fk_eri_eq "
                       "FOREIGN KEY (exam_id, question_id) REFERENCES exam_questions(exam_id, question_id) ON DELETE CASCADE"))
        done.append("exam_rubric_items.fk_eri_eq")


def _upgrade_v3(c, done: list) -> None:
    for table, col, ddl in NEW_COLUMNS:
        if _col(c, table, col) is None:
            c.execute(text(f"ALTER TABLE {table} ADD COLUMN {col} {ddl}"))
            done.append(f"{table}.{col}")
    if not c.execute(text("""SELECT 1 FROM information_schema.TABLE_CONSTRAINTS WHERE CONSTRAINT_SCHEMA=DATABASE()
                             AND TABLE_NAME='students' AND CONSTRAINT_NAME='fk_student_program'""")).scalar():
        c.execute(text("ALTER TABLE students ADD CONSTRAINT fk_student_program FOREIGN KEY (program_id) REFERENCES programs(id) ON DELETE SET NULL"))
        done.append("students.fk_student_program")
    if _col(c, "exams", "hide_answers") is not None:
        c.execute(text("UPDATE exams SET review_mode='score' WHERE hide_answers=1"))
        c.execute(text("ALTER TABLE exams DROP COLUMN hide_answers"))
        done.append("exams.hide_answers -> review_mode")
    if not c.execute(text("""SELECT 1 FROM information_schema.TABLE_CONSTRAINTS WHERE CONSTRAINT_SCHEMA=DATABASE()
                             AND TABLE_NAME='exams' AND CONSTRAINT_NAME='fk_exam_parent'""")).scalar():
        c.execute(text("ALTER TABLE exams ADD CONSTRAINT fk_exam_parent FOREIGN KEY (parent_exam_id) REFERENCES exams(id) ON DELETE SET NULL"))
        done.append("exams.fk_exam_parent")
    if _col(c, "exams", "class_section_id") == "NO":
        c.execute(text("ALTER TABLE exams MODIFY class_section_id INT NULL COMMENT 'Lớp HP của bài KT; NULL = đề của môn chưa giao lớp (course_id)'"))
        done.append("exams.class_section_id NULL")
    for name, ddl in (("fk_exam_course", "FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE RESTRICT"),
                      ("fk_exam_source", "FOREIGN KEY (source_exam_id) REFERENCES exams(id) ON DELETE SET NULL")):
        if not c.execute(text("""SELECT 1 FROM information_schema.TABLE_CONSTRAINTS WHERE CONSTRAINT_SCHEMA=DATABASE()
                                 AND TABLE_NAME='exams' AND CONSTRAINT_NAME=:n"""), {"n": name}).scalar():
            c.execute(text(f"ALTER TABLE exams ADD CONSTRAINT {name} {ddl}"))
            done.append(f"exams.{name}")
    for table, name, clause, marker in NEW_CHECKS:
        cur = _check_clause(c, table, name)
        if cur is not None and marker in cur:
            continue
        if cur is not None:
            c.execute(text(f"ALTER TABLE {table} DROP CONSTRAINT {name}"))
        c.execute(text(f"ALTER TABLE {table} ADD CONSTRAINT {name} CHECK ({clause})"))
        done.append(f"{table}.{name}")
    view = c.execute(text("""SELECT VIEW_DEFINITION FROM information_schema.VIEWS WHERE TABLE_SCHEMA=DATABASE()
                             AND TABLE_NAME='v_question_integrity'""")).scalar()
    if view is not None and "question_type" not in view:
        import re
        sql = (_schema_sql())
        c.execute(text(re.search(r"CREATE OR REPLACE VIEW v_question_integrity AS.*?;", sql, re.S).group(0).rstrip(";")))
        done.append("v_question_integrity")


def _schema_sql() -> str:
    from pathlib import Path
    return (Path(__file__).resolve().parents[2] / "database" / "01_schema.sql").read_text(encoding="utf-8")


def load_ctdt_2026(name: str = "04_ctdt_2026.sql") -> int:
    from pathlib import Path
    from .services.moodle import split_statements
    f = Path(__file__).resolve().parents[2] / "database" / name
    if not f.exists():
        return 0
    raw = engine.raw_connection()
    try:
        cur = raw.cursor()
        n = 0
        for st in split_statements(f.read_text(encoding="utf-8")):
            cur.execute(st); n += 1
        raw.commit()
        return n
    finally:
        raw.close()


def _upgrade_departments(c, done: list) -> None:
    from .services.departments import DEPARTMENTS

    for table in ("departments", "department_heads"):
        if not c.execute(text("""SELECT 1 FROM information_schema.TABLES
                                 WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=:t"""), {"t": table}).scalar():
            c.execute(text(_ddl(table)))
            done.append(f"bảng {table}")
    for table, column, definition in (
        ("lecturers", "department_id", "INT NULL, ADD CONSTRAINT fk_lecturer_department FOREIGN KEY (department_id) REFERENCES departments(id)"),
        ("lecturers", "contact_email", "VARCHAR(150) NULL"),
        ("lecturers", "account_issued_by", "INT NULL, ADD CONSTRAINT fk_lecturer_issuer FOREIGN KEY (account_issued_by) REFERENCES users(id) ON DELETE SET NULL"),
        ("lecturers", "moodle_identity_verified", "BOOLEAN NULL"),
        ("courses", "department_id", "INT NULL, ADD CONSTRAINT fk_course_department FOREIGN KEY (department_id) REFERENCES departments(id)"),
    ):
        if _col(c, table, column) is None:
            c.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {definition}"))
            done.append(f"{table}.{column}")
    role_check = _check_clause(c, "users", "ck_users_role")
    if not role_check or "department_head" not in role_check:
        if role_check:
            ddl = "DROP CONSTRAINT" if c.dialect.is_mariadb else "DROP CHECK"
            c.execute(text(f"ALTER TABLE users {ddl} ck_users_role"))
        c.execute(text("ALTER TABLE users ADD CONSTRAINT ck_users_role CHECK (role IN ('admin','department_head','lecturer','student'))"))
        done.append("vai trò Trưởng bộ môn")
    c.execute(text("INSERT IGNORE INTO departments(name) VALUES(:name)"), [{"name": n} for n in DEPARTMENTS])
    c.execute(text("""UPDATE lecturers l JOIN departments d ON d.name=l.department
                      SET l.department_id=d.id WHERE l.department_id IS NULL"""))


def upgrade_schema() -> list[str]:
    done = []
    with engine.begin() as c:
        if not c.execute(text("SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='exams'")).scalar():
            return done
        _upgrade_departments(c, done)
        if _col(c, "users", "moodle_username") is None:
            c.execute(text("ALTER TABLE users ADD COLUMN moodle_username VARCHAR(50) NULL, "
                           "ADD CONSTRAINT uq_users_moodle_username UNIQUE (moodle_username)"))
            done.append("users.moodle_username")
        for table in ("clos", "clo_pi_mapping"):
            if _col(c, table, "source_reference") is None:
                c.execute(text(f"ALTER TABLE {table} ADD COLUMN source_reference VARCHAR(500) NULL"))
                done.append(f"{table}.source_reference")
        if _col(c, "question_bank", "bloom_level_id") == "NO":
            c.execute(text("ALTER TABLE question_bank MODIFY bloom_level_id TINYINT NULL COMMENT 'NULL = chưa gán (câu nhập hàng loạt)'"))
            done.append("question_bank.bloom_level_id NULL")
        if _col(c, "exams", "moodle_offlinequiz_id") is None:
            c.execute(text("""ALTER TABLE exams
                ADD COLUMN moodle_offlinequiz_id BIGINT NULL COMMENT 'mdl_offlinequiz.id (bài thi giấy chấm trên Moodle)' AFTER moodle_quiz_id,
                ADD CONSTRAINT uq_exam_moodle_oq UNIQUE (moodle_offlinequiz_id),
                ADD CONSTRAINT ck_exam_paper CHECK (exam_type = 'paper' OR moodle_offlinequiz_id IS NULL)"""))
            done.append("exams.moodle_offlinequiz_id")
        cols = [r[0] for r in c.execute(text("""SELECT COLUMN_NAME FROM information_schema.STATISTICS WHERE TABLE_SCHEMA=DATABASE()
                   AND TABLE_NAME='exam_attempts' AND INDEX_NAME='uq_att_moodle' ORDER BY SEQ_IN_INDEX"""))]
        if cols == ["moodle_attempt_id"]:
            c.execute(text("ALTER TABLE exam_attempts DROP INDEX uq_att_moodle, ADD CONSTRAINT uq_att_moodle UNIQUE (exam_id, moodle_attempt_id)"))
            done.append("exam_attempts.uq_att_moodle (exam_id, moodle_attempt_id)")
        rule = c.execute(text("""SELECT DELETE_RULE FROM information_schema.REFERENTIAL_CONSTRAINTS
                                 WHERE CONSTRAINT_SCHEMA=DATABASE() AND TABLE_NAME='exam_attempts' AND CONSTRAINT_NAME='fk_att_exam'""")).scalar()
        if rule == "CASCADE":
            c.execute(text("ALTER TABLE exam_attempts DROP FOREIGN KEY fk_att_exam"))
            c.execute(text("ALTER TABLE exam_attempts ADD CONSTRAINT fk_att_exam FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE RESTRICT"))
            done.append("exam_attempts.fk_att_exam ON DELETE RESTRICT")
        n = c.execute(text("""SELECT CHARACTER_MAXIMUM_LENGTH FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE()
                               AND TABLE_NAME='students' AND COLUMN_NAME='student_code'""")).scalar()
        if n is not None and n < 100:
            c.execute(text("ALTER TABLE students MODIFY student_code VARCHAR(100) NOT NULL"))
            done.append("students.student_code VARCHAR(100)")
        if _col(c, "assessment_assignments", "all_supervisors") is None:
            c.execute(text("""ALTER TABLE assessment_assignments
                DROP PRIMARY KEY,
                ADD COLUMN id INT AUTO_INCREMENT PRIMARY KEY FIRST,
                MODIFY lecturer_id INT NULL COMMENT 'GV được phân công (NULL khi giao cho tất cả GV hướng dẫn)',
                ADD COLUMN all_supervisors TINYINT(1) NOT NULL DEFAULT 0 COMMENT '1 = Tất cả thầy/cô có hướng dẫn (TLCN, KLTN…)' AFTER lecturer_id,
                ADD COLUMN lecturer_key INT GENERATED ALWAYS AS (IFNULL(lecturer_id, 0)) VIRTUAL COMMENT 'Khóa so trùng (0 = tất cả GV hướng dẫn)',
                ADD CONSTRAINT uq_aa UNIQUE (semester_id, course_id, lecturer_key),
                ADD CONSTRAINT ck_aa_assignee CHECK ((all_supervisors = 1 AND lecturer_id IS NULL) OR (all_supervisors = 0 AND lecturer_id IS NOT NULL))"""))
            c.execute(text("""INSERT IGNORE INTO assessment_assignments (semester_id, course_id, lecturer_id, all_supervisors, note)
                SELECT s.id, co.id, NULL, 1, 'Tất cả thầy/cô có HD' FROM semesters s JOIN courses co
                WHERE s.academic_year='2023-2024' AND s.term=1 AND co.course_code IN ('PODE434277', 'POIS431184')"""))
            done.append("assessment_assignments: phân công tất cả GV hướng dẫn")
        for t in ("exam_version_questions", "exam_version_options"):
            if not c.execute(text("SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=:t"), {"t": t}).scalar():
                c.execute(text(_ddl(t)))
                done.append(f"tạo lại bảng {t}")
        _upgrade_v3(c, done)
        _upgrade_clo_pi(c, done)
        _upgrade_new_tables(c, done)
        _upgrade_fk_gaps(c, done)
        need_ctdt = not c.execute(text("SELECT 1 FROM programs WHERE code IN ('CNTT-2026','KTDL-2026') LIMIT 1")).scalar()
    if need_ctdt and load_ctdt_2026():
        done.append("nạp CTĐT CNTT 2026 và KTDL 2026")
    with engine.begin() as c:
        c.execute(text("UPDATE courses SET course_structure = REPLACE(course_structure, '/', ':') WHERE course_structure REGEXP '^[0-9]+[(][0-9]+/[0-9]+/[0-9]+[)]$'"))
        need_attt = not c.execute(text("SELECT 1 FROM programs WHERE code = 'ATTT-2026'")).scalar()
    if need_attt and load_ctdt_2026("05_ctdt_attt_2026.sql"):
        done.append("nạp CTĐT An toàn thông tin 2026")
    with engine.begin() as c:
        need_vn = bool(c.execute(text("SELECT 1 FROM programs WHERE code = 'CNTT-2026'")).scalar()) and \
            not c.execute(text("SELECT 1 FROM programs WHERE code = 'CNTT-VN-2026'")).scalar()
    if need_vn and load_ctdt_2026("07_ctdt_cntt_viet_nhat_2026.sql"):
        done.append("nạp CTĐT Công nghệ thông tin (hệ Việt – Nhật) 2026")
    with engine.begin() as c:
        need_clo = bool(c.execute(text("SELECT 1 FROM courses WHERE course_code = 'INPR130285'")).scalar()) and \
            not c.execute(text("SELECT 1 FROM clos k JOIN courses co ON co.id = k.course_id WHERE co.course_code = 'INPR130285'")).scalar()
    if need_clo and load_ctdt_2026("08_clo_tu_de_cuong.sql"):
        done.append("nạp CLO và ánh xạ CLO–PI theo đề cương chi tiết")
    with engine.begin() as c:
        need_fix = c.execute(text("""SELECT 1 FROM courses co WHERE co.course_code='IOTS431780'
                                  AND EXISTS (SELECT 1 FROM programs WHERE code='ATTT-2026')
                                  AND NOT EXISTS (SELECT 1 FROM pi_courses pc JOIN performance_indicators pi ON pi.id=pc.pi_id
                                                  JOIN plos pl ON pl.id=pi.plo_id JOIN programs p ON p.id=pl.program_id
                                                  WHERE p.code='ATTT-2026' AND pc.course_id=co.id)""")).scalar()
    if need_fix and load_ctdt_2026("06_attt_dieu_chinh_theo_bm3.sql"):
        done.append("điều chỉnh ánh xạ học phần – PI của ATTT 2026 theo BM3")
    with engine.begin() as c:
        from .services.clo_pi_approved import MIGRATION, seed_approved_links
        from .services.clo_sources import seed_clos
        from .services.units import classify_courses, seed_measurement_plans
        added, corrected = seed_clos(c)
        if added or corrected:
            done.append(f"đối chiếu đề cương: bổ sung {added} CLO, nối lại {corrected} mô tả CLO bị cắt")
        linked, missing = seed_approved_links(c)
        if linked:
            done.append(f"nạp {linked} ánh xạ CLO–PI đã chốt")
        if missing:
            log.warning("%s còn %s liên kết thiếu CLO hoặc PI học phần, sẽ thử lại ở lần nâng cấp sau", MIGRATION, missing)
        n = classify_courses(c)
        m = seed_measurement_plans(c)
        if m:
            done.append(f"nạp kế hoạch đo lường PLO năm học 2024-2025 cho {m} PLO của CTĐT 2026")
        if n:
            done.append(f"phân loại đơn vị quản lý cho {n} học phần")
        _retire_legacy_program(c, done)
    _refresh_pi_results(done)
    return done


def _refresh_pi_results(done: list) -> None:
    from .database import SessionLocal
    from .services import results
    snap = "SELECT plan_id, n_evaluated, n_achieved FROM pi_results ORDER BY plan_id"
    with engine.connect() as c:
        before = [tuple(r) for r in c.execute(text(snap))]
        if not c.execute(text("SELECT 1 FROM pi_assessment_plans LIMIT 1")).scalar():
            return
    db = SessionLocal()
    try:
        results.recompute_pi_plans(db)
    finally:
        db.close()
    with engine.connect() as c:
        after = [tuple(r) for r in c.execute(text(snap))]
    if before != after:
        done.append("tính lại kết quả PI/PLO theo công thức từng sinh viên")


def run() -> None:
    from .services import moodle
    try:
        done = upgrade_schema()
        if done:
            print("Đã nâng cấp CSDL:", "; ".join(done))
    except Exception as ex:
        if settings.app_env == "production":
            raise
        print("Bỏ qua nâng cấp CSDL:", ex)
        return
    try:
        if moodle.moodle_available():
            n = moodle.install_bridge()
            print(f"Cầu nối Moodle: {n} câu lệnh" + ("" if moodle.offlinequiz_available()
                  else " (Moodle chưa cài Offline Quiz – chưa đọc được bài thi giấy)"))
    except Exception as ex:
        print("Chưa cài được cầu nối Moodle:", ex)
