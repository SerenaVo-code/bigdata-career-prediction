"""Bước 7 – Xuất tỷ lệ tin nhắc từng kỹ năng theo nghề và năm (mọi kỹ năng, không chỉ 14 kỹ năng đầu) cho website.
Đầu vào: bang/b5_xu_huong_ky_nang.csv (Bước 5, tính bằng PySpark trên TiniX). Đầu ra: du_lieu/ty_le_ky_nang.json
Cách chạy: python3 pipelines/05_web_data/export_skill_rates.py <đường dẫn b5_xu_huong_ky_nang.csv> <thư mục du_lieu>"""
import sys, json
import pandas as pd
X = pd.read_csv(sys.argv[1])
t = X[X.nhom_cap == "tat_ca"]
out = {}
for (ng, kn), g in t.groupby(["ma_nghe", "ma_ky_nang"]):
    g = g.sort_values("nam")
    out.setdefault(ng, {})[kn] = {"ten": g.ten_ky_nang.iloc[0], "nam": g.nam.astype(int).tolist(),
                                  "ty_le": [round(float(v) * 100, 1) for v in g.ty_le_A]}
json.dump(out, open(f"{sys.argv[2]}/ty_le_ky_nang.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print({k: len(v) for k, v in out.items()})
