"""Bước 4d – Đánh giá A và B trên mẫu nhóm đã gán nhãn (chuẩn vàng): Precision, Recall, F1 + khoảng tin cậy bootstrap.
Đầu vào: thư mục NHAN (mặc định: <thư mục dự án>/05 - Ket qua thuc hien/Buoc 4 - Danh gia/nhan_vang) chứa:
  b3_mau_gan_nhan_<NGHE>.csv          – bản CHỐT (sau khi đã thống nhất các tin chấm đôi)
  b3_mau_gan_nhan_<NGHE>_nguoi2.csv   – (tùy chọn) bản của người chấm thứ 2 cho các tin chấm đôi → tính Cohen's kappa
  Ô kỹ năng: 1 / x / có / true = có; để trống = không. Dòng chưa ghi nguoi_cham bị bỏ qua (chưa chấm).
Để công bằng, A và B được chạy lại trên đúng 4.000 ký tự đầu mà người chấm nhìn thấy.
Đầu ra: bang/b4_danh_gia_tong.csv, bang/b4_danh_gia_theo_ky_nang.csv, bang/b4_dong_thuan_nguoi_cham.csv
"""
import sys, os, glob, re, numpy as np, pandas as pd
from career_map.common.spark_env import *
from pyspark.sql import functions as F
from pyspark.ml.feature import Word2VecModel
from career_map.resources.skills_dictionary import K, ALL, NGHE_CHON
from career_map.skills.sentence_model import tach_cau, them_vec, udf_du_doan, doc_tham_so
t0 = time.time()
NHAN = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("BD_LABELS", f"{W}/labels/gold_sentence_level")
MA = [k["ma"] for k in K]; KD = {k["ma"]: k for k in K}
CO = lambda v: str(v).strip().lower() in {"1", "x", "có", "co", "true", "đ", "yes"}
def doc(fp):
    d = pd.read_csv(fp, dtype=str).fillna("")
    d = d[d.get("nguoi_cham", "") != ""] if "nguoi_cham" in d.columns else d
    ng = re.search(r"b3_mau_gan_nhan_([A-Z_]+?)(_nguoi2)?\.csv$", os.path.basename(fp)).group(1)
    cot = [c for c in d.columns if c in MA]
    return ng, d[["id"] + cot].assign(**{c: d[c].map(CO) for c in cot})
vang, nguoi2 = {}, {}
for fp in sorted(glob.glob(f"{NHAN}/b3_mau_gan_nhan_*.csv")):
    ng, d = doc(fp)
    (nguoi2 if fp.endswith("_nguoi2.csv") else vang)[ng] = d
if not vang: sys.exit(f"Chưa có file nhãn trong: {NHAN}")
ids = pd.concat([d[["id"]] for d in vang.values()]).id.unique().tolist()
s = spark("B14_danh_gia")
d = (s.read.parquet(f"{OUT}/silver/tinix_nghe7").filter(F.col("id").cast("string").isin(ids))
       .withColumn("van_ban", F.substring("van_ban", 1, 4000)))
def co(k):
    r = F.col("van_ban").rlike("(?U)" + k["mau"])
    return r if k["ap_dung"] == ALL else (F.col("ma_nghe").isin(k["ap_dung"]) & r)
A = d.withColumn("A", F.array_compact(F.array(*[F.when(co(k), F.lit(k["ma"])) for k in K]))).select(F.col("id").cast("string").alias("id"), "A").toPandas()
m = Word2VecModel.load(f"{W}/mo_hinh/word2vec"); Pm = doc_tham_so(f"{W}/mo_hinh/tham_so_B.npz")
c = them_vec(tach_cau(d), m).withColumn("du", udf_du_doan(Pm)("vec_arr", "tu", "ma_nghe"))
B = (c.select(F.col("id").cast("string").alias("id"), F.explode("du.ma").alias("k")).groupBy("id").agg(F.collect_set("k").alias("B"))).toPandas()
s.stop()
pred = pd.DataFrame({"id": ids}).merge(A, on="id", how="left").merge(B, on="id", how="left")
pred["A"] = pred.A.map(lambda v: set(v) if isinstance(v, (list, np.ndarray)) else set())
pred["B"] = pred.B.map(lambda v: set(v) if isinstance(v, (list, np.ndarray)) else set())
pred = pred.set_index("id")
# bảng dài: (nghề, tin, kỹ năng) → vàng, A, B
R = []
for ng, g in vang.items():
    for _, r in g.iterrows():
        for k in [c for c in g.columns if c != "id"]:
            R.append((ng, r.id, k, bool(r[k]), k in pred.at[r.id, "A"], k in pred.at[r.id, "B"]))
