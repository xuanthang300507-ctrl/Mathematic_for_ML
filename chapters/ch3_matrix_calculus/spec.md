# Đặc tả Chương 3: Giải tích ma trận

**Tích hợp chương 6 (2026-11-26):** `linear_regression_gradient(X, y, w)`
giữ quy ước SSE: trả `2*X.T@(X@w-y)`, không chia số mẫu. Chương 6 gọi
hàm này và chia cho `n` trong adapter `ols_gradient` để có gradient MSE.
Chạy test từ gốc bằng
`.venv/Scripts/python.exe -m pytest chapters/ch3_matrix_calculus/tests chapters/ch6_estimation/tests -q`.
## 1. Yêu cầu
Cài đặt bằng Python (NumPy) các công cụ giải tích ma trận dùng trong học máy và kiểm thử
chúng bằng `pytest`:
- Đạo hàm số: gradient (sai phân tiến, sai phân trung tâm), Jacobian, Hessian.
- Công thức gradient giải tích cho các dạng hàm cơ bản.
- Khai triển Taylor bậc 1 và bậc 2 cho hàm nhiều biến.
- Phân tích sai số và ứng dụng vào bài toán học máy (bình phương tối thiểu).

## 2. Chức năng (file `chapter3_matrix_calculus.py`)
| Nhóm | Hàm | Mô tả |
|---|---|---|
| Gradient số | `numerical_gradient_forward`, `numerical_gradient_central` | Xấp xỉ ∇f(x) bằng sai phân tiến / trung tâm |
| Jacobian số | `numerical_jacobian` | Ma trận đạo hàm riêng của hàm vector |
| Hessian số | `numerical_hessian` | Ma trận đạo hàm bậc hai, đối xứng |
| Gradient giải tích | `grad_linear`, `grad_quadratic`, `grad_least_squares`, `grad_frobenius`, `grad_trace_AX` | Bảng 8 công thức đạo hàm |
| Taylor | `taylor_first`, `taylor_second` | Xấp xỉ f(x) quanh x₀ |

## 3. Phương pháp
- Sai phân tiến: ∂f/∂xᵢ ≈ [f(x + δeᵢ) − f(x)] / δ, sai số O(δ).
- Sai phân trung tâm: ∂f/∂xᵢ ≈ [f(x + δeᵢ) − f(x − δeᵢ)] / (2δ), sai số O(δ²).
- Hessian: ∂²f/∂xᵢ∂xⱼ ≈ [f(x+δeᵢ+δeⱼ) − f(x+δeᵢ−δeⱼ) − f(x−δeᵢ+δeⱼ) + f(x−δeᵢ−δeⱼ)] / (4δ²).
- Công thức giải tích:
  - f(x) = aᵀx ⇒ ∇f = a
  - f(x) = xᵀAx ⇒ ∇f = (A + Aᵀ)x
  - f(x) = ‖Ax − b‖² ⇒ ∇f = 2Aᵀ(Ax − b)
  - f(X) = ‖X‖_F² ⇒ ∇f = 2X
- Taylor: f(x) ≈ f(x₀) + g₀ᵀ(x − x₀) + ½ (x − x₀)ᵀ H₀ (x − x₀).

## 4. Tiêu chí kiểm tra (file `test_chapter3.py`)
- Gradient số (trung tâm, sai số ≤ 1e-5; tiến, sai số ≤ 1e-3) khớp giá trị giải tích.
- Jacobian số và Hessian số khớp ma trận giải tích (sai số ≤ 1e-5 và ≤ 1e-4).
- Hessian số đối xứng: `H == Hᵀ`.
- Cả tám công thức gradient giải tích khớp sai phân trung tâm với bước $\delta=10^{-5}$ và sai số tương đối nhỏ hơn $10^{-6}$ trên dữ liệu kiểm thử đã chọn. Kiểm tra gradient định thức trên cả ma trận khả nghịch và suy biến.
- Đối chiếu quy tắc tích và quy tắc chuỗi với sai phân trực tiếp trên hàm hợp và kết quả tính tay.
- Với hàm thử bậc ba, khi giảm $\delta$ một nửa trong vùng sai số cắt cụt, sai số sai phân tiến giảm xấp xỉ $2$ lần và sai phân trung tâm giảm xấp xỉ $4$ lần.
- Taylor bậc 1, bậc 2 cho đúng giá trị tính tay (13 và 22 trong test).
- Chạy từ gốc kho bằng `python -m pytest -q chapters/ch3_matrix_calculus/tests`.
