# AI_RULES.md – Quy tắc cho trợ lý AI khi làm việc trong dự án này

> Áp dụng cho mọi AI (Claude, ChatGPT, Copilot, Cursor…). **Đọc file này đầu mỗi phiên làm việc.**
> Người dùng là chủ dự án; nếu quy tắc xung đột với yêu cầu rõ ràng của người dùng, hỏi lại trước khi làm.

## 1. Bối cảnh
Dự án cài đặt các nội dung **Chương 5 – Các bài toán tối ưu** bằng Python: kiểm tra tính lồi, quy hoạch tuyến tính
(nhà xuất bản, cắt thanh, vận tải), GD/Momentum/Newton, nhân tử Lagrange, quy hoạch toàn phương (con thuyền – đảo),
Projected GD / Frank–Wolfe, quy hoạch hình học. Bản đồ thư mục: xem `README.md`.

## 2. Quy tắc bắt buộc (MUST)
1. **Không bịa số liệu.** Mọi con số trong báo cáo (số vòng lặp, chi phí, sai số) phải đến từ lần chạy thật
   (`python scripts/run_all.py`). Không điền tay vào `report/results.md`.
2. **Mọi nghiệm LP/QP phải qua `check_feasible`** (hoặc `in_polytope`) với sai số ≤ 1e-6 trước khi báo "đúng".
3. **Đối chiếu nghiệm tay**: bài nhà xuất bản phải ra x = (800, 0, 0, 600), chi phí **64 000**. Nếu không ra, đó là bug, không được sửa test cho khớp.
4. **Không sửa test để test qua.** Nếu test sai, giải thích vì sao trong `docs/PROMPT_LOG.md` rồi mới sửa.
5. **Ghi log**: mỗi thí nghiệm gọi `log_experiment(...)`; module dùng `get_logger("<tên>")`, **không** dùng `print` trong thư viện `optim/`.
6. **Ghi prompt log**: sau mỗi phiên có thay đổi code, thêm một mục vào `docs/PROMPT_LOG.md`
   (dùng `python scripts/log_prompt.py` hoặc mẫu trong `docs/prompt_templates/`).
7. **Tái lập**: seed cố định (`np.random.default_rng(seed)`), không để kết quả phụ thuộc thời gian chạy.
8. **Nói rõ giới hạn.** Ví dụ: lấy mẫu ngẫu nhiên không *chứng minh* tính lồi; Newton thuần có thể phân kỳ;
   nghiệm LP nới lỏng của bài cắt thanh chưa chắc nguyên; code nhánh CVXOPT chưa chạy nếu môi trường không có `cvxopt`.
9. **Giả định đề bài phải được ghi lại.** Chỗ đề mơ hồ (ví dụ bài con thuyền – đảo) ghi vào docstring đầu file + mục "Giả định" trong README, và hỏi người dùng khi có thể.

10. **Xây từng bước nhỏ (yêu cầu của giảng viên).** Mỗi phiên chỉ làm ĐÚNG MỘT bước / nhiệm vụ nhỏ theo yêu cầu của người dùng.
    Không viết trước code của các phần sau, không dựng nhiều module trong một lượt. Prompt của người dùng phải nhỏ;
    nếu prompt quá lớn, AI đề nghị tách thành các bước nhỏ thay vì làm hết.
11. **Log trung thực.** Mỗi mục prompt log ghi đúng prompt thật đã gửi và đúng kết quả của bước đó.
    Tuyệt đối không viết bù / bịa lại các mục cho bước chưa làm.

## 3. Quy ước toán học
- Bài toán cực tiểu hoá. Bài cực đại: đổi dấu `f -> -f` và đổi dấu kết quả khi báo cáo.
- Dạng LP tổng quát: `min cᵀx, A_ub x ≤ b_ub, A_eq x = b_eq, lo ≤ x ≤ hi`. Dạng chuẩn: `Az = b, z ≥ 0`.
- Lagrangian: `L = f + λᵀh` (dấu của λ phụ thuộc quy ước này; ghi rõ khi so sánh).
- Đa diện lồi: `{x : Gx ≤ h}`. Tiêu chuẩn Sylvester: *xác định dương* ⇔ các định thức con chính **cấp đầu** > 0;
  *nửa xác định dương* ⇔ **mọi** định thức con chính ≥ 0.
- Điều kiện dừng thống nhất cho thuật toán lặp: `‖∇f‖ < tol` hoặc `max_iter` (để so sánh số vòng lặp công bằng).
- Dùng `np.linalg.solve`, không dùng `inv`.

