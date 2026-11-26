# Hai prompt tiêu biểu — Chương 1: Ma trận và định thức

Ngày tuyển chọn: 26/11/2026 (Asia/Bangkok). Công cụ trong các lượt gốc: Codex; định danh phiên bản mô hình chính xác: **MISSING**, không suy đoán.

## 1. Phạm vi và quy ước bằng chứng

Đề giảng viên, §4 dòng 69, yêu cầu trích ít nhất hai prompt tiêu biểu mỗi chương, có một trường hợp AI trả lời sai hoặc chưa tốt. Hai trường hợp được chọn là F15 sinh mã và F12 sinh test chưa tương thích khi kiểm tra độc lập. Đây là tuyển chọn tương tác thực tế, không thay MASTER PROMPT hoặc PROMPT_LOG.md.

- **Trích nguyên văn:** nội dung thực sự lưu trong attachment/lịch sử; phần lược chọn được ghi rõ, không gọi là toàn văn.
- **Tóm tắt bằng chứng:** diễn giải từ source/test, log hoặc output đã lưu.
- **Nhận xét mới:** phân tích được viết khi lập hồ sơ này.
- **MISSING:** chưa truy xuất được chứng cứ gốc cần thiết; không điền bằng hội thoại, traceback hoặc kết quả giả.

Đã đọc MASTER/Common, CH1-F12/F15 trong PROMPTS.md và bốn tài liệu flow trong ZIP. P01 áp dụng cho sinh mã; vòng sửa lỗi thực tế F12 thuộc tình huống P03. Không biến kiểm thử sơ bộ thành xác nhận Bước 5 hoặc nghiệm thu. Lượt tuyển chọn này không chạy lại pytest.

## 2. Prompt tiêu biểu 1 — F15: sinh Gauss–Jordan có kiểm chứng

### 2.1. Mục tiêu và prompt thực tế

**Tóm tắt:** triển khai riêng inverse_gauss_jordan(A), đúng hai giai đoạn khử xuôi rồi khử ngược/chuẩn hóa trên [A | I]; số nguyên dùng Fraction, số thực/phức theo dtype đã duyệt. Người dùng phê duyệt F15-D01–D07 trước sinh mã.

**Trích nguyên văn phần “Triển khai CH1-F15” của prompt đã gửi** (attachment [S2], dòng 118–150). Toàn văn phê duyệt, gồm D01–D07, vẫn ở [S2]; đoạn sau không thay thế các điều khoản đó:

```text
## Triển khai CH1-F15

Bây giờ hãy triển khai `inverse_gauss_jordan(A)` theo `PROMPTS.md`.

Yêu cầu:

1. Ghi nhận F15-D01–D07 đã được phê duyệt vào `PROMPT_LOG.md`.
2. Tự cài đặt Gauss–Jordan trên `[A | I]`, đúng thứ tự khử xuôi rồi khử ngược/chuẩn hóa.
3. Không sử dụng `np.linalg.inv`, `np.linalg.solve`, LU hoặc hàm nghịch đảo thư viện để thay thuật toán.
4. Tạo:
   - `src/inverse_gauss_jordan.py`
   - `tests/test_inverse_gauss_jordan.py`
5. Đối chiếu trực tiếp các Oracle INV-01 đến INV-11 và PRES-05, PRES-06 theo nhánh F15.
6. Bổ sung kiểm thử:
   - Ma trận 1×1, 2×2, 3×3.
   - Đơn vị, đường chéo, tam giác.
   - Ma trận cần hoán đổi hàng.
   - Ma trận suy biến báo `LinAlgError`.
   - Ma trận nguyên có nghịch đảo Fraction.
   - Số nguyên lớn vượt độ chính xác float.
   - Số phức và pivot phức rất lớn.
   - Ma trận gần suy biến và sai số chấm động.
   - NaN/Infinity, overflow, underflow và khôi phục `np.errstate`.
   - Bảo toàn input và không chia sẻ bộ nhớ.
7. Kiểm tra riêng quá trình biến đổi cả hai khối `[A | I]`, thứ tự khử, chuẩn hóa và kết quả cuối.
8. Kiểm chứng hai tích bằng đơn vị; không dùng NumPy làm Oracle duy nhất.
9. Viết tối thiểu 5 trường hợp kiểm thử có ý nghĩa, gồm ít nhất 2 trường hợp biên.
10. Chạy pytest và báo cáo trung thực số test đạt/lỗi và các giới hạn còn lại.
11. Giữ nguyên code/test F01–F14; không sửa Oracle.
12. Không triển khai F16 hoặc benchmark BM01.
13. Tôi tự thực hiện Bước 5; không làm thay hoặc đánh dấu REVIEWED/ACCEPTED.

**Chỉ triển khai CH1-F15. Không quay lại lập kế hoạch toàn bộ Chương 1.**
```

