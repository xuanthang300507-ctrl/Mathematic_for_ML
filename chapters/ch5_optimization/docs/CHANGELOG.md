# CHANGELOG

## Hiển thị công thức và số mũ — 2026-12-02

- Bổ sung công thức có chú giải cho tính lồi, Sylvester, thuật toán lặp, LP, Lagrange, Con thuyền – Đảo và quy hoạch hình học.
- Hiển thị số mũ và phân số bằng MathML. Giao diện chung và máy chủ riêng đều phục vụ tài nguyên công thức.

## Báo lỗi trực tiếp khi nhập tọa độ — 2026-12-02

- Kiểm tra từng cặp tọa độ và điều kiện đa giác lồi ngay dưới ô tương ứng. Với dữ liệu sai, nút tính đưa tiêu điểm về ô cần sửa.

## Câu hỏi điều kiện trong giao diện — 2026-12-02

- Trình bày tính lồi của hàm mục tiêu và miền khả thi trong bài Con thuyền – Đảo.
- Kiểm tra các đỉnh đầu vào theo thứ tự đường biên của đa giác lồi và hiển thị bộ giải QP thực tế.
- Phục vụ bài thực hành từ giao diện chung hoặc máy chủ riêng của chương.

## Kiểm chứng LP dạng chuẩn và QP — 2026-11-30

- Báo cáo lưu ma trận, nghiệm dạng chuẩn, nghiệm khôi phục và sai số khả thi của hai bài LP Nhà xuất bản và Cắt thanh.
- Cắt thanh được đối chiếu với cận dưới theo tổng chiều dài cần cắt. Con thuyền – Đảo được giải bằng CVXOPT và đối chiếu với điểm chiếu giải tích.
- Kiểm thử QP suy biến trên biên đối chiếu mục tiêu tối ưu, tính khả thi và bộ giải thực tế.
- Báo cáo xuất hình đường đồng mức và quỹ đạo GD, Momentum, Newton từ dữ liệu của lần chạy.

## Tích hợp backend GD cho Chương6 — 2026-11-23

- Sửa import package trong `optim/descent.py`, giữ chạy script trực tiếp.
- Khi hết max_bt không có bước Armijo: giữ điểm cũ và converged=False;
  thêm kiểm tra max_bt nguyên dương và test tương thích runner riêng.
- Đổi tên thư mục ứng dụng bị lỗi mã hóa thành `Áp dụng thực tế`; checksum
  mọi tệp bên trong giữ nguyên. Bốn nhóm test và run_all chạy lại thành công.
- `run_all.py` ghi đúng giới hạn: chưa triển khai xuất PNG, không khẳng định
  thiếu Matplotlib. Các kết quả report được tạo từ lần chạy thật.
- 61 test Chương5 đạt; toàn repository189 test đạt. Chi tiết và chứng cứ:
  `../../ch6_estimation/evidence/review_2026_11_23/`.
- Theo chỉ đạo người dùng, chưa tổng hợp prompt log. Yêu cầu thật và bằng
  chứng phiên được giữ trong thư mục trên, không viết bù lịch sử log.

## Cập nhật hướng dẫn cài đặt & chạy nhanh nổi bật trong README.md – 2026-11-21
- Bổ sung khối hướng dẫn cài đặt `.venv`, thư viện cốt lõi (`numpy`, `scipy`, `sympy`, `pytest`) và lệnh mở giao diện `main.html` nổi bật ngay đầu `README.md` (hỗ trợ cả macOS/Linux và Windows).

## Thêm giao diện trực quan động main.html & scripts/web_server.py – 2026-11-21
- Tạo `main.html` (6 tab trực quan động: Tính lồi/Sylvester, hoạt ảnh quỹ đạo GD/Momentum/Newton trên canvas, LP Nhà xuất bản/Vận tải/Cắt thanh, Lagrange SymPy vs KKT, Con thuyền–Đảo + hoạt ảnh PGD/Frank–Wolfe, Quy hoạch hình học GP).
- Tạo `scripts/web_server.py` (dùng thuần thư viện chuẩn `http.server`) nối trực tiếp `main.html` với các module Python lõi.
- Cập nhật `README.md`.

