"""Bước 4 – Chuẩn hóa chức danh + gộp tin cùng công ty cùng nội dung (quyết định 1 của nhóm).
- chuc_danh_chuan: viết thường, bỏ phần trong ngoặc, bỏ địa điểm/lương/cụm quảng cáo ("đi làm ngay", "tuyển gấp"...)
- Gộp: trong cùng năm, các tin cùng công ty + cùng mô tả + cùng yêu cầu (bỏ qua chức danh, địa điểm) chỉ tính 1.
Đầu ra: silver/tinix_v2 (thêm chuc_danh_chuan, khoa_cty_noidung), bang/chuc_danh_pho_bien.csv"""
from career_map.common.spark_env import *
from pyspark.sql import functions as F, Window
t0 = time.time(); s = spark("B4_chuc_danh")
sv = s.read.parquet(f"{OUT}/silver/tinix")
n0 = sv.count()
t = F.lower(F.col("job_title"))
t = F.regexp_replace(t, r"[\(\[\{].*?[\)\]\}]", " ")                         # (Quận 7) [A1] {..}
t = F.regexp_replace(t, r"\b(tuyển dụng|tuyển gấp|tuyển|cần tuyển|hot|gấp|urgent)\b", " ")
t = F.regexp_replace(t, r"(đi làm ngay|nhận việc ngay|nhận việc liền|làm việc ngay|không yêu cầu kinh nghiệm|không cần kinh nghiệm|có kinh nghiệm|thu nhập.*|lương.*|upto.*|up to.*)", " ")
t = F.regexp_replace(t, r"\s(-|–|\||/|,)\s.*$", " ")                           # bỏ phần đuôi sau " - " (thường là địa điểm/ghi chú)
t = F.regexp_replace(t, r"\b(tại|ở|làm việc tại|khu vực)\b.*$", " ")
t = F.regexp_replace(t, r"[^\p{L}\s]", " ")
t = F.trim(F.regexp_replace(t, r"\s+", " "))
sv = sv.withColumn("chuc_danh_chuan", F.when(F.length(t) > 1, t).otherwise(F.lower(F.col("job_title"))))
low = lambda c: F.regexp_replace(F.lower(F.coalesce(F.col(c), F.lit(""))), r"[^\p{L}]", "")
sv = sv.withColumn("khoa_cty_noidung", F.sha2(F.concat_ws("|", low("company_name"), low("job_description"), low("requirements")), 256))
w = Window.partitionBy("khoa_cty_noidung", "year").orderBy("id")
v2 = sv.withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn")
v2.repartition(10, "year").write.mode("overwrite").partitionBy("year").parquet(f"{OUT}/silver/tinix_v2")
v2 = s.read.parquet(f"{OUT}/silver/tinix_v2")
n1 = v2.count()
by_y = {str(r["year"]): r["count"] for r in v2.groupBy("year").count().collect()}
tt = v2.groupBy("chuc_danh_chuan").count().orderBy(F.desc("count"))
n_titles = tt.count(); n_titles3 = tt.filter("count >= 3").count()
cov3 = tt.filter("count >= 3").agg(F.sum("count")).first()[0]
tt.limit(3000).toPandas().to_csv(f"{OUT}/bang/chuc_danh_pho_bien.csv", index=False, encoding="utf-8-sig")
res = {"tin_vao": n0, "gop_cung_cty_cung_noi_dung": n0 - n1, "tin_sau_gop": n1, "theo_nam": by_y,
       "so_chuc_danh_chuan_khac_nhau": n_titles, "so_chuc_danh_co_tu_3_tin": n_titles3,
       "ty_le_tin_thuoc_chuc_danh_co_tu_3_tin": round(cov3 / n1, 4), "thoi_gian_giay": round(time.time() - t0, 1)}
log("B4_chuc_danh", res); print(json.dumps(res, ensure_ascii=False))