### 2.2. Phản hồi và sản phẩm AI thực sự tạo ra

**Trích nguyên văn hai đoạn từ phản hồi bàn giao** [H15]:

```text
Thuật toán tạo `[A | I]`, chọn pivot, **khử xuôi rồi khử ngược/chuẩn hóa**, cập nhật toàn bộ hai khối và chép nghịch đảo sang mảng độc lập. Nhánh nguyên dùng Fraction chính xác; float/complex dùng dtype đã duyệt. Độ phức tạp là O(n³) phép toán scalar, bộ nhớ O(n²).

**Kết quả thực tế: 195 passed, 0 failed trong 1,05 giây.** Đã đối chiếu 13 Oracle ID: INV-01–INV-11, PRES-05 và PRES-06; kiểm tra cả hai tích, trình tự biến đổi và bảo toàn dữ liệu. Hai ca underflow ghi nhận tổng cộng 2 `RuntimeWarning` trong test.
```

**Tóm tắt sản phẩm:** [source F15](<C:/Users/ADMIN/Toán cho ML/chapters/ch1_linear_algebra/src/inverse_gauss_jordan.py:24>) chứa _find_pivot, _forward_reduce, _backward_reduce, _invert và inverse_gauss_jordan; [test F15](<C:/Users/ADMIN/Toán cho ML/chapters/ch1_linear_algebra/tests/test_inverse_gauss_jordan.py:70>) chứa đáp án độc lập, kiểm tra hai tích và quan sát trạng thái khử. Source không gọi nghịch đảo thư viện hoặc F13/F14.

### 2.3. Cách kiểm chứng và kết quả có bằng chứng

**Tóm tắt kiểm chứng thuật toán:**

- test_actual_two_phase_order_both_blocks_and_scalar_types (dòng 364): kiểm [A | I], pivot, thứ tự hai giai đoạn, toàn bộ 2n cột, trạng thái cuối và dtype trung gian.
- test_pres06_failure_after_work_does_not_start_backward (dòng 429): thiếu pivot được phát hiện trước chuẩn hóa; input giữ nguyên.
- _verify_exact (dòng 70): so đáp án hữu tỉ độc lập và cả AB=BA=I bằng Fraction. _numeric_metrics/_verify_numeric kiểm hai dư chuẩn hóa, sai số so reference và số điều kiện; NumPy chỉ đối chiếu bổ sung.
- Bao phủ INV-01–INV-11, PRES-05/PRES-06: 13 Oracle ID, không phải 195 Oracle. Các trường hợp gần suy biến phân biệt dữ liệu lưu trong dtype với số hữu tỉ gốc.

**Lệnh thực sự đã chạy** [S3, H15], từ thư mục repository:

```powershell
$env:PYTHONPATH = 'C:\Users\ADMIN\AppData\Local\Temp\codex-ch1-f02-7dbe8fb02acc4107a9d417920e4fe67b'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
python -B -m pytest -p no:cacheprovider chapters/ch1_linear_algebra/tests/test_inverse_gauss_jordan.py -q -rP
```

**Trích nguyên văn dòng tổng kết stdout lịch sử**, command ID exec-195d9baa-e06a-4b3c-8cf2-9f2f11252da4, exit code 0:

```text
195 passed in 1.05s
```

Môi trường được [S3] ghi: Python 3.12.7, NumPy 2.1.3, pytest 9.2.0, pluggy 1.7.0, Windows. Hai cảnh báo underflow được capture trong test; không có warnings summary bên ngoài. Hash hiện tại đã đối chiếu khớp [S3]:

