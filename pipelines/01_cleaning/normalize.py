"""Bước 1a – Chuẩn hóa văn bản và tạo khóa khử trùng cho MỘT năm (chạy lần lượt 2022→2026)."""
import sys
from career_map.common.spark_env import *
from pyspark.sql import functions as F
from pyspark.sql.functions import pandas_udf
import pandas as pd, unicodedata, re
YEAR = int(sys.argv[1]); t0 = time.time(); s = spark(f"B1a_{YEAR}")
@pandas_udf("string")
def nfc(col: pd.Series) -> pd.Series:
    return col.map(lambda v: None if v is None else re.sub(r"\s+", " ", unicodedata.normalize("NFC", v)).strip())
df = s.read.parquet(RAW_TINIX).filter(F.col("year") == YEAR)
n_raw = df.count()
for c in ["job_title", "company_name", "job_description", "requirements", "job_industry", "job_position", "location", "experience_level", "education_level"]:
    df = df.withColumn(c, nfc(F.col(c)))
lv = F.lower(F.coalesce(F.col("job_position"), F.lit("")))
df = df.withColumn("cap_bac",
    F.when(lv.rlike("thực tập|sinh viên"), "Thực tập sinh").when(lv.rlike("cộng tác"), "Cộng tác viên")
     .when(lv.rlike("trưởng nhóm|giám sát"), "Trưởng nhóm / Giám sát").when(lv.rlike("trưởng phòng|quản lý"), "Trưởng phòng / Quản lý")
     .when(lv.rlike("giám đốc"), "Giám đốc").when(lv.rlike("chuyên gia"), "Chuyên gia")
     .when(lv.rlike("^nhân viên$"), "Nhân viên").otherwise("Chưa rõ"))
low = lambda c: F.lower(F.coalesce(F.col(c), F.lit("")))
noi_dung = F.concat_ws("|", low("job_title"), low("company_name"), low("job_description"), low("requirements"))
df = (df.withColumn("hop_le", (F.length(low("job_title")) > 0) & ((F.length(low("job_description")) + F.length(low("requirements"))) > 0))
        .withColumn("khoa_chinh_xac", F.sha2(noi_dung, 256))
        .withColumn("khoa_chuan_hoa", F.sha2(F.regexp_replace(noi_dung, r"[^\p{L}]", ""), 256)))
df.write.mode("overwrite").parquet(f"{OUT}/tmp_b1a/year={YEAR}")
print(YEAR, n_raw, round(time.time() - t0, 1))
