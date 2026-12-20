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


def bootstrap_f1(dd, so_lan=1000, hat_giong=20261219, moc="A"):
    """Khoảng tin cậy 95% cho micro-F1, macro-F1 và chênh lệch micro-F1 so với cấu hình `moc`,
    lấy mẫu lại theo TIN (mọi cấu hình dùng chung một bộ mẫu lại nên chênh lệch là ghép cặp).
    dd: id, ma, cau_hinh, du_doan, nhan_nguoi trên một tập chấm."""
    rng = np.random.default_rng(hat_giong)
    ids = np.array(sorted(dd.id.unique()))
    ma = sorted(dd.ma.unique())
    W = rng.multinomial(len(ids), np.full(len(ids), 1 / len(ids)), size=so_lan)        # so_lan × số tin
    co_duong = (dd[dd.cau_hinh == dd.cau_hinh.iloc[0]].groupby("ma").nhan_nguoi.sum() > 0).reindex(ma).values

    def ma_tran(g):
        g = g.assign(tp=(g.du_doan == 1) & (g.nhan_nguoi == 1), fp=(g.du_doan == 1) & (g.nhan_nguoi == 0),
                     fn=(g.du_doan == 0) & (g.nhan_nguoi == 1))
        return [g.pivot_table(index="id", columns="ma", values=c, aggfunc="sum", fill_value=0)
                .reindex(index=ids, columns=ma, fill_value=0).values.astype(float) for c in ("tp", "fp", "fn")]

    def f1(tp, fp, fn):
        mau = 2 * tp + fp + fn
        return np.divide(2 * tp, mau, out=np.zeros_like(tp), where=mau > 0)

    mau_lai = {}
    for ch, g in dd.groupby("cau_hinh"):
        TP, FP, FN = (W @ M for M in ma_tran(g))                                       # so_lan × số kỹ năng
        mau_lai[ch] = (f1(TP.sum(1), FP.sum(1), FN.sum(1)), f1(TP, FP, FN)[:, co_duong].mean(1))
    dong = []
    for ch, (mi, mac) in mau_lai.items():
        r = dict(cau_hinh=ch, micro_F1_thap=np.percentile(mi, 2.5), micro_F1_cao=np.percentile(mi, 97.5),
                 macro_F1_thap=np.percentile(mac, 2.5), macro_F1_cao=np.percentile(mac, 97.5))
        if moc in mau_lai and ch != moc:
            d = mi - mau_lai[moc][0]
            r.update(chenh_micro_so_voi_A_thap=np.percentile(d, 2.5), chenh_micro_so_voi_A_cao=np.percentile(d, 97.5))
        dong.append(r)
    return pd.DataFrame(dong)
