# Dữ liệu

Thư mục này trống trên Git. Tải dữ liệu từ [thư mục "Dữ liệu gốc" trên Drive](https://drive.google.com/drive/folders/105xrx_zo0HAALAuvzJq5gNyHXz0P0i2F) rồi đặt như sau:

```
data/
├── raw/
│   ├── TiniX_2022-2026.parquet     # ghép 4 phần bằng Ghep_TiniX.py trên Drive
│   └── VietJobs.csv
├── interim/
│   ├── tach_tap.csv                # file chia tập DS200-2R (từ team_prepare.py của Dương)
│   └── nhan_tin.csv                # nhãn đã thống nhất, tạo bằng career_map.labeling.annotations
└── processed/                      # pipeline ghi silver/, gold/, bang/ vào đây
```

Muốn để dữ liệu ở chỗ khác thì đặt biến môi trường theo `.env.example`.

## Nguồn và phiên bản (đợt tải 30/11/2026)

| Tệp | Nguồn | Phiên bản (commit) | SHA-256 | Ghi chú |
|---|---|---|---|---|
| `TiniX_2022-2026.parquet` | [tinixai/vietnamese-job-descriptions](https://huggingface.co/datasets/tinixai/vietnamese-job-descriptions) | `679c3a17347ff6ce769d9bf510c122a087493cf6` | `4d5e11b58490edc40900386986de71e844cd9f0f3a5fc714418747f66462f834` | 606.878 bản ghi, 293.171.544 byte |
| `VietJobs.csv` | [dinhieufam/VietJobs](https://huggingface.co/datasets/dinhieufam/VietJobs) | `ea140511b77935704e93d21c2973b72f46d48902` | `85862b06fda4e814fe0c1d8622f173d189c92758345f77df16d1232d0c49d477` | 48.092 bản ghi, 18 cột, không có năm đăng |

Kiểm tra:

```bash
sha256sum data/raw/TiniX_2022-2026.parquet data/raw/VietJobs.csv
```

## `tach_tap.csv`

76.605 tin, cột `id, job, nam, tap, text` (văn bản đã cắt 4.000 ký tự).

| `tap` | Số tin | Vai trò |
|---|---:|---|
| `hoc` | 980 | Tập học của mẫu 1.400 (700 Tuyền + 280 Dương) |
| `b2` | 75.205 | Phần còn lại của tập học lớn; cấu hình B2 dùng `hoc` + `b2` = 76.185 tin |
| `hieu_chinh` | 140 | Chọn mô hình và ngưỡng |
| `kiem_thu` | 280 | Chấm một lần sau khi khóa: 224 tin 2022–2025 và 56 tin 2026 |

Không đưa file này, nhãn gán tay (`DS200_*.json`) hay dữ liệu đã xử lý lên Git; tất cả lưu trên Drive.
