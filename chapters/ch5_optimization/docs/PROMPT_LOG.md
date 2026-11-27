# PROMPT LOG

Nhật ký prompt đã dùng với AI (tái lập, minh bạch, nộp bài). Thêm mục: `python scripts/log_prompt.py --interactive`.
Trạng thái: `OK` | `PARTIAL` | `FAIL` | `TODO`. Ghi cả lần AI sai / phải chỉnh tay.
Quy tắc: mỗi mục = đúng prompt thật + đúng kết quả của bước đó; không viết bù.

### P-001 | 2026-11-20 07:50 | Claude | OK
- **Mục tiêu:** Lập kế hoạch hệ thống Python cho Chương 5
- **Prompt:**
  ```text
  Tôi đang cần xây hệ thống cho bài toán sau: <đề Chương 5>. Bạn giúp tôi lên plan với hệ thống viết bằng Python.
  ```
- **Kết quả:** Kế hoạch 7 giai đoạn, cấu trúc thư mục, các điểm dễ sai.
- **File thay đổi:** (không có code)
- **Cách kiểm chứng:** Người dùng duyệt kế hoạch
- **Vấn đề / chỉnh sửa tay:** không

### P-002 | 2026-11-20 07:50 | Claude | PARTIAL
- **Mục tiêu:** Dựng project + log + AI rules + prompt log + mẫu prompt
- **Prompt:**
  ```text
  phải có thêm log và file ai rule và file prompt log, mẫu prompt nữa. Bạn xây folder project hoàn chỉnh giúp tôi
  ```
- **Kết quả:** AI dựng TOÀN BỘ project trong một lượt (bản tham khảo optim_system_FULL_reference.zip, 32 test xanh).
- **File thay đổi:** toàn bộ dự án (bản FULL)
- **Cách kiểm chứng:** run_tests.py: 32 passed
- **Vấn đề / chỉnh sửa tay:** Sai yêu cầu của giảng viên: phải xây từ từ bằng prompt nhỏ. Bản FULL chỉ để tham khảo, không phải tiến trình xây từng bước.

### P-003 | 2026-11-20 14:58 | Antigravity | OK
- **Mục tiêu:** Bước 1: Viết optim/test_functions.py với 3 hàm (x1^2+x2^2, x1*x2, exp(x)) và test tương ứng
- **Prompt:**
  ```text
  Đọc AI_RULES.md. Viết optim/test_functions.py với 3 hàm: x1^2+x2^2, x1·x2, exp(x), mỗi hàm có f, grad, hess.. cách cấu trúc modul phải dễ hiểu, cố gắng sử dụng các tên biến, tên modul bằng tiếng việt phục vụ cho việc diễn giải sau này.
  ```
- **Kết quả:** Tạo optim/test_functions.py (HamThuNghiem, 3 hàm với f/grad/hess, DANH_SACH_HAM, lay_ham_thu_nghiem) và tests/test_test_functions.py (5 test).
- **File thay đổi:** optim/test_functions.py, tests/test_test_functions.py
- **Cách kiểm chứng:** python3 scripts/run_tests.py: 5 passed, 0 failed
- **Vấn đề / chỉnh sửa tay:** Môi trường chưa cài pytest nên test viết thuần Python chạy qua scripts/run_tests.py

### P-004 | 2026-11-20 15:09 | Antigravity | OK
- **Mục tiêu:** Thêm menu nhập giá trị từ terminal cho optim/test_functions.py
- **Prompt:**
  ```text
  cái test_functions. bạn cấu hình lại cho test bằng menu nhập giá trị bằng terminal với
  ```
- **Kết quả:** Thêm _phan_tich_chuoi_diem và chay_menu_terminal vào optim/test_functions.py, thêm test vào tests/test_test_functions.py, cập nhật README.md.
- **File thay đổi:** optim/test_functions.py, tests/test_test_functions.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 6 passed; python3 scripts/run_tests.py: 6 passed; thử menu qua pipe stdin cho (3, -4)
- **Vấn đề / chỉnh sửa tay:** không

### P-005 | 2026-11-20 15:12 | Antigravity | OK
- **Mục tiêu:** Rà soát điều kiện tích hợp HTML và bổ sung quy tắc vào AI_RULES.md
- **Prompt:**
  ```text
  à tôi có ý định sau này xây dựng html để xem cấu trúc và từng bước tính toán một cách trực quan bạn xem lại một vòng project xem đủ điều kiện chưa và thêm vào AI rule cho sau này mỗi hàm mỗi modul phải phù hợp để túch hợp cho html sau này nhé
  ```
