# LOG – Nhật ký chạy và gỡ lỗi Chương 3

> Nhật ký dưới đây ghi lại các lần chạy kiểm chứng trong phiên hoàn thiện gói này. Đây không phải lịch sử commit Git; lịch sử commit phải lấy từ repository nhóm.

## 1. Môi trường và lệnh
- Ngôn ngữ: Python.
- Thư viện: NumPy, Matplotlib, pytest.
- Lệnh kiểm thử: `python -m pytest -q`.
- Lệnh chạy demo: `python chapter3_matrix_calculus.py`.

## 2. Nhật ký kiểm thử

| Lần | Thao tác | Kết quả | Xử lý |
|---|---|---|---|
| 1 | Chạy pytest sau khi ghép test gradient-check | 2 lỗi, 38 test pass | Phát hiện fixture kiểm thử tạo `M` shape `(3,2)` trong khi `x` có 3 phần tử và `b` có 2 phần tử; phép `M @ x` không tương thích |
| 2 | Sửa fixture thành `M` shape `(2,3)`; bỏ file test trùng lặp | 21 passed | Giữ một bộ test duy nhất `tests/test_chapter3.py` |
| 3 | Chạy script demo | Chạy thành công | In kết quả bài cơ bản, đề mẫu, hồi quy; tạo hai ảnh trong `results/` |

## 3. Kết quả chạy cuối cùng

```text
python -m pytest -q
.....................                                                    [100%]
21 passed in 0.07s
```

Kết quả demo chính:

```text
Bài cơ bản:
Gradient số      = [ 0. -7.  3.]
Gradient giải tích = [ 0. -7.  3.]
Hessian số xấp xỉ:
[[1.99999999 0.99999999 0.        ]
 [0.99999999 4.00000015 0.        ]
 [0.         0.         5.99999996]]

Hồi quy tuyến tính:
Loss = 0.75
Gradient = [-3. -4.]
Hessian = [[ 8. 12.]
           [12. 28.]]
Eigenvalues = [ 2.37950065 33.62049935]
```

## 4. Lỗi/phát hiện kỹ thuật quan trọng
1. Mã ban đầu dùng hàm bậc hai cho biểu đồ gradient error; Central gần như chính xác do sai số cắt cụt bậc hai triệt tiêu. Đã thay bằng hàm có thành phần bậc ba.
2. Fixture kiểm thử least-squares ban đầu sai kích thước. Đã sửa ma trận thiết kế về shape `(2,3)`.
3. Mã ban đầu chưa chặn đầy đủ NaN/Inf, vector rỗng và delta không hữu hạn. Bản hoàn thiện đã bổ sung kiểm tra đầu vào.
4. Định thức ma trận 1×1 cần quy ước định thức ma trận con rỗng bằng 1; đã xử lý riêng.

## 5. Việc cần cập nhật từ repository nhóm
- Thêm mã commit thực tế và người thực hiện.
- Ghi hệ điều hành/Python version của máy nhóm bằng `py --version`.
- Nếu lệnh chạy trong môi trường nhóm cho kết quả khác, ghi nguyên văn log và nguyên nhân.
