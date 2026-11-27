# Đặc tả kỹ thuật (Specification) – Chương 5: Các bài toán tối ưu

Tài liệu đặc tả đầu vào, đầu ra, ký hiệu toán học, điều kiện biên và oracle kiểm chứng cho toàn bộ các module trong Chương 5.

## 1. Bộ hàm thử nghiệm (`optim/test_functions.py`)
- **Mô hình:** Đóng gói `HamThuNghiem(ten, cong_thuc, so_chieu, loi_ly_thuyet, mien_lay_mau, f, grad, hess, kha_vi_bac_2)`.
- **Đầu vào:** Vector `diem` $\in \mathbb{R}^n$ (chấp nhận số nguyên, thập phân, phân số dạng chuỗi `a/b` qua `fractions.Fraction`).
- **Đầu ra:** `f(x) -> float`, `grad(x) -> np.ndarray(n,)`, `hess(x) -> np.ndarray(n, n)` (hoặc `None` nếu `kha_vi_bac_2=False` như $|x|$).
- **Điều kiện biên & giới hạn:** Sai số chiều ném `ValueError`; `exp(x)` tràn `float64` khi $x > 709$; $|x|$ không khả vi tại $x=0$.
- **Oracle kiểm chứng:** Đạo hàm/Hessian giải tích khớp sai phân trung tâm (`atol=1e-6`).

## 2. Kiểm tra tính lồi (`optim/convexity.py`)
- **`check_by_definition(ham, so_mau=200, seed=42, epsilon=1e-9)`:**
  - *Công thức:* Bác bỏ nếu $\exists (x, y, \theta): f(\theta x + (1-\theta)y) - [\theta f(x) + (1-\theta)f(y)] > \varepsilon$.
  - *Đầu ra:* `dict` JSON-serializable (`co_vi_pham`, `ket_luan`, `phan_vi_du`, `cac_buoc`).
  - *Giới hạn:* Lấy mẫu ngẫu nhiên không chứng minh được tính lồi, chỉ bác bỏ được khi có phản ví dụ.
- **`check_by_hessian(ham, ...)`:**
  - *Công thức:* Đối xứng hoá $H_{\text{sym}} = \frac{1}{2}(H + H^T)$, tính trị riêng bằng `np.linalg.eigvalsh`. PD ($\lambda_{\min} > \varepsilon$), PSD ($\lambda_{\min} \ge -\varepsilon$), bất định ($\exists \lambda_i > \varepsilon, \lambda_j < -\varepsilon$).
  - *Điều kiện biên:* Bỏ qua an toàn với hàm không $C^2$ (`ket_luan="khong_ap_dung_khong_c2"`).
- **`check_by_sylvester(ma_tran_h, epsilon=1e-9, n_toi_da=12)`:**
  - *Công thức:* PD $\iff \Delta_k > \varepsilon$ ($\forall k=1..n$); PSD $\iff \det(H_I) \ge -\varepsilon$ ($\forall \emptyset \neq I \subseteq \{1..n\}$).
  - *Oracle:* Phản ví dụ `[[0, 0], [0, -1]]` có $\Delta_1 = \Delta_2 = 0$ nhưng $I=\{2\} \implies \det=-1 < 0 \implies$ `khong_psd`.

## 3. Quy hoạch tuyến tính (`optim/lp.py`)
- **Bài toán:** $\min_x c^T x$ s.t. $A_{\text{ub}} x \le b_{\text{ub}}$, $A_{\text{eq}} x = b_{\text{eq}}$, $l \le x \le u$.
- **`check_feasible(..., tol=1e-7)`:** Kiểm tra $\max(A_{\text{ub}}x - b_{\text{ub}}) \le \text{tol}$, $\|A_{\text{eq}}x - b_{\text{eq}}\|_\infty \le \text{tol}$, và cận biến.
- **`solve_lp(..., solver="scipy" | "cvxopt")`:** Giải bằng `linprog(..., method="highs")` hoặc `cvxopt.solvers.lp` (kèm `drop_redundant_rows` và tự dự phòng `scipy`).
- **`to_standard_form` & `recover_from_standard`:** Chuyển về $\min c_{\text{std}}^T z + \text{const}$ s.t. $A_{\text{std}} z = b_{\text{std}}, z \ge 0$ bằng biến bù $s \ge 0$, tách biến tự do $x_j = x_j^+ - x_j^-$, và dịch cận.
- **Oracle:** Bài Nhà xuất bản $2 \times 2$ ra $x^* = (800, 0, 0, 600)$, chi phí `64 000` ở cả dạng tổng quát và dạng chuẩn.

