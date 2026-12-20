# DS200-2R – so sánh 7 cấu hình nhận diện kỹ năng

Làm mục 2.3–2.4 và 3.2–3.3 của [đề cương](https://docs.google.com/document/d/1fHmuaRsewoRXGjkJB2Apv0kHKSVvX406rX6JSf2Ny2w/edit) (Lê Tâm Dương, 19/12/2026). Chọn mẫu, công cụ gán nhãn HTML và M3 nằm ngoài repo này.

| Cấu hình | Nguồn nhãn | Tập học | Thuật toán |
|---|---|---|---|
| A | – (quy tắc) | – | Từ điển + regex |
| B1-LR / B1-SVM | Quy tắc A | 980 tin | Logistic Regression / Linear SVM |
| B2-LR / B2-SVM | Quy tắc A | 76.185 tin | Logistic Regression / Linear SVM |
| C-LR / C-SVM | Người đọc xác nhận | 980 tin | Logistic Regression / Linear SVM |

## Chạy

```bash
# 0. Đồng thuận 28 tin đợt 1 (sau khi cả hai người đã chốt)
python -m career_map.labeling.annotations dong_thuan DS200_Thanh_Tuyen_28_*.json DS200_Tam_Duong_28_*.json \
       --tin data/interim/tach_tap.csv --ra data/processed/agreement_28

# 1. Gộp nhãn đã thống nhất (980 học + 140 hiệu chỉnh + 280 kiểm thử)
python -m career_map.labeling.annotations bang thong_nhat_*.json --chi_xac_nhan --ra data/interim/nhan_tin.csv

# 2–4. Đặc trưng → hiệu chỉnh và khóa ngưỡng → mở kiểm thử một lần
make features && make calibrate && make evaluate
```

### Tùy chọn

| Cờ | Tác dụng |
|---|---|
| `--can_bang` | `class_weight='balanced'` cho LR và SVM; chạy vào thư mục `--ra` riêng để so với bản thường |
| `--nhom_tin nhom.csv` | Báo riêng kết quả kiểm thử theo nhóm tin, ví dụ `co_goi_y_AI` / `khong_goi_y_AI` |
| `--bootstrap 1000` | Số lần lấy mẫu lại theo tin cho khoảng tin cậy 95% của micro/macro-F1 và chênh lệch so với A |
| `--cho_phep_thieu_nhan` | Chỉ dùng khi chạy thử. Mặc định thiếu nhãn hiệu chỉnh/kiểm thử thì **dừng** |

**Khóa kiểm thử** ghi mã băm của `tach_tap.csv`, phần nhãn học + hiệu chỉnh, từ điển kỹ năng, file A ngoài (nếu có), cờ `--can_bang` và commit mã. Khi mở kiểm thử, đầu vào nào đổi thì dừng; commit đổi thì cảnh báo.

## Đầu ra (`data/processed/ds200_2r/`)

- `tong_ket_*.csv`: TP, FP, FN, micro P/R/F1, macro-F1, số kỹ năng có mẫu dương và dưới 5 mẫu dương, thời gian học và dự đoán, tin/giây, bộ nhớ đỉnh. Kiểm thử báo riêng 2022–2025 và 2026.
- `theo_ky_nang_*.csv`: P/R/F1 và số mẫu dương từng kỹ năng.
- `khoa.json`: ngưỡng từng kỹ năng, mã băm `tach_tap.csv`, thời điểm khóa. Bước mở kiểm thử từ chối chạy nếu `tach_tap.csv` đã đổi.
- `khoang_tin_cay_kiem_thu.csv`: khoảng tin cậy bootstrap 95% (lấy mẫu lại theo tin, ghép cặp giữa các cấu hình).
- `bat_dong_A_mo_hinh.csv`: chỗ A và mô hình khác nhau, phân loại "mô hình bắt được chỗ A bỏ sót", "sửa lỗi gắn nhầm của A", "lỗi mới".

## Quy ước

- Nhãn dương = mức 1 hoặc 2. Mức 3 không dùng cho huấn luyện, ngưỡng, F1 hay tỷ lệ.
- Chỉ xét cặp (tin, kỹ năng) áp dụng cho nghề của tin (`src/career_map/resources/skill_scope.json`): 28 tin đợt 1 cho đúng 1.264 cặp như đề cương.
- Kỹ năng mà tập học chỉ có một lớp → dự đoán hằng, vẫn tính lỗi trên tập chấm.
- Ngưỡng: tối đa F1 trên tập hiệu chỉnh, 41 lượt thử cho mọi kỹ năng; thiếu mẫu dương thì dùng 0,5 (LR) hoặc 0 (SVM).
- Văn bản cắt 4.000 ký tự. Hạt giống 20261219.

## Đã chạy

- 20/12/2026: chạy thử hết các bước trên 700 tin thật với nhãn giả lập (chỉ để kiểm tra mã).
- 20/12/2026: với `tach_tap.csv` thật (76.605 tin): đặc trưng mất 508 giây trên 2 nhân (2^18 chiều hashing + 100 chiều Word2Vec, từ vựng 18.261); quy tắc A mất 40 giây, cho 525.720 nhãn, trung bình 6,86 kỹ năng mỗi tin. Chưa có nhãn người nên chưa có F1.
