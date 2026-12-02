# Spec: Chương 2 – Không gian vector, Ánh xạ tuyến tính, Chéo hóa trực giao & Cholesky
> **Ghi chú quy ước đổi cơ sở:** Thuật toán biến đổi hàng trên ma trận ghép $(B^* \mid S^*) \to (I \mid A)$ trả về ma trận $A$ thỏa mãn hệ thức tọa độ $[u]_B = A \cdot [u]_S$ (với $B^*, S^*$ là ma trận cột biểu diễn các vector cơ sở $B$ và $S$ trong cùng hệ quy chiếu chuẩn). Khi vấn đáp hoặc đối chiếu với tài liệu khác, cần nêu rõ chiều biến đổi của $[u]_B = A \cdot [u]_S$ để tránh nhầm lẫn ký hiệu $P(B \to S)$ và $P(S \to B)$.
## 1. Mục tiêu
Cài đặt đầy đủ các nội dung trọng tâm Chương 2 bằng Python/NumPy/SciPy/Matplotlib cho kích thước/số chiều tổng quát (không hardcode một kích thước cố định):
1. Độc lập tuyến tính, hạng hệ vector, trích cơ sở, số chiều.
2. Chuẩn vector ($\ell_2, \ell_\infty, \ell_p$), chuẩn Frobenius, vẽ hình cầu đơn vị trong $\mathbb{R}^2$.
3. Đổi cơ sở: tìm ma trận chuyển $P(B \to S)$ qua $(B^* \mid S^*) \to (I \mid A)$ và kiểm tra $[u]_B = A [u]_S$.
4. Trực chuẩn hóa Gram–Schmidt, kiểm tra $Q^T Q = I$ và không gian sinh.
5. Ánh xạ tuyến tính: ma trận theo cơ sở chính tắc, cơ sở $\text{Im} f$ và $\text{Ker} f$, kiểm tra $\dim \text{Im} f + \dim \text{Ker} f = n$, đổi cơ sở $A' = P^{-1} A P$.
6. Trị riêng, vector riêng, chéo hóa trực giao ma trận đối xứng ($P^{-1} A P = D$) và lũy thừa $A^k = P D^k P^{-1}$.
7. Kiểm tra xác định dương bằng tiêu chuẩn Sylvester và tự cài khai triển Cholesky $A = L L^H$.

## 2. Ràng buộc & Biên
- Không dùng sẵn `np.linalg.qr`, `np.linalg.cholesky`, `np.linalg.eigh`, `scipy.linalg.null_space` bên trong hàm tự cài (chỉ dùng ở phần kiểm chứng/test).
- Ép kiểu `float64` / `complex128` rõ ràng; không làm thay đổi dữ liệu đầu vào tại chỗ.
- `orthogonal_diagonalize_symmetric(A, tol)` nhận ma trận đối xứng thực hữu hạn. Hàm dùng phép quay Jacobi và trả về $(P,D)$ với $P^T P \approx I$, $PDP^T \approx A$, các trị riêng trên đường chéo $D$ theo thứ tự tăng dần. Dung sai dương `tol` tính theo phần tử lớn nhất của $A$ về trị tuyệt đối.
- Báo lỗi rõ ràng (`ValueError`) khi: kích thước không tương thích, hệ phụ thuộc tuyến tính khi đòi cơ sở/trực chuẩn hóa, ma trận không vuông khi yêu cầu ma trận vuông, hoặc ma trận không xác định dương khi khai triển Cholesky.

## 3. Oracle kiểm chứng
- Gram–Schmidt: $Q^T Q \approx I$, không gian sinh tương đương `np.linalg.qr`.
- Đổi cơ sở: $[u]_B \approx P(B \to S) [u]_S$ (với các vector tọa độ viết trong cơ sở $S$, kiểm tra tính nhất quán giữa tọa độ trong cơ sở $B$ và cơ sở $S$).
- Ánh xạ tuyến tính: $\dim \text{Im} f + \dim \text{Ker} f = \dim V$; $A v \in \text{Im} f$; $A u \approx 0$ với $u \in \text{Ker} f$.
- Chéo hóa trực giao & Cholesky: $A v_i \approx \lambda_i v_i$, $\text{tr}(A) \approx \sum \lambda_i$, $\det(A) \approx \prod \lambda_i$, $L L^H \approx A$, đối chiếu `np.linalg.eigh` và `np.linalg.cholesky`.
- Kiểm tra hồi quy với hai trị riêng $1$ và $1+5\cdot10^{-7}$, có phép đổi cơ sở trực giao và với hai thang đo. Đối chiếu phổ với `np.linalg.eigvalsh` và kiểm tra tái tạo $A$.

## 4. Definition of Done (DoD)
- Đầy đủ type hint và docstring giải thích công thức toán.
- Chạy `pytest` pass toàn bộ test thường, test tham số nhiều kích thước (`2x2`, `3x3`, `4x4`,...) và test biên.
- Có `prompts.md` (tối thiểu 2 prompt, có lỗi AI) và `analysis.md` (kèm bài mẫu, biến thể, 2 bài tự đặt có dữ liệu/đáp án, và 3 câu hỏi phản biện).
