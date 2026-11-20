# Pilot Flow: mean và variance mẫu

## Bài toán và đặc tả

Với mẫu một chiều, hữu hạn và không rỗng \(x_1,\ldots,x_n\), cài đặt:

\[
\bar{x} = \frac{1}{n}\sum_{i=1}^{n} x_i,\qquad
v_{ddof} = \frac{1}{n-ddof}\sum_{i=1}^{n}(x_i-\bar{x})^2.
\]

`ddof=0` cho phương sai tổng thể; `ddof=1` cho phương sai mẫu hiệu chỉnh Bessel. Chỉ chấp nhận `0 <= ddof < n`; đầu vào rỗng, không phải mảng 1D hoặc có giá trị không hữu hạn sẽ bị từ chối. Hàm không sửa dữ liệu đầu vào.

Đây là pilot giảng dạy với phép cộng và tổng bình phương độ lệch trực tiếp; dữ liệu có độ lớn cực đoan có thể gây overflow/cancellation trong số học dấu phẩy động. Với bài toán đó cần chọn thuật toán ổn định hơn và kiểm tra sai số riêng.

## Oracle xác lập trước khi cài đặt

Với `[1, 2, 3, 4]`, tính tay được mean `2.5`, variance `1.25` khi `ddof=0`, và `5/3` khi `ddof=1`. Bộ test đối chiếu thêm với `np.mean` và `np.var(..., ddof=...)`. Các hàm NumPy này chỉ xuất hiện trong test/oracle, không thay thế implementation trong [`pilot_stats.py`](pilot_stats.py).

## Ghi lại vòng lặp pilot

1. **Đặc tả:** xác định miền đầu vào, công thức mean/variance và vai trò của `ddof` trước khi viết hàm.
2. **Oracle:** tính tay mean `2.5`, variance `1.25` với `ddof=0`, `5/3` với `ddof=1`; chọn `np.mean` và `np.var` làm đối chiếu độc lập trong test.
3. **Prompt có ngữ cảnh:** yêu cầu thực tế trong lượt pilot là thiết lập flow Phần A và chạy thử mean/variance; ràng buộc yêu cầu tự cài công thức, có type hint/docstring, kiểm tra đầu vào, không dùng `np.mean`/`np.var` trong implementation và không sửa input.
4. **Sinh mã theo bước nhỏ:** thêm helper kiểm tra mẫu, cài `mean`, rồi cài `variance` với mẫu số `n - ddof`.
5. **Đọc/hiểu/giải thích:** mean cộng tuần tự các phần tử rồi chia `n`; variance tính tổng bình phương độ lệch quanh mean rồi chia `n - ddof`. Mỗi phép tính chạy O(n); helper sao chép mảng nên dùng O(n) bộ nhớ.
6. **Kiểm chứng:** `python -m pytest flow/test_pilot_stats.py -q` cho kết quả quan sát được **11 passed in 0.16s**. Test bao gồm giá trị tính tay, đối chiếu NumPy cho cả hai `ddof`, đầu vào rỗng/sai chiều/không hữu hạn, `ddof` không hợp lệ và không sửa input.
7. **Gỡ lỗi và lặp:** lượt chạy pilot không có test thất bại nên không phát sinh vòng sửa lỗi giả định. Nếu test hoặc oracle không đạt ở lần sau, lưu đầu vào tái hiện, actual/expected và traceback, quay lại prompt hoặc spec theo nguyên nhân; không sửa expected để che lỗi.
8. **Tái cấu trúc/tài liệu:** ghi công thức, giới hạn và cách kiểm chứng tại đây; sau đó chạy regression toàn repository bằng `python -m pytest -q`.
9. **Phản tư:** test không thay cho vấn đáp; thành viên cần tự giải thích ý nghĩa hiệu chỉnh `ddof=1` và xác nhận giới hạn đầu vào trước khi nghiệm thu.

### Kết quả chạy thực tế

Lệnh chạy từ thư mục gốc:

```bash
python -m pytest -q
```

Môi trường quan sát: **Python 3.14.0**. Kết quả thực tế: **27 passed in 1.05s**. Không có lỗi test cần sửa trong lượt chạy này. Kết quả chạy riêng pilot ở trên giúp phân biệt test pilot với tổng test toàn repository.
