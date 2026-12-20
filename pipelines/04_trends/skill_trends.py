"""Bước 5a – Xu hướng kỹ năng 2022→2025 có khoảng tin cậy và kiểm soát độ dài tin.
Với mỗi nghề × kỹ năng × năm × nhóm cấp bậc (tat_ca, dau_vao):
  - tỷ lệ tin có kỹ năng theo A (từ điển) và B (ngữ nghĩa câu), khoảng tin cậy Wilson 95% cho A;
  - tỷ lệ "điều chỉnh độ dài": chuẩn hóa trực tiếp theo 5 nhóm độ dài văn bản (ngũ phân vị chung của nghề, gộp mọi năm),
    tức là trả lời "nếu tin năm nào cũng dài như nhau thì tỷ lệ sẽ là bao nhiêu".
Bảng tóm tắt 2022 vs 2025: chênh lệch thô, chênh lệch sau điều chỉnh, kiểm định 2 tỷ lệ (z), cùng chiều với B hay không.
Đầu ra: bang/b5_xu_huong_ky_nang.csv, bang/b5_thay_doi_2022_2025.csv
"""
import numpy as np, pandas as pd
from math import sqrt
from career_map.common.spark_env import *
from pyspark.sql import functions as F
from career_map.resources.skills_dictionary import K, ALL, NGHE_CHON
from career_map.trends.stats import benjamini_hochberg, cochran_armitage, p_hai_phia, wilson
t0 = time.time(); s = spark("B15_xu_huong")
A = s.read.parquet(f"{OUT}/gold/ky_nang_A").select("id", "year", "ma_nghe", "nhom_cap", "ky_nang_A")
B = s.read.parquet(f"{OUT}/gold/ky_nang_B").select("id", "ky_nang_B")
L = s.read.parquet(f"{OUT}/silver/tinix_nghe7").select("id", F.length("van_ban").alias("do_dai"))
P = A.join(B, "id").join(L, "id").toPandas()
s.stop()
P = P[P.year.between(2022, 2025)].copy()                      # 2026 chưa đủ năm → không đưa vào kiểm định
P["nhom_dd"] = P.groupby("ma_nghe").do_dai.transform(lambda x: pd.qcut(x.rank(method="first"), 5, labels=False))
KD = {k["ma"]: k for k in K}
rows = []
for ng, x0 in P.groupby("ma_nghe"):
    sk = [k["ma"] for k in K if k["ap_dung"] == ALL or ng in k["ap_dung"]]
    for nc in ["tat_ca", "dau_vao"]:
        x = x0 if nc == "tat_ca" else x0[x0.nhom_cap == "dau_vao"]
        w = x.nhom_dd.value_counts(normalize=True).sort_index()            # phân bố độ dài chuẩn (gộp 4 năm)
        for ma in sk:
            a = x.ky_nang_A.map(lambda v: ma in v); b = x.ky_nang_B.map(lambda v: ma in v)
            for y, g in x.groupby("year"):
                n = len(g); ka = int(a[g.index].sum()); kb = int(b[g.index].sum())
                lo, hi = wilson(ka, n)
                r_dd = a[g.index].groupby(g.nhom_dd).mean().reindex(w.index)
                dc = float((r_dd.fillna(r_dd.mean()) * w).sum())
                rows.append((ng, ma, KD[ma]["ten"], KD[ma]["nhom"], nc, int(y), n, ka, ka / n, lo, hi, dc, kb, kb / n))
T = pd.DataFrame(rows, columns=["ma_nghe", "ma_ky_nang", "ten_ky_nang", "nhom", "nhom_cap", "nam", "n_tin", "k_A", "ty_le_A",
                                "A_ci95_thap", "A_ci95_cao", "ty_le_A_dieu_chinh_do_dai", "k_B", "ty_le_B"])
