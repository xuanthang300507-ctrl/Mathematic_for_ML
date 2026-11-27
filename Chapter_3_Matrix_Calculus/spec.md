# Đặc tả Chương 3: Giải tích ma trận

## 1. Phạm vi theo đề bài
- Gradient số bằng sai phân tiến và sai phân trung tâm.
- Jacobian và Hessian số cho hàm nhiều biến.
- Đạo hàm giải tích cho các dạng: `a.T@x`, `A@x` (Jacobian), `x.T@A@x`, `||A@x-b||^2`, `trace(A@X)`, `trace(X.T@A@X)`, `a.T@X@b`, `||X||_F^2`, `det(X)`.
- Quy tắc tích cho `f(x).T@g(x)` và quy tắc chuỗi cho `g(f(x))`.
- Taylor bậc 1, bậc 2; biểu đồ sai số theo khoảng cách.
- Hai bài tự đặt: bài cơ bản nhiều biến và bài ứng dụng hồi quy tuyến tính.

## 2. Quy ước kích thước
- Gradient của `f: R^n -> R` được lưu dưới dạng ndarray shape `(n,)` (vector cột về mặt toán học).
- Jacobian của `f: R^n -> R^m` có shape `(m,n)`, hàng ứng với đầu ra, cột ứng với biến đầu vào.
- Gradient ma trận của hàm vô hướng theo `X` có cùng shape với `X`, theo tích vô hướng Frobenius.
- Với `h=g o f`, `J_h(x)=J_g(f(x)) @ J_f(x)`; thứ tự nhân không được đảo.

## 3. Oracle/kiểm chứng độc lập
- Dùng công thức giải tích đã biết và sai phân trung tâm làm đối chiếu hai chiều.
- Với gradient ma trận, nhiễu từng phần tử của `X` để tạo gradient số cùng shape.
- Với quy tắc tích, so sánh công thức `J_f.T@g + J_g.T@f` với đạo hàm số trực tiếp của tích vô hướng.
- Với quy tắc chuỗi, so sánh `J_outer@J_inner` với Jacobian số trực tiếp của hàm hợp.
- Với hồi quy tuyến tính, so sánh gradient và Hessian giải tích với sai phân số; kiểm tra trị riêng Hessian.
- Với sai số bậc hội tụ, dùng hàm có thành phần bậc ba, không dùng riêng hàm bậc hai.

## 4. Điều kiện biên
Từ chối vector rỗng, vector không phải 1 chiều, NaN/Inf, bước sai phân không hữu hạn hoặc không dương, đầu ra hàm sai shape và kích thước ma trận không tương thích.

## 5. Definition of Done
- [x] Có mã nguồn và lệnh chạy tái lập.
- [x] Có test cho 8 gradient vô hướng/ma trận và Jacobian ánh xạ tuyến tính.
- [x] Có kiểm chứng quy tắc tích và quy tắc chuỗi.
- [x] Có bài mẫu hai biến và hai bài tự đặt (cơ bản + ML).
- [x] Có hai biểu đồ sai số.
- [x] Có LOG và AUDIT.
- [ ] Người học tự đọc, giải thích mã và cập nhật lịch sử commit của repository nhóm.
