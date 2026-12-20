from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "app"))
from rules import tai_kho, HoSo, mon_can_hoi_them, nguon_hoat_dong, goi_y, tom_tat, so_sanh, hoat_dong_tu_loi_ke

KHO = tai_kho(Path(__file__).resolve().parents[2] / "app" / "data")


def test_du_lieu_nhat_quan():
    hd = set(KHO.nhan_hd)
    for m in KHO.cau_hoi["mon"]:
        assert set(m["lua_chon"]) <= hd, m["ma"]
    for t in KHO.cau_hoi["trai_nghiem"]:
        assert set(t["hoat_dong"]) <= hd, t["ma"]
    for n in KHO.nghe:
        ma_nv = {nv["ma"] for nv in n["nhiem_vu"]}
        for nv in n["nhiem_vu"]:
            assert set(nv["hoat_dong"]) <= hd, nv["ma"]
            for k in nv["ky_nang"]:                       # mọi kỹ năng gắn nhiệm vụ đều có số liệu thật
                assert KHO.ty_le_ky_nang(n["ma"], k), (n["ma"], k)
        for v in n["viec_thu"]:
            assert set(v["nhiem_vu"]) <= ma_nv
    for t in KHO.cau_hoi["the_manh"]:                    # mỗi thế mạnh có số liệu ở ít nhất 5 nghề
        assert sum(bool(KHO.ty_le_ky_nang(n["ma"], t["ma"])) for n in KHO.nghe) >= 5, t["ma"]


def test_hoi_them_khi_chi_noi_mon():
    hs = HoSo(mon=["TOAN"])
    assert mon_can_hoi_them(hs, KHO) == ["TOAN"]


def test_bo_qua_hoi_them_khi_da_ke_trai_nghiem():
    hs = HoSo(mon=["TOAN"], trai_nghiem=["khao_sat_lop"])
    assert mon_can_hoi_them(hs, KHO) == []
    hs2 = HoSo(mon=["TOAN"], tu_ke="Em hay vẽ biểu đồ kết quả khảo sát cho lớp")
    assert mon_can_hoi_them(hs2, KHO) == []


def test_tinh_huong_slide_07_12():
    """Học sinh thích Toán; hỏi thêm → thích vẽ biểu đồ và giải thích kết quả; tự thấy giao tiếp tốt."""
    hs = HoSo(mon=["TOAN"], tra_loi_them={"TOAN": ["ve_bieu_do", "giai_thich_ket_qua"]}, the_manh=["GIAO_TIEP"])
    kq = goi_y(hs, KHO)
    ma = [r["ma"] for r in kq]
    assert ma[0] == "DU_LIEU"
    assert len(kq) >= 3                                # luôn nhiều hướng, không một đáp án duy nhất
    assert "MARKETING" in ma[:4]
    dl = kq[0]
    assert any("56,8%" in l["cau"] for l in dl["ly_do"])   # dẫn chứng: tỷ lệ tin DU_LIEU 2025 nhắc giao tiếp
    assert dl["cau_trich"]                                   # có câu trích từ tin thật


def test_bo_qua_cau_hoi_them_chi_doan_nhe():
    hs = HoSo(mon=["TOAN"])
    hd = nguon_hoat_dong(hs, KHO)
    assert all(r["trong_so"] < 1 for r in hd.values())
    assert any("Có thể em cũng thích" in c for c in tom_tat(hs, KHO))


def test_gach_bo_khi_xac_nhan():
    hs = HoSo(trai_nghiem=["fanpage"], bo_hoat_dong=["quay_dung_video"])
    assert "quay_dung_video" not in nguon_hoat_dong(hs, KHO)


def test_dieu_kien_khong_doi_xep_hang():
    a = HoSo(trai_nghiem=["quy_lop", "mo_hinh"], the_manh=["CAN_THAN"])
    b = HoSo(trai_nghiem=["quy_lop", "mo_hinh"], the_manh=["CAN_THAN"], dieu_kien=["Học phí là điều em lo"])
    assert [(r["ma"], r["diem"]) for r in goi_y(a, KHO)] == [(r["ma"], r["diem"]) for r in goi_y(b, KHO)]


def test_ho_so_trong():
    assert goi_y(HoSo(), KHO) == []


def test_cac_ho_so_khac_nhau_cho_nghe_dau_khac_nhau():
    cases = {"KE_TOAN": HoSo(trai_nghiem=["quy_lop"], the_manh=["CAN_THAN"]),
             "THIET_KE": HoSo(trai_nghiem=["poster"], the_manh=["SANG_TAO"]),
             "CNTT": HoSo(trai_nghiem=["tu_lam_web", "sua_may"]),
             "XAY_DUNG": HoSo(trai_nghiem=["mo_hinh"], mon=["DIA"], tra_loi_them={"DIA": ["lam_ngoai_troi"]}),
             "KS_DIEN": HoSo(trai_nghiem=["robot", "sua_do_dien"]),
             "MARKETING": HoSo(trai_nghiem=["fanpage", "ban_hang"])}
    for ky_vong, hs in cases.items():
        assert goi_y(hs, KHO)[0]["ma"] == ky_vong, (ky_vong, [(r["ma"], r["diem"]) for r in goi_y(hs, KHO)][:3])


def test_tu_khoa_va_so_sanh():
    assert {"lap_mach", "lap_trinh"} <= hoat_dong_tu_loi_ke("Em làm robot Arduino và viết code Python", KHO)
    rows = so_sanh("DU_LIEU", "MARKETING", KHO)
    assert rows and all("ky_nang" in r for r in rows)


def test_chi_doan_tu_mon_hoc_thi_muc_khop_thap():
    """Chỉ chọn môn, bỏ qua câu hỏi thêm: không hướng nào được coi là khớp rõ (website sẽ báo, không ép gợi ý)."""
    kq = goi_y(HoSo(mon=["SU"]), KHO)
    assert kq and all(r["muc_khop"] == "thấp" for r in kq)


def test_the_manh_mem_khong_tu_day_nghe_len_cao():
    """Chỉ chọn kỹ năng mềm, không có hoạt động: mọi hướng đều 'thấp', điểm thế mạnh bị chặn."""
    kq = goi_y(HoSo(the_manh=["GIAO_TIEP", "LAM_VIEC_NHOM", "CAN_THAN", "SANG_TAO"]), KHO)
    assert all(r["muc_khop"] == "thấp" for r in kq)
    assert all(r["diem_the_manh"] <= 4 * 1.5 for r in kq)


def test_bang_chung_co_so_tin_va_khoang_tin_cay():
    r = goi_y(HoSo(mon=["TOAN"], tra_loi_them={"TOAN": ["ve_bieu_do"]}), KHO)[0]
    k = r["ky_nang"][0]
    assert k["n_2025"] and k["ci_2025"][0] <= k["ty_le_2025"] <= k["ci_2025"][1]
