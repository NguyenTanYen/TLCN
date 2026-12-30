from __future__ import annotations

import io
import re

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font
from openpyxl.worksheet.datavalidation import DataValidation
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from ..models import CLO, Course, PerformanceIndicator, PLO, Program
from . import outcomes
from .catalog_import import ImportFileError, MAX_ROWS, RowError, SHOWN_ROWS, _head, _style, cell_text, differs, fold, to_int, to_pct
from .units import FACULTY_UNIT

SCOPE = "program"
TITLE = "Chương trình đào tạo"
ORDER = ("program", "plo", "pi", "pcourse", "picourse", "clo", "clopi")
LEVELS_PI = ("I", "R", "M", "1", "2", "3", "4", "5", "6")
LEVELS_CLO = ("I", "R", "M")
P_REF = ("ma ctdt", "ma chuong trinh", "chuong trinh dao tao", "ctdt")
C_REF = ("ma mon", "ma mon hoc", "ma hoc phan", "ma mh", "ma hp")

SHEETS = {
    "program": ("CTĐT", ("ctdt", "chuong trinh dao tao", "chuong trinh"), [
        ("code", "Mã CTĐT", P_REF, 16),
        ("name", "Tên CTĐT", ("ten ctdt", "ten chuong trinh", "ten"), 34),
        ("name_en", "Tên tiếng Anh", ("ten tieng anh", "name en"), 30),
        ("cohort", "Khóa áp dụng", ("khoa ap dung", "khoa", "nam ap dung", "nam"), 12),
        ("credits", "Tổng tín chỉ", ("tong tin chi", "tin chi"), 12),
        ("decision", "Số quyết định", ("so quyet dinh", "quyet dinh"), 34),
        ("major", "Mã ngành", ("ma nganh",), 12),
        ("faculty", "Khoa", ("khoa quan ly", "don vi"), 28),
        ("target", "Chỉ tiêu PLO mặc định (%)", ("chi tieu plo mac dinh", "chi tieu", "chi tieu plo"), 14),
        ("objective", "Mục tiêu đào tạo", ("muc tieu dao tao", "muc tieu"), 60)]),
    "plo": ("PLO", ("chuan dau ra chuong trinh", "cdr chuong trinh", "chuan dau ra"), [
        ("program", "Mã CTĐT", P_REF, 16),
        ("code", "Mã PLO", ("ma plo", "plo"), 10),
        ("group", "Nhóm (1 Kiến thức, 2 Kỹ năng, 3 Tự chủ và trách nhiệm)", ("nhom", "nhom cdr"), 16),
        ("desc", "Nội dung", ("noi dung", "mo ta"), 70),
        ("target", "Chỉ tiêu đạt (%)", ("chi tieu dat", "chi tieu"), 12),
        ("level", "Trình độ năng lực (1–6)", ("trinh do nang luc", "trinh do"), 14),
        ("type", "Loại (CĐR chung / CĐR chuyên biệt)", ("loai", "loai cdr"), 22)]),
    "pi": ("PI", ("chi so danh gia", "chi bao", "chi bao pi"), [
        ("program", "Mã CTĐT", P_REF, 16),
        ("plo", "Mã PLO", ("ma plo", "plo"), 10),
        ("code", "Mã PI", ("ma pi", "pi"), 10),
        ("desc", "Nội dung", ("noi dung", "mo ta"), 70),
        ("level", "Trình độ năng lực (1–6)", ("trinh do nang luc", "trinh do"), 14)]),
    "pcourse": ("Học phần CTĐT", ("hoc phan ctdt", "hoc phan trong ctdt", "khung chuong trinh", "khung ctdt"), [
        ("program", "Mã CTĐT", P_REF, 16),
        ("course", "Mã môn", C_REF, 14),
        ("name", "Tên môn (điền khi môn chưa có)", ("ten mon", "ten mon hoc", "ten hoc phan"), 34),
        ("credits", "Số tín chỉ (điền khi môn chưa có)", ("so tin chi", "tin chi", "tc"), 14),
        ("semester", "Học kỳ trong CTĐT (1–12)", ("hoc ky trong ctdt", "hoc ky", "hk"), 14),
        ("block", "Khối kiến thức", ("khoi kien thuc",), 30),
        ("kind", "Loại (Bắt buộc / Tự chọn)", ("loai", "bat buoc tu chon"), 16)]),
    "picourse": ("Đóng góp PI", ("dong gop pi", "ma tran hoc phan pi", "hoc phan pi", "ma tran pi"), [
        ("program", "Mã CTĐT", P_REF, 16),
        ("course", "Mã môn", C_REF, 14),
        ("pi", "Mã PI", ("ma pi", "pi"), 10),
        ("level", "Mức (I, R, M hoặc 1–6)", ("muc", "muc dap ung", "muc dong gop"), 14)]),
    "clo": ("CLO", ("chuan dau ra mon hoc", "cdr mon hoc", "clo mon hoc"), [
        ("course", "Mã môn", C_REF, 14),
        ("code", "Mã CLO", ("ma clo", "clo"), 10),
        ("desc", "Nội dung", ("noi dung", "mo ta"), 70),
        ("bloom", "Mức Bloom", ("muc bloom", "bloom"), 14)]),
    "clopi": ("CLO-PI", ("clo pi", "anh xa clo pi", "clo den pi"), [
        ("course", "Mã môn", C_REF, 14),
        ("clo", "Mã CLO", ("ma clo", "clo"), 10),
        ("program", "Mã CTĐT", P_REF, 16),
        ("pi", "Mã PI", ("ma pi", "pi"), 10),
        ("level", "Mức đóng góp (I, R, M)", ("muc dong gop", "muc", "muc dap ung"), 14)]),
}
REQUIRED = {"program": ("code",), "plo": ("program", "code"), "pi": ("program", "code"), "pcourse": ("program", "course"),
            "picourse": ("program", "course", "pi", "level"), "clo": ("course", "code"), "clopi": ("course", "clo", "pi", "level")}
