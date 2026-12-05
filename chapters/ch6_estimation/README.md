# Chương 6 — Đặc trưng mẫu và phương pháp ước lượng

Chương này cài đặt thống kê mẫu, khoảng tin cậy, hồi quy bình phương tối thiểu (OLS), ước lượng hợp lý cực đại (MLE) và ước lượng hậu nghiệm cực đại (MAP). Các bài thực nghiệm gồm đo độ phủ và độ chệch trên dữ liệu mô phỏng, ước lượng thu nhập từ bảng khoảng và đối chiếu hồi quy Gaussian MLE/MAP.

## Thực hành tay

- [Notebook thực hành đã khôi phục](thuc_hanh_chuong_6_khoi_phuc.ipynb) gồm mã từng chạy và các bản nháp tìm được trong lịch sử IPython.
- [Notebook mẫu](thuc_hanh_chuong_6.ipynb) có các ô thực hành trống để tự làm lại.
- [Hướng dẫn tính tay](xemthem/HuongDan.md) có dữ liệu mẫu, công thức và từng bước tính để đối chiếu.

## Mở giao diện thực hành

Để học cùng Chương 1, 2, 3 và 5, dùng [giao diện chung](../../README.md#chạy-giao-diện-chung) rồi chọn Chương 6. Mỗi phương pháp có câu hỏi, giả định, điều kiện nhập liệu và cách đọc kết quả.

- **Khoảng tin cậy** cập nhật đồ thị khi đổi giữa hai phía, cận dưới và cận trên. Dấu hình thoi chỉ ước lượng điểm, dấu tròn rỗng chỉ giới hạn miền tham số và mũi tên chỉ phía kéo dài vô hạn.
- **Thống kê mẫu** có biểu đồ tròn cạnh bảng phân bố. Khi có nhiều nhóm, biểu đồ gộp các nhóm nhỏ để dễ đọc. Bảng vẫn có đủ các nhóm.
- **Thực nghiệm độ phủ** có biểu đồ thanh trên cùng thang 0–100% và vạch chỉ mức tin cậy danh định.

Từ thư mục gốc dự án, chạy máy chủ bằng môi trường Python đã cài các thư viện của chương.

~~~powershell
.\.venv\Scripts\python.exe -m chapters.ch6_estimation.web_server
~~~

Mở [giao diện Chương 6](http://127.0.0.1:8001/main.html) để nhập dữ liệu, tính lại kết quả hoặc xem các thí nghiệm đã lưu. Nhấn `Ctrl+C` trong cửa sổ chạy máy chủ để dừng.

## Hồ sơ chương

| Tệp hoặc thư mục | Nội dung |
| --- | --- |
| [spec.md](spec.md) | Công thức, đầu vào, đầu ra, trường hợp biên và tiêu chí kiểm chứng |
| [src/](src/) và [tests/](tests/) | Mã cài đặt và kiểm thử, gồm test tích hợp Chương 1, 3 và 5 |
| [analysis.md](analysis.md) | Phân tích kết quả và trả lời câu hỏi phản biện |
| [prompts.md](prompts.md) | Các prompt tiêu biểu theo yêu cầu nộp bài |
| [docs/PROMPT_LOG.md](docs/PROMPT_LOG.md) | Nhật ký prompt riêng của Chương 6 |
| [experiments.py](experiments.py) và [verify_results.py](verify_results.py) | Chạy mô phỏng, tạo hình và đối chiếu kết quả |
| [test_report.md](test_report.md), [issues.md](issues.md) và [evidence/](evidence/) | Báo cáo kiểm thử, lỗi và cách sửa, cùng kết quả gốc |

OLS dùng nghịch đảo Gauss–Jordan của Chương 1 và gradient hồi quy của Chương 3. Gradient Chương 3 tính trên tổng bình phương sai số nên Chương 6 chia cho số quan sát để thu được gradient MSE. Phần ước lượng số dùng Gradient Descent có tìm bước Armijo của Chương 5.

## Cài đặt và kiểm thử

Dùng Python 3.10 trở lên. Chạy các lệnh PowerShell từ thư mục gốc `Mathematic_for_ML`. Nếu dự án đã có `.venv`, bỏ qua lệnh tạo môi trường.

~~~powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe -m pytest chapters/ch6_estimation/tests -q
~~~

Với môi trường tạo bằng uv, cài bằng `uv pip install --python .venv/Scripts/python.exe -r requirements.txt`. Khi mở notebook, chọn kernel Python từ môi trường ở gốc dự án.

## Chạy thí nghiệm và đối chiếu kết quả

Dùng cùng thư mục đầu ra cho hai lệnh. Ví dụ dưới đây tạo một thư mục trong vùng tạm của hệ thống để lưu kết quả lần chạy mới.

~~~powershell
$ch6Output = Join-Path $env:TEMP ("ch6-estimation-" + [guid]::NewGuid().ToString("N"))
.venv/Scripts/python.exe -m chapters.ch6_estimation.experiments --output-dir $ch6Output
.venv/Scripts/python.exe -m chapters.ch6_estimation.verify_results --evidence-dir $ch6Output
$ch6Output
~~~

Thí nghiệm chạy 10.000 mẫu cho từng kịch bản khoảng tin cậy và xuất JSON cùng các hình. Lệnh kiểm chứng đối chiếu kết quả với công thức, nghiệm tham chiếu và các ngưỡng trong đặc tả.

- Kết quả đã lưu gồm [thí nghiệm](evidence/review_2026_11_23/results.json), [đối chiếu tham số](evidence/review_2026_11_23/oracle_metrics.json) và [biểu đồ độ phủ](evidence/coverage.png).
- Xem cách đọc kết quả, các lần chạy test và trạng thái Gate 2 trong [báo cáo kiểm thử](test_report.md).

## Tài liệu xem thêm

Thư mục [xemthem/](xemthem/) tập hợp các bài [hướng dẫn tính tay](xemthem/HuongDan.md), [bản tra nhanh](xemthem/INSTRUCTIONS_QUICK_REF.txt) và các bản đánh giá, chỉ mục, ghi chú tiến độ để tham khảo. Dùng lệnh và đường dẫn trong README này khi chạy bản hiện tại.
