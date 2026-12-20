import numpy as np

from career_map.evaluation.metrics import chon_nguong, danh_gia, nhan_ma_tran


def test_danh_gia_micro_macro():
    y = np.array([1, 1, 0, 0, 1, 0])
    p = np.array([1, 0, 1, 0, 1, 0])
    ma = ["X", "X", "X", "Y", "Y", "Y"]
    tong, kn = danh_gia(p, y, ma)
    assert (tong["TP"], tong["FP"], tong["FN"]) == (2, 1, 1)
    assert round(tong["micro_F1"], 4) == round(2 * 2 / (2 * 2 + 1 + 1), 4)
    assert tong["so_ky_nang_co_duong"] == 2


def test_chon_nguong_khong_co_duong_dung_mac_dinh():
    assert chon_nguong(np.array([0.2, 0.7]), np.array([0, 0]), "LR") == (0.5, "mac_dinh")


def test_chon_nguong_tach_duoc():
    t, cach = chon_nguong(np.array([0.1, 0.2, 0.8, 0.9]), np.array([0, 0, 1, 1]), "LR")
    assert cach == "chon_F1" and 0.2 < t <= 0.8


def test_nhan_ma_tran():
    assert list(nhan_ma_tran([("1", "A"), ("1", "B")], {("1", "B")})) == [0, 1]


def test_bootstrap_f1_bao_gia_tri_diem():
    import pandas as pd
    from career_map.evaluation.metrics import bootstrap_f1
    rng = np.random.default_rng(0)
    dong = []
    for i in range(60):
        for m in ["X", "Y"]:
            y = int(rng.random() < 0.4)
            dong.append(("A", str(i), m, y, y))                                   # A đúng hết
            dong.append(("C", str(i), m, int(rng.random() < 0.5), y))              # C đoán bừa
    dd = pd.DataFrame(dong, columns=["cau_hinh", "id", "ma", "du_doan", "nhan_nguoi"])
    ci = bootstrap_f1(dd, so_lan=300).set_index("cau_hinh")
    assert ci.loc["A", "micro_F1_thap"] == 1.0
    assert ci.loc["C", "micro_F1_cao"] < 1.0 and ci.loc["C", "chenh_micro_so_voi_A_cao"] < 0
