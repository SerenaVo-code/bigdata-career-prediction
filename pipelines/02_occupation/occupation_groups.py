# Buoc 2 - Gan chuc danh vao danh muc nghe (luat minh bach, co ma ISCO-08)
import re, json, time, unicodedata as ud
import pandas as pd
from career_map.common.spark_env import spark, OUT, log
t0 = time.time()
# Luật gán nghề dùng chung với bước gán từng tin: sửa ở src/career_map/resources/occupation_rules.py
from career_map.resources.occupation_rules import N, DANH_MUC, TEN, LUAT, LUAT_C, NGOAI, CHUNG, chuan_dau, nhan_phu, gan

s = spark("b6")
df = s.read.parquet(f"{OUT}/silver/tinix_v2")
print("COT:", df.columns)
g = df.groupBy("chuc_danh_chuan", "year", "cap_bac").count().toPandas()
# Pass 2: chuc danh chua gan -> thu gan theo tieu de goc (giu phan trong ngoac, so)
tit0 = g.groupby("chuc_danh_chuan", dropna=False)["count"].sum().reset_index()
chua = [t for t in tit0.chuc_danh_chuan if gan(t) is None]
from pyspark.sql import functions as F
cdf = s.createDataFrame(pd.DataFrame({"chuc_danh_chuan": chua}))
g2 = (df.join(F.broadcast(cdf), "chuc_danh_chuan")
        .withColumn("tieu_de", F.lower(F.regexp_replace("job_title", r"[^\p{L}\p{N}]+", " ")))
        .groupBy("chuc_danh_chuan","tieu_de","year","cap_bac").count().toPandas())
s.stop()
g2["ma_nghe2"] = g2["tieu_de"].map(gan)
t1 = time.time()
tit = g.groupby("chuc_danh_chuan", dropna=False)["count"].sum().reset_index(name="so_tin")
tit["ma_nghe"] = tit["chuc_danh_chuan"].map(gan)
g = g.merge(tit[["chuc_danh_chuan","ma_nghe"]], on="chuc_danh_chuan", how="left")
g["nguon_gan"] = g.ma_nghe.notna().map({True:"chuc_danh_chuan", False:None})
# thay cac dong chua gan bang ket qua pass 2 (chi tiet theo tieu de goc)
g_ok = g[g.ma_nghe.notna()]
g2r = g2.rename(columns={"ma_nghe2":"ma_nghe"})[["chuc_danh_chuan","year","cap_bac","count","ma_nghe"]]
g2r["nguon_gan"] = g2r.ma_nghe.notna().map({True:"tieu_de_goc", False:None})
g = pd.concat([g_ok, g2r], ignore_index=True)
print("PASS2: tin chua gan truoc", int(g2["count"].sum()), "-> gan them", int(g2.loc[g2.ma_nghe2.notna(),"count"].sum()))
tong = int(g["count"].sum()); da_gan = int(g.loc[g.ma_nghe.notna(), "count"].sum())
DAU_VAO = ["Nhân viên", "Thực tập sinh", "Cộng tác viên"]
g["dau_vao"] = g["cap_bac"].isin(DAU_VAO)

B = f"{OUT}/bang"
pd.DataFrame(DANH_MUC, columns=["ma_nghe","ten_nghe","isco08","nhom_nganh"]).assign(
    luat_regex=lambda d: d.ma_nghe.map(lambda m: " || ".join(p for mm,p in LUAT if mm==m))
).to_csv(f"{B}/b2_danh_muc_nghe.csv", index=False, encoding="utf-8-sig")

