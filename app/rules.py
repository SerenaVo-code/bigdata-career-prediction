"""Bộ quy tắc gợi ý hướng nghề từ hồ sơ học sinh (không dùng mô hình học máy, mọi điểm số đều giải thích được).

Luồng: câu trả lời → hồ sơ (hoạt động em thích + thế mạnh) → so với nhiệm vụ của từng nghề
→ điểm + lý do + dẫn chứng từ tin tuyển dụng thật (tỷ lệ tin nhắc kỹ năng, câu trích).

Quy tắc chấm điểm:
  * Mỗi nhiệm vụ nghề có danh sách hoạt động liên quan; hoạt động đứng đầu là hoạt động CHÍNH của nhiệm vụ,
    các hoạt động sau là PHỤ (tính một nửa). Một nhiệm vụ "khớp" khi hồ sơ có ít nhất một hoạt động đó.
      - Hoạt động em đã xác nhận (chọn trải nghiệm, trả lời câu hỏi thêm, tự kể): trọng số 1.
      - Hoạt động chỉ đoán từ môn học (em bỏ qua câu hỏi thêm): trọng số 0,3.
    Điểm hoạt động = 3 × tổng (trọng số × hệ số chính/phụ) cao nhất của từng nhiệm vụ khớp.
  * Thế mạnh em tự nhận: chỉ cộng phần tỷ lệ tin năm 2025 của nghề VƯỢT trung bình 7 nghề, ÷ 10, tối đa 1,5 điểm mỗi
    thế mạnh. Nhờ vậy nghề có tin viết nhiều kỹ năng mềm không tự nhiên được cộng nhiều hơn.
  * Mức khớp chỉ tính hoạt động em ĐÃ XÁC NHẬN (không tính hoạt động đoán từ môn học): "cao" khi điểm ≥ 6
    (khoảng hai nhiệm vụ chính), "vừa" khi ≥ 3, còn lại "thấp".
    Hướng "thấp" không được đưa lên nhóm gợi ý chính; nếu không có hướng nào từ "vừa" trở lên, website báo rằng
    hồ sơ có thể thuộc nhóm nghề chưa có trong dữ liệu.
  * Điều kiện học tập KHÔNG dùng để loại hay hạ điểm nghề nào; chỉ được ghi lại trong hồ sơ.
"""
from __future__ import annotations
import json, re
from dataclasses import dataclass, field
from pathlib import Path

TRONG_SO_XAC_NHAN, TRONG_SO_DOAN = 1.0, 0.3
HE_SO_NHIEM_VU, CHIA_TY_LE, TRAN_THE_MANH = 3.0, 10.0, 1.5
NGUONG_KHOP_CAO, NGUONG_KHOP_VUA = 6.0, 3.0
N_IT = 300                  # dưới số tin này thì tỷ lệ của năm đó dao động lớn → cảnh báo trên website
HE_SO_PHU = 0.5
NAM_SO_SANH = (2022, 2025)


@dataclass
class KhoTriThuc:
    cau_hoi: dict
    nghe: list
    ty_le: dict          # {ma_nghe: {ma_ky_nang: {"ten", "nam", "ty_le"}}}
    web: dict            # {ma_nghe: bản ghi nghề của du_lieu_web.json}

    @property
    def nhan_hd(self) -> dict:
        return self.cau_hoi["hoat_dong"]

    def mon(self, ma):
        return next(m for m in self.cau_hoi["mon"] if m["ma"] == ma)

    def nghe_theo_ma(self, ma):
        return next(n for n in self.nghe if n["ma"] == ma)

    def ty_le_ky_nang(self, ma_nghe, ma_kn):
        """(tên, tỷ lệ 2022, tỷ lệ 2025) hoặc None nếu không có số liệu."""
        r = self.ty_le.get(ma_nghe, {}).get(ma_kn)
        if not r:
            return None
        nam = dict(zip(r["nam"], r["ty_le"]))
        return r["ten"], nam.get(NAM_SO_SANH[0]), nam.get(NAM_SO_SANH[1])

    def so_tin(self, ma_nghe, nam):
        return self.web.get(ma_nghe, {}).get("so_tin", {}).get(str(nam))

    def ty_le_tb(self, ma_kn, nam=NAM_SO_SANH[1]):
        """Tỷ lệ trung bình của kỹ năng trên các nghề có số liệu năm `nam`."""
        v = [self.ty_le_ky_nang(n["ma"], ma_kn) for n in self.nghe]
        v = [x[2] for x in v if x and x[2] is not None]
        return sum(v) / len(v) if v else None

    def vi_du(self, ma_nghe, ma_kn):
        for k in self.web.get(ma_nghe, {}).get("ky_nang", []):
            if k["ma"] == ma_kn:
                return k.get("vi_du", [])
        return []