- **Kết quả:** Đánh giá project hiện tại và bổ sung quy tắc thiết kế sẵn sàng tích hợp HTML vào AI_RULES.md, cập nhật README.md và CHANGELOG.md.
- **File thay đổi:** AI_RULES.md, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** Kiểm tra trực tiếp nội dung optim/result.py, optim/logger.py, optim/test_functions.py, AI_RULES.md
- **Vấn đề / chỉnh sửa tay:** không

### P-006 | 2026-11-20 16:32 | Antigravity | OK
- **Mục tiêu:** Bổ sung quy tắc test nhanh/nhập tay, log từng bước và định dạng ma trận vào AI_RULES.md
- **Prompt:**
  ```text
  ầ vơi thêm vào AI rule là sau này các file hàm test đều phải cho người dùng nhập vào bài toán và có cấu hình sẵn một bài toán để test nhanh nha. Tất cả các bước tính toán khi chạy phải xuất ra log terminal để sau này cấu hình html cũng có thể thấy từng bước chạy ví dụ sau này tôi xây bài toán thực tế thì sẽ thấy được từng bước giải ma trận thì phải có dạng nxn là hình chữ nhật mỗi dòng là một vector ví dụ ma trận mxn thì có n dòng nha
  ```
- **Kết quả:** Cập nhật Mục 4 trong AI_RULES.md với quy tắc 2 chế độ chạy thử, log từng bước ra terminal, và định dạng ma trận chữ nhật; cập nhật README.md và CHANGELOG.md.
- **File thay đổi:** AI_RULES.md, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** Kiểm tra trực tiếp nội dung AI_RULES.md, README.md, docs/CHANGELOG.md
- **Vấn đề / chỉnh sửa tay:** không

### P-007 | 2026-11-20 16:33 | Antigravity | OK
- **Mục tiêu:** Giải thích KeyboardInterrupt trên terminal và xử lý thoát gọn khi Ctrl+C/EOF
- **Prompt:**
  ```text
  bạn kiểm tra xem terminal cảnh báo gì nè
  ```
- **Kết quả:** Giải thích lỗi KeyboardInterrupt do nhấn Ctrl+C khi đang chờ input; bổ sung try/except (KeyboardInterrupt, EOFError) trong optim/test_functions.py để thoát gọn.
- **File thay đổi:** optim/test_functions.py, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 6 passed; thử EOF trên optim/test_functions.py thoát gọn
- **Vấn đề / chỉnh sửa tay:** không

### P-008 | 2026-11-20 16:48 | Antigravity | OK
- **Mục tiêu:** Sửa nhập phân số và xuất kết quả dạng phân số, bổ sung vào AI_RULES.md
- **Prompt:**
  ```text
  bạn ơi sao toi nhập phân số vào chương trình báo lỗi, bạn fixx lại. và thêm vào AI rule mỗi khi xuất ra nếu kết quả là phân số thì phải xuất ra dạng phân số
  ```
- **Kết quả:** Sửa _phan_tich_chuoi_diem dùng Fraction, thêm _dinh_dang_so/_dinh_dang_vector/_dinh_dang_ma_tran xuất phân số hữu tỉ, thêm test và cập nhật AI_RULES.md, README.md, CHANGELOG.md.
- **File thay đổi:** optim/test_functions.py, tests/test_test_functions.py, AI_RULES.md, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 7 passed; thử menu nhập '1/2 -3/4' trả f=13/16, grad=[1, -3/2]
- **Vấn đề / chỉnh sửa tay:** không

### P-009 | 2026-11-20 17:03 | Antigravity | OK
- **Mục tiêu:** Bước 2: Thêm check_by_definition vào optim/convexity.py
- **Prompt:**
  ```text
  Thêm check_by_definition vào optim/convexity.py (lấy mẫu cặp điểm)
  ```
- **Kết quả:** Tạo optim/convexity.py (check_by_definition, log_experiment, menu 2 chế độ) và tests/test_convexity.py (5 test); cập nhật README.md và CHANGELOG.md.
- **File thay đổi:** optim/convexity.py, tests/test_convexity.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 12 passed; chạy menu test nhanh trên 3 hàm với seed=42
- **Vấn đề / chỉnh sửa tay:** không

