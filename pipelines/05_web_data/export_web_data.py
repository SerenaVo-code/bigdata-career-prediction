"""Bước 5c – Xuất dữ liệu gọn (JSON) cho website thí điểm: theo nghề → số tin, kỹ năng hàng đầu + xu hướng, AI theo năm, câu ví dụ."""
import pandas as pd, numpy as np, re
from career_map.common.spark_env import *
from pyspark.sql import functions as F, Window
from career_map.resources.skills_dictionary import K
from career_map.resources.occupation_rules import DANH_MUC
t0 = time.time(); B_ = f"{OUT}/bang"
X = pd.read_csv(f"{B_}/b5_xu_huong_ky_nang.csv"); D = pd.read_csv(f"{B_}/b5_thay_doi_2022_2025.csv")
AB = pd.read_csv(f"{B_}/b4_A_B_ty_le_theo_nam.csv"); NN = pd.read_csv(f"{B_}/b2_nghe_theo_nam.csv")
INFO = {m: (t, i, g) for m, t, i, g in DANH_MUC}
s = spark("B17_web")
bc = (s.read.parquet(f"{OUT}/gold/bang_chung_B").filter("year >= 2024").filter("p >= 0.9")
        .filter(F.length("cau").between(35, 170)).filter(~F.col("cau").rlike("(?i)công ty|cty|tnhh|cổ phần|jsc|http|@|\\d{3,}")))
w = Window.partitionBy("ma_nghe", "ma_ky_nang").orderBy(F.rand(5))
vd = bc.withColumn("r", F.row_number().over(w)).filter("r <= 3").select("ma_nghe", "ma_ky_nang", "cau").toPandas()
s.stop()
out = {"cap_nhat": "12/2026", "nghe": []}
for ng in sorted(X.ma_nghe.unique()):
    t, isco, nhom = INFO[ng]; r = NN[NN.ma_nghe == ng].iloc[0]
    tc = X[(X.ma_nghe == ng) & (X.nhom_cap == "tat_ca")]
    dd = D[(D.ma_nghe == ng) & (D.nhom_cap == "tat_ca")].set_index("ma_ky_nang")
    y25 = tc[tc.nam == 2025].sort_values("ty_le_A", ascending=False)
    kn = []
    for _, k in y25.head(14).iterrows():
        h = tc[tc.ma_ky_nang == k.ma_ky_nang].sort_values("nam"); d = dd.loc[k.ma_ky_nang]
        kn.append({"ma": k.ma_ky_nang, "ten": k.ten_ky_nang, "nhom": k.nhom,
                   "ty_le": [round(float(v) * 100, 1) for v in h.ty_le_A],
                   "ci25": [round(float(k.A_ci95_thap) * 100, 1), round(float(k.A_ci95_cao) * 100, 1)],
                   "chenh": round(float(d.chenh_tho_diem_pt), 1), "chenh_dc": round(float(d.chenh_dieu_chinh_do_dai_diem_pt), 1),
                   "ket_luan": d.ket_luan, "vi_du": vd[(vd.ma_nghe == ng) & (vd.ma_ky_nang == k.ma_ky_nang)].cau.tolist()})
    noi = dd[(dd.ket_luan != "chưa rõ") & (dd.chenh_dieu_chinh_do_dai_diem_pt.abs() >= 2)].sort_values("chenh_dieu_chinh_do_dai_diem_pt", ascending=False)
    ai = AB[(AB.ma_nghe == ng) & (AB.ma_ky_nang == "AI_TAO_SINH")].sort_values("year")
    out["nghe"].append({"ma": ng, "ten": t, "isco": isco, "nhom_nganh": nhom,
        "so_tin": {str(y): int(r[f"tat_ca_{y}"]) for y in range(2022, 2027)},
        "so_tin_dau_vao": {str(y): int(r[f"dau_vao_{y}"]) for y in range(2022, 2027)},
        "ky_nang": kn,
        "tang": [{"ma": i, "ten": x.ten_ky_nang, "chenh_dc": round(float(x.chenh_dieu_chinh_do_dai_diem_pt), 1)} for i, x in noi.head(5).iterrows()],
        "giam": [{"ma": i, "ten": x.ten_ky_nang, "chenh_dc": round(float(x.chenh_dieu_chinh_do_dai_diem_pt), 1)} for i, x in noi.tail(3).iloc[::-1].iterrows() if x.chenh_dieu_chinh_do_dai_diem_pt < 0],
        "ai": {"nam": [int(v) for v in ai.year], "A": [round(float(v) * 100, 2) for v in ai.ty_le_A], "B": [round(float(v) * 100, 2) for v in ai.ty_le_B]}})
json.dump(out, open(f"{B_}/b5_du_lieu_web.json", "w"), ensure_ascii=False)
print(json.dumps({"so_nghe": len(out["nghe"]), "kb": round(os.path.getsize(f"{B_}/b5_du_lieu_web.json") / 1024, 1), "thoi_gian_giay": round(time.time() - t0, 1)}))
# Ghi chú: trước khi đưa lên web, câu ví dụ được lọc thêm – chỉ giữ câu mà biểu thức từ điển A của kỹ năng đó cũng khớp (giữ 286/294 câu).
