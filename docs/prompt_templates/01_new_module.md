# Mẫu 01 – Viết module / hàm mới

```text
Đọc AI_RULES.md và README.md trước.

MỤC TIÊU
Viết {{tên hàm/module}} trong {{đường dẫn file}} để {{mô tả bài toán toán học, kèm công thức}}.

ĐẦU VÀO / ĐẦU RA
- Vào: {{kiểu, kích thước, ý nghĩa}}
- Ra: {{kiểu; nếu thuật toán lặp thì trả OptResult}}

RÀNG BUỘC
- Chỉ sửa: {{danh sách file}}. Không thêm thư viện ngoài requirements.txt.
- Dùng logger (get_logger), không print. Docstring tiếng Việt nêu giới hạn của phương pháp.
- Nếu dùng CVXOPT: có nhánh dự phòng scipy.

TIÊU CHÍ HOÀN THÀNH (đo được)
- Test mới trong tests/{{file}}: {{các trường hợp, giá trị kỳ vọng, sai số}}
- scripts/run_tests.py xanh; run_all.py vẫn chạy
- Nghiệm qua check_feasible (nếu là LP/QP)

BÁO CÁO CUỐI
Liệt kê: file đã đổi, lệnh đã chạy + kết quả thật, phần CHƯA kiểm chứng được, giả định đã đặt.
```