### P-010 | 2026-11-20 17:41 | Antigravity | OK
- **Mục tiêu:** Bước 3: Thêm check_by_hessian bằng trị riêng vào optim/convexity.py
- **Prompt:**
  ```text
  Thêm check_by_hessian bằng trị riêng. bằng các cơ sở toán học trong ảnh
  ```
- **Kết quả:** Thêm check_by_hessian và _phan_loai_tri_rieng vào optim/convexity.py theo điều kiện bậc 2 (PD/PSD/bất định), cập nhật menu 2 chế độ, thêm 3 test vào tests/test_convexity.py và cập nhật README.md, CHANGELOG.md.
- **File thay đổi:** optim/convexity.py, tests/test_convexity.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 15 passed; chạy menu test nhanh so sánh bước 2 và bước 3 trên cả 3 hàm
- **Vấn đề / chỉnh sửa tay:** không

### P-011 | 2026-11-20 17:48 | Antigravity | OK
- **Mục tiêu:** Bước 4: Thêm tiêu chuẩn Sylvester (PD và PSD) vào optim/convexity.py
- **Prompt:**
  ```text
  dựa vào cơ sơe trong ảnh Thêm chuẩn Sylvester (xác định dương và nửa xác định dương).
  ```
- **Kết quả:** Thêm check_by_sylvester vào optim/convexity.py (định thức con chính dẫn đầu cho PD và 2^n-1 con chính cho PSD), thêm mục 3 vào menu, thêm 2 test vào tests/test_convexity.py và cập nhật README.md, CHANGELOG.md.
- **File thay đổi:** optim/convexity.py, tests/test_convexity.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 17 passed; chạy menu mục 3->1 test phản ví dụ [[0,0],[0,-1]]
- **Vấn đề / chỉnh sửa tay:** không

### P-012 | 2026-11-20 17:51 | Antigravity | OK
- **Mục tiêu:** Bước 5: Thêm 4 hàm mới và bảng so sánh 2 phương pháp
- **Prompt:**
  ```text
  đọc ảnh và Thêm 4 hàm nữa (x⁴, (x1+x2)², |x|, sin x) và bảng so sánh 2 phương pháp.
  ```
- **Kết quả:** Thêm 4 hàm (x^4, (x1+x2)^2, |x|, sin x) vào optim/test_functions.py; cập nhật check_by_hessian cho hàm không C^2 và thêm so_sanh_hai_phuong_phap vào optim/convexity.py; thêm test và cập nhật README.md, CHANGELOG.md.
- **File thay đổi:** optim/test_functions.py, optim/convexity.py, tests/test_test_functions.py, tests/test_convexity.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 19 passed; chạy menu mục 4 in bảng so sánh 7 hàm khớp lý thuyết
- **Vấn đề / chỉnh sửa tay:** không

### P-013 | 2026-11-20 17:56 | Antigravity | OK
- **Mục tiêu:** Gỡ bỏ tham chiếu STEP_PLAN.md khỏi AI_RULES.md và README.md
- **Prompt:**
  ```text
  file STEP_PLAN.md tôi bỏ rồi bạn ra soát lại bỏ các phần có STEP_PLAN.md và sửa lại sao cho hợp lý
  ```
- **Kết quả:** Gỡ tham chiếu STEP_PLAN.md khỏi AI_RULES.md (Quy tắc 10) và README.md, giữ nguyên lịch sử log cũ; cập nhật CHANGELOG.md.
- **File thay đổi:** AI_RULES.md, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** grep -rn STEP_PLAN trên toàn workspace: chỉ còn trong lịch sử Stage 0 của CHANGELOG.md
- **Vấn đề / chỉnh sửa tay:** không

### P-014 | 2026-11-20 18:09 | Antigravity | OK
- **Mục tiêu:** Viết optim/lp.py: solve_lp (linprog, có nhánh cvxopt) và check_feasible
- **Prompt:**
  ```text
  Viết optim/lp.py: solve_lp (linprog, có nhánh cvxopt) và check_feasible
  ```
- **Kết quả:** Cài scipy vào .venv; tạo optim/lp.py (solve_lp, check_feasible, drop_redundant_rows, menu 2 chế độ) và tests/test_lp.py (5 test); cập nhật README.md và CHANGELOG.md.
- **File thay đổi:** optim/lp.py, tests/test_lp.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 24 passed; chạy menu test nhanh optim/lp.py ra x=[2, 6], f*=-36, kha_thi=True
- **Vấn đề / chỉnh sửa tay:** Môi trường chưa cài cvxopt nên nhánh cvxopt mới chạy nhánh dự phòng scipy

