# Nhật ký lỗi thực tế

## C6-ISSUE-01

**Issue ID:** C6-ISSUE-01

**Risk ID:** R05

**Chapter:** 6

**Affected function:** test_regression_map_oracle

**Description:** Trợ lý tính sai đáp án tay trong test của bài E2.

**Expected result:** Σxy=5.6+1.1+0+2.9+10.2=19.8; slope=19.8/10=1.98.

**Actual result:** Test đòi 1.99; hàm trả 1.98, đồng thời khớp np.linalg.solve.

**Root cause:** Sai cộng số học khi soạn test (không phải lỗi OLS).

**Correction:** Tính lại Σxy độc lập, sửa 1.99 thành 1.98 và tử số ridge
19.9 thành 19.8; giữ nguyên oracle NumPy. Không sửa expectation đúng để che lỗi.

**Verification:** `evidence/iteration_1_pytest.txt`: 1 failed,106 passed;
`evidence/iteration_2_pytest.txt`: 107 passed; cuối `evidence/final_pytest.txt`.

**Status:** Resolved

## C6-ISSUE-02

**Issue ID:** C6-ISSUE-02

**Risk ID:** R01, R07

**Chapter:** 6

**Affected function:** beta_bernoulli_map

**Description:** Mode biên sai khi posterior A=1, B<1.

**Expected result:** n=m=0, alpha=1,beta=.5; density tỷ lệ (1−theta)^−.5,
tăng về +inf khi theta→1, mode là 1.

**Actual result:** (0.0,), xem `evidence/beta_boundary_before_fix.txt`.

**Root cause:** Nhánh cuối kiểm tra riêng A<=1, bỏ sót điều kiện B>=1.

**Correction:** Chọn mode0 chỉ nếu A<=1 và B>=1; sau khi loại uniform và
hai mode biên, trường hợp còn lại chọn mode1. Thêm cả hai test A=1/B<1 và
A<1/B=1.

**Verification:** Trước sửa: 1 failed,9 passed,28 deselected. Sau sửa:
`evidence/final_pytest.txt` đạt 112 test, bao gồm hai regression test này.

**Status:** Resolved

## C6-ENV-01

Matplotlib ban đầu cảnh báo không ghi được font cache ngoài workspace. Tệp
kết quả vẫn sinh đủ nhưng PowerShell báo exit1 do stderr. Đã cấu hình
`MPLCONFIGDIR` mặc định trong `.mpl-cache` của chương (được gitignore), chạy
lại thí nghiệm thành công; stdout cuối nằm trong `evidence/experiments_stdout.txt`.
Venv uv không có pip: dùng `uv pip freeze --python ...` để ghi đúng phiên bản.

## C6-ISSUE-03 — Rà soát 2026-11-23

**Issue ID:** C6-ISSUE-03

**Risk ID:** R09

**Chapter:** 6

**Affected function:** gradient_ascent

**Description:** Chương5 đã có GD nhưng Chương6 vẫn giữ vòng lặp ascent riêng.

**Expected result:** Tái sử dụng backend GD của Chương5 trên -log-likelihood.

**Actual result:** Review source thấy vòng for/backtracking cục bộ trong Chương6.

**Root cause:** Bản ban đầu viết khi Chương5 còn trống, chưa tích hợp lại.

**Correction:** Adapter đổi dấu f/gradient, gọi backend; giữ OptResult và lịch sử.

**Verification:** Spy trong test_ch5_integration; AST audit không còn for/while
ở src/optimization.py; 128 test Chương6 đạt, xem evidence/review_2026_11_23/.

**Status:** Resolved

## C6-ISSUE-04 — Import xuyên chương

**Issue ID:** C6-ISSUE-04

**Risk ID:** R04, R10

**Chapter:** 5/6

**Affected function:** Import optim/descent.py

**Description:** Import package từ gốc repository bị lỗi.

**Expected result:** Chương6 import trực tiếp được backend Chương5.

**Actual result:** ModuleNotFoundError: No module named 'optim', lưu import_before.txt.

**Root cause:** Backend chỉ dùng import tuyệt đối optim.*, phụ thuộc sys.path cục bộ.

**Correction:** Import tương đối khi chạy package, giữ nhánh chạy script trực tiếp.

**Verification:** Subprocess mới không có conftest cũng import thành công;
runner Chương5 đạt61 test và toàn repository đạt189 test.

**Status:** Resolved

## C6-ISSUE-05 — Line search hết ngân sách

**Issue ID:** C6-ISSUE-05

**Risk ID:** R08

**Chapter:** 5/6

**Affected function:** gradient_descent_backtracking

**Description:** Rà source thấy nhánh hết max_bt vẫn trả alpha đã giảm dù
chưa kiểm chứng điều kiện Armijo. Đây là phát hiện bằng đọc mã, không phải
một lần chạy thất bại đã được ghi lại trước sửa.

**Expected result:** Không nhận bước chưa thỏa điều kiện; trả không hội tụ.

**Actual result:** Luồng cũ có thể thực hiện cập nhật không được kiểm chứng.

**Root cause:** Không phân biệt tìm được bước với hết vòng lặp tìm bước.

**Correction:** Trả alpha0 sentinel bằng0 khi không tìm thấy bước; vòng chính
giữ điểm cũ và báo không hội tụ; kiểm tra max_bt nguyên dương.

**Verification:** Test f=x², x0=1, alpha0=10, max_bt=1 giữ x=1, iters=0,
converged=False. Test các bước được nhận đều thỏa Armijo.

**Status:** Resolved

## C6-ISSUE-06 — Đường dẫn thư mục Chương5

**Issue ID:** C6-ISSUE-06

**Risk ID:** R10

**Chapter:** 5/6

**Affected function:** Test collection và scripts/run_all.py Chương5

**Description:** Tên thư mục ứng dụng bị lỗi mã hóa.

**Expected result:** Đọc được Áp dụng thực tế/*.py theo đường dẫn trong mã.

**Actual result:** 4 errors during collection; run_all FileNotFoundError,
giữ trong pytest.txt và ch5_run_all.txt của đợt review.

**Root cause:** Tên thư mục thực tế khác chuỗi Unicode dùng trong source.

**Correction:** Đổi về tên Unicode đúng trong cùng thư mục Chương5;
mọi hash tệp bên trong được so sánh trước/sau và giữ nguyên.

**Verification:** directory_rename.json;189 test đạt; run_all exit0.

**Status:** Resolved
