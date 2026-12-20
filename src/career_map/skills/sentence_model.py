"""Các hàm dùng chung của phương pháp B (tách câu → vector Word2Vec → hồi quy logistic theo từng kỹ năng).
Được dùng bởi experiments/archive_sentence_level: split_sentences.py, train_classifier.py, evaluate.py."""
import numpy as np, pandas as pd
from pyspark.sql import functions as F
from pyspark.sql.functions import pandas_udf
from pyspark.ml.feature import NGram
from pyspark.ml.functions import vector_to_array
from career_map.resources.skills_dictionary import K, ALL, NGHE_CHON

TACH = r"(?<=[.;!?])\s+|\s+[-–•+*]\s+|\s*•\s*|\n+"

def tach_cau(d, cot="van_ban"):
    """d có id, ma_nghe, (nhom_cap), cot → mỗi dòng 1 câu, kèm am_tiet và tu (âm tiết + cặp âm tiết)."""
    giu = [c for c in ["id", "ma_nghe", "nhom_cap"] if c in d.columns]
    c = (d.select(*giu, F.posexplode(F.split(cot, TACH)).alias("stt_cau", "cau"))
           .withColumn("cau", F.trim("cau")).filter(F.length("cau").between(15, 500)))
    c = c.withColumn("am_tiet", F.expr(r"filter(split(regexp_replace(cau, '[^\\p{L}\\p{N}#+]+', ' '), ' '), x -> x != '')"))
    c = NGram(n=2, inputCol="am_tiet", outputCol="cap").transform(c)
    return c.withColumn("tu", F.concat("am_tiet", F.transform("cap", lambda x: F.regexp_replace(x, " ", "_")))).drop("cap")

def nhan_A(c, cot="cau"):
    def co(k):
        r = F.col(cot).rlike("(?U)" + k["mau"])
        return r if k["ap_dung"] == ALL else (F.col("ma_nghe").isin(k["ap_dung"]) & r)
    return c.withColumn("nhan_A", F.array_compact(F.array(*[F.when(co(k), F.lit(k["ma"])) for k in K])))

def ma_tran_ap_dung(ds_ky_nang):
    """APPLY[nghề, kỹ năng] = 1 nếu kỹ năng áp dụng cho nghề."""
    kd = {k["ma"]: k for k in K}
    return np.array([[1.0 if (kd[m]["ap_dung"] == ALL or ng in kd[m]["ap_dung"]) else 0.0 for m in ds_ky_nang] for ng in NGHE_CHON])

N_HASH = 2 ** 15
def dac_trung(tu, vec, mu, sd):
    """Đặc trưng của câu = [vector nghĩa Word2Vec (chuẩn hóa) | túi từ băm (âm tiết + cặp âm tiết, chuẩn L2)].
    Phần Word2Vec giúp nhận ra cách diễn đạt khác từ điển; phần túi từ giữ thông tin từ khóa + ngữ cảnh xung quanh."""
    from sklearn.feature_extraction.text import HashingVectorizer
    from scipy import sparse
    hv = HashingVectorizer(analyzer=lambda x: x, n_features=N_HASH, alternate_sign=False, norm="l2")
    H = hv.transform([list(t) for t in tu])
    V = (np.stack(list(vec)).astype(np.float32) - mu) / sd / 10.0          # /10 để hai phần có độ lớn tương đương
    return sparse.hstack([sparse.csr_matrix(V), H]).tocsr()

def udf_du_doan(P, nguong=0.5):
    """P: dict tham số (mu, sd, W, b, ky_nang, t). Trả về UDF: (vec_arr, tu, ma_nghe) → mảng {ma, p} với p ≥ ngưỡng của kỹ năng."""
    mu, sd, W, b, SK = P["mu"], P["sd"], P["W"], P["b"], list(P["ky_nang"])
    TH = P["t"] if "t" in P else np.full(len(SK), nguong, dtype=np.float32)   # ngưỡng riêng từng kỹ năng
    AP = ma_tran_ap_dung(SK); idx = {n: i for i, n in enumerate(NGHE_CHON)}
    @pandas_udf("array<struct<ma:string,p:float>>")
    def f(v: pd.Series, tu: pd.Series, ng: pd.Series) -> pd.Series:
        X = dac_trung(tu.values, v.values, mu, sd)
        Z = np.asarray(X @ W.T) + b
        Pm = 1.0 / (1.0 + np.exp(-Z)) * AP[ng.map(idx).values]
        out = []
        for row in Pm:
            j = np.where((row >= TH) & (row > 0))[0]
            out.append([{"ma": SK[t], "p": float(row[t])} for t in j])
        return pd.Series(out)
    return f

def them_vec(c, m):
    """m: Word2VecModel (đầu vào 'tu', đầu ra 'vec') → thêm cột vec_arr (mảng float, trung bình vector từ)."""
    return m.transform(c).withColumn("vec_arr", vector_to_array("vec", "float32")).drop("vec")

def doc_tham_so(duong_dan):
    z = np.load(duong_dan, allow_pickle=True)
    return {k: z[k] for k in z.files}
