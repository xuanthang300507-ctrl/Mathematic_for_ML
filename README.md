# Mathematic_for_ML

Bài tập lớn **Lập trình Phương pháp toán cho Máy học bằng Python với Vibe Coding**.
- Quy trình Phần A: [`flow/`](flow/) và [`pilot_report.md`](pilot_report.md)
- Các chương đã triển khai:
  - **Chương 1 (`chapters/ch1_linear_algebra/`):** Ma trận – Định thức – Hạng – Nghịch đảo Gauss–Jordan
  - **Chương 2 (`chapters/ch2_vector_spaces/`):** Không gian vector, Gram–Schmidt, Ánh xạ tuyến tính, Chéo hóa trực giao, Cholesky, PCA
  - **Chương 3 (`chapters/ch3_matrix_calculus/`):** Đạo hàm số, Gradient, Hessian, Quy tắc chuỗi, Hồi quy tuyến tính
  - **Chương 5 (`chapters/ch5_optimization/`):** Tính lồi, Sylvester, LP/MILP, GD/Momentum/Newton, Lagrange, QP, GP, Hồi quy Logistic L2
  - **Chương 6 (`chapters/ch6_estimation/`):** Đặc trưng mẫu, Khoảng tin cậy, OLS, MLE, MAP

---

## 1. Cài đặt môi trường (Python >= 3.10)

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install sympy cvxopt matplotlib jupyter
```

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install sympy cvxopt matplotlib jupyter
```

---

## 2. Chạy giao diện web trực quan toàn bộ bài tập lớn

Từ thư mục gốc `Mathematic_for_ML`:
```bash
python3 web_server.py
```
Sau đó mở trình duyệt tại:
- **Giao diện tổng hợp (Chương 1–6 & Ổ cắm Phần C):** `http://127.0.0.1:8080`
- **Giao diện trực quan động riêng Chương 5:** `http://127.0.0.1:8080/ch5/main.html`

*(Muốn đổi cổng, dùng `PORT=8081 python3 web_server.py`.)*

---

## 3. Chạy kiểm thử (`pytest`)

Từ thư mục gốc `Mathematic_for_ML`:

```bash
# Chương 1
PYTHONPATH=. pytest chapters/ch1_linear_algebra/tests -q

# Chương 2
PYTHONPATH=. pytest chapters/ch2_vector_spaces/tests -q

# Chương 6
PYTHONPATH=. pytest chapters/ch6_estimation/tests -q
```

**Chương 5 (có `.venv` và cấu hình riêng):**
```bash
cd chapters/ch5_optimization
.venv/bin/pytest -q          # Windows: .venv\Scripts\pytest -q
```

---

## 4. Chạy các script thực nghiệm & xuất biểu đồ

```bash
# Xuất các biểu đồ PNG của Chương 5 vào chapters/ch5_optimization/report/figures/
python3 chapters/ch5_optimization/scripts/generate_figures.py

# Chạy toàn bộ báo cáo tự động của Chương 5
python3 chapters/ch5_optimization/scripts/run_all.py

# Chạy thực nghiệm Chương 6
python3 -m chapters.ch6_estimation.experiments
```
