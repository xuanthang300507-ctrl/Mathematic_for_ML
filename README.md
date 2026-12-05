# Phương pháp toán cho Máy học

Bài tập lớn môn Phương pháp toán cho Máy học, viết bằng Python. Dự án gom bài làm của năm chương vào một trang web thực hành. Mỗi bài đi theo một trình tự: câu hỏi, điều kiện áp dụng, dữ liệu mẫu, rồi kết quả tính bằng mã Python của chương. Người học đổi dữ liệu và chạy lại để thấy kết quả thay đổi thế nào.

Bản trực tuyến: https://mathematic-for-ml-ecru.vercel.app

## Nội dung và phân công

| Chương | Chủ đề | Bài thực hành trong giao diện | Phụ trách | Mã sinh viên |
| --- | --- | --- | --- | --- |
| [1](chapters/ch1_linear_algebra/spec.md) | Ma trận và định thức | Nhân ma trận, nghịch đảo, định thức, nhận dạng ma trận | Trần Thị Thu Hằng | `066306012819` |
| [2](chapters/ch2_vector_spaces/spec.md) | Không gian vector | Cơ sở, Gram–Schmidt, ảnh và hạt nhân, đổi cơ sở, chéo hóa, Cholesky | Nguyễn Võ Hưng Phát | `052207012957` |
| [3](chapters/ch3_matrix_calculus/README.md) | Giải tích ma trận | Gradient, Hessian, khai triển Taylor, đạo hàm của hàm mất mát hồi quy | Tăng Quốc Anh | `064206009890` |
| [5](chapters/ch5_optimization/README.md) | Các bài toán tối ưu | Tính lồi, GD và Newton, quy hoạch tuyến tính, Lagrange, Con thuyền – Đảo | Lưu Minh Hoà | `038206015438` |
| [6](chapters/ch6_estimation/README.md) | Đặc trưng mẫu và ước lượng | Thống kê mẫu, khoảng tin cậy, hồi quy, MLE, MAP | Nguyễn Xuân Thắng | `060207005808` |

Giao diện chung chỉ gồm Chương 1, 2, 3, 5 và 6. Chương 4 chưa có nội dung và không nằm trong phạm vi hiện tại.

## Mô tả từng chương

### Chương 1. Ma trận và định thức

Chương này xây các phép toán ma trận từ đầu: chuyển vị, cộng, nhân theo tổng tích hàng–cột và lũy thừa. Mã nhận dạng ma trận bậc thang, tam giác trên, tam giác dưới, đường chéo, đối xứng và Hermitian. Định thức được tính bằng hai cách, khai triển Laplace đệ quy và khử về dạng tam giác có theo dõi dấu khi đổi hàng, rồi so sánh thời gian chạy. Hạng tìm bằng đưa về dạng bậc thang. Nghịch đảo tìm bằng Gauss–Jordan có chọn pivot và bằng công thức ma trận phụ hợp, và báo rõ trường hợp ma trận suy biến. Mã tự cài không dùng `np.linalg.inv`. NumPy chỉ dùng để đối chiếu kết quả.

- **Bài trong giao diện:** nhân hai ma trận, tìm nghịch đảo, tính định thức, nhận dạng ma trận.
- **Câu hỏi để bắt đầu:** hai kích thước này có nhân được không?
- **Điều kiện hay gặp:** tích AB chỉ tồn tại khi số cột của A bằng số hàng của B. Nghịch đảo và định thức chỉ xác định cho ma trận vuông, và nghịch đảo chỉ tồn tại khi định thức khác 0.
- **Tài liệu:** [đặc tả](chapters/ch1_linear_algebra/spec.md) có cơ sở lý thuyết, quy ước ký hiệu và tiêu chí kiểm chứng.

### Chương 2. Không gian vector

Chương này xét hệ vector, ánh xạ tuyến tính và các phân rã ma trận. Nội dung gồm độc lập tuyến tính, hạng và cơ sở, đổi cơ sở, trực chuẩn hóa Gram–Schmidt, ảnh và hạt nhân của ánh xạ tuyến tính, chéo hóa trực giao ma trận đối xứng bằng phép quay Jacobi, và khai triển Cholesky với tiêu chuẩn Sylvester. Mã tự cài không dùng `np.linalg.qr`, `np.linalg.cholesky` hay `np.linalg.eigh`. Các hàm này chỉ xuất hiện trong phần đối chiếu.

- **Bài trong giao diện:** kiểm tra cơ sở, Gram–Schmidt, tìm ảnh và hạt nhân, đổi tọa độ giữa hai cơ sở, chéo hóa trực giao, khai triển Cholesky.
- **Câu hỏi để bắt đầu:** khi nào ma trận đối xứng có khai triển Cholesky?
- **Điều kiện hay gặp:** Gram–Schmidt giữ nguyên số vector khi hệ độc lập tuyến tính. Chéo hóa trực giao cần ma trận vuông và đối xứng. Cholesky cần thêm điều kiện xác định dương.
- **Quy ước đổi cơ sở:** ma trận C thỏa B\*C = S\*, nên tọa độ [u]ᵦ = C[u]ₛ. Hệ vector nhập theo hàng, ma trận cơ sở nhập theo cột.
- **Tài liệu:** [đặc tả](chapters/ch2_vector_spaces/spec.md).

