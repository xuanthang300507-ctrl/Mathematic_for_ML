# A7 — Báo cáo chạy thử Flow Vibe Coding

**Bài toán:** Nhân hai ma trận bằng ba vòng lặp (không dùng phép nhân ma trận dựng sẵn trong hàm).  
**Phạm vi:** Pilot Phần A, không thay thế các bài bắt buộc của Chương 1.  
**Môi trường đã kiểm thử:** Python của môi trường thực thi, NumPy 2.3.5, pytest 9.0.2.  
**Trạng thái:** Kiểm thử kỹ thuật đạt; sinh viên chưa xác nhận phần hiểu mã, Git commit và khả năng chạy trong máy nhóm.

## 1. Đặc tả bài toán

Có trong [`spec.md`](spec.md). Hai ma trận thực A (m×n), B (n×p), C[i,j]=Σ_k A[i,k]B[k,j]. Đầu vào phải hữu hạn, không rỗng và có kích thước trong phù hợp.

## 2. Oracle xác lập trước khi sinh mã

- Tính tay: [[1,2],[3,4]] × [[2,0],[1,3]] = [[4,6],[10,12]].
- Oracle thư viện trong test: phép `A @ B` (không có trong mã triển khai).
- Bất biến: nhân với đơn vị; tính phân phối.
- Lỗi đầu vào phải phát sinh `ValueError`.

## 3. Prompt / đặc tả gửi AI

Yêu cầu thực tế của người dùng trong hội thoại: **“Thực hiện A7”** sau khi đã thiết kế A1–A6. Trợ lý chọn phép nhân ma trận theo ví dụ đề bài, thiết kế spec/oracle và thực hiện mã + test. Đây là ghi chép quá trình thật, **không phải một prompt đã được người dùng gửi riêng theo template P01**.

Định hướng triển khai đã áp dụng: *Cài đặt nhân ma trận bằng ba vòng lặp Python/NumPy, không dùng @/dot/matmul trong hàm. Trước tiên thiết lập spec và oracle. Có type hints, docstring, xử lý kích thước sai, test tính tay, so sánh NumPy và biên.*

## 4. Sinh mã theo bước nhỏ

- Lần 1: `src/matrix_multiply.py` có ba vòng lặp và kiểm tra 2D/không rỗng/giá trị hữu hạn, nhưng thiếu điều kiện `A.shape[1] == B.shape[0]`.
- Bộ test được tạo ở `tests/test_matrix_multiply.py`, gồm 11 ca kiểm thử.

## 5. Đọc hiểu và giải thích

Với từng vị trí (i,j), biến `total` cộng các tích `left[i,k] * right[k,j]` trên chỉ số k. Có m hàng, p cột, mỗi ô cần n phép nhân-cộng; độ phức tạp thời gian O(mnp), bộ nhớ kết quả O(mp). Không có thao tác sửa dữ liệu đầu vào.

**Cần sinh viên tự trình bày lại** vì sao phải có `A.shape[1] == B.shape[0]`, vì sao dùng ba vòng lặp, và vì sao test phép nhân bằng `@` được phép dù trong hàm tự cài thì không.

## 6. Kiểm chứng lần 1 — THẤT BẠI

Lệnh: `python -m pytest -q`.

Quan sát thực tế: **1 failed, 10 passed**. Khi nhân ma trận 1×3 với 2×2, mã trả `IndexError: index 2 is out of bounds for axis 0 with size 2` thay vì `ValueError` theo spec. Bằng chứng: [`evidence/iteration_1_pytest.txt`](evidence/iteration_1_pytest.txt).

## 7. Gỡ lỗi và lặp

**Nguyên nhân gốc:** Hàm không kiểm tra tính tương thích của hai kích thước trong trước khi truy cập `right[k,j]`.

**Thay đổi cụ thể:** Thêm kiểm tra `if n != rows_b: raise ValueError(...)` trước vòng lặp.

Không sửa test để phù hợp với hành vi sai. Chạy lại toàn bộ test sau khi sửa.

## 8. Hoàn thiện và kiểm thử lại — ĐẠT

Lệnh: `python -m pytest -q`.

Quan sát thực tế: **11 passed in 0.06s**. Kết quả mẫu:

```text
[[ 4.  6.]
 [10. 12.]]
```

Bằng chứng: [`evidence/iteration_2_pytest.txt`](evidence/iteration_2_pytest.txt).

**Chưa xác nhận:** Git commit trong Repository của nhóm, chạy lại trên máy thành viên, và nghiệm thu chất lượng code bằng vấn đáp.

## 9. Phản tư

- Test chỉ kiểm tra kết quả trên đầu vào hợp lệ chưa đủ: kiểm tra kích thước sai đã phát hiện một lỗi API/hành vi có thật.
- Một test đầu vào không hợp lệ cần kiểm tra **loại ngoại lệ** chứ không chỉ “có lỗi”.
- Việc có oracle và trường hợp biên trước khi chấp nhận mã đã giúp phát hiện lỗi.
- Vòng lặp A1 thực sự diễn ra: đặc tả → sinh mã → test thất bại → phân tích → sửa → test đạt.
- Bài học cải tiến: bổ sung kiểm tra tương thích shape vào Gate 1 và checklist A4.

## 10. Trạng thái Definition of Done

| Gate | Tình trạng | Bằng chứng |
|---|---|---|
| Gate 1: Spec + oracle | Đạt | `spec.md`, test độc lập |
| Gate 2: Hiểu thuật toán | **Chưa nghiệm thu cá nhân** | Cần thành viên tự giải thích |
| Gate 3: Kiểm chứng | Đạt trong môi trường kiểm thử này | 11/11 test |
| Git history / môi trường nhóm | **Chưa xác nhận** | Nhóm commit và chạy lại |

**Kết luận:** Pilot đã chứng minh được vòng lặp kỹ thuật, bao gồm một lỗi thật và cách sửa thật. Chỉ xác nhận nghiệm thu A7 cuối cùng sau khi sinh viên giải thích được mã và kiểm thử trên môi trường Repository của nhóm.
