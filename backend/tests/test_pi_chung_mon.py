import pandas as pd

from app.services import analysis
from app.services.results import _student_counts


def _ev():
    rows = [
        (1, 10, "midterm", 6, 10, 6.0), (1, 10, "final", 14, 20, 12.0),
        (2, 10, "midterm", 2, 10, 6.0), (2, 10, "final", 8, 20, 12.0),
        (3, 10, "midterm", 9, 10, 6.0), (3, 10, "final", 18, 20, 12.0),
        (3, 11, "final", 1, 10, 6.0),
    ]
    return pd.DataFrame(rows, columns=["student_id", "clo_id", "assessment_type", "earned", "smax", "need"])


def test_pi_dem_theo_sinh_vien_cua_tung_ctdt():
    ev = _ev()
    assert _student_counts(ev, [10], {1, 2}) == (2, 1)
    assert _student_counts(ev, [10], {3}) == (1, 1)
    assert _student_counts(ev, [10], set()) == (0, 0)


def test_pi_gop_tat_ca_clo_cua_pi_theo_tung_sinh_vien():
    ev = _ev()
    assert _student_counts(ev, [10, 11], {3}) == (1, 1)
    assert _student_counts(ev, [11], {3}) == (1, 0)


def test_sinh_vien_chung_mon_khong_bi_dem_hai_lan_giua_cac_ctdt():
    ev = _ev()
    a, b = {1, 2}, {3}
    na, ka = _student_counts(ev, [10], a)
    nb, kb = _student_counts(ev, [10], b)
    assert na + nb == 3 and ka + kb == 2
    assert analysis.aggregate([(na, ka)], 75).achieved_pct == 50.0