# bang nghe x nam: tat ca cap bac va cap dau vao
a = g.dropna(subset=["ma_nghe"])
p_all = a.pivot_table(index="ma_nghe", columns="year", values="count", aggfunc="sum", fill_value=0)
p_dv = a[a.dau_vao].pivot_table(index="ma_nghe", columns="year", values="count", aggfunc="sum", fill_value=0)
p_all.columns = [f"tat_ca_{c}" for c in p_all.columns]; p_dv.columns = [f"dau_vao_{c}" for c in p_dv.columns]
bang = p_all.join(p_dv, how="left").fillna(0).astype(int)
bang["min_dau_vao_2022_2025"] = bang[[f"dau_vao_{y}" for y in [2022,2023,2024,2025]]].min(axis=1)
bang["dat_nguong_300"] = bang["min_dau_vao_2022_2025"] >= 300
bang.insert(0, "ten_nghe", bang.index.map(TEN))
bang = bang.sort_values("tat_ca_2025", ascending=False)
bang.to_csv(f"{B}/b2_nghe_theo_nam.csv", encoding="utf-8-sig")

# phan bo cap bac theo nghe (de thay nghe nao it tin dau vao)
cb = a.pivot_table(index="ma_nghe", columns="cap_bac", values="count", aggfunc="sum", fill_value=0)
cb.insert(0, "ten_nghe", cb.index.map(TEN)); cb.to_csv(f"{B}/b2_nghe_theo_cap_bac.csv", encoding="utf-8-sig")

# chuc danh -> nghe (top 3000) va top chua gan
tit = tit.sort_values("so_tin", ascending=False)
tit.head(3000).assign(ten_nghe=lambda d: d.ma_nghe.map(TEN)).to_csv(f"{B}/b2_chuc_danh_gan_nghe_top3000.csv", index=False, encoding="utf-8-sig")

# mau kiem tra: 15 chuc danh ngau nhien moi nghe (trong so >=3 tin) de nhom cham dung/sai
m = tit[tit.ma_nghe.notna() & (tit.so_tin >= 3)]
mau = m.groupby("ma_nghe", group_keys=False)[["chuc_danh_chuan","so_tin","ma_nghe"]].apply(lambda d: d.sample(min(15, len(d)), random_state=20))
mau.assign(ten_nghe=lambda d: d.ma_nghe.map(TEN), dung_hay_sai="").to_csv(f"{B}/b2_mau_kiem_tra_gan_nghe.csv", index=False, encoding="utf-8-sig")

con = g[g.ma_nghe.isna()].copy(); con["nhan_phu"] = con.chuc_danh_chuan.map(nhan_phu)
phu = con.groupby("nhan_phu")["count"].sum().to_dict()
da_gan = int(g.loc[g.ma_nghe.notna(), "count"].sum())
cu_the = tong - int(phu.get("chung_chung",0)) - int(phu.get("ngoai_pham_vi",0))
con.groupby(["nhan_phu","chuc_danh_chuan"])["count"].sum().reset_index().sort_values("count",ascending=False).head(400).to_csv(f"{B}/b2_chuc_danh_chua_gan_top400.csv", index=False, encoding="utf-8-sig")
kq = {"tong_tin": tong, "tin_khong_gan_theo_loai": {k:int(v) for k,v in phu.items()},
      "ty_le_phu_tren_tin_co_chuc_danh_cu_the": round(da_gan/cu_the,4), "tin_da_gan": da_gan, "ty_le_phu": round(da_gan/tong, 4),
      "so_chuc_danh": int(len(tit)), "so_chuc_danh_da_gan": int(tit.ma_nghe.notna().sum()),
      "so_nghe": len(DANH_MUC), "so_nghe_dat_nguong_300": int(bang.dat_nguong_300.sum()),
      "phu_theo_nam": {int(y): round(float(d.loc[d.ma_nghe.notna(),"count"].sum()/d["count"].sum()),4) for y, d in g.groupby("year")},
      "tin_gan_qua_tieu_de_goc": int(g.loc[g.nguon_gan=="tieu_de_goc","count"].sum()),
      "thoi_gian_giay": round(time.time()-t0, 1)}
log("b6_gan_nghe", kq)
print(json.dumps(kq, ensure_ascii=False))
