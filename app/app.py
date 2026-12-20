"""Bản đồ kỹ năng nghề – website gợi ý hướng nghề cho học sinh lớp 11–12 (Nhóm 20, môn Phân tích dữ liệu lớn, UIT).
Chạy:  streamlit run app.py
Dữ liệu: tỷ lệ tin tuyển dụng nhắc từng kỹ năng theo nghề và năm (PySpark, TiniX 2022–2025) + câu hỏi và nhiệm vụ nghề (JSON).
"""
import json
from functools import partial
from datetime import datetime
from pathlib import Path
import pandas as pd
import streamlit as st
from rules import tai_kho, HoSo, mon_can_hoi_them, nguon_hoat_dong, tom_tat, goi_y, so_sanh, fmt, TRONG_SO_XAC_NHAN

st.set_page_config(page_title="Bản đồ kỹ năng nghề", page_icon="🧭", layout="wide")
ms = partial(st.multiselect, placeholder="Chọn…")
KHO = tai_kho(Path(__file__).parent / "data")
NHAN_HD = KHO.nhan_hd
MON = {m["ma"]: m["ten"] for m in KHO.cau_hoi["mon"]}
TN = {t["ma"]: t["ten"] for t in KHO.cau_hoi["trai_nghiem"]}
TM = {t["ma"]: t["ten"] for t in KHO.cau_hoi["the_manh"]}
BUOC = ["Em thích gì?", "Hỏi thêm", "Em làm tốt điều gì?", "Xác nhận hồ sơ", "Các hướng nghề", "Ghi lại lựa chọn"]

st.markdown("""<style>
.block-container{padding-top:2rem;max-width:1100px}
h1,h2,h3{color:#000046}
.the{border:1px solid #D5E3F5;border-radius:12px;padding:1rem 1.2rem;margin-bottom:.6rem;background:#F7FBFF}
.lydo{font-size:.95rem;margin:.15rem 0}
.trich{border-left:4px solid #0072FF;padding:.3rem .8rem;color:#33384F;font-style:italic;margin:.4rem 0;background:#EEF6FF}
.nho{color:#6B7086;font-size:.85rem}
</style>""", unsafe_allow_html=True)

ss = st.session_state
if "buoc" not in ss:
    ss.buoc, ss.hs, ss.chon_viec, ss.mo_nghe = 0, HoSo(), {}, None


def di(b):
    ss.buoc = b
    st.rerun()


def hs() -> HoSo:
    return ss.hs


# ---------- Thanh bên ----------
with st.sidebar:
    st.markdown("### 🧭 Bản đồ kỹ năng nghề")
    st.caption("Dành cho học sinh lớp 11–12")
    for i, ten in enumerate(BUOC):
        dau = "✅" if i < ss.buoc else ("👉" if i == ss.buoc else "▫️")
        st.markdown(f"{dau} {i + 1}. {ten}")
    st.divider()
    with st.expander("Website này dựa trên gì?"):
        st.markdown(
            "- **Dữ liệu:** 110.696 tin tuyển dụng Việt Nam của 7 nhóm nghề (bộ TiniX, 2022–2026), "
            "xử lý bằng PySpark. Tỷ lệ là phần trăm tin trong nghề có nhắc kỹ năng đó.\n"
            "- **Gợi ý:** bộ quy tắc minh bạch, nối việc em thích với nhiệm vụ của nghề. Không có \"đáp án đúng\".\n"
            "- **Giới hạn:** mới có 7 nhóm nghề; điều kiện học tập không dùng để loại nghề nào.")
    if st.button("↺ Làm lại từ đầu"):
        ss.clear()
        st.rerun()

# ---------- Bước 1 ----------
if ss.buoc == 0:
    st.title("Em thích gì?")
    st.write("Không có câu trả lời đúng hay sai. Em chọn những gì gần với mình nhất.")
    mon = ms("Những môn em thích (tối đa 3)", list(MON), default=hs().mon,
                         format_func=MON.get, max_selections=3)
    st.markdown("**Em đã từng làm việc nào dưới đây và thấy thích?** (có thể bỏ trống)")
    cols = st.columns(2)
    tn = [ma for i, (ma, ten) in enumerate(TN.items())
          if cols[i % 2].checkbox(ten, value=ma in hs().trai_nghiem, key=f"tn_{ma}")]
    tu_ke = st.text_area("Kể thêm một việc em đã làm và thấy vui (không bắt buộc)", value=hs().tu_ke,
                         placeholder="Ví dụ: Em làm khảo sát món ăn yêu thích của lớp rồi vẽ biểu đồ cho cả lớp xem.")
    if st.button("Tiếp tục →", type="primary"):
        if not (mon or tn or tu_ke.strip()):
            st.warning("Em chọn ít nhất một môn, một trải nghiệm hoặc kể một việc nhé.")
        else:
            h = hs()
            h.mon, h.trai_nghiem, h.tu_ke = mon, tn, tu_ke
            h.tra_loi_them = {m: v for m, v in h.tra_loi_them.items() if m in mon}
            di(1 if mon_can_hoi_them(h, KHO) else 2)