```text
src/inverse_gauss_jordan.py
5B0EF05E8FD26F1CAA2522D2A6D2E1A4211F20D8D02B6F18452DB24A245C0DF9
tests/test_inverse_gauss_jordan.py
68BC3C89F587E08DBE3BB819DFF9049D799B0D51A398582CFB626DD42F57F3B8
```

### 2.4. Nhận xét mới về hiệu quả sử dụng AI

Prompt chốt kiểu dữ liệu, trình tự khử và tiêu chí kiểm chứng nên kết quả có thể kiểm tra cả phương pháp lẫn đáp án. Test quan sát hai khối giúp phát hiện cách làm sai dù nghịch đảo cuối tình cờ đúng. Giới hạn còn lại là sai số, underflow và điều kiện ma trận; 195 ca đạt không chứng nhận mọi input. Bước 5 và nghiệm thu chưa được xác nhận thay sinh viên.

## 3. Prompt tiêu biểu 2 — F12: lỗi tương thích trong test và vòng sửa

### 3.1. Prompt sinh mã và phản hồi ban đầu

**Trích nguyên văn phần yêu cầu triển khai** trong tin nhắn phê duyệt F12 [H12-G]. Phần trước của cùng tin nhắn chốt F12-D01–D06; không được suy từ đoạn trích rằng các điều khoản đó vắng mặt:

```text
**Bây giờ hãy triển khai CH1-F12 theo `PROMPTS.md`.**



Yêu cầu:

1. Ghi nhận F12-D01–D06 đã được phê duyệt vào `PROMPT_LOG.md`.
2. Tự triển khai `determinant_laplace(A)` bằng khai triển Laplace đệ quy.
3. Không sử dụng `np.linalg.det`, `scipy.linalg.det`, khử Gauss hoặc một hàm định thức có sẵn để thay thuật toán.
4. Tạo hai file:
   - `src/determinant_laplace.py`
   - `tests/test_determinant_laplace.py`
5. Kiểm thử các Oracle DET-01 đến DET-14, PROP-04, PROP-05 và PRES-03 theo đúng nhánh liên quan đến Laplace.
6. Với DET-14, phân biệt đáp án toán học chính xác với kết quả trên dữ liệu số thực đã được lưu trong dtype. Không tự sửa Oracle hoặc ép kết quả gần 0 thành 0.
7. Bổ sung kiểm thử:
   - Ma trận 1×1, 2×2, 3×3 và các cấp lớn hơn trong giới hạn.
   - Ma trận đơn vị, đường chéo, tam giác, suy biến.
   - Định thức âm và quy tắc đổi dấu khi hoán vị hai hàng.
   - Ma trận phức.
   - Số nguyên có kết quả hoặc trung gian vượt `int64/uint64`.
   - Dtype float16/float32/float64 và complex64/complex128.
   - Cảnh báo số học, NaN/Infinity và khôi phục `np.errstate`.
   - Ma trận cấp 8 hợp lệ và cấp 9 báo `ValueError`.
   - Bảo toàn input trên mọi nhánh.
8. Kiểm chứng cách tạo minor, dấu khai triển, thứ tự đệ quy và yêu cầu không bỏ qua nhánh hệ số 0 theo Oracle §9.3. Không chỉ dựa vào đáp án số để kết luận thuật toán đúng.
9. Viết tối thiểu 5 test case có ý nghĩa, gồm ít nhất 2 trường hợp biên.
10. Chạy pytest và báo cáo trung thực số test đạt/lỗi, cảnh báo và giới hạn còn tồn tại.
11. Giữ nguyên toàn bộ code/test F01–F11.
12. Không sửa Oracle, không triển khai F13 và chưa triển khai benchmark BM01.
13. Tôi sẽ tự thực hiện Bước 5; không thực hiện thay tôi hoặc tự đánh dấu REVIEWED/ACCEPTED.

**Chỉ triển khai CH1-F12. Không quay lại lập kế hoạch toàn bộ Chương 1.**

```

**Trích nguyên văn một đoạn phản hồi ban đầu** [H12-G]:

