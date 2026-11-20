# Mathematic_for_ML

## Mục tiêu

Dự án triển khai và kiểm chứng các phương pháp Toán cho Machine Learning bằng Python. Quy trình yêu cầu có đặc tả, oracle độc lập, kiểm thử và khả năng giải thích thuật toán trước khi chốt mã.

## Cài đặt

Yêu cầu Python 3.10 trở lên. Từ thư mục gốc của repository, tạo môi trường ảo và cài các thư viện:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Trên macOS/Linux, kích hoạt môi trường bằng:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Cấu trúc thư mục

```text
.
├── chapters/
│   └── ch2_vector_spaces/
│       ├── spec.md
│       ├── src/
│       └── tests/
├── flow/
│   ├── flow.mmd
│   ├── RULES.md
│   ├── checklist.md
│   ├── prompt_templates.md
│   ├── risks.md
│   ├── pilot_stats.py
│   ├── test_pilot_stats.py
│   └── README_PILOT.md
├── requirements.txt
└── README.md
```

## Quy tắc nhánh Git

- Không phát triển trực tiếp trên `main`.
- Trước mỗi hạng mục, cập nhật `main` rồi tạo một nhánh riêng, ví dụ:

  ```bash
  git switch main
  git pull --ff-only
  git switch -c feat/mo-ta-ngan
  ```

- Commit và đẩy nhánh riêng lên remote; tạo Pull Request để review và chạy test.
- Chỉ merge vào `main` sau khi review được chấp thuận và các kiểm thử liên quan đạt.

## Chạy toàn bộ kiểm thử

Chạy từ thư mục gốc để pytest tìm tất cả test trong repository:

```bash
python -m pytest -q
```