## Thêm scripts/run_all.py & tạo report/results.md – 2026-11-21
- Tạo `scripts/run_all.py` chạy toàn bộ hệ thống (tính lồi, Sylvester, Nhà xuất bản, Vận tải, Cắt thanh LP/MILP, GD/Momentum/Newton, Lagrange, QP/PGD/FW, Con thuyền – Đảo, GP) và xuất `report/results.md` + `report/results.json`.
- Cập nhật `README.md`.

## Thêm optim/gp.py (Quy hoạch hình học – đổi biến log) – 2026-11-21
- Tạo `optim/gp.py` (`Posynomial`, `solve_gp` đổi biến $y = \ln x$ về Log-Sum-Exp, `giai_bai_toan_hinh_hop`, log terminal, JSON-serializable, menu 2 chế độ).
- Tạo `tests/test_gp.py` (3 test: hộp $V=8 \Rightarrow S^*=24$, $V=27/8 \Rightarrow S^*=27/2$, ràng buộc monomial; tổng 59/59 test pass).
- Cập nhật `README.md`.

## Thêm Frank–Wolfe (Conditional Gradient) vào optim/qp.py – 2026-11-21
- Thêm `frank_wolfe` (LMO qua `solve_lp`, cập nhật tổ hợp lồi, dừng theo FW duality gap, trả `OptResult`) vào `optim/qp.py`.
- Thêm `test_frank_wolfe_tien_ve_nghiem_qp` vào `tests/test_qp.py` (56/56 test pass).
- Cập nhật `README.md`.

## Thêm Gradient chiếu (Projected GD) vào optim/qp.py – 2026-11-21
- Thêm `projected_gradient_descent` (tái sử dụng `project_onto_polytope`, dừng theo gradient mapping, trả `OptResult`) vào `optim/qp.py`.
- Thêm `test_projected_gradient_descent_khop_qp` vào `tests/test_qp.py` (55/55 test pass).
- Cập nhật `README.md`.

## Thêm Áp dụng thực tế/thuyendao.py (Con thuyền – Đảo QP) – 2026-11-21
- Tạo `Áp dụng thực tế/thuyendao.py` (`giai_thuyen_den_dao_tu_dinh`, `giai_thuyen_den_dao_tu_gh`, `giai_hai_mien_loi`, ghi rõ giả định toạ độ mẫu, JSON-serializable, log terminal, menu 2 chế độ) và gắn vào `Áp dụng thực tế/main.py` (mục `4`).
- Tạo `tests/test_boat_island.py` (3 test; tổng 54/54 test pass).
- Cập nhật `README.md` (thêm mục Giả định).

## Thêm optim/qp.py (Đa giác -> Gx<=h & chiếu điểm QP) – 2026-11-21
- Tạo `optim/qp.py` với `polygon_to_halfspaces`, `in_polytope`, `solve_qp` (`scipy` SLSQP + nhánh tuỳ chọn `cvxopt`), `project_onto_polytope`, `project_onto_polygon`, log terminal và menu 2 chế độ.
- Tạo `tests/test_qp.py` (3 test; tổng 51/51 test pass).
- Cập nhật `README.md`.

## Thêm Lagrange số (Newton-KKT) & đối chiếu giải tích vs số – 2026-11-20
- Thêm `solve_lagrange_numeric` (Newton trên hệ KKT dùng `np.linalg.solve`, lưu ma trận KKT từng bước), `_bien_dich_ham_tu_sympy` và `so_sanh_giai_tich_va_so` vào `optim/lagrange.py`.
- Thêm 2 test (`test_lagrange_so_va_doi_chieu_bai_mau`, `test_lagrange_so_phi_tuyen`) vào `tests/test_lagrange.py` (48/48 test pass).
- Cập nhật `README.md`.

## Thêm optim/lagrange.py (Lagrange giải tích SymPy) – 2026-11-20
- Cài `sympy` (`1.14.0`) vào `.venv` theo `requirements.txt`.
- Tạo `optim/lagrange.py` (`solve_lagrange_symbolic`, `giai_bai_mau_lagrange`, quy ước $L = f + \lambda^T h$, JSON-serializable, log terminal, menu 2 chế độ).
- Tạo `tests/test_lagrange.py` (2 test; tổng 46/46 test pass).
- Cập nhật `README.md`.

