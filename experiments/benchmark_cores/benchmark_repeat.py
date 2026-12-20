"""Bước 6a – Đo hiệu năng PySpark với 1, 2 và 4 nhân trên CÙNG một mẫu, lặp 3 lần mỗi cấu hình.
Mẫu cố định: A dùng 50% tin của 7 nghề, chọn theo băm id (F.hash(id) % 2 == 0) nên mọi lần chạy giống hệt nhau;
B dùng toàn bộ 110.696 tin (1,39 triệu câu). Mỗi lần chạy là một tiến trình Spark mới.
format("noop") bắt Spark tính hết nhưng không ghi đĩa. Thời gian đọc + cache dữ liệu không tính.
Cách chạy: python3 experiments/benchmark_cores/benchmark_repeat.py <A|B> <số nhân> <lần>"""
import sys, os
from career_map.common.spark_env import *
from pyspark.sql import SparkSession, functions as F
from pyspark.ml.feature import Word2VecModel
from career_map.resources.skills_dictionary import K, ALL
pp, nhan, lan = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
s = (SparkSession.builder.appName(f"B18_{pp}_{nhan}_{lan}").master(f"local[{nhan}]").config("spark.driver.memory", "1500m")
     .config("spark.sql.shuffle.partitions", "16").config("spark.ui.enabled", "false").config("spark.ui.showConsoleProgress", "false")
     .config("spark.sql.execution.arrow.maxRecordsPerBatch", "2000").config("spark.memory.fraction", "0.5").getOrCreate())
d = s.read.parquet(f"{OUT}/silver/tinix_nghe7").select("id", "ma_nghe", "van_ban")
if pp == "A": d = d.filter(F.abs(F.hash("id")) % 2 == 0)
d = d.repartition(12).cache(); n = d.count()
t0 = time.time()
if pp == "A":
    def co(k):
        r = F.col("van_ban").rlike("(?U)" + k["mau"])
        return r if k["ap_dung"] == ALL else (F.col("ma_nghe").isin(k["ap_dung"]) & r)
    d.withColumn("kn", F.array_compact(F.array(*[F.when(co(k), F.lit(k["ma"])) for k in K]))).write.format("noop").mode("overwrite").save()
else:
    from career_map.skills.sentence_model import tach_cau, them_vec, udf_du_doan, doc_tham_so
    m = Word2VecModel.load(f"{W}/mo_hinh/word2vec"); Pm = doc_tham_so(f"{W}/mo_hinh/tham_so_B.npz")
    them_vec(tach_cau(d), m).withColumn("du", udf_du_doan(Pm)("vec_arr", "tu", "ma_nghe")).select("id", "du").write.format("noop").mode("overwrite").save()
tg = round(time.time() - t0, 2)
import pandas as pd
f = f"{OUT}/bang/b6_hieu_nang_lap.csv"
r = pd.DataFrame([{"phuong_phap": pp, "so_nhan": nhan, "lan": lan, "so_tin": n, "thoi_gian_giay": tg, "tin_moi_giay": round(n / tg, 1)}])
r.to_csv(f, mode="a", header=not os.path.exists(f), index=False, encoding="utf-8")
print(json.dumps(r.iloc[0].to_dict(), default=str))