# ---------- Bước 2 ----------
elif ss.buoc == 1:
    st.title("Hỏi thêm một chút")
    can = mon_can_hoi_them(hs(), KHO)
    st.write("Em mới cho biết môn học yêu thích, nhưng chưa rõ em thích **làm việc gì** trong môn đó. "
             "Câu trả lời giúp gợi ý sát với em hơn.")
    tra_loi = {}
    for m in can:
        mon = KHO.mon(m)
        tra_loi[m] = ms(f"**{mon['ten']}:** {mon['hoi_them']}", mon["lua_chon"],
                                    default=hs().tra_loi_them.get(m, []), format_func=NHAN_HD.get, key=f"ht_{m}")
    st.caption("Nếu chưa chắc, em có thể bỏ trống. Hệ thống sẽ chỉ đoán nhẹ và nhờ em xác nhận sau.")
    c1, c2 = st.columns([1, 5])
    if c1.button("← Quay lại"):
        di(0)
    if c2.button("Tiếp tục →", type="primary"):
        hs().tra_loi_them.update(tra_loi)
        di(2)

# ---------- Bước 3 ----------
elif ss.buoc == 2:
    st.title("Em tự thấy mình làm tốt điều gì?")
    tm = ms("Chọn tối đa 4 điều", list(TM), default=hs().the_manh, format_func=TM.get, max_selections=4)
    dk = ms("Điều kiện học tập em đang quan tâm (không bắt buộc)", KHO.cau_hoi["dieu_kien"], default=hs().dieu_kien)
    st.caption("Điều kiện học tập chỉ được ghi vào hồ sơ để em nhớ khi tìm trường, không dùng để loại hướng nghề nào.")
    c1, c2 = st.columns([1, 5])
    if c1.button("← Quay lại"):
        di(1 if mon_can_hoi_them(hs(), KHO) else 0)
    if c2.button("Tiếp tục →", type="primary"):
        hs().the_manh, hs().dieu_kien = tm, dk
        di(3)

# ---------- Bước 4 ----------
elif ss.buoc == 3:
    st.title("Đây có đúng là em không?")
    st.write("Em đọc lại bản tóm tắt. Chỗ nào chưa đúng thì sửa ngay bên dưới.")
    st.markdown('<div class="the">' + "".join(f"<p>• {c}</p>" for c in tom_tat(hs(), KHO)) + "</div>", unsafe_allow_html=True)
    h = hs()
    hd = nguon_hoat_dong(HoSo(**{**h.to_dict(), "bo_hoat_dong": [], "them_hoat_dong": []}), KHO)
    giu = ms("Việc em thích làm (bỏ chọn việc nào không đúng)", list(hd),
                         default=[x for x in hd if x not in h.bo_hoat_dong], format_func=NHAN_HD.get)
    con_lai = [x for x in NHAN_HD if x not in hd]
    them = ms("Thêm việc khác em cũng thích", con_lai,
                          default=[x for x in h.them_hoat_dong if x in con_lai], format_func=NHAN_HD.get)
    with st.expander("Vì sao hệ thống ghi những việc này?"):
        for x, r in hd.items():
            st.markdown(f"- **{NHAN_HD[x]}**: {'; '.join(r['nguon'])}")
    c1, c2 = st.columns([1, 5])
    if c1.button("← Quay lại"):
        di(2)
    if c2.button("Đúng rồi, xem các hướng nghề →", type="primary"):
        h.bo_hoat_dong = [x for x in hd if x not in giu]
        h.them_hoat_dong = them
        if not (nguon_hoat_dong(h, KHO) or h.the_manh):
            st.warning("Hồ sơ đang trống. Em giữ lại hoặc thêm ít nhất một việc em thích nhé.")
        else:
            ss.mo_nghe = None
            di(4)

