"""So sánh 7 cấu hình nhận diện kỹ năng ở cấp tin (đề cương 2.3–2.4, 3.2–3.3).

  A        quy tắc, không học
  B1-LR    nhãn từ A, 980 tin học,      Logistic Regression
  B1-SVM   nhãn từ A, 980 tin học,      Linear SVM
  B2-LR    nhãn từ A, toàn bộ tập học lớn (76.185 tin), Logistic Regression
  B2-SVM   nhãn từ A, toàn bộ tập học lớn,              Linear SVM
  C-LR     nhãn người đọc xác nhận, 980 tin, Logistic Regression
  C-SVM    nhãn người đọc xác nhận, 980 tin, Linear SVM

Đầu vào
  --tach      CSV: id, job, nam, tap, text. tap ∈ {hoc, hieu_chinh, kiem_thu, b2}
              hoc = 980 tin trong mẫu 1.400; b2 = phần còn lại của tập học lớn (B2 dùng hoc + b2)
  --nhan      CSV dài từ career_map.labeling.annotations (id, ma, nhan) – nhãn người cho hoc, hieu_chinh, kiem_thu
  --dac_trung dac_trung.npz từ career_map.skills.features (cùng file id kèm theo)
  --A_csv     (tuỳ chọn) dự đoán của bản quy tắc A khác, cột id, ma

Hai bước, đúng nguyên tắc "khóa trước khi mở kiểm thử":
  1) python experiments/ds200_2r/run_experiment.py ... --ra kq            → chỉ hiệu chỉnh: chọn ngưỡng trên 140 tin, ghi kq/khoa.json
  2) python experiments/ds200_2r/run_experiment.py ... --ra kq --mo_kiem_thu → đọc lại khoa.json, chấm 280 tin kiểm thử một lần
"""
import argparse
import hashlib
import json
import os
import resource
import subprocess
import time
import warnings

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC

from career_map.common.text import HAT_GIONG, PHIEN_BAN, doc_pham_vi
from career_map.evaluation.metrics import NGUONG_MAC_DINH, SO_LUOT_THU, bootstrap_f1, chon_nguong, danh_gia, nhan_ma_tran
from career_map.resources import skills_dictionary
from career_map.skills.rule_a import doc_A_ngoai, du_doan_A

warnings.filterwarnings("ignore")
CAU_HINH = [("A", None, None, None),
            ("B1-LR", "A", "980", "LR"), ("B1-SVM", "A", "980", "SVM"),
            ("B2-LR", "A", "lon", "LR"), ("B2-SVM", "A", "lon", "SVM"),
            ("C-LR", "nguoi", "980", "LR"), ("C-SVM", "nguoi", "980", "SVM")]


def tao_mo_hinh(thuat_toan, can_bang=False):
    cw = "balanced" if can_bang else None
    if thuat_toan == "LR":
        return LogisticRegression(C=1.0, solver="liblinear", max_iter=2000, class_weight=cw, random_state=HAT_GIONG)
    return LinearSVC(C=1.0, max_iter=5000, class_weight=cw, random_state=HAT_GIONG)


def diem(m, X, thuat_toan):
    return m.predict_proba(X)[:, 1] if thuat_toan == "LR" else m.decision_function(X)





def bam_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()[:16]


def bam_nhan(nhan, ids):
    """Mã băm của phần nhãn thuộc các tin `ids` (thứ tự không ảnh hưởng)."""
    d = nhan[nhan.id.isin(ids)][["id", "ma", "nhan"]].fillna("").sort_values(["id", "ma"])
    return hashlib.sha256(d.to_csv(index=False).encode()).hexdigest()[:16]


def commit_hien_tai():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                              cwd=os.path.dirname(os.path.abspath(__file__)), timeout=5).stdout.strip() or "?"
    except Exception:
        return "?"


