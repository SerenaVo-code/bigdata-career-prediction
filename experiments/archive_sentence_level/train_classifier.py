"""Bước 4c – Phương pháp B: phân loại kỹ năng theo NGỮ NGHĨA của câu.
Ý tưởng (giám sát yếu – weak supervision):
  1) Mỗi câu → [vector nghĩa = trung bình vector Word2Vec của các "từ" (b12) | túi từ băm 2^15 chiều].
  2) Với mỗi kỹ năng, huấn luyện hồi quy logistic (cân bằng lớp) trên mẫu câu ngẫu nhiên + câu dương bổ sung cho kỹ năng hiếm,
     nhãn = kết quả từ điển A ở mức câu; ngưỡng riêng từng kỹ năng chọn trên tập kiểm (tách theo tin).
     Vì đầu vào có vector nghĩa, mô hình nhận ra được cả câu diễn đạt khác từ điển (ví dụ "hoạch toán", "ai/ml"),
     nhưng cũng có thể nhầm khi cùng chữ khác nghĩa (ví dụ "ps, ai" = Adobe Illustrator).
  3) Chấm toàn bộ câu bằng Spark (pandas_udf, nhân ma trận). Tin có kỹ năng nếu ≥ 1 câu có xác suất ≥ ngưỡng của kỹ năng đó.
     Lưu lại câu bằng chứng có xác suất cao nhất cho mỗi (tin, kỹ năng) → website trích dẫn được câu gốc.
Cách chạy:  python3 experiments/archive_sentence_level/train_classifier.py huan_luyen 60000 500 <phần 0..2> 3   (3 lượt) → python3 experiments/archive_sentence_level/train_classifier.py gop
            python3 experiments/archive_sentence_level/train_classifier.py 2022 … 2026
            python3 experiments/archive_sentence_level/train_classifier.py tong_hop
"""
import sys, numpy as np, pandas as pd
from career_map.common.spark_env import *
from pyspark.sql import functions as F, Window
from pyspark.ml.feature import Word2VecModel
from career_map.resources.skills_dictionary import K, ALL, NGHE_CHON
from career_map.skills.sentence_model import them_vec, udf_du_doan, doc_tham_so, ma_tran_ap_dung, dac_trung
t0 = time.time(); arg = sys.argv[1] if len(sys.argv) > 1 else "tong_hop"
s = spark(f"B13_{arg}")
MH = f"{W}/mo_hinh"; G = f"{OUT}/gold"
if arg == "huan_luyen":
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import f1_score
    m = Word2VecModel.load(f"{MH}/word2vec")
    c = s.read.parquet(f"{OUT}/silver/cau_nghe7").select("id", "stt_cau", "ma_nghe", "tu", "nhan_A")
    N_TN = int(sys.argv[2]) if len(sys.argv) > 2 else 60000; N_THEM = int(sys.argv[3]) if len(sys.argv) > 3 else 500
    tong = c.count(); frac = min(1.0, N_TN / tong)
    tn = c.sample(fraction=frac, seed=7).withColumn("tu_nhien", F.lit(1))
    # bổ sung câu dương cho kỹ năng hiếm (≈ N_THEM câu/kỹ năng) – chỉ dùng để HỌC, không dùng để chọn ngưỡng
    dem = {r["k"]: r["n"] for r in c.select(F.explode("nhan_A").alias("k")).groupBy("k").agg(F.count("*").alias("n")).collect()}
    tl = F.create_map(*[x for k, n in dem.items() for x in (F.lit(k), F.lit(min(1.0, N_THEM / n)))])
    bs_ = c.withColumn("u", F.rand(11)).filter(F.exists("nhan_A", lambda k: F.col("u") < tl[k])).drop("u").withColumn("tu_nhien", F.lit(0))
    print("dem xong", round(time.time() - t0, 1), flush=True)
    P = them_vec(tn.unionByName(bs_), m).select("id", "stt_cau", "ma_nghe", "tu", "vec_arr", "nhan_A", "tu_nhien").toPandas()
    print("toPandas", len(P), round(time.time() - t0, 1), flush=True)
    P = P.sort_values("tu_nhien", ascending=False).drop_duplicates(["id", "stt_cau"]).reset_index(drop=True)
    s.stop()
    V = np.stack(P.vec_arr.values).astype(np.float32)
    nat = P.tu_nhien.values == 1
    mu = V[nat].mean(0); sd = V[nat].std(0) + 1e-6
    Xs = dac_trung(P.tu.values, P.vec_arr.values, mu, sd)
    # chia theo TIN: 20% số tin của mẫu tự nhiên làm tập kiểm (chọn ngưỡng + đo độ khớp với A)
    rng = np.random.RandomState(7); ids = P.id[nat].unique(); kiem = set(rng.choice(ids, size=len(ids) // 5, replace=False))
    is_kiem = P.id.isin(kiem).values
    AP = ma_tran_ap_dung([k["ma"] for k in K]); idx = {n: i for i, n in enumerate(NGHE_CHON)}; hang = P.ma_nghe.map(idx).values
    NHAN = [set(a) for a in P.nhan_A.values]
    def hoc_mot(j, k):
        dung = AP[hang, j] > 0
        y = np.array([k["ma"] in a for a in NHAN])
        hoc, kt = dung & ~is_kiem, dung & is_kiem & nat
        if y[hoc].sum() < 30:                         # quá ít câu dương để học → B bỏ qua kỹ năng này
            return (k["ma"], None, None, None, (k["ma"], int(y[hoc].sum()), None, None, "bỏ qua (< 30 câu dương)"))
        lr = LogisticRegression(C=1.0, solver="liblinear", class_weight="balanced").fit(Xs[hoc], y[hoc])
        p = lr.predict_proba(Xs[kt])[:, 1]
        luoi = np.arange(0.5, 0.995, 0.01); f1s = [f1_score(y[kt], p >= t, zero_division=0) for t in luoi] if y[kt].sum() > 0 else [0]
        t_tot = float(luoi[int(np.argmax(f1s))]) if y[kt].sum() > 0 else 0.9
        return (k["ma"], lr.coef_[0].astype(np.float32), float(lr.intercept_[0]), t_tot,
                (k["ma"], int(y[hoc].sum()), round(max(f1s), 3) if y[kt].sum() > 0 else None, round(t_tot, 2), "đã học"))
    print("dac trung xong", Xs.shape, round(time.time() - t0, 1), flush=True)
    PHAN = int(sys.argv[4]) if len(sys.argv) > 4 else 0; SO_PHAN = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    KQ = [hoc_mot(j, k) for j, k in enumerate(K) if j % SO_PHAN == PHAN]     # chia kỹ năng thành nhiều lượt chạy (giới hạn 3 phút/lượt)
    Ws = [r[1] for r in KQ if r[1] is not None]; bs = [r[2] for r in KQ if r[1] is not None]
    TH = [r[3] for r in KQ if r[1] is not None]; SK = [r[0] for r in KQ if r[1] is not None]; bc = [r[4] for r in KQ]
    np.savez(f"{MH}/tham_so_B_phan{PHAN}.npz", mu=mu, sd=sd, W=np.array(Ws, dtype=np.float32), b=np.array(bs, dtype=np.float32),
             t=np.array(TH, dtype=np.float32), ky_nang=np.array(SK))
    pd.DataFrame(bc, columns=["ma_ky_nang", "so_cau_duong_tap_hoc", "F1_khop_voi_A_tap_kiem", "nguong", "trang_thai"]) \
      .to_csv(f"{MH}/huan_luyen_phan{PHAN}.csv", index=False, encoding="utf-8-sig")
    res = {"phan": PHAN, "so_cau_mau": int(len(P)), "so_cau_tu_nhien": int(nat.sum()), "so_ky_nang_hoc_duoc": len(SK),
           "thoi_gian_giay": round(time.time() - t0, 1)}
    log(f"B13_huan_luyen_phan{PHAN}", res); print(json.dumps(res, ensure_ascii=False))
elif arg == "gop":                                   # gộp các lượt huấn luyện thành một bộ tham số
    import glob
    ps = sorted(glob.glob(f"{MH}/tham_so_B_phan*.npz")); Z = [np.load(p, allow_pickle=True) for p in ps]
    np.savez(f"{MH}/tham_so_B.npz", mu=Z[0]["mu"], sd=Z[0]["sd"], W=np.vstack([z["W"] for z in Z]), b=np.concatenate([z["b"] for z in Z]),
             t=np.concatenate([z["t"] for z in Z]), ky_nang=np.concatenate([z["ky_nang"] for z in Z]))
    bc = pd.concat([pd.read_csv(p) for p in sorted(glob.glob(f"{MH}/huan_luyen_phan*.csv"))])
    bc.to_csv(f"{OUT}/bang/b4_B_huan_luyen.csv", index=False, encoding="utf-8-sig")
    res = {"so_ky_nang_hoc_duoc": int((bc.trang_thai == "đã học").sum()), "so_ky_nang_bo_qua": int((bc.trang_thai != "đã học").sum()),
           "F1_khop_A_trung_vi": round(float(bc.F1_khop_voi_A_tap_kiem.median()), 3)}
    log("B13_huan_luyen", res); print(json.dumps(res, ensure_ascii=False))
elif arg != "tong_hop":
    y = int(arg)
    m = Word2VecModel.load(f"{MH}/word2vec"); Pm = doc_tham_so(f"{MH}/tham_so_B.npz")
    c = s.read.parquet(f"{OUT}/silver/cau_nghe7/year={y}").select("id", "ma_nghe", "nhom_cap", "stt_cau", "cau", "tu")
    c = them_vec(c, m).withColumn("du_doan", udf_du_doan(Pm)("vec_arr", "tu", "ma_nghe")).drop("vec_arr", "tu")
    e = c.select("id", "ma_nghe", "nhom_cap", "cau", F.explode("du_doan").alias("d")) \
         .select("id", "ma_nghe", "nhom_cap", "cau", F.col("d.ma").alias("ma_ky_nang"), F.col("d.p").alias("p"))
    w = Window.partitionBy("id", "ma_ky_nang").orderBy(F.desc("p"))
    bc = e.withColumn("r", F.row_number().over(w)).filter("r = 1").drop("r").cache()
    bc.coalesce(2).write.mode("overwrite").parquet(f"{G}/bang_chung_B/year={y}")
    tin = s.read.parquet(f"{OUT}/silver/tinix_nghe7").filter(F.col("year") == y).select("id", "ma_nghe", "nhom_cap")
    kn = bc.groupBy("id").agg(F.collect_set("ma_ky_nang").alias("ky_nang_B"))
    out = tin.join(kn, "id", "left").withColumn("ky_nang_B", F.coalesce("ky_nang_B", F.array().cast("array<string>")))
    out.coalesce(2).write.mode("overwrite").parquet(f"{G}/ky_nang_B/year={y}")
    res = {"nam": y, "so_tin": s.read.parquet(f"{G}/ky_nang_B/year={y}").count(), "thoi_gian_giay": round(time.time() - t0, 1)}
    log(f"B13_cham_{y}", res); print(json.dumps(res, ensure_ascii=False))
else:
    A = s.read.parquet(f"{G}/ky_nang_A").select("id", "year", "ma_nghe", "nhom_cap", "ky_nang_A")
    B = s.read.parquet(f"{G}/ky_nang_B").select("id", "ky_nang_B")
    AB = A.join(B, "id").cache()
    # tỷ lệ theo nghề × năm cho A và B (tất cả cấp bậc)
    n = AB.groupBy("ma_nghe", "year").agg(F.count("*").alias("n_tin"))
    def ty_le(cot, ten):
        return (AB.select("ma_nghe", "year", F.explode(cot).alias("ma_ky_nang")).groupBy("ma_nghe", "year", "ma_ky_nang")
                  .agg(F.count("*").alias(ten)))
    t = (ty_le("ky_nang_A", "n_A").join(ty_le("ky_nang_B", "n_B"), ["ma_nghe", "year", "ma_ky_nang"], "full").fillna(0)
           .join(n, ["ma_nghe", "year"]))
    T = t.toPandas(); T["ty_le_A"] = (T.n_A / T.n_tin).round(4); T["ty_le_B"] = (T.n_B / T.n_tin).round(4)
    T.sort_values(["ma_nghe", "ma_ky_nang", "year"]).to_csv(f"{OUT}/bang/b4_A_B_ty_le_theo_nam.csv", index=False, encoding="utf-8-sig")
    # đồng thuận A–B ở mức tin, theo nghề × kỹ năng (toàn bộ năm)
    ex = AB.select("id", "ma_nghe", "ky_nang_A", "ky_nang_B")
    rows = []
    Pd = ex.toPandas()
    for ng, x in Pd.groupby("ma_nghe"):
        for k in K:
            if not (k["ap_dung"] == ALL or ng in k["ap_dung"]): continue
            a = x.ky_nang_A.map(lambda v, mk=k["ma"]: mk in v).values; b = x.ky_nang_B.map(lambda v, mk=k["ma"]: mk in v).values
            n_ = len(a); po = (a == b).mean(); pa, pb = a.mean(), b.mean(); pe = pa * pb + (1 - pa) * (1 - pb)
            kappa = None if pe == 1 else round((po - pe) / (1 - pe), 3)
            rows.append((ng, k["ma"], n_, int(a.sum()), int(b.sum()), int((a & b).sum()), int((a & ~b).sum()), int((~a & b).sum()), kappa))
    D = pd.DataFrame(rows, columns=["ma_nghe", "ma_ky_nang", "n_tin", "A_co", "B_co", "ca_hai", "chi_A", "chi_B", "kappa_A_B"])
    D.to_csv(f"{OUT}/bang/b4_dong_thuan_A_B.csv", index=False, encoding="utf-8-sig")
    tongA = int(D.A_co.sum()); tongB = int(D.B_co.sum()); hai = int(D.ca_hai.sum())
    res = {"luot_A": tongA, "luot_B": tongB, "ca_hai": hai, "ty_le_B_trung_A": round(hai / max(tongA, 1), 4),
           "ty_le_A_trung_B": round(hai / max(tongB, 1), 4), "kappa_trung_vi": float(D.kappa_A_B.dropna().median()),
           "thoi_gian_giay": round(time.time() - t0, 1)}
    log("B13_tong_hop", res); print(json.dumps(res, ensure_ascii=False))
