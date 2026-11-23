# Báo cáo kiểm chứng Chương 6

Ngày kiểm thử: **2026-11-19** (Asia/Saigon). Công cụ: Codex/GPT-6;
Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1, pytest 9.2.0,
Matplotlib 3.11.2 trên Windows. Bản ghi môi trường thật:
[`environment.json`](evidence/environment.json).

## 1. Lệnh và kết quả thực tế

Chạy từ `C:\Mathematic_for_ML`:

```powershell
# T — kiểm thử toàn repository và hồi quy sau sửa
.venv/Scripts/python.exe -m pytest -v --junitxml=chapters/ch6_estimation/evidence/final.xml
# E — chạy bài tập, 12 kịch bản độ phủ, tạo JSON và hình
.venv/Scripts/python.exe -m chapters.ch6_estimation.experiments
# V — kiểm tra kết quả bằng oracle độc lập
.venv/Scripts/python.exe -m chapters.ch6_estimation.verify_results
# C — kiểm tra cú pháp
.venv/Scripts/python.exe -m compileall -q chapters/ch6_estimation
```

| Lần | Kết quả quan sát | Bằng chứng |
|---|---|---|
| Bộ test ban đầu đủ 107 ca | 1 failed, 106 passed; lỗi đáp án tay | `evidence/iteration_1_pytest.txt`, `iteration_1.xml` |
| Sửa đáp án test E2 | 107 passed in 1.85s | `evidence/iteration_2_pytest.txt`, `iteration_2.xml` |
| Rà thêm biên Beta bằng 1 | 1 failed, 9 passed, 28 deselected | `evidence/beta_boundary_before_fix.txt` |
| T sau sửa MAP và bổ sung mô phỏng | **112 passed in 11.55s** | `evidence/final_pytest.txt`, `final.xml` |
| E | exit0; đủ JSON và 3 biểu đồ | `evidence/experiments_stdout.txt`, `results.json` |
| V | PASS mọi kiểm tra artifact và sai số | `evidence/oracle_stdout.txt`, `oracle_metrics.json` |
| C | exit0 | Python compileall, không có lỗi cú pháp |

Stdout được lưu bằng PowerShell `2>&1 | Tee-Object -FilePath ...` khi chạy.
Không có mã chương khác để test hồi quy; T hiện thu được toàn bộ 112 ca chương 6.

## 2. Bằng chứng đúng format mục 5 của checklist

T/E/V bên dưới là **nguyên văn lệnh tương ứng ở mục 1**. PASS trong bảng là
trạng thái kiểm chứng kỹ thuật; Student review được tách riêng, không suy ra từ pytest.

| Task ID | Specification | Oracle | Test command | Test result | Numerical error | Edge cases | Student review | Final status |
|---|---|---|---|---|---|---|---|---|
| C6-S: sample_summary, frequency_table/summary, grouped_summary, vector_summary | spec §2 | Tính tay, np.var(ddof0/1), std, cov, repeat | T,V | PASS | covariance max abs=0 trên seed16 | Hằng, singleton ddof0, count0, rỗng, NaN/inf, phức, shape/count/ddof sai | Chưa có người ký | PASS kỹ thuật |
| C6-C: mean_interval, variance_interval, proportion_interval | spec §3 | norm/t/chi2 ppf, t.interval, phương trình score độc lập | T,E,V | PASS | Coverage và MC error ở §3 | Mẫu đơn, sigma0/NaN, count0/n, confidence/side/count sai | Chưa có người ký | PASS kỹ thuật |
| C6-O: inverse_gj, ols_line/normal, polynomial_design, ols_gradient | spec §4 | inv, lstsq, polyfit, vander, sai phân trung tâm, residual | T,V | PASS | inverse 5.55e−17; OLS 1.94e−16; gradient 9.54e−12 | Pivot0 cần đổi hàng, scale1e−20, suy biến/gần suy biến, degree/shape sai | Chưa có người ký | PASS kỹ thuật |
| C6-M: normal/multivariate/categorical/Poisson/binomial/exponential MLE | spec §5 | norm.fit, cov(ddof0), tính tay, gradient ascent, minimize, expon.fit | T,E,V | PASS | Ascent normal max error=1.08e−7 trong E; các oracle test theo tolerance | Variance0/cov suy biến, lớp vắng, rate0, số âm/phân số, all-zero mũ, trials sai | Chưa có người ký | PASS kỹ thuật |
| C6-A: gradient_ascent, normal_log_likelihood, normal_score | spec §5 | Nghiệm đóng, scipy minimize, sai phân score, likelihood đơn điệu | T,E,V | PASS | Nghiệm E sai lệch 1.08e−7, 27 bước | Iteration limit, line-search failure, gradient shape, initial/objective/settings sai | Chưa có người ký | PASS kỹ thuật |
| C6-B: beta_bernoulli_map | spec §6 | Beta.logpdf grid, tính tay, tính chất uniform/large n | T,E,V | PASS | Grid error <1e−4; MAP tiến .59940 so MLE .6 ở n1000 | n0, uniform, hai mode, A/B<1, A/B=1, counts/prior sai | Chưa có người ký | PASS kỹ thuật |
| C6-E1: coverage_experiment và bias | spec §7 E1 | Coverage danh nghĩa, lý thuyết bias, binomial MC SE | T,E,V | PASS | Bias deviation −.00491 và −.00512 | R<10000 từ chối; đủ 3 side/4 loại | Chưa có người ký | PASS kỹ thuật |
| C6-E2: regression_map và hồi quy MLE/MAP | spec §7 E2 | Tính tay, solve(XᵀX+.5I,Xᵀy), dự đoán test độc lập | T,E,V | PASS | MSE OLS=.00356667, MAP=.04357340 | Không dùng test khi fit; sigma²/tau²<=0 hoặc inf bị từ chối | Chưa có người ký | PASS kỹ thuật |
| C6-E3/E4 và estimation_experiment | spec §7 | repeat midpoints, t.interval, OLS tay, fit phân phối; RMSE=3/sqrt(n) | T,E,V | PASS | Thu nhập và RMSE ở §4 | Bảng khoảng được ghi rõ xấp xỉ; dữ liệu tự chọn | Chưa có người ký | PASS kỹ thuật |

