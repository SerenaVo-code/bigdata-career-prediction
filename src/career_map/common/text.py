"""Hàm dùng chung cho thực nghiệm DS200-2R (theo đề cương ngày 19/12/2026 của Tâm Dương).

Quy ước:
- Đơn vị là một tin tuyển dụng. Nhãn dương = kỹ năng ở mức 1 hoặc 2. Mức 3 không bao giờ là nhãn.
- Chỉ xét các mã kỹ năng áp dụng cho nhóm nghề của tin (bảng `codes` trong resources/skill_scope.json,
  lấy từ công cụ gán nhãn của Dương để hai bên dùng đúng một phạm vi mã).
"""
import json
import os
import re
import unicodedata

THU_MUC = os.path.dirname(os.path.abspath(__file__))
PHIEN_BAN = "DS200-2R-20261219-v1"
GIOI_HAN_KY_TU = 4000          # đề cương 3.2: giới hạn 4.000 ký tự khi chấm mô hình
HAT_GIONG = 20261219


def doc_pham_vi(duong_dan=None):
    """Trả về (codes theo nghề, thông tin kỹ năng, phiên bản)."""
    p = duong_dan or os.path.join(THU_MUC, "..", "resources", "skill_scope.json")
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    return d["codes"], d["skills"], d.get("version", "")


def chuan_hoa(van_ban):
    """Chữ thường, Unicode NFC, gộp khoảng trắng, cắt 4.000 ký tự."""
    s = unicodedata.normalize("NFC", str(van_ban or "")).lower()
    s = re.sub(r"\s+", " ", s).strip()
    return s[:GIOI_HAN_KY_TU]


def cap_ap_dung(bang_tin, codes):
    """Danh sách cặp (id, mã kỹ năng) áp dụng – chính là các 'quyết định' cần chấm."""
    return [(r.id, k) for r in bang_tin.itertuples() for k in codes[r.job]]
