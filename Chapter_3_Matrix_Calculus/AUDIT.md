# AUDIT – Đối chiếu yêu cầu Chương 3

Phạm vi đối chiếu: phần Chương 3 trong đề bài lớn và mã nguồn/tài liệu hiện có trong thư mục này.

| Mã | Tiêu chí đề bài | Bằng chứng trong gói | Trạng thái |
|---|---|---|---|
| C3-01 | Gradient số sai phân tiến và trung tâm | `matrix_calculus.py`, test gradient | **Đạt** |
| C3-02 | Biểu đồ sai số trên thang log, thể hiện O(delta), O(delta²) | `results/numerical_gradient_error.png` | **Đạt** |
| C3-03 | Jacobian và Hessian số | `numerical_jacobian`, `numerical_hessian`; test | **Đạt** |
| C3-04 | Ít nhất 8 công thức đạo hàm, kiểm tra từng công thức | 8 hàm gradient; gradient-check trong `test_chapter3.py` | **Đạt** |
| C3-05 | Jacobian của ánh xạ tuyến tính Ax | `jacobian_linear_map`; test | **Đạt** |
| C3-06 | Quy tắc tích | `product_rule_dot`; so với đạo hàm số trực tiếp | **Đạt** |
| C3-07 | Quy tắc chuỗi đúng thứ tự nhân | `chain_rule_jacobian`; ví dụ `g(f(x))` | **Đạt** |
| C3-08 | Taylor bậc 1/2 và biểu đồ sai số | hai hàm Taylor và `taylor_approximation_error.png` | **Đạt** |
| C3-09 | Bài tự đặt cơ bản | Hàm bậc hai ba biến trong script | **Đạt** |
| C3-10 | Bài tự đặt ứng dụng ML | Hồi quy bình phương tối thiểu; Loss/Gradient/Hessian/Eigenvalues | **Đạt** |
| C3-11 | Kiểm thử trường hợp biên | vector rỗng, NaN/Inf, delta sai, shape không tương thích | **Đạt** |
| C3-12 | Ít nhất 2 prompt, có một trường hợp AI chưa tốt | `PROMPTS.md` có prompt chính và tình huống prompt chưa tốt tái hiện từ code cũ | **Cần xác nhận nguyên văn** |
| C3-13 | Một trang phân tích | `analysis.md` | **Đạt** |
| C3-14 | README và lệnh chạy tái lập | `README.md`, `requirements.txt`, `pytest.ini` | **Đạt** |
| C3-15 | Nhật ký prompt, chạy và gỡ lỗi | `PROMPTS.md`, `LOG.md` | **Đạt có điều kiện** |
| C3-16 | Lịch sử commit và thông điệp commit | Cần xem repository Git thật | **Chưa xác minh** |
| C3-17 | Người học hiểu và tự giải thích mã | Cần người học xác nhận/ghi chú | **Chưa xác minh** |

## Kết luận audit
- Các chức năng chính, ví dụ, test và hai biểu đồ đã được chạy trong môi trường tạo gói; pytest hiện đạt 21/21.
- `PROMPTS.md` ghi rõ prompt tái hiện từ vấn đề trong code cũ, không giả làm bản ghi nguyên văn. Nếu giảng viên yêu cầu bằng chứng hội thoại gốc, nhóm phải thay/bổ sung bản chụp hoặc nội dung nguyên văn.
- Chưa thể xác nhận lịch sử commit, phiên bản môi trường trên máy thành viên, hoặc việc người học tự giải thích được mã khi chưa xem repository và phần xác nhận của nhóm.