### Chương 3. Giải tích ma trận

Chương này đưa đạo hàm vào ngôn ngữ ma trận và nối với học máy. Nội dung gồm gradient tính bằng sai phân số và bằng công thức giải tích, Jacobian, Hessian, khai triển Taylor bậc một và bậc hai, và gradient của hàm mất mát trong hồi quy tuyến tính. Gradient hồi quy của chương này được Chương 6 dùng lại.

- **Bài trong giao diện:** gradient (so sánh hai cách sai phân), Hessian (đọc dấu độ cong), Taylor (so sánh bậc một và bậc hai), hồi quy (tìm hướng giảm sai số).
- **Câu hỏi để bắt đầu:** sai phân trung tâm lệch bao nhiêu so với đạo hàm giải tích?
- **Tài liệu:** [README của chương](chapters/ch3_matrix_calculus/README.md) và [kết quả bài tập](chapters/ch3_matrix_calculus/ket_qua_bai_tap.md).

### Chương 5. Các bài toán tối ưu

Chương này giải các bài toán tối ưu từ lý thuyết đến ứng dụng. Nội dung gồm kiểm tra tính lồi (theo định nghĩa, theo Hessian và theo tiêu chuẩn Sylvester), các thuật toán lặp (gradient descent với bước cố định, giảm dần và Armijo, Heavy-ball, Nesterov, Newton), quy hoạch tuyến tính, nhân tử Lagrange, quy hoạch toàn phương trên đa giác lồi, và quy hoạch hình học bằng đổi biến logarit. Các bài thực tế gồm bài toán nhà xuất bản, cắt thanh và vận tải. Chương 6 dùng lại gradient descent Armijo của chương này.

- **Bài trong giao diện:** tính lồi và Sylvester, thuật toán lặp với quỹ đạo trên đường đồng mức, bài LP thực tế, nhân tử Lagrange (SymPy đối chiếu Newton–KKT), Con thuyền – Đảo, quy hoạch hình học.
- **Con thuyền – Đảo:** tìm điểm trong một đa giác lồi gần con thuyền nhất. Bài này cho thấy hàm bình phương khoảng cách là hàm lồi, miền khả thi là giao các nửa mặt phẳng, và đa giác lõm làm điều kiện lồi không còn thỏa. Giao diện hiển thị cả tên bộ giải đang dùng (CVXOPT hoặc SciPy).
- **Câu hỏi để bắt đầu:** vì sao tìm điểm trong đa giác lồi gần con thuyền nhất là một bài toán lồi?
- **Tài liệu:** [README của chương](chapters/ch5_optimization/README.md) và [báo cáo kết quả](chapters/ch5_optimization/report/results.md).

### Chương 6. Đặc trưng mẫu và ước lượng

Chương này đi từ dữ liệu mẫu đến ước lượng tham số. Nội dung gồm thống kê mẫu, khoảng tin cậy (khoảng Student, khoảng khi biết phương sai và khoảng Wilson), hồi quy bình phương tối thiểu OLS, ước lượng hợp lý cực đại MLE và ước lượng hậu nghiệm cực đại MAP. Các thí nghiệm mô phỏng đo độ phủ và độ chệch, ước lượng thu nhập từ bảng khoảng, và đối chiếu hồi quy Gaussian giữa MLE và MAP. OLS dùng nghịch đảo Gauss–Jordan của Chương 1 và gradient của Chương 3.

- **Bài trong giao diện:** thống kê mẫu, khoảng tin cậy, hồi quy OLS, ước lượng MLE, ước lượng MAP, thực nghiệm.
- **Câu hỏi để bắt đầu:** chọn khoảng Student, khoảng biết phương sai hay Wilson trong trường hợp nào?
- **Điều kiện hay gặp:** giao diện tách các điều kiện kiểm tra trực tiếp được từ số đã nhập khỏi các giả định đến từ cách lấy mẫu hoặc mô hình, vốn không kiểm tra được từ dữ liệu.
- **Tài liệu:** [README của chương](chapters/ch6_estimation/README.md) và [hướng dẫn tính tay](chapters/ch6_estimation/xemthem/HuongDan.md).

## Giao diện nhập liệu

