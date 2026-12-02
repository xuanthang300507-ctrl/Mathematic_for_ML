# TÀI LIỆU PROMPT – CHƯƠNG 3: GIẢI TÍCH MA TRẬN
## 1. Prompt chính
Xây dựng chương trình Python cho Chương 3: Giải tích ma trận (Matrix Calculus) trong môn Toán học cho Máy học (Mathematics for Machine Learning).
Chương trình cần minh họa các khái niệm, công thức và phép tính quan trọng liên quan đến giải tích ma trận bằng ngôn ngữ Python.
## 2. Yêu cầu kỹ thuật
- Sử dụng Python làm ngôn ngữ lập trình chính.
- Sử dụng thư viện NumPy để thực hiện các phép tính số học và phép toán ma trận.
- Sử dụng Matplotlib để vẽ biểu đồ và trực quan hóa kết quả.
- Tổ chức mã nguồn thành các hàm riêng biệt để dễ quản lý.
- Bổ sung chú thích để giải thích những phép tính quan trọng trong chương trình.
## 3. Các nội dung cần thực hiện
Xây dựng các chức năng sau:
1. Tính Gradient bằng phương pháp số (Numerical Gradient).
2. Tính Gradient giải tích (Analytical Gradient).
3. Xây dựng ma trận Jacobian (Jacobian Matrix).
4. Tính ma trận Hessian bằng phương pháp số (Numerical Hessian).
5. Tính ma trận Hessian giải tích (Analytical Hessian).
6. Khai triển Taylor bậc nhất (First-order Taylor Approximation).
7. Khai triển Taylor bậc hai (Second-order Taylor Approximation).
8. Trực quan hóa sai số xấp xỉ Taylor.
9. Xây dựng các bài toán cơ bản về giải tích ma trận.
10. Minh họa ứng dụng trong bài toán Hồi quy tuyến tính (Linear Regression).
## 4. Kiểm thử và xác minh kết quả
- Chạy thử chương trình Python sau khi hoàn thành.
- Hiển thị các kết quả tính toán Loss, Gradient, Hessian và Eigenvalues.
- So sánh kết quả tính bằng phương pháp số và phương pháp giải tích khi phù hợp.
- Trực quan hóa sai số xấp xỉ Taylor bằng thư viện Matplotlib.
- Kiểm tra chương trình hoạt động chính xác và không phát sinh lỗi.
## 5. Kết quả mong đợi
Chương trình sau khi hoàn thành cần cung cấp:
- Kết quả các phép tính số học.
- Giá trị Gradient và ma trận Hessian.
- Kết quả tính toán ma trận Jacobian.
- Kết quả khai triển Taylor.
- Biểu đồ thể hiện sai số xấp xỉ.
- Ví dụ minh họa giải tích ma trận trong bài toán học máy cơ bản.
## 6. Sản phẩm cuối cùng
Lưu toàn bộ mã nguồn chương trình trong tệp:
"chapter3_matrix_calculus.py"
Chương trình cần có cấu trúc rõ ràng, dễ hiểu, có khả năng chạy lại và phù hợp với mục đích học tập, nghiên cứu và trình bày học thuật.

## Prompt kiểm chứng ngày 2026-11-30

> sửa lỗi Chương 2 và bổ sung kiểm chứng Chương 3, 5

- Đối chiếu tám công thức gradient với sai phân trung tâm và hai quy tắc đạo hàm với kết quả tính tay. Kiểm thử định thức gồm cả ma trận suy biến.
- Hàm bậc hai dùng trước đây có sai số cắt cụt của sai phân trung tâm bằng không. Đổi sang hàm bậc ba để kiểm tra sai số giảm gần bốn lần khi giảm một nửa bước.
- Lần chạy Chương 2 và 3 đạt 45 test. Hai hình gradient và Taylor được tạo từ mã nguồn và gắn vào [báo cáo Chương 3](ket_qua_bai_tap.md).
