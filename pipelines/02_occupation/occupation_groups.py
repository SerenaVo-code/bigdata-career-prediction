# Buoc 2 - Gan chuc danh vao danh muc nghe (luat minh bach, co ma ISCO-08)
import re, json, time, unicodedata as ud
import pandas as pd
from career_map.common.spark_env import spark, OUT, log
t0 = time.time()
N = lambda s: ud.normalize("NFC", s)

# (ma_nghe, ten_nghe, isco08, nhom_nganh)
DANH_MUC = [
 ("KE_TOAN","Kế toán – kiểm toán","2411 / 3313","Tài chính – kế toán"),
 ("TAI_CHINH","Tài chính – ngân hàng – bảo hiểm","2412 / 3312 / 3321","Tài chính – kế toán"),
 ("GIAO_DUC","Giáo viên – giảng dạy","2330 / 2341 / 2342 / 2353","Giáo dục"),
 ("BAC_SI","Bác sĩ","2211 / 2212","Y tế"),
 ("DUOC","Dược sĩ","2262","Y tế"),
 ("DIEU_DUONG","Điều dưỡng – kỹ thuật y tế","2221 / 3221 / 3212","Y tế"),
 ("SPA","Làm đẹp – spa","5142 / 5141","Dịch vụ"),
 ("PHAP_LY","Pháp lý – pháp chế","2611 / 2619","Pháp luật"),
 ("PHIEN_DICH","Phiên dịch – biên dịch","2643","Ngôn ngữ"),
 ("LE_TAN","Lễ tân","4226 / 4224","Dịch vụ"),
 ("DU_LICH","Du lịch – lữ hành","4221 / 5113","Dịch vụ"),
 ("NHA_HANG","Nhà hàng – khách sạn – F&B","5131 / 5120 / 5132","Dịch vụ"),
 ("LAI_XE","Tài xế – giao hàng","8322 / 8332 / 9621","Vận tải"),
 ("HANH_CHINH","Hành chính – nhân sự – văn phòng","2423 / 4110 / 3343","Văn phòng"),
 ("CSKH","Chăm sóc khách hàng – tổng đài","4222 / 5244","Kinh doanh – dịch vụ KH"),
 ("DU_LIEU","Phân tích dữ liệu – AI","2511 / 2120 / 2519","Công nghệ thông tin"),
 ("CNTT","Công nghệ thông tin – lập trình","2512 / 2513 / 3512","Công nghệ thông tin"),
 ("QA_QC","Quản lý chất lượng (QA/QC)","3119 / 7543","Kỹ thuật – sản xuất"),
 ("KIEN_TRUC","Kiến trúc – thiết kế nội thất","2161 / 3432","Kiến trúc – xây dựng"),
 ("THIET_KE","Thiết kế đồ họa – mỹ thuật","2166 / 2163","Sáng tạo – truyền thông"),
 ("NOI_DUNG","Sáng tạo nội dung – dựng video","2641 / 3521","Sáng tạo – truyền thông"),
 ("MARKETING","Marketing – truyền thông – TMĐT","2431 / 2432","Sáng tạo – truyền thông"),
 ("BAN_HANG","Bán hàng tại cửa hàng – thu ngân","5223 / 5230","Kinh doanh – dịch vụ KH"),
 ("KINH_DOANH","Kinh doanh – sales – tư vấn","3322 / 2433","Kinh doanh – dịch vụ KH"),
 ("KHO","Kho vận – thủ kho","4321 / 9333","Logistics"),
 ("LOGISTICS","Logistics – xuất nhập khẩu – mua hàng","3331 / 4323 / 3323","Logistics"),
 ("XAY_DUNG","Kỹ sư xây dựng – công trình","2142 / 3112","Kiến trúc – xây dựng"),
 ("KS_DIEN","Kỹ sư điện – điện tử – tự động hóa","2151 / 2152","Kỹ thuật – sản xuất"),
 ("KS_CO_KHI","Kỹ sư cơ khí – chế tạo – sản xuất","2144 / 2141","Kỹ thuật – sản xuất"),
 ("KY_THUAT_VIEN","Kỹ thuật viên – bảo trì, sửa chữa","7411 / 7412 / 7233 / 3113","Kỹ thuật – sản xuất"),
 ("VAN_HANH","Vận hành máy – công nhân sản xuất","8100 / 7223 / 8189","Kỹ thuật – sản xuất"),
]
TEN = {m:t for m,t,_,_ in DANH_MUC}

