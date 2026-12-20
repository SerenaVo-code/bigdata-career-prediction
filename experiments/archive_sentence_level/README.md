# Lưu trữ: cách B ở cấp câu (thí điểm trước DS200-2R)

Không còn là thí nghiệm chính. Giữ lại để đối chiếu trong báo cáo và vì `pipelines/04_trends` và `05_web_data` hiện vẫn đọc kết quả của nó.

| Script | Việc |
|---|---|
| `labeling_sample.py` | Lấy mẫu 224 tin + 42 tin chấm đôi (thiết kế cũ) |
| `split_sentences.py <năm>` | Tách 1,39 triệu câu, gắn nhãn yếu từ quy tắc A |
| `train_word2vec.py [tỷ lệ]` | Word2Vec 100 chiều trên câu |
| `train_classifier.py …` | 103 mô hình hồi quy logistic theo câu, ngưỡng riêng từng kỹ năng |
| `evaluate.py [thư mục nhãn]` | P/R/F1 của A và B trên nhãn tay cũ, κ giữa người chấm |

Kết quả thí điểm: A và B đồng thuận 95%, κ trung vị 0,91. Vì B học từ nhãn của A, con số này chỉ cho thấy hai cách nhất quán, không chứng minh độ đúng.