LONG = {"desc", "objective"}
ACTIONS = ("tạo", "cập nhật", "giữ nguyên")


def _sheet_for(wb, key: str):
    names = {fold(ws.title): ws for ws in wb.worksheets}
    for n in (fold(SHEETS[key][0]), *SHEETS[key][1]):
        if n in names:
            return names[n]
    return None


def _read_sheet(ws, key: str) -> list[tuple[int, dict]]:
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
        rows = []
        for rr in range(r + 1, ws.max_row + 1):
            first = next((v for v in (cell_text(c.value) for c in ws[rr]) if v), "")
            if not first or first.startswith("#"):
                continue
            rows.append((rr, {k: cell_text(ws.cell(rr, i + 1).value, k in LONG) for k, i in idx.items()}))
            if len(rows) > MAX_ROWS:
                raise ImportFileError(f"Sheet \"{SHEETS[key][0]}\" có hơn {MAX_ROWS} dòng – hãy chia nhỏ file")
        return rows
    labels = ", ".join(f'"{c[1]}"' for c in cols if c[0] in need)
    raise ImportFileError(f"Sheet \"{SHEETS[key][0]}\" không có dòng tiêu đề chứa các cột bắt buộc: {labels}")


def read_book(data: bytes) -> dict[str, list[tuple[int, dict]]]:
    try:
        wb = load_workbook(io.BytesIO(data), data_only=True)
    except Exception as ex:
        raise ImportFileError(f"Không đọc được file Excel (.xlsx): {ex}")
    out = {}
    for key in ORDER:
        ws = _sheet_for(wb, key)
        if ws is not None:
            out[key] = _read_sheet(ws, key)
    if not out:
        raise ImportFileError("File không có sheet đúng tên: " + ", ".join(f'"{SHEETS[k][0]}"' for k in ORDER))
    return out


def fit(s: str, n: int, label: str) -> str:
    if len(s) > n:
        raise RowError(f"{label} dài quá {n} ký tự")
    return s


def code_of(s: str, n: int, label: str) -> str:
    s = (s or "").strip()
    if not s:
        raise RowError(f"Thiếu {label}")
    if re.search(r"\s", s):
        raise RowError(f"{label} '{s}' không được chứa khoảng trắng")
    return fit(s, n, label)


def level_of(s: str, allowed: tuple[str, ...], what: str) -> str:
    v = s.strip().upper()
    if v not in allowed:
        raise RowError(f"{what} '{s}' không hợp lệ (chỉ nhận: {', '.join(allowed)})")
    return v


