"""Bước 3a – Gắn mã nghề cho TỪNG tin (bước 2 mới chỉ tạo bảng tổng hợp).
Dùng đúng luật của bước 2 (career_map/resources/occupation_rules.py), 2 lượt: chức danh chuẩn → tiêu đề gốc.
Đầu ra:
  gold/nghe_tung_tin   : id, year, ma_nghe, nhom_cap cho mọi tin đã gán (31 nghề) – dùng cho website
  silver/tinix_nghe7   : tin của 7 nghề đã chọn + văn bản (mô tả + yêu cầu, viết thường) – đầu vào dò kỹ năng
"""
from career_map.common.spark_env import *
from pyspark.sql import functions as F
import pandas as pd
from career_map.resources.occupation_rules import gan, DAU_VAO
from career_map.resources.skills_dictionary import NGHE_CHON
t0 = time.time(); s = spark("B7_gan_nghe_tung_tin")
v = s.read.parquet(f"{OUT}/silver/tinix_v2")
TD = F.lower(F.regexp_replace("job_title", r"[^\p{L}\p{N}]+", " "))     # giống hệt b6
sch = "chuc_danh_chuan string, ma_nghe string"
# lượt 1: theo chức danh chuẩn
cd = v.select("chuc_danh_chuan").distinct().toPandas()
cd["ma_nghe"] = cd.chuc_danh_chuan.map(gan)
m1 = s.createDataFrame(cd.dropna()[["chuc_danh_chuan", "ma_nghe"]], sch)
# lượt 2: chức danh chưa gán → thử theo tiêu đề gốc
chua = s.createDataFrame(cd[cd.ma_nghe.isna()][["chuc_danh_chuan"]], "chuc_danh_chuan string")
td = v.join(F.broadcast(chua), "chuc_danh_chuan").select("chuc_danh_chuan", TD.alias("tieu_de")).distinct().toPandas()
td["ma_nghe2"] = td.tieu_de.map(gan)
m2 = s.createDataFrame(td.dropna()[["chuc_danh_chuan", "tieu_de", "ma_nghe2"]], "chuc_danh_chuan string, tieu_de string, ma_nghe2 string")
x = (v.withColumn("tieu_de", TD)
       .join(F.broadcast(m1), "chuc_danh_chuan", "left")
       .join(F.broadcast(m2), ["chuc_danh_chuan", "tieu_de"], "left")
       .withColumn("ma_nghe", F.coalesce("ma_nghe", "ma_nghe2"))
       .filter(F.col("ma_nghe").isNotNull())
       .withColumn("nhom_cap", F.when(F.col("cap_bac").isin(DAU_VAO), "dau_vao")
                                .when(F.col("cap_bac") == "Chưa rõ", "chua_ro").otherwise("cap_cao")))
x.select("id", "year", "ma_nghe", "cap_bac", "nhom_cap").write.mode("overwrite").partitionBy("year").parquet(f"{OUT}/gold/nghe_tung_tin")
(x.filter(F.col("ma_nghe").isin(NGHE_CHON))
  .withColumn("van_ban", F.lower(F.concat_ws(" \n ", F.coalesce("job_description", F.lit("")), F.coalesce("requirements", F.lit("")))))
  .select("id", "year", "ma_nghe", "cap_bac", "nhom_cap", "company_name", "job_title", "van_ban")
  .repartition(8, "year").write.mode("overwrite").partitionBy("year").parquet(f"{OUT}/silver/tinix_nghe7"))
g = s.read.parquet(f"{OUT}/gold/nghe_tung_tin")
tong = {r["ma_nghe"]: r["count"] for r in g.groupBy("ma_nghe").count().collect()}
n7 = s.read.parquet(f"{OUT}/silver/tinix_nghe7")
theo = n7.groupBy("ma_nghe").pivot("year").count().toPandas().set_index("ma_nghe").to_dict("index")
res = {"tin_da_gan_nghe": int(sum(tong.values())), "so_tin_7_nghe": int(n7.count()), "nghe7_theo_nam": theo,
       "ghi_chu": "tin_da_gan_nghe phải = 419.255 (khớp bước 2)", "thoi_gian_giay": round(time.time() - t0, 1)}
log("B7_gan_nghe_tung_tin", res); print(json.dumps(res, ensure_ascii=False, default=int))
