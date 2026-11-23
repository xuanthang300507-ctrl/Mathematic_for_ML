# Chương 6 — Đặc trưng mẫu và ước lượng

Triển khai độc lập thống kê mẫu, CI, OLS, MLE, MAP; bài cơ bản độ phủ và
bài ML hồi quy Gaussian MLE/MAP. Đọc [spec.md](spec.md) trước, sau đó
[analysis.md](analysis.md) để hiểu công thức và [test_report.md](test_report.md)
để xem bằng chứng kiểm thử theo format checklist của project.

## Cài đặt và chạy

Tất cả lệnh dưới đây chạy từ **gốc `Mathematic_for_ML`**, không từ `src/`.

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r chapters/ch6_estimation/requirements.txt
.venv/Scripts/python.exe -m pytest chapters/ch6_estimation/tests -v
.venv/Scripts/python.exe -m chapters.ch6_estimation.experiments
.venv/Scripts/python.exe -m chapters.ch6_estimation.verify_results
```

Có thể dùng `uv pip install --python .venv/Scripts/python.exe -r requirements.txt`
nếu venv tạo bởi uv không có pip. Môi trường chính xác đã chạy nằm trong
`evidence/environment.json`, các phiên bản được lưu trong
`evidence/requirements-lock.txt`; có thể cài lock thay cho requirements để tái lập.

## Tự thực hành trong notebook

Mở [thuc_hanh_chuong_6.ipynb](thuc_hanh_chuong_6.ipynb) để tự cài đặt lại các
hàm và bài thực nghiệm của chương. Các ô bài làm để trống; đề bài và một số
kiểm tra đối chiếu được cung cấp ngay trong notebook. Cài các gói ở
`requirements.txt` của chương trước khi chạy.

## API và tệp

| Tệp | Nội dung |
|---|---|
| `src/statistics.py` | Mẫu thô, bảng tần số, bảng khoảng, tần suất, covariance |
| `src/intervals.py` | CI mean chuẩn/Student, variance chi-square, Wilson; 3 side |
| `src/regression.py` | Gauss–Jordan, OLS đường thẳng/tổng quát/đa thức, gradient, ridge MAP |
| `src/estimators.py` | MLE normal/multivariate/categorical/Poisson/binomial/mũ, Beta MAP |
| `src/optimization.py` | Gradient ascent, backtracking, normal log likelihood và score |
| `experiments.py` | 10.000 mẫu/CI, bias, thu nhập, hồi quy, RMSE, prior, hình |
| `verify_results.py` | Oracle và xác minh kết quả thí nghiệm độc lập |
| `tests/` | pytest: tính tay, thư viện, tính chất, biên và đầu vào sai |
| `evidence/` | stdout thật, JUnit XML, JSON, môi trường và biểu đồ |

Ví dụ:

```python
from chapters.ch6_estimation.src.intervals import mean_interval
from chapters.ch6_estimation.src.estimators import beta_bernoulli_map

print(mean_interval([7, 9, 10, 11, 13]))
print(beta_bernoulli_map(3, 5, alpha=2, beta=2))  # (4/7,)
```

`side='lower'` trả cận dưới; `side='upper'` trả cận trên.
Các mảng đầu vào không bị sửa. Intercept phải là cột 1 trong ma trận OLS.
MAP Gaussian ở đây phạt cả intercept. Không dùng estimator thư viện trong `src/`.
SciPy chỉ cung cấp phân vị trong CI; các hàm fit/optimize chỉ làm oracle ở test.

## Kết quả minh họa

- Thu nhập 365 hộ (bảng do trợ lý tự đặt): mean≈12.77397 triệu/tháng,
  s²≈26.71045, s≈5.16822, CI95%≈[12.24200,13.30594].
- Hồi quy: OLS/MLE=[1.06,1.98], MAP≈[0.96364,1.88571];
  MSE test lần lượt 0.0035667 và 0.0435734. Prior này không cải thiện tập test đã chọn.
- Chi tiết đầy đủ và seed: `evidence/results.json`.

![Độ phủ](evidence/coverage.png)
![MLE và MAP](evidence/estimation.png)
![Hồi quy](evidence/regression.png)

## Tích hợp và nghiệm thu

Chương 1/3/5 chưa có mã: các helper cục bộ được ghi rõ để chuyển sang dùng API
chung sau khi các chương đó được xác minh. Không coi điều này là đã hoàn tất
tích hợp xuyên chương. Sinh viên cần tự giải thích mã trước khi ký Gate 2.
Prompt log tổng hợp được hoãn theo yêu cầu người dùng, xem `prompts.md`.