Sai số đại số đo riêng trong V bằng seed16; không khẳng định đó là worst-case
trên mọi đầu vào. Test dùng rtol/atol tùy bài, không dùng một tolerance cho tất cả.

## 3. Mô phỏng độ phủ (R=10.000 cho từng dòng)

Seed2026, gamma=.95, mẫu chuẩn N(10,4) kích thước25; tỷ lệ p=.4 với n=100.

| Loại | Hai phía | Cận dưới | Cận trên |
|---|---|---|---|
| Mean biết sigma | .9501 | .9502 | .9494 |
| Mean Student | .9518 | .9497 | .9499 |
| Variance chi-square | .9518 | .9498 | .9490 |
| Proportion Wilson | .9464 | .9560 | .9602 |

MC SE từng dòng 0.00195–0.00225; chi tiết số khoảng chứa tham số,
coverage−gamma và MC SE nằm trong `results.json`.
Tolerance cho CI chuẩn là .015, Wilson là .03 (xấp xỉ và rời rạc).
Wilson cận trên lệch danh nghĩa .0102, lớn hơn nhiễu Monte Carlo đơn thuần;
không diễn giải đây là CI chính xác. Mean/variance dựa trên giả định iid chuẩn.

## 4. Kết quả bài tập và giới hạn

- S² mean=3.83508957, kỳ vọng3.84; S'² mean=3.99488497, kỳ vọng4.
- Thu nhập365 hộ: mean12.77397260, var1=26.71044709,
  std5.16821508; CI95% [12.24200074,13.30594447] triệu/tháng.
  Bảng do trợ lý tự chọn; CI dùng đại diện khoảng và xấp xỉ chuẩn/Student
  cho mẫu lớn, không chứng minh được coverage từ bảng thu nhập này.
- Hồi quy E2: OLS=[1.06,1.98]; MAP=[.96363636,1.88571429].
  Test x=[−1.5,.5,2.5], OLS predictions=[−1.91,2.05,6.01].
- RMSE MLE mean với n=[5,20,80,320] là
  [1.32969,.67415,.33316,.16768], khớp 3/sqrt(n) trong rtol4%.
- Ba hình PNG đã mở kiểm tra nhãn/trục, không bị cắt; không dùng kết quả
  chạy trên máy này để khẳng định đã tái lập trên máy thành viên khác.

## 5. Quality Gates và reviewer sign-off

| Gate/DoD | Trạng thái | Bằng chứng/việc còn lại |
|---|---|---|
| Gate1: F01–F06; E01–E04 | PASS | spec được tạo trước mã, có oracle và biên |
| Gate2 kỹ thuật: F07–F13; E05–E07 | PASS | src có hints/docstrings, analysis giải thích, không dùng estimator thay cài đặt |
| Gate2 cá nhân: F14; E15 | **NOT TESTED** | Sinh viên cần tự giải thích, chưa có reviewer |
| Gate3: F15–F22; E08–E11 | PASS | 112 tests, E/V, stdout và XML thật |
| F23–F24,F27; E12–E14,E17 | PASS | README, spec, analysis, issues, báo cáo; hồi quy sau sửa |
| F25 Git | **Chưa tạo commit**: người dùng từ chối cấp quyền bước commit | Các tệp đã được staging trước đó; bản cập nhật tài liệu/encoding sau staging còn ở working tree. Không staging `flow/risks.md` |
| F26,E16 prompt evidence | Giữ chứng cứ, **chờ tổng hợp** | prompts.md và hội thoại; hoãn log theo yêu cầu người dùng |
| Tích hợp hàm chương1/3/5 | Chưa thể xác minh xuyên chương | Các chương đó hiện trống; helper cục bộ có oracle |

**Task ID:** C6-ALL

**Function / Exercise:** Chương6, E1–E4

**Chapter:** 6

**Reviewer:** Chưa có sinh viên ký; Codex thực hiện kiểm chứng kỹ thuật

**Review Date:** 2026-11-19

**Gate 1:** PASS

**Gate 2:** NOT TESTED đối với hiểu mã cá nhân; giải thích kỹ thuật đã cung cấp

**Gate 3:** PASS

**Documentation:** PASS đối với tài liệu kỹ thuật; prompt log chờ người dùng yêu cầu

**Final Decision:** NOT TESTED đối với nghiệm thu cuối của sinh viên;
kiểm chứng kỹ thuật PASS

**Evidence:** `evidence/final_pytest.txt`, `final.xml`, `results.json`,
`oracle_metrics.json`, `issues.md`

**Comments:** Không ký thay sinh viên. Người dùng yêu cầu chỉ tổng hợp log khi
được hỏi; vì vậy không đánh dấu hoàn tất hồ sơ prompt nộp bài hoặc toàn bộ DoD.