class Run:
    def __init__(self, db: Session, apply: bool):
        self.db = db
        self.apply = apply
        self.rows: list[dict] = []
        self.errors: list[dict] = []
        self.warnings: list[str] = []
        self.new_courses: list[str] = []
        self.clo_courses: set[int] = set()
        self.touched: set[int] = set()
        self.counts = {k: {a: 0 for a in (*ACTIONS, "lỗi")} for k in ORDER}
        self.seen: dict[str, set] = {k: set() for k in ORDER}
        self.programs = {p.code.upper(): p for p in db.query(Program).all()}
        self.courses = {c.course_code.upper(): c for c in db.query(Course).all()}
        self.plos = {(p.program_id, p.plo_code.upper()): p for p in db.query(PLO).all()}
        self.pis = {(p.plo.program_id, p.pi_code.upper()): p for p in db.query(PerformanceIndicator).all()}
        self.clos = {(c.course_id, c.clo_code.upper()): c for c in db.query(CLO).all()}
        self.pcs = {(r[0], r[1]): {"semester": r[2], "block": r[3], "elective": bool(r[4])} for r in db.execute(
            text("SELECT program_id, course_id, semester_no, knowledge_block, is_elective FROM program_courses"))}
        self.pic = {(r[0], r[1]): r[2] for r in db.execute(text("SELECT pi_id, course_id, level FROM pi_courses"))}
        self.bloom: dict[str, int] = {}
        for i, code, name in db.execute(text("SELECT id, code, name_vi FROM bloom_levels")):
            for k in (str(i), fold(code), fold(name)):
                self.bloom[k] = i
        self.bloom_names = ", ".join(r[0] for r in db.execute(text("SELECT name_vi FROM bloom_levels ORDER BY id")))

    def warn(self, msg: str) -> None:
        if msg not in self.warnings:
            self.warnings.append(msg)

    def done(self, key: str, row: int, action: str, label: str, detail: str = "") -> None:
        self.counts[key][action] += 1
        self.rows.append({"sheet": SHEETS[key][0], "key": key, "row": row, "action": action, "label": label, "detail": detail})

    def fail(self, key: str, row: int | None, msg: str) -> None:
        self.counts[key]["lỗi"] += 1
        self.errors.append({"sheet": SHEETS[key][0], "key": key, "row": row, "message": msg})

    def dup(self, key: str, ident) -> None:
        if ident in self.seen[key]:
            raise RowError("Dòng bị lặp trong file (trùng khóa với dòng phía trên)")
        self.seen[key].add(ident)

    def program(self, code: str) -> Program:
        p = self.programs.get(code.strip().upper())
        if not p:
            raise RowError(f"Chưa có CTĐT '{code}' – khai báo ở sheet \"{SHEETS['program'][0]}\" hoặc tạo trên hệ thống trước")
        return p

    def course(self, code: str) -> Course:
        c = self.courses.get(code.strip().upper())
        if not c:
            raise RowError(f"Chưa có môn '{code}' – nhập ở mục \"Môn học\" trước, hoặc điền Tên môn và Số tín chỉ ở sheet \"{SHEETS['pcourse'][0]}\"")
        return c

    def run_rows(self, key: str, rows: list[tuple[int, dict]], fn) -> None:
        for rr, v in rows:
            try:
                with self.db.begin_nested():
                    res = fn(v)
                    self.dup(key, res[0])
                action, label, detail = res[1], res[2], res[3]
                self.done(key, rr, action, label, detail)
            except RowError as ex:
                self.fail(key, rr, str(ex))

    def set_fields(self, obj, changes: list[tuple[str, str, object]]) -> list[str]:
        out = []
        for attr, label, new in changes:
            if new is None or new == "":
                continue
            old = getattr(obj, attr)
            if differs(old, new):
                setattr(obj, attr, new)
                out.append(label)
        return out

    def program_sheet(self, rows):
        def one(v):
            code = code_of(v["code"], 20, "Mã CTĐT")
            if len(code) < 2:
                raise RowError("Mã CTĐT tối thiểu 2 ký tự")
            f = {"name": fit(v.get("name", ""), 255, "Tên CTĐT"), "name_en": fit(v.get("name_en", ""), 255, "Tên tiếng Anh"),
                 "cohort_year": to_int(v.get("cohort", ""), "Khóa áp dụng", 2000, 2100),
                 "total_credits": to_int(v.get("credits", ""), "Tổng tín chỉ", 1, 400),
                 "decision_no": fit(v.get("decision", ""), 100, "Số quyết định"), "major_code": fit(v.get("major", ""), 20, "Mã ngành"),
                 "faculty": fit(v.get("faculty", ""), 150, "Khoa"), "target_pct": to_pct(v.get("target", "")),
                 "objective": v.get("objective", "")}
            labels = {"name": "tên", "name_en": "tên tiếng Anh", "cohort_year": "khóa", "total_credits": "tổng tín chỉ",
                      "decision_no": "số quyết định", "major_code": "mã ngành", "faculty": "khoa", "target_pct": "chỉ tiêu",
                      "objective": "mục tiêu"}
            p = self.programs.get(code.upper())
            if p is None:
                if not f["name"]:
                    raise RowError("CTĐT mới cần có Tên CTĐT")
                p = Program(code=code, **{k: x for k, x in f.items() if x not in (None, "")})
                self.db.add(p)
                self.db.flush()
                self.programs[code.upper()] = p
                self.touched.add(p.id)
                return code.upper(), "tạo", f"{code} – {f['name']}", ""
            ch = self.set_fields(p, [(k, labels[k], x) for k, x in f.items()])
            self.touched.add(p.id)
            if ch:
                self.db.flush()
                return code.upper(), "cập nhật", f"{code} – {p.name}", "đổi: " + ", ".join(ch)
            return code.upper(), "giữ nguyên", f"{code} – {p.name}", ""
        self.run_rows("program", rows, one)

    def plo_sheet(self, rows):
        def one(v):
            p = self.program(v["program"])
            code = code_of(v["code"], 10, "Mã PLO")
            f = {"group_no": to_int(v.get("group", ""), "Nhóm", 1, 9), "description": v.get("desc", ""),
                 "target_pct": to_pct(v.get("target", "")), "competency_level": to_int(v.get("level", ""), "Trình độ năng lực", 1, 6),
                 "plo_type": fit(v.get("type", ""), 30, "Loại")}
            labels = {"group_no": "nhóm", "description": "nội dung", "target_pct": "chỉ tiêu", "competency_level": "trình độ", "plo_type": "loại"}
            ident = (p.id, code.upper())
            o = self.plos.get(ident)
            label = f"{p.code} · {code}"
            if o is None:
                if not f["description"]:
                    raise RowError("PLO mới cần có Nội dung")
                if f["group_no"] is None:
                    raise RowError("PLO mới cần có Nhóm (1 Kiến thức, 2 Kỹ năng, 3 Tự chủ và trách nhiệm)")
                o = PLO(program_id=p.id, plo_code=code, **{k: x for k, x in f.items() if x not in (None, "")})
                self.db.add(o)
                self.db.flush()
                self.plos[ident] = o
                self.touched.add(p.id)
                return ident, "tạo", label, f["description"][:80]
            ch = self.set_fields(o, [(k, labels[k], x) for k, x in f.items()])
            self.touched.add(p.id)
            if ch:
                self.db.flush()
                return ident, "cập nhật", label, "đổi: " + ", ".join(ch)
            return ident, "giữ nguyên", label, ""
        self.run_rows("plo", rows, one)

    def pi_sheet(self, rows):
        def one(v):
            p = self.program(v["program"])
            code = code_of(v["code"], 10, "Mã PI")
            desc = v.get("desc", "")
            level = to_int(v.get("level", ""), "Trình độ năng lực", 1, 6)
            plo_code = v.get("plo", "").strip()
            ident = (p.id, code.upper())
            o = self.pis.get(ident)
            label = f"{p.code} · {code}"
            if o is None:
                if not plo_code:
                    raise RowError("PI mới cần có Mã PLO")
                plo = self.plos.get((p.id, plo_code.upper()))
                if not plo:
                    raise RowError(f"Chưa có PLO '{plo_code}' trong {p.code} – khai báo ở sheet \"{SHEETS['plo'][0]}\"")
                if not desc:
                    raise RowError("PI mới cần có Nội dung")
                o = PerformanceIndicator(plo_id=plo.id, pi_code=code, description=desc, competency_level=level)
                self.db.add(o)
                self.db.flush()
                self.pis[ident] = o
                self.touched.add(p.id)
                return ident, "tạo", label, f"thuộc {plo.plo_code}"
            if plo_code and o.plo.plo_code.upper() != plo_code.upper():
                raise RowError(f"PI {code} đang thuộc {o.plo.plo_code}, không chuyển sang {plo_code} bằng file nhập (sửa tay trên hệ thống nếu cần)")
            ch = self.set_fields(o, [("description", "nội dung", desc), ("competency_level", "trình độ", level)])
            self.touched.add(p.id)
            if ch:
                self.db.flush()
                return ident, "cập nhật", label, "đổi: " + ", ".join(ch)
            return ident, "giữ nguyên", label, ""
        self.run_rows("pi", rows, one)

    def pcourse_sheet(self, rows):
        def one(v):
            p = self.program(v["program"])
            ccode = code_of(v["course"], 20, "Mã môn")
            c = self.courses.get(ccode.upper())
            created = ""
            if c is None:
                name, cr = v.get("name", ""), to_int(v.get("credits", ""), "Số tín chỉ", 1, 20)
                if not name or cr is None:
                    raise RowError(f"Chưa có môn '{ccode}': nhập ở mục \"Môn học\" trước, hoặc điền Tên môn và Số tín chỉ ngay tại đây")
                if len(ccode) < 2:
                    raise RowError("Mã môn tối thiểu 2 ký tự")
                c = Course(course_code=ccode, course_name=fit(name, 255, "Tên môn"), credits=cr, managing_unit=FACULTY_UNIT)
                self.db.add(c)
                self.db.flush()
                self.courses[ccode.upper()] = c
                self.new_courses.append(ccode)
                self.warn(f"Môn mới tạo từ sheet \"{SHEETS['pcourse'][0]}\" có đơn vị quản lý mặc định \"{FACULTY_UNIT}\", chỉ tiêu CĐR 75% và chưa có đề cương – sửa trong mục Học phần nếu khác")
                created = " (tạo môn mới)"
            sem = to_int(v.get("semester", ""), "Học kỳ trong CTĐT", 1, 12)
            block = fit(v.get("block", ""), 150, "Khối kiến thức")
            kind = fold(v.get("kind", ""))
            if kind and kind not in ("bat buoc", "bb", "tu chon", "tc"):
                raise RowError(f"Loại '{v['kind']}' không hợp lệ (Bắt buộc hoặc Tự chọn)")
            elective = None if not kind else kind in ("tu chon", "tc")
            ident = (p.id, c.id)
            old = self.pcs.get(ident)
            label = f"{p.code} · {c.course_code}"
            self.touched.add(p.id)
            if old is None:
                self.db.execute(text("""INSERT INTO program_courses (program_id, course_id, semester_no, knowledge_block, is_elective)
                                        VALUES (:p, :c, :s, :b, :e)"""), {"p": p.id, "c": c.id, "s": sem, "b": block or None, "e": bool(elective)})
                self.pcs[ident] = {"semester": sem, "block": block or None, "elective": bool(elective)}
                return ident, "tạo", label, c.course_name + created
            new = {"semester": sem if sem is not None else old["semester"], "block": block or old["block"],
                   "elective": old["elective"] if elective is None else elective}
            ch = [n for k, n in (("semester", "học kỳ"), ("block", "khối kiến thức"), ("elective", "loại")) if new[k] != old[k]]
            if ch:
                self.db.execute(text("""UPDATE program_courses SET semester_no=:s, knowledge_block=:b, is_elective=:e
                                        WHERE program_id=:p AND course_id=:c"""),
                                {"p": p.id, "c": c.id, "s": new["semester"], "b": new["block"], "e": new["elective"]})
                self.pcs[ident] = new
                return ident, "cập nhật", label, "đổi: " + ", ".join(ch)
            return ident, "giữ nguyên", label, ""
        self.run_rows("pcourse", rows, one)

    def pi_of(self, program: Program, code: str) -> PerformanceIndicator:
        pi = self.pis.get((program.id, code.strip().upper()))
        if not pi:
            raise RowError(f"Chưa có PI '{code}' trong {program.code} – khai báo ở sheet \"{SHEETS['pi'][0]}\"")
        return pi

    def picourse_sheet(self, rows):
        def one(v):
            p = self.program(v["program"])
            c = self.course(v["course"])
            pi = self.pi_of(p, v["pi"])
            lv = level_of(v["level"], LEVELS_PI, "Mức")
            if (p.id, c.id) not in self.pcs:
                raise RowError(f"Môn {c.course_code} chưa thuộc {p.code} – thêm ở sheet \"{SHEETS['pcourse'][0]}\" trước")
            ident = (pi.id, c.id)
            label = f"{p.code} · {c.course_code} → {pi.pi_code}"
            self.touched.add(p.id)
            old = self.pic.get(ident)
            if ident not in self.pic:
                self.db.execute(text("INSERT INTO pi_courses (pi_id, course_id, level) VALUES (:p, :c, :l)"), {"p": pi.id, "c": c.id, "l": lv})
                self.pic[ident] = lv
                return ident, "tạo", label, f"mức {lv}"
            if (old or "") != lv:
                self.db.execute(text("UPDATE pi_courses SET level=:l WHERE pi_id=:p AND course_id=:c"), {"p": pi.id, "c": c.id, "l": lv})
                self.pic[ident] = lv
                return ident, "cập nhật", label, f"mức {old or '—'} → {lv}"
            return ident, "giữ nguyên", label, ""
        self.run_rows("picourse", rows, one)

    def clo_sheet(self, rows):
        def one(v):
            c = self.course(v["course"])
            code = code_of(v["code"], 10, "Mã CLO")
            desc = v.get("desc", "")
            bloom = None
            if v.get("bloom"):
                bloom = self.bloom.get(fold(v["bloom"]))
                if bloom is None:
                    raise RowError(f"Mức Bloom '{v['bloom']}' không hợp lệ (nhận: {self.bloom_names})")
            ident = (c.id, code.upper())
            o = self.clos.get(ident)
            label = f"{c.course_code} · {code}"
            if o is None:
                if not desc:
                    raise RowError("CLO mới cần có Nội dung")
                o = CLO(course_id=c.id, clo_code=code, description=desc, bloom_level_id=bloom)
                self.db.add(o)
                self.db.flush()
                self.clos[ident] = o
                self.clo_courses.add(c.id)
                return ident, "tạo", label, desc[:80]
            ch = self.set_fields(o, [("description", "nội dung", desc), ("bloom_level_id", "mức Bloom", bloom)])
            if ch:
                self.db.flush()
                self.clo_courses.add(c.id)
                return ident, "cập nhật", label, "đổi: " + ", ".join(ch)
            return ident, "giữ nguyên", label, ""
        self.run_rows("clo", rows, one)

    def clopi_sheet(self, rows):
        groups: dict[tuple[int, str], dict] = {}
        bad: set[tuple[int, str]] = set()
        for rr, v in rows:
            gk = None
            try:
                c = self.course(v["course"])
                gk = (c.id, v["clo"].strip().upper())
                clo = self.clos.get(gk)
                if not clo:
                    raise RowError(f"Môn {c.course_code} chưa có CLO '{v['clo']}' – khai báo ở sheet \"{SHEETS['clo'][0]}\"")
                lv = level_of(v["level"], LEVELS_CLO, "Mức đóng góp")
                if v.get("program"):
                    pi = self.pi_of(self.program(v["program"]), v["pi"])
                else:
                    own = [p for p in self.programs.values() if (p.id, c.id) in self.pcs]
                    found = [x for x in (self.pis.get((p.id, v["pi"].strip().upper())) for p in own) if x]
                    if len(found) != 1:
                        raise RowError(f"PI '{v['pi']}' " + ("không có trong CTĐT nào của môn này" if not found
                                                              else "có ở nhiều CTĐT – điền cột Mã CTĐT"))
                    pi = found[0]
                g = groups.setdefault(gk, {"row": rr, "clo": clo, "course": c, "maps": {}})
                if pi.id in g["maps"]:
                    raise RowError(f"CLO {clo.clo_code} đã có PI {pi.pi_code} ở dòng phía trên")
                g["maps"][pi.id] = (lv, pi)
            except RowError as ex:
                self.fail("clopi", rr, str(ex))
                if gk:
                    bad.add(gk)
        for gk, g in groups.items():
            if gk in bad:
                continue
            clo, c = g["clo"], g["course"]
            try:
                with self.db.begin_nested():
                    old = {l.pi_id: l.level for l in clo.pi_links}
                    new = {i: lv for i, (lv, _) in g["maps"].items()}
                    label = f"{c.course_code} · {clo.clo_code}"
                    shown = ", ".join(f"{pi.pi_code} ({lv})" for lv, pi in g["maps"].values())
                    if old == new:
                        action, detail = "giữ nguyên", ""
                    else:
                        outcomes.set_clo_pis(self.db, clo, [(i, lv) for i, lv in new.items()])
                        self.clo_courses.add(c.id)
                        action, detail = ("tạo" if not old else "cập nhật"), "PI: " + shown
                self.done("clopi", g["row"], action, label, detail)
            except ValueError as ex:
                self.fail("clopi", g["row"], f"{c.course_code} · {clo.clo_code}: {ex}")

    def checks(self) -> None:
        for pid in sorted(self.touched):
            p = next(x for x in self.programs.values() if x.id == pid)
            empty = [r[0] for r in self.db.execute(text("""SELECT pl.plo_code FROM plos pl WHERE pl.program_id=:p AND NOT EXISTS
                         (SELECT 1 FROM performance_indicators pi WHERE pi.plo_id=pl.id) ORDER BY pl.plo_code"""), {"p": pid})]
            if empty:
                self.warn(f"{p.code}: PLO chưa có PI nào – {', '.join(empty)}")
            noc = [r[0] for r in self.db.execute(text("""SELECT pi.pi_code FROM performance_indicators pi JOIN plos pl ON pl.id=pi.plo_id
                         WHERE pl.program_id=:p AND NOT EXISTS (SELECT 1 FROM pi_courses x WHERE x.pi_id=pi.id) ORDER BY pi.pi_code"""), {"p": pid})]
            if noc:
                self.warn(f"{p.code}: PI chưa có học phần nào đóng góp – {', '.join(noc[:12])}" + (f" và {len(noc) - 12} PI khác" if len(noc) > 12 else ""))
            nclo = [r[0] for r in self.db.execute(text("""SELECT c.course_code FROM program_courses x JOIN courses c ON c.id=x.course_id
                         WHERE x.program_id=:p AND NOT EXISTS (SELECT 1 FROM clos WHERE course_id=c.id) ORDER BY c.course_code"""), {"p": pid})]
            if nclo:
                self.warn(f"{p.code}: {len(nclo)} học phần chưa có CLO" + (f" (VD {', '.join(nclo[:6])})" if nclo else ""))


