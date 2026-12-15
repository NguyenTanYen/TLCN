from __future__ import annotations

import csv
import io
import re
import unicodedata
from datetime import datetime
from decimal import Decimal, InvalidOperation

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from ..models import AssessmentAssignment, ClassSection, Course, Enrollment, Lecturer, Program, Student
from ..models import Department, DepartmentHead, User
from . import accounts, departments
from .semesters import ensure_semester, semester_name
from .units import FACULTY_UNIT

MAX_ROWS = 6000
SHOWN_ROWS = 1500
ALL_MARK = {"x", "v", "1", "co", "true", "tat ca", "all"}
TERMS = {"1": 1, "i": 1, "hk1": 1, "hki": 1, "hk i": 1, "hoc ky 1": 1, "hoc ky i": 1,
         "2": 2, "ii": 2, "hk2": 2, "hkii": 2, "hk ii": 2, "hoc ky 2": 2, "hoc ky ii": 2,
         "3": 3, "iii": 3, "hk3": 3, "hkiii": 3, "hk iii": 3, "he": 3, "hk he": 3, "hoc ky he": 3, "hoc ky 3": 3}

STUDENT_CODE = ("mssv", "ma so sinh vien", "ma sv", "ma sinh vien", "student code", "student_code")
STUDENT_NAME = ("ho va ten", "ho ten", "ten sinh vien", "ten sv", "full name", "full_name")
STUDENT_CLASS = ("lop sinh hoat", "lop", "lop sh", "class name", "class_name")

SHEETS = {
    "departments": ("Bộ môn", ("bo mon",), [
        ("name", "Tên bộ môn", ("ten bo mon",), 44)]),
    "department_heads": ("Trưởng bộ môn", ("truong bo mon",), [
        ("username", "Tên đăng nhập", ("ten dang nhap",), 24),
        ("name", "Họ và tên", ("ho va ten",), 32),
        ("department", "Bộ môn", ("bo mon",), 34)]),
    "department_courses": ("Học phần của bộ môn", ("hoc phan cua bo mon",), [
        ("code", "Mã môn", ("ma mon",), 18), ("department", "Bộ môn", ("bo mon",), 34)]),
    "department_lecturers": ("Hồ sơ giảng viên", ("ho so giang vien",), [
        ("code", "Mã GV", ("ma gv",), 18), ("name", "Họ và tên", ("ho va ten",), 30),
        ("department", "Bộ môn", ("bo mon",), 34), ("email", "Email định danh", ("email", "email dinh danh"), 36)]),
    "lecturers": ("Giảng viên", ("giang vien", "danh sach giang vien", "gv"), [
        ("code", "Mã GV", ("ma gv", "ma giang vien", "ma so giang vien", "magv", "lecturer code"), 14),
        ("name", "Họ và tên", ("ho va ten", "ho ten", "ten giang vien", "ten gv", "ten", "full name"), 30),
        ("department", "Bộ môn", ("bo mon", "to bo mon", "bm"), 26),
        ("email", "Email", ("email", "thu dien tu", "mail"), 28)]),
    "courses": ("Môn học", ("mon hoc", "hoc phan", "danh sach mon hoc"), [
        ("code", "Mã môn", ("ma mon", "ma mon hoc", "ma hoc phan", "ma mh", "ma hp", "course code"), 14),
        ("name", "Tên môn", ("ten mon", "ten mon hoc", "ten hoc phan", "ten mh", "ten hp", "course name"), 36),
        ("credits", "Số tín chỉ", ("so tin chi", "tin chi", "tc", "so tc"), 11),
        ("theory", "TC lý thuyết", ("tc ly thuyet", "tin chi ly thuyet", "ly thuyet"), 12),
        ("practice", "TC thực hành", ("tc thuc hanh", "tin chi thuc hanh", "thuc hanh", "tc tn th tt"), 12),
        ("structure", "Cấu trúc", ("cau truc",), 12),
        ("prereq", "Học phần tiên quyết", ("hoc phan tien quyet", "tien quyet", "hoc phan truoc"), 22),
        ("target", "Chỉ tiêu đạt CĐR (%)", ("chi tieu dat cdr", "chi tieu", "chi tieu dat"), 14),
        ("unit", "Đơn vị quản lý", ("don vi quan ly", "don vi"), 28),
        ("programs", "Mã CTĐT", ("ma ctdt", "ma chuong trinh", "chuong trinh dao tao", "ctdt"), 16),
        ("desc", "Mô tả", ("mo ta", "mo ta ngan"), 40)]),
    "sections": ("Lớp học phần", ("lop hoc phan", "lop hp", "danh sach lop hoc phan"), [
        ("code", "Mã lớp HP", ("ma lop hp", "ma lop hoc phan", "ma lop", "section code"), 18),
        ("course", "Mã môn", ("ma mon", "ma mon hoc", "ma hoc phan", "ma mh", "ma hp"), 14),
        ("course_name", "Tên môn (tự hiện)", ("ten mon", "ten mon tu hien", "ten hoc phan"), 30),
        ("year", "Năm học", ("nam hoc", "nam"), 12),
        ("term", "Học kỳ", ("hoc ky", "hk"), 9),
        ("lec_code", "Mã GV", ("ma gv", "ma giang vien", "magv"), 12),
        ("lec_name", "Họ tên GV (tự hiện)", ("ho ten gv", "ten gv", "ten giang vien", "giang vien", "ho va ten gv"), 28),
        ("count", "Số lớp (khi để trống Mã lớp HP)", ("so lop", "so lop hp", "so luong lop"), 16),
        ("credits", "Số tín chỉ (môn mới)", ("so tin chi", "tin chi", "tc"), 12),
        ("email", "Email GV (GV mới)", ("email gv", "email"), 26),
        ("programs", "Mã CTĐT của GV (GV mới)", ("ma ctdt gv", "ma ctdt cua gv", "ctdt gv", "ma ctdt"), 24)]),
    "assignments": ("Phân công", ("phan cong", "phan cong danh gia", "phan cong danh gia pi", "phan cong danh gia pis"), [
        ("course", "Mã môn", ("ma mon", "ma mon hoc", "ma hoc phan", "ma mh", "ma hp"), 14),
        ("course_name", "Tên môn (tự hiện)", ("ten mon", "ten mon tu hien", "ten hoc phan"), 30),
        ("year", "Năm học", ("nam hoc", "nam"), 12),
        ("term", "Học kỳ", ("hoc ky", "hk"), 9),
        ("lec_code", "Mã GV", ("ma gv", "ma giang vien", "magv"), 12),
        ("lec_name", "Họ tên GV (tự hiện)", ("ho ten gv", "ten gv", "ten giang vien", "giang vien", "ho va ten gv"), 28),
        ("all", "Tất cả GV hướng dẫn (x)", ("tat ca gv huong dan", "tat ca gv", "tat ca"), 14),
        ("note", "Ghi chú", ("ghi chu", "note"), 30)]),
    "students": ("Sinh viên", ("danh sach sinh vien", "danh sach lop", "sinh vien lop hoc phan", "sv"), [
        ("code", "MSSV", STUDENT_CODE, 14),
        ("name", "Họ và tên", STUDENT_NAME, 30),
        ("cls", "Lớp sinh hoạt", STUDENT_CLASS, 16),
        ("section", "Mã lớp HP", ("ma lop hp", "ma lop hoc phan", "ma lop", "section code"), 18),
        ("year", "Năm học", ("nam hoc", "nam"), 12),
        ("term", "Học kỳ", ("hoc ky", "hk"), 9),
        ("program", "Mã CTĐT", ("ma ctdt", "ma chuong trinh", "chuong trinh dao tao", "ctdt"), 12)]),
}
REQUIRED = {"lecturers": ("code", "name"), "courses": ("code",), "sections": ("course", "year", "term"),
            "assignments": ("course", "year", "term"), "students": ("code",),
            "departments": ("name",), "department_heads": ("username", "name", "department"),
            "department_courses": ("code", "department"), "department_lecturers": ("code", "name", "department", "email")}
