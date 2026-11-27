# Nhật ký Prompt & Kiểm chứng AI – Chương 2

## [Ch2-01] Cài đặt đổi cơ sở và các phép toán Chương 2 (AI trả lời chưa tốt & sửa lỗi)
- **Mục tiêu:** Sinh bộ hàm Chương 2 (độc lập tuyến tính, hạng, chuẩn, đổi cơ sở, Gram–Schmidt, ánh xạ tuyến tính, chéo hóa trực giao, Sylvester & Cholesky) bằng NumPy/Python, không dùng sẵn `np.linalg.qr`, `np.linalg.eigh`, `np.linalg.cholesky`, `scipy.linalg.null_space`, `np.linalg.inv` trong hàm tự cài.
- **Prompt:**
  > "Vai trò: trợ giảng lập trình toán cho ML. Cài đặt các hàm Chương 2 (đổi cơ sở $(B^* \mid S^*) \to (I \mid A)$, Gram–Schmidt, Im/Ker, đổi cơ sở ánh xạ $A' = P^{-1} A P$, chéo hóa trực giao, Sylvester và Cholesky) bằng NumPy với kích thước tổng quát, không gọi sẵn hàm phân rã/nghịch đảo thư viện. Yêu cầu type hint, docstring nêu công thức và bắt lỗi biên (`ValueError`)."
- **Kết quả AI (ban đầu):** AI sinh đủ các hàm chính nhưng trong `change_linear_map_basis(A, P_cols)` vẫn gọi `np.linalg.inv(P)` để tính $P^{-1} A P$, và hàm `inner_product` bị thiếu docstring.
- **Kiểm chứng:** Rà soát mã nguồn đối chiếu với ràng buộc của `spec.md` → phát hiện vi phạm ràng buộc không dùng hàm nghịch đảo có sẵn.
- **Nguyên nhân:** Prompt liệt kê nhiều hàm cùng lúc nên AI dùng nhanh `np.linalg.inv` ở hàm phụ mà không tái sử dụng bộ giải Gauss–Jordan tự viết (`_solve_linear_system_gauss`).
- **Prompt sửa lỗi:**
  > "Trong `change_linear_map_basis`, bỏ `np.linalg.inv(P)` và dùng lại `_solve_linear_system_gauss(P, M @ P)` để giải $P A' = A P$; đồng thời bổ sung docstring nêu công thức cho `inner_product`."
- **Kết quả cuối:** Đã loại bỏ `np.linalg.inv`, toàn bộ `test_vector_spaces.py` pass với sai số $< 10^{-7}$ so với oracle.
- **Bài học:** Luôn kiểm tra lại mã AI sinh ra xem có lén dùng hàm thư viện bị cấm (`inv`, `qr`, `eigh`, `cholesky`) hay bỏ sót docstring/xử lý biên không.

## [Ch2-02] Bổ sung tích vô hướng, vết, đa thức đặc trưng, không gian riêng & PCA
- **Mục tiêu:** Hoàn thiện các phần còn thiếu theo đề cương bài giảng (tích vô hướng có ma trận trọng số $G$, vết ma trận, đa thức đặc trưng, không gian riêng $N_\lambda$, ma trận ánh xạ trong cặp cơ sở $(B_{\text{in}}, B_{\text{out}})$ và bài ứng dụng ML PCA từ đầu) kèm test đối chiếu oracle.
- **Prompt:**
  > "Đối chiếu `vector_spaces.py` với toàn bộ đề mẫu và bài tự đặt Chương 2. Bổ sung `inner_product`, `matrix_trace`, `characteristic_poly_coeffs`, `eigenspace_basis`, `linear_map_matrix_between_bases` và `pca_from_scratch`. Viết unit test đối chiếu trực tiếp với `np.linalg.qr`, `np.linalg.eigh`, `np.linalg.cholesky` và `scipy.linalg.null_space`."
- **Kết quả AI:** Sinh đầy đủ các hàm mới và test đối chiếu cho bài mẫu Gram–Schmidt, chéo hóa ma trận $B$ $3\times 3$, ánh xạ đạo hàm trên $P_2[x]$ và PCA.
- **Kiểm chứng:** Chạy `pytest` kiểm tra lại tất cả hàm và đối chiếu kết quả số cho ví dụ PCA 4 điểm trong $\mathbb{R}^3$ ($\lambda_1 = 4, \lambda_2 = 8/3$) với `np.linalg.eigh` → **ĐẠT**.
- **Bài học:** Khi kiểm chứng PCA hoặc chéo hóa, cần so sánh không gian con chiếu ($Q Q^T$) hoặc trị riêng thay vì so sánh trực tiếp từng cột vector riêng vì vector riêng có thể sai khác dấu.
