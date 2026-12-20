"""Bước 5 – Gom cụm chức danh bằng TF-IDF + K-Means (Spark MLlib) để GỢI Ý nhóm nghề.
Chỉ dùng chức danh chuẩn hóa có ≥ 3 tin (phủ ~78% số tin), trọng số = số tin. Bỏ từ chỉ cấp bậc trước khi vector hóa.
Chọn k theo Silhouette (cosine) trong {20, 30, 40, 50, 60}."""
from career_map.common.spark_env import *
from pyspark.sql import functions as F
from pyspark.ml import Pipeline
from pyspark.ml.feature import RegexTokenizer, NGram, HashingTF, IDF, Normalizer
from pyspark.ml.clustering import KMeans
from pyspark.ml.evaluation import ClusteringEvaluator
t0 = time.time(); s = spark("B5_kmeans")
v2 = s.read.parquet(f"{OUT}/silver/tinix_v2")
tt = v2.groupBy("chuc_danh_chuan").agg(F.count("*").alias("so_tin")).filter("so_tin >= 3")
cap = r"\b(nhân viên|chuyên viên|trưởng phòng|phó phòng|trưởng nhóm|trưởng|giám đốc|phó giám đốc|quản lý|thực tập sinh|thực tập|cộng tác viên|senior|junior|leader|manager|executive|intern|staff|chuyên gia|trợ lý|giám sát|tổ trưởng)\b"
tt = tt.withColumn("vb", F.trim(F.regexp_replace(F.regexp_replace("chuc_danh_chuan", cap, " "), r"\s+", " "))) \
       .withColumn("vb", F.when(F.length("vb") > 0, F.col("vb")).otherwise(F.col("chuc_danh_chuan"))).cache()
tok = RegexTokenizer(inputCol="vb", outputCol="am_tiet", pattern=r"\s+")
bi = NGram(n=2, inputCol="am_tiet", outputCol="cap_am_tiet")
X = Pipeline(stages=[tok, bi]).fit(tt).transform(tt).withColumn("tu", F.concat("am_tiet", "cap_am_tiet"))
X = Pipeline(stages=[HashingTF(inputCol="tu", outputCol="tf", numFeatures=1 << 16), IDF(inputCol="tf", outputCol="tfidf"),
                     Normalizer(inputCol="tfidf", outputCol="features")]).fit(X).transform(X).cache()
ev = ClusteringEvaluator(featuresCol="features", distanceMeasure="cosine")
diem = {}
for k in [20, 30, 40, 50, 60]:
    m = KMeans(k=k, seed=42, featuresCol="features", weightCol="so_tin", maxIter=30).fit(X)
    diem[k] = round(ev.evaluate(m.transform(X)), 4); print(k, diem[k], round(time.time() - t0))
k_best = max(diem, key=diem.get)
m = KMeans(k=k_best, seed=42, featuresCol="features", weightCol="so_tin", maxIter=30).fit(X)
P = m.transform(X).select("chuc_danh_chuan", "so_tin", "prediction").toPandas()
P.to_csv(f"{OUT}/bang/kmeans_chuc_danh_gan_cum.csv", index=False, encoding="utf-8-sig")
tong = P.groupby("prediction")["so_tin"].sum().sort_values(ascending=False)
rows = []
for c, n in tong.items():
    top = P[P.prediction == c].sort_values("so_tin", ascending=False).head(8)
    rows.append({"cum": c, "so_tin": int(n), "so_chuc_danh": int((P.prediction == c).sum()),
                 "chuc_danh_tieu_bieu": " | ".join(top.chuc_danh_chuan)})
import pandas as pd
pd.DataFrame(rows).to_csv(f"{OUT}/bang/kmeans_tom_tat_cum.csv", index=False, encoding="utf-8-sig")
res = {"so_chuc_danh_dua_vao": len(P), "silhouette_theo_k": diem, "k_chon": k_best, "thoi_gian_giay": round(time.time() - t0, 1)}
log("B5_kmeans_chuc_danh", res); print(json.dumps(res, ensure_ascii=False))