NEED_LECTURER = ("sections", "assignments")
CATALOG_ORDER = ("lecturers", "courses", "sections", "assignments", "students")
DEPARTMENT_ORDER = ("departments", "department_heads", "department_courses", "department_lecturers")
ORDER = CATALOG_ORDER + DEPARTMENT_ORDER
SCOPES = {
    "all": ("File tổng", CATALOG_ORDER),
    "departments": ("Phân quyền bộ môn", DEPARTMENT_ORDER),
    "lecturer_profiles": ("Hồ sơ giảng viên", ("department_lecturers",)),
    "lecturers": ("Giảng viên", ("lecturers",)),
    "courses": ("Môn học", ("courses",)),
    "teaching": ("Phân công giảng dạy", ("sections",)),
    "assessment": ("Phân công đánh giá PI", ("assignments",)),
    "students": ("Sinh viên theo lớp", ("students",)),
}
LEC_REF, COURSE_REF, SECTION_REF, TERM_REF = "Tra cứu GV", "Tra cứu môn", "Tra cứu lớp HP", "Tra cứu học kỳ"
ACTIONS = ("tạo", "cập nhật", "giữ nguyên")

COURSE_TEXT = {"course_structure": ("structure", "Cấu trúc", 30), "prerequisites": ("prereq", "Học phần tiên quyết", 255),
               "managing_unit": ("unit", "Đơn vị quản lý", 150), "description": ("desc", "Mô tả", 60000)}
COURSE_LABELS = {"course_name": "tên môn", "credits": "số tín chỉ", "credits_theory": "TC lý thuyết", "credits_practice": "TC thực hành",
                 "course_structure": "cấu trúc", "prerequisites": "tiên quyết", "description": "mô tả", "managing_unit": "đơn vị quản lý",
                 "clo_target_pct": "chỉ tiêu CĐR"}

THIN = Side(style="thin", color="BBBBBB")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
HEAD = PatternFill("solid", fgColor="DCE6F1")
AUTO = PatternFill("solid", fgColor="F2F2F2")


def differs(old, new) -> bool:
    if old is None:
        return True
    if isinstance(new, (int, float)):
        return float(old) != float(new)
    return squash(old) != squash(new)


class ImportFileError(ValueError):
    pass


class RowError(ValueError):
    pass


def fold(s) -> str:
    s = unicodedata.normalize("NFD", str(s or "")).replace("đ", "d").replace("Đ", "D")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def cell_text(v, multiline: bool = False) -> str:
    if v is None or isinstance(v, bool):
        return ""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    if isinstance(v, datetime):
        return v.isoformat(sep=" ")
    s = unicodedata.normalize("NFC", str(v))
    return s.replace("\r\n", "\n").strip() if multiline else " ".join(s.split())


def squash(s) -> str:
    return " ".join(unicodedata.normalize("NFC", str(s if s is not None else "")).split())


def to_int(s: str, label: str, lo: int, hi: int) -> int | None:
    if not s:
        return None
    try:
        d = Decimal(s.replace(",", "."))
    except InvalidOperation:
        raise RowError(f"{label} '{s}' không phải là số")
    if d != d.to_integral_value() or not lo <= d <= hi:
        raise RowError(f"{label} phải là số nguyên từ {lo} đến {hi} (đang là '{s}')")
    return int(d)


def to_pct(s: str) -> float | None:
    if not s:
        return None
    try:
        d = float(s.replace(",", ".").rstrip("%"))
    except ValueError:
        raise RowError(f"Chỉ tiêu CĐR '{s}' không phải là số")
    if not 0 <= d <= 100:
        raise RowError("Chỉ tiêu CĐR phải từ 0 đến 100")
    return d


def year_of(s: str) -> str:
    if not s:
        raise RowError("Thiếu Năm học")
    m = re.fullmatch(r"(\d{4}|\d{2})\s*[-/–]\s*(\d{4}|\d{2})", s) if s else None
    if m:
        a, b = (int(x) + (2000 if len(x) == 2 else 0) for x in m.groups())
    elif s and re.fullmatch(r"\d{4}", s):
        a = int(s); b = a + 1
    else:
        raise RowError(f"Năm học '{s}' không hợp lệ (dạng 2026-2027)")
    if b != a + 1:
        raise RowError(f"Năm học '{s}' không hợp lệ: năm sau phải là năm trước + 1 (VD 2026-2027)")
    return f"{a}-{b}"


def term_of(s: str) -> int:
    if not s:
        raise RowError("Thiếu Học kỳ")
    t = TERMS.get(fold(s))
    if not t:
        raise RowError(f"Học kỳ '{s}' không hợp lệ (nhập 1, 2 hoặc 3; 3 là học kỳ hè)")
    return t


def sheet_for(wb, key: str):
    names = {fold(ws.title): ws for ws in wb.worksheets}
    _, aliases, _ = SHEETS[key]
    for n in (fold(SHEETS[key][0]), *aliases):
        if n in names:
            return names[n]
    return None


def read_sheet(ws, key: str) -> list[tuple[int, dict]]:
    cols = SHEETS[key][2]
    names = {k: (fold(label), *aliases) for k, label, aliases, _ in cols}
    need = set(REQUIRED[key])
    for r in range(1, min(ws.max_row, 15) + 1):
        heads = [fold(cell_text(c.value)) for c in ws[r]]
        idx: dict[str, int] = {}
        for k, accepted in names.items():
            i = next((i for i, h in enumerate(heads) if h in accepted and i not in idx.values()), None)
            if i is not None:
                idx[k] = i
        if not need <= set(idx):
            continue
        if key in NEED_LECTURER and not ({"lec_code", "lec_name", "all"} & set(idx)):
            raise ImportFileError(f"Sheet \"{SHEETS[key][0]}\" thiếu cột Mã GV (hoặc Họ tên GV)")
        rows = []
        for rr in range(r + 1, ws.max_row + 1):
            first = next((v for v in (cell_text(c.value) for c in ws[rr]) if v), "")
            if not first or first.startswith("#"):
                continue
            rows.append((rr, {k: cell_text(ws.cell(rr, i + 1).value, k == "desc") for k, i in idx.items()}))
            if len(rows) > MAX_ROWS:
                raise ImportFileError(f"Sheet \"{SHEETS[key][0]}\" có hơn {MAX_ROWS} dòng – hãy chia nhỏ file")
        return rows
    labels = ", ".join(f'"{c[1]}"' for c in cols if c[0] in need)
    raise ImportFileError(f"Sheet \"{SHEETS[key][0]}\" không có dòng tiêu đề chứa các cột bắt buộc: {labels}")


def scope_keys(scope: str) -> tuple[str, ...]:
    if scope not in SCOPES:
        raise ImportFileError("Loại nhập không hợp lệ: " + ", ".join(SCOPES))
    return SCOPES[scope][1]


def read_book(data: bytes, scope: str) -> dict[str, list[tuple[int, dict]]]:
    keys = scope_keys(scope)
    try:
        wb = load_workbook(io.BytesIO(data), data_only=True)
    except Exception as ex:
        raise ImportFileError(f"Không đọc được file Excel (.xlsx): {ex}")
    strange = [SHEETS[k][0] for k in ORDER if k not in keys and sheet_for(wb, k) is not None]
    if strange:
        raise ImportFileError(f"File có sheet \"{', '.join(strange)}\" thuộc mục nhập khác – mỗi mục dùng file mẫu riêng, "
                              f"mục \"{SCOPES[scope][0]}\" đọc: " + ", ".join(SHEETS[k][0] for k in keys))
    out = {}
    for key in keys:
        ws = sheet_for(wb, key)
        if ws is not None:
            out[key] = read_sheet(ws, key)
    if not out:
        raise ImportFileError("File không có sheet đúng tên: " + ", ".join(f'"{SHEETS[k][0]}"' for k in keys))
    return out


