# Kết quả chạy các bài tập Chương 3

Chạy bằng lệnh:

```powershell
py chapter3_matrix_calculus.py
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

## Hình 1: Sai số gradient số theo δ

(Kéo thả ảnh `Numerical Gradient Error` vào đây)

**Nhận xét:**
- Sai phân tiến (Forward) bám sát đường tham chiếu O(δ): giảm δ 10 lần thì sai số giảm khoảng 10 lần.
- Sai phân trung tâm (Central) chính xác hơn nhiều: sai số chỉ cỡ 1e-14 ở δ lớn. Với hàm thử này, sai số cắt cụt của sai phân trung tâm gần như bằng 0, nên phần sai số còn lại chủ yếu là sai số làm tròn.
- Khi δ nhỏ dần, sai số của Central tăng lên (tới cỡ 1e-8 ở δ ≈ 1e-8) do mất chữ số có nghĩa khi trừ hai số gần nhau rồi chia cho δ rất nhỏ. Ở δ rất nhỏ, sai số của Forward và Central gần bằng nhau.
- Kết luận: không nên chọn δ quá nhỏ, giá trị khoảng 1e-5 đến 1e-6 thường cân bằng tốt.

## Hình 2: Sai số xấp xỉ Taylor theo khoảng cách tới điểm khai triển

(Kéo thả ảnh `Taylor Approximation Error` vào đây)

**Nhận xét:**
- Sai số Taylor bậc 1 song song với đường O(r²): khoảng cách giảm 10 lần thì sai số giảm khoảng 100 lần.
- Sai số Taylor bậc 2 song song với đường O(r³): khoảng cách giảm 10 lần thì sai số giảm khoảng 1000 lần.
- Taylor bậc 2 luôn chính xác hơn bậc 1 vì có thêm thông tin độ cong từ Hessian. Xấp xỉ chỉ đáng tin khi x gần điểm khai triển x₀.
