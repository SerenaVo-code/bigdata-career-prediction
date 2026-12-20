"""Bước 3b – Phương pháp A: dò kỹ năng bằng từ điển (Spark rlike, cờ (?U) để \\b hiểu chữ có dấu).
Cách chạy (mỗi lệnh < 3 phút trên máy 4 nhân):  python3 pipelines/03_skills/rule_a_extract.py 2022  …  python3 pipelines/03_skills/rule_a_extract.py 2026
Sau đó:                                        python3 pipelines/03_skills/rule_a_extract.py tong_hop
Đầu ra:
  gold/ky_nang_A/year=Y   : id, ma_nghe, nhom_cap, ky_nang_A (mảng mã kỹ năng) – dùng tính P/R/F1 ở bước 4
  bang/b3_A_ty_le_ky_nang.csv : nghề × năm × nhóm cấp × kỹ năng → số tin, số tin có kỹ năng, tỷ lệ
  bang/b3_A_tom_tat_2022_2025.csv : tỷ lệ 2022 và 2025 (mọi cấp) + chênh lệch, để xem nhanh
"""
import sys
from career_map.common.spark_env import *
from pyspark.sql import functions as F
from career_map.resources.skills_dictionary import K, ALL
t0 = time.time(); arg = sys.argv[1] if len(sys.argv) > 1 else "tong_hop"
s = spark(f"B8_tu_dien_A_{arg}")
G = f"{OUT}/gold/ky_nang_A"
def co(k):
    r = F.col("van_ban").rlike("(?U)" + k["mau"])
    return r if k["ap_dung"] == ALL else (F.col("ma_nghe").isin(k["ap_dung"]) & r)   # kiểm tra nghề trước để bỏ qua regex
if arg != "tong_hop":
    y = int(arg)
    d = s.read.parquet(f"{OUT}/silver/tinix_nghe7").filter(F.col("year") == y)
    d = d.withColumn("ky_nang_A", F.array_compact(F.array(*[F.when(co(k), F.lit(k["ma"])) for k in K])))
    d.select("id", "ma_nghe", "nhom_cap", "ky_nang_A").coalesce(2).write.mode("overwrite").parquet(f"{G}/year={y}")
    n = s.read.parquet(f"{G}/year={y}").count()
    res = {"nam": y, "so_tin": n, "thoi_gian_giay": round(time.time() - t0, 1)}
    log(f"B8_tu_dien_A_{y}", res); print(json.dumps(res, ensure_ascii=False))
else:
    d = s.read.parquet(G).cache()
    d2 = d.unionByName(d.withColumn("nhom_cap", F.lit("tat_ca")))
    mau = d2.groupBy("ma_nghe", "year", "nhom_cap").agg(F.count("*").alias("n_tin"))
    tu = (d2.select("ma_nghe", "year", "nhom_cap", F.explode("ky_nang_A").alias("ma_ky_nang"))
            .groupBy("ma_nghe", "year", "nhom_cap", "ma_ky_nang").agg(F.count("*").alias("n_co")))
    # đủ mọi tổ hợp (kể cả kỹ năng 0 tin) để tỷ lệ 0 không bị mất
    import pandas as pd
    kn = s.createDataFrame(pd.DataFrame([(k["ma"], k["ten"], k["nhom"], ",".join(k["ap_dung"]) if k["ap_dung"] != ALL else ALL) for k in K],
                                        columns=["ma_ky_nang", "ten_ky_nang", "nhom_ky_nang", "ap_dung"]))
    full = (mau.crossJoin(kn).filter((F.col("ap_dung") == ALL) | F.array_contains(F.split("ap_dung", ","), F.col("ma_nghe")))
              .join(tu, ["ma_nghe", "year", "nhom_cap", "ma_ky_nang"], "left").fillna(0, ["n_co"])
              .withColumn("ty_le", F.round(F.col("n_co") / F.col("n_tin"), 4)).drop("ap_dung"))
    P = full.orderBy("ma_nghe", "ma_ky_nang", "nhom_cap", "year").toPandas()
    P.to_csv(f"{OUT}/bang/b3_A_ty_le_ky_nang.csv", index=False, encoding="utf-8-sig")
    t = P[P.nhom_cap == "tat_ca"].pivot_table(index=["ma_nghe", "ma_ky_nang", "ten_ky_nang", "nhom_ky_nang"], columns="year", values="ty_le").reset_index()
    t.columns = [str(c) for c in t.columns]
    t["chenh_2025_2022_diem_pt"] = ((t["2025"] - t["2022"]) * 100).round(2)
    t.sort_values(["ma_nghe", "2025"], ascending=[True, False]).to_csv(f"{OUT}/bang/b3_A_tom_tat_2022_2025.csv", index=False, encoding="utf-8-sig")
    so_tin_co_it_nhat_1 = d.filter(F.size("ky_nang_A") > 0).count(); n = d.count()
    res = {"so_tin": n, "ty_le_tin_co_it_nhat_1_ky_nang": round(so_tin_co_it_nhat_1 / n, 4),
           "trung_binh_so_ky_nang_moi_tin": round(d.select(F.avg(F.size("ky_nang_A"))).first()[0], 2),
           "thoi_gian_giay": round(time.time() - t0, 1)}
    log("B8_tu_dien_A_tong_hop", res); print(json.dumps(res, ensure_ascii=False))
    pd.set_option("display.width", 220)
    for ng in sorted(t.ma_nghe.unique()):
        print("\n==", ng); print(t[t.ma_nghe == ng].sort_values("2025", ascending=False).head(12)[["ma_ky_nang", "2022", "2025", "chenh_2025_2022_diem_pt"]].to_string(index=False))
