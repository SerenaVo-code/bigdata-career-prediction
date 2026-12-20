"""Biểu diễn văn bản dùng chung cho 6 cấu hình học máy (đề cương 2.3).

- Word2Vec của Spark ML: học một lần trên văn bản của tập huấn luyện lớn (76.185 tin, KHÔNG dùng nhãn),
  vector tin = trung bình vector từ, chuẩn hóa z-score theo tham số của tập huấn luyện.
- HashingVectorizer (scikit-learn): từ và cụm 2 từ, 2^18 chiều, rồi TF-IDF với IDF học trên tập huấn luyện.
- Ghép hai phần thành ma trận thưa. Tham số đã cố định thì dùng y nguyên cho hiệu chỉnh và kiểm thử.

Cách dùng:
  python -m career_map.skills.features --tach tach_tap.csv --ra dac_trung.npz [--w2v spark|none] [--cores 4]
"""
import argparse
import os
import re
import time

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.feature_extraction.text import HashingVectorizer, TfidfTransformer
from sklearn.preprocessing import StandardScaler

from career_map.common.text import HAT_GIONG, chuan_hoa

TACH_TU = re.compile(r"[^\W_]+(?:[.+#][^\W_]*)?", re.UNICODE)   # giữ c++, c#, node.js
SO_CHIEU_HASH = 2 ** 18
SO_CHIEU_W2V = 100
TRONG_SO_W2V = 0.5   # cân hai khối đặc trưng (khối hashing đã chuẩn hóa L2)


def tach_tu(s):
    return TACH_TU.findall(s)


def w2v_spark(van_ban_hoc, van_ban_tat_ca, cores=4):
    from pyspark.sql import SparkSession
    from pyspark.ml.feature import Word2Vec
    spark = (SparkSession.builder.master(f"local[{cores}]").appName("b8_w2v")
             .config("spark.driver.memory", os.environ.get("BD_DRIVER_MEM", "2g")).config("spark.ui.enabled", "false").getOrCreate())
    spark.sparkContext.setLogLevel("ERROR")
    df = spark.createDataFrame([(t,) for t in van_ban_hoc], ["tu"])
    mo_hinh = Word2Vec(vectorSize=SO_CHIEU_W2V, minCount=3, windowSize=5, maxIter=3, seed=HAT_GIONG,
                       inputCol="tu", outputCol="v", numPartitions=cores).fit(df)
    bang = {r["word"]: np.asarray(r["vector"].toArray(), dtype=np.float32) for r in mo_hinh.getVectors().collect()}
    spark.stop()
    ra = np.zeros((len(van_ban_tat_ca), SO_CHIEU_W2V), dtype=np.float32)
    for i, toks in enumerate(van_ban_tat_ca):
        v = [bang[t] for t in toks if t in bang]
        if v:
            ra[i] = np.mean(v, axis=0)
    return ra, len(bang)


def xay_dung(tach, w2v="spark", cores=2):
    t0 = time.time()
    tach = tach.drop_duplicates("id").reset_index(drop=True)
    van_ban = [chuan_hoa(s) for s in tach.text]
    tokens = [tach_tu(s) for s in van_ban]
    la_hoc = tach.tap.isin(["hoc", "b2"]).values          # phần dùng để học biểu diễn (không dùng nhãn)
    hv = HashingVectorizer(analyzer=lambda s: (lambda w: w + [a + " " + b for a, b in zip(w, w[1:])])(tach_tu(s)),
                           n_features=SO_CHIEU_HASH, alternate_sign=False, norm=None)
    H = hv.transform(van_ban)
    tf = TfidfTransformer(sublinear_tf=True).fit(H[la_hoc])
    H = tf.transform(H)
    khoi = [H]
    thong_tin = dict(so_tin=len(tach), so_tin_hoc_bieu_dien=int(la_hoc.sum()), hash=SO_CHIEU_HASH)
    if w2v == "spark":
        W, tu_vung = w2v_spark([tokens[i] for i in np.where(la_hoc)[0]], tokens, cores)
        sc = StandardScaler().fit(W[la_hoc])
        khoi.append(sparse.csr_matrix(sc.transform(W) * (TRONG_SO_W2V / np.sqrt(SO_CHIEU_W2V))))
        thong_tin.update(w2v=SO_CHIEU_W2V, tu_vung_w2v=tu_vung)
    X = sparse.hstack(khoi).tocsr().astype(np.float32)
    thong_tin["giay"] = round(time.time() - t0, 1)
    return tach.id.astype(str).values, X, thong_tin


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tach", required=True); ap.add_argument("--ra", required=True)
    ap.add_argument("--w2v", default="spark", choices=["spark", "none"]); ap.add_argument("--cores", type=int, default=2)
    x = ap.parse_args()
    t = pd.read_csv(x.tach, dtype=str).fillna("")
    ids, X, tt = xay_dung(t, x.w2v, x.cores)
    sparse.save_npz(x.ra, X)
    np.save(x.ra.replace(".npz", "_id.npy"), ids)
    print(tt, X.shape)