## 4. Thuật toán lặp không ràng buộc (`optim/descent.py`)
- **Các phương pháp:** `gradient_descent_fixed`, `gradient_descent_diminishing`, `gradient_descent_backtracking` (Armijo), `gradient_descent_heavy_ball`, `gradient_descent_nesterov`, `newton_method` (dùng `np.linalg.solve`, điều chuẩn $(H + \tau I) \succ 0$ và Armijo).
- **Điều kiện dừng thống nhất:** $\|\nabla f(x^{(k)})\|_2 < \text{tol}$ hoặc `k >= max_iter`; trả về `OptResult`.
- **Oracle:** Newton hội tụ sau 1 bước trên toàn phương; Heavy-ball/Nesterov ít vòng lặp hơn GD trên $\kappa = 25$; Damped Newton hội tụ khi Newton thuần phân kỳ trên $\sqrt{1+x^2}$.

## 5. Nhân tử Lagrange (`optim/lagrange.py`)
- **Quy ước:** $L(x, \lambda) = f(x) + \lambda^T h(x)$.
- **Giải tích (`solve_lagrange_symbolic`):** SymPy giải $\nabla_x L = 0, h(x) = 0$.
- **Giải số (`solve_lagrange_numeric`):** Newton-Raphson trên hệ KKT bằng `np.linalg.solve`.
- **Oracle:** Bài mẫu $\min x^2 + y^2$ s.t. $x + y = 1$ cho $x^* = (1/2, 1/2), \lambda^* = -1, f^* = 1/2$; sai khác giải tích vs số $< 10^{-8}$.

## 6. Quy hoạch toàn phương & Thuật toán trên đa diện (`optim/qp.py`)
- **`polygon_to_halfspaces` & `in_polytope`:** Chuyển đa giác lồi thành $Gx \le h$ (tự chuẩn hoá ngược chiều kim đồng hồ).
- **`solve_qp` & `project_onto_polytope`:** Giải $\min \frac{1}{2}x^T P x + q^T x$ s.t. $Gx \le h, Ax = b$ qua `cvxopt.solvers.qp` hoặc `SLSQP`.
- **`projected_gradient_descent` & `frank_wolfe`:** Trả về `OptResult`; PGD chiếu qua `project_onto_polytope`, Frank–Wolfe giải LMO qua `solve_lp` và dừng theo FW gap $g_k < \text{tol}$.

## 7. Quy hoạch hình học (`optim/gp.py`)
- **`solve_gp`:** Đổi biến $y_i = \ln(x_i)$ đưa posynomial về $\text{logsumexp}(A y + b)$ (lồi) và monomial đẳng thức về $a^T y + b = 0$.
- **Oracle:** Hộp thể tích $V = 8$ cho $(w, h, d) = (2, 2, 2)$, diện tích $S^* = 24$.

## 8. Bài toán áp dụng thực tế (`Áp dụng thực tế/`) & Tự đặt đề (`optim/ml_logistic.py`)
- `bai_toan_nha_xuat_ban.py`: Tổng quát $m$ nguồn $\times$ $n$ đích.
- `vantai1.py`: Vận tải cân bằng & mở (tự thêm điểm thu giả / kho phát giả chi phí $0$).
- `vantai2-maucat.py`: Cắt thanh (liệt kê mẫu cắt tối đại, LP nới lỏng vs MILP, Integrality Gap).
- `thuyendao.py`: Con thuyền – Đảo (điểm đến đa giác lồi và khoảng cách giữa 2 miền lồi).
- `ml_logistic.py`:
  - **Bài tự đặt 1 (Cơ bản):** LP 2 biến $\max 3x_1 + 2x_2$ s.t. $x_1 + x_2 \le 4, 2x_1 + x_2 \le 6, x_1, x_2 \ge 0$ (nghiệm $(2, 2)$, $\max = 10$, vẽ miền chấp nhận `report/figures/lp_2d_feasible.png`).
  - **Bài tự đặt 2 (Ứng dụng ML):** Hồi quy Logistic chính quy hoá L2 ($\lambda = 0.1$) giải bằng `gradient_descent_backtracking` và `newton_method`, đối chiếu `scipy.optimize.minimize(method="Newton-CG")` (sai khác $< 10^{-5}$).