## Thêm phương pháp Newton (solve + giảm chấn) vào optim/descent.py – 2026-11-20
- Thêm `_giai_huong_newton` (dùng `np.linalg.solve`, điều chuẩn $(H + \tau I) \succ 0$) và `newton_method` (hỗ trợ `damped=True` với Armijo backtracking và `damped=False` Newton thuần) vào `optim/descent.py`.
- Thêm 2 test vào `tests/test_descent.py` (1 bước trên toàn phương; Damped Newton hội tụ khi Newton thuần phân kỳ; tổng 44/44 test pass).
- Cập nhật `README.md`.

## Thêm Momentum (Heavy-ball & Nesterov) vào optim/descent.py – 2026-11-20
- Thêm `_chay_momentum_chung`, `gradient_descent_heavy_ball` (Polyak) và `gradient_descent_nesterov` (NAG) vào `optim/descent.py`, trả về `OptResult`.
- Thêm `test_momentum_it_vong_lap_hon_gd_tren_ham_xau_dieu_kien` vào `tests/test_descent.py` (42/42 test pass).
- Cập nhật `README.md`.

## Thêm bước giảm dần & backtracking vào optim/descent.py – 2026-11-20
- Tái cấu trúc vòng lặp chung `_chay_gd_chung` và bổ sung `gradient_descent_diminishing` ($\alpha_0/\sqrt{k}$ hoặc $\alpha_0/k$), `gradient_descent_backtracking` (Armijo), `so_sanh_ba_kieu_buoc` vào `optim/descent.py`.
- Bổ sung 2 test vào `tests/test_descent.py` (41/41 test pass).
- Cập nhật `README.md`.

## Thêm optim/descent.py (GD bước cố định) – 2026-11-20
- Tạo `optim/descent.py` với `gradient_descent_fixed` trả về `OptResult`, hỗ trợ `HamThuNghiem` hoặc `(f, grad)`, điều kiện dừng `||grad f||_2 < tol` hoặc `max_iter`, bắt phân kỳ NaN/Inf, lưu `cac_buoc` JSON-serializable, log qua `get_logger("descent")`, và menu 2 chế độ.
- Tạo `tests/test_descent.py` (4 test; tổng 39/39 test pass).
- Cập nhật `README.md`.

## Định dạng bảng mẫu cắt trực quan (Cắt thanh) – 2026-11-20
- Thêm `_dinh_dang_bang_mau_cat` trong `Áp dụng thực tế/vantai2-maucat.py` để hiển thị bảng `Mẫu j | Loại i (l_i) | Chiều dài dùng | Phế liệu` (vẫn giữ ma trận `A` bên dưới cho LP/MILP và HTML).
- Cập nhật `README.md`.

## Thêm nghiệm nguyên MILP & so sánh LP vs MILP (Cắt thanh) – 2026-11-20
- Bổ sung `giai_cat_thanh_milp` (dùng `scipy.optimize.milp`) và `so_sanh_lp_va_milp` (kiểm tra $Z_{\text{LP}}^* \le \lceil Z_{\text{LP}}^* \rceil \le Z_{\text{MILP}}^*$ và Integrality Gap) vào `Áp dụng thực tế/vantai2-maucat.py`.
- Bổ sung `test_cat_thanh_milp_va_so_sanh_lp` vào `tests/test_cutting_stock.py` (35/35 test pass).
- Cập nhật `README.md`.

## Thêm Áp dụng thực tế/vantai2-maucat.py (Cắt thanh LP) – 2026-11-20
- Tạo `Áp dụng thực tế/vantai2-maucat.py` (`liet_ke_mau_cat`, `giai_cat_thanh_lp`, JSON-serializable, log terminal, menu 2 chế độ) và gắn vào `Áp dụng thực tế/main.py` (mục `3`).
- Tạo `tests/test_cutting_stock.py` (3 test; tổng 34/34 test pass).
- Cập nhật `README.md`.

## Thêm Áp dụng thực tế/vantai1.py (Vận tải cân bằng & mở) – 2026-11-20
- Tạo `Áp dụng thực tế/vantai1.py` (`can_bang_bai_toan_van_tai`, `giai_bai_toan_van_tai`, hỗ trợ thêm điểm thu giả khi dư cung và kho phát giả khi thiếu cung, JSON-serializable, log terminal, menu 2 chế độ) và gắn vào `Áp dụng thực tế/main.py` (mục `2`).
- Tạo `tests/test_transport.py` (2 test kiểm tra chi phí mở = cân bằng cho cả dư cung và thiếu cung; tổng 31/31 test pass).
- Cập nhật `README.md`.

