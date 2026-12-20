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


def test_benjamini_hochberg():
    from career_map.trends.stats import benjamini_hochberg
    q = benjamini_hochberg([0.01, 0.04, 0.03, 0.2, float("nan")])
    assert [round(v, 4) for v in q[:4]] == [0.04, 0.0533, 0.0533, 0.2] and math.isnan(q[4])


def test_cochran_armitage_xu_huong_tang():
    from career_map.trends.stats import cochran_armitage
    z, p = cochran_armitage([10, 20, 30, 40], [200, 200, 200, 200])
    assert z > 0 and p < 0.001
    z0, p0 = cochran_armitage([20, 20, 20, 20], [200, 200, 200, 200])
    assert abs(z0) < 1e-9 and p0 > 0.99