def tai_kho(thu_muc: str | Path) -> KhoTriThuc:
    p = Path(thu_muc)
    doc = lambda f: json.loads((p / f).read_text(encoding="utf-8"))
    web = {n["ma"]: n for n in doc("du_lieu_web.json")["nghe"]}
    return KhoTriThuc(doc("cau_hoi.json"), doc("nghe.json")["nghe"], doc("ty_le_ky_nang.json"), web)


# ---------------- Hồ sơ ----------------
@dataclass
class HoSo:
    mon: list = field(default_factory=list)                 # mã môn em thích
    trai_nghiem: list = field(default_factory=list)         # mã trải nghiệm đã chọn
    tu_ke: str = ""                                         # em tự kể
    tra_loi_them: dict = field(default_factory=dict)        # {ma_mon: [hoạt động]}
    the_manh: list = field(default_factory=list)            # mã kỹ năng
    dieu_kien: list = field(default_factory=list)
    bo_hoat_dong: list = field(default_factory=list)        # hoạt động em gạch bỏ khi xác nhận
    them_hoat_dong: list = field(default_factory=list)      # hoạt động em thêm khi xác nhận

    def to_dict(self):
        return self.__dict__.copy()


def hoat_dong_tu_loi_ke(van_ban: str, kho: KhoTriThuc) -> set:
    t = (van_ban or "").lower()
    return {r["hoat_dong"] for r in kho.cau_hoi["tu_khoa"] if re.search(r["mau"], t)}


def hoat_dong_cu_the(hs: HoSo, kho: KhoTriThuc) -> set:
    """Hoạt động lấy từ trải nghiệm cụ thể và lời tự kể (chưa tính câu hỏi thêm)."""
    s = set()
    for tn in kho.cau_hoi["trai_nghiem"]:
        if tn["ma"] in hs.trai_nghiem:
            s |= set(tn["hoat_dong"])
    return s | hoat_dong_tu_loi_ke(hs.tu_ke, kho)


def mon_can_hoi_them(hs: HoSo, kho: KhoTriThuc) -> list:
    """Môn em chọn nhưng chưa rõ em thích làm việc gì trong môn đó.
    Bỏ qua nếu trải nghiệm hoặc lời kể đã có một hoạt động thuộc môn ấy."""
    cu_the = hoat_dong_cu_the(hs, kho)
    return [m for m in hs.mon if not (set(kho.mon(m)["lua_chon"]) & cu_the)]


def nguon_hoat_dong(hs: HoSo, kho: KhoTriThuc) -> dict:
    """{hoạt động: {"trong_so": float, "nguon": [câu mô tả]}}"""
    out = {}

    def them(hd, w, nguon):
        r = out.setdefault(hd, {"trong_so": 0.0, "nguon": []})
        r["trong_so"] = max(r["trong_so"], w)
        if nguon not in r["nguon"]:
            r["nguon"].append(nguon)

    for tn in kho.cau_hoi["trai_nghiem"]:
        if tn["ma"] in hs.trai_nghiem:
            for hd in tn["hoat_dong"]:
                them(hd, TRONG_SO_XAC_NHAN, f"em đã từng: {tn['ten'].lower()}")
    for hd in hoat_dong_tu_loi_ke(hs.tu_ke, kho):
        them(hd, TRONG_SO_XAC_NHAN, "em tự kể")
    can_hoi = set(mon_can_hoi_them(hs, kho))
    for m in hs.mon:
        mon = kho.mon(m)
        tl = hs.tra_loi_them.get(m) or []
        for hd in tl:
            them(hd, TRONG_SO_XAC_NHAN, f"em thích môn {mon['ten']} và chọn việc này")
        if m in can_hoi and not tl:               # bỏ qua câu hỏi thêm → chỉ đoán nhẹ
            for hd in mon["lua_chon"]:
                them(hd, TRONG_SO_DOAN, f"đoán từ môn {mon['ten']} (em chưa nói rõ)")
    for hd in hs.them_hoat_dong:
        them(hd, TRONG_SO_XAC_NHAN, "em thêm khi xác nhận hồ sơ")
    for hd in hs.bo_hoat_dong:
        out.pop(hd, None)
    return out


