"""Cấu hình A ở cấp tin: dò từ điển + biểu thức chính quy trên toàn văn bản tin.

- Dùng career_map/resources/skills_dictionary.py (bản của nhóm). Nếu Dương có bản "A mới" (thêm luật ngữ cảnh),
  xuất dự đoán của bản đó ra CSV (id, ma) rồi truyền `--A_csv` cho experiments/ds200_2r/run_experiment.py – mọi bước sau giữ nguyên.
- Chỉ trả về mã áp dụng cho nghề của tin.
"""
import re

import pandas as pd

from career_map.resources import skills_dictionary as tdk
from career_map.common.text import chuan_hoa

_MAU = {k["ma"]: re.compile(k["mau"]) for k in tdk.K}


def du_doan_A(bang_tin, codes):
    """bang_tin: id, job, text → DataFrame (id, ma) các kỹ năng A bắt được."""
    ra = []
    for r in bang_tin.itertuples():
        s = chuan_hoa(r.text)
        for ma in codes[r.job]:
            if ma in _MAU and _MAU[ma].search(s):
                ra.append((r.id, ma))
    return pd.DataFrame(ra, columns=["id", "ma"])


def doc_A_ngoai(duong_dan):
    d = pd.read_csv(duong_dan, dtype=str)
    if not {"id", "ma"} <= set(d.columns):
        raise ValueError("File A ngoài cần cột id, ma.")
    return d[["id", "ma"]].drop_duplicates()