class Run:
    def __init__(self, db: Session, apply: bool = False):
        self.db = db
        self.apply = apply
        self.accounts: list[dict] = []
        self.head_accounts: list[dict] = []
        self.rows: list[dict] = []
        self.errors: list[dict] = []
        self.counts = {k: {a: 0 for a in (*ACTIONS, "lỗi")} for k in ORDER}
        self.lecs = {l.lecturer_code.upper(): l for l in db.query(Lecturer).all()}
        self.courses = {c.course_code.upper(): c for c in db.query(Course).all()}
        self.students = {s.student_code.upper(): s for s in db.query(Student).all()}
        self.programs = {p.code.upper(): p for p in db.query(Program).all()}
        self.sems: dict[tuple[str, int], int] = {}
        self.new_sems: list[str] = []
        self.seen: dict[str, set] = {k: set() for k in ORDER}
        self.new_sections: list[int] = []
        self.lecturer_changed: list[int] = []
        self.pi_scopes: set[tuple[int, int]] = set()
        self.new_courses: list[str] = []
        self.unsynced: list[int] = []
        self.warnings: list[str] = []

    def warn(self, msg: str) -> None:
        if msg not in self.warnings:
            self.warnings.append(msg)

    def done(self, key: str, row: int, action: str, label: str, detail: str = ""):
        self.counts[key][action] += 1
        self.rows.append({"sheet": SHEETS[key][0], "key": key, "row": row, "action": action, "label": label, "detail": detail})

    def fail(self, key: str, row: int | None, msg: str):
        self.counts[key]["lỗi"] += 1
        self.errors.append({"sheet": SHEETS[key][0], "key": key, "row": row, "message": msg})

    def dup(self, key: str, ident) -> None:
        if ident in self.seen[key]:
            raise RowError("Dòng bị lặp trong file (trùng khóa với dòng phía trên)")
        self.seen[key].add(ident)

    def departments_sheet(self, rows):
        for row, v in rows:
            name = squash(v["name"])
            try:
                if not 2 <= len(name) <= 150:
                    raise RowError("Tên bộ môn cần 2–150 ký tự")
                self.dup("departments", fold(name))
                found = self.db.query(Department).filter_by(name=name).first()
                if not found:
                    self.db.add(Department(name=name))
                    self.db.flush()
                self.done("departments", row, "giữ nguyên" if found else "tạo", name)
            except RowError as ex:
                self.fail("departments", row, str(ex))

    def required_department(self, value: str) -> Department:
        if not value:
            raise RowError("Thiếu tên bộ môn")
        return departments.resolve(self.db, value)

    def department_heads_sheet(self, rows):
        for row, v in rows:
            username, name = v["username"].strip().lower(), squash(v["name"])
            try:
                self.dup("department_heads", username)
                department = self.required_department(v["department"])
                user = self.db.query(User).filter_by(username=username).first()
                if user:
                    assignment = self.db.get(DepartmentHead, user.id)
                    if (user.role != "department_head" or not assignment
                            or assignment.department_id != department.id or user.full_name != name):
                        raise RowError("Tài khoản đã tồn tại với vai trò hoặc phân công khác. Kiểm tra tại mục Bộ môn và phân quyền.")
                    action = "giữ nguyên"
                else:
                    user, password = accounts.new_department_head(self.db, department.id, username, name, dry=not self.apply)
                    self.head_accounts.append({"username": username, "full_name": name, "department": department.name,
                                               "password": password})
                    action = "tạo"
                self.done("department_heads", row, action, username, department.name)
            except ValueError as ex:
                self.fail("department_heads", row, str(ex))

    def department_courses_sheet(self, rows):
        for row, v in rows:
            try:
                self.dup("department_courses", v["code"].upper())
                department = self.required_department(v["department"])
                course = self.course(v["code"])
                changed = course.department_id != department.id
                previous = self.db.get(Department, course.department_id) if course.department_id else None
                course.department_id = department.id
                detail = f"{previous.name if previous else 'Chưa gán'} → {department.name}" if changed else department.name
                self.done("department_courses", row, "cập nhật" if changed else "giữ nguyên", course.course_code, detail)
            except ValueError as ex:
                self.fail("department_courses", row, str(ex))

    def department_lecturers_sheet(self, rows):
        for row, v in rows:
            try:
                code, name = v["code"].strip(), squash(v["name"])
                if not re.fullmatch(r"[A-Za-z0-9._-]{2,20}", code) or not 2 <= len(name) <= 100:
                    raise RowError("Kiểm tra mã giảng viên và họ tên")
                self.dup("department_lecturers", code.upper())
                department = self.required_department(v["department"])
                email = accounts.clean_email(v["email"])
                if not email:
                    raise RowError("Thiếu email định danh để Trưởng bộ môn cấp tài khoản")
                self.dup("department_lecturers", ("email", email.casefold()))
                lecturer = self.lecs.get(code.upper())
                owner = self.db.query(User).filter_by(email=email).first()
                if owner and (not lecturer or lecturer.user_id != owner.id):
                    raise RowError("Email định danh đã gắn với một tài khoản khác")
                if lecturer is None:
                    lecturer = Lecturer(lecturer_code=code, full_name=name)
                    self.db.add(lecturer)
                    self.lecs[code.upper()] = lecturer
                    action = "tạo"
                else:
                    if fold(lecturer.full_name) != fold(name):
                        raise RowError("Họ tên không khớp mã giảng viên đã có")
                    if lecturer.user_id and (lecturer.user.email or "").casefold() != email.casefold():
                        raise RowError("Email không khớp tài khoản đã có. Đổi email tại mục Giảng viên và tài khoản.")
                    action = "cập nhật" if lecturer.department_id != department.id or lecturer.contact_email != email else "giữ nguyên"
                lecturer.department, lecturer.department_id, lecturer.contact_email = department.name, department.id, email
                self.done("department_lecturers", row, action, code, department.name)
            except ValueError as ex:
                self.fail("department_lecturers", row, str(ex))

    def lecturer(self, code: str, name: str, create: dict | None = None) -> Lecturer:
        shown = name and not name.startswith("⚠")
        if code:
            l = self.lecs.get(code.upper())
            if not l:
                if create is not None and shown:
                    return self.new_lecturer(code, name, self.program_ids(create.get("programs", "")), create.get("email", ""))
                raise RowError(f"Mã GV '{code}' chưa có – thêm giảng viên ở mục nhập \"Giảng viên\" trước, sửa mã, "
                               "hoặc (ở mục Phân công giảng dạy) điền Họ tên GV để hệ thống tạo giảng viên mới")
            if shown and fold(name) != fold(l.full_name):
                raise RowError(f"Mã GV {l.lecturer_code} là \"{l.full_name}\", không phải \"{name}\" – xóa cột Họ tên GV hoặc sửa lại cho khớp")
            if create is not None and create.get("email"):
                self.account(l, create["email"])
            if create is not None and create.get("programs"):
                accounts.add_programs(self.db, l, self.program_ids(create["programs"]))
            return l
        if name:
            hit = [l for l in self.lecs.values() if fold(l.full_name) == fold(name)]
            if not hit:
                raise RowError(f"Không có giảng viên tên \"{name}\" – nhập Mã GV, hoặc thêm giảng viên ở mục nhập \"Giảng viên\" trước")
            if len(hit) > 1:
                raise RowError(f"Có {len(hit)} giảng viên cùng tên \"{name}\" ({', '.join(l.lecturer_code for l in hit)}) – hãy nhập Mã GV")
            return hit[0]
        raise RowError("Thiếu giảng viên (nhập Mã GV hoặc Họ tên GV)")

    def mail(self, email: str) -> str | None:
        try:
            return accounts.clean_email(email)
        except accounts.AccountError as ex:
            raise RowError(str(ex))

    def account(self, lec: Lecturer, email: str = "") -> str:
        try:
            u, pw, how = accounts.ensure_account(self.db, lec, email, dry=not self.apply)
        except accounts.AccountError as ex:
            raise RowError(str(ex))
        if pw and u.id not in {a["user_id"] for a in self.accounts}:
            self.accounts.append({"user_id": u.id, "lecturer_code": lec.lecturer_code, "full_name": lec.full_name, "username": u.username,
                                  "password": pw if self.apply else ""})
        return f"{how} tài khoản {u.username}" if how != "đã có" else ""

    def department(self, raw: str) -> str | None:
        try:
            dept = departments.resolve(self.db, raw)
            return dept.name if dept else None
        except ValueError as ex:
            raise RowError(str(ex))

    def program_ids(self, raw: str) -> list[int]:
        out = []
        for pc in (p.strip() for p in re.split(r"[,;]", raw or "") if p.strip()):
            p = self.programs.get(pc.upper())
            if not p:
                raise RowError(f"Mã CTĐT '{pc}' chưa có trong hệ thống")
            if p.id not in out:
                out.append(p.id)
        return out

    def new_lecturer(self, code: str, name: str, program_ids: list[int], email: str, department: str | None = None) -> Lecturer:
        if len(code) > 20 or len(name) > 100:
            raise RowError("Mã GV tối đa 20 ký tự, họ tên 100")
        dept = departments.resolve(self.db, department)
        l = Lecturer(lecturer_code=code, full_name=name, department=department, department_id=dept.id if dept else None)
        self.db.add(l); self.db.flush()
        accounts.add_programs(self.db, l, program_ids)
        if not department and not program_ids:
            self.warn(f"Giảng viên {code} chưa có bộ môn – chọn ở mục Giảng viên và tài khoản")
        self.lecs[code.upper()] = l
        self.account(l, email)
        return l

    def course(self, code: str, name: str = "", credits: str = "", create: bool = False) -> Course:
        if not code:
            raise RowError("Thiếu Mã môn")
        shown = name and not name.startswith("⚠")
        c = self.courses.get(code.upper())
        if not c:
            if create and (shown or credits):
                nm = name if shown else code
                if len(code) > 20 or len(nm) > 255:
                    raise RowError("Mã môn tối đa 20 ký tự, tên môn 255")
                cr = to_int(credits, "Số tín chỉ", 1, 20) if credits else None
                if cr is None:
                    cr = 3
                    self.warn(f"Môn {code}: để trống Số tín chỉ nên tạm đặt 3 – chỉnh lại ở mục Học phần")
                if not shown:
                    self.warn(f"Môn {code}: để trống Tên môn nên tạm lấy mã làm tên – chỉnh lại ở mục Học phần")
                c = Course(course_code=code, course_name=nm, credits=cr, clo_target_pct=75, managing_unit=FACULTY_UNIT)
                self.db.add(c); self.db.flush()
                self.courses[code.upper()] = c
                self.link_programs(c, list(self.programs.values()))
                self.new_courses.append(f"{code} – {nm}")
                return c
            raise RowError(f"Mã môn '{code}' chưa có – thêm môn ở mục nhập \"Môn học\" trước, sửa mã, "
                           "hoặc (ở mục Phân công giảng dạy) điền Tên môn hoặc Số tín chỉ để hệ thống tạo môn mới")
        if create and shown and fold(name) != fold(c.course_name):
            raise RowError(f"Mã môn {c.course_code} là \"{c.course_name}\", không phải \"{name}\" – xóa cột Tên môn hoặc sửa lại cho khớp")
        return c

    def semester(self, year: str, term: str) -> tuple[int, str]:
        y, t = year_of(year), term_of(term)
        if (y, t) not in self.sems:
            sid, created = ensure_semester(self.db, y, t)
            self.sems[(y, t)] = sid
            if created:
                self.new_sems.append(semester_name(y, t))
        return self.sems[(y, t)], semester_name(y, t)

    def lecturers_sheet(self, rows):
        for r, v in rows:
            try:
                code, name, email = v["code"], v["name"], v.get("email", "")
                known = self.lecs.get((code or "").upper())
                raw_dep = (v.get("department", "") or "").strip()
                dep = known.department if known and raw_dep and raw_dep == (known.department or "") else self.department(raw_dep)
                if not code or not name:
                    raise RowError("Thiếu Mã GV hoặc Họ và tên")
                if len(code) > 20 or len(name) > 100:
                    raise RowError("Mã GV tối đa 20 ký tự, họ tên 100")
                self.dup("lecturers", code.upper())
                cur = self.lecs.get(code.upper())
                label = f"{code} – {name}"
                if not cur:
                    cur = self.new_lecturer(code, name, [], email, dep)
                    u = self.db.get(User, cur.user_id)
                    self.done("lecturers", r, "tạo", label, f"tài khoản {u.username}")
                    continue
                ch = []
                if cur.full_name != name:
                    ch.append(f"tên \"{cur.full_name}\" → \"{name}\""); cur.full_name = name
                    if cur.user_id:
                        self.db.get(User, cur.user_id).full_name = name
                if dep and cur.department != dep:
                    ch.append(f"bộ môn \"{cur.department or ''}\" → \"{dep}\"")
                    dept = departments.resolve(self.db, dep)
                    cur.department, cur.department_id = dep, dept.id if dept else None
                if cur.user_id and email:
                    u = self.db.get(User, cur.user_id)
                    try:
                        if accounts.set_email(self.db, u, email):
                            if cur.moodle_identity_verified is not None:
                                cur.moodle_identity_verified = False
                            ch.append("email")
                    except accounts.AccountError as ex:
                        raise RowError(str(ex))
                note = self.account(cur, email)
                if note:
                    ch.append(note)
                self.done("lecturers", r, "cập nhật" if ch else "giữ nguyên", label, "; ".join(ch))
            except RowError as ex:
                self.fail("lecturers", r, str(ex))

    def courses_sheet(self, rows):
        for r, v in rows:
            try:
                code, name = v["code"], v.get("name", "")
                if not code:
                    raise RowError("Thiếu Mã môn")
                if len(code) > 20 or len(name) > 255:
                    raise RowError("Mã môn tối đa 20 ký tự, tên môn 255")
                self.dup("courses", code.upper())
                f = {"course_name": name or None, "credits": to_int(v.get("credits", ""), "Số tín chỉ", 1, 20),
                     "credits_theory": to_int(v.get("theory", ""), "TC lý thuyết", 0, 20),
                     "credits_practice": to_int(v.get("practice", ""), "TC thực hành", 0, 20), "clo_target_pct": to_pct(v.get("target", ""))}
                for attr, (col, label, mx) in COURSE_TEXT.items():
                    s = v.get(col, "")
                    if len(s) > mx:
                        raise RowError(f"Cột \"{label}\" quá dài (tối đa {mx} ký tự)")
                    f[attr] = s or None
                progs = []
                for pc in (p.strip() for p in re.split(r"[,;]", v.get("programs", "")) if p.strip()):
                    p = self.programs.get(pc.upper())
                    if not p:
                        raise RowError(f"Mã CTĐT '{pc}' không tồn tại")
                    progs.append(p)
                cur = self.courses.get(code.upper())
                label = f"{code} – {name}"
                if not cur:
                    if f["course_name"] is None:
                        f["course_name"] = code
                        self.warn(f"Môn {code}: để trống Tên môn nên tạm lấy mã làm tên – chỉnh lại ở mục Học phần")
                    if f["credits"] is None:
                        f["credits"] = 3
                        self.warn(f"Môn {code}: để trống Số tín chỉ nên tạm đặt 3 – chỉnh lại ở mục Học phần")
                    cur = Course(course_code=code, **{k: x for k, x in f.items() if x is not None})
                    if cur.clo_target_pct is None:
                        cur.clo_target_pct = 75
                    if cur.managing_unit is None:
                        cur.managing_unit = FACULTY_UNIT
                    self.db.add(cur); self.db.flush()
                    self.courses[code.upper()] = cur
                    self.link_programs(cur, progs or list(self.programs.values()))
                    self.done("courses", r, "tạo", label, f"{cur.credits} tín chỉ · " + (f"CTĐT {', '.join(p.code for p in progs)}" if progs else "gắn vào mọi CTĐT"))
                    continue
                ch = []
                for attr, new in f.items():
                    if new is not None and differs(getattr(cur, attr), new):
                        ch.append(COURSE_LABELS[attr]); setattr(cur, attr, new)
                added = self.link_programs(cur, progs)
                if added:
                    ch.append(f"gắn thêm {added} CTĐT")
                self.done("courses", r, "cập nhật" if ch else "giữ nguyên", label, "đổi: " + ", ".join(ch) if ch else "")
            except RowError as ex:
                self.fail("courses", r, str(ex))

    def link_programs(self, course: Course, progs: list[Program]) -> int:
        return sum(self.db.execute(text("INSERT IGNORE INTO program_courses (program_id, course_id) VALUES (:p, :c)"),
                                   {"p": p.id, "c": course.id}).rowcount for p in progs)

    def sections_sheet(self, rows):
        for r, v in rows:
            try:
                code, count = v.get("code", ""), v.get("count", "")
                if code and count:
                    raise RowError("Chỉ điền Mã lớp HP (một lớp) hoặc Số lớp (tạo nhiều lớp), không điền cả hai")
                if not code and not count:
                    raise RowError("Thiếu Mã lớp HP (hoặc điền Số lớp để hệ thống tự đặt mã)")
                n = to_int(count, "Số lớp", 1, 60) if count else None
                if code and (len(code) < 2 or len(code) > 30):
                    raise RowError("Mã lớp HP phải từ 2 đến 30 ký tự")
                course = self.course(v["course"], v.get("course_name", ""), v.get("credits", ""), create=True)
                lec = self.lecturer(v.get("lec_code", ""), v.get("lec_name", ""), {"email": v.get("email", ""), "programs": v.get("programs", "")})
                sid, sname = self.semester(v["year"], v["term"])
                if code:
                    self.dup("sections", (sid, code.upper()))
                    self.section_row(r, code, course, lec, sid, sname)
                    continue
                mine = self.db.query(ClassSection).filter_by(semester_id=sid, course_id=course.id, lecturer_id=lec.id).order_by(ClassSection.section_code).all()
                codes = self.next_codes(course, sid, n - len(mine))
                if any(len(c) > 30 for c in codes):
                    raise RowError("Mã lớp tự đặt vượt 30 ký tự – dùng cột Mã lớp HP để tự đặt mã ngắn hơn")
                for c in [cs.section_code for cs in mine] + codes:
                    self.dup("sections", (sid, c.upper()))
                for c in [cs.section_code for cs in mine] + codes:
                    self.section_row(r, c, course, lec, sid, sname)
            except RowError as ex:
                self.fail("sections", r, str(ex))

    def next_codes(self, course: Course, sid: int, need: int) -> list[str]:
        if need <= 0:
            return []
        prefix = f"{course.course_code}_"
        taken = {c.upper() for (c,) in self.db.query(ClassSection.section_code).filter(ClassSection.semester_id == sid)}
        used = [int(c[len(prefix):]) for c in taken if c.startswith(prefix.upper()) and c[len(prefix):].isdigit()]
        i, out = max(used, default=0), []
        while len(out) < need:
            i += 1
            c = f"{prefix}{i:02d}"
            if c.upper() not in taken:
                out.append(c)
        return out

    def section_row(self, r: int, code: str, course: Course, lec: Lecturer, sid: int, sname: str):
        label = f"{code} · {course.course_code} · {sname} · {lec.lecturer_code} {lec.full_name}"
        cs = self.db.query(ClassSection).filter_by(semester_id=sid, section_code=code).first()
        if not cs:
            cs = ClassSection(course_id=course.id, semester_id=sid, lecturer_id=lec.id, section_code=code)
            self.db.add(cs); self.db.flush()
            self.new_sections.append(cs.id)
            self.done("sections", r, "tạo", label)
            return
        ch = []
        if cs.course_id != course.id:
            if self.db.execute(text("SELECT COUNT(*) FROM exams WHERE class_section_id=:c"), {"c": cs.id}).scalar():
                raise RowError(f"Lớp {code} đã có bài kiểm tra – không đổi được môn học")
            ch.append("môn học"); cs.course_id = course.id
        if cs.lecturer_id != lec.id:
            ch.append(f"giảng viên → {lec.lecturer_code}"); cs.lecturer_id = lec.id
            self.lecturer_changed.append(cs.id)
        elif not cs.moodle_course_id:
            self.unsynced.append(cs.id)
        self.done("sections", r, "cập nhật" if ch else "giữ nguyên", label, "đổi: " + ", ".join(ch) if ch else "")

    def assignments_sheet(self, rows):
        for r, v in rows:
            try:
                course = self.course(v["course"])
                every = fold(v.get("all", "")) in ALL_MARK
                has_lec = bool(v.get("lec_code") or v.get("lec_name"))
                if every and has_lec:
                    raise RowError("Chọn một giảng viên hoặc \"Tất cả GV hướng dẫn\" (không chọn cả hai)")
                if not every and not has_lec:
                    raise RowError("Thiếu giảng viên (nhập Mã GV, hoặc đánh dấu x ở cột Tất cả GV hướng dẫn)")
                lec = None if every else self.lecturer(v.get("lec_code", ""), v.get("lec_name", ""))
                sid, sname = self.semester(v["year"], v["term"])
                self.dup("assignments", (sid, course.id, lec.id if lec else 0))
                note = v.get("note", "")[:255]
                label = f"{course.course_code} · {sname} · " + (f"{lec.lecturer_code} {lec.full_name}" if lec else "Tất cả GV hướng dẫn")
                a = self.db.query(AssessmentAssignment).filter_by(semester_id=sid, course_id=course.id, lecturer_id=lec.id if lec else None).first()
                if not a:
                    self.db.add(AssessmentAssignment(semester_id=sid, course_id=course.id, lecturer_id=lec.id if lec else None,
                                                     all_supervisors=every, note=note or None))
                    self.db.flush()
                    self.done("assignments", r, "tạo", label)
                    continue
                changed = bool(note) and a.note != note
                if changed:
                    a.note = note
                self.done("assignments", r, "cập nhật" if changed else "giữ nguyên", label, "đổi ghi chú" if changed else "")
            except RowError as ex:
                self.fail("assignments", r, str(ex))

    def section(self, code: str, year: str, term: str) -> ClassSection:
        q = self.db.query(ClassSection).filter(ClassSection.section_code == code)
        if year or term:
            y, t = year_of(year), term_of(term)
            sid = self.db.execute(text("SELECT id FROM semesters WHERE academic_year=:y AND term=:t"), {"y": y, "t": t}).scalar()
            if not sid:
                raise RowError(f"Chưa có học kỳ {semester_name(y, t)} – sinh viên chỉ ghi danh vào lớp đã có; nhập lớp ở mục \"Phân công giảng dạy\" trước")
            q = q.filter(ClassSection.semester_id == sid)
        hit = q.all()
        if not hit:
            raise RowError(f"Lớp học phần '{code}' chưa có – thêm lớp ở mục nhập \"Phân công giảng dạy\" trước, hoặc sửa mã")
        if len(hit) > 1:
            raise RowError(f"Mã lớp '{code}' có ở nhiều học kỳ – nhập thêm Năm học và Học kỳ")
        return hit[0]

    def students_sheet(self, rows):
        for r, v in rows:
            try:
                code, name, cls = v["code"], v.get("name", ""), v.get("cls", "")
                if len(code) > 100 or len(name) > 100 or len(cls) > 50:
                    raise RowError("MSSV tối đa 100 ký tự, họ tên 100, lớp sinh hoạt 50")
                cs = self.section(v["section"], v.get("year", ""), v.get("term", "")) if v.get("section") else None
                if not cs and (v.get("year") or v.get("term")):
                    raise RowError("Có Năm học/Học kỳ nhưng thiếu Mã lớp HP")
                self.dup("students", (code.upper(), cs.id if cs else 0))
                st = self.students.get(code.upper())
                ch = []
                if not st:
                    st = Student(student_code=code, full_name=name or code, class_name=cls or None)
                    self.db.add(st); self.db.flush()
                    self.students[code.upper()] = st
                    ch.append("sinh viên mới")
                else:
                    if name and st.full_name != name:
                        ch.append(f"tên \"{st.full_name}\" → \"{name}\""); st.full_name = name
                    if cls and st.class_name != cls:
                        ch.append(f"lớp SH \"{st.class_name or ''}\" → \"{cls}\""); st.class_name = cls
                new_student = "sinh viên mới" in ch
                if v.get("program"):
                    prog = self.programs.get(v["program"].upper())
                    if not prog:
                        raise RowError(f"Mã CTĐT '{v['program']}' chưa có trong hệ thống")
                    if cs and not self.db.execute(text("SELECT 1 FROM program_courses WHERE program_id=:p AND course_id=:c"),
                                                  {"p": prog.id, "c": cs.course_id}).scalar():
                        raise RowError(f"Môn của lớp {cs.section_code} không thuộc CTĐT {prog.code}")
                    if st.program_id != prog.id:
                        ch.append(f"CTĐT → {prog.code}"); st.program_id = prog.id
                        self.pi_scopes.update(self.db.execute(text("SELECT DISTINCT cs.course_id, cs.semester_id FROM enrollments e JOIN class_sections cs ON cs.id=e.class_section_id WHERE e.student_id=:s"), {"s": st.id}).all())
                        if cs:
                            self.pi_scopes.add((cs.course_id, cs.semester_id))
                if cs:
                    en = self.db.get(Enrollment, (cs.id, st.id))
                    if not en:
                        self.db.add(Enrollment(class_section_id=cs.id, student_id=st.id)); ch.append(f"thêm vào lớp {cs.section_code}")
                    elif en.status != "active":
                        en.status = "active"; ch.append(f"đăng ký lại lớp {cs.section_code}")
                self.done("students", r, "tạo" if new_student else "cập nhật" if ch else "giữ nguyên", f"{code} – {st.full_name}", "; ".join(ch))
            except RowError as ex:
                self.fail("students", r, str(ex))