- **Chương 1 và 2** nhập ma trận bằng lưới ô. Mỗi ma trận có hai ô **Số hàng** và **Số cột** (từ 1 đến 12). Các ô phần tử mang nhãn như A11, A12, B21. Đổi kích cỡ thì lưới đổi theo và giữ lại các giá trị đã điền.
- Ô nhận số thập phân (`0.5`) và phân số (`1/2`). Ô sai hoặc để trống được viền đỏ kèm thông báo chỉ rõ ô nào.
- Mỗi bài có một dữ liệu mẫu riêng. Nút **Nạp mẫu** điền lại dữ liệu đó. Nút thứ hai nạp một ca đặc biệt, ví dụ ma trận suy biến hoặc hai kích thước không nhân được, để xem thông báo khi điều kiện không thỏa.
- Khung **Điều kiện và kết quả** nêu câu hỏi của bài, công thức, các điều kiện cần kiểm tra, rồi hiển thị kết quả.

## Chạy trên máy

Cần Python 3.10 trở lên. Chạy các lệnh từ thư mục gốc của dự án.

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

Mở http://127.0.0.1:8000/ rồi chọn chương trên thanh điều hướng. Máy chủ chỉ lắng nghe trên máy đang chạy. Thêm `--port 8040` nếu cổng 8000 đã bị dùng. Nhấn `Ctrl+C` để dừng.

Môi trường tạo bằng uv cài phụ thuộc bằng `uv pip install --python .venv/Scripts/python.exe -r requirements.txt`.

### Thư viện CVXOPT (tùy chọn)

Chương 5 dùng CVXOPT cho bài Con thuyền – Đảo khi thư viện có mặt. Nếu thiếu, bộ giải chuyển sang SciPy và giao diện ghi rõ tên bộ giải đang dùng. Cài CVXOPT bằng `.venv/Scripts/python.exe -m pip install cvxopt`.

## Kiểm thử và tái lập kết quả

Trên macOS hoặc Linux, thay `.venv/Scripts/python.exe` bằng `.venv/bin/python`.

```powershell
.venv/Scripts/python.exe -m pytest -q
.venv/Scripts/python.exe chapters/ch5_optimization/scripts/run_all.py
.venv/Scripts/python.exe -m chapters.ch6_estimation.experiments --output-dir ./.ch6-results
.venv/Scripts/python.exe -m chapters.ch6_estimation.verify_results --evidence-dir ./.ch6-results
```

- Lệnh đầu chạy toàn bộ test của các chương và test tích hợp HTTP trong `integration/`. Lần kiểm tra gần nhất có 2397 test đạt, kèm 2 cảnh báo số học từ các ca biên.
- Lệnh thứ hai tạo [báo cáo Chương 5](chapters/ch5_optimization/report/results.md) dạng Markdown, JSON và hình.
- Hai lệnh cuối chạy mô phỏng Chương 6 vào `.ch6-results`, rồi đối chiếu kết quả với công thức và các ngưỡng của chương. Có thể dùng thư mục đầu ra khác cho cả hai lệnh.

## Cấu trúc dự án

```text
.
├── app.py              Điểm vào Flask cho Vercel
├── web_app.py          Máy chủ cục bộ và bộ điều phối phép tính
├── index.html          Trang tổng quan
├── assets/             CSS và JavaScript dùng chung của giao diện
├── chapters/           Mã, test, đặc tả và trang thực hành của từng chương
│   ├── ch1_linear_algebra/
│   ├── ch2_vector_spaces/
│   ├── ch3_matrix_calculus/
│   ├── ch5_optimization/
│   └── ch6_estimation/
├── integration/        Test HTTP chạy trên toàn bộ giao diện
├── flow/               Quy trình Vibe Coding
├── requirements.txt    Phụ thuộc Python
└── vercel.json         Cấu hình triển khai
```

Mỗi chương có `main.html` (trang thực hành), mã toán học và thư mục `tests/`. Chương 1, 2, 3 và 6 đặt mã toán học trong `src/`. Chương 5 chia thành `optim/`, `problems/` và `scripts/`.

Chương 1, 2 và 3 nhận dữ liệu qua `view_api.py` tại `api/calculate`. Chương 5 dùng `scripts/web_server.py`, Chương 6 dùng `web_server.py`. Chương 2 dùng chung `view.js` của Chương 1, nên hai chương phải giữ cùng cấu trúc ô nhập. Chương 6 dùng lại Gauss–Jordan của Chương 1, gradient hồi quy của Chương 3 và GD Armijo của Chương 5.

## Triển khai

Trang chạy trên Vercel bằng Flask (`app.py`). Mỗi lần đẩy lên nhánh `main` của GitHub, Vercel tự triển khai lại. `vercel.json` chỉ định các file được đóng gói, nên file mới cần có mặt ở đó thì mới lên bản trực tuyến.

## Tài liệu liên quan

- [Quy trình Vibe Coding](flow/RULES.md): cách làm việc với trợ lý AI và cách kiểm chứng kết quả.
- [Kế hoạch nâng cấp giao diện](KE_HOACH_GIAO_DIEN.md): trình tự và nghiệm thu từng bước.
- [Hướng dẫn tính tay Chương 6](chapters/ch6_estimation/xemthem/HuongDan.md): dữ liệu và phép tính để đối chiếu.