# ---------- Bước 5 ----------
elif ss.buoc == 4:
    kq = goi_y(hs(), KHO)
    st.title("Các hướng nghề em có thể tìm hiểu")
    st.write("Đây là những hướng có liên hệ với việc em thích, kèm dẫn chứng từ tin tuyển dụng thật. "
             "Em mở từng hướng, so sánh, rồi tự chọn hướng muốn tìm hiểu sâu.")
    if not kq:
        st.info("Chưa đủ thông tin để gợi ý. Em quay lại thêm việc em thích nhé.")
    tot = [r for r in kq if r["muc_khop"] != "thấp"]
    chinh = tot[:3]
    khac = [r for r in kq if r not in chinh]
    if kq and not tot:
        st.warning("Hồ sơ của em chưa khớp rõ với 7 nhóm nghề có trong dữ liệu (CNTT, Phân tích dữ liệu, Thiết kế, "
                   "Marketing, Kế toán, Xây dựng, Kỹ sư điện). Em có thể quay lại bước 2 kể thêm việc em thích làm, "
                   "hoặc hướng em quan tâm thuộc nhóm nghề website chưa có dữ liệu, ví dụ Y – Dược, Giáo dục, Luật. "
                   "Các hướng dưới đây chỉ để tham khảo.")

    def the_nghe(r, mo):
        with st.expander(f"**{r['ten']}** · mức khớp: {r['muc_khop']}", expanded=mo):
            st.write(r["mo_ta"])
            st.markdown("**Vì sao có gợi ý này?**")
            for l in r["ly_do"]:
                st.markdown(f'<p class="lydo">• {l["cau"]}</p>', unsafe_allow_html=True)
            if r["nhiem_vu"]:
                st.markdown("**Những nhiệm vụ của nghề gần với em:** " + "; ".join(nv["ten"] for nv in r["nhiem_vu"]) + ".")
            so_tin = f"{r['so_tin_2025']:,}".replace(",", ".") if r.get("so_tin_2025") else "?"
            n22 = r["ky_nang"][0]["n_2022"] if r["ky_nang"] else None
            so22 = f"{n22:,}".replace(",", ".") if n22 else "?"
            st.markdown(f"**Kỹ năng tin tuyển dụng hay nhắc** (% tin của nghề có nhắc kỹ năng; {so22} tin năm 2022, {so_tin} tin năm 2025)")
            if n22 and n22 < 300:
                st.caption(f"⚠️ Năm 2022 nghề này chỉ có {so22} tin nên tỷ lệ 2022 dao động khá lớn; nên xem cùng khoảng tin cậy.")
            df = pd.DataFrame([{"Kỹ năng": k["ten"] + (" ⭐" if k["gan_nhiem_vu"] else ""),
                                "2022 (%)": k["ty_le_2022"], "2025 (%)": k["ty_le_2025"],
                                "2025 – khoảng tin cậy 95%": (f"{fmt(k['ci_2025'][0])}–{fmt(k['ci_2025'][1])}"
                                                              if k["ci_2025"][0] is not None else "–")} for k in r["ky_nang"]])
            st.dataframe(df, hide_index=True, use_container_width=True, column_config={
                "Kỹ năng": st.column_config.TextColumn(width="large"),
                "2022 (%)": st.column_config.NumberColumn(format="%.1f", width="small"),
                "2025 (%)": st.column_config.ProgressColumn(format="%.1f", min_value=0, max_value=100, width="medium")})
            st.markdown('<span class="nho">⭐ kỹ năng gắn với nhiệm vụ gần em. Nguồn: TiniX, cách nhận diện A (từ điển).</span>',
                        unsafe_allow_html=True)
            c1, c2 = st.columns([2, 3])
            with c1:
                if r.get("ai") and r["ai"].get("nam"):
                    ai = pd.DataFrame({"Năm": [str(n) for n in r["ai"]["nam"]], "% tin nhắc công cụ AI": r["ai"]["A"]}).set_index("Năm")
                    ai = ai.loc[[n for n in ai.index if n != "2026"]]
                    st.markdown("**Tin nhắc công cụ AI (%)**")
                    st.bar_chart(ai, height=180, color="#0072FF")
            with c2:
                st.markdown("**Tin tuyển dụng thật viết gì?**")
                for c in r["cau_trich"]:
                    st.markdown(f'<div class="trich">“{c}”</div>', unsafe_allow_html=True)
            st.markdown("**Một việc em có thể thử trong tuần này**")
            ds = [v["ten"] for v in r["viec_thu"]]
            cu = ss.chon_viec.get(r["ma"])
            chon = st.radio("Chọn một việc", ds, index=ds.index(cu) if cu in ds else None, key=f"vt_{r['ma']}",
                            label_visibility="collapsed")
            if chon:
                ss.chon_viec[r["ma"]] = chon

    for i, r in enumerate(chinh):
        the_nghe(r, mo=(i == 0 and ss.mo_nghe is None) or ss.mo_nghe == r["ma"])
    if khac:
        st.markdown("#### Các hướng khác em có thể mở")
        st.caption("Liên hệ với hồ sơ của em ít hơn, nhưng vẫn đáng xem nếu em còn phân vân.")
        for r in khac:
            the_nghe(r, mo=ss.mo_nghe == r["ma"])
    if len(kq) >= 2:
        st.markdown("#### So sánh hai hướng")
        ten = {r["ma"]: r["ten"] for r in kq}
        c1, c2 = st.columns(2)
        a = c1.selectbox("Hướng 1", list(ten), index=0, format_func=ten.get)
        b = c2.selectbox("Hướng 2", list(ten), index=1, format_func=ten.get)
        if a != b:
            rows = so_sanh(a, b, KHO)
            o = lambda v: fmt(v) if v is not None else "–"
            st.dataframe(pd.DataFrame([{"Kỹ năng": x["ky_nang"], f"{ten[a]} (%)": o(x[a]), f"{ten[b]} (%)": o(x[b])} for x in rows]),
                         hide_index=True, use_container_width=True)
            st.caption("Phần trăm tin tuyển dụng năm 2025 của từng nghề có nhắc kỹ năng. "
                       "Dấu – là kỹ năng chuyên môn chỉ được dò ở nghề kia.")
    c1, c2 = st.columns([1, 5])
    if c1.button("← Sửa hồ sơ"):
        di(3)
    if c2.button("Ghi lại lựa chọn của em →", type="primary"):
        di(5)

