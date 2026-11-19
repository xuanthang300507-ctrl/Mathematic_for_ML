# Phân tích & Bài tập – Chương 2: Không gian vector, Ánh xạ tuyến tính

## 1. Đề mẫu bài giảng & Biến thể tổng quát
1. **Gram–Schmidt trên hệ $\{(1,1,1), (1,1,0), (0,1,1)\}$ trong $\mathbb{R}^3$:**
   - Chuẩn hóa lần lượt từng vector sau khi trừ hình chiếu lên các vector trực chuẩn trước đó.
   - Biến thể: mở rộng hàm sang bộ vector $m$ chiều bất kỳ (`2x2`, `3x3`, `4x4`,...) và kiểm tra $Q^T Q = I$.
2. **Ánh xạ tuyến tính $f: \mathbb{R}^3 \to \mathbb{R}^4$, $f(x,y,z) = (2x, x+y, x-y, x+z)$:**
   - Ma trận trong cơ sở chính tắc (cột):
     $$M = \begin{pmatrix} 2 & 0 & 0 \\ 1 & 1 & 0 \\ 1 & -1 & 0 \\ 1 & 0 & 1 \end{pmatrix}$$
   - Hạng của $M$ bằng $3$, nên $\dim \operatorname{Im} f = 3$, $\dim \operatorname{Ker} f = 3 - 3 = 0$ ($\operatorname{Ker} f = \{0\}$), thỏa mãn $\dim \operatorname{Im} f + \dim \operatorname{Ker} f = 3$.
3. **Chéo hóa trực giao $B = \begin{pmatrix} 3 & -2 & 0 \\ -2 & 3 & 0 \\ 0 & 0 & 5 \end{pmatrix}$:**
   - Trị riêng của $B$: $\lambda_1 = 1$, $\lambda_2 = 5$ (bội 2), tổng trị riêng $= 1 + 5 + 5 = 11 = \operatorname{tr}(B)$, tích trị riêng $= 25 = \det(B)$.
   - Vì $B$ đối xứng thực, tồn tại ma trận trực giao $P$ ($P^T P = I$) sao cho $P^T B P = \operatorname{diag}(1, 5, 5)$.

## 2. Tự đặt đề (Có dữ liệu cụ thể & Đáp án đối chiếu)

### Bài tự đặt 1 (Cơ bản – Không gian đa thức / Ánh xạ đạo hàm trên $P_2[x]$)
- **Đề bài:** Trên không gian vector $P_2[x]$ các đa thức bậc $\le 2$ với cơ sở $\{1, x, x^2\}$ (tương ứng tọa độ trong $\mathbb{R}^3$), xét ánh xạ tuyến tính $D(p(x)) = p'(x)$. Tìm ma trận biểu diễn $A_D$, cơ sở của $\operatorname{Im} D$, cơ sở của $\operatorname{Ker} D$, và kiểm tra định lý hạng – vô hiệu.
- **Dữ liệu & Đáp án:**
  - $D(1) = 0$, $D(x) = 1$, $D(x^2) = 2x \implies A_D = \begin{pmatrix} 0 & 1 & 0 \\ 0 & 0 & 2 \\ 0 & 0 & 0 \end{pmatrix}$.
  - Cơ sở $\operatorname{Im} D$: $\{(1, 0, 0)^T, (0, 1, 0)^T\}$ (tương ứng $\{1, x\}$), $\dim \operatorname{Im} D = 2$.
  - Cơ sở $\operatorname{Ker} D$: $\{(1, 0, 0)^T\}$ (tương ứng đa thức hằng $c$), $\dim \operatorname{Ker} D = 1$.
  - Kiểm tra: $\dim \operatorname{Im} D + \dim \operatorname{Ker} D = 2 + 1 = 3 = \dim P_2[x]$.

### Bài tự đặt 2 (Ứng dụng ML – PCA từ đầu trên dữ liệu 3 chiều)
- **Đề bài:** Cho $4$ mẫu dữ liệu trong $\mathbb{R}^3$:
  $x_1 = (2, 0, 1),\, x_2 = (0, 2, -1),\, x_3 = (-2, 0, -1),\, x_4 = (0, -2, 1)$.
  Thực hiện PCA từ đầu: trừ trung bình, lập ma trận hiệp phương sai $\Sigma$, chéo hóa trực giao $\Sigma = P \Lambda P^T$, và chiếu dữ liệu lên $k = 2$ thành phần chính.
- **Dữ liệu & Đáp án:**
  - Trung bình mẫu $\bar{x} = (0, 0, 0)^T$.
  - Ma trận hiệp phương sai $\Sigma = \frac{1}{3} X^T X$ đối xứng bán xác định dương; tổng phương sai bằng $\operatorname{tr}(\Sigma)$ và khớp tổng các phương sai thành phần khi chiếu lên toàn không gian.
  - Chiếu lên $k = 2$ thành phần chính thu được ma trận tọa độ kích thước `(4, 2)` và bộ vector trực chuẩn `components` kích thước `(3, 2)` thỏa $P_k^T P_k = I_2$.

## 3. Trả lời câu hỏi phản biện
1. **Gram–Schmidt cổ điển mất tính trực giao khi nào và nhận biết ra sao?**
   - Khi các vector đầu vào gần phụ thuộc tuyến tính hoặc số chiều lớn khiến phép trừ $v - \operatorname{proj}$ triệt tiêu chữ số có nghĩa (cancellation error). Nhận biết bằng cách kiểm tra $\|Q^T Q - I\|$ lớn hơn ngưỡng kỳ vọng (ví dụ $> 10^{-8}$) hoặc chuẩn phần dư quá nhỏ.
2. **Vì sao ma trận đối xứng thực luôn chéo hóa trực giao được?**
   - Theo định lý phổ (spectral theorem) cho ma trận đối xứng thực $A \in \mathbb{R}^{n \times n}$, mọi trị riêng đều thực và các vector riêng ứng với các trị riêng phân biệt tự động trực giao nhau; các không gian riêng có số chiều hình học bằng số chiều đại số nên luôn chọn được hệ $n$ vector riêng trực chuẩn làm các cột của ma trận trực giao $P$.
3. **AI có nhầm giữa $P(B \to S)$ và $P(S \to B)$ không?**
   - Có thể nhầm nếu không định nghĩa rõ chiều biến đổi tọa độ: cần phân biệt rõ ma trận cột của cơ sở mới biểu diễn trong cơ sở cũ với ma trận biến đổi tọa độ $[u]_{\text{mới}} = M [u]_{\text{cũ}}$, nên luôn viết test đối chiếu trực tiếp trên vector tọa độ cụ thể.