# Prompt Log tiêu biểu – Chương 2

## [Ch2-01] Khai triển Cholesky cho ma trận đối xứng xác định dương
- **Mục tiêu:** Sinh hàm `cholesky_decompose` tự cài vòng lặp cho kích thước tổng quát `n x n`.
- **Prompt (lần 1 – chưa tốt):** "Viết hàm Cholesky bằng NumPy cho ma trận xác định dương."
- **Kết quả AI lần 1:** AI trả về một wrapper gọi thẳng `np.linalg.cholesky(A)` — vi phạm ràng buộc tự cài đặt thuật toán và không kiểm tra điều kiện xác định dương bằng định thức con chính.
- **Kiểm chứng:** Thất bại yêu cầu tự cài đặt & kiểm tra đầu vào.
- **Prompt sửa lỗi (lần 2):** "Không dùng `np.linalg.cholesky`. Hãy viết hàm tự cài `L` tam giác dưới sao cho `A = L @ L.T` (hoặc `L @ L.H`), kèm kiểm tra ma trận vuông và xác định dương bằng tiêu chuẩn Sylvester, có type hint và docstring."
- **Kết quả cuối:** Đạt; khớp `np.linalg.cholesky` với sai số `< 1e-8` trên nhiều kích thước `2x2`, `3x3`, `4x4`.
- **Bài học:** Luôn liệt kê rõ hàm thư viện bị cấm và yêu cầu thuật toán lõi ngay trong prompt đầu tiên.

## [Ch2-02] Tìm cơ sở không gian nhân Ker(A) và Im(A) từ ma trận ánh xạ tuyến tính
- **Mục tiêu:** Tìm cơ sở ảnh và cơ sở nhân của ánh xạ tuyến tính `R^n -> R^m`.
- **Prompt:** "Cho ma trận `A` kích thước `(m, n)`, hãy viết hàm tìm cơ sở của không gian ảnh và không gian nhân bằng biến đổi hàng RREF để kiểm tra `dim(Im) + dim(Ker) = n`."
- **Kiểm chứng:** Khớp `scipy.linalg.null_space` về số chiều không gian nhân và thỏa `A @ ker_basis ≈ 0`.
- **Bài học:** Kiểm tra chặt chỉ số cột tự do (`free_cols`) và cột cơ sở (`pivot_cols`) để không bị lệch chỉ số khi `rank == n` hoặc `rank == 0`.