def students_from_csv(raw: bytes) -> list[dict]:
    for enc in ("utf-8-sig", "cp1258", "cp1252"):
        try:
            content = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ImportFileError("Không đọc được bảng mã của file – hãy lưu file CSV dạng UTF-8")
    content = unicodedata.normalize("NFC", content)
    first = content.splitlines()[0] if content.strip() else ""
    reader = csv.DictReader(io.StringIO(content), delimiter=";" if first.count(";") > first.count(",") else ",")
    if not reader.fieldnames or "student_code" not in [f.strip() for f in reader.fieldnames]:
        raise ImportFileError("File thiếu cột student_code (cần: student_code, full_name, class_name)")
    return [{k: (r.get(k) or "").strip() for k in ("student_code", "full_name", "class_name", "program_code")}
            for r in ({(k or "").strip(): v for k, v in row.items()} for row in reader)]


def read_students(data: bytes) -> list[dict]:
    try:
        wb = load_workbook(io.BytesIO(data), data_only=True)
    except Exception as ex:
        raise ImportFileError(f"Không đọc được file Excel (.xlsx): {ex}")
    ws = sheet_for(wb, "students") or wb.worksheets[0]
    return [{"student_code": v["code"], "full_name": v.get("name", ""), "class_name": v.get("cls", "")} for _, v in read_sheet(ws, "students")]