def run_import(db: Session, data: bytes, apply: bool) -> dict:
    book = read_book(data)
    run = Run(db, apply)
    try:
        for key in ORDER:
            if key in book:
                getattr(run, f"{key}_sheet")(book[key])
        if not run.errors:
            run.checks()
        if run.errors or not apply:
            db.rollback()
        else:
            db.commit()
            if run.clo_courses:
                from . import results
                for cid in sorted(run.clo_courses):
                    results.recompute_pi_plans(db, course_id=cid)
    except SQLAlchemyError as ex:
        db.rollback()
        run.errors.append({"sheet": "", "key": "", "row": None, "message": f"Lỗi cơ sở dữ liệu: {str(getattr(ex, 'orig', ex))[:300]}"})
    ok = not run.errors
    changes = sum(c[a] for c in run.counts.values() for a in ("tạo", "cập nhật"))
    return {"ok": ok, "applied": ok and apply, "dry_run": not apply, "scope": SCOPE, "sheets": [SHEETS[k][0] for k in ORDER if k in book],
            "counts": {SHEETS[k][0]: run.counts[k] for k in ORDER if k in book}, "changes": changes if ok else 0,
            "errors": run.errors[:500], "n_errors": len(run.errors), "rows": run.rows[:SHOWN_ROWS], "truncated": len(run.rows) > SHOWN_ROWS,
            "new_semesters": [], "new_section_ids": [], "lecturer_changed_ids": [], "unsynced_section_ids": [],
            "new_courses": run.new_courses if ok else [], "warnings": run.warnings if ok else [], "new_accounts": 0, "accounts": []}