```text
**Kết quả thực tế:** 164 trường hợp pytest đạt, 0 thất bại/lỗi/bỏ qua, trong **0,67 giây** trên Python 3.12.7 / NumPy 2.1.3. Đã đối chiếu đủ **17 Oracle ID** thuộc nhánh Laplace. Các test ghi nhận **23 RuntimeWarning dự kiến** và xác nhận phục hồi `np.errstate`.
```

**Tóm tắt:** AI tạo [source F12](<C:/Users/ADMIN/Toán cho ML/chapters/ch1_linear_algebra/src/determinant_laplace.py:7>) và [test F12](<C:/Users/ADMIN/Toán cho ML/chapters/ch1_linear_algebra/tests/test_determinant_laplace.py:296>). Lần chạy ban đầu của AI có stdout “164 passed in 0.67s” trong lịch sử, tương ứng [S4]. Đây là một lần chạy riêng, không phủ nhận lần kiểm tra độc lập thất bại sau đó.

### 3.2. Phát hiện lỗi và prompt sửa thực tế

**Trích nguyên văn toàn bộ tin nhắn báo lỗi và yêu cầu sửa** [H12-F]:

```text
CH1-F12 đã được kiểm tra độc lập.



Kết quả:

- Chạy bộ test gốc: 157 passed, 7 failed.
- Cả 7 lỗi đều phát sinh từ dòng 310 trong `tests/test_determinant_laplace.py`:\
  `names & frame.f_locals.keys()`
- Lỗi: `TypeError: unsupported operand type(s) for &: 'set' and 'list'`.
- Sau khi thay bằng `names & set(frame.f_locals)` trên bản sao, kết quả: **164 passed, 0 failed**.

Yêu cầu:

1. Chỉ sửa biểu thức giao tập hợp trong `tests/test_determinant_laplace.py` từ:\
   `names & frame.f_locals.keys()`\
   thành:\
   `names & set(frame.f_locals)`
2. Giữ nguyên logic kiểm tra các biến trung gian, không loại bỏ hoặc bỏ qua test.
3. Không sửa `src/determinant_laplace.py`, Oracle hay các hàm khác.
4. Chạy lại toàn bộ pytest F12 và báo cáo kết quả thực tế.
5. Không thực hiện Bước 5 hoặc đánh dấu REVIEWED/ACCEPTED thay tôi.

Đây là sửa lỗi tương thích trong bộ test, không phải thay đổi hợp đồng F12-D01–D06.
```

Số liệu 157 passed/7 failed và bản sao 164 passed/0 failed ở trên là **báo cáo kiểm tra độc lập của người dùng**. Chưa truy xuất được stdout/traceback đầy đủ, file bản sao, hash hoặc môi trường của hai lần đó; các chứng cứ này là **MISSING**. Dòng TypeError được trích từ tin nhắn, không phải traceback tự dựng.

### 3.3. Nguyên nhân và phạm vi bản sửa — nhận xét mới

Lỗi nằm trong callback trace của test_observed_arithmetic_intermediates_keep_approved_type, dòng 310: phép & nhận bên trái là set nhưng bên phải là list theo lỗi đã báo. set & list không được hỗ trợ. Với dict chuẩn, keys() thường trả dict_keys và có thể giao với set; vì vậy không được suy rằng mọi Python runtime đều lỗi hoặc khẳng định nguyên nhân môi trường khi thiếu bằng chứng.

set(frame.f_locals) tạo tập các tên biến từ mapping, nên giao tập hợp có toán hạng phù hợp. Bản sửa giữ vòng duyệt các tên cần kiểm tra, assertion kiểu trung gian, theo dõi seen và phục hồi trace; không bỏ bảy ca tham số hóa. Đây là lỗi mã kiểm thử/khả năng tương thích, không phải bằng chứng công thức Laplace sai.

Source vẫn khai triển hàng đầu, lập minor bằng vòng lặp và không bỏ nhánh hệ số 0. Test test_minor_tree_order_ownership_and_zero_coefficient kiểm cây minor; _leibniz_exact cung cấp reference độc lập. Đối chiếu DET-01–DET-14, PROP-04/05, PRES-03 và Oracle §9.3 giúp kiểm cả đáp án lẫn phương pháp.