# Luat theo thu tu uu tien: khop luat dau tien thi dung.
# Nguyen tac: tu chi VAI TRO (lễ tân, CSKH, tài xế, bán hàng) uu tien hon tu chi NGANH (spa, du lịch, nội thất).
LUAT = [
 ("_BO_QUA", r"thú y|quan trắc"),
 ("KE_TOAN", r"kế toán|kiểm toán|accountant|accounting|\baudit|kiểm soát nội bộ"),
 ("GIAO_DUC", r"giáo viên|giảng viên|gia sư|trợ giảng|\bteacher|\btutor|giáo dục|mầm non|bảo mẫu|hiệu trưởng"),
 ("BAC_SI", r"bác sĩ(?! thú y)|\bdoctor\b"),
 ("DUOC", r"dược sĩ|dược tá|nhà thuốc|quầy thuốc|bán thuốc|pharmacist"),
 ("LE_TAN", r"lễ tân|tiếp tân|receptionist|front desk|front office"),
 ("CSKH", r"chăm sóc khách hàng|\bcskh\b|customer service|customer support|customer care|tổng đài|call center|tele ?sales?\b|dịch vụ khách hàng|hỗ trợ khách hàng|trực page|trực fanpage"),
 ("LAI_XE", r"lái xe|tài xế|giao hàng|shipper|\bdriver\b|phụ xe|lái máy"),
 ("KINH_DOANH", r"(?<!phân tích )kinh doanh|\bsales?\b(?! admin)"),
 ("BAN_HANG", r"(?<!kỹ sư )bán hàng|thu ngân|cửa hàng|siêu thị|\bshop\b(?! ?drawing)|showroom|cashier|bán lẻ|đứng quầy"),
 ("DIEU_DUONG", r"điều dưỡng|\by tá\b|hộ lý|hộ sinh|\bnurse|xét nghiệm|chẩn đoán hình ảnh|x quang|phục hồi chức năng|vật lý trị liệu|kỹ thuật viên y|phụ mổ|nha khoa|nhân viên y tế"),
 ("SPA", r"\bspa\b|thẩm mỹ|\bnail\b|làm đẹp|chăm sóc da|massage|cắt tóc|làm tóc|stylist|trang điểm|make ?up|phun xăm|nối mi|gội đầu"),
 ("PHAP_LY", r"pháp chế|pháp lý|luật sư|\bluật\b|\blegal\b|công chứng"),
 ("PHIEN_DICH", r"phiên dịch|biên dịch|thông dịch|dịch thuật|translator|interpreter"),
 ("DU_LICH", r"du lịch|lữ hành|\btour\b|hướng dẫn viên|vé máy bay|ticketing"),
 ("NHA_HANG", r"\bcơm\b|nhà hàng|khách sạn|phục vụ|đầu bếp|\bbếp\b|pha chế|barista|bartender|buồng phòng|\bf b\b|\bfnb\b|cà phê|\bcafe\b|trà sữa|\bwaiter"),
 ("HANH_CHINH", r"hành chính|nhân sự|\bhr\b|human resource|tiền lương|\bc b\b|văn thư|nhập liệu|nhập dữ liệu|\badmin\b|văn phòng(?! phẩm)|thư ký|secretary|recruit|talent acquisition"),
 ("TAI_CHINH", r"kho quỹ|khách hàng cá nhân|khách hàng doanh nghiệp|thu hồi nợ|tài chính|ngân hàng|tín dụng|đầu tư|chứng khoán|bảo hiểm|thẩm định|giao dịch viên|trả góp|\bfinanc|\bbank|\bcredit"),
 ("DU_LIEU", r"phân tích dữ liệu|phân tích kinh doanh|phân tích nghiệp vụ|\bdata\b|dữ liệu|business analyst|\bba\b|\bbi\b|\bai\b|trí tuệ nhân tạo|machine learning|deep learning|khoa học dữ liệu"),
 ("CNTT", r"lập trình(?!.*cnc)|developer|\bdev\b|front ?end|back ?end|full ?stack|software|phần mềm|công nghệ thông tin|\bit\b|tester|kiểm thử|devops|\bios\b|android|\bjava|\bphp\b|python|\bnet\b|react|node ?js|golang|quản trị mạng|quản trị hệ thống|helpdesk|brse|kỹ sư cầu nối|blockchain|an ninh mạng|bảo mật|\bcloud\b|\bgame\b"),
 ("QA_QC", r"phòng thí nghiệm|\biso\b|chất lượng|\bqa\b|\bqc\b|\bkcs\b|quality|kiểm hàng"),
 ("KIEN_TRUC", r"kiến trúc|họa viên|diễn họa|quy hoạch|cảnh quan|architect|interior design|(thiết kế|kỹ thuật|kỹ sư|dự toán|triển khai|giám sát|chủ trì|designer).*nội thất|nội thất.*(thiết kế|designer|kiến trúc)"),
 ("KS_CO_KHI", r"mechanical|thiết kế.*cơ khí|kỹ sư.*cơ khí"),
 ("THIET_KE", r"thiết kế d\b|thiết kế rập|đồ hoạ|đồ họa|graphic|designer|thiết kế 2d|thiết kế 3d|\b2d\b|\b3d\b|\bui\b|\bux\b|thiết kế (web|banner|bao bì|in ấn|thời trang|sản phẩm)|họa sĩ|minh họa|animator|motion"),
 ("NOI_DUNG", r"content|copywriter|viết bài|biên tập|editor|\bedit\b|quay dựng|dựng phim|\bquay\b|video|livestream|streamer|nhiếp ảnh|photographer|chụp ảnh|youtube|creator|sáng tạo nội dung|\bmc\b|\bmedia\b"),
 ("MARKETING", r"marketing|marketting|\bseo\b|\bads\b|quảng cáo|truyền thông|thương hiệu|\bbrand|\bpr\b|digital|thương mại điện tử|\btmđt\b|e ?commerce|\bsàn\b|shopee|tiktok|lazada|facebook|\bkol\b|\bkoc\b|social"),
 ("KINH_DOANH", r"kỹ sư bán hàng|account executive|tuyển sinh|^nhân viên sinh$|kinh doanh|\bsales?\b|thị trường|phát triển khách hàng|account manager|tư vấn|trình dược|business development|\bbd\b|môi giới|bất động sản|đại diện thương mại"),
 ("KHO", r"\bkho\b|warehouse|bốc xếp|kiểm đếm|soạn hàng|đóng gói"),
 ("LOGISTICS", r"đơn hàng|merchandis|xuất nhập khẩu|\bxnk\b|logistic|chứng từ|hải quan|forward|giao nhận|vận tải|điều phối|chuỗi cung ứng|supply chain|\bcước\b|\bcảng\b|\bimport|\bexport|customs|thu mua|mua hàng|purchas|\bbuyer|procurement|cung ứng|vật tư"),
 ("XAY_DUNG", r"chỉ huy trưởng|cấp thoát nước|\bmep\b|trắc đạc|xây dựng|công trình|kết cấu|cầu đường|giao thông|dự toán|\bqs\b|thi công|hiện trường|trắc địa|địa chất|thủy lợi|hạ tầng|\bcivil\b|shop drawing|\bbim\b|revit"),
 ("KS_DIEN", r"kỹ sư.*(điện(?! thoại)|tự động|\bplc\b|nhiệt|năng lượng|\bm e\b)|electrical engineer|automation"),
 ("KS_CO_KHI", r"kỹ sư.*(cơ khí|chế tạo|khuôn|sản xuất|quy trình|vật liệu|ô tô|cơ điện tử)|mechanical engineer|process engineer"),
 ("KY_THUAT_VIEN", r"kỹ thuật|bảo trì|sửa chữa|bảo hành|cơ điện|điện lạnh|điều hòa|cơ khí|điện(?! thoại| máy| tử)|thợ (điện|sửa|máy|bảo trì)|technician|lắp đặt|camera|tòa nhà"),
 ("VAN_HANH", r"vận hành máy|vận hành dây chuyền|vận hành lò|\bcnc\b|\btiện\b|\bphay\b|công nhân|sản xuất|lắp ráp|thợ hàn|\bhàn (điện|xì|mig|tig|ống)|welder|\bmay\b|\bthợ\b|operator|đứng máy|lò hơi"),
 ("HANH_CHINH", r"trợ lý|assistant|đào tạo|thống kê"),
]
DOI_DAU = {"oà":"òa","oá":"óa","oả":"ỏa","oã":"õa","oạ":"ọa","oè":"òe","oé":"óe","oẻ":"ỏe","oẽ":"õe","oẹ":"ọe",
           "uỳ":"ùy","uý":"úy","uỷ":"ủy","uỹ":"ũy","uỵ":"ụy","kĩ":"kỹ"}