def students_template() -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = SHEETS["students"][0]
    cols = SHEETS["students"][2][:3]
    _head(ws, [c[1] for c in cols], [c[3] for c in cols])
    ws.append(["#23110001", "# Ví dụ: Nguyễn Văn A (dòng bắt đầu bằng # bị bỏ qua)", "231101A"])
    _style(ws, 2, len(cols))
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def run_import(db: Session, data: bytes, apply: bool, scope: str) -> dict:
    book = read_book(data, scope)
    run = Run(db, apply)
    try:
        for key in ORDER:
            if key in book:
                getattr(run, f"{key}_sheet")(book[key])
        if run.errors or not apply:
            db.rollback()
        else:
            db.commit()
            if run.pi_scopes:
                from . import results
                for course_id, semester_id in sorted(run.pi_scopes):
                    results.recompute_pi_plans(db, course_id=course_id, semester_id=semester_id)
    except SQLAlchemyError as ex:
        db.rollback()
        run.errors.append({"sheet": "", "key": "", "row": None, "message": f"Lỗi cơ sở dữ liệu: {str(getattr(ex, 'orig', ex))[:300]}"})
    ok = not run.errors
    changes = sum(c[a] for c in run.counts.values() for a in ("tạo", "cập nhật"))
    return {"ok": ok, "applied": ok and apply, "dry_run": not apply, "scope": scope, "sheets": [SHEETS[k][0] for k in ORDER if k in book],
            "counts": {SHEETS[k][0]: run.counts[k] for k in ORDER if k in book}, "changes": changes if ok else 0,
            "errors": run.errors[:500], "n_errors": len(run.errors), "rows": run.rows[:SHOWN_ROWS], "truncated": len(run.rows) > SHOWN_ROWS,
            "new_semesters": run.new_sems if ok else [], "new_section_ids": run.new_sections if ok and apply else [],
            "lecturer_changed_ids": run.lecturer_changed if ok and apply else [],
            "unsynced_section_ids": run.unsynced if ok and apply else [], "n_unsynced_sections": len(set(run.unsynced)) if ok else 0,
            "new_courses": run.new_courses if ok else [], "warnings": run.warnings if ok else [], "new_accounts": len(run.accounts) if ok else 0,
            "accounts": run.accounts if ok and apply else [], "new_head_accounts": len(run.head_accounts) if ok else 0,
            "head_accounts": run.head_accounts if ok and apply else []}


