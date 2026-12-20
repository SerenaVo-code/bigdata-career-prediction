import math

from career_map.trends.stats import wilson, z_hai_ty_le


def test_wilson_trong_khoang_0_1():
    lo, hi = wilson(3, 20)
    assert 0 <= lo < 0.15 < hi <= 1
    assert round(lo, 3) == 0.052 and round(hi, 3) == 0.360


def test_wilson_n_bang_0():
    lo, hi = wilson(0, 0)
    assert math.isnan(lo) and math.isnan(hi)


def test_z_hai_ty_le():
    z, p = z_hai_ty_le(7, 200, 30, 300)
    assert round(z, 2) == 2.72 and p < 0.01
