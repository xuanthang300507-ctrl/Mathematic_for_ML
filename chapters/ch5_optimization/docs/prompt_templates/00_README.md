# Mẫu prompt

Cách dùng: copy mẫu, thay các `{{...}}`, dán vào AI. Luôn đính kèm / yêu cầu AI đọc `AI_RULES.md`.
Sau phiên làm việc: `python scripts/log_prompt.py --interactive` để ghi vào `docs/PROMPT_LOG.md`.

| File | Dùng khi |
|---|---|
| `01_new_module.md` | Viết module / hàm mới |
| `02_debug_fix.md` | Sửa lỗi, test đỏ, kết quả sai |
| `03_code_review.md` | Nhờ AI review code |
| `04_math_verification.md` | Kiểm tra tính đúng đắn toán học / đối chiếu nghiệm tay |
| `05_experiment_report.md` | Chạy thí nghiệm và viết nhận xét từ số liệu thật |
| `06_session_handoff.md` | Bắt đầu phiên mới / chuyển sang AI khác |

Nguyên tắc viết prompt tốt cho dự án này: nêu **mục tiêu**, **ràng buộc** (file nào được sửa), **tiêu chí hoàn thành đo được**
(ví dụ "chi phí = 64000, sai số ≤ 1e-6"), và **yêu cầu nói rõ phần chưa kiểm chứng**.
