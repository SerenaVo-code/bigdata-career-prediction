"""Bước 4a – Tách câu cho phương pháp B (phân loại theo ngữ nghĩa của câu).
- Tách văn bản (mô tả + yêu cầu) thành câu theo dấu . ; ! ? • và gạch đầu dòng " - ". Giữ câu 15–500 ký tự.
- "Từ" = âm tiết + cặp âm tiết liền nhau (bigram, nối bằng _), ví dụ "hạch_toán".
- Gắn nhãn A ở mức câu (từ điển) – dùng làm nhãn yếu để huấn luyện B.
Cách chạy: python3 experiments/archive_sentence_level/split_sentences.py 2022 … 2026  → silver/cau_nghe7/year=Y
"""
import sys
from career_map.common.spark_env import *
from pyspark.sql import functions as F
from career_map.skills.sentence_model import tach_cau, nhan_A
t0 = time.time(); y = int(sys.argv[1]); s = spark(f"B11_tach_cau_{y}")
d = s.read.parquet(f"{OUT}/silver/tinix_nghe7").filter(F.col("year") == y)
c = nhan_A(tach_cau(d))
c.coalesce(3).write.mode("overwrite").parquet(f"{OUT}/silver/cau_nghe7/year={y}")
r = s.read.parquet(f"{OUT}/silver/cau_nghe7/year={y}")
n = r.count()
res = {"nam": y, "so_cau": n, "so_tin": r.select("id").distinct().count(),
       "ty_le_cau_co_nhan_A": round(r.filter(F.size("nhan_A") > 0).count() / max(n, 1), 4),
       "thoi_gian_giay": round(time.time() - t0, 1)}
log(f"B11_tach_cau_{y}", res); print(json.dumps(res, ensure_ascii=False))