### P-015 | 2026-11-20 22:24 | Antigravity | OK
- **Mục tiêu:** Tạo thư mục Áp dụng thực tế, file giải Bài toán Nhà xuất bản và main.py điều phối
- **Prompt:**
  ```text
  bạn đọc AI rule tạo thêm một thư mục tên là "Áp dụng thực tế" tạo một file giải cơ sở bài toán Bài toán Nhà xuất bản theo các bước tôi gửi bạn, yêu cầu là phải có các bước tính toán và trong folder phải có file main để trỏ vào file cấu hình bài giải cơ sở vì sau này tôi sẽ còn cấu hình nhiều bài toán nữa, vẫn phải giữ đúng yêu cầu là sau khi làm song code có thể tận dụng để xây html host
  ```
- **Kết quả:** Tạo Áp dụng thực tế/__init__.py, Áp dụng thực tế/bai_toan_nha_xuat_ban.py (5 bước tính toán, JSON-serializable, log terminal, đối chiếu nghiệm tay 64 000), Áp dụng thực tế/main.py và tests/test_publisher.py; cập nhật README.md và CHANGELOG.md.
- **File thay đổi:** Áp dụng thực tế/__init__.py, Áp dụng thực tế/bai_toan_nha_xuat_ban.py, Áp dụng thực tế/main.py, tests/test_publisher.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 26 passed; chạy menu Áp dụng thực tế/main.py chọn 1->1 ra x=[800, 0, 0, 600], chi phí 64 000, khớp nghiệm tay
- **Vấn đề / chỉnh sửa tay:** không

### P-016 | 2026-11-20 22:54 | Antigravity | OK
- **Mục tiêu:** Mở rộng Bài toán Nhà xuất bản cho m NXB x n đích đến với vòng lặp nhập terminal
- **Prompt:**
  ```text
  bạn ơi tôi muốn bài toán phải giải được nhiều trường hợp ví dụ như 2 nxb 3 đích đến v.v bạn thêm cái vòng lặp cho người dùng nhập số lượng nxb và số lượng nhu cầu đi
  ```
- **Kết quả:** Tổng quát hoá bai_toan_nha_xuat_ban.py cho m x n (tao_cau_hinh_tong_quat, _nhap_cau_hinh_tu_terminal, ma_tran_phuong_an), thêm test 2x3 vào tests/test_publisher.py và cập nhật README.md, CHANGELOG.md.
- **File thay đổi:** Áp dụng thực tế/bai_toan_nha_xuat_ban.py, tests/test_publisher.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 27 passed; thử nhập tương tác 2x3 qua main.py ra chi phí 13000
- **Vấn đề / chỉnh sửa tay:** không

### P-017 | 2026-11-20 23:01 | Antigravity | OK
- **Mục tiêu:** Thêm to_standard_form (biến bù, biến tự do) vào optim/lp.py
- **Prompt:**
  ```text
  thêm giúp mình nhé
  ```
- **Kết quả:** Thêm to_standard_form và recover_from_standard vào optim/lp.py (biến bù, biến tự do, dịch cận), thêm 2 test vào tests/test_lp.py và cập nhật README.md, CHANGELOG.md.
- **File thay đổi:** optim/lp.py, tests/test_lp.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 29 passed (gồm giải lại Bài toán Nhà xuất bản ở dạng chuẩn Az=b, z>=0 ra đúng 64 000)
- **Vấn đề / chỉnh sửa tay:** không

### P-018 | 2026-11-20 23:08 | Antigravity | OK
- **Mục tiêu:** Viết Áp dụng thực tế/vantai1.py: vận tải cân bằng và mở (điểm giả)
- **Prompt:**
  ```text
  bạn đọc AI rule và viết Viết Áp dụng thực tế/vantai1.py: vận tải cân bằng và mở (điểm giả).
  ```
