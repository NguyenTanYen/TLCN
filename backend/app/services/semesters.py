import datetime as dt

from sqlalchemy import text
from sqlalchemy.orm import Session

TERM_VI = {1: "HKI", 2: "HKII", 3: "HK hè"}
TERM_DATES = {1: ((0, 9, 5), (1, 1, 20)), 2: ((1, 2, 10), (1, 6, 30)), 3: ((1, 7, 1), (1, 8, 31))}


def split_year(academic_year: str) -> tuple[int, int]:
    y0, y1 = (int(x) for x in academic_year.split("-"))
    if y1 != y0 + 1:
        raise ValueError("Năm học phải có dạng YYYY-(YYYY+1)")
    return y0, y1


def semester_name(academic_year: str, term: int) -> str:
    y0, y1 = split_year(academic_year)
    return f"{TERM_VI[term]} {str(y0)[2:]}-{str(y1)[2:]}"


def ensure_semester(db: Session, academic_year: str, term: int) -> tuple[int, bool]:
    sid = db.execute(text("SELECT id FROM semesters WHERE academic_year=:y AND term=:t"), {"y": academic_year, "t": term}).scalar()
    if sid:
        return sid, False
    y0, _ = split_year(academic_year)
    (a, am, ad), (b, bm, bd) = TERM_DATES[term]
    sid = db.execute(text("INSERT INTO semesters (academic_year, term, name, start_date, end_date) VALUES (:y, :t, :n, :s, :e)"),
                     {"y": academic_year, "t": term, "n": semester_name(academic_year, term),
                      "s": dt.date(y0 + a, am, ad), "e": dt.date(y0 + b, bm, bd)}).lastrowid
    return sid, True
