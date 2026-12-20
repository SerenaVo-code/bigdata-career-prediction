# Pipelines

Mỗi script đọc và ghi trong `data/processed/` (đổi bằng `BD_OUT`), dùng Spark `local[3]`, 1,5 GB RAM, đủ cho máy 4 nhân và 4 GB RAM. Chạy từ thư mục gốc của repo sau `make setup`.

| # | Lệnh | Đầu vào → đầu ra |
|---|---|---|
| 1 | `pipelines/run.sh pipelines/01_cleaning/normalize.py <năm>` (2022 … 2026) | `raw/TiniX` → `tmp_b1a/year=…` (NFC, khóa SHA-256) |
| 2 | `pipelines/run.sh pipelines/01_cleaning/deduplicate.py` | → `silver/tinix` (552.391 tin) |
| 3 | `pipelines/run.sh pipelines/01_cleaning/coverage.py` | Bảng độ phủ năm × ngành × cấp bậc; làm sạch VietJobs |
| 4 | `pipelines/run.sh pipelines/01_cleaning/near_duplicates_lsh.py` | Thử MinHash LSH trên một lát (Kế toán 2025), tuỳ chọn |
| 5 | `pipelines/run.sh pipelines/02_occupation/job_titles.py` | Chuẩn hóa chức danh, gộp cùng công ty + nội dung → `silver/tinix_v2` (467.386 tin) |
| 6 | `pipelines/run.sh pipelines/02_occupation/kmeans_titles.py` | K-Means chức danh (mốc so sánh, silhouette 0,051) |
| 7 | `pipelines/run.sh pipelines/02_occupation/occupation_groups.py` | Luật ISCO-08 → 31 nhóm, 89,7% tin được gán |
| 8 | `pipelines/run.sh pipelines/02_occupation/assign_occupation.py` | Gán nghề từng tin → `silver/tinix_nghe7` (110.696 tin, 7 nghề) |
| 9 | `pipelines/run.sh pipelines/03_skills/rule_a_extract.py <năm>` rồi `… tong_hop` | Quy tắc A → `gold/ky_nang_A` |
| 10 | `pipelines/run.sh pipelines/03_skills/vietjobs_seeds.py` | Hạt giống mở rộng từ điển từ VietJobs, tuỳ chọn |
| 11 | `pipelines/run.sh pipelines/04_trends/skill_trends.py` | Tỷ lệ theo năm, Wilson CI, điều chỉnh độ dài, z-test |
| 12 | `pipelines/run.sh pipelines/05_web_data/export_web_data.py` và `export_skill_rates.py <csv> app/data` | Dữ liệu JSON cho `app/` |
| 13 | `T=175 pipelines/run.sh pipelines/06_incremental_load/incremental_load.py` | Kiểm tra nạp tăng dần lô 2025 (cần `tmp_b1a` của bước 1) |

**Phụ thuộc cần lưu ý:** bước 11–12 hiện đọc thêm `gold/ky_nang_B` và `gold/bang_chung_B` của cách B cấp câu trong `experiments/archive_sentence_level/`. Khi thí nghiệm DS200-2R chọn xong cấu hình, hai bước này sẽ đổi sang dự đoán của cấu hình được chọn.
