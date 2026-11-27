# Phân tích & Bài tập – Chương 2: Không gian vector, Ánh xạ tuyến tính

## 1. Đề mẫu từ bài giảng & Biến thể tổng quát

1. **Trực chuẩn hóa hệ $\{(1, 1, 1), (1, 1, 0), (0, 1, 1)\}$ trong $\mathbb{R}^3$ bằng Gram–Schmidt:**
   - Trừ lần lượt thành phần hình chiếu lên các vector trực chuẩn trước đó rồi chuẩn hóa theo chuẩn $\ell_2$, thu được hệ trực chuẩn thỏa mãn $Q^T Q = I_3$ và giữ nguyên không gian sinh (đối chiếu với `np.linalg.qr`).
   - Biến thể: mở rộng cho hệ vector độc lập tuyến tính nhiều kích thước (`2x2`, `3x3`, `4x4`,...) và tích vô hướng (`inner_product` với chuẩn Euclid hoặc ma trận trọng số xác định dương $G$).

2. **Tìm ma trận chuyển giữa hai cơ sở của $\mathbb{R}^3$ (hoặc $\mathbb{R}^4$) và tọa độ vector trong cơ sở mới:**
   - Với cơ sở mới $B$ (các cột $b_1, b_2, b_3 \in \mathbb{R}^3$) và cơ sở $S$ (ví dụ cơ sở chuẩn $I_3$), biến đổi hàng trên ma trận ghép $(B^* \mid S^*) \to (I \mid A)$ tìm ma trận chuyển thỏa mãn $[u]_B = A \cdot [u]_S$, đối chiếu trực tiếp với nghiệm hệ tuyến tính.

3. **Ánh xạ tuyến tính $f: \mathbb{R}^3 \to \mathbb{R}^4$, $f(x, y, z) = (2x, x + y, x - y, x + z)$:**
   - Lập ma trận chính tắc theo cột (`linear_map_standard_matrix`):
     $$M = \begin{pmatrix} 2 & 0 & 0 \\ 1 & 1 & 0 \\ 1 & -1 & 0 \\ 1 & 0 & 1 \end{pmatrix}$$
   - $\text{rank}(M) = 3 \implies \dim \text{Im} f = 3$, $\dim \text{Ker} f = 0$, thỏa mãn $\dim \text{Im} f + \dim \text{Ker} f = 3$.
   - Hỗ trợ đổi cơ sở tự đồng cấu $A' = P^{-1} A P$ (`change_linear_map_basis`) và ma trận trong cặp cơ sở $(B_{\text{in}}, B_{\text{out}})$ (`linear_map_matrix_between_bases`).

4. **Trị riêng, vector riêng và chéo hóa trực giao ma trận $B = \begin{pmatrix} 3 & -2 & 0 \\ -2 & 3 & 0 \\ 0 & 0 & 5 \end{pmatrix}$:**
   - Đa thức đặc trưng (`characteristic_poly_coeffs`) cho trị riêng $\lambda_1 = 1$ (bội $1$) và $\lambda_2 = 5$ (bội $2$), không gian riêng $N_\lambda = \text{Ker}(B - \lambda I)$ (`eigenspace_basis`).
   - Kiểm chứng: tổng trị riêng $1 + 5 + 5 = 11 = \text{tr}(B)$ (`matrix_trace`), tích trị riêng $1 \cdot 5 \cdot 5 = 25 = \det(B)$, và $B v = \lambda v$.
   - Chéo hóa trực giao (`orthogonal_diagonalize_symmetric`) cho $P^T P = I_3$ và $P^T B P = D = \text{diag}(1, 5, 5)$, hỗ trợ tính lũy thừa $B^k = P D^k P^T$ (`matrix_power_via_diag`).

5. **Xét tính xác định dương của các ma trận đối xứng $2\times 2$ và $3\times 3$:**
   - **Ma trận $2\times 2$:** $\begin{pmatrix} 5 & 2 \\ 2 & 2 \end{pmatrix}$ có định thức con chính $\Delta_1 = 5 > 0$ và $\Delta_2 = 6 > 0 \implies$ xác định dương theo tiêu chuẩn Sylvester (`is_positive_definite_sylvester`), khai triển được Cholesky $A = L L^H$ (`cholesky_decompose`).
   - **Ma trận $3\times 3$:** $\begin{pmatrix} 2 & 1 & 0 \\ 1 & 2 & 0 \\ 0 & 0 & -1 \end{pmatrix}$ có $\Delta_1 = 2 > 0$, $\Delta_2 = 3 > 0$, nhưng $\Delta_3 = -3 < 0 \implies$ không xác định dương và báo lỗi khi khai triển Cholesky.

