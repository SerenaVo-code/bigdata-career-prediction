# Đo hiệu năng PySpark

- `benchmark_repeat.py <A|B> <số nhân> <lượt>`: cùng một mẫu cố định, 1/2/4 nhân, 3 lượt mỗi cấu hình. `run_benchmark.sh` chạy đủ 18 lượt.
- `benchmark_scaling.py <A|B> <tỷ lệ dữ liệu> [số nhân]`: tăng quy mô 10/50/100% dữ liệu.

Kết quả 11/12/2026 (máy 4 nhân, 3,9 GB RAM, mỗi cấu hình 3 lượt):

| Phương pháp | 1 nhân | 2 nhân | 4 nhân | Tăng tốc 4 nhân |
|---|---:|---:|---:|---:|
| A (regex, 50% tin) | 67,31 s | 34,10 s | 20,68 s | 3,25× |
| B cấp câu (1,39 triệu câu) | 34,92 s | 21,26 s | 19,30 s | 1,81× |

B tăng tốc kém vì phần pandas UDF chạy Python (định luật Amdahl: khoảng 40% thời gian không song song được).
