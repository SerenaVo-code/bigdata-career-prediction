"""Độ đo và chọn ngưỡng dùng chung cho thực nghiệm nhận diện kỹ năng (đề cương DS200-2R, mục 2.4 và 3.2)."""
import numpy as np
import pandas as pd

NGUONG_MAC_DINH = {"LR": 0.5, "SVM": 0.0}
SO_LUOT_THU = 41          # cùng số lượt thử ngưỡng cho mọi kỹ năng, mọi cấu hình

def chon_nguong(s, y, thuat_toan):
    """Ngưỡng tối đa F1 trên tập hiệu chỉnh; thiếu mẫu dương thì dùng ngưỡng mặc định."""
    if len(y) == 0 or y.sum() == 0:
        return NGUONG_MAC_DINH[thuat_toan], "mac_dinh"
    ung_vien = np.unique(np.quantile(s, np.linspace(0, 1, SO_LUOT_THU)))
    tot, nguong = -1.0, NGUONG_MAC_DINH[thuat_toan]
    for t in ung_vien:
        p = s >= t
        tp = int((p & (y == 1)).sum()); fp = int((p & (y == 0)).sum()); fn = int((~p & (y == 1)).sum())
        f1 = 2 * tp / (2 * tp + fp + fn) if tp else 0.0
        if f1 > tot:
            tot, nguong = f1, float(t)
    return nguong, "chon_F1"


def nhan_ma_tran(cap, duong):
    return np.array([int(c in duong) for c in cap], dtype=np.int8)


def danh_gia(pred, y, ma):
    """pred, y: mảng 0/1 trên các quyết định; ma: mã kỹ năng tương ứng → (tổng, theo kỹ năng)."""
    d = pd.DataFrame(dict(ma=ma, p=pred, y=y))
    d["tp"] = (d.p == 1) & (d.y == 1); d["fp"] = (d.p == 1) & (d.y == 0); d["fn"] = (d.p == 0) & (d.y == 1)
    k = d.groupby("ma")[["tp", "fp", "fn", "y"]].sum().rename(columns={"y": "so_duong"})
    k["P"] = k.tp / (k.tp + k.fp).replace(0, np.nan)
    k["R"] = k.tp / (k.tp + k.fn).replace(0, np.nan)
    k["F1"] = (2 * k.tp / (2 * k.tp + k.fp + k.fn).replace(0, np.nan)).fillna(0.0)
    TP, FP, FN = int(k.tp.sum()), int(k.fp.sum()), int(k.fn.sum())
    co_duong = k[k.so_duong > 0]
    tong = dict(TP=TP, FP=FP, FN=FN, so_quyet_dinh=len(d),
                micro_P=TP / (TP + FP) if TP + FP else np.nan, micro_R=TP / (TP + FN) if TP + FN else np.nan,
                micro_F1=2 * TP / (2 * TP + FP + FN) if TP else 0.0,
                macro_F1=float(co_duong.F1.mean()) if len(co_duong) else np.nan,
                so_ky_nang_co_duong=len(co_duong), so_ky_nang_duoi_5_duong=int((co_duong.so_duong < 5).sum()))
    return tong, k.reset_index()