def _head(ws, titles: list[str], widths: list[int]):
    ws.append(titles)
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
        c = ws.cell(1, i)
        c.font = Font(bold=True); c.fill = HEAD; c.border = BOX
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
    ws.row_dimensions[1].height = 34
    ws.freeze_panes = "A2"


def _style(ws, last: int, ncols: int, auto_cols: tuple[int, ...] = ()):
    for row in ws.iter_rows(min_row=2, max_row=last, max_col=ncols):
        for c in row:
            c.border = BOX
            if c.column in auto_cols:
                c.fill = AUTO


COMMON = [
    "• Dòng 1 của sheet là tiêu đề, giữ nguyên tên cột. Mỗi dòng dưới là một bản ghi. Dòng trống hoặc dòng bắt đầu bằng # bị bỏ qua.",
    "• Cách làm: điền file → vào menu \"Nhập từ Excel\", chọn đúng mục → chọn file → xem trước → bấm \"Nhập vào hệ thống\".",
    "• Nhập lại dòng đã có thì cập nhật (nếu có thay đổi) chứ không tạo trùng.",
    "• Có dù chỉ một dòng lỗi thì KHÔNG lưu gì cả; sửa theo danh sách lỗi (có số dòng) rồi chọn lại file.",
]
GUIDE = {
    "lecturer_profiles": ["NHẬP HỒ SƠ GIẢNG VIÊN CHỜ CẤP TÀI KHOẢN",
        "Điền mã giảng viên, họ tên, bộ môn đã có và email định danh.",
        "Chỉ chuẩn bị hồ sơ. Trưởng bộ môn cấp tài khoản sau, theo phạm vi được giao."],
    "departments": ["KHỞI TẠO PHÂN QUYỀN BỘ MÔN",
        "Khai tên bộ môn trước. Sau đó khai tài khoản Trưởng bộ môn, học phần đã có và hồ sơ giảng viên.",
        "Mật khẩu Trưởng bộ môn chỉ hiện một lần sau khi lưu. File không nhận mật khẩu hoặc vai trò quản trị.",
        "Hồ sơ giảng viên chỉ được tạo hoặc xác nhận bộ môn và email. Trưởng bộ môn cấp tài khoản sau. Bước nhập không gọi Moodle.",
        "Bỏ qua sheet chưa dùng. Học phần mới nhập tại chức năng Học phần trước khi gán bộ môn."],
    "all": ["FILE TỔNG: GIẢNG VIÊN, MÔN HỌC, LỚP HỌC PHẦN, PHÂN CÔNG ĐÁNH GIÁ VÀ SINH VIÊN TRONG MỘT FILE", "",
        "Sheet nào cần thì điền, sheet nào chưa dùng cứ để trống hoặc xóa đi. Hệ thống đọc theo thứ tự Giảng viên → Môn học → Lớp học phần → Phân công → Sinh viên, nên dòng ở sheet sau dùng được dữ liệu vừa khai ở sheet trước trong cùng file (cột tự hiện của sheet Lớp học phần tra trực tiếp từ sheet Giảng viên và Môn học).",
        "Chọn file xong hệ thống chỉ XEM TRƯỚC: liệt kê từng dòng sẽ tạo hoặc cập nhật, môn, giảng viên, học kỳ mới và các cảnh báo. Bạn duyệt lại rồi bấm \"Nhập vào hệ thống\" thì mới ghi; có dòng lỗi thì không ghi gì.",
        "Ô để trống thì hệ thống điền mặc định và báo ở mục cảnh báo để bạn sửa sau trên hệ thống: Số tín chỉ trống = 3, Tên môn trống = lấy Mã môn, Chỉ tiêu đạt CĐR = 75%, Đơn vị quản lý = Khoa Công nghệ Thông tin, Mã CTĐT và Email giảng viên trống = chưa gắn CTĐT, chưa có email (có cảnh báo). Chỉ bắt buộc: Mã GV và Họ tên (sheet Giảng viên); Mã môn (sheet Môn học); Mã môn, Năm học, Học kỳ và giảng viên (sheet Lớp học phần); MSSV (sheet Sinh viên).",
        "Lớp học phần: điền Mã lớp HP để tạo một lớp, hoặc để trống Mã lớp HP và điền Số lớp để hệ thống tự đặt mã <Mã môn>_01, _02… nối tiếp các lớp đã có (hai giảng viên cùng dạy một môn không bị trùng mã; nhập lại file không tạo thêm lớp). Môn hoặc giảng viên chưa khai ở sheet riêng vẫn khai được ngay tại dòng lớp: điền Tên môn (gõ đè công thức) hoặc Số tín chỉ cho môn mới; Mã GV + Họ tên GV cho giảng viên mới.",
        "Học kỳ chưa có thì hệ thống tạo kèm ngày mặc định và báo ở bước xem trước; kiểm kỹ Năm học để khỏi tạo nhầm. Năm học dạng 2026-2027, Học kỳ 1, 2 hoặc 3 (hè).",
        "Sau khi nhập: giảng viên mới được cấp tài khoản (mật khẩu tạm hiện một lần), mỗi lớp mới được tạo khóa học Moodle và ghi danh giảng viên làm giáo viên. Sinh viên chỉ ghi danh vào lớp đã có (ở sheet Lớp học phần hoặc trong hệ thống)."],
    "lecturers": ["NHẬP DANH SÁCH GIẢNG VIÊN", "",
        "Mỗi dòng một giảng viên: Mã GV (khóa), Họ và tên, Bộ môn (một trong: Công nghệ phần mềm, Hệ thống thông tin, Mạng và An ninh mạng, Trí tuệ nhân tạo; có thể để trống rồi chọn sau trên hệ thống), Email (không bắt buộc). Giảng viên đã có thì ô Bộ môn có giá trị sẽ cập nhật, ô trống giữ nguyên.",
        "Mỗi giảng viên được cấp tài khoản đăng nhập hệ thống với tên đăng nhập = Mã GV viết thường. Giảng viên chưa có tài khoản thì hệ thống tự tạo và hiện mật khẩu tạm MỘT LẦN sau khi nhập (hãy lưu lại để gửi cho giảng viên); đã có tài khoản thì giữ nguyên, chỉ cập nhật họ tên/email.",
        "Tên đăng nhập này cũng là tên đăng nhập của giảng viên trên Moodle: nếu Moodle đã có tài khoản trùng tên đăng nhập thì được dùng lại, chưa có thì tạo khi đồng bộ lớp.",
        "Giảng viên đã có thì cập nhật họ tên/bộ môn nếu khác. Sheet này đã điền sẵn giảng viên hiện có."],
    "courses": ["NHẬP DANH SÁCH MÔN HỌC", "",
        "Khóa: Mã môn. Môn mới bắt buộc có Mã môn, Tên môn, Số tín chỉ. Chỉ tiêu đạt CĐR để trống = 75%. Đơn vị quản lý để trống = Khoa Công nghệ Thông tin.",
        "Mã CTĐT (cách nhau dấu phẩy) để trống = gắn môn mới vào mọi chương trình đào tạo, giống khi thêm tay; môn đã có thì ô trống nghĩa là giữ nguyên.",
        "Với môn đã có, chỉ các ô có điền mới được cập nhật; ô để trống không xóa dữ liệu cũ."],
    "teaching": ["PHÂN CÔNG GIẢNG DẠY: GIẢNG VIÊN NÀO DẠY MÔN NÀO, LỚP HỌC PHẦN NÀO", "",
        "Mỗi dòng một lớp học phần: Mã lớp HP, Mã môn, Năm học, Học kỳ và giảng viên phụ trách. Khóa: (Học kỳ + Mã lớp HP).",
        "Giảng viên và môn học nên có sẵn (mục \"Giảng viên\", \"Môn học\"). Chưa có thì có thể tạo ngay tại đây: môn mới điền Mã môn + Tên môn (ô Tên môn gõ đè công thức) + Số tín chỉ; giảng viên mới điền Mã GV + Họ tên GV (gõ đè công thức) và tùy chọn Email GV, Mã CTĐT của GV. Giảng viên mới được cấp tài khoản tự động (mật khẩu tạm hiện sau khi nhập).",
        "Mở nhiều lớp một lần: để trống Mã lớp HP và điền Số lớp (VD 3) → Số lớp là tổng số lớp giảng viên đó dạy môn này trong học kỳ: hệ thống chỉ tạo phần còn thiếu, đánh mã nối tiếp <Mã môn>_NN sau các lớp đã có (kể cả lớp của giảng viên khác nên hai giảng viên cùng dạy một môn không bị trùng mã); nhập lại file không tạo thêm lớp. Điền Mã lớp HP thì chỉ tạo một lớp đúng mã đó; không điền cả hai.",
        "Sheet \"Tra cứu GV\" và \"Tra cứu môn\" chỉ để tham khảo, không nhập.",
        "Sau khi nhập, hệ thống tự tạo khóa học Moodle cho từng lớp, tạo hoặc dùng lại tài khoản Moodle của giảng viên và ghi danh họ làm giáo viên khóa học.",
        "Chọn giảng viên: nhập Mã GV (cột Họ tên tự hiện) hoặc để trống Mã GV và chọn Họ tên GV; trùng tên thì phải nhập mã.",
        "Năm học viết dạng 2026-2027 (chấp nhận 2026-27 hoặc 2026/2027; năm sau phải bằng năm trước + 1). Học kỳ chọn 1, 2 hoặc 3 (3 là học kỳ hè); cũng nhận HKI, HKII. Sheet \"Tra cứu học kỳ\" liệt kê các học kỳ đã có. Gõ một học kỳ chưa có thì hệ thống tạo mới kèm ngày mặc định và báo ở bước xem trước: kiểm kỹ để không tạo nhầm học kỳ do gõ sai năm.",
        "Đổi giảng viên của lớp đã có là cập nhật; lớp đã có bài kiểm tra thì không đổi được môn học."],
    "assessment": ["PHÂN CÔNG ĐÁNH GIÁ PI: AI CHỊU TRÁCH NHIỆM ĐO PI Ở MÔN NÀO", "",
        "Mỗi dòng: một môn, một học kỳ, một giảng viên. Khóa: (Học kỳ + Mã môn + Giảng viên). Việc này khác với phân công giảng dạy: nó quyết định ai nhập kết quả đo PI của môn.",
        "Môn tiểu luận/khóa luận không có giảng viên riêng: để trống Mã GV và đánh dấu x ở cột \"Tất cả GV hướng dẫn\".",
        "Giảng viên và môn phải có sẵn trong hệ thống. Sheet \"Tra cứu GV\" và \"Tra cứu môn\" chỉ để tham khảo, không nhập."],
    "students": ["NHẬP SINH VIÊN VÀ GHI DANH VÀO LỚP HỌC PHẦN", "",
        "Mỗi dòng: một sinh viên (MSSV, Họ và tên, Lớp sinh hoạt) và lớp học phần sinh viên đó học (Mã lớp HP). Sinh viên học nhiều lớp thì viết nhiều dòng.",
        "Lớp học phần phải có sẵn (nhập ở mục \"Phân công giảng dạy\" trước). Sheet \"Tra cứu lớp HP\" và \"Tra cứu học kỳ\" chỉ để tham khảo. Chỉ cần ghi Năm học + Học kỳ khi cùng một mã lớp có ở nhiều học kỳ; khi đó phải ghi cả hai cột. Học kỳ phải là học kỳ đã có lớp đó (sinh viên không tạo học kỳ mới).",
        "Mã CTĐT (không bắt buộc): chương trình đào tạo của sinh viên; dùng để tính PI/PLO đúng chương trình. Môn của lớp phải thuộc CTĐT đó; để trống thì giữ nguyên. Để trống Mã lớp HP thì chỉ tạo/cập nhật hồ sơ sinh viên, không ghi danh. Sinh viên đã có thì cập nhật tên/lớp sinh hoạt nếu khác.",
        "Sau khi nhập, vào trang lớp bấm nút đồng bộ Moodle để ghi danh sinh viên lên khóa học Moodle."],
}