## Thêm to_standard_form (biến bù & biến tự do) – 2026-11-20
- Thêm `to_standard_form` và `recover_from_standard` vào `optim/lp.py` (xử lý biến bù cho bất đẳng thức, tách biến tự do $x_j = x_j^+ - x_j^-$, dịch/đảo cận biến về dạng chuẩn $Az = b, z \ge 0$).
- Thêm 2 test vào `tests/test_lp.py` (biến bù + biến tự do và giải lại Bài toán Nhà xuất bản ở dạng chuẩn ra đúng `64 000`; tổng 29/29 test pass).
- Cập nhật `README.md`.

## Mở rộng Bài toán Nhà xuất bản tổng quát m x n – 2026-11-20
- Tổng quát hoá `Áp dụng thực tế/bai_toan_nha_xuat_ban.py` cho `m` nguồn x `n` đích (`tao_cau_hinh_tong_quat`, `_nhap_cau_hinh_tu_terminal`, `ma_tran_phuong_an`).
- Thêm `test_nha_xuat_ban_mo_rong_2x3` vào `tests/test_publisher.py` (27/27 test pass).
- Cập nhật `README.md`.

## Thêm thư mục Áp dụng thực tế & Bài toán Nhà xuất bản – 2026-11-20
- Tạo thư mục `Áp dụng thực tế/` với `main.py` (menu điều phối trung tâm) và `bai_toan_nha_xuat_ban.py` (giải 5 bước, log terminal, cấu trúc JSON-serializable cho HTML host, đối chiếu nghiệm tay `x=(800, 0, 0, 600)`, chi phí `64 000`).
- Tạo `tests/test_publisher.py` (2 test; tổng 26/26 test pass).
- Cập nhật `README.md`.

## Thêm optim/lp.py (LP & kiểm tra khả thi) – 2026-11-20
- Cài `scipy` (`1.18.1`) vào `.venv` theo `requirements.txt`.
- Tạo `optim/lp.py` với `solve_lp` (`scipy.optimize.linprog` HiGHS + nhánh tuỳ chọn `cvxopt` kèm `drop_redundant_rows` và tự dự phòng `scipy`), `check_feasible` (dung sai `1e-7`), log từng bước và menu 2 chế độ (test nhanh / tự nhập).
- Tạo `tests/test_lp.py` (5 test: giải LP nhỏ, LP có đẳng thức, bắt lỗi vi phạm ub/eq/bounds, `drop_redundant_rows`, nhánh dự phòng `cvxopt`; tổng 24/24 test pass).
- Cập nhật `README.md`.

## Gỡ tham chiếu STEP_PLAN.md – 2026-11-20
- Bỏ tham chiếu `STEP_PLAN.md` khỏi `AI_RULES.md` (Quy tắc 10) và `README.md` sau khi người dùng xoá file `STEP_PLAN.md` (giữ nguyên lịch sử log cũ theo quy tắc).

## Bước 5 – 2026-11-20
- Thêm 4 hàm vào `optim/test_functions.py`: `luy_thua_bac_bon` ($x^4$), `binh_phuong_tong_hai_bien` ($(x_1+x_2)^2$), `tri_tuyet_doi` ($|x|$, `kha_vi_bac_2=False`, `hess=None`), `ham_sin` ($\sin x$).
- Cập nhật `check_by_hessian` xử lý an toàn hàm không $C^2$ (`khong_ap_dung_khong_c2`), thêm `so_sanh_hai_phuong_phap` và `_in_bang_so_sanh` vào `optim/convexity.py` (mục `4` trong menu).
- Thêm test cho 4 hàm mới và bảng so sánh vào `tests/test_test_functions.py` và `tests/test_convexity.py` (19/19 test pass).
- Cập nhật `README.md`.

## Bước 4 – 2026-11-20
- Thêm `check_by_sylvester` và `_in_ket_qua_sylvester` vào `optim/convexity.py` (kiểm tra PD qua $n$ định thức con chính dẫn đầu $\Delta_k$ và PSD qua $2^n - 1$ định thức con chính $\det(H_I)$), cập nhật menu mục 3 (test nhanh phản ví dụ `[[0, 0], [0, -1]]` hoặc nhập ma trận).
- Thêm 2 test (`test_sylvester_phan_vi_du_bat_buoc`, `test_sylvester_pd_va_psd`) vào `tests/test_convexity.py` (17/17 test pass).
- Cập nhật `README.md`.