- **Kết quả:** Tạo Áp dụng thực tế/vantai1.py (cân bằng cung-cầu, thêm điểm thu giả / kho phát giả, JSON-serializable, log terminal, menu 2 chế độ), gắn vào Áp dụng thực tế/main.py, tạo tests/test_transport.py và cập nhật README.md, CHANGELOG.md.
- **File thay đổi:** Áp dụng thực tế/vantai1.py, Áp dụng thực tế/main.py, tests/test_transport.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 31 passed; chạy menu main.py chọn 2->1 ra chi phí mở = cân bằng = 64 000
- **Vấn đề / chỉnh sửa tay:** không

### P-019 | 2026-11-20 23:12 | Antigravity | OK
- **Mục tiêu:** Viết Áp dụng thực tế/vantai2-maucat.py: liệt kê mẫu cắt và giải LP
- **Prompt:**
  ```text
  bạn đọc AI rule cấu hình Áp dụng thực tế/vantai2-maucat.py: liệt kê mẫu cắt, giải LP
  ```
- **Kết quả:** Tạo Áp dụng thực tế/vantai2-maucat.py (liet_ke_mau_cat, giai_cat_thanh_lp, JSON-serializable, log terminal, menu 2 chế độ), gắn vào Áp dụng thực tế/main.py (mục 3), tạo tests/test_cutting_stock.py và cập nhật README.md, CHANGELOG.md.
- **File thay đổi:** Áp dụng thực tế/vantai2-maucat.py, Áp dụng thực tế/main.py, tests/test_cutting_stock.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 34 passed; chạy menu main.py chọn 3->1 liệt kê 8 mẫu cắt tối đại và giải LP khả thi
- **Vấn đề / chỉnh sửa tay:** không

### P-020 | 2026-11-20 23:14 | Antigravity | OK
- **Mục tiêu:** Thêm nghiệm nguyên MILP cho bài cắt thanh và so sánh với LP
- **Prompt:**
  ```text
  Thêm nghiệm nguyên bằng milp cho bài cắt thanh, so với LP
  ```
- **Kết quả:** Thêm giai_cat_thanh_milp, so_sanh_lp_va_milp vào Áp dụng thực tế/vantai2-maucat.py, thêm test vào tests/test_cutting_stock.py và cập nhật README.md, CHANGELOG.md.
- **File thay đổi:** Áp dụng thực tế/vantai2-maucat.py, tests/test_cutting_stock.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 35 passed; chạy menu main.py chọn 3->1 ra Z_LP*=97/10 <= ceil(Z_LP*)=10 <= Z_MILP*=10 (Gap=3.0928%)
- **Vấn đề / chỉnh sửa tay:** không

### P-021 | 2026-11-20 23:18 | Antigravity | OK
- **Mục tiêu:** Hiển thị mẫu cắt dạng bảng Mẫu j | Loại i | Chiều dài dùng | Phế liệu
- **Prompt:**
  ```text
  chỗ ma trận mẫu cắt có thể làm thành dạng như này được không
  ```
- **Kết quả:** Thêm _dinh_dang_bang_mau_cat vào Áp dụng thực tế/vantai2-maucat.py hiển thị bảng mẫu cắt theo từng dòng (Mẫu j, số lượng từng loại, chiều dài dùng, phế liệu), giữ nguyên ma trận A cho LP/MILP; cập nhật README.md và CHANGELOG.md.
- **File thay đổi:** Áp dụng thực tế/vantai2-maucat.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 35 passed; chạy menu main.py chọn 3->1 in bảng mẫu cắt đúng định dạng
- **Vấn đề / chỉnh sửa tay:** không

### P-022 | 2026-11-20 23:33 | Antigravity | OK
- **Mục tiêu:** Viết optim/descent.py: GD bước cố định, trả OptResult
- **Prompt:**
  ```text
  đọc AI rule Viết optim/descent.py: GD bước cố định, trả OptResult.
  ```
- **Kết quả:** Tạo optim/descent.py (gradient_descent_fixed trả OptResult, menu 2 chế độ) và tests/test_descent.py (4 test); cập nhật README.md và CHANGELOG.md.
- **File thay đổi:** optim/descent.py, tests/test_descent.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 39 passed; chạy menu optim/descent.py chọn 1 hội tụ sau 72 vòng lặp
- **Vấn đề / chỉnh sửa tay:** không

### P-023 | 2026-11-20 23:35 | Antigravity | OK
- **Mục tiêu:** Thêm bước giảm dần và backtracking vào optim/descent.py
- **Prompt:**
  ```text
  Thêm bước giảm dần và backtracking.
  ```
