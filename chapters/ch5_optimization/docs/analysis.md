# Phân tích kết quả & Phản biện – Chương 5: Các bài toán tối ưu

## 1. Phân tích kết quả thực nghiệm (từ `report/results.md`)

1. **Kiểm tra tính lồi (`optim/convexity.py`):**
   - Trên cả **7 hàm** (`x1^2+x2^2`, `x1*x2`, `exp(x)`, `x^4`, `(x1+x2)^2`, `|x|`, `sin(x)`), phương pháp định nghĩa Jensen (200 mẫu) và Hessian trị riêng (100 mẫu) đều khớp hoàn toàn với lý thuyết.
   - Với `|x|`, định nghĩa Jensen đạt (nhờ bất đẳng thức tam giác), trong khi tiêu chuẩn Hessian tự động bỏ qua (`khong_ap_dung_khong_c2`) vì hàm không khả vi tại $x=0$.
   - Tiêu chuẩn Sylvester kiểm chứng đúng phản ví dụ $H = [[0, 0], [0, -1]]$: các định thức con chính dẫn đầu $\Delta_1 = \Delta_2 = 0$, nhưng con chính $I = \{2\}$ có $\det(H_{\{2\}}) = -1 < 0 \implies$ **không PSD**.

2. **Quy hoạch tuyến tính & Bài toán thực tế:**
   - **Bài Nhà xuất bản:** Cả dạng tổng quát và dạng chuẩn ($Az = b, z \ge 0$ sau `to_standard_form`) đều cho $x^* = (800, 0, 0, 600)$, chi phí **64 000**, qua `check_feasible` với sai số `0.00e+00`.
   - **Bài Vận tải:** Bài mở dư cung (`1800 > 1400`) tự động thêm `Diem_thu_gia = 400` đơn giá `0` cho đúng chi phí `64 000` bằng với dạng cân bằng.
   - **Bài Cắt thanh (`L=10, l=[4,3,2], d=[11,13,7]`):** Liệt kê được 8 mẫu cắt tối đại; LP nới lỏng cho $Z_{\text{LP}}^* = 97/10 = 9.7$ (không nguyên), còn `milp` cho $Z_{\text{MILP}}^* = 10$ (nguyên), thỏa mãn $Z_{\text{LP}}^* \le \lceil Z_{\text{LP}}^* \rceil \le Z_{\text{MILP}}^*$ với Integrality Gap = `3.0928%`.

3. **So sánh tốc độ hội tụ các thuật toán lặp (trên $\kappa = 25$):**
   - GD bước cố định ($\alpha = 0.05$) cần **266** vòng lặp do dao động zig-zag theo phương có độ cong lớn.
   - Heavy-ball và Nesterov ($\beta = 0.7$) giảm mạnh xuống còn **59** và **60** vòng lặp nhờ thành phần quán tính triệt tiêu dao động ngang.
   - Newton hội tụ sau đúng **1** vòng lặp vì bài toán là hàm toàn phương lồi chặt (mô hình Taylor bậc 2 khớp chính xác hàm gốc).

4. **Lagrange, QP (PGD vs Frank–Wolfe) & GP:**
   - Newton-KKT khớp nghiệm giải tích SymPy với sai khác `0.00e+00 < 1e-8` sau 1 bước.
   - Trên tam giác $(0,0)-(2,0)-(0,2)$, `solve_qp`, `projected_gradient_descent` (21 bước) và `frank_wolfe` (2 bước) đều hội tụ về $(1.5, 0.5)$ và nằm trong đa diện (`in_polytope=True`).
   - Đổi biến log cho bài toán hình hộp $V=8$ đưa bài toán không lồi về Log-Sum-Exp lồi, cho kích thước $(2, 2, 2)$ và $S^* = 24$.