def chay(x):
    codes, skills, _ = doc_pham_vi()
    tach = pd.read_csv(x.tach, dtype=str).fillna("").drop_duplicates("id")
    nhan = pd.read_csv(x.nhan, dtype=str)
    nguoi_duong = set(zip(nhan.loc[nhan.nhan == "1", "id"], nhan.loc[nhan.nhan == "1", "ma"]))
    co_nhan_nguoi = set(nhan.id)
    X = sparse.load_npz(x.dac_trung).tocsr()
    ids = np.load(x.dac_trung.replace(".npz", "_id.npy"), allow_pickle=True).astype(str)
    vi_tri = {i: n for n, i in enumerate(ids)}
    thieu = set(tach.id) - set(vi_tri)
    if thieu:
        raise SystemExit(f"{len(thieu)} tin chưa có đặc trưng – chạy lại career_map.skills.features với cùng tach_tap.csv.")

    A = doc_A_ngoai(x.A_csv) if x.A_csv else du_doan_A(tach, codes)
    A_duong = set(zip(A.id, A.ma))
    tap = dict(tuple(tach.groupby("tap")))
    hoc980 = tap.get("hoc", tach.iloc[:0])
    hoc_lon = pd.concat([hoc980, tap.get("b2", tach.iloc[:0])])
    hc, kt = tap.get("hieu_chinh", tach.iloc[:0]), tap.get("kiem_thu", tach.iloc[:0])
    can_C = (not x.chi) or any(c.startswith("C-") for c in x.chi)
    for ten, b in [("hoc", hoc980), ("hieu_chinh", hc), ("kiem_thu", kt)]:
        if (ten == "hoc" and not can_C) or (ten == "kiem_thu" and not x.mo_kiem_thu):
            continue
        thieu_nhan = set(b.id) - co_nhan_nguoi
        if thieu_nhan:
            thong_bao = f"{len(thieu_nhan)}/{len(b)} tin {ten} chưa có nhãn người đã xác nhận."
            if not x.cho_phep_thieu_nhan:
                raise SystemExit(thong_bao + " Dừng để không khóa ngưỡng hay chấm điểm trên nhãn thiếu "
                                 "(chỉ dùng --cho_phep_thieu_nhan khi chạy thử).")
            print("Cảnh báo (chạy thử):", thong_bao, "Các tin này bị coi là không có kỹ năng nào.")
    dau_vao = dict(tach=bam_file(x.tach), nhan_hoc_hc=bam_nhan(nhan, set(hoc980.id) | set(hc.id)),
                   tu_dien=bam_file(skills_dictionary.__file__), A=bam_file(x.A_csv) if x.A_csv else "tu_dien",
                   can_bang=bool(x.can_bang))

    nhom_tin = {}
    if x.nhom_tin:
        g = pd.read_csv(x.nhom_tin, dtype=str)
        nhom_tin = {n: set(d.id) for n, d in g.groupby("nhom")}
    os.makedirs(x.ra, exist_ok=True)
    duong_khoa = os.path.join(x.ra, "khoa.json")
    if x.mo_kiem_thu:
        with open(duong_khoa, encoding="utf-8") as f:
            khoa = json.load(f)
        doi = [k for k, v in dau_vao.items() if khoa["dau_vao"].get(k) != v]
        if doi:
            raise SystemExit(f"Đầu vào đã đổi sau khi khóa ({', '.join(doi)}) – không mở kiểm thử. "
                             "Chạy lại bước hiệu chỉnh với đầu vào mới, rồi mới mở kiểm thử.")
        if khoa.get("commit") not in ("?", commit_hien_tai()):
            print(f"Cảnh báo: mã đã đổi từ commit {khoa.get('commit')} lúc khóa sang {commit_hien_tai()}. Ghi rõ trong báo cáo.")
    tong_ket, theo_kn, nguong_ghi, du_doan = [], [], [], []
    ky_nang = sorted({k for j in tach.job.unique() for k in codes[j]})

    for ten, nguon, quy_mo, tt in CAU_HINH:
        if x.chi and ten not in x.chi:
            continue
        t0 = time.time()
        mo_hinh, nguong = {}, {}
        if ten != "A":
            hoc = hoc980 if quy_mo == "980" else hoc_lon
            duong = A_duong if nguon == "A" else nguoi_duong
            for k in ky_nang:
                h = hoc[hoc.job.map(lambda j: k in codes[j])]
                if len(h) == 0:
                    mo_hinh[k] = ("hang", 0); continue
                y = nhan_ma_tran([(i, k) for i in h.id], duong)
                if y.min() == y.max():                       # thiếu một lớp → dự đoán hằng
                    mo_hinh[k] = ("hang", int(y[0])); continue
                m = tao_mo_hinh(tt, x.can_bang).fit(X[[vi_tri[i] for i in h.id]], y)
                mo_hinh[k] = ("mo_hinh", m)
        giay_hoc = time.time() - t0

        # Hiệu chỉnh ngưỡng (hoặc đọc ngưỡng đã khóa)
        if ten != "A":
            if x.mo_kiem_thu:
                nguong = {k: v for k, v in khoa["nguong"][ten].items()}
            else:
                for k in ky_nang:
                    loai, m = mo_hinh[k]
                    h = hc[hc.job.map(lambda j: k in codes[j])]
                    if loai == "hang" or len(h) == 0:
                        nguong[k] = [NGUONG_MAC_DINH[tt], "hang" if loai == "hang" else "mac_dinh"]; continue
                    s = diem(m, X[[vi_tri[i] for i in h.id]], tt)
                    y = nhan_ma_tran([(i, k) for i in h.id], nguoi_duong)
                    nguong[k] = list(chon_nguong(s, y, tt))
                nguong_ghi.append((ten, nguong))

        def du_doan_tap(b, ten_tap):
            t1 = time.time()
            cap = [(r.id, k) for r in b.itertuples() for k in codes[r.job]]
            if ten == "A":
                p = nhan_ma_tran(cap, A_duong); s = p.astype(float)
            else:
                p = np.zeros(len(cap), dtype=np.int8); s = np.zeros(len(cap))
                df = pd.DataFrame(cap, columns=["id", "ma"]); df["n"] = range(len(cap))
                for k, g in df.groupby("ma"):
                    loai, m = mo_hinh[k]
                    if loai == "hang":
                        p[g.n.values] = m; s[g.n.values] = m; continue
                    sc = diem(m, X[[vi_tri[i] for i in g.id]], tt)
                    s[g.n.values] = sc; p[g.n.values] = (sc >= nguong[k][0]).astype(np.int8)
            y = nhan_ma_tran(cap, nguoi_duong)
            giay = time.time() - t1
            tong, kn = danh_gia(p, y, [c[1] for c in cap])
            tong.update(cau_hinh=ten, tap=ten_tap, so_tin=len(b), giay_du_doan=round(giay, 2),
                        tin_moi_giay=round(len(b) / giay, 1) if giay else None, giay_hoc=round(giay_hoc, 2),
                        bo_nho_dinh_MB=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 0))
            kn.insert(0, "tap", ten_tap); kn.insert(0, "cau_hinh", ten)
            return tong, kn, pd.DataFrame(dict(cau_hinh=ten, tap=ten_tap, id=[c[0] for c in cap],
                                               ma=[c[1] for c in cap], diem=s, du_doan=p, nhan_nguoi=y))

        cac_tap = [("hieu_chinh", hc)]
        if x.mo_kiem_thu:
            nam = kt.nam.astype(str)
            cac_tap += [("kiem_thu", kt), ("kiem_thu_2022_2025", kt[nam <= "2025"]), ("kiem_thu_2026", kt[nam == "2026"])]
            for ten_nhom, ids_nhom in nhom_tin.items():          # ví dụ tin có / không có AI gợi ý
                cac_tap.append((f"kiem_thu_{ten_nhom}", kt[kt.id.isin(ids_nhom)]))
        for ten_tap, b in cac_tap:
            if len(b) == 0:
                continue
            tong, kn, dd = du_doan_tap(b, ten_tap)
            tong_ket.append(tong); theo_kn.append(kn)
            if ten_tap in ("hieu_chinh", "kiem_thu"):
                du_doan.append(dd)
        print(f"{ten:7s} học {giay_hoc:6.1f}s ·", " · ".join(
            f"{t['tap']}: micro-F1 {t['micro_F1']:.3f}, macro-F1 {t['macro_F1']:.3f}" for t in tong_ket if t["cau_hinh"] == ten))

    tk = pd.DataFrame(tong_ket)
    cot = ["cau_hinh", "tap", "so_tin", "so_quyet_dinh", "TP", "FP", "FN", "micro_P", "micro_R", "micro_F1", "macro_F1",
           "so_ky_nang_co_duong", "so_ky_nang_duoi_5_duong", "giay_hoc", "giay_du_doan", "tin_moi_giay", "bo_nho_dinh_MB"]
    hau_to = "_kiem_thu" if x.mo_kiem_thu else "_hieu_chinh"
    tk[cot].to_csv(os.path.join(x.ra, f"tong_ket{hau_to}.csv"), index=False, encoding="utf-8-sig")
    kn = pd.concat(theo_kn, ignore_index=True)
    kn["ten"] = kn.ma.map(lambda m: skills[m]["name"])
    kn.to_csv(os.path.join(x.ra, f"theo_ky_nang{hau_to}.csv"), index=False, encoding="utf-8-sig")
    pd.concat(du_doan, ignore_index=True).to_csv(os.path.join(x.ra, f"du_doan{hau_to}.csv"), index=False, encoding="utf-8-sig")
    if not x.mo_kiem_thu:
        khoa = dict(phien_ban=PHIEN_BAN, khoa_luc=time.strftime("%Y-%m-%d %H:%M:%S"), commit=commit_hien_tai(),
                    dau_vao=dau_vao,
                    nguong={t: n for t, n in nguong_ghi}, so_luot_thu=SO_LUOT_THU, nguong_mac_dinh=NGUONG_MAC_DINH)
        with open(duong_khoa, "w", encoding="utf-8") as f:
            json.dump(khoa, f, ensure_ascii=False, indent=1)
        print("Đã khóa ngưỡng →", duong_khoa, "· Chưa mở tập kiểm thử.")
    else:
        dd = pd.concat(du_doan, ignore_index=True)
        bat_dong_A(dd, tach, x.ra)
        ci = bootstrap_f1(dd[dd.tap == "kiem_thu"], so_lan=x.bootstrap, hat_giong=HAT_GIONG)
        ci.to_csv(os.path.join(x.ra, "khoang_tin_cay_kiem_thu.csv"), index=False, encoding="utf-8-sig")
        print(ci.round(3).to_string(index=False))
    return tk