- **Kết quả:** Thêm gradient_descent_diminishing, gradient_descent_backtracking, so_sanh_ba_kieu_buoc vào optim/descent.py (dùng chung _chay_gd_chung), thêm 2 test vào tests/test_descent.py và cập nhật README.md, CHANGELOG.md.
- **File thay đổi:** optim/descent.py, tests/test_descent.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 41 passed; chạy menu optim/descent.py chọn 1 so sánh số vòng lặp 3 kiểu bước
- **Vấn đề / chỉnh sửa tay:** không

### P-024 | 2026-11-20 23:37 | Antigravity | OK
- **Mục tiêu:** Thêm momentum (heavy-ball, Nesterov) vào optim/descent.py
- **Prompt:**
  ```text
  Thêm momentum (heavy-ball, Nesterov).
  ```
- **Kết quả:** Thêm _chay_momentum_chung, gradient_descent_heavy_ball, gradient_descent_nesterov vào optim/descent.py; thêm test hàm xấu điều kiện kappa=25 vào tests/test_descent.py; cập nhật README.md và CHANGELOG.md.
- **File thay đổi:** optim/descent.py, tests/test_descent.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 42 passed (Heavy-ball và Nesterov ít vòng lặp hơn GD trên hàm kappa=25)
- **Vấn đề / chỉnh sửa tay:** không

### P-025 | 2026-11-20 23:51 | Antigravity | OK
- **Mục tiêu:** Thêm phương pháp Newton (solve + giảm chấn) vào optim/descent.py
- **Prompt:**
  ```text
  Thêm phương pháp Newton (dùng solve; có giảm chấn).
  ```
- **Kết quả:** Thêm _giai_huong_newton và newton_method (dùng np.linalg.solve, điều chuẩn tau*I, giảm chấn Armijo) vào optim/descent.py, thêm 2 test vào tests/test_descent.py và cập nhật README.md, CHANGELOG.md.
- **File thay đổi:** optim/descent.py, tests/test_descent.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 44 passed (Newton 1 bước trên toàn phương, Damped Newton hội tụ khi Newton thuần phân kỳ)
- **Vấn đề / chỉnh sửa tay:** không

### P-026 | 2026-11-20 23:57 | Antigravity | OK
- **Mục tiêu:** Viết optim/lagrange.py phần giải tích (sympy) cho min x^2+y^2 s.t. x+y=1
- **Prompt:**
  ```text
  Viết optim/lagrange.py phần giải tích (sympy) cho min x²+y² s.t. x+y=1
  ```
- **Kết quả:** Cài sympy vào .venv; tạo optim/lagrange.py (solve_lagrange_symbolic, giai_bai_mau_lagrange, menu 2 chế độ) và tests/test_lagrange.py (2 test); cập nhật README.md và CHANGELOG.md.
- **File thay đổi:** optim/lagrange.py, tests/test_lagrange.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 46 passed; chạy menu optim/lagrange.py chọn 1 ra x=(1/2, 1/2), lambda=-1, f*=1/2
- **Vấn đề / chỉnh sửa tay:** không

### P-027 | 2026-11-20 23:59 | Antigravity | OK
- **Mục tiêu:** Thêm Lagrange số (Newton trên hệ KKT) và bảng đối chiếu giải tích vs số
- **Prompt:**
  ```text
  Thêm Lagrange số (Newton trên hệ KKT) và bảng đối chiếu giải tích vs số.
  ```
- **Kết quả:** Thêm solve_lagrange_numeric, _bien_dich_ham_tu_sympy, so_sanh_giai_tich_va_so vào optim/lagrange.py; thêm 2 test vào tests/test_lagrange.py; cập nhật README.md và CHANGELOG.md.
- **File thay đổi:** optim/lagrange.py, tests/test_lagrange.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 48 passed; chạy menu optim/lagrange.py chọn 1 đối chiếu sai khác = 0.000e+00 (< 1e-8)
- **Vấn đề / chỉnh sửa tay:** không

### P-028 | 2026-11-21 00:02 | Antigravity | OK
- **Mục tiêu:** Viết optim/qp.py: đa giác -> Gx<=h và chiếu điểm lên đa giác (QP)
- **Prompt:**
  ```text
  Viết optim/qp.py: đa giác → Gx≤h và chiếu điểm lên đa giác (QP)
  ```