RG_DAU = re.compile(N(r"(" + "|".join(k for k in DOI_DAU if k != "kĩ") + r")\b"))
def chuan_dau(t):
    # chi doi kieu bo dau cu/moi khi van o cuoi tu (hoà->hòa, thuỷ->thủy); khong dong vao toán, hoàn...
    t = N(t).replace(N("kĩ"), N("kỹ"))
    return RG_DAU.sub(lambda m: N(DOI_DAU[m.group(1)]), t)
# bieu thuc cung duoc chuan hoa dau nhu du lieu (quỹ -> qũy ...)
LUAT_C = [(m, re.compile(chuan_dau(p))) for m, p in LUAT]
# Nhan phu (khong thuoc danh muc) de bao cao do phu cho minh bach
NGOAI = re.compile(chuan_dau(r"bảo vệ|an ninh|bảo an|tạp vụ|lao động phổ thông|giúp việc|vệ sinh|\bphụ việc"))
CHUNG = re.compile(chuan_dau(r"^(nhân viên|chuyên viên|thực tập sinh|cộng tác viên|quản lý|giám đốc|phó giám đốc|giám đốc điều hành|trưởng phòng|trưởng nhóm|trưởng ca|trưởng|giám sát|kỹ sư|cán bộ|nam|nữ|hcm|hà nội|quận|tphcm|hồ chí minh|đà nẵng|nhân viên nghiệp vụ|nhân viên dự án|nhân viên vận hành)?$"))
def nhan_phu(t):
    if not isinstance(t, str) or CHUNG.search(chuan_dau(t)): return "chung_chung"
    if NGOAI.search(chuan_dau(t)): return "ngoai_pham_vi"
    return "chua_gan"
def gan(t):
    if not isinstance(t, str): return None
    t = chuan_dau(t)
    for m, rg in LUAT_C:
        if rg.search(t): return None if m == "_BO_QUA" else m
    return None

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
