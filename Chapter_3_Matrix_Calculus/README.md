# Chương 3 – Giải tích ma trận

## 1. Mục tiêu
Cài đặt và kiểm chứng các phép tính Gradient, Jacobian, Hessian, đạo hàm theo ma trận, quy tắc tích, quy tắc chuỗi, khai triển Taylor và gradient/Hessian của hàm mất mát hồi quy tuyến tính.

## 2. Cấu trúc

```text
ch3_matrix_calculus/
├── chapter3_matrix_calculus.py       # Điểm chạy chính theo tên đề yêu cầu
├── requirements.txt
├── pytest.ini
├── PROMPTS.md                        # Prompt chính và prompt chưa tốt
├── LOG.md                            # Nhật ký chạy và gỡ lỗi
├── AUDIT.md                          # Đối chiếu tiêu chí và bằng chứng
├── spec.md                           # Đặc tả và oracle
├── analysis.md                       # Phân tích toán học/kết quả
├── src/ch3_matrix_calculus/
│   ├── __init__.py
│   └── matrix_calculus.py             # Các hàm cài đặt
├── tests/
│   ├── conftest.py
│   └── test_chapter3.py
└── results/
    ├── numerical_gradient_error.png
    └── taylor_approximation_error.png
```

## 3. Cài đặt
Mở PowerShell tại thư mục `ch3_matrix_calculus`:

```powershell
py -m pip install -r requirements.txt
```

## 4. Chạy chương trình

```powershell
py chapter3_matrix_calculus.py
```

Chương trình in kết quả của bài cơ bản, đề mẫu bài giảng và hồi quy tuyến tính; đồng thời tạo hai hình trong `results/`.

## 5. Chạy kiểm thử

```powershell
py -m pytest -q
```

Kết quả xác minh ở lần chạy hoàn thiện gói: **21 passed**. Nhật ký lệnh và lần sửa lỗi được ghi trong `LOG.md`.

## 6. Kết quả chính đã xác minh
- Bài cơ bản: Gradient số `[0, -7, 3]`, Gradient giải tích `[0, -7, 3]`.
- Hessian số xấp xỉ `[[2, 1, 0], [1, 4, 0], [0, 0, 6]]`.
- Hồi quy tuyến tính: Loss `0.75`, Gradient `[-3, -4]`, Hessian `[[8, 12], [12, 28]]`.
- Eigenvalues của Hessian hồi quy: xấp xỉ `[2.37950065, 33.62049935]`.

## 7. Lưu ý khi tích hợp vào repository nhóm
Thư mục này chạy độc lập. Khi chép vào repository nhóm, cần điều chỉnh lệnh test chung theo cấu trúc gốc của nhóm; không xóa `conftest.py` nếu vẫn dùng bố cục `src/` này. Lịch sử commit và phiên bản công cụ AI phải được nhóm cập nhật từ dữ liệu thực tế.