# ---------- Bước 6 ----------
elif ss.buoc == 5:
    kq = goi_y(hs(), KHO)
    st.title("Ghi lại lựa chọn của em")
    st.write("Bốn câu ngắn giúp em nhớ vì sao mình chọn hướng này, và giúp nhóm biết website có ích hay không.")
    ten = {r["ma"]: r["ten"] for r in kq}
    huong = st.selectbox("1. Hướng nghề em muốn tìm hiểu sâu nhất", list(ten), format_func=ten.get) if ten else None
    dac_diem = st.text_input("2. Một đặc điểm của em hợp với hướng này", placeholder="Ví dụ: em thích vẽ biểu đồ và giải thích cho bạn")
    r = next((x for x in kq if x["ma"] == huong), None)
    goi = [l["cau"] for l in r["ly_do"]] + [f"Tin tuyển dụng ghi: “{c}”" for c in r["cau_trich"]] if r else []
    dan_chung = st.selectbox("3. Một dẫn chứng về nghề mà em thấy thuyết phục", goi, index=None, placeholder="Chọn một dẫn chứng")
    viec = st.selectbox("4. Việc em sẽ thử trong tuần này", [v["ten"] for v in r["viec_thu"]] if r else [],
                        index=([v["ten"] for v in r["viec_thu"]].index(ss.chon_viec[huong]) if r and ss.chon_viec.get(huong) in
                               [v["ten"] for v in r["viec_thu"]] else None), placeholder="Chọn một việc")
    ban_ghi = {"thoi_diem": datetime.now().isoformat(timespec="seconds"), "ho_so": hs().to_dict(),
               "goi_y": [{"ma": x["ma"], "diem": x["diem"]} for x in kq],
               "lua_chon": {"huong": huong, "dac_diem": dac_diem, "dan_chung": dan_chung, "viec_thu": viec}}
    st.download_button("⬇ Tải phiếu của em (JSON)", json.dumps(ban_ghi, ensure_ascii=False, indent=1),
                       file_name="phieu_ban_do_ky_nang.json", mime="application/json",
                       disabled=not (huong and dac_diem and dan_chung and viec))
    if huong and dac_diem and dan_chung and viec:
        st.success(f"Em chọn tìm hiểu **{ten[huong]}** và sẽ thử: {viec.lower()}. Sau khi thử, em có thể quay lại mở hướng khác.")
    if st.button("← Xem lại các hướng nghề"):
        di(4)
