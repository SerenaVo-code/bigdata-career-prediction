# Bản đồ kỹ năng nghề – website gợi ý hướng nghề (Streamlit)

Nhóm 20 · Phân tích dữ liệu lớn · UIT. Website giúp học sinh lớp 11–12 đi từ việc mình thích đến vài hướng nghề có căn cứ, kèm số liệu từ 110.696 tin tuyển dụng thật (TiniX 2022–2025, xử lý bằng PySpark).

## Chạy thử

```bash
pip install -r requirements.txt
streamlit run app.py          # mở http://localhost:8501
python -m pytest -q ../tests/app    # 12 kiểm thử: bộ quy tắc + đi hết 6 bước giao diện
```

## Cấu trúc

| Tệp | Vai trò |
|---|---|
| `app.py` | Giao diện 6 bước, giữ hồ sơ trong `st.session_state` |
| `rules.py` | Bộ quy tắc: hỏi thêm khi nào, chấm điểm, lý do, dẫn chứng (Python thuần, kiểm thử được) |
| `data/cau_hoi.json` | Môn học + câu hỏi thêm, trải nghiệm, từ khóa lời kể, thế mạnh, điều kiện học tập |
| `data/nghe.json` | 7 nghề: mô tả, 5 nhiệm vụ (hoạt động chính/phụ, mã kỹ năng), 3 việc có thể thử |
| `data/ty_le_ky_nang.json` | % tin nhắc từng kỹ năng theo nghề và năm (từ Bước 5) |
| `data/du_lieu_web.json` | Câu trích từ tin thật và xu hướng AI (từ Bước 5, `pipelines/05_web_data/export_web_data.py`) |
| `../pipelines/05_web_data/export_skill_rates.py` | Tạo lại `ty_le_ky_nang.json` từ bảng PySpark |

## Luồng

1. **Em thích gì?** Môn học, trải nghiệm đã làm, tự kể.
2. **Hỏi thêm** chỉ khi em chọn môn mà chưa rõ em thích làm gì trong môn đó. Bỏ qua nếu trải nghiệm hoặc lời kể đã nói rõ.
3. **Thế mạnh** em tự nhận, cùng điều kiện học tập. Điều kiện chỉ được ghi lại, không dùng để loại nghề nào.
4. **Xác nhận hồ sơ.** Em đọc tóm tắt, bỏ hoặc thêm việc mình thích.
5. **Các hướng nghề.**
   - 3 hướng chính và các hướng khác.
   - Mỗi hướng có: lý do, nhiệm vụ gần em, kỹ năng 2022 → 2025, tỷ lệ tin nhắc AI, câu trích, việc có thể thử.
   - So sánh hai hướng.
6. **Ghi lại lựa chọn:** hướng muốn tìm hiểu, đặc điểm bản thân, dẫn chứng, việc sẽ thử. Tải phiếu JSON để nhóm đánh giá trước và sau.

## Quy tắc chấm điểm (xem đầu `rules.py`)

**Điểm hoạt động.** Mỗi nhiệm vụ của nghề khớp với hồ sơ thì được 3 × trọng số × hệ số.

| | Giá trị |
|---|---|
| Trọng số: hoạt động em xác nhận | 1 |
| Trọng số: hoạt động chỉ đoán từ môn học | 0,3 |
| Hệ số: hoạt động chính của nhiệm vụ | 1 |
| Hệ số: hoạt động phụ của nhiệm vụ | 0,5 |

**Điểm thế mạnh.** Cộng (tỷ lệ tin năm 2025 của nghề nhắc kỹ năng đó) ÷ 20, tối đa 1,5 điểm mỗi thế mạnh.

Kết quả là các nghề được xếp theo điểm, không chọn thay học sinh. Mọi dòng "Vì sao có gợi ý này?" đều sinh ra từ đúng các điểm trên.
