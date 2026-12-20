"""Thống kê cho xu hướng kỹ năng: khoảng tin cậy Wilson và kiểm định z hai tỷ lệ."""
from math import erf, sqrt

import numpy as np


def wilson(k, n, z=1.96):
    """Khoảng tin cậy Wilson cho tỷ lệ k/n; luôn nằm trong [0, 1]."""
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def z_hai_ty_le(k1, n1, k2, n2):
    """Kiểm định z hai tỷ lệ (gộp phương sai). Trả về (z, p-value hai phía)."""
    p = (k1 + k2) / (n1 + n2)
    se = sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return (np.nan, np.nan)
    z = (k2 / n2 - k1 / n1) / se
    return (z, 2 * (1 - 0.5 * (1 + erf(abs(z) / sqrt(2)))))
