# Thẻ dữ liệu

| Mục | Nội dung |
|---|---|
| Nguồn chính | TiniX AI – `tinixai/vietnamese-job-descriptions` (Hugging Face), 606.878 tin, 2022–2026 |
| Nguồn đối chiếu | VietJobs – `dinhieufam/VietJobs` (VinUniversity, bài báo LREC 2026), 48.092 tin, không có năm |
| Tài liệu bối cảnh | Cục Thống kê – Điều tra lao động việc làm 2024; ILO – AI tạo sinh và nghề nghiệp tại Việt Nam; WEF – Future of Jobs 2025 |
| Giấy phép TiniX | **Chưa xác minh** trên trang bộ dữ liệu (các bộ khác của TiniX AI dùng CC BY-NC 4.0). Chỉ dùng cho học tập |
| Bài báo LREC 2026 | Thuộc VietJobs, **không phải** TiniX |

## Xử lý

606.878 tin → 552.391 sau làm sạch → 467.386 sau gộp cùng công ty + cùng nội dung → 110.696 tin thuộc 7 nghề (CNTT, Phân tích dữ liệu, Thiết kế, Marketing, Kế toán, Xây dựng, Kỹ sư điện). 98.602 tin 2022–2025 dùng cho xu hướng; 12.094 tin 2026 báo riêng vì chưa đủ năm.

## Giới hạn

- Tin đăng trực tuyến không đại diện cho toàn thị trường lao động: nghiêng về đô thị, văn phòng, doanh nghiệp tuyển qua mạng. Diễn đạt kết quả là "trong tin đăng".
- Một tin có thể được đăng lại nhiều lần; nhóm gộp trùng y hệt (SHA-256) và gộp theo cụm Jaccard khi chia tập.
- Nhãn kỹ năng dựa trên 104 mã do nhóm định nghĩa; kỹ năng ngoài danh mục được ghi chú, không tính.
- Một phần nhãn gán tay có AI soạn gợi ý trước rồi người duyệt lại; báo cáo ghi rõ ở phần giới hạn.
- `app/data/du_lieu_web.json` chứa câu trích ngắn từ tin thật để minh họa; không chứa thông tin liên hệ.
