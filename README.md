# Mathematic_for_ML

Bài tập lớn Phương pháp toán cho Máy học bằng Python. Giao diện thực hành dùng chung cho Chương 1, 2, 3, 5 và 6. Mỗi bài dẫn từ câu hỏi đến điều kiện áp dụng, dữ liệu mẫu và kết quả tính từ mã Python của chương.

## Tác giả

- **Tác giả:** Thang (Victor) Nguyen
- **Đồng tác giả:** Trần Thị Thu Hằng, Nguyễn Võ Hưng Phát, Tăng Quốc Anh và Lưu Minh Hoà.

## Thành viên và phân công

| Họ và tên | Chương phụ trách |
| --- | --- |
| Trần Thị Thu Hằng | Chương 1 |
| Nguyễn Võ Hưng Phát | Chương 2 |
| Tăng Quốc Anh | Chương 3 |
| Lưu Minh Hoà | Chương 5 |
| Nguyễn Xuân Thắng | Chương 6 |

## Chạy giao diện chung

Cần Python 3.10 trở lên. Chạy từ thư mục gốc của dự án. Nếu đã có `.venv`, có thể dùng lại môi trường đó.

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe web_app.py
```

**macOS và Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python web_app.py
```

Với môi trường tạo bằng uv, thay lệnh cài phụ thuộc trên Windows bằng `uv pip install --python .venv/Scripts/python.exe -r requirements.txt`.

Mở [giao diện chung](http://127.0.0.1:8000/) và chọn một chương trên thanh điều hướng. Máy chủ chỉ lắng nghe trên máy đang chạy. Dùng `--port 8040` nếu cổng mặc định đã được sử dụng. Nhấn `Ctrl+C` trong cửa sổ khởi chạy để dừng máy chủ.

## Bài thực hành theo chương

| Chương | Nội dung trong giao diện | Một câu hỏi để bắt đầu |
| --- | --- | --- |
| [1 — Ma trận và định thức](chapters/ch1_linear_algebra/spec.md) | Nhân ma trận, nghịch đảo và hạng, so sánh hai cách tính định thức, nhận dạng ma trận. | Hai kích thước này có nhân được không? |
| [2 — Không gian vector](chapters/ch2_vector_spaces/spec.md) | Cơ sở, Gram–Schmidt, ảnh và hạt nhân, đổi cơ sở, chéo hóa Jacobi, Cholesky. | Khi nào ma trận đối xứng có khai triển Cholesky? |
| [3 — Giải tích ma trận](chapters/ch3_matrix_calculus/README.md) | Gradient, Hessian, khai triển Taylor và đạo hàm của hàm mất mát hồi quy. | Sai phân trung tâm lệch bao nhiêu so với đạo hàm giải tích? |
| [5 — Các bài toán tối ưu](chapters/ch5_optimization/README.md) | Tính lồi, GD và Newton, LP, Lagrange, Con thuyền – Đảo và quy hoạch hình học. | Vì sao tìm điểm trong đa giác lồi gần con thuyền nhất là một bài toán lồi? |
| [6 — Đặc trưng mẫu và ước lượng](chapters/ch6_estimation/README.md) | Thống kê mẫu, khoảng tin cậy, hồi quy, MLE, MAP và thí nghiệm. | Chọn khoảng Student, khoảng biết phương sai hay Wilson trong trường hợp nào? |

Dùng nút **Nạp ví dụ** ở bài thực hành để có dữ liệu xuất phát. Đọc các điều kiện, đổi một giá trị và chạy lại để quan sát điều gì thay đổi. Chương 6 chỉ ra các điều kiện kiểm tra trực tiếp từ số đã nhập và các giả định đến từ cách lấy mẫu hoặc mô hình.

Với Chương 5, giao diện dùng CVXOPT cho bài Con thuyền – Đảo khi thư viện có mặt. Khi thiếu CVXOPT, bộ giải chuyển sang SciPy và giao diện hiển thị tên bộ giải thực tế. Muốn cài CVXOPT trên Windows, chạy `.venv/Scripts/python.exe -m pip install cvxopt`. Có thể dùng `uv pip install --python .venv/Scripts/python.exe cvxopt` với môi trường uv.

## Kiểm thử và tái lập kết quả

Chạy từ thư mục gốc trên Windows. Trên macOS hoặc Linux, thay đường dẫn Python bằng `.venv/bin/python`.

```powershell
.venv/Scripts/python.exe -m pytest -q
.venv/Scripts/python.exe chapters/ch5_optimization/scripts/run_all.py
.venv/Scripts/python.exe -m chapters.ch6_estimation.experiments --output-dir ./.ch6-results
.venv/Scripts/python.exe -m chapters.ch6_estimation.verify_results --evidence-dir ./.ch6-results
```

Lệnh Chương 5 tạo [báo cáo Markdown, JSON và hình](chapters/ch5_optimization/report/results.md). Hai lệnh Chương 6 chạy mô phỏng vào `.ch6-results` và đối chiếu với công thức cùng các ngưỡng của chương. Có thể dùng một thư mục đầu ra khác cho cả hai lệnh.

## Cấu trúc dự án

- `web_app.py` phục vụ `index.html`, tài nguyên giao diện trong `assets/` và các phép tính của từng chương.
- `chapters/` chứa mã toán học, kiểm thử, đặc tả, báo cáo và bài thực hành. Chương 6 dùng lại Gauss–Jordan của Chương 1, gradient hồi quy của Chương 3 và GD Armijo của Chương 5.
- [Quy trình Vibe Coding](flow/RULES.md) và [kế hoạch nâng cấp giao diện](KE_HOACH_GIAO_DIEN.md) ghi cách triển khai và kiểm chứng.
- [Notebook thực hành Chương 6](chapters/ch6_estimation/thuc_hanh_chuong_6.ipynb) cung cấp các bài mẫu và ô để tự làm. [Hướng dẫn tính tay](chapters/ch6_estimation/xemthem/HuongDan.md) có dữ liệu và phép tính để đối chiếu.

Phạm vi giao diện chung theo yêu cầu hiện tại gồm Chương 1, 2, 3, 5 và 6.