GUIDE = [
    "NHẬP CHƯƠNG TRÌNH ĐÀO TẠO: CTĐT, PLO, PI, HỌC PHẦN, MỨC ĐÓNG GÓP PI, CLO VÀ ÁNH XẠ CLO–PI",
    "",
    "Dùng khi có quyết định ban hành CTĐT mới hoặc điều chỉnh CTĐT: chép nội dung trong quyết định và phụ lục vào các sheet bên dưới, hệ thống xem trước rồi mới lưu. Hệ thống không tự đọc file PDF/Word của quyết định.",
    "Các sheet đã điền sẵn dữ liệu hiện có trên hệ thống: sửa dòng cũ để cập nhật, thêm dòng mới để tạo. Sheet nào không cần thì xóa hoặc để trống. Hệ thống đọc theo thứ tự CTĐT → PLO → PI → Học phần CTĐT → Đóng góp PI → CLO → CLO-PI, nên dòng ở sheet sau dùng được mã vừa khai báo ở sheet trước trong cùng file.",
    "CTĐT: khóa là Mã CTĐT. CTĐT mới cần Tên. PLO: khóa là (Mã CTĐT, Mã PLO); PLO mới cần Nội dung và Nhóm. PI: khóa là (Mã CTĐT, Mã PI); PI mới cần Mã PLO và Nội dung; PI đã có không chuyển sang PLO khác bằng file.",
    "Học phần CTĐT: gắn môn vào CTĐT kèm học kỳ, khối kiến thức, loại bắt buộc/tự chọn. Môn chưa có trên hệ thống thì điền thêm Tên môn và Số tín chỉ để tạo luôn; môn đã có thì để trống hai cột này.",
    "Đóng góp PI: mức đáp ứng của học phần đối với PI (I, R, M hoặc trình độ 1–6 theo Phụ lục II). Môn phải thuộc CTĐT đó (sheet Học phần CTĐT).",
    "CLO: chuẩn đầu ra của môn học (khóa là Mã môn + Mã CLO), mức Bloom ghi tên hoặc mã (Nhớ, Hiểu, Vận dụng, Phân tích, Đánh giá, Sáng tạo).",
    "CLO-PI: mỗi dòng là một PI mà CLO đóng góp, mức I, R hoặc M. Với CLO có mặt trong sheet này, danh sách PI của CLO được thay bằng đúng các dòng trong file (PI không còn trong file sẽ bị gỡ). CLO không có mặt thì giữ nguyên. Cột Mã CTĐT chỉ cần khi mã PI trùng giữa nhiều CTĐT của cùng một môn.",
    "Ô để trống nghĩa là giữ nguyên giá trị cũ. Hệ thống không xóa PLO, PI, CLO hay học phần nào chỉ vì thiếu dòng trong file.",
    "Sau khi lưu, kết quả PI/PLO của các môn có đổi CLO–PI được tính lại. Phần cảnh báo sau khi xem trước cho biết PLO chưa có PI, PI chưa có học phần đóng góp và học phần chưa có CLO.",
]