### 3.4. Phản hồi sửa và kiểm chứng sau sửa

**Trích nguyên văn phản hồi AI sau sửa** [H12-F]:

```text
Đã sửa đúng một biểu thức tại [test_determinant_laplace.py:310](</C:/Users/ADMIN/Toán cho ML/chapters/ch1_linear_algebra/tests/test_determinant_laplace.py:310>) thành `names & set(frame.f_locals)`, giữ nguyên logic kiểm tra và toàn bộ test.

Chạy lại toàn bộ pytest F12: **164 passed, 0 failed**, trong **0,88 giây**. Các cảnh báo số học dự kiến vẫn được kiểm tra.

Xác nhận chỉ file test trên thay đổi; source, Oracle và các file khác giữ nguyên. Chưa thực hiện Bước 5 hoặc đánh dấu REVIEWED/ACCEPTED.
```

Lịch sử còn lưu lệnh chạy toàn suite F12:

```powershell
python -B -m pytest -p no:cacheprovider chapters/ch1_linear_algebra/tests/test_determinant_laplace.py -q -rP
```

Command ID exec-988aa337-daaa-4d58-af9b-1bb7e0c3e27a, exit code 0; **trích nguyên văn dòng stdout**:

```text
164 passed in 0.88s
```

Đây là lần chạy của AI trên repository sau sửa, **khác** bản sao người dùng báo đạt 164 ca. Các cảnh báo số học được capture vẫn xuất hiện trong output.

Sau đó, [S5] lưu lệnh chạy chung F12/F13 cùng stdout, môi trường và SHA-256:

```powershell
python -B -m pytest -p no:cacheprovider chapters/ch1_linear_algebra/tests/test_determinant_laplace.py chapters/ch1_linear_algebra/tests/test_determinant_elimination.py -q -rP
```

**Trích nguyên văn dòng tổng kết trong stdout của [S5]:**

```text
387 passed, 1 warning in 2.33s
```

[S5] ghi exit code 0, failed=0, skipped=0, Python 3.12.7/NumPy 2.1.3. Cảnh báo summary thuộc ca số học F13, không phải lỗi giao tập hợp F12. 387 là tổng ca hai suite, không phải 387 ca F12. Bốn hash source/test F12/F13 hiện tại khớp [S5]; riêng F12:

```text
src/determinant_laplace.py
8AD1F34B8AB2BE26273E8A46BD3EE5181C803533296BA32747CF35F8258782DF
tests/test_determinant_laplace.py
F67F7C76B6A7FFDAB23BCAA7E0F7F45C39A2FDF23A26C99F4899F6A4B35D9DD0
```

Hash source F12 này cũng trùng hồ sơ ban đầu [S4]. Không sửa log cũ để che sự khác nhau giữa các lần chạy.

### 3.5. Điều học được — nhận xét mới, không thay Bước 5

AI có thể sinh đúng thuật toán nhưng test quan sát nội bộ chưa đủ tương thích. Cần đọc nơi lỗi thực sự phát sinh, sửa tối thiểu, giữ assertion và chạy lại toàn suite. Phải gắn kết quả với phiên bản, môi trường và nguồn output; không trộn một lần chạy thành công với bằng chứng độc lập khác. Trường hợp này minh họa một hạn chế thực tế của sản phẩm AI, không cần dựng thêm lỗi toán học.

## 4. Danh mục nguồn và phần còn thiếu

### 4.1. Nguồn truy xuất được

