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
