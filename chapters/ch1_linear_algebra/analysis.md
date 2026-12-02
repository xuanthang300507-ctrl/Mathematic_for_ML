# Phân tích thuật toán — Chương 1: Ma trận và định thức

## 1. Chi phí Laplace và khử Gauss

Laplace tạo n nhánh cấp n−1, đệ quy đến cấp 2: T(n)=nT(n−1)+O(n³), kể cả sao chép minor, nên có chi phí O(n!). Cây đệ quy khiến phương pháp không phù hợp khi n lớn; F12 giới hạn n≤8. Test `test_determinant_laplace.py::test_minor_tree_order_ownership_and_zero_coefficient` kiểm tra cây minor. Khử Gauss có O(n³) phép cập nhật, giả định chi phí vô hướng hằng số.

BM01 dùng chung ma trận float64/cấp theo Oracle §11.1; mỗi hàm có một warm-up, năm lần đo perf_counter, luân phiên thứ tự. Timer gồm kiểm tra/cấp phát nội bộ, loại chuẩn bị dữ liệu. Đối chiếu định thức n! độc lập. Trung vị (ms):

| n | Laplace | Gauss |
|---:|---:|---:|
| 2 | 0,0156001 | 0,0445999 |
| 4 | 0,1050 | 0,1617 |
| 5 | 0,4537 | 0,2691 |
| 7 | 15,9618 | 0,4502 |

Ở n=7, tỷ số trung vị khoảng 35,45; min–max lần lượt 15,2376–30,9305 và 0,4178–0,8351 ms. Gauss nhanh hơn ở n=5–7 trong lần đo này. Môi trường: Windows 11 build 26200, Python 3.12.7, NumPy 2.1.3. Chỉ năm mẫu/hàm/cấp, một họ ma trận; không suy độ phức tạp/tốc độ phổ quát. Xem đủ n=2–7 trong `summary.csv`, đối chiếu `raw.csv`, `metadata.json`, `report.md` tại `benchmarks/results/20261126T081517077717+0700_ea89acd8/`.

## 2. Ý nghĩa của partial pivoting

F13/F14/F15 chọn pivot có độ lớn lớn nhất trong phần cột đang hoạt động. Vì |aᵢⱼ|≤|pivot|, hệ số factor=aᵢⱼ/pivot thỏa |factor|≤1 trong số học chính xác. Tránh mẫu số nhỏ khi có ứng viên lớn hơn giúp hạn chế khuếch đại sai số. Partial pivoting không loại bỏ triệt tiêu, tăng trưởng phần tử hoặc tính kém điều kiện, nên không bảo đảm chính xác tuyệt đối.

Dẫn chứng trong `tests/test_*.py` tương ứng: F13 có `test_elimination_process_swap_count_and_intermediate_types`; F15 có `test_actual_two_phase_order_both_blocks_and_scalar_types`. F14 có `test_matrix_rank.py::test_rounding_can_create_a_false_pivot_without_algebraic_rank_change`: [[1,1],[49,49]] có hạng chính xác 1 nhưng dư lượng float64 2⁻⁵³ tạo pivot giả, trả hạng 2.

## 3. Xử lý pivot bằng 0

- F13, `src/determinant_elimination.py`: thiếu ứng viên pivot trả định thức 0; đổi hàng thì cập nhật dấu.
- F14, `src/matrix_rank.py`: cột thiếu pivot thì giữ hàng trụ, xét cột tiếp theo.
- F15, `src/inverse_gauss_jordan.py`: tìm pivot trước chia; thiếu thì báo `np.linalg.LinAlgError`. Test: `test_pres06_failure_after_work_does_not_start_backward`.
- F16, `src/inverse_adjugate.py`: gọi F12; định thức bằng 0 thì báo `np.linalg.LinAlgError` trước chia. Test: `test_pres06_determinant_zero_exits_before_cofactors_or_division`.

Input nguyên dùng Fraction trong F13–F15; F12/F16 tính định thức bằng Python int, F16 trả phân số chính xác. Float/complex so sánh đúng bằng 0; làm tròn/underflow có thể tạo/mất pivot, không chứng nhận suy biến đại số. Các hàm kiểm tra input hữu hạn và bảo toàn input.

## 4. Kết luận và giới hạn

Laplace/phụ hợp hữu ích ở cấp nhỏ; khử phù hợp hơn về chi phí. `PROMPT_LOG.md` lưu kết quả chạy F12–F15. Theo người dùng, F16 từng có kết quả kiểm thử độc lập trên các file được cung cấp; repository hiện tại chưa lưu đầy đủ bằng chứng, hash và môi trường để xác minh phiên bản hiện tại. Sinh viên chưa xác nhận nghiệm thu F16. Lượt này không chạy lại test/benchmark. Test đã viết/đã chạy khác nghiệm thu và không chứng minh đúng trên mọi dữ liệu chấm động. Bước 5 thuộc sinh viên.
