"""Bước 4b – Học vector từ (Word2Vec, Spark MLlib) trên chính câu trong tin tuyển dụng.
Không dùng mô hình tải sẵn: vector được học từ dữ liệu của đồ án, nên hiểu đúng "nghĩa" theo ngữ cảnh tuyển dụng
(ví dụ "hạch_toán" gần "ghi_sổ", "định_khoản").
Mặc định học trên mẫu 35% số câu (đủ lớn, vừa thời gian 3 phút / lần chạy trên máy 4 nhân).
Đầu ra: mo_hinh/word2vec ; bang/b4_tu_gan_nghia.csv (10 từ gần nghĩa nhất của một số từ khóa – để kiểm tra bằng mắt)
"""
import sys
from career_map.common.spark_env import *
from pyspark.sql import functions as F
from pyspark.ml.feature import Word2Vec
t0 = time.time(); frac = float(sys.argv[1]) if len(sys.argv) > 1 else 0.35
s = spark("B12_word2vec")
c = s.read.parquet(f"{OUT}/silver/cau_nghe7").select("tu").sample(fraction=frac, seed=42).repartition(3)
n = c.count()
w2v = Word2Vec(vectorSize=100, minCount=5, windowSize=5, maxIter=1, numPartitions=3, seed=42, inputCol="tu", outputCol="vec",
               maxSentenceLength=200)
m = w2v.fit(c)
m.write().overwrite().save(f"{W}/mo_hinh/word2vec")
import pandas as pd
rows = []
for t in ["hạch_toán", "chatgpt", "phân_tích", "figma", "plc", "giao_tiếp", "trung_thực", "excel", "python", "thi_công"]:
    try:
        for r in m.findSynonyms(t, 10).collect(): rows.append((t, r["word"], round(r["similarity"], 3)))
    except Exception: rows.append((t, "(không có trong từ vựng)", None))
pd.DataFrame(rows, columns=["tu_khoa", "tu_gan_nghia", "do_tuong_dong"]).to_csv(f"{OUT}/bang/b4_tu_gan_nghia.csv", index=False, encoding="utf-8-sig")
res = {"so_cau_huan_luyen": n, "so_tu_vung": m.getVectors().count(), "thoi_gian_giay": round(time.time() - t0, 1)}
log("B12_word2vec", res); print(json.dumps(res, ensure_ascii=False))
for t, w, sc in rows[:60]: print(t, "→", w, sc)
