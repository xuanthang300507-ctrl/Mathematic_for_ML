# CH1-BM01 — Laplace và khử Gauss

Trạng thái thực thi: **COMPLETED**.
Run ID: `20261126T081517077717+0700_ea89acd8`; bắt đầu: 2026-11-26T08:15:17.077717+07:00.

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
| BM-01 | 2 | 2 | 32 | 0.0156001 [0.0143999; 0.0171999] | 0.0445999 [0.0429999; 0.0461] | 0.349779 |
| BM-02 | 3 | 6 | 176 | 0.0351002 [0.034; 0.0364] | 0.0889001 [0.0870998; 0.0910999] | 0.394827 |
| BM-03 | 4 | 24 | 547.083 | 0.105 [0.1044; 0.1189] | 0.1617 [0.1593; 0.1649] | 0.649351 |
| BM-04 | 5 | 120 | 4279.92 | 0.4537 [0.4484; 0.4755] | 0.2691 [0.2665; 0.2722] | 1.68599 |
| BM-05 | 6 | 720 | 13825.4 | 2.5584 [2.5391; 3.8025] | 0.4192 [0.4137; 0.5168] | 6.10305 |
| BM-06 | 7 | 5040 | 24215 | 15.9618 [15.2376; 30.9305] | 0.4502 [0.4178; 0.8351] | 35.4549 |

![Median và min–max của thời gian thực tế](comparison.png)

## Phân tích và giới hạn

Lý thuyết: Laplace đầy đủ có T(n)=n*T(n-1)+O(n^3), nên O(n!); khử Gauss có tổng cập nhật O(n^3), giả định scalar-cost hằng số. Việc reference det(A_n)=n! là giá trị định thức, không phải bằng chứng độ phức tạp.

Chỉ trong đợt đo này, median Gauss nhỏ hơn ở n=5, 6, 7; median Laplace nhỏ hơn ở n=2, 3, 4.
Tỷ số và khoảng min–max chỉ mô tả 5 mẫu, không là kiểm định ý nghĩa thống kê hoặc cam kết tốc độ cho lần chạy khác.

Chỉ một matrix/cấp, 5 samples/phương pháp, n=2..7 và một môi trường. Hai source có chi phí validation, cấp phát, finite guards và xử lý nội bộ khác nhau. Không suy độ phức tạp từ sáu điểm; không ngoại suy n8 hoặc mọi ma trận. Variation chi tiết range/median có trong summary.csv. Benchmark không đổi source hoặc chính sách cảnh báo để cải thiện kết quả.

## Môi trường và bàn giao

Python 3.12.7; NumPy 2.1.3; OS: Windows-11-10.0.26200-SP0; CPU: Intel64 Family 6 Model 186 Stepping 2, GenuineIntel.

Source SHA-256:

- `chapters/ch1_linear_algebra/src/determinant_laplace.py`: `8AD1F34B8AB2BE26273E8A46BD3EE5181C803533296BA32747CF35F8258782DF`
- `chapters/ch1_linear_algebra/src/determinant_elimination.py`: `4E9CB8038D16E89F1A439D7EB4A01B2D69CA16B0109C40CD246A68541B00C06D`
- `chapters/ch1_linear_algebra/tests/test_determinant_laplace.py`: `F67F7C76B6A7FFDAB23BCAA7E0F7F45C39A2FDF23A26C99F4899F6A4B35D9DD0`
- `chapters/ch1_linear_algebra/tests/test_determinant_elimination.py`: `E39C56D23044B6A3FB192B8984CA6CEBC577EBE6DF6D7308F7AF350FB41B9044`
- `chapters/ch1_linear_algebra/oracle_test_cases.md`: `585215D825E76E4FE5A4F79E16AC95E334363B46D6CA7855731B8090309E30FB`
- `chapters/ch1_linear_algebra/benchmarks/benchmark_determinants.py`: `A748DAAC2D3CE40BC0D2757697EB1B69D24C94421826B9DA75FD6AD749B8800A`

Bước 5/Understanding Gate PENDING; chưa REVIEWED/ACCEPTED. Sinh viên tự kiểm tra ranh giới timer, thứ tự 5 vòng, dữ liệu Oracle, raw samples, bảo toàn input, sai số và giới hạn kết luận.
