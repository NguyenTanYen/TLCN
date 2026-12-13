from sqlalchemy import text

from app.database import SessionLocal


def q(sql, **p):
    with SessionLocal() as db:
        return db.execute(text(sql), p).fetchall()


def test_ctdt_viet_nhat_day_du_plo_pi():
    pid = q("SELECT id FROM programs WHERE code='CNTT-VN-2026'")[0][0]
    assert q("SELECT major_code, total_credits FROM programs WHERE id=:p", p=pid)[0] == ("7480201", 160)
    assert q("SELECT COUNT(*) FROM plos WHERE program_id=:p", p=pid)[0][0] == 7
    assert q("""SELECT COUNT(*) FROM performance_indicators i JOIN plos l ON l.id=i.plo_id WHERE l.program_id=:p""", p=pid)[0][0] == 17
    pi72 = q("""SELECT i.description FROM performance_indicators i JOIN plos l ON l.id=i.plo_id
                WHERE l.program_id=:p AND i.pi_code='PI7.2'""", p=pid)[0][0]
    assert "dữ liệu lớn" in pi72


def test_ctdt_viet_nhat_hoc_phan_va_ma_tran():
    pid = q("SELECT id FROM programs WHERE code='CNTT-VN-2026'")[0][0]
    codes = {r[0] for r in q("""SELECT c.course_code FROM program_courses pc JOIN courses c ON c.id=pc.course_id
                                WHERE pc.program_id=:p""", p=pid)}
    assert {"VJEC131847", "VJEC232447", "JPCU132847", "SOEN330679", "GRPR473880"} <= codes
    assert not any(c.startswith(("GDQP", "PHED", "ENCO")) for c in codes)
    cells = q("""SELECT COUNT(*) FROM pi_courses pc JOIN performance_indicators i ON i.id=pc.pi_id
                 JOIN plos l ON l.id=i.plo_id WHERE l.program_id=:p""", p=pid)[0][0]
    assert cells == 147
    outside = q("""SELECT COUNT(*) FROM pi_courses pc JOIN performance_indicators i ON i.id=pc.pi_id
                   JOIN plos l ON l.id=i.plo_id
                   WHERE l.program_id=:p AND NOT EXISTS (SELECT 1 FROM program_courses x
                                                         WHERE x.program_id=l.program_id AND x.course_id=pc.course_id)""", p=pid)[0][0]
    assert outside == 0


def test_ctdt_khac_khong_bi_anh_huong():
    for code, n in (("CNTT-2026", 7), ("KTDL-2026", 7), ("ATTT-2026", 7)):
        assert q("SELECT COUNT(*) FROM plos l JOIN programs p ON p.id=l.program_id WHERE p.code=:c", c=code)[0][0] == n
