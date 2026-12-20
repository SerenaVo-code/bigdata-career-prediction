"""Chạy thử giao diện bằng streamlit.testing (không cần trình duyệt): đi hết 6 bước với tình huống trong slide 07-12."""
from pathlib import Path
from streamlit.testing.v1 import AppTest
APP = str(Path(__file__).resolve().parents[2] / "app" / "app.py")


def nut(at, chu):
    return next(b for b in at.button if chu in b.label)


def test_di_het_luong():
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    at.multiselect[0].set_value(["TOAN"]).run()
    nut(at, "Tiếp tục").click().run()
    assert at.title[0].value == "Hỏi thêm một chút"                 # chỉ nói "thích Toán" → hỏi thêm
    at.multiselect[0].set_value(["ve_bieu_do", "giai_thich_ket_qua"]).run()
    nut(at, "Tiếp tục").click().run()
    at.multiselect[0].set_value(["GIAO_TIEP"]).run()
    nut(at, "Tiếp tục").click().run()
    assert "Đây có đúng" in at.title[0].value
    nut(at, "xem các hướng nghề").click().run()
    assert not at.exception
    assert at.expander[0].label.startswith("**Phân tích dữ liệu")
    nut(at, "Ghi lại lựa chọn").click().run()
    assert not at.exception and at.title[0].value == "Ghi lại lựa chọn của em"


def test_bo_qua_hoi_them_khi_co_trai_nghiem():
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.multiselect[0].set_value(["TOAN"]).run()
    at.checkbox(key="tn_khao_sat_lop").check().run()
    nut(at, "Tiếp tục").click().run()
    assert "làm tốt" in at.title[0].value                           # bỏ qua bước hỏi thêm
