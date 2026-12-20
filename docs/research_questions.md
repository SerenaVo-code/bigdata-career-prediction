# Câu hỏi nghiên cứu và giả thuyết

**Tên đề tài đề xuất (đủ 4 phần):** Xây dựng bản đồ kỹ năng nghề từ 606.878 tin tuyển dụng tiếng Việt bằng PySpark, quy tắc từ điển và học máy, nhằm gợi ý hướng nghề cho học sinh lớp 11–12 trong bối cảnh AI.

| # | Câu hỏi | Giả thuyết / tiêu chí trả lời | Bằng chứng trong repo |
|---|---|---|---|
| RQ1 | Nhận diện kỹ năng từ tin tuyển dụng tiếng Việt chính xác đến đâu? | Quy tắc A có Precision cao nhưng Recall thấp hơn ở kỹ năng thể hiện qua nhiệm vụ (mức 2). **H1:** cấu hình C vượt A về Recall ở nhãn mức 2, chênh lệch có khoảng tin cậy bootstrap không chứa 0 | `experiments/ds200_2r/` (tổng kết, khoảng tin cậy, bất đồng A–mô hình) |
| RQ2 | Học từ nhãn tự động (B1, B2) có thay được nhãn người (C) không? | **H2:** B2 (76.185 tin, nhãn A) không vượt A đáng kể vì học lại lỗi của A; C vượt B1 khi cùng 980 tin | `experiments/ds200_2r/` |
| RQ3 | Yêu cầu kỹ năng trong tin đăng 2022–2025 thay đổi thế nào, đặc biệt kỹ năng AI? | **H3:** tỷ lệ tin nhắc AI tăng ở nhóm Phân tích dữ liệu và CNTT, có ý nghĩa sau hiệu chỉnh Benjamini–Hochberg và kiểm định xu hướng 4 năm; Kế toán và Xây dựng thay đổi không đáng kể | `pipelines/04_trends/skill_trends.py` |
| RQ4 | PySpark co giãn thế nào trên một máy 4 nhân, và có xử lý được dữ liệu mới mà không chạy lại từ đầu? | Thời gian giảm khi tăng nhân, mức tăng tốc giảm dần do chi phí điều phối và phần chạy Python; nạp tăng dần cho kết quả trùng chạy toàn bộ | `experiments/benchmark_cores/`, `pipelines/06_incremental_load/` |
| RQ5 | Website có giúp học sinh nêu được hướng nghề, lý do và việc để thử rõ hơn không? | So câu trả lời trước – sau của 5–10 học sinh theo 3 tiêu chí trong đề cương; chỉ là thử nghiệm định tính, không kết luận thống kê | `app/`, phiếu JSON tải về |

## Ngoài phạm vi

- Dự báo nhu cầu nhân lực hay "dự đoán nghề" cho học sinh: website chỉ gợi ý hướng để tìm hiểu, không chọn thay.
- Nghề ngoài 7 nhóm (Y – Dược, Giáo dục, Luật…): chưa có dữ liệu, website báo rõ khi hồ sơ không khớp.
