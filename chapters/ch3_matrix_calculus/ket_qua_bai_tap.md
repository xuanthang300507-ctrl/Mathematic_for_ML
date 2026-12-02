# Kết quả chạy các bài tập Chương 3

Chạy từ thư mục gốc của dự án bằng các lệnh sau.

```powershell
python -m pytest -q chapters/ch3_matrix_calculus/tests
python chapters/ch3_matrix_calculus/src/chapter3_matrix_calculus.py
```

## Bài 1: So sánh Hessian số và Hessian giải tích

Hessian giải tích của hàm thử:

```
[[2, 1, 0],
 [1, 4, 0],
 [0, 0, 6]]
```

<img width="800" height="500" alt="Figure_1" src="https://github.com/user-attachments/assets/36366f92-0ced-4b16-9301-4e6b2ef0ac35" />

**Nhận xét:**
- Hessian tính bằng sai phân hữu hạn khớp Hessian giải tích. Các phần tử chỉ lệch cỡ 1e-7, ví dụ 0.99999999 so với 1, 4.00000015 so với 4 và 5.99999996 so với 6.
- Sai lệch nhỏ này đến từ sai số xấp xỉ của sai phân (δ = 1e-4) và sai số làm tròn số học.
- Hessian giải tích là ma trận đối xứng (phần tử [1,2] và [2,1] cùng bằng 1), phù hợp với định lý Schwarz về đạo hàm riêng hỗn hợp.

## Bài 2: Hồi quy tuyến tính (bình phương tối thiểu)

<img width="800" height="500" alt="2" src="https://github.com/user-attachments/assets/63e916d1-d322-4373-9aaf-cf9ed93effd1" />

**Nhận xét:**
- Với hàm mất mát L(x) = ‖Ax − b‖², chương trình cho Loss = 0.75 và Gradient = [−3, −4].
- Gradient khác 0 nên điểm x hiện tại chưa phải cực tiểu. Cần cập nhật theo hướng −gradient (gradient descent): x ← x − η∇L(x).
- Hessian ∇²L = 2AᵀA = [[8, 12], [12, 28]] là ma trận đối xứng, có định thức 8·28 − 12² = 80 > 0 và các phần tử đường chéo dương, nên xác định dương. Vì vậy L là hàm lồi chặt, có đúng một điểm cực tiểu.
- Hessian không phụ thuộc x nên L là hàm bậc hai theo x. Có thể dùng thông tin này trong phương pháp Newton, vốn hội tụ sau 1 bước với hàm bậc hai.

## Đối chiếu gradient giải tích và gradient số

Với bước $\delta=10^{-5}$, sai số tương đối theo chuẩn Euclid của gradient nhỏ hơn $10^{-6}$ cho cả tám công thức. Với biến ma trận, kiểm thử làm phẳng đầu vào, lấy sai phân từng phần tử rồi đưa kết quả về hình dạng ban đầu. Ca định thức gồm cả ma trận khả nghịch và suy biến.

Hai kiểm thử khác đối chiếu quy tắc tích với gradient số của $f(x)^Tg(x)$, và quy tắc chuỗi với Jacobian số của $g(f(x))$. Cả hai cùng được đối chiếu với kết quả tính tay.

## Hình 1: Sai số gradient số theo δ

![Sai số gradient số theo bước sai phân](figures/gradient_error.png)

Hàm thử là $f(x)=x_1^3+3x_2^2$ tại $x=(2,1)$, với $\nabla f(x)=(12,6)$. Trong vùng sai số cắt cụt chi phối, sai phân tiến có sai số $O(\delta)$ và sai phân trung tâm có sai số $O(\delta^2)$. Test giảm $\delta$ lần lượt qua $0.02$, $0.01$ và $0.005$, xác nhận hệ số giảm sai số lần lượt gần $2$ và $4$. Ở bước rất nhỏ, sai số làm tròn khi trừ hai giá trị hàm gần nhau chi phối đường sai phân trung tâm.

## Hình 2: Sai số xấp xỉ Taylor theo khoảng cách tới điểm khai triển

![Sai số xấp xỉ Taylor theo khoảng cách](figures/taylor_error.png)

**Nhận xét:**
- Sai số Taylor bậc 1 song song với đường O(r²): khoảng cách giảm 10 lần thì sai số giảm khoảng 100 lần.
- Sai số Taylor bậc 2 song song với đường O(r³): khoảng cách giảm 10 lần thì sai số giảm khoảng 1000 lần.
- Trong ví dụ này, Taylor bậc 2 cho sai số nhỏ hơn bậc 1 trong vùng khảo sát gần điểm khai triển.
