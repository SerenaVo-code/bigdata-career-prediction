# Tóm tắt thiết kế thực nghiệm DS200-2R

Bản đầy đủ: [Đề cương báo cáo và thiết kế thực nghiệm](https://docs.google.com/document/d/1fHmuaRsewoRXGjkJB2Apv0kHKSVvX406rX6JSf2Ny2w/edit) (Lê Tâm Dương, cập nhật 19/12/2026).

1. **Mẫu gán nhãn:** 1.400 tin thuộc 1.400 cụm khác nhau, chọn theo nghề và năm: 980 học (700 Tuyền, 280 Dương), 140 hiệu chỉnh, 280 kiểm thử (224 tin 2022–2025 và 56 tin 2026).
2. **Nhãn 3 mức:** 1 – nêu rõ; 2 – thể hiện qua nhiệm vụ, kèm câu dẫn nguyên văn; 3 – gợi ý riêng cho học sinh. Chỉ mức 1–2 là nhãn dương.
3. **Đồng thuận:** hai người chấm độc lập 28 tin (1.264 cặp tin × kỹ năng), báo tỷ lệ trùng và Cohen's κ; Dương chấm lại 49 tin kiểm thử đã ẩn nhãn để đo độ nhất quán.
4. **7 cấu hình:** A; B1, B2, C × Logistic Regression / Linear SVM; cùng biểu diễn Word2Vec + HashingVectorizer.
5. **Quy trình chấm:** chọn mô hình và ngưỡng trên 140 tin, khóa, rồi mới mở 280 tin kiểm thử một lần. Không dùng nhãn kiểm thử để sửa quy tắc hay chọn ngưỡng.
6. **Độ đo:** Precision, Recall, micro-F1, macro-F1, phân tích lỗi; hiệu năng PySpark 1/2/4 nhân × 3 lượt; quy mô 10/50/100% dữ liệu.
7. **Sản phẩm:** website hai lớp: "Nhà tuyển dụng đề cập" (câu gốc, năm, tỷ lệ) tách khỏi "Em có thể chuẩn bị" (nguồn, việc để thử); thử với 5–10 học sinh lớp 11–12.
