# Nhật ký Prompt & Kiểm chứng AI – Chương 2

## Prompt 1: Cài đặt đổi cơ sở, Gram–Schmidt, ánh xạ tuyến tính, chéo hóa trực giao & Cholesky
- **Mục tiêu prompt:** Yêu cầu cài đặt các hàm đại số tuyến tính cho Chương 2 (độc lập tuyến tính, hạng, chuẩn, đổi cơ sở, Gram–Schmidt, ảnh/hạt nhân, chéo hóa trực giao, Sylvester & Cholesky) với kích thước tổng quát và không gọi sẵn hàm phân rã/trị riêng có sẵn của NumPy/SciPy bên trong hàm tự cài.
- **Lỗi AI gặp phải & cách xử lý:**
  - Khi thêm code vào file qua PowerShell, dán thẳng đoạn mã Python vào dấu nhắc lệnh khiến PowerShell báo lỗi cú pháp (`Missing '(' after 'if'`, `Missing argument in parameter list`). Đã khắc phục bằng cách dùng `@' ... '@` kết hợp `Add-Content` / `Set-Content` với `-Encoding utf8`.
  - Khi cập nhật import trong `test_vector_spaces.py` bằng mẫu chuỗi cố định, một số hàm mới chưa được chèn đúng vị trí gây `NameError`. Đã sửa bằng cách duyệt từng dòng và chèn trực tiếp sau dòng `from chapters.ch2_vector_spaces.src.vector_spaces import (`.

## Prompt 2: Bổ sung tích vô hướng, vết ma trận, đa thức đặc trưng, không gian riêng & ma trận trong cặp cơ sở
- **Mục tiêu prompt:** Đối chiếu phần cài đặt hiện có với toàn bộ nội dung bài giảng, cài đặt bắt buộc, 5 đề mẫu và 2 bài tự đặt (kèm PCA từ đầu), bổ sung các hàm còn thiếu và viết test đối chiếu oracle (`np.linalg.qr`, `np.linalg.eigh`, `np.linalg.cholesky`, `scipy.linalg.null_space`).
- **Lỗi AI gặp phải & cách xử lý:**
  - Trong quá trình đối chiếu đầu ra trên terminal, một số file markdown/code hiển thị lỗi ký tự tiếng Việt do mã hóa UTF-8. Đã ghi lại `analysis.md` và `prompts.md` với `-Encoding utf8` và kiểm tra toàn bộ bộ test qua `python -m pytest`.

## Prompt 3 — Sửa chéo hóa trực giao, 2026-11-30

> sửa lỗi Chương 2 và bổ sung kiểm chứng Chương 3, 5 (nhóm trưởng thực hiện)

- Hàm cũ gộp hai trị riêng cách nhau $5\cdot10^{-7}$ và báo thiếu vector riêng. Thay bước tìm nghiệm đa thức bằng phép quay Jacobi và giữ thứ tự trị riêng tăng dần.
- Bốn ca hồi quy kiểm tra ma trận chéo hoặc sau khi quay, tại hai thang đo. Mỗi ca kiểm tra $P^T P$, tái tạo $A$ và đối chiếu trị riêng với `numpy.linalg.eigvalsh`.
- Lần chạy bổ sung trên 60 ma trận cho phần dư tái tạo theo từng phần tử sau khi chia cho hệ số thang đo tối đa $7.67\cdot10^{-12}$. Bộ test toàn kho đạt 2.379 test.