T.round(4).to_csv(f"{OUT}/bang/b5_xu_huong_ky_nang.csv", index=False, encoding="utf-8-sig")
# 2022 vs 2025
a, b = T[T.nam == 2022].set_index(["ma_nghe", "ma_ky_nang", "nhom_cap"]), T[T.nam == 2025].set_index(["ma_nghe", "ma_ky_nang", "nhom_cap"])
D = a[["ten_ky_nang", "nhom"]].copy()
D["n_2022"], D["n_2025"] = a.n_tin, b.n_tin
D["A_2022"], D["A_2025"] = a.ty_le_A, b.ty_le_A
D["A_2022_ci"] = a.A_ci95_thap.round(4).astype(str) + "–" + a.A_ci95_cao.round(4).astype(str)
D["A_2025_ci"] = b.A_ci95_thap.round(4).astype(str) + "–" + b.A_ci95_cao.round(4).astype(str)
D["chenh_tho_diem_pt"] = (b.ty_le_A - a.ty_le_A) * 100
D["chenh_dieu_chinh_do_dai_diem_pt"] = (b.ty_le_A_dieu_chinh_do_dai - a.ty_le_A_dieu_chinh_do_dai) * 100
pp = (a.k_A + b.k_A) / (a.n_tin + b.n_tin); se = np.sqrt(pp * (1 - pp) * (1 / a.n_tin + 1 / b.n_tin))
D["z"] = (b.ty_le_A - a.ty_le_A) / se.replace(0, np.nan)
D["co_y_nghia_5pct"] = D.z.abs() > 1.96
D["p_z"] = D.z.map(p_hai_phia)
# Kiểm định xu hướng trên cả 4 năm 2022–2025 (Cochran–Armitage), không chỉ hai năm đầu – cuối
xh = (T[T.nam.between(2022, 2025)].sort_values("nam").groupby(["ma_nghe", "ma_ky_nang", "nhom_cap"])
      .apply(lambda g: pd.Series(cochran_armitage(g.k_A.values, g.n_tin.values, g.nam.values - 2022),
                                 index=["z_xu_huong_4_nam", "p_xu_huong_4_nam"])))
D = D.join(xh)
# Hiệu chỉnh kiểm định nhiều lần (Benjamini–Hochberg), tính riêng cho từng nhóm cấp bậc
for cot in ["p_z", "p_xu_huong_4_nam"]:
    D["q_" + cot[2:]] = D.groupby(level="nhom_cap")[cot].transform(lambda s: pd.Series(benjamini_hochberg(s.values), index=s.index))
D["B_chenh_diem_pt"] = (b.ty_le_B - a.ty_le_B) * 100
D["B_cung_chieu"] = np.sign(D.chenh_tho_diem_pt.round(6)) == np.sign(D.B_chenh_diem_pt.round(6))
D["ket_luan_cu"] = np.select(
    [D.co_y_nghia_5pct & (D.chenh_tho_diem_pt > 0) & (D.chenh_dieu_chinh_do_dai_diem_pt > 0) & D.B_cung_chieu,
     D.co_y_nghia_5pct & (D.chenh_tho_diem_pt < 0) & (D.chenh_dieu_chinh_do_dai_diem_pt < 0) & D.B_cung_chieu],
    ["TĂNG (vững)", "GIẢM (vững)"], default="chưa rõ")
# Kết luận mới: q < 0,05 cho cả so sánh 2022–2025 và xu hướng 4 năm, cùng chiều sau điều chỉnh độ dài.
# Không dùng B làm bằng chứng vì B học từ nhãn của A (B_cung_chieu chỉ để tham khảo).
tang = (D.q_z < 0.05) & (D.q_xu_huong_4_nam < 0.05) & (D.z_xu_huong_4_nam > 0) & (D.chenh_tho_diem_pt > 0) & (D.chenh_dieu_chinh_do_dai_diem_pt > 0)
giam = (D.q_z < 0.05) & (D.q_xu_huong_4_nam < 0.05) & (D.z_xu_huong_4_nam < 0) & (D.chenh_tho_diem_pt < 0) & (D.chenh_dieu_chinh_do_dai_diem_pt < 0)
D["ket_luan"] = np.select([tang, giam], ["TĂNG (vững)", "GIẢM (vững)"], default="chưa rõ")
D = D.reset_index().round(4)
D.sort_values(["nhom_cap", "ma_nghe", "chenh_dieu_chinh_do_dai_diem_pt"], ascending=[False, True, False]) \
 .to_csv(f"{OUT}/bang/b5_thay_doi_2022_2025.csv", index=False, encoding="utf-8-sig")
tc = D[D.nhom_cap == "tat_ca"]
res = {"so_cap_nghe_ky_nang": int(len(tc)), "tang_vung": int((tc.ket_luan == "TĂNG (vững)").sum()),
       "giam_vung": int((tc.ket_luan == "GIẢM (vững)").sum()), "chua_ro": int((tc.ket_luan == "chưa rõ").sum()),
       "cach_cu_tang_vung": int((tc.ket_luan_cu == "TĂNG (vững)").sum()), "cach_cu_giam_vung": int((tc.ket_luan_cu == "GIẢM (vững)").sum()),
       "thoi_gian_giay": round(time.time() - t0, 1)}
log("B15_xu_huong", res); print(json.dumps(res, ensure_ascii=False))
pd.set_option("display.width", 250)
for ng, x in tc.groupby("ma_nghe"):
    x = x[x.ket_luan != "chưa rõ"].sort_values("chenh_dieu_chinh_do_dai_diem_pt")
    print("\n==", ng); print(pd.concat([x.tail(6), x.head(4)])[["ma_ky_nang", "A_2022", "A_2025", "chenh_tho_diem_pt", "chenh_dieu_chinh_do_dai_diem_pt", "B_chenh_diem_pt", "ket_luan"]].drop_duplicates().to_string(index=False))