def tom_tat(hs: HoSo, kho: KhoTriThuc) -> list:
    hd = nguon_hoat_dong(hs, kho)
    chac = [kho.nhan_hd[h] for h, r in hd.items() if r["trong_so"] >= TRONG_SO_XAC_NHAN]
    doan = [kho.nhan_hd[h] for h, r in hd.items() if r["trong_so"] < TRONG_SO_XAC_NHAN]
    tm = [x["ten"].lower() for x in kho.cau_hoi["the_manh"] if x["ma"] in hs.the_manh]
    cau = []
    if hs.mon:
        cau.append("Môn em thích: " + ", ".join(kho.mon(m)["ten"] for m in hs.mon) + ".")
    if chac:
        cau.append("Việc em thích làm: " + "; ".join(chac) + ".")
    if doan:
        cau.append("Có thể em cũng thích (hệ thống đoán, em nên xác nhận): " + "; ".join(doan) + ".")
    if tm:
        cau.append("Em tự thấy mình làm tốt: " + ", ".join(tm) + ".")
    if hs.dieu_kien:
        cau.append("Điều kiện học tập em quan tâm: " + "; ".join(d.lower() for d in hs.dieu_kien)
                   + ". (Không dùng để loại hướng nghề nào.)")
    return cau


# ---------------- Gợi ý ----------------
def cham_diem_nghe(n: dict, hd: dict, hs: HoSo, kho: KhoTriThuc) -> dict:
    ly_do, nv_khop, diem_hd, diem_xn = [], [], 0.0, 0.0
    for nv in n["nhiem_vu"]:
        trung = [h for h in nv["hoat_dong"] if h in hd]
        if not trung:
            continue
        diem_h = lambda h: hd[h]["trong_so"] * (1.0 if h == nv["hoat_dong"][0] else HE_SO_PHU)
        h_tot = max(trung, key=diem_h)
        w, trung = hd[h_tot]["trong_so"], [h_tot]
        diem_hd += HE_SO_NHIEM_VU * diem_h(h_tot)
        if w >= TRONG_SO_XAC_NHAN:
            diem_xn += HE_SO_NHIEM_VU * diem_h(h_tot)
        nv_khop.append(nv["ma"])
        ly_do.append({"loai": "nhiem_vu", "trong_so": w,
                      "cau": f"Em {'thích' if w >= TRONG_SO_XAC_NHAN else 'có thể thích'} "
                             f"{kho.nhan_hd[trung[0]]} → nhiệm vụ: “{nv['ten']}”."})
    diem_tm = 0.0
    for ma in hs.the_manh:
        r = kho.ty_le_ky_nang(n["ma"], ma)
        if not r or r[2] is None:
            continue
        ten, _, r25 = r
        tb = kho.ty_le_tb(ma) or 0.0
        cong = min(max(r25 - tb, 0.0) / CHIA_TY_LE, TRAN_THE_MANH)
        diem_tm += cong
        if cong > 0:
            ten_tm = next(x["ten"] for x in kho.cau_hoi["the_manh"] if x["ma"] == ma).lower()
            ly_do.append({"loai": "the_manh", "trong_so": cong,
                          "cau": f"Em tự thấy mình {ten_tm} → {fmt(r25)}% tin {n['ten']} năm 2025 nhắc “{ten.lower()}”, "
                                 f"cao hơn mức trung bình {fmt(tb)}% của các nghề."})
    muc = "cao" if diem_xn >= NGUONG_KHOP_CAO else "vừa" if diem_xn >= NGUONG_KHOP_VUA else "thấp"
    return {"diem": round(diem_hd + diem_tm, 2), "diem_hoat_dong": round(diem_hd, 2), "diem_the_manh": round(diem_tm, 2),
            "muc_khop": muc,
            "nhiem_vu_khop": nv_khop, "ly_do": ly_do}