5. **Bài tự đặt Chương 5 (`optim/ml_logistic.py` & `report/figures/`):**
   - **Bài tự đặt 1 (Cơ bản – LP 2 biến):** $\max 3x_1 + 2x_2$ s.t. $x_1 + x_2 \le 4, 2x_1 + x_2 \le 6, x_1, x_2 \ge 0$ cho nghiệm $x^* = (2, 2)$, giá trị tối ưu $10$, vẽ vùng chấp nhận tại `report/figures/lp_2d_feasible.png`.
   - **Bài tự đặt 2 (Ứng dụng ML – Hồi quy Logistic chính quy hoá L2):** Trên 8 mẫu 2D với $\lambda = 0.1$, Hessian luôn xác định dương ($H = \frac{1}{m}X^T \text{diag}(p(1-p)) X + \lambda I \succ 0$); cả `gradient_descent_backtracking` và `newton_method` đều hội tụ khớp `scipy.optimize.minimize(method="Newton-CG")` với sai khác $< 10^{-5}$, trong đó Newton hội tụ nhanh hơn đáng kể về số vòng lặp (`report/figures/logistic_l2_loss.png`).
   - Đã xuất bổ sung đồ thị đường đồng mức và quỹ đạo hội tụ trên $\kappa = 25$ tại `report/figures/contour_trajectories.png`.

---

## 2. Trả lời các câu hỏi phản biện của Chương 5

1. **Vì sao với hàm lồi mọi cực tiểu địa phương đều là cực tiểu toàn cục?**
   - *Chứng minh phản chứng:* Giả sử $x^*$ là cực tiểu địa phương nhưng không toàn cục, tức tồn tại $y \in D$ sao cho $f(y) < f(x^*)$. Xét điểm $z_\theta = (1 - \theta) x^* + \theta y$ với $\theta \in (0, 1]$ đủ nhỏ để $z_\theta$ nằm trong lân cận của $x^*$. Do $f$ lồi, $f(z_\theta) \le (1-\theta) f(x^*) + \theta f(y) < f(x^*)$, mâu thuẫn với giả thiết $x^*$ là cực tiểu địa phương.

2. **Newton hội tụ nhanh hơn Gradient Descent nhưng đắt ở đâu?**
   - Mỗi bước của GD chỉ cần tính gradient $\nabla f(x)$ với chi phí $\mathcal{O}(n)$ bộ nhớ và thời gian.
   - Ngược lại, Newton phải tính và lưu toàn bộ ma trận Hessian $\nabla^2 f(x) \in \mathbb{R}^{n \times n}$ ($\mathcal{O}(n^2)$ bộ nhớ) và giải hệ tuyến tính $H d = -g$ có chi phí $\mathcal{O}(n^3)$. Khi số chiều $n$ lớn (ví dụ mạng nơ-ron hàng triệu tham số), $\mathcal{O}(n^3)$ là bất khả thi. Ngoài ra, nếu $H$ không xác định dương hoặc khởi tạo xa nghiệm, Newton thuần có thể phân kỳ.

3. **Bài vận tải mở khác bài vận tải cân bằng ở điểm nào và xử lý ra sao?**
   - Bài vận tải cân bằng có $\sum_i a_i = \sum_j b_j$, mọi kho xuất hết hàng và mọi điểm thu nhận đủ nhu cầu.
   - Bài vận tải mở có $\sum_i a_i \ne \sum_j b_j$. Để đưa về dạng cân bằng chuẩn (giữ nguyên cấu trúc đơn mô-đun):
     - Nếu dư cung ($\sum a_i > \sum b_j$): thêm 1 **điểm thu giả** có nhu cầu $\sum a_i - \sum b_j$ và đơn giá vận chuyển $c = 0$.
     - Nếu thiếu cung ($\sum a_i < \sum b_j$): thêm 1 **kho phát giả** có nguồn cung $\sum b_j - \sum a_i$ và đơn giá $c = 0$ (lượng hàng từ kho giả biểu thị phần nhu cầu chưa được đáp ứng).

4. **Vì sao lấy mẫu ngẫu nhiên chỉ bác bỏ được tính lồi chứ không chứng minh được tính lồi?**
   - Định nghĩa lồi đòi hỏi bất đẳng thức Jensen đúng với **mọi** $x, y \in D$ và $\theta \in [0, 1]$ (tập vô hạn điểm). Một tập mẫu hữu hạn dù lớn vẫn có thể bỏ sót vùng vi phạm hẹp (ví dụ hàm chỉ lõm trên một khoảng rất nhỏ); do đó không thấy vi phạm chỉ có nghĩa là "chưa bác bỏ được", còn chỉ cần 1 phản ví dụ là đủ kết luận hàm không lồi.