def _ref_sheet(wb, title: str, header: list[str], rows: list, widths: list[int]) -> int:
    done = wb.__dict__.setdefault("_ref_done", {})
    if title in done:
        return done[title]
    ws = wb.create_sheet(title)
    _head(ws, header, widths)
    for r in rows:
        ws.append(list(r))
    _style(ws, max(len(rows) + 1, 2), len(header))
    done[title] = max(len(rows) + 1, 400)
    return done[title]


def _semester_support(wb, ws, db: Session, year_col: str, term_col: str, n: int):
    sems = db.execute(text("SELECT academic_year, term, name, start_date, end_date FROM semesters ORDER BY academic_year DESC, term DESC")).all()
    ns = _ref_sheet(wb, TERM_REF, ["Năm học", "Học kỳ", "Tên", "Bắt đầu", "Kết thúc"], sems, [12, 9, 16, 12, 12])
    years = list(dict.fromkeys(r[0] for r in sems))
    for r in range(2, n + 1):
        ws[f"{year_col}{r}"].number_format = "@"
    if years:
        dv = DataValidation(type="list", formula1='"' + ",".join(years[:20]) + '"', allow_blank=True, showErrorMessage=False)
        dv.add(f"{year_col}2:{year_col}{n}")
        ws.add_data_validation(dv)
    dv = DataValidation(type="list", formula1='"1,2,3"', allow_blank=True, errorTitle="Học kỳ", error="Nhập 1, 2 hoặc 3 (3 là học kỳ hè)")
    dv.add(f"{term_col}2:{term_col}{n}")
    ws.add_data_validation(dv)


