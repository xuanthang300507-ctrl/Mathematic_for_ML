# CH1-BM01 — Laplace và khử Gauss

Trạng thái thực thi: **COMPLETED**.
Run ID: `20261203T234031698011+0700_f17096bb`; bắt đầu: 2026-12-03T23:40:31.707933+07:00.

## Mục tiêu và dữ liệu

So sánh hai hàm công khai F12/F13 hiện tại, giữ nguyên source. Chỉ BM-01–BM-06: khối đầu A_n của đúng A7 trong Oracle §11.1, n=2..7, float64 C-contiguous. Seed=null, không random hoặc họ integer/Fraction/complex bổ sung. Reference độc lập n!: 2,6,24,120,720,5040; kiểm tra literal Oracle và L D L^T trước đo. Dữ liệu đầy đủ và số điều kiện ở metadata.json.
Đã hoàn tất xác minh dữ liệu: 6/6 bộ.

## Giao thức và kiểm chứng

Mỗi cấp: warm-up riêng F12 và F13, rồi 5 vòng đo riêng lẻ. Vòng 1/3/5 F12 trước; vòng 2/4 F13 trước. Chạy tuần tự. Không bỏ outlier, không batch, không trừ overhead hoặc tự đo lại.

Trước mỗi call, chuẩn bị copy/snapshot ngoài timer. Chỉ result=f(A) nằm giữa hai lần perf_counter. Validation, allocate/copy nội bộ của hàm được tính; kiểm chứng, ghi file, cond/NumPy reference và biểu đồ không được tính.

Mỗi kết quả phải là scalar numpy.float64 hữu hạn; abs(result-reference)<=1e-12+1e-10*abs(reference). Input bytes, dtype, shape, strides, writeable flag phải giữ nguyên. Mỗi hàm được so riêng với reference, không chỉ so hai hàm với nhau.

Prerequisite pytest: 387 passed, exit0; đây là bằng chứng chạy trước benchmark, script kiểm runtime/hash và không tuyên bố tự chạy pytest thêm lần nữa.
Preflight calls: 12; warm-up calls: 12; timed samples: **60/60**.
Warnings trong các call benchmark/preflight/warm-up: **0**. Max absolute error: 6.730260793119669e-11; max relative error: 1.3353692049840613e-14.

Clock resolution: 1e-07 s. Một sample <=0 hoặc <100*resolution khiến cặp cấp đó không đủ độ phân giải để dùng ratio kết luận. Resolution không bảo đảm không có nhiễu scheduling/CPU/cache.

## Kết quả thực tế

Thời gian tính bằng ms: median [min; max]. Ratio=L/G, >1 nghĩa median Laplace lớn hơn. Min–max là độ trải quan sát, không phải khoảng tin cậy.

| Oracle | n | Reference | kappa_inf (NumPy) | Laplace ms | Gauss ms | L/G |
|---|---:|---:|---:|---:|---:|---:|
| BM-01 | 2 | 2 | 32 | 0.00489992 [0.0047998; 0.00540004] | 0.0141 [0.0134001; 0.0146001] | N/A |
| BM-02 | 3 | 6 | 176 | 0.0119 [0.0113002; 0.0129] | 0.0276 [0.0269001; 0.0327998] | 0.431159 |
| BM-03 | 4 | 24 | 547.083 | 0.0357998 [0.0353002; 0.0366] | 0.0491 [0.0487; 0.0523999] | 0.72912 |
| BM-04 | 5 | 120 | 4279.92 | 0.1547 [0.1545; 0.1582] | 0.0803999 [0.0800998; 0.0815] | 1.92413 |
| BM-05 | 6 | 720 | 13825.4 | 0.925 [0.8836; 0.9459] | 0.1284 [0.1243; 0.1539] | 7.20406 |
| BM-06 | 7 | 5040 | 24215 | 6.646 [6.5655; 7.1025] | 0.2002 [0.1978; 0.2175] | 33.1968 |

![Median và min–max của thời gian thực tế](comparison.png)

## Phân tích và giới hạn

Lý thuyết: Laplace đầy đủ có T(n)=n*T(n-1)+O(n^3), nên O(n!); khử Gauss có tổng cập nhật O(n^3), giả định scalar-cost hằng số. Việc reference det(A_n)=n! là giá trị định thức, không phải bằng chứng độ phức tạp.

Chỉ trong đợt đo này, median Gauss nhỏ hơn ở n=5, 6, 7; median Laplace nhỏ hơn ở n=3, 4.
Tỷ số và khoảng min–max chỉ mô tả 5 mẫu, không là kiểm định ý nghĩa thống kê hoặc cam kết tốc độ cho lần chạy khác.

Chỉ một matrix/cấp, 5 samples/phương pháp, n=2..7 và một môi trường. Hai source có chi phí validation, cấp phát, finite guards và xử lý nội bộ khác nhau. Không suy độ phức tạp từ sáu điểm; không ngoại suy n8 hoặc mọi ma trận. Variation chi tiết range/median có trong summary.csv. Benchmark không đổi source hoặc chính sách cảnh báo để cải thiện kết quả.

## Môi trường và bàn giao

Python 3.12.7; NumPy 2.1.3; OS: Windows-11-10.0.26200-SP0; CPU: Intel64 Family 6 Model 186 Stepping 2, GenuineIntel.

Source SHA-256:

- `chapters/ch1_linear_algebra/src/determinant_laplace.py`: `50DB7E25CD2D5DD9543A7D5BDE1D419DD5397F7B36E567806182470AE6833997`
- `chapters/ch1_linear_algebra/src/determinant_elimination.py`: `F9A5BF935A91295003635F23A310009AE9945D26B700D67518DC7D70A9E6E8F8`
- `chapters/ch1_linear_algebra/tests/test_determinant_laplace.py`: `73BFE8FEDA775EFEDD4EB3C53D1267FA1123CDE093B0243734713DB0A004B338`
- `chapters/ch1_linear_algebra/tests/test_determinant_elimination.py`: `850CD6AB3816F14223981239D59C6E5FE77BB18F6084BD30CC2A59A4F7856F69`
- `chapters/ch1_linear_algebra/oracle_test_cases.md`: `1C9D9F7FD4B61CD0D37586E6A65BA8030554AF0EC860706CB12C978DD1235900`
- `chapters/ch1_linear_algebra/benchmarks/benchmark_determinants.py`: `4F1155CE53A79288CEC984A061EF3E715438E3B51DFCACBFAB868E5AEB727344`

Bước 5/Understanding Gate PENDING; chưa REVIEWED/ACCEPTED. Sinh viên tự kiểm tra ranh giới timer, thứ tự 5 vòng, dữ liệu Oracle, raw samples, bảo toàn input, sai số và giới hạn kết luận.
