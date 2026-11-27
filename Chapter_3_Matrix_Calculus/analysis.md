# Phân tích kết quả Chương 3: Giải tích ma trận

## 1. Sai số đạo hàm số
Sai phân tiến có sai số cắt cụt bậc `O(delta)`, còn sai phân trung tâm có sai số cắt cụt bậc `O(delta^2)`. Biểu đồ dùng hàm có thành phần bậc ba để cả hai bậc sai số đều quan sát được. Khi delta giảm, sai số cắt cụt giảm nhưng sai số làm tròn tăng do phép trừ các giá trị gần nhau và chia cho delta nhỏ. Vì vậy không nên chọn delta nhỏ tùy ý.

Hessian số sử dụng sai phân trung tâm bậc hai; với delta `1e-4`, kết quả bài cơ bản gần ma trận giải tích:

```text
[[2, 1, 0],
 [1, 4, 0],
 [0, 0, 6]]
```

Độ lệch khoảng `1e-7` là phù hợp với xấp xỉ số và sai số dấu phẩy động. Hessian giải tích đối xứng, phù hợp với định lý Schwarz khi các đạo hàm riêng hỗn hợp liên tục.

## 2. Quy ước gradient và Jacobian
Với hàm vô hướng `f: R^n -> R`, code lưu gradient trong ndarray shape `(n,)`; về mặt toán học coi đây là vector cột. Với hàm vector `f: R^n -> R^m`, Jacobian có shape `(m,n)`, tức mỗi hàng là đạo hàm của một thành phần đầu ra theo các biến đầu vào.

Với hàm ma trận vô hướng, gradient được định nghĩa theo tích vô hướng Frobenius và có cùng shape với biến ma trận. Ví dụ `d ||X||_F^2 / dX = 2X` và `d trace(A X)/dX = A.T`.

## 3. Quy tắc tích và quy tắc chuỗi
Với `h(x)=f(x).T@g(x)`, gradient là `J_f(x).T@g(x) + J_g(x).T@f(x)`. Hai số hạng phải giữ đúng thứ tự chuyển vị và nhân; không được hoán đổi tùy ý vì phép nhân ma trận không giao hoán.

Với hợp `g(f(x))`, Jacobian là `J_g(f(x)) @ J_f(x)`. Kích thước trung gian khớp theo quy tắc `(m×k) @ (k×n) = (m×n)`. Test so sánh tích Jacobian với Jacobian số trực tiếp của hàm hợp.

## 4. Bài toán hồi quy tuyến tính
Với `L(w)=||Xw-y||^2`, gradient là `2X.T@(Xw-y)` và Hessian là `2X.T@X`. Kết quả demo:
- Loss = `0.75`.
- Gradient = `[-3, -4]`, khác vector 0 nên điểm hiện tại chưa là cực tiểu.
- Hessian = `[[8,12],[12,28]]`.
- Eigenvalues xấp xỉ `[2.37950065, 33.62049935]`, đều dương nên Hessian xác định dương; hàm loss lồi chặt trong ví dụ này và có nghiệm cực tiểu duy nhất.

Một bước Newton giải `H p = -g` cho `p=[0.45,-0.05]`; vì loss là hàm bậc hai với Hessian hằng và xác định dương, bước Newton đưa đến cực tiểu trong một bước lý thuyết (bỏ qua sai số số học).

## 5. Kết luận
Sai phân số phù hợp để kiểm tra độc lập công thức giải tích, nhưng phụ thuộc delta. Gradient/Jacobian/Hessian và quy tắc tích/chuỗi cần kiểm tra cả giá trị lẫn kích thước ma trận. Hessian cung cấp thông tin độ cong cho phân tích tính lồi và phương pháp Newton, trong khi gradient là thông tin bậc nhất dùng cho gradient descent.
