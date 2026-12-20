"""Đọc file JSON xuất từ công cụ gán nhãn HTML của Dương và tính đồng thuận 28 tin.

Cách dùng:
  python -m career_map.labeling.annotations bang  <file.json> [<file2.json> ...] --ra nhan_tin.csv
      → bảng dài: id, ma, muc (1/2/3), nhan (1 nếu mức 1–2), trang_thai, nguoi
  python -m career_map.labeling.annotations dong_thuan <Tuyen_28.json> <Duong_28.json> --tin tin.csv --ra bao_cao_28
      → tỷ lệ trùng, Cohen's κ trên các cặp (tin, kỹ năng) áp dụng, danh sách bất đồng,
        chênh lệch mức 1 và mức 2 (đề cương 3.2)

`tin.csv` cần cột id, job (mã nghề). Có thể dùng bảng tách tập (tach_tap.csv).
"""
import argparse
import json
import os

import numpy as np
import pandas as pd

from career_map.common.text import doc_pham_vi


def doc_json(duong_dan):
    with open(duong_dan, encoding="utf-8") as f:
        d = json.load(f)
    if "records" not in d:
        raise ValueError(f"{duong_dan}: không phải bản lưu của công cụ gán nhãn (thiếu 'records').")
    return d


def bang_dai(duong_dan, chi_lay_xac_nhan=False):
    """Một dòng cho mỗi (tin, kỹ năng) được chọn ở bất kỳ mức nào, kèm cờ tin trống."""
    d = doc_json(duong_dan)
    nguoi = d.get("who", os.path.basename(duong_dan))
    dong, tin = [], []
    for id_, q in d["records"].items():
        if chi_lay_xac_nhan and q.get("state") != "done":
            continue
        tin.append(dict(id=str(id_), nguoi=nguoi, trang_thai=q.get("state"), tin_trong=bool(q.get("empty"))))
        if not q.get("levels"):   # tin đã đọc nhưng không có mã nào: giữ một dòng để biết tin này có nhãn
            dong.append(dict(id=str(id_), ma="", muc=0, nhan=0, cau_dan="", nguoi=nguoi, trang_thai=q.get("state")))
        for ma, muc in q.get("levels", {}).items():
            dong.append(dict(id=str(id_), ma=ma, muc=int(muc), nhan=int(muc in (1, 2)),
                             cau_dan=q.get("proof", {}).get(ma, ""), nguoi=nguoi, trang_thai=q.get("state")))
    return (pd.DataFrame(dong, columns=["id", "ma", "muc", "nhan", "cau_dan", "nguoi", "trang_thai"]),
            pd.DataFrame(tin, columns=["id", "nguoi", "trang_thai", "tin_trong"]))


def ma_tran_nhan(bang, ds_tin, codes):
    """Ma trận 0/1 trên đúng các cặp áp dụng: index (id, ma)."""
    duong = set(zip(bang.loc[bang.nhan == 1, "id"], bang.loc[bang.nhan == 1, "ma"]))
    cap = [(r.id, k) for r in ds_tin.itertuples() for k in codes[r.job]]
    return pd.Series([int(c in duong) for c in cap], index=pd.MultiIndex.from_tuples(cap, names=["id", "ma"]))


def cohen_kappa(a, b):
    a, b = list(a), list(b)
    n = len(a)
    if n == 0:
        return float("nan"), float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    k = float("nan") if pe == 1 else (po - pe) / (1 - pe)   # κ không xác định thì để trống
    return po, k


def kappa_bootstrap(y1, y2, so_lan=2000, hat_giong=20261219):
    """Khoảng tin cậy 95% cho Cohen's κ, lấy mẫu lại theo TIN (các cặp cùng một tin đi cùng nhau)."""
    rng = np.random.default_rng(hat_giong)
    d = pd.DataFrame(dict(id=y1.index.get_level_values("id"), a=y1.values, b=y2.values))
    nhom = [g[["a", "b"]].values for _, g in d.groupby("id")]
    ks = []
    for _ in range(so_lan):
        m = np.concatenate([nhom[i] for i in rng.integers(0, len(nhom), len(nhom))])
        k = cohen_kappa(m[:, 0], m[:, 1])[1]
        if k == k:
            ks.append(k)
    return (float(np.percentile(ks, 2.5)), float(np.percentile(ks, 97.5))) if ks else (float("nan"), float("nan"))