## 2. Tự đặt đề (Có dữ liệu cụ thể & Đáp án đối chiếu)

### Bài tự đặt 1 (Cơ bản – Không gian đa thức & Ánh xạ đạo hàm trên $P_2[x]$)
- **Đề bài:** Trên không gian đa thức bậc $\le 2$ ($P_2[x]$) với cơ sở $\{1, x, x^2\}$, xét ánh xạ đạo hàm $D(p(x)) = p'(x)$. Tìm ma trận biểu diễn $A_D$, cơ sở $\text{Im} D$, cơ sở $\text{Ker} D$, kiểm tra định lý hạng – vô hiệu và ma trận trong cặp cơ sở mới.
- **Dữ liệu & Đáp án:** $D(1) = 0$, $D(x) = 1$, $D(x^2) = 2x$; $\dim \text{Im} D = 2$, $\dim \text{Ker} D = 1$, tổng bằng $3$.

### Bài tự đặt 2 (Ứng dụng ML – PCA từ đầu trên dữ liệu 3 chiều)
- **Đề bài:** Cho $4$ mẫu trong $\mathbb{R}^3$: $(2, 0, 1)$, $(0, 2, -1)$, $(-2, 0, -1)$, $(0, -2, 1)$. Thực hiện PCA từ đầu (`pca_from_scratch`): trừ trung bình, lập ma trận hiệp phương sai đối xứng bán xác định dương, chéo hóa trực giao và chiếu lên $k = 2$ thành phần chính.
- **Dữ liệu & Đáp án:**
  - Trung bình mẫu: $(0, 0, 0)^T$.
  - Ma trận hiệp phương sai mẫu (chia $n - 1 = 3$): $\Sigma = \begin{pmatrix} 8/3 & 0 & 4/3 \\ 0 & 8/3 & -4/3 \\ 4/3 & -4/3 & 4/3 \end{pmatrix}$.
  - Hai giá trị riêng lớn nhất (phương sai giải thích): $\lambda_1 = 4$, $\lambda_2 = 8/3 \approx 2.6667$ (trị riêng thứ ba $\lambda_3 = 0$).
  - Các thành phần chính trực chuẩn `components` shape `(3, 2)` ứng với $\left(\frac{1}{\sqrt{3}}, -\frac{1}{\sqrt{3}}, \frac{1}{\sqrt{3}}\right)^T$ và $\left(\frac{1}{\sqrt{2}}, \frac{1}{\sqrt{2}}, 0\right)^T$ (có thể sai khác dấu).
  - Tọa độ chiếu `X_proj` shape `(4, 2)`: $(\pm\sqrt{3}, \pm\sqrt{2})$ (cụ thể các hàng có độ lớn lần lượt là $\sqrt{3} \approx 1.7321$ và $\sqrt{2} \approx 1.4142$), đối chiếu khớp `np.linalg.eigh`.

## 3. Tổng hợp đối chiếu & Câu hỏi phản biện
- **Oracle kiểm chứng:** đối chiếu $Q^T Q = I$ với `np.linalg.qr`, hạt nhân với `scipy.linalg.null_space`, trị riêng/chéo hóa với `np.linalg.eigh`, Cholesky với `np.linalg.cholesky`, cùng $A v = \lambda v$, $\text{tr}(A)$, $\det(A)$ và $A^k$.
- **Gram–Schmidt mất trực giao khi nào?** Khi hệ vector gần phụ thuộc tuyến tính hoặc số chiều lớn gây triệt tiêu chữ số có nghĩa; nhận biết qua $\|Q^T Q - I\|$ lớn hơn ngưỡng hoặc phần dư quá nhỏ.
- **Vì sao ma trận đối xứng thực luôn chéo hóa trực giao được?** Trị riêng luôn thực, vector riêng của các trị riêng khác nhau trực giao nhau, và tổng số chiều không gian riêng đủ $n$ để tạo cơ sở trực chuẩn.
- **Tránh nhầm lẫn đổi cơ sở ra sao?** Phân biệt rõ ma trận biểu diễn cơ sở với ma trận chuyển tọa độ $[u]_B = A \cdot [u]_S$ và cặp cơ sở $(B_{\text{in}}, B_{\text{out}})$, luôn kiểm chứng bằng phép nhân tọa độ trực tiếp.

