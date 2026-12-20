"""Bước 2 – Bảng độ phủ trên dữ liệu silver: năm × nhãn ngành (tách nhãn ghép), năm × cấp bậc; làm sạch VietJobs."""
from career_map.common.spark_env import *
from pyspark.sql import functions as F
from pyspark.sql.functions import pandas_udf
import pandas as pd, unicodedata, re, os
t0 = time.time(); s = spark("B2_do_phu"); D = f"{OUT}/bang"; os.makedirs(D, exist_ok=True)
sv = s.read.parquet(f"{OUT}/silver/tinix")
years = [2022, 2023, 2024, 2025, 2026]
def pivot_csv(df, key, name):
    p = df.groupBy(key).pivot("year", years).count().fillna(0)
    p = p.withColumn("tong", sum(F.col(str(y)) for y in years)).orderBy(F.desc("tong"))
    p.toPandas().to_csv(f"{D}/{name}", index=False, encoding="utf-8-sig"); return p
# nhãn ngành gốc có thể ghép "A / B": tách thành từng nhãn thành phần, một tin được đếm ở mỗi nhãn của nó
nh = sv.withColumn("nganh", F.explode(F.split(F.coalesce("job_industry", F.lit("Chưa xác định")), r"\s*/\s*"))) \
       .withColumn("nganh", F.trim("nganh")).dropDuplicates(["id", "year", "nganh"])
p_ng = pivot_csv(nh, "nganh", "do_phu_nam_x_nganh_thanh_phan.csv")
p_cb = pivot_csv(sv, "cap_bac", "do_phu_nam_x_cap_bac.csv")
n_label_goc = sv.select("job_industry").distinct().count(); n_label_tp = p_ng.count()
# VietJobs: giữ tin ở Việt Nam, chuẩn hóa NFC, khử trùng chính xác
@pandas_udf("string")
def nfc(col: pd.Series) -> pd.Series:
    return col.map(lambda v: None if v is None else re.sub(r"\s+", " ", unicodedata.normalize("NFC", v)).strip())
vj = (s.read.option("header", True).option("multiLine", True).option("encoding", "UTF-8").option("quote", '"').option("escape", '"').csv(RAW_VJ))
n_vj = vj.count()
vj = vj.filter(F.col("country") == "Việt Nam")
for c in ["job_title", "description", "requirements_text", "technical_skills", "soft_skills", "category"]:
    vj = vj.withColumn(c, nfc(F.col(c)))
n_vn = vj.count()
vj = vj.withColumn("khoa", F.sha2(F.lower(F.concat_ws("|", "job_title", "description", "requirements_text")), 256)).dropDuplicates(["khoa"])
vj.write.mode("overwrite").parquet(f"{OUT}/silver/vietjobs")
n_vj_s = s.read.parquet(f"{OUT}/silver/vietjobs").count()
(s.read.parquet(f"{OUT}/silver/vietjobs").groupBy("category").count().orderBy(F.desc("count"))
   .toPandas().to_csv(f"{D}/vietjobs_theo_category.csv", index=False, encoding="utf-8-sig"))
res = {"tinix_so_nhan_nganh_goc": n_label_goc, "tinix_so_nhan_nganh_sau_tach": n_label_tp,
       "vietjobs": {"so_dong_goc": n_vj, "o_viet_nam": n_vn, "sau_khu_trung": n_vj_s},
       "thoi_gian_giay": round(time.time() - t0, 1)}
log("B2_do_phu", res); print(json.dumps(res, ensure_ascii=False))