- **Kết quả:** Tạo optim/qp.py (polygon_to_halfspaces, in_polytope, solve_qp, project_onto_polytope, project_onto_polygon, menu 2 chế độ) và tests/test_qp.py (3 test); cập nhật README.md và CHANGELOG.md.
- **File thay đổi:** optim/qp.py, tests/test_qp.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 51 passed; chạy menu optim/qp.py chọn 1 khớp ví dụ tay
- **Vấn đề / chỉnh sửa tay:** Môi trường chưa cài cvxopt nên nhánh cvxopt QP mới chạy phần dự phòng scipy

### P-029 | 2026-11-21 00:08 | Antigravity | OK
- **Mục tiêu:** Viết Áp dụng thực tế/thuyendao.py (Con thuyền - Đảo QP)
- **Prompt:**
  ```text
  Viết Áp dụng thực tế/thuyendao.py
  ```
- **Kết quả:** Tạo Áp dụng thực tế/thuyendao.py (giải điểm->đa giác, Gx<=h trực tiếp và 2 miền lồi; ghi rõ giả định đề bài), gắn vào Áp dụng thực tế/main.py (mục 4), tạo tests/test_boat_island.py và cập nhật README.md, CHANGELOG.md.
- **File thay đổi:** Áp dụng thực tế/thuyendao.py, Áp dụng thực tế/main.py, tests/test_boat_island.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 54 passed; chạy menu main.py chọn 4->1 ra điểm cập bờ [4, 3], khoảng cách sqrt(5)
- **Vấn đề / chỉnh sửa tay:** không

### P-030 | 2026-11-21 00:13 | Antigravity | OK
- **Mục tiêu:** Thêm Gradient chiếu (Projected GD) vào optim/qp.py
- **Prompt:**
  ```text
  Thêm gradient chiếu (nâng cao).
  ```
- **Kết quả:** Thêm projected_gradient_descent vào optim/qp.py (tái sử dụng project_onto_polytope, trả OptResult), thêm test đối chiếu với solve_qp vào tests/test_qp.py và cập nhật README.md, CHANGELOG.md.
- **File thay đổi:** optim/qp.py, tests/test_qp.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 55 passed (Projected GD khớp nghiệm solve_qp)
- **Vấn đề / chỉnh sửa tay:** không

### P-031 | 2026-11-21 00:15 | Antigravity | OK
- **Mục tiêu:** Thêm Frank-Wolfe (nâng cao) vào optim/qp.py
- **Prompt:**
  ```text
  Thêm Frank–Wolfe (nâng cao)
  ```
- **Kết quả:** Thêm frank_wolfe vào optim/qp.py (LMO qua solve_lp, FW gap, tổ hợp lồi, trả OptResult), thêm test vào tests/test_qp.py và cập nhật README.md, CHANGELOG.md.
- **File thay đổi:** optim/qp.py, tests/test_qp.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 56 passed (Frank-Wolfe tiến về nghiệm QP trên tam giác và luôn khả thi)
- **Vấn đề / chỉnh sửa tay:** không

### P-032 | 2026-11-21 00:17 | Antigravity | OK
- **Mục tiêu:** Viết optim/gp.py: Quy hoạch hình học bằng đổi biến log
- **Prompt:**
  ```text
  Quy hoạch hình học bằng đổi biến log
  ```
- **Kết quả:** Tạo optim/gp.py (Posynomial, solve_gp đổi biến y=ln(x) về Log-Sum-Exp, giai_bai_toan_hinh_hop, menu 2 chế độ) và tests/test_gp.py (3 test); cập nhật README.md và CHANGELOG.md.
- **File thay đổi:** optim/gp.py, tests/test_gp.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 59 passed; chạy menu optim/gp.py chọn 1 ra V=8 => x=[2,2,2], S*=24
- **Vấn đề / chỉnh sửa tay:** không

### P-033 | 2026-11-21 00:19 | Antigravity | OK
- **Mục tiêu:** Viết scripts/run_all.py gom kết quả thành report/results.md
- **Prompt:**
  ```text
  Viết scripts/run_all.py gom kết quả thành report/results.md
  ```
- **Kết quả:** Tạo scripts/run_all.py chạy toàn bộ các module Chương 5 và xuất report/results.md + report/results.json; cập nhật README.md và CHANGELOG.md.
- **File thay đổi:** scripts/run_all.py, report/results.md, report/results.json, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/python scripts/run_all.py chạy hết không lỗi; .venv/bin/pytest -q: 59 passed
- **Vấn đề / chỉnh sửa tay:** Chưa cài matplotlib nên chưa tạo hình trong report/figures/

