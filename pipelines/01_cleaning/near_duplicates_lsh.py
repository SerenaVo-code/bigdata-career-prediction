"""Bước 3 – Phát hiện tin GẦN trùng bằng MinHash LSH (Spark MLlib) trên một lát dữ liệu:
nhãn ngành 'Kế toán', năm 2025. Mô tả + yêu cầu → token → 3-gram → HashingTF → MinHashLSH → approxSimilarityJoin."""
from career_map.common.spark_env import *
from pyspark.sql import functions as F
from pyspark.ml import Pipeline
from pyspark.ml.feature import RegexTokenizer, NGram, HashingTF, MinHashLSH
t0 = time.time(); s = spark("B3_LSH")
NAM, NGANH, NGUONG = 2025, "Kế toán", 0.3   # Jaccard distance < 0.3  ⇔  giống nhau > 70%
df = (s.read.parquet(f"{OUT}/silver/tinix").filter((F.col("year") == NAM) & F.col("job_industry").contains(NGANH))
        .withColumn("vb", F.lower(F.concat_ws(" ", "job_description", "requirements"))).select("id", "job_title", "company_name", "vb"))
n = df.count()
pipe = Pipeline(stages=[RegexTokenizer(inputCol="vb", outputCol="tu", pattern=r"[^\p{L}\p{N}]+", minTokenLength=1),
                        NGram(n=3, inputCol="tu", outputCol="sh"),
                        HashingTF(inputCol="sh", outputCol="vec", numFeatures=1 << 18, binary=True),
                        MinHashLSH(inputCol="vec", outputCol="hash", numHashTables=5, seed=42)])
m = pipe.fit(df); X = m.transform(df).filter(F.size("sh") > 0).cache()
pairs = (m.stages[-1].approxSimilarityJoin(X, X, NGUONG, distCol="kc")
           .filter(F.col("datasetA.id") < F.col("datasetB.id"))
           .select(F.col("datasetA.id").alias("id_a"), F.col("datasetB.id").alias("id_b"),
                   F.col("datasetA.job_title").alias("chuc_danh_a"), F.col("datasetB.job_title").alias("chuc_danh_b"),
                   F.col("datasetA.company_name").alias("cong_ty_a"), F.col("datasetB.company_name").alias("cong_ty_b"),
                   F.round("kc", 3).alias("khoang_cach_jaccard"))).cache()
n_pairs = pairs.count()
ids = pairs.select(F.col("id_b").alias("id")).distinct().count()   # mỗi cặp giữ id nhỏ, coi id lớn là bản gần trùng
pairs.orderBy("khoang_cach_jaccard").limit(300).toPandas().to_csv(f"{OUT}/bang/lsh_cap_gan_trung_ke_toan_2025_mau.csv", index=False, encoding="utf-8-sig")
cung_cty = pairs.filter(F.col("cong_ty_a") == F.col("cong_ty_b")).count()
res = {"lat_du_lieu": f"{NGANH} {NAM}", "so_tin": n, "nguong_khoang_cach": NGUONG, "so_cap_gan_trung": n_pairs,
       "so_tin_co_the_bo": ids, "ty_le_tin_co_the_bo": round(ids / n, 4), "cap_cung_cong_ty": cung_cty,
       "thoi_gian_giay": round(time.time() - t0, 1)}
log("B3_gan_trung_LSH", res); print(json.dumps(res, ensure_ascii=False))
