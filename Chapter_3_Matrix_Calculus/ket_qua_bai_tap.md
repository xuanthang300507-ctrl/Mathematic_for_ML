# Kết quả chạy các bài tập Chương 3
Chạy bằng lệnh:
```powershell
python chapter3_matrix_calculus.py
```

## Bài 1: So sánh Hessian số và Hessian giải tích

Gradient số:

```text
[0. -7.  3.]
```

Gradient giải tích:

```text
[0. -7.  3.]
```

Hessian số:

```text
[[2.0000017 1.0000023 0.       ]
 [1.0000023 4.0000033 0.       ]
 [0.        0.        6.0000005]]
```

Hessian giải tích:

```text
[[2. 1. 0.]
 [1. 4. 0.]
 [0. 0. 6.]]
```

numerical_gradient_error.png

**Nhận xét:**

- Gradient số trùng khớp hoàn toàn với gradient giải tích.
- Hessian tính bằng sai phân hữu hạn khớp rất tốt với Hessian giải tích.
- Sai lệch giữa hai kết quả chỉ ở mức khoảng \(10^{-6}\), nguyên nhân đến từ sai số xấp xỉ sai phân hữu hạn và sai số làm tròn của số thực dấu phẩy động.
- Hessian thu được vẫn là ma trận đối xứng, phù hợp với lý thuyết đạo hàm riêng hỗn hợp của các hàm khả vi đủ bậc.

---

## Bài 2: Hồi quy tuyến tính (Bình phương tối thiểu)

Kết quả chương trình:

```text
Loss = 0.75
Gradient = [-3. -4.]

Hessian =
[[ 8. 12.]
 [12. 28.]]

Eigenvalues =
[ 2.37950065 33.62049935]
```

**Nhận xét:**

- Giá trị hàm mất mát hiện tại là 0.75.
- Gradient khác vector 0 nên nghiệm hiện tại chưa phải điểm cực tiểu.
- Hessian của hàm mất mát:

```text
[[ 8. 12.]
 [12. 28.]]
```

là ma trận đối xứng.

- Các trị riêng đều dương:

```text
2.37950065
33.62049935
```

nên Hessian xác định dương.

- Do đó hàm mất mát là hàm lồi chặt (strictly convex), bảo đảm tồn tại duy nhất một nghiệm tối ưu toàn cục.
- Với bài toán bình phương tối thiểu, Hessian không phụ thuộc vào nghiệm \(w\), thể hiện đây là một hàm bậc hai theo tham số.

---

## Hình 1: Sai số gradient số theo bước sai phân δ

<img width="2400" height="1500" alt="image" src="https://github.com/user-attachments/assets/76e3ea48-ae5a-4b27-9d32-36a1f02156c5" />


**Nhận xét:**

- Sai phân tiến (Forward Difference) giảm gần theo tốc độ hội tụ \(O(\delta)\), phù hợp với lý thuyết.
- Sai phân trung tâm (Central Difference) giảm nhanh hơn, gần theo \(O(\delta^2)\), nên chính xác hơn đáng kể.
- Khi \(\delta\) tiếp tục giảm xuống rất nhỏ, sai số của phương pháp trung tâm không còn giảm mà bắt đầu tăng nhẹ.
- Hiện tượng này xuất phát từ sai số làm tròn (round-off error) do việc trừ hai số rất gần nhau rồi chia cho một giá trị \(\delta\) cực nhỏ.
- Kết quả cho thấy việc chọn \(\delta\) quá nhỏ không phải lúc nào cũng làm tăng độ chính xác. Trong thực tế, các giá trị khoảng \(10^{-5}\) đến \(10^{-6}\) thường cho sự cân bằng tốt giữa sai số cắt cụt và sai số làm tròn.

---

## Hình 2: Sai số xấp xỉ Taylor theo khoảng cách tới điểm khai triển

<img width="2400" height="1500" alt="image" src="https://github.com/user-attachments/assets/4cc5efed-c711-4c10-b94a-94d89aa22663" />

**Nhận xét:**

- Sai số của khai triển Taylor bậc một giảm xấp xỉ theo \(O(r^2)\).
- Sai số của khai triển Taylor bậc hai giảm xấp xỉ theo \(O(r^3)\).
- Khi khoảng cách đến điểm khai triển giảm 10 lần, sai số của Taylor bậc một giảm khoảng 100 lần, trong khi sai số của Taylor bậc hai giảm khoảng 1000 lần.
- Taylor bậc hai chính xác hơn Taylor bậc một nhờ sử dụng thêm thông tin độ cong của hàm thông qua ma trận Hessian.
- Kết quả thực nghiệm phù hợp với lý thuyết giải tích nhiều biến và cho thấy xấp xỉ Taylor trở nên ngày càng chính xác khi điểm khảo sát tiến gần điểm khai triển.