## 4. Quy ước code
- Python ≥ 3.10, type hints cho hàm công khai, docstring **tiếng Việt** nêu: bài toán, đầu vào/ra, giới hạn.
- Mỗi thuật toán lặp trả về `OptResult` (`optim/result.py`).
- CVXOPT là **tuỳ chọn**: luôn có nhánh dự phòng `scipy`; nhánh CVXOPT ép kiểu `cvxopt.matrix(..., 'd')` và bỏ hàng ràng buộc phụ thuộc (`drop_redundant_rows`).
- Thêm module mới ⇒ thêm test trong `tests/` và (nếu có số liệu) một mục trong `scripts/run_all.py`.
- Không thêm thư viện mới ngoài `requirements.txt` mà không hỏi.
- Tên file/hàm tiếng Anh, `snake_case`; chú thích/báo cáo tiếng Việt.
- **Sẵn sàng tích hợp HTML trực quan & chạy thử tương tác (cho mọi module/hàm từ nay về sau):**
  - *Tách biệt tính toán và hiển thị:* Logic lõi trong `optim/` và `problems/` chỉ tính toán và **trả về dữ liệu có cấu trúc** (`dict`, `dataclass`, `OptResult`), không phụ thuộc `input()` hay `print()` trực tiếp trong lõi (chỉ dùng `print`/`input` ở phần menu `__main__` riêng; còn `tests/test_*.py` vẫn phải chạy tự động không cần nhập tay).
  - *2 chế độ chạy thử trên mỗi module/bài toán:* Phần chạy thử (`__main__`) phải cho phép: (1) **Test nhanh** bằng một bài toán/bộ tham số cấu hình sẵn, và (2) **Người dùng tự nhập** bài toán/dữ liệu từ terminal.
  - *Log từng bước ra terminal + lưu cấu trúc dữ liệu:* Mọi bước tính toán trung gian khi chạy thuật toán phải xuất log ra terminal (qua `get_logger(...)`) đồng thời lưu vào cấu trúc trả về (quỹ đạo `xs`, `fs`, `gnorms` hoặc danh sách `cac_buoc` kèm giải thích) để HTML hiển thị lại được từng bước.
  - *Định dạng ma trận chữ nhật:* Khi xuất ma trận $m \times n$ (hoặc vuông $n \times n$) ra log terminal và dữ liệu JSON cho HTML, luôn biểu diễn thành **khối hình chữ nhật gồm $m$ dòng, mỗi dòng là một vector $n$ phần tử** thẳng hàng (dữ liệu JSON là mảng 2 chiều `list[list[float]]`).
  - *Hỗ trợ nhập và xuất phân số:* Khi nhận đầu vào số từ terminal cần chấp nhận cả số nguyên, số thập phân và phân số (`1/2`, `-3/4`); khi xuất kết quả ra terminal hoặc diễn giải, nếu giá trị là phân số hữu tỉ gọn (xấp xỉ đúng trong ngưỡng sai số `1e-10` với mẫu số giới hạn hợp lý) thì **xuất ở dạng phân số `a/b`** (không ép số vô tỉ như `exp(1)` thành phân số giả).
  - *Tuần tự hoá JSON (JSON-serializable):* Kết quả, metadata (tên, công thức, mô tả, tham số) và lịch sử tính toán phải dễ chuyển thành `dict`/JSON (`list`, `float`, `int`, `str`, `bool`) để HTML/JS đọc trực tiếp.

## 5. Quy trình cho mỗi tác vụ
1. Đọc `AI_RULES.md`, `docs/PROMPT_LOG.md` (mục gần nhất) và file liên quan.
2. Nêu kế hoạch ngắn + giả định.
3. Viết/sửa code **nhỏ**, chạy `python scripts/run_tests.py` (hoặc `pytest -q`).
4. Chạy `python scripts/run_all.py` nếu thay đổi ảnh hưởng kết quả; kiểm tra hình trong `report/figures/`.
5. Cập nhật `README.md` (trạng thái, cấu trúc, lệnh liên quan), `docs/PROMPT_LOG.md` và `docs/CHANGELOG.md`.
6. Báo cáo: đã làm gì, kiểm chứng thế nào, **chưa kiểm chứng được gì**.

## 6. Definition of Done
- [ ] `run_tests.py` / `pytest` xanh.
- [ ] `run_all.py` chạy hết, `report/results.md` + hình được tạo mới.
- [ ] Nghiệm LP/QP đều qua kiểm tra khả thi; bài nhà xuất bản = 64 000.
- [ ] `README.md` đã được cập nhật phản ánh đúng thay đổi sau prompt.
- [ ] Có mục mới trong `docs/PROMPT_LOG.md`; log thí nghiệm nằm trong `logs/`.
- [ ] Giới hạn / phần chưa kiểm chứng được nêu rõ.

## 7. Không làm
- Không xoá `logs/`, `docs/PROMPT_LOG.md` hay chỉnh lại lịch sử log.
- Không hard-code kết quả để "đẹp".
- Không dùng nghiệm giải tích để *thay thế* việc giải số khi đề yêu cầu đối chiếu hai bên.