### P-034 | 2026-11-21 00:26 | Antigravity | OK
- **Mục tiêu:** Viết main.html và scripts/web_server.py trực quan động các bước tính toán
- **Prompt:**
  ```text
  bạn viết tôi file main.html cấu hình các chức năng và trực quan các bước tính toán dạng động
  ```
- **Kết quả:** Tạo main.html (6 tab trực quan động có hoạt ảnh canvas & diễn hoạt từng bước) và scripts/web_server.py (9 endpoint API nối trực tiếp các module Python); cập nhật README.md và CHANGELOG.md.
- **File thay đổi:** main.html, scripts/web_server.py, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** Kiểm thử cả 9 API trong scripts/web_server.py trả JSON hợp lệ; .venv/bin/pytest -q: 59 passed
- **Vấn đề / chỉnh sửa tay:** Chưa mở trình duyệt thật để kiểm tra giao diện trực tiếp

### P-035 | 2026-11-21 00:34 | Antigravity | OK
- **Mục tiêu:** Thêm hướng dẫn cài đặt & chạy nhanh nổi bật vào đầu README.md
- **Prompt:**
  ```text
  bạn thêm vào readme và làm nổi bật nó lên
  ```
- **Kết quả:** Thêm khối hướng dẫn cài đặt .venv, thư viện cốt lõi và lệnh mở main.html cho cả macOS/Linux và Windows ngay đầu README.md; cập nhật CHANGELOG.md.
- **File thay đổi:** README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** Kiểm tra trực tiếp nội dung README.md
- **Vấn đề / chỉnh sửa tay:** không

### P-036 | 2026-11-27 15:42 | Antigravity | OK
- **Mục tiêu:** Kiểm chứng nhánh QP/LP bằng CVXOPT thật và bổ sung docs/spec.md, docs/analysis.md
- **Prompt:**
  ```text
  bạn kiểm tra lại xem sau khi kiểm thử có các vấn đề này nè
  ```
- **Kết quả:** Cài cvxopt 1.3.3; phát hiện sai số mặc định của CVXOPT (0.99921 thay vì 1.0) và siết abstol=reltol=feastol=1e-10 trong optim/lp.py và optim/qp.py; tạo docs/spec.md và docs/analysis.md; cập nhật README.md và CHANGELOG.md.
- **File thay đổi:** optim/lp.py, optim/qp.py, tests/test_qp.py, docs/spec.md, docs/analysis.md, README.md, docs/CHANGELOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 59 passed (gồm cả nhánh cvxopt thật cho LP và QP)
- **Vấn đề / chỉnh sửa tay:** Mất 1 vòng sửa ngưỡng dung sai CVXOPT từ mặc định 1e-7 xuống 1e-10

### P-037 | 2026-11-27 16:48 | Antigravity | OK
- **Mục tiêu:** Bổ sung 2 bài tự đặt (LP 2 biến & Hồi quy Logistic L2 bằng GD/Newton đối chiếu SciPy) và xuất hình PNG vào report/figures/
- **Prompt:**
  ```text
  Bổ sung bài tự đặt ứng dụng ML (hồi quy logistic L2 bằng GD & Newton đối chiếu scipy.optimize.minimize), bài LP 2 biến, và xuất các hình vẽ đồng mức/vùng chấp nhận vào Chương 5.
  ```
- **Kết quả:** Tạo optim/ml_logistic.py, tests/test_ml_logistic.py (3 test), scripts/generate_figures.py; xuất 3 biểu đồ PNG vào report/figures/ (contour_trajectories.png, lp_2d_feasible.png, logistic_l2_loss.png); cập nhật docs/spec.md và docs/analysis.md.
- **File thay đổi:** optim/ml_logistic.py, tests/test_ml_logistic.py, scripts/generate_figures.py, report/figures/*.png, docs/spec.md, docs/analysis.md, docs/PROMPT_LOG.md
- **Cách kiểm chứng:** .venv/bin/pytest -q: 62 passed; python3 scripts/generate_figures.py xuất đủ 3 file PNG
- **Vấn đề / chỉnh sửa tay:** Mất 1 vòng sửa khóa trả về của solve_lp ('gia_tri_toi_uu' thay vì 'f_opt')