- **[S0] Đề giảng viên:** [yêu cầu prompt tiêu biểu, dòng 69](<C:/Users/ADMIN/Downloads/Bài tập lớn Lập trình Phương pháp toán cho Máy học bằng Python với Vibe Coding.md:69>); §3.1 nêu kiểm chứng, gỡ lỗi và phản tư.
- **[S1] Bộ prompt/quy trình:** [MASTER/Common](<C:/Users/ADMIN/Toán cho ML/chapters/ch1_linear_algebra/PROMPTS.md:13>), CH1-F12 dòng 373, CH1-F15 dòng 454. ZIP [Mathematic_for_ML-main.zip](<C:/Users/ADMIN/Downloads/Mathematic_for_ML-main.zip>) chứa flow/RULES.md §10, prompt_templates.md P01/P03/§5, checklist.md §4–5 và flow_explanation.md. Đây là quy tắc/template, không tự là bằng chứng đã gửi prompt.
- **[S2] Prompt F15 thực gửi:** [attachment gốc, 150 dòng](<C:/Users/ADMIN/.codex/attachments/05a978f8-8ae8-4e12-973c-b829085d3e35/Văn bản đã dán.txt>).
- **[S3] Hồ sơ F15:** [PROMPT_LOG.md dòng 2551](<C:/Users/ADMIN/Toán cho ML/PROMPT_LOG.md:2551>), kết quả/môi trường dòng 2690–2728, hash dòng 2732–2735; source/test liên kết ở §2.
- **[S4] Hồ sơ F12 ban đầu:** [PROMPT_LOG.md dòng 1889](<C:/Users/ADMIN/Toán cho ML/PROMPT_LOG.md:1889>), kết quả dòng 2025, hash cũ dòng 2084–2087. Hash test ban đầu khác bản đã sửa; không dùng kết quả ban đầu để chứng nhận test hiện tại.
- **[S5] Bằng chứng chạy chung:** [pytest_f12_f13_20261126.json](<C:/Users/ADMIN/Toán cho ML/chapters/ch1_linear_algebra/benchmarks/pytest_f12_f13_20261126.json>); recorded_at_utc=2026-11-26T01:10:20.198Z; đối chiếu [PROMPT_LOG.md dòng 2895](<C:/Users/ADMIN/Toán cho ML/PROMPT_LOG.md:2895>).

**Lịch sử đã đọc trực tiếp bằng read_thread**, thread 01a203e8-a6db-7151-8e5c-1377231b5ef1, host local:

- **[H15]** turn 01a211e4-a801-7dd3-8960-c62a0271e155: attachment [S2], phản hồi cuối msg_0fb6f5fedae9bf40016b06a5131b8c87d094b130472cc04506 và command pytest nêu ở §2.3.
- **[H12-G]** turn 01a21182-6d3a-7720-935f-e5825b18fc18: prompt phê duyệt/sinh mã, phản hồi cuối msg_0f705b7e50b0118e016b068ab765ac87d0aed7224fe7d3388a; command ban đầu exec-0428f84f-e5a1-4547-9887-3b726b45a10a có stdout 164 passed in 0.67s.
- **[H12-F]** turn 01a21192-5a20-7720-9065-c6ade7fa2baf: tin nhắn user 01a21192-5b19-7c12-95a5-d3483bb166df, phản hồi cuối msg_0f705b7e50b0118e016b068c0b122487d0897ba8f52d09b11b và command sau sửa nêu ở §3.4.

Các trích đoạn lịch sử được lưu ngay trong tài liệu này; ID giúp truy nguyên nhưng không thay bản xuất hội thoại đầy đủ.

### 4.2. Chứng cứ MISSING và giới hạn bàn giao

- Stdout/traceback đầy đủ, hash, môi trường của lần kiểm tra độc lập F12 157 passed/7 failed và bản sao 164 passed; hiện có tin nhắn báo cáo, không có artifact gốc tương ứng.
- Chưa đủ chứng cứ xác định vì sao môi trường kiểm tra độc lập trả list ở biểu thức keys(); không quy lỗi cho phiên bản Python hoặc công cụ cụ thể.
- Định danh mô hình/phiên bản AI chính xác của các lượt gốc.
- Repository chưa có bản xuất đầy đủ lịch sử F12/F15 và file stdout riêng F15/F12 sau sửa; các output đã truy xuất được từ lịch sử và trích có nguồn ở trên. [S5] có stdout riêng trong JSON.
- Bước 5 và nghiệm thu do sinh viên xác nhận; hồ sơ này không tự đánh dấu REVIEWED/ACCEPTED.

Hai trường hợp có prompt và phản hồi thực truy xuất được; phần chứng cứ độc lập còn thiếu đã được nêu rõ. Không suy kết quả kiểm thử mới từ việc tuyển chọn tài liệu.

