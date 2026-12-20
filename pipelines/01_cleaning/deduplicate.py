"""Bước 1b – Khử trùng trên toàn bộ 2022–2026, ghi silver/tinix (partitionBy year) và nhật ký.
Quy tắc: giữ 1 tin cho mỗi (khóa chuẩn hóa, năm). Khóa chuẩn hóa = SHA-256 của chức danh|công ty|mô tả|yêu cầu
sau khi viết thường và bỏ mọi ký tự không phải chữ cái. Tin lặp lại ở năm sau được giữ nhưng đánh dấu lap_lai_tu_nam_truoc."""
from career_map.common.spark_env import *
from pyspark.sql import functions as F, Window
t0 = time.time(); s = spark("B1b_khu_trung")
df = s.read.parquet(f"{OUT}/tmp_b1a")
n_raw = df.count()
v = df.filter("hop_le")
n_valid = v.count()
n_after_exact = v.select("khoa_chinh_xac", "year").distinct().count()
w = Window.partitionBy("khoa_chuan_hoa", "year").orderBy("id")
dd = v.withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn")
first = dd.groupBy("khoa_chuan_hoa").agg(F.min("year").alias("nam_dau"))
dd = (dd.join(first, "khoa_chuan_hoa").withColumn("lap_lai_tu_nam_truoc", F.col("year") > F.col("nam_dau"))
        .select("id", "year", "job_title", "company_name", "location", "job_industry", "cap_bac", "job_position",
                "experience_level", "education_level", "salary", "job_type", "job_description", "requirements",
                "khoa_chuan_hoa", "lap_lai_tu_nam_truoc"))
dd.repartition(10, "year").write.mode("overwrite").partitionBy("year").parquet(f"{OUT}/silver/tinix")
sv = s.read.parquet(f"{OUT}/silver/tinix")
rows = (sv.groupBy("year").agg(F.count("*").alias("n"), F.sum(F.col("lap_lai_tu_nam_truoc").cast("int")).alias("lap")).orderBy("year").collect())
raw_y = {r["year"]: r["count"] for r in df.groupBy("year").count().collect()}
theo_nam = {str(r["year"]): {"so_dong_goc": raw_y[r["year"]], "so_tin_silver": r["n"], "trong_do_lap_lai_tu_nam_truoc": r["lap"]} for r in rows}
n_silver = sum(x["so_tin_silver"] for x in theo_nam.values())
res = {"so_dong_goc": n_raw, "loai_vi_thieu_chuc_danh_hoac_noi_dung": n_raw - n_valid,
       "loai_trung_chinh_xac_cung_nam": n_valid - n_after_exact,
       "loai_them_khi_bo_so_va_dau_cau": n_after_exact - n_silver,
       "so_tin_silver": n_silver, "theo_nam": theo_nam, "thoi_gian_giay": round(time.time() - t0, 1)}
log("B1_lam_sach_tinix", res); print(json.dumps(res, ensure_ascii=False, indent=1))