def bat_dong_A(dd, tach, ra):
    """Trường hợp A và mô hình khác nhau trên tập kiểm thử → để phân tích lỗi (3.2)."""
    kt = dd[dd.tap == "kiem_thu"]
    a = kt[kt.cau_hinh == "A"].set_index(["id", "ma"]).du_doan
    dong = []
    for ch, g in kt[kt.cau_hinh != "A"].groupby("cau_hinh"):
        g = g.set_index(["id", "ma"])
        khac = g[g.du_doan != a.reindex(g.index).values]
        for (i, m), r in khac.iterrows():
            loai = ("mô hình bắt được chỗ A bỏ sót" if r.du_doan == 1 and r.nhan_nguoi == 1 else
                    "mô hình sửa lỗi gắn nhầm của A" if r.du_doan == 0 and r.nhan_nguoi == 0 else
                    "lỗi mới của mô hình")
            dong.append((ch, i, m, int(a[(i, m)]), int(r.du_doan), int(r.nhan_nguoi), loai))
    pd.DataFrame(dong, columns=["cau_hinh", "id", "ma", "A", "mo_hinh", "nguoi", "loai"]).merge(
        tach[["id", "job", "nam"]], on="id").to_csv(os.path.join(ra, "bat_dong_A_mo_hinh.csv"), index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tach", required=True); ap.add_argument("--nhan", required=True)
    ap.add_argument("--dac_trung", required=True); ap.add_argument("--A_csv")
    ap.add_argument("--ra", default="kq"); ap.add_argument("--mo_kiem_thu", action="store_true")
    ap.add_argument("--chi", nargs="*", help="chỉ chạy một số cấu hình, ví dụ --chi A C-LR")
    ap.add_argument("--can_bang", action="store_true", help="class_weight='balanced' cho LR và SVM (ghi riêng thư mục --ra)")
    ap.add_argument("--nhom_tin", help="CSV id,nhom để báo riêng trên kiểm thử, ví dụ nhom=co_goi_y_AI / khong_goi_y_AI")
    ap.add_argument("--bootstrap", type=int, default=1000, help="số lần lấy mẫu lại theo tin cho khoảng tin cậy")
    ap.add_argument("--cho_phep_thieu_nhan", action="store_true", help="chỉ dùng khi chạy thử: không dừng khi thiếu nhãn")
    np.random.seed(HAT_GIONG)
    chay(ap.parse_args())
