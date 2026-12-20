"""Bước 6b – Kiểm tra nạp tăng dần: kho đã có tin 2022–2024, nạp thêm lô 2025.
Lô mới đi qua đúng các quy tắc của Bước 1 (lọc tin thiếu nội dung, khử trùng theo khóa chuẩn hóa SHA-256,
đánh dấu tin đăng lại từ năm trước) nhưng chỉ đọc khóa của kho cũ, không xử lý lại 2022–2024.
Sau đó so với kết quả chạy toàn bộ (silver/tinix) và chạy lại lần hai để chắc lô không bị nạp trùng.
Cách chạy: T=175 pipelines/run.sh pipelines/06_incremental_load/incremental_load.py"""
from career_map.common.spark_env import *
from pyspark.sql import functions as F, Window
import shutil
s = spark("B19_nap_tang_dan")
KHO = f"{OUT}/tmp_kho_tang_dan"
shutil.rmtree(KHO, ignore_errors=True)
src = s.read.parquet(f"{OUT}/tmp_b1a")            # văn bản đã chuẩn hóa NFC + khóa SHA-256 (Bước 1a)
cot = ["id", "year", "khoa_chuan_hoa", "lap_lai_tu_nam_truoc"]

def khu_trung(df):                                 # quy tắc Bước 1b, áp cho một tập tin
    w = Window.partitionBy("khoa_chuan_hoa", "year").orderBy("id")
    return df.filter("hop_le").withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn")

# 1) Kho ban đầu: 2022–2024, dựng một lần như Bước 1
t0 = time.time()
b = khu_trung(src.filter("year <= 2024"))
first = b.groupBy("khoa_chuan_hoa").agg(F.min("year").alias("nam_dau"))
b = b.join(first, "khoa_chuan_hoa").withColumn("lap_lai_tu_nam_truoc", F.col("year") > F.col("nam_dau")).select(*cot)
b.write.mode("overwrite").partitionBy("year").parquet(KHO)
t_kho = round(time.time() - t0, 1)

def nap(nam):
    t = time.time()
    kho = s.read.parquet(KHO)
    lo = src.filter(F.col("year") == nam)
    n_goc = lo.count()
    hop_le = lo.filter("hop_le"); n_hop_le = hop_le.count()
    lo = khu_trung(lo)
    n_sau_khu = lo.count()
    da_co = kho.filter(F.col("year") == nam).select("id")          # chống nạp trùng khi chạy lại
    lo = lo.join(da_co, "id", "left_anti")
    n_them = lo.count()
    khoa_cu = kho.filter(F.col("year") < nam).select("khoa_chuan_hoa").distinct().withColumn("cu", F.lit(True))
    lo = lo.join(khoa_cu, "khoa_chuan_hoa", "left").withColumn("lap_lai_tu_nam_truoc", F.coalesce("cu", F.lit(False))).select(*cot)
    lo = lo.cache(); n_lap = lo.filter("lap_lai_tu_nam_truoc").count()
    if n_them: lo.write.mode("append").partitionBy("year").parquet(KHO)
    return {"so_dong_lo": n_goc, "loai_thieu_noi_dung": n_goc - n_hop_le, "loai_trung_trong_lo": n_hop_le - n_sau_khu,
            "da_co_trong_kho": n_sau_khu - n_them, "so_tin_nap_them": n_them, "trong_do_dang_lai_tu_nam_truoc": n_lap,
            "tin_moi_hoan_toan": n_them - n_lap, "ty_le_tin_moi": round((n_them - n_lap) / n_goc, 4) if n_goc else None,
            "thoi_gian_giay": round(time.time() - t, 1)}

lan1 = nap(2025)
lan2 = nap(2025)                                    # chạy lại: phải nạp 0 tin
# 2) Đối chiếu với kết quả chạy toàn bộ 2022–2026 (Bước 1)
full = s.read.parquet(f"{OUT}/silver/tinix").filter("year = 2025").select("id", "lap_lai_tu_nam_truoc")
inc = s.read.parquet(KHO).filter("year = 2025").select("id", "lap_lai_tu_nam_truoc")
doi_chieu = {"so_tin_2025_chay_toan_bo": full.count(), "so_tin_2025_nap_tang_dan": inc.count(),
             "id_chi_co_o_toan_bo": full.select("id").subtract(inc.select("id")).count(),
             "id_chi_co_o_tang_dan": inc.select("id").subtract(full.select("id")).count(),
             "khac_co_dang_lai": full.join(inc.withColumnRenamed("lap_lai_tu_nam_truoc", "l2"), "id")
                                     .filter(F.col("lap_lai_tu_nam_truoc") != F.col("l2")).count()}
res = {"dung_kho_2022_2024_giay": t_kho, "nap_2025_lan_1": lan1, "nap_2025_lan_2_chay_lai": lan2, "doi_chieu_voi_chay_toan_bo": doi_chieu,
       "chay_toan_bo_buoc1b_giay": json.load(open(f"{OUT}/nhat_ky.json"))["B1_lam_sach_tinix"]["thoi_gian_giay"]}
log("B19_nap_tang_dan", res); print(json.dumps(res, ensure_ascii=False, indent=1))
shutil.rmtree(KHO, ignore_errors=True)