def template_xlsx(db: Session) -> bytes:
    wb = Workbook()
    g = wb.active
    g.title = "Hướng dẫn"
    from .catalog_import import COMMON
    for line in [*GUIDE, "", "Quy tắc chung", *COMMON]:
        g.append([line])
    g.column_dimensions["A"].width = 150
    g["A1"].font = Font(bold=True, size=13)

    def sheet(key: str, rows: list, example: list):
        title, _, cols = SHEETS[key]
        ws = wb.create_sheet(title)
        _head(ws, [c[1] for c in cols], [c[3] for c in cols])
        for r in rows:
            ws.append(list(r))
        ws.append(example)
        _style(ws, len(rows) + 2, len(cols))
        return ws, len(rows) + 2

    q = lambda s: db.execute(text(s)).all()
    ex = "# Ví dụ (dòng bắt đầu bằng # bị bỏ qua)"
    sheet("program", [(r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], float(r[8]) if r[8] is not None else None, r[9]) for r in q(
        "SELECT code, name, name_en, cohort_year, total_credits, decision_no, major_code, faculty, target_pct, objective FROM programs ORDER BY code")],
        ["#MOI-2027", ex, "", 2027, 150, "", "", "", 75, ""])
    sheet("plo", [(r[0], r[1], r[2], r[3], float(r[4]), r[5], r[6]) for r in q(
        """SELECT p.code, pl.plo_code, pl.group_no, pl.description, pl.target_pct, pl.competency_level, pl.plo_type
           FROM plos pl JOIN programs p ON p.id=pl.program_id ORDER BY p.code, LENGTH(pl.plo_code), pl.plo_code""")],
        ["#MOI-2027", "PLO1", 1, ex, 75, 3, "CĐR chung"])
    sheet("pi", q("""SELECT p.code, pl.plo_code, pi.pi_code, pi.description, pi.competency_level FROM performance_indicators pi
                     JOIN plos pl ON pl.id=pi.plo_id JOIN programs p ON p.id=pl.program_id
                     ORDER BY p.code, LENGTH(pl.plo_code), pl.plo_code, LENGTH(pi.pi_code), pi.pi_code"""),
          ["#MOI-2027", "PLO1", "PI1.1", ex, 3])
    sheet("pcourse", [(r[0], r[1], None, None, r[2], r[3], "Tự chọn" if r[4] else "Bắt buộc") for r in q(
        """SELECT p.code, c.course_code, x.semester_no, x.knowledge_block, x.is_elective FROM program_courses x
           JOIN programs p ON p.id=x.program_id JOIN courses c ON c.id=x.course_id ORDER BY p.code, x.semester_no, c.course_code""")],
          ["#MOI-2027", "MATH132901", "Toán cao cấp 1", 3, 1, "Kiến thức giáo dục đại cương", "Bắt buộc"])
    sheet("picourse", q("""SELECT p.code, c.course_code, pi.pi_code, x.level FROM pi_courses x
                           JOIN performance_indicators pi ON pi.id=x.pi_id JOIN plos pl ON pl.id=pi.plo_id JOIN programs p ON p.id=pl.program_id
                           JOIN courses c ON c.id=x.course_id ORDER BY p.code, c.course_code, LENGTH(pi.pi_code), pi.pi_code"""),
          ["#MOI-2027", "MATH132901", "PI1.1", "I"])
    sheet("clo", q("""SELECT c.course_code, k.clo_code, k.description, b.name_vi FROM clos k JOIN courses c ON c.id=k.course_id
                      LEFT JOIN bloom_levels b ON b.id=k.bloom_level_id ORDER BY c.course_code, LENGTH(k.clo_code), k.clo_code"""),
          ["#MATH132901", "G1.1", ex, "Hiểu"])
    ws, n = sheet("clopi", q("""SELECT c.course_code, k.clo_code, p.code, pi.pi_code, m.level FROM clo_pi_mapping m
                                JOIN clos k ON k.id=m.clo_id JOIN courses c ON c.id=k.course_id
                                JOIN performance_indicators pi ON pi.id=m.pi_id JOIN plos pl ON pl.id=pi.plo_id JOIN programs p ON p.id=pl.program_id
                                ORDER BY c.course_code, LENGTH(k.clo_code), k.clo_code, p.code, LENGTH(pi.pi_code), pi.pi_code"""),
                  ["#MATH132901", "G1.1", "MOI-2027", "PI1.1", "R"])
    for title, col, formula in (("Đóng góp PI", "D", '"I,R,M,1,2,3,4,5,6"'), ("CLO-PI", "E", '"I,R,M"'),
                                ("Học phần CTĐT", "G", '"Bắt buộc,Tự chọn"')):
        w = wb[title]
        dv = DataValidation(type="list", formula1=formula, allow_blank=True, showErrorMessage=True, errorTitle="Giá trị không hợp lệ")
        dv.add(f"{col}2:{col}4000")
        w.add_data_validation(dv)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
