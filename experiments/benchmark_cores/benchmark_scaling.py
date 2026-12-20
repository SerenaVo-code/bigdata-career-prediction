"""Bước 5b – Đo hiệu năng khi tăng quy mô dữ liệu và số nhân (cùng một máy).
Cách chạy: python3 experiments/benchmark_cores/benchmark_scaling.py <A|B> <tỷ lệ dữ liệu 0.1|0.5|1.0> [số nhân, mặc định 3]
  A = dò 104 kỹ năng bằng từ điển trên văn bản tin;  B = tách câu + Word2Vec + chấm mô hình trên mọi câu.
Dùng format("noop") để Spark tính toàn bộ nhưng không ghi đĩa → đo đúng thời gian xử lý.
Kết quả được nối vào bang/b5_hieu_nang.csv
"""
import sys, os
from career_map.common.spark_env import *
from pyspark.sql import SparkSession, functions as F
from pyspark.ml.feature import Word2VecModel
from career_map.resources.skills_dictionary import K, ALL
pp, frac = sys.argv[1], float(sys.argv[2]); nhan = int(sys.argv[3]) if len(sys.argv) > 3 else 3
s = (SparkSession.builder.appName(f"B16_{pp}_{frac}_{nhan}").master(f"local[{nhan}]").config("spark.driver.memory", "1500m")
     .config("spark.sql.shuffle.partitions", "16").config("spark.ui.enabled", "false").config("spark.ui.showConsoleProgress", "false")
     .config("spark.sql.execution.arrow.maxRecordsPerBatch", "2000").config("spark.memory.fraction", "0.5").getOrCreate())
d = s.read.parquet(f"{OUT}/silver/tinix_nghe7").select("id", "ma_nghe", "van_ban")
if frac < 1: d = d.sample(fraction=frac, seed=1)
d = d.repartition(12).cache(); n = d.count()                # đọc + cache trước, không tính vào thời gian
t0 = time.time()
if pp == "A":
    def co(k):
        r = F.col("van_ban").rlike("(?U)" + k["mau"])
        return r if k["ap_dung"] == ALL else (F.col("ma_nghe").isin(k["ap_dung"]) & r)
    d.withColumn("kn", F.array_compact(F.array(*[F.when(co(k), F.lit(k["ma"])) for k in K]))).write.format("noop").mode("overwrite").save()
    so_cau = None
else:
    from career_map.skills.sentence_model import tach_cau, them_vec, udf_du_doan, doc_tham_so
    m = Word2VecModel.load(f"{W}/mo_hinh/word2vec"); Pm = doc_tham_so(f"{W}/mo_hinh/tham_so_B.npz")
    them_vec(tach_cau(d), m).withColumn("du", udf_du_doan(Pm)("vec_arr", "tu", "ma_nghe")).select("id", "du") \
        .write.format("noop").mode("overwrite").save()
tg = round(time.time() - t0, 1)
if pp == "B":
    from career_map.skills.sentence_model import tach_cau
    so_cau = tach_cau(d).count()
import pandas as pd
f = f"{OUT}/bang/b5_hieu_nang.csv"
r = pd.DataFrame([{"phuong_phap": pp, "ty_le_du_lieu": frac, "so_nhan": nhan, "so_tin": n, "so_cau": so_cau, "thoi_gian_giay": tg,
                   "tin_moi_giay": round(n / tg, 1) if tg else None}])
r.to_csv(f, mode="a", header=not os.path.exists(f), index=False, encoding="utf-8")
print(json.dumps(r.iloc[0].to_dict(), ensure_ascii=False, default=str))