L = pd.DataFrame(R, columns=["ma_nghe", "id", "ma_ky_nang", "vang", "A", "B"])
def prf(x, col):
    tp = int((x[col] & x.vang).sum()); fp = int((x[col] & ~x.vang).sum()); fn = int((~x[col] & x.vang).sum())
    p = tp / (tp + fp) if tp + fp else np.nan; rc = tp / (tp + fn) if tp + fn else np.nan
    f = 2 * p * rc / (p + rc) if p == p and rc == rc and (p + rc) else np.nan
    return tp, fp, fn, p, rc, f
def boot(x, col, n=1000, seed=1):
    rng = np.random.RandomState(seed); ds = x.id.unique(); g = dict(tuple(x.groupby("id"))); f = []
    for _ in range(n):
        xb = pd.concat([g[i] for i in rng.choice(ds, len(ds))]); f.append(prf(xb, col)[5])
    return np.nanpercentile(f, 2.5), np.nanpercentile(f, 97.5)
tong = []
for pham_vi, x in [("TẤT CẢ", L)] + list(L.groupby("ma_nghe")):
    for col in ["A", "B"]:
        tp, fp, fn, p, rc, f = prf(x, col); lo, hi = boot(x, col, 300 if pham_vi != "TẤT CẢ" else 1000)
        tong.append((pham_vi, col, x.id.nunique(), tp, fp, fn, round(p, 3), round(rc, 3), round(f, 3), round(lo, 3), round(hi, 3)))
T = pd.DataFrame(tong, columns=["pham_vi", "phuong_phap", "so_tin", "TP", "FP", "FN", "Precision", "Recall", "F1", "F1_CI95_thap", "F1_CI95_cao"])
T.to_csv(f"{OUT}/bang/b4_danh_gia_tong.csv", index=False, encoding="utf-8-sig")
kk = []
for k, x in L.groupby("ma_ky_nang"):
    if x.vang.sum() < 5: continue
    a = prf(x, "A"); b = prf(x, "B")
    kk.append((k, KD[k]["ten"], int(x.vang.sum()), round(a[3], 3), round(a[4], 3), round(a[5], 3), round(b[3], 3), round(b[4], 3), round(b[5], 3)))
KK = pd.DataFrame(kk, columns=["ma_ky_nang", "ten", "so_tin_vang_co", "P_A", "R_A", "F1_A", "P_B", "R_B", "F1_B"]).sort_values("so_tin_vang_co", ascending=False)
KK.to_csv(f"{OUT}/bang/b4_danh_gia_theo_ky_nang.csv", index=False, encoding="utf-8-sig")
# đồng thuận giữa 2 người chấm
dt = []
for ng, g2 in nguoi2.items():
    g1 = vang[ng].set_index("id"); g2 = g2.set_index("id"); chung = g1.index.intersection(g2.index)
    cot = [c for c in g1.columns if c in g2.columns]
    a = g1.loc[chung, cot].values.ravel().astype(bool); b = g2.loc[chung, cot].values.ravel().astype(bool)
    po = (a == b).mean(); pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    dt.append((ng, len(chung), round(po, 3), round((po - pe) / (1 - pe), 3) if pe < 1 else None))
pd.DataFrame(dt, columns=["ma_nghe", "so_tin_cham_doi", "ty_le_giong_nhau", "cohen_kappa"]).to_csv(f"{OUT}/bang/b4_dong_thuan_nguoi_cham.csv", index=False, encoding="utf-8-sig")
print(T.to_string(index=False)); print(KK.head(30).to_string(index=False))
log("B14_danh_gia", {"so_tin_vang": int(L.id.nunique()), "thoi_gian_giay": round(time.time() - t0, 1)})