def wilson_pct(ty_le_pct, n, z=1.96):
    """Khoảng tin cậy Wilson 95% (đơn vị %) từ tỷ lệ % và số tin n."""
    p = ty_le_pct / 100
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return (round(100 * max(c - h, 0), 1), round(100 * min(c + h, 1), 1))


def fmt(x):
    return f"{x:.1f}".replace(".", ",")


def bang_chung(n: dict, nv_khop: list, kho: KhoTriThuc, toi_da=6) -> list:
    """Kỹ năng gắn với nhiệm vụ khớp (trước), rồi kỹ năng phổ biến nhất của nghề; kèm tỷ lệ 2022 → 2025."""
    gan = []
    for nv in n["nhiem_vu"]:
        if nv["ma"] in nv_khop:
            gan += [k for k in nv["ky_nang"] if k not in gan]
    pho_bien = sorted(kho.ty_le.get(n["ma"], {}).items(), key=lambda kv: -(kv[1]["ty_le"][-1] if kv[1]["ty_le"] else 0))
    ma_kn = gan + [k for k, _ in pho_bien if k not in gan]
    out = []
    for k in ma_kn:
        r = kho.ty_le_ky_nang(n["ma"], k)
        if r and r[2] is not None:
            n22, n25 = kho.so_tin(n["ma"], NAM_SO_SANH[0]), kho.so_tin(n["ma"], NAM_SO_SANH[1])
            ci = wilson_pct(r[2], n25) if n25 else (None, None)
            out.append({"ma": k, "ten": r[0], "ty_le_2022": r[1], "ty_le_2025": r[2], "gan_nhiem_vu": k in gan,
                        "n_2022": n22, "n_2025": n25, "ci_2025": ci})
        if len(out) >= toi_da:
            break
    return out


def cau_trich(n: dict, kn: list, kho: KhoTriThuc, toi_da=2) -> list:
    out = []
    for k in kn:
        for c in kho.vi_du(n["ma"], k["ma"]):
            if c not in out:
                out.append(c)
                break
        if len(out) >= toi_da:
            break
    return out


def viec_thu_sap_xep(n: dict, nv_khop: list) -> list:
    return sorted(n["viec_thu"], key=lambda v: -len(set(v["nhiem_vu"]) & set(nv_khop)))


def goi_y(hs: HoSo, kho: KhoTriThuc) -> list:
    """Danh sách mọi nghề có điểm > 0, xếp giảm dần (hòa điểm thì theo tên)."""
    hd = nguon_hoat_dong(hs, kho)
    if not hd and not hs.the_manh:
        return []
    kq = []
    for n in kho.nghe:
        c = cham_diem_nghe(n, hd, hs, kho)
        if c["diem"] <= 0:
            continue
        kn = bang_chung(n, c["nhiem_vu_khop"], kho)
        web = kho.web.get(n["ma"], {})
        kq.append({**c, "ma": n["ma"], "ten": n["ten"], "mo_ta": n["mo_ta"],
                   "nhiem_vu": [nv for nv in n["nhiem_vu"] if nv["ma"] in c["nhiem_vu_khop"]],
                   "ky_nang": kn, "cau_trich": cau_trich(n, kn, kho),
                   "viec_thu": viec_thu_sap_xep(n, c["nhiem_vu_khop"]),
                   "so_tin_2025": web.get("so_tin", {}).get("2025"),
                   "ai": web.get("ai")})
    kq.sort(key=lambda r: (-r["diem"], r["ten"]))
    return kq


def so_sanh(ma1: str, ma2: str, kho: KhoTriThuc, moi_nghe=5) -> list:
    """Bảng so sánh: kỹ năng phổ biến nhất của hai nghề, tỷ lệ tin năm 2025 ở mỗi nghề."""
    def top(ma):
        return [k for k, _ in sorted(kho.ty_le[ma].items(), key=lambda kv: -kv[1]["ty_le"][-1])[:moi_nghe]]
    ma_kn = list(dict.fromkeys(top(ma1) + top(ma2)))
    rows = []
    for k in ma_kn:
        a, b = kho.ty_le_ky_nang(ma1, k), kho.ty_le_ky_nang(ma2, k)
        ten = (a or b)[0]
        rows.append({"ky_nang": ten, ma1: a[2] if a else None, ma2: b[2] if b else None})
    return rows
