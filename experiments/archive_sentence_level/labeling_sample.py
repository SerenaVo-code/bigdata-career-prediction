"""Bước 3c – Lấy mẫu tin để nhóm gán nhãn kỹ năng thủ công (chuẩn vàng cho P/R/F1 ở bước 4).
- 7 nghề × 4 năm (2022–2025) × 8 tin = 224 tin, chỉ lấy tin có văn bản ≥ 300 ký tự, ngẫu nhiên có hạt giống cố định.
- 6 tin đầu mỗi nghề (42 tin) đánh dấu CHAM_DOI = có → 2 bạn chấm độc lập để tính độ đồng thuận (Cohen's kappa).
- KHÔNG đưa kết quả phương pháp A vào file chấm (chấm "mù" để không bị dẫn dắt).
Đầu ra: bang/b3_mau_gan_nhan_<NGHE>.csv (mỗi nghề 1 file, cột kỹ năng để trống, điền 1 nếu tin có yêu cầu kỹ năng đó)
        bang/b3_mau_gan_nhan_ds.csv (danh sách id mẫu)
"""
from career_map.common.spark_env import *
from pyspark.sql import functions as F, Window
from career_map.resources.skills_dictionary import K, NGHE_CHON, ap_dung
import pandas as pd
t0 = time.time(); s = spark("B9_mau_gan_nhan")
d = (s.read.parquet(f"{OUT}/silver/tinix_nghe7").filter(F.col("year").between(2022, 2025))
       .filter(F.length("van_ban") >= 300))
w = Window.partitionBy("ma_nghe", "year").orderBy(F.rand(seed=20))
m = d.withColumn("r", F.row_number().over(w)).filter("r <= 8").drop("r").toPandas()
m = m.sort_values(["ma_nghe", "year", "id"]).reset_index(drop=True)
m["stt"] = m.groupby("ma_nghe").cumcount() + 1
m["cham_doi"] = (m.groupby("ma_nghe").cumcount() % 5 == 0) & (m.groupby("ma_nghe").cumcount() < 30)   # 6 tin/nghề rải đều các năm
m[["ma_nghe", "stt", "id", "year", "cham_doi"]].to_csv(f"{OUT}/bang/b3_mau_gan_nhan_ds.csv", index=False, encoding="utf-8-sig")
for ng in NGHE_CHON:
    x = m[m.ma_nghe == ng].copy()
    out = pd.DataFrame({"stt": x.stt, "id": x.id, "nam": x.year, "cham_doi": x.cham_doi.map({True: "CÓ", False: ""}),
                        "chuc_danh": x.job_title, "van_ban": x.van_ban.str.slice(0, 4000)})
    for k in K:
        if ap_dung(k, ng): out[k["ma"]] = ""
    out["ky_nang_khac_ghi_chu"] = ""; out["nguoi_cham"] = ""
    out.to_csv(f"{OUT}/bang/b3_mau_gan_nhan_{ng}.csv", index=False, encoding="utf-8-sig")
res = {"so_tin_mau": len(m), "theo_nghe": m.ma_nghe.value_counts().to_dict(), "so_tin_cham_doi": int(m.cham_doi.sum()),
       "thoi_gian_giay": round(time.time() - t0, 1)}
log("B9_mau_gan_nhan", res); print(json.dumps(res, ensure_ascii=False))