## Bước 3 – 2026-11-20
- Thêm `check_by_hessian` (điều kiện bậc 2 bằng trị riêng `np.linalg.eigvalsh`, phân loại PD/PSD/bất định) và `_in_ket_qua_hessian` vào `optim/convexity.py`, cập nhật menu 2 chế độ so sánh cả 2 phương pháp.
- Bổ sung 3 test cho `check_by_hessian` vào `tests/test_convexity.py` (15/15 test pass).
- Cập nhật `README.md`.

## Bước 2 – 2026-11-20
- Tạo `optim/convexity.py` với `check_by_definition` (lấy mẫu cặp điểm theo bất đẳng thức Jensen, `np.random.default_rng(seed)`, log qua `get_logger("convexity")`, trả về `dict` JSON-serializable kèm `cac_buoc` và giới hạn, menu 2 chế độ test nhanh / tự nhập).
- Tạo `tests/test_convexity.py` (5 test: `x1*x2` bị bác bỏ, `x1^2+x2^2` và `exp(x)` không bị bác bỏ, tái lập seed + JSON, callable tùy chỉnh).
- Cập nhật `README.md`.

## Hỗ trợ nhập và xuất phân số – 2026-11-20
- Sửa `_phan_tich_chuoi_diem` trong `optim/test_functions.py` dùng `fractions.Fraction` để nhận được phân số (`1/2`, `-3/4`).
- Thêm `_dinh_dang_so`, `_dinh_dang_vector`, `_dinh_dang_ma_tran` để xuất kết quả dạng phân số khi là số hữu tỉ gọn.
- Bổ sung quy tắc nhập/xuất phân số vào `AI_RULES.md`, cập nhật `tests/test_test_functions.py` và `README.md`.

## Sửa thoát gọn menu terminal (Ctrl+C / EOF) – 2026-11-20
- Bọc `chay_menu_terminal()` trong `try ... except (KeyboardInterrupt, EOFError)` ở `optim/test_functions.py` để thoát gọn khi nhấn `Ctrl+C` hoặc `Ctrl+D`.

## Cập nhật AI_RULES (menu test nhanh/nhập tay, log từng bước, ma trận chữ nhật) – 2026-11-20
- Bổ sung vào `AI_RULES.md` (Mục 4): yêu cầu 2 chế độ chạy thử (cấu hình sẵn + người dùng nhập), xuất log từng bước ra terminal, và định dạng ma trận hình chữ nhật (mỗi dòng 1 vector) phục vụ HTML.
- Cập nhật `README.md`.

## Quy ước HTML trực quan – 2026-11-20
- Bổ sung quy tắc vào `AI_RULES.md` (Mục 4): tách biệt tính toán và hiển thị, dữ liệu JSON-serializable, và lưu vết từng bước để tích hợp HTML trực quan.
- Cập nhật `README.md`.

## Bước 1 (cập nhật menu terminal) – 2026-11-20
- Bổ sung `_phan_tich_chuoi_diem` và `chay_menu_terminal` vào `optim/test_functions.py` để chọn hàm và nhập giá trị từ terminal.
- Bổ sung `test_phan_tich_chuoi_nhap_terminal` vào `tests/test_test_functions.py` (6/6 test pass).
- Cập nhật hướng dẫn chạy menu trong `README.md`.

## Bước 1 – 2026-11-20
- Thêm `optim/test_functions.py` với lớp `HamThuNghiem`, 3 hàm thử nghiệm (`tong_binh_phuong`, `tich_hai_bien`, `ham_mu_exp`) có đủ `f`, `grad`, `hess`, và `DANH_SACH_HAM` / `lay_ham_thu_nghiem`.
- Thêm `tests/test_test_functions.py` (5 test: kiểm tra giá trị tại điểm, đối chiếu sai phân hữu hạn, kiểm tra ngoại lệ).

## Stage 0 – 2026-11-20
- Bộ khung: logger, OptResult, AI_RULES, prompt log, 6 mẫu prompt, STEP_PLAN. Chưa có module tối ưu nào.