def dong_thuan(f1, f2, tin_csv, ra, ca_phieu_nhap=False):
    codes, skills, _ = doc_pham_vi()
    t = pd.read_csv(tin_csv, dtype=str)
    b1, t1 = bang_dai(f1, chi_lay_xac_nhan=not ca_phieu_nhap)
    b2, t2 = bang_dai(f2, chi_lay_xac_nhan=not ca_phieu_nhap)
    chua_xac_nhan = {os.path.basename(f): int((bang_dai(f)[1].trang_thai != "done").sum()) for f in (f1, f2)}
    for f, tt in ((f1, t1), (f2, t2)):
        if tt.empty:
            raise SystemExit(f"{os.path.basename(f)}: chưa có phiếu nào đã xác nhận. Chốt bản trong công cụ gán nhãn trước, "
                             "hoặc thêm --ca_phieu_nhap nếu chỉ muốn xem thử.")
    chung = sorted(set(t1.id) & set(t2.id) & set(t.id))
    ds = t[t.id.isin(chung)][["id", "job"]].drop_duplicates("id")
    y1, y2 = ma_tran_nhan(b1, ds, codes), ma_tran_nhan(b2, ds, codes)
    po, k = cohen_kappa(y1, y2)
    # Chênh lệch mức: cả hai cùng chọn nhưng một người mức 1, người kia mức 2
    m1 = b1[b1.nhan == 1].set_index(["id", "ma"]).muc
    m2 = b2[b2.nhan == 1].set_index(["id", "ma"]).muc
    cung = m1.index.intersection(m2.index)
    lech_muc = [(i, m, int(m1[(i, m)]), int(m2[(i, m)])) for i, m in cung if m1[(i, m)] != m2[(i, m)]]
    bat_dong = [(i, m, int(a), int(b)) for (i, m), a, b in zip(y1.index, y1.values, y2.values) if a != b]
    os.makedirs(ra, exist_ok=True)
    pd.DataFrame(bat_dong, columns=["id", "ma", "nguoi_1", "nguoi_2"]).assign(
        ten=lambda x: x.ma.map(lambda m: skills[m]["name"])).to_csv(os.path.join(ra, "bat_dong.csv"), index=False, encoding="utf-8-sig")
    pd.DataFrame(lech_muc, columns=["id", "ma", "muc_nguoi_1", "muc_nguoi_2"]).to_csv(
        os.path.join(ra, "lech_muc_1_2.csv"), index=False, encoding="utf-8-sig")
    tom = dict(so_tin=len(chung), so_cap=int(len(y1)), duong_nguoi_1=int(y1.sum()), duong_nguoi_2=int(y2.sum()),
               ty_le_trung=round(po, 4), cohen_kappa=None if k != k else round(k, 4),
               kappa_95=[round(v, 4) for v in kappa_bootstrap(y1, y2)], phieu_chua_xac_nhan_bi_bo=chua_xac_nhan,
               so_bat_dong=len(bat_dong), so_lech_muc_1_2=len(lech_muc))
    with open(os.path.join(ra, "tom_tat.json"), "w", encoding="utf-8") as f:
        json.dump(tom, f, ensure_ascii=False, indent=1)
    print(json.dumps(tom, ensure_ascii=False))
    return tom


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="lenh", required=True)
    a = sp.add_parser("bang"); a.add_argument("files", nargs="+"); a.add_argument("--ra", required=True)
    a.add_argument("--chi_xac_nhan", action="store_true", help="chỉ lấy phiếu đã xác nhận (state=done)")
    b = sp.add_parser("dong_thuan"); b.add_argument("f1"); b.add_argument("f2")
    b.add_argument("--tin", required=True); b.add_argument("--ra", default="bao_cao_28")
    b.add_argument("--ca_phieu_nhap", action="store_true", help="tính cả phiếu chưa xác nhận (mặc định chỉ lấy phiếu đã xác nhận)")
    x = ap.parse_args()
    if x.lenh == "bang":
        out = pd.concat([bang_dai(f, x.chi_xac_nhan)[0] for f in x.files], ignore_index=True)
        out.to_csv(x.ra, index=False, encoding="utf-8-sig")
        print(x.ra, len(out), "dòng;", out.id.nunique(), "tin")
    else:
        dong_thuan(x.f1, x.f2, x.tin, x.ra, x.ca_phieu_nhap)
