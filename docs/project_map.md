# Bản đồ Drive ↔ repo

Drive chia theo thứ tự làm (Bước 1 → 8) để báo tiến độ; repo chia theo chức năng để đọc và chạy mã.

| Drive (06 – Mã nguồn và kết quả thực nghiệm) | Repo |
|---|---|
| Bước 1 – Làm sạch dữ liệu và độ phủ | `pipelines/01_cleaning/` |
| Bước 2 – Chuẩn hóa nghề và chọn nghề | `pipelines/02_occupation/` (job_titles, kmeans_titles, occupation_groups) |
| Bước 3 – Danh mục kỹ năng và phương pháp A | `pipelines/02_occupation/assign_occupation.py`, `pipelines/03_skills/`, `src/career_map/resources/` |
| Bước 4 – Phương pháp B và đánh giá | `experiments/archive_sentence_level/`, `src/career_map/skills/sentence_model.py` |
| Bước 5 – Xu hướng, hiệu năng và web thí điểm | `pipelines/04_trends/`, `pipelines/05_web_data/`, `experiments/benchmark_cores/benchmark_scaling.py` |
| Bước 6 – Kiểm tra kỹ thuật | `experiments/benchmark_cores/benchmark_repeat.py`, `pipelines/06_incremental_load/` |
| Bước 7 – Website Streamlit | `app/`, `tests/app/` |
| Bước 8 – Thực nghiệm DS200-2R | `experiments/ds200_2r/`, `src/career_map/{skills,labeling,evaluation}/` |

| Tên cũ | Tên mới |
|---|---|
| `common.py` | `src/career_map/common/spark_env.py` |
| `tu_dien_ky_nang.py` | `src/career_map/resources/skills_dictionary.py` |
| `nghe_luat.py` | `src/career_map/resources/occupation_rules.py` |
| `phuong_phap_B.py` | `src/career_map/skills/sentence_model.py` |
| `chung.py`, `ma_ap_dung.json` | `src/career_map/common/text.py`, `src/career_map/resources/skill_scope.json` |
| `quy_tac_A.py`, `dac_trung.py`, `doc_nhan.py` | `src/career_map/skills/rule_a.py`, `skills/features.py`, `labeling/annotations.py` |
| `thuc_nghiem.py` | `experiments/ds200_2r/run_experiment.py` (độ đo tách sang `evaluation/metrics.py`) |
| `b15` hàm `wilson` | `src/career_map/trends/stats.py` |
| App: `quy_tac.py`, `du_lieu/` | `app/rules.py`, `app/data/` |
