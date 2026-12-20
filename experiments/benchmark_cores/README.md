# Đo hiệu năng PySpark

- `benchmark_repeat.py <A|B> <số nhân> <lượt>`: cùng một mẫu cố định, 1/2/4 nhân, 3 lượt mỗi cấu hình. `run_benchmark.sh` chạy đủ 18 lượt.
- `benchmark_scaling.py <A|B> <tỷ lệ dữ liệu> [số nhân]`: tăng quy mô 10/50/100% dữ liệu.

Kết quả 11/12/2026 (máy 4 nhân, 3,9 GB RAM, mỗi cấu hình 3 lượt):

| Phương pháp | 1 nhân | 2 nhân | 4 nhân | Tăng tốc 4 nhân |
|---|---:|---:|---:|---:|
| A (regex, 50% tin) | 67,31 s | 34,10 s | 20,68 s | 3,25× |
| B cấp câu (1,39 triệu câu) | 34,92 s | 21,26 s | 19,30 s | 1,81× |

**Cách đọc:** A tăng tốc gần tuyến tính. B tăng tốc kém dần: 1,64× với 2 nhân nhưng chỉ 1,81× với 4 nhân. Không giải thích được bằng một phần nối tiếp cố định theo định luật Amdahl (phần nối tiếp suy ra từ số đo là khoảng 22% ở 2 nhân và 40% ở 4 nhân), nên nguyên nhân hợp lý hơn là chi phí tăng theo số nhân: chuyển dữ liệu giữa JVM và tiến trình Python trong pandas UDF, và tranh chấp bộ nhớ trên máy 3,9 GB.

**Giới hạn của phép đo:**
- A đo trên 50% tin, B trên 100% tin, nên chỉ so được mức tăng tốc của từng phương pháp, không so thời gian A với B.
- Chưa báo độ lệch chuẩn của 3 lượt và chưa có đường cơ sở không dùng Spark (ví dụ `multiprocessing` cho A).
- Kết quả tăng quy mô 10/50/100% (`benchmark_scaling.py`) chưa được tổng hợp.
