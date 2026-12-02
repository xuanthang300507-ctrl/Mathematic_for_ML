# optim_system – Chương 5 (Các bài toán tối ưu)

**Tích hợp Chương6 — 2026-11-23:** `optim/descent.py` hỗ trợ import theo
package từ gốc repository, dùng chung GD Armijo cho MLE/MAP. Hết ngân sách
backtracking sẽ giữ điểm cũ và báo không hội tụ. Tên thư mục `Áp dụng thực tế`
đã sửa lỗi mã hóa (giữ nguyên SHA256 của các tệp). Kết quả kiểm thử và phạm vi
rà soát: `../ch6_estimation/review_2026_11_23.md`.

Trạng thái: **Hoàn thiện đầy đủ các module Chương 5, giao diện HTML trực quan động (`main.html`) và báo cáo tổng hợp (`report/results.md`)**.

Giao diện chung mở Chương 5 tại bài Con thuyền – Đảo. Bài này giải thích điều kiện lồi, kiểm tra thứ tự và tính lồi của các đỉnh rồi hiển thị điểm gần nhất cùng bộ giải thực tế. [Cách chạy giao diện chung](../../README.md#chạy-giao-diện-chung)

Khi sửa vị trí thuyền hoặc các đỉnh đảo, đọc thông báo ngay dưới ô nhập. Mỗi đỉnh cần đúng hai tọa độ. Có thể viết phân số như `1/2` và dùng dấu chấm cho số thập phân. Với lỗi ở danh sách đỉnh, thông báo chỉ ra dòng liên quan khi xác định được.

Các bài thực hành hiển thị công thức và chú giải cạnh ô nhập. Kết quả số rất nhỏ dùng ký hiệu khoa học với số mũ, ví dụ $2.5\times10^{-8}$.

> [!IMPORTANT]
> ## 🚀 Hướng dẫn cài đặt & chạy nhanh trên máy mới (dành cho người tải về lần đầu)
> **Yêu cầu:** Python $\ge 3.10$.
>
> ### Bước 1 (Chỉ làm 1 lần đầu để tạo môi trường & cài thư viện)
> **macOS / Linux:**
> ```bash
> python3 -m venv .venv
> .venv/bin/pip install numpy scipy sympy pytest
> ```
> **Windows (PowerShell / CMD):**
> ```powershell
> python -m venv .venv
> .venv\Scripts\pip install numpy scipy sympy pytest
> ```
> *(Tuỳ chọn: nếu muốn cài thêm `matplotlib`, `cvxopt`, `jupyter`, chạy `pip install -r requirements.txt`.)*
>
> ### Bước 2: Mở giao diện trực quan HTML động
> ```bash
> .venv/bin/python scripts/web_server.py      # Windows: .venv\Scripts\python scripts/web_server.py
> ```
> Sau đó mở trình duyệt tại: **http://127.0.0.1:8000/main.html**
>
> *(Nếu chưa có sẵn `report/results.json`, chạy `.venv/bin/python scripts/run_all.py` một lần để tạo báo cáo.)*

## Kiểm chứng bài toán thực tế

- **Nhà xuất bản.** Biến $x_{ij}\ge 0$ là lượng hàng đi từ kho $i$ đến điểm nhận $j$. Mô hình tối thiểu hóa tổng chi phí $\sum_{i,j}c_{ij}x_{ij}$, đáp ứng đúng nhu cầu từng điểm nhận và giới hạn theo tồn kho. Thêm một biến bù cho mỗi giới hạn tồn kho để được dạng chuẩn.
- **Cắt thanh.** Biến $x_j\ge 0$ là số lần dùng mẫu cắt $j$ trong bài LP nới lỏng. Mô hình tối thiểu hóa $\sum_j x_j$ với sản lượng $Ax\ge d$. Dạng chuẩn là $-Ax+s=-d$, với $z=(x,s)\ge 0$. Cận dưới độc lập là tổng chiều dài cần cắt chia cho chiều dài một thanh gốc.
- Báo cáo ghi nghiệm và phần dư của hai bài LP, cùng điểm chiếu của Con thuyền – Đảo và bộ giải QP thực tế. Cài `cvxopt` để tái lập phép kiểm chứng QP bằng đúng bộ giải của đề. [Báo cáo Markdown](report/results.md) · [Ma trận và nghiệm JSON](report/results.json)
- Khi có Matplotlib, `scripts/run_all.py` xuất hình đường đồng mức và quỹ đạo GD, Momentum, Newton. [Hình quỹ đạo](report/figures/descent_contours.png)

## Cấu trúc hiện tại
- `optim/test_functions.py`: 7 hàm thử nghiệm (`tong_binh_phuong`, `tich_hai_bien`, `ham_mu_exp`, `luy_thua_bac_bon`, `binh_phuong_tong_hai_bien`, `tri_tuyet_doi`, `ham_sin`) với `f`, `grad`, `hess` (hoặc `None` nếu không $C^2$), kèm menu nhập giá trị (hỗ trợ phân số và xuất phân số) từ terminal (`chay_menu_terminal`, thoát gọn bằng `0` hoặc `Ctrl+C`).
- `optim/convexity.py`: `check_by_definition`, `check_by_hessian` (tự bỏ qua an toàn với hàm không $C^2$), `check_by_sylvester`, `so_sanh_hai_phuong_phap`, xuất log từng bước, trả về `dict` JSON-serializable và có menu test nhanh / tự nhập.
- `optim/lp.py`: `solve_lp` (dùng `scipy.optimize.linprog` HiGHS, có nhánh tuỳ chọn `cvxopt` với `drop_redundant_rows` và tự dự phòng `scipy`), `check_feasible` (dung sai mặc định `1e-7`), `to_standard_form` & `recover_from_standard` (biến bù, biến tự do, dịch cận về $Az=b, z \ge 0$), xuất log & menu 2 chế độ (test nhanh / tự nhập).
- `optim/descent.py`: `gradient_descent_fixed`, `gradient_descent_diminishing` ($\alpha_0/\sqrt{k}$ hoặc $\alpha_0/k$), `gradient_descent_backtracking` (Armijo), `gradient_descent_heavy_ball` (Polyak), `gradient_descent_nesterov` (NAG), `newton_method` (dùng `np.linalg.solve`, có giảm chấn Armijo & điều chuẩn $\tau I$), `so_sanh_ba_kieu_buoc` (dừng khi $\|\nabla f\|_2 < \text{tol}$ hoặc `max_iter`, trả `OptResult`), xuất log & menu 2 chế độ (test nhanh / tự nhập).
- `optim/lagrange.py`: `solve_lagrange_symbolic` (SymPy, quy ước $L = f + \lambda^T h$), `solve_lagrange_numeric` (Newton-Raphson trên hệ KKT dùng `np.linalg.solve`), `so_sanh_giai_tich_va_so` (sai khác $< 10^{-8}$, JSON-serializable cho HTML), xuất log & menu 2 chế độ (test nhanh / tự nhập).
- `optim/qp.py`: `polygon_to_halfspaces` (đa giác lồi $\to Gx \le h$), `in_polytope`, `solve_qp` (SLSQP + nhánh tuỳ chọn `cvxopt` có `drop_redundant_rows`), `project_onto_polytope` / `project_onto_polygon`, `projected_gradient_descent` (Gradient chiếu), `frank_wolfe` (Conditional Gradient không cần phép chiếu, trả `OptResult`), xuất log & menu 2 chế độ (test nhanh / tự nhập).
- `optim/gp.py`: `Posynomial`, `solve_gp` (đổi biến log $y = \ln x$ về bài toán lồi Log-Sum-Exp), `giai_bai_toan_hinh_hop` ($V = 8 \Rightarrow S^* = 24$), xuất log & menu 2 chế độ (test nhanh / tự nhập).
- `Áp dụng thực tế/`: thư mục chứa các bài toán thực tế có cấu hình từng bước + dữ liệu JSON-serializable cho HTML host:
  - `Áp dụng thực tế/main.py`: menu điều phối trung tâm tới các bài toán thực tế.
  - `Áp dụng thực tế/bai_toan_nha_xuat_ban.py`: Bài toán Nhà xuất bản tổng quát `m` NXB $\times$ `n` đích đến (mặc định 2x2 ra `x=(800, 0, 0, 600)`, chi phí `64 000`; hỗ trợ vòng lặp nhập `m`, `n`, tồn kho, nhu cầu và ma trận đơn giá `m x n`, qua `check_feasible`).
  - `Áp dụng thực tế/vantai1.py`: Bài toán Vận tải cân bằng và Vận tải mở (tự động thêm điểm thu giả hoặc kho phát giả đơn giá `0`, đối chiếu chi phí mở = cân bằng, qua `check_feasible`).
  - `Áp dụng thực tế/vantai2-maucat.py`: Bài toán Cắt thanh (liệt kê mẫu cắt tối đại dạng bảng `Mẫu j | Loại i | Chiều dài dùng | Phế liệu`, giải LP nới lỏng, giải nghiệm nguyên `scipy.optimize.milp` và đối chiếu LP vs MILP kèm Integrality Gap, qua `check_feasible`).
  - `Áp dụng thực tế/thuyendao.py`: Bài toán Con thuyền – Đảo (tìm điểm cập bờ gần nhất trên đa giác lồi $Gx \le h$ và khoảng cách giữa 2 miền lồi bằng QP, qua `in_polytope`).
- `main.html` & `scripts/web_server.py`: giao diện web trực quan động (6 tab: Tính lồi/Sylvester, hoạt ảnh quỹ đạo GD/Momentum/Newton, LP NXB/Vận tải/Cắt thanh, Lagrange SymPy vs KKT, Con thuyền–Đảo + hoạt ảnh PGD/Frank–Wolfe, Quy hoạch hình học GP).
- `optim/logger.py`, `optim/result.py`: logging (hỗ trợ xuất JSON Lines vào `logs/experiments.jsonl`) và cấu trúc `OptResult`.
- `tests/test_test_functions.py`, `tests/test_convexity.py`, `tests/test_lp.py`, `tests/test_publisher.py`, `tests/test_transport.py`, `tests/test_cutting_stock.py`, `tests/test_descent.py`, `tests/test_lagrange.py`, `tests/test_qp.py`, `tests/test_boat_island.py`, `tests/test_gp.py`: kiểm thử cho các module hiện có.
- `AI_RULES.md`: đã bổ sung quy ước tách biệt dữ liệu thuần & JSON-serializable, 2 chế độ chạy thử (cấu hình sẵn + nhập tay), log từng bước ra terminal và định dạng ma trận chữ nhật cho HTML.

## Giả định
- **Bài toán Con thuyền – Đảo (`Áp dụng thực tế/thuyendao.py`):** Đề gốc trong slide nêu dạng tổng quát $(a, D = \{x \mid Gx \le h\})$ chưa cố định toạ độ số cụ thể, nên cấu hình test nhanh mặc định giả định thuyền tại $a = (6, 4)$ và đảo là tứ giác lồi $[(1,1), (4,1), (4,3), (2,4)]$. Người dùng có thể nhập toạ độ khác ở chế độ nhập tay.

Lệnh:
- Chạy giao diện trực quan HTML động: `.venv/bin/python scripts/web_server.py` (mở `http://127.0.0.1:8000/main.html`)
- Chạy toàn bộ thí nghiệm và tạo báo cáo: `.venv/bin/python scripts/run_all.py` (xuất `report/results.md` và `report/results.json`)
- Chạy menu nhập tay hàm thử nghiệm: `.venv/bin/python optim/test_functions.py`
- Chạy menu kiểm tra tính lồi: `.venv/bin/python optim/convexity.py`
- Chạy menu Quy hoạch tuyến tính (LP): `.venv/bin/python optim/lp.py`
- Chạy menu Gradient Descent: `.venv/bin/python optim/descent.py`
- Chạy menu Nhân tử Lagrange: `.venv/bin/python optim/lagrange.py`
- Chạy menu Quy hoạch toàn phương (QP): `.venv/bin/python optim/qp.py`
- Chạy menu Quy hoạch hình học (GP): `.venv/bin/python optim/gp.py`
- Chạy menu Áp dụng thực tế: `.venv/bin/python "Áp dụng thực tế/main.py"`
- Chạy test: `.venv/bin/pytest -q` hoặc `python3 scripts/run_tests.py`
- Ghi prompt log: `python3 scripts/log_prompt.py --interactive`
