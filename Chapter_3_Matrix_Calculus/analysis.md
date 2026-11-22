# Phân tích kết quả Chương 3: Giải tích ma trận
## 1. Sai số đạo hàm số
<img width="800" height="500" alt="Figure_1" src="https://github.com/user-attachments/assets/2361edc7-8cec-47ca-a168-8a35032406d4" />


- Sai phân tiến (Forward) bám sát đường tham chiếu O(δ): giảm δ 10 lần thì sai số giảm khoảng 10 lần.
- Sai phân trung tâm (Central) chính xác hơn nhiều, sai số chỉ cỡ 1e-14 ở δ lớn. Với hàm thử này, sai số cắt cụt của sai phân trung tâm gần như bằng 0 nên phần sai số còn lại chủ yếu là sai số làm tròn.
- Khi δ nhỏ dần, sai số của Central **tăng lên** (tới cỡ 1e-8 ở δ ≈ 1e-8). Nguyên nhân là sai số làm tròn: f(x+δ) và f(x−δ) gần bằng nhau nên phép trừ làm mất chữ số có nghĩa, rồi chia cho δ rất nhỏ khuếch đại sai số đó. Ở δ rất nhỏ, sai số của hai phương pháp gần bằng nhau.
- Với Hessian (Bài 1), sai phân bậc hai với δ = 1e-4 cho sai lệch cỡ 1e-7 so với Hessian giải tích (ví dụ 4.00000015 so với 4), vì có phép chia cho δ² nên δ không nên quá nhỏ.
- Kết luận: chọn δ vừa phải (khoảng 1e-5 đến 1e-6 với gradient) để cân bằng sai số xấp xỉ và sai số làm tròn.
## 2. Khai triển Taylor
<img width="800" height="500" alt="2" src="https://github.com/user-attachments/assets/33509150-6712-4474-9700-b957c1447fa4" />


- Sai số Taylor bậc 1 song song với đường O(r²): khoảng cách tới điểm khai triển giảm 10 lần thì sai số giảm khoảng 100 lần.
- Sai số Taylor bậc 2 song song với đường O(r³): khoảng cách giảm 10 lần thì sai số giảm khoảng 1000 lần.
- Bậc 2 luôn chính xác hơn bậc 1 vì có thêm thông tin độ cong từ Hessian. Cả hai chỉ đáng tin khi x gần điểm khai triển x₀.
## 3. Gradient và Hessian
- Gradient cho biết hướng tăng nhanh nhất của hàm, Hessian cho biết độ cong.
- Hessian giải tích trong Bài 1 là ma trận đối xứng `[[2,1,0],[1,4,0],[0,0,6]]` và khớp Hessian số (lệch cỡ 1e-7). Tính đối xứng đúng với định lý Schwarz và cũng được kiểm tra bằng `test_hessian_symmetry`.
- Các gradient giải tích (`grad_linear`, `grad_quadratic`, `grad_least_squares`) khớp công thức trong test, nên có thể dùng để kiểm tra gradient số và ngược lại (gradient checking).
- Hessian xác định dương (mọi trị riêng > 0) nghĩa là hàm lồi chặt và điểm gradient bằng 0 là cực tiểu duy nhất.
## 4. Ứng dụng trong học máy
Bài 2 là hồi quy bình phương tối thiểu L(x) = ‖Ax − b‖², hàm mất mát cơ bản của hồi quy tuyến tính:
- Tại điểm đang xét: Loss = 0.75, ∇L = 2Aᵀ(Ax − b) = [−3, −4]. Gradient khác 0 nên chưa phải cực tiểu, gradient descent sẽ cập nhật x ← x − η∇L.
- Hessian ∇²L = 2AᵀA = [[8, 12], [12, 28]] có định thức 8·28 − 12² = 80 > 0 và phần tử đường chéo dương, nên xác định dương. Vì vậy L lồi chặt và có đúng một cực tiểu.
- Vì L là hàm bậc hai nên Taylor bậc 2 là chính xác. Một bước Newton Δx = −H⁻¹∇L = (0.45, −0.05) đưa x tới cực tiểu, khi đó Loss = 0.75 − ½·∇Lᵀ H⁻¹ ∇L = 0.175. Newton hội tụ sau 1 bước nhưng mỗi bước phải giải hệ với ma trận Hessian, tốn kém khi số tham số lớn. Gradient descent rẻ hơn mỗi bước nhưng cần nhiều bước hơn.
## 5. Kết luận
Sai phân trung tâm với δ vừa phải cho gradient số chính xác, còn gradient giải tích nhanh và chính xác hơn nên dùng làm chuẩn, gradient số dùng để kiểm tra. Thông tin bậc hai (Hessian, Taylor bậc 2) cho xấp xỉ tốt hơn và hội tụ nhanh hơn nhưng chi phí tính toán cao hơn.
