import os, time, json
from pyspark.sql import SparkSession
_REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
# Mặc định đọc ghi trong thư mục data/ của repo; đặt BD_WORK, BD_RAW_TINIX, BD_RAW_VJ, BD_OUT để đổi (xem .env.example)
W = os.environ.get("BD_WORK", os.path.join(_REPO, "data"))
RAW_TINIX = os.environ.get("BD_RAW_TINIX", f"{W}/raw/TiniX_2022-2026.parquet")          # TiniX_2022-2026.parquet sau khi ghép 4 phần (SHA-256 4d5e11b5...)
RAW_VJ = os.environ.get("BD_RAW_VJ", f"{W}/raw/VietJobs.csv")
OUT = os.environ.get("BD_OUT", f"{W}/processed")
def spark(app):
    # Cấu hình cho máy 4 nhân / 4 GB RAM. Trên Colab có thể tăng driver.memory.
    return (SparkSession.builder.appName(app).master("local[3]")
            .config("spark.driver.memory", "1500m")
            .config("spark.sql.shuffle.partitions", "16")
            .config("spark.ui.enabled", "false").config("spark.ui.showConsoleProgress", "false")
            .config("spark.sql.execution.arrow.maxRecordsPerBatch", "2000")
            .config("spark.memory.fraction", "0.5")
            .getOrCreate())
def log(step, d):
    os.makedirs(OUT, exist_ok=True)
    p = f"{OUT}/nhat_ky.json"
    j = json.load(open(p)) if os.path.exists(p) else {}
    j[step] = d
    json.dump(j, open(p, "w"), ensure_ascii=False, indent=1)
