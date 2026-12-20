# Bản đồ kỹ năng nghề – Big Data Career Prediction

**Đề tài:** Xây dựng bản đồ kỹ năng nghề từ 606.878 tin tuyển dụng tiếng Việt bằng PySpark, quy tắc từ điển và học máy, nhằm gợi ý hướng nghề cho học sinh lớp 11–12 trong bối cảnh AI.

Câu hỏi nghiên cứu và giả thuyết: `docs/research_questions.md`.

**DS200 – Phân tích dữ liệu lớn · UIT · Nhóm 20** · GVHD: Hà Minh Tân
Thành viên: Võ Thị Thanh Tuyền, Lê Tâm Dương, Lê Thị Bảo Trân, Lê Minh Thông, Nguyễn Trọng Nhân

## Kiến trúc

```
TiniX (Hugging Face) ──► 01 làm sạch, gộp trùng ──► 02 gán nghề ISCO-08 ──► 03 kỹ năng (quy tắc A)
                                                                                  │
         experiments/ds200_2r: 7 cấu hình A · B1 · B2 · C × LR / Linear SVM ◄─────┤
                                                                                  ▼
                              app/ (Streamlit) ◄── 05 dữ liệu web ◄── 04 xu hướng 2022→2025
```

| Thư mục | Nội dung |
|---|---|
| `src/career_map/` | Thư viện dùng chung: Spark, chuẩn hóa văn bản, từ điển kỹ năng, luật nghề, đặc trưng, đọc nhãn, độ đo, thống kê |
| `pipelines/` | Các bước xử lý dữ liệu chạy theo thứ tự 01 → 06 (xem `pipelines/README.md`) |
| `experiments/ds200_2r/` | Thí nghiệm chính theo đề cương DS200-2R: so sánh 7 cấu hình trên 1.400 tin gán nhãn |
| `experiments/benchmark_cores/` | Đo hiệu năng PySpark 1/2/4 nhân, 3 lượt mỗi cấu hình |
| `experiments/archive_sentence_level/` | Cách B cũ ở cấp câu (thí điểm), giữ để đối chiếu |
| `app/` | Website Streamlit gợi ý hướng nghề |
| `tests/` | Kiểm thử: website, đọc nhãn và đồng thuận, độ đo, thống kê |
| `data/` | Trống trên Git. Hướng dẫn tải dữ liệu ở `data/README.md` |
| `docs/` | Thẻ dữ liệu, tóm tắt thiết kế thực nghiệm, kết quả, bản đồ Drive ↔ repo |

## Bắt đầu nhanh

```bash
make setup          # cài thư viện + cài gói career_map (pip install -e .)
make test           # chạy toàn bộ kiểm thử
make app            # mở website tại http://localhost:8501
```

Chạy pipeline dữ liệu (cần Java 11+ cho PySpark và dữ liệu gốc trong `data/raw/`):

```bash
pipelines/run.sh pipelines/01_cleaning/normalize.py 2022      # lặp cho 2022 … 2026
pipelines/run.sh pipelines/01_cleaning/deduplicate.py
...                                                            # thứ tự đầy đủ: pipelines/README.md
```

Thí nghiệm 7 cấu hình (cần file chia tập và nhãn đã thống nhất, xem `experiments/ds200_2r/README.md`):

```bash
make features       # Word2Vec + HashingVectorizer cho 76.605 tin
make calibrate      # chọn ngưỡng trên 140 tin hiệu chỉnh và khóa lại
make evaluate       # mở 280 tin kiểm thử một lần
```

## Tài liệu

- [Đề cương báo cáo và thiết kế thực nghiệm (Drive)](https://docs.google.com/document/d/1fHmuaRsewoRXGjkJB2Apv0kHKSVvX406rX6JSf2Ny2w/edit)
- [Thư mục đồ án (Drive)](https://drive.google.com/drive/folders/1A316dyytsn7XRQDJBbuPnnRWc9yTWcin)
- `docs/research_questions.md` · `docs/data_card.md` · `docs/experiment_design.md` · `docs/results.md` · `docs/project_map.md`

## Dữ liệu và giấy phép

Dữ liệu không nằm trong repo. TiniX (`tinixai/vietnamese-job-descriptions`) và VietJobs (`dinhieufam/VietJobs`) lấy từ Hugging Face; phiên bản và mã SHA-256 ghi ở `data/README.md`. Giấy phép của bộ TiniX chưa xác minh được trên trang bộ dữ liệu, nên repo để chế độ riêng tư và chỉ dùng cho mục đích học tập.