def template_xlsx(db: Session, scope: str) -> bytes:
    keys = scope_keys(scope)
    inline = scope == "all"
    wb = Workbook()
    g = wb.active
    g.title = "Hướng dẫn"
    for line in [*GUIDE[scope], "", "Quy tắc chung", *COMMON]:
        g.append([line])
    g.column_dimensions["A"].width = 150
    g["A1"].font = Font(bold=True, size=13)

    for key in keys:
        _template_sheet(wb, db, key, inline)
    if scope in ("departments", "lecturer_profiles"):
        _ref_sheet(wb, "Tra cứu bộ môn", ["Tên bộ môn"], db.execute(text("SELECT name FROM departments ORDER BY name")).all(), [45])
    if scope == "departments":
        _ref_sheet(wb, COURSE_REF, ["Mã môn", "Tên học phần"],
                   db.execute(text("SELECT course_code, course_name FROM courses ORDER BY course_code")).all(), [18, 55])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _template_sheet(wb, db: Session, key: str, inline: bool) -> None:
    title, _, cols = SHEETS[key]
    ws = wb.create_sheet(title)
    _head(ws, [c[1] for c in cols], [c[3] for c in cols])

    if key in DEPARTMENT_ORDER:
        _style(ws, 2, len(cols))
        return

    if key == "lecturers":
        rows = db.execute(text("""SELECT l.lecturer_code, l.full_name,
                                  l.department, u.email FROM lecturers l
                                  LEFT JOIN users u ON u.id=l.user_id ORDER BY l.lecturer_code""")).all()
        for r in rows:
            ws.append(list(r))
        _style(ws, max(len(rows) + 1, 2), len(cols))
    elif key == "courses":
        rows = db.execute(text("""SELECT course_code, course_name, credits, credits_theory, credits_practice, course_structure, prerequisites,
                                         clo_target_pct, managing_unit, description FROM courses ORDER BY course_code""")).all()
        for c in rows:
            ws.append([c.course_code, c.course_name, c.credits, c.credits_theory, c.credits_practice, c.course_structure, c.prerequisites,
                       float(c.clo_target_pct) if c.clo_target_pct is not None else None, c.managing_unit, None, c.description])
        ws.append(["#NEWC101", "# Ví dụ: môn mới (dòng bắt đầu bằng # bị bỏ qua)", 3, 2, 1, "3(2:1:6)", "", 75, "", "", ""])
        _style(ws, len(rows) + 2, len(cols))
    elif key in ("sections", "assignments"):
        lecs = db.execute(text("SELECT lecturer_code, full_name FROM lecturers ORDER BY lecturer_code")).all()
        courses = db.execute(text("SELECT course_code, course_name FROM courses ORDER BY course_code")).all()
        if inline:
            lec_ref, course_ref, nl, nc = SHEETS["lecturers"][0], SHEETS["courses"][0], 2000, 2000
        else:
            lec_ref, course_ref = LEC_REF, COURSE_REF
            nl = _ref_sheet(wb, LEC_REF, ["Mã GV", "Họ và tên"], lecs, [14, 30])
            nc = _ref_sheet(wb, COURSE_REF, ["Mã môn", "Tên môn"], courses, [14, 36])
        if key == "sections":
            example, lec_col, lec_name, course_col, course_name, term_col = ["#BDES333877_01", "BDES333877", "", "2026-2027", 1, "GV001", "", "", "", "", ""], "F", "G", "B", "C", "E"
        else:
            example, lec_col, lec_name, course_col, course_name, term_col = ["#BDES333877", "", "2026-2027", 1, "GV001", "", "", "Đánh giá theo 7 CĐR"], "E", "F", "A", "B", "D"
        ws.append(example)
        n = 400
        for r in range(2, n + 1):
            ws[f"{course_name}{r}"] = f"=IF({course_col}{r}=\"\",\"\",IFERROR(VLOOKUP({course_col}{r},'{course_ref}'!$A$2:$B${nc},2,FALSE),\"⚠ chưa có mã môn này\"))"
            ws[f"{lec_name}{r}"] = f"=IF({lec_col}{r}=\"\",\"\",IFERROR(VLOOKUP({lec_col}{r},'{lec_ref}'!$A$2:$B${nl},2,FALSE),\"⚠ chưa có mã GV này\"))"
        _style(ws, n, len(cols), (ord(course_name) - 64, ord(lec_name) - 64))
        for col, formula in ((course_col, f"'{course_ref}'!$A$2:$A${nc}"), (lec_col, f"'{lec_ref}'!$A$2:$A${nl}"),
                             (lec_name, f"'{lec_ref}'!$B$2:$B${nl}")):
            dv = DataValidation(type="list", formula1=formula, allow_blank=True, showErrorMessage=False)
            dv.add(f"{col}2:{col}{n}")
            ws.add_data_validation(dv)
        year_col = "D" if key == "sections" else "C"
        _semester_support(wb, ws, db, year_col, term_col, n)
    else:
        secs = db.execute(text("""SELECT cs.section_code, c.course_code, s.academic_year, s.term
                                  FROM class_sections cs JOIN courses c ON c.id=cs.course_id JOIN semesters s ON s.id=cs.semester_id
                                  ORDER BY s.academic_year DESC, s.term DESC, cs.section_code""")).all()
        ws.append(["#23110001", "# Ví dụ: Nguyễn Văn A", "231101A", "BDES333877_01", "2026-2027", 1, "CNTT"])
        _style(ws, 2, len(cols))
        if not inline:
            ns = _ref_sheet(wb, SECTION_REF, ["Mã lớp HP", "Mã môn", "Năm học", "Học kỳ"], secs, [18, 14, 12, 9])
            dv = DataValidation(type="list", formula1=f"'{SECTION_REF}'!$A$2:$A${ns}", allow_blank=True, showErrorMessage=False)
            dv.add("D2:D5000")
            ws.add_data_validation(dv)
        _semester_support(wb, ws, db, "E", "F", 2000)
