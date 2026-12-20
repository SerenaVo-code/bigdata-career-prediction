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


def p_hai_phia(z):
    """p-value hai phía của thống kê z chuẩn."""
    return float("nan") if z != z else 2 * (1 - 0.5 * (1 + erf(abs(z) / sqrt(2))))


def benjamini_hochberg(p):
    """q-value theo Benjamini–Hochberg (kiểm soát tỷ lệ phát hiện sai khi kiểm định nhiều lần). Giữ NaN."""
    p = np.asarray(p, dtype=float)
    q = np.full_like(p, np.nan)
    ok = ~np.isnan(p)
    pv = p[ok]
    if pv.size == 0:
        return q
    thu_tu = np.argsort(pv)
    xep = pv[thu_tu] * pv.size / np.arange(1, pv.size + 1)
    xep = np.minimum.accumulate(xep[::-1])[::-1].clip(max=1)
    tmp = np.empty_like(pv)
    tmp[thu_tu] = xep
    q[ok] = tmp
    return q


def cochran_armitage(k, n, diem=None):
    """Kiểm định xu hướng tuyến tính của tỷ lệ k/n qua các năm (Cochran–Armitage). Trả về (z, p hai phía)."""
    k, n = np.asarray(k, float), np.asarray(n, float)
    x = np.arange(len(k), dtype=float) if diem is None else np.asarray(diem, float)
    N, p = n.sum(), k.sum() / n.sum()
    if N == 0 or p in (0, 1):
        return (float("nan"), float("nan"))
    T = (x * (k - n * p)).sum()
    var = p * (1 - p) * ((n * x * x).sum() - (n * x).sum() ** 2 / N)
    if var <= 0:
        return (float("nan"), float("nan"))
    z = T / sqrt(var)
    return (z, p_hai_phia(z))
