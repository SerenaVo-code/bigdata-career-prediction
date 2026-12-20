# Kết quả đã có

## Thí điểm (cách cũ, trước DS200-2R)

| Hạng mục | Kết quả |
|---|---|
| Gán nghề | K-Means chức danh: silhouette 0,051 → chuyển sang luật ISCO-08, gán 89,7% (419.255 tin), 31 nhóm. 89,7% là **độ phủ**, chưa phải độ đúng; còn chờ chấm 105 mẫu |
| Đồng thuận A–B cấp câu | 95%, κ trung vị 0,91 (B học từ nhãn A, nên chỉ là độ nhất quán) |
| Xu hướng 2022→2025 | 316 cặp nghề × kỹ năng: 177 tăng vững, 22 giảm vững **theo cách cũ** (z-test 2022 so với 2025 không hiệu chỉnh nhiều lần, dùng B làm chứng thực dù B học từ A). Cần chạy lại với cách mới (BH-FDR + kiểm định xu hướng 4 năm) |
| Kỹ năng AI | 0,09% tin (2022) → 2,11% (2025); năm 2025: Phân tích dữ liệu 24,5%, Kế toán và Xây dựng ≈ 0,1% |
| Hiệu năng 1/2/4 nhân | A (50% tin): 67,31 / 34,10 / 20,68 s (3,25×); B (100% tin): 34,92 / 21,26 / 19,30 s (1,81×). Hai phương pháp đo trên lượng tin khác nhau nên không so thời gian trực tiếp |
| Nạp tăng dần 2025 | Thêm 144.705 tin, trùng khớp với chạy toàn bộ (0 tin lệch); chạy lại lần 2 thêm 0; 2,3 s so với 13,3 s |
| Website | 12 kiểm thử tự động đều đạt |

## DS200-2R (đang làm)

| Hạng mục | Trạng thái |
|---|---|
| Đồng thuận 28 tin | Chờ hai người chốt và đối chiếu |
| Đặc trưng 76.605 tin | Xong: 508 s trên 2 nhân |
| Quy tắc A trên 76.605 tin | Xong: 40 s, 525.720 nhãn, 6,86 kỹ năng/tin |
| 7 cấu hình | Chờ đủ nhãn 1.400 tin |
