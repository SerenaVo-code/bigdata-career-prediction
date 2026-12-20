"""Bước 3d – Dùng cột technical_skills / soft_skills của VietJobs làm "hạt giống" mở rộng từ điển.
- Gán nghề cho tin VietJobs bằng cùng luật chức danh (occupation_rules.gan), giữ 7 nghề đã chọn.
- Tách danh sách kỹ năng, chuẩn hóa, đếm số tin nhắc tới mỗi cụm từ theo nghề.
- Kiểm tra cụm từ đã được từ điển phủ chưa → danh sách cụm từ CHƯA PHỦ để nhóm xem và bổ sung từ điển.
Đầu ra: bang/b3_vietjobs_hat_giong.csv (top 150 cụm từ/nghề), độ phủ của từ điển trên kỹ năng VietJobs.
"""
from career_map.common.spark_env import *
from pyspark.sql import functions as F
import pandas as pd, re, unicodedata as ud
from career_map.resources.occupation_rules import gan, chuan_dau
from career_map.resources.skills_dictionary import K, NGHE_CHON, ap_dung
t0 = time.time(); s = spark("B10_vietjobs")
vj = s.read.parquet(f"{OUT}/silver/vietjobs").select("job_title", "technical_skills", "soft_skills")
P = vj.toPandas()                      # ~37 nghìn dòng, vừa bộ nhớ
P["ma_nghe"] = P.job_title.map(lambda t: gan(re.sub(r"[^\w]+", " ", t.lower())) if isinstance(t, str) else None)
P = P[P.ma_nghe.isin(NGHE_CHON)].reset_index(drop=True)
TACH = re.compile(r"[,;|\n•/]+|\s-\s")
def tach(v):
    if not isinstance(v, str): return []
    v = re.sub(r"[\[\]'\"]", " ", ud.normalize("NFC", v.lower()))
    return sorted({re.sub(r"\s+", " ", x).strip(" .:-") for x in TACH.split(v) if 1 < len(x.strip()) <= 60 and re.search(r"[^\W\d_]{2}", x)})
rows = []
for r in P.itertuples():
    for loai, col in (("chuyen_mon", r.technical_skills), ("mem", r.soft_skills)):
        for c in tach(col): rows.append((r.Index, r.ma_nghe, loai, c))
E = pd.DataFrame(rows, columns=["tin", "ma_nghe", "loai", "cum_tu"]).drop_duplicates()  # mỗi tin đếm 1 lần cho mỗi cụm từ
so_tin = P.ma_nghe.value_counts().to_dict()
dem = E.groupby(["ma_nghe", "loai", "cum_tu"]).size().reset_index(name="so_tin_vj")
KC = [(k["ma"], k, re.compile(chuan_dau(k["mau"]))) for k in K]
def phu(row):
    t = chuan_dau(row.cum_tu)
    return ",".join(m for m, k, rg in KC if ap_dung(k, row.ma_nghe) and rg.search(t))
dem["ma_ky_nang_phu"] = dem.apply(phu, axis=1)
dem["da_phu"] = dem.ma_ky_nang_phu != ""
dem["ty_le_tin_vj"] = dem.apply(lambda r: round(r.so_tin_vj / so_tin[r.ma_nghe], 4), axis=1)
top = dem.sort_values(["ma_nghe", "so_tin_vj"], ascending=[True, False]).groupby("ma_nghe").head(150)
top["them_vao_ky_nang (nhóm điền)"] = ""
top.to_csv(f"{OUT}/bang/b3_vietjobs_hat_giong.csv", index=False, encoding="utf-8-sig")
phu_nghe = {ng: round(float((x.so_tin_vj * x.da_phu).sum() / x.so_tin_vj.sum()), 4) for ng, x in dem.groupby("ma_nghe")}
res = {"tin_vietjobs_7_nghe": so_tin, "so_cum_tu_khac_nhau": int(len(dem)),
       "ty_le_luot_nhac_ky_nang_duoc_tu_dien_phu": phu_nghe, "thoi_gian_giay": round(time.time() - t0, 1)}
log("B10_vietjobs_hat_giong", res); print(json.dumps(res, ensure_ascii=False))
print(top[~top.da_phu].groupby("ma_nghe").head(15)[["ma_nghe", "cum_tu", "so_tin_vj"]].to_string(index=False))
