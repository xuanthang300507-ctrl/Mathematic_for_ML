# Nhật ký prompt và thực thi

## CH1-F02 — P01 — 24/11/2026 (Asia/Bangkok)

### Phạm vi và nguồn

- Công cụ: Codex; định danh phiên bản mô hình chính xác không được cung cấp
  cho bản ghi này. Không suy đoán phiên bản.
- Đây là bản ghi tương tác F02 hiện tại, không tái dựng đầy đủ các phiên trước.
- Prompt đã chọn: `chapters/ch1_linear_algebra/PROMPTS.md`, Master,
  Common Execution Contract và CH1-F02 (ZIP P01).
- Nguồn: đề giảng viên trong Downloads, Spec §5.1.2, §§6–8, Oracle OP-04,
  nhánh liên hợp OP-05, phần F02 của PRES-01; bốn tệp flow trong ZIP.
- Chỉ thực hiện F02. Giữ nguyên hai tệp F01, master prompt và đáp án Oracle.

### Tương tác thực tế và phê duyệt

Tóm tắt yêu cầu triển khai của người dùng: thực hiện Gate riêng F02; chỉ sinh
mã sau khi hết BLOCKING; tạo source/pytest riêng; giải thích toán học trước
mã; ít nhất năm ca có ý nghĩa, gồm hai ca biên; báo đúng kiểm thử đã chạy;
không thực hiện thay Bước 5 và không chuyển sang F03.

Phản hồi AI trước phê duyệt: giao diện F02 chưa được duyệt; đề xuất gói A
và phương án B từ chối NaN/Infinity; chưa tạo hoặc chạy test F02.

Người dùng phê duyệt trong lượt hiện tại (nguyên văn):

> **CONFIRMED — APPROVED GÓI A RIÊNG CHO CH1-F02**
>
> Tôi phê duyệt toàn bộ gói A như đề xuất cho CH1-F02, không phụ thuộc vào
> việc CH1-F01 đã được nghiệm thu hay chưa.
>
> Các điều khoản đã chốt:
> 1. Đầu vào là NumPy ndarray 2D có kích thước dương, dtype signed/unsigned
> integer, floating-point hoặc complex.
> 2. Không chuyển đổi ngầm list, tuple, ndarray 1D hoặc dtype không hỗ trợ.
> 3. Kết quả là ndarray mới, shape đảo chiều, giữ nguyên dtype và không chia
> sẻ bộ nhớ với input.
> 4. Chấp nhận NaN/Infinity; thực hiện chuyển vị liên hợp theo từng phần tử.
> 5. TypeError cho loại đối tượng/dtype không hỗ trợ; ValueError cho sai số
> chiều hoặc chiều bằng 0.
> 6. Không cố định thông báo lỗi hoặc thứ tự kiểm tra khi có nhiều vi phạm
> đồng thời.
> 7. Kiểm tra chính xác shape, dtype và giá trị; xử lý NaN theo vị trí,
> Infinity theo dấu; không sử dụng dung sai.
> 8. Triển khai bằng vòng lặp và liên hợp từng phần tử, không dùng phép
> chuyển vị liên hợp toàn ma trận có sẵn.
>
> Đây là quyết định đã phê duyệt cho F02. Hãy cập nhật trạng thái quyết định/Spec
> nếu quy trình yêu cầu, sau đó tiếp tục đúng workflow. Chưa được tự động chuyển
> sang triển khai hoặc viết/chạy test nếu bước hiện tại chưa cho phép.

Đã cập nhật Spec §8.1 bằng hợp đồng riêng F02. Không mở rộng thành quy tắc
chung cho hàm khác. Gate 1 đủ điều kiện; không còn BLOCKING cho F02.
Triển khai tiếp theo thuộc Bước 4 đã được yêu cầu. Master M8 cho phép test
sơ bộ ở Bước 4; chúng không thay Bước 5 hoặc kiểm chứng chính thức Bước 6.

### Giải thích và kế hoạch trước sinh mã

Với A shape (m,n), B shape (n,m), B[j,i] = conjugate(A[i,j]). Với x+iy,
giá trị đích là x-iy. Liên hợp số thực giữ nguyên. Hai lần thực hiện phục hồi A.

Giả mã: kiểm tra loại/số chiều/dtype/kích thước; cấp phát riêng B cùng dtype;
duyệt từng (i,j), lấy liên hợp vô hướng và gán B[j,i]; trả B. Mỗi vị trí đích
được gán đúng một lần từ đúng vị trí nguồn. Mã không phụ thuộc F01.

Chi phí với dtype cố định: thời gian O(mn), bộ nhớ kết quả O(mn), bộ nhớ phụ
ngoài kết quả O(1). Không có cộng dồn hoặc chia gây tích lũy sai số.

Kế hoạch đã trình bày trước sinh mã:

- OP-04: ma trận thực 2x3 và đáp án cố định từ Oracle.
- OP-05: đúng nhánh liên hợp của ma trận phức Z; phân biệt Z^H với Z^T.
- PRES-01: riêng chuyển vị liên hợp của A = [[1,-2],[3,4]].
- Phức chữ nhật; biên 1x1 phức; biên hàng/cột; ma trận không.
- Liên hợp chuyển vị kép; so độc lập NumPy; dtype, số nguyên unsigned lớn.
- NaN/Infinity theo thành phần; signed zero; view/input chỉ đọc.
- Lỗi loại đối tượng/dtype, số chiều và kích thước rỗng; bảo toàn khi có lỗi.

### Môi trường và sự kiện thực tế trước sinh mã

- Python mặc định 3.12.7; có NumPy, chưa có pytest.
- Đã thử cài pytest vào thư mục tạm riêng bằng `python -B -m pip install
  --disable-pip-version-check --no-input --no-compile --no-cache-dir
  --target <thư-mục-tạm-F02> pytest`.
- Kết quả thực tế: exit code 1, không phân giải được `pypi.org`; pip báo
  không tìm được bản phân phối sau các lần thử kết nối. Đây là lỗi mạng/môi
  trường, chưa phải lỗi chương trình hoặc test F02 thất bại.
- Đã kiểm tra trực tiếp phép liên hợp NumPy scalar trên int64, uint64 lớn,
  float32 âm 0, complex64 có Infinity và complex128 có NaN; giữ dtype và
  đổi dấu phần ảo như yêu cầu. Đây là kiểm tra lựa chọn phép vô hướng, không
  phải kiểm thử source F02 chưa được tạo.

### Trạng thái tại thời điểm chốt Gate 1

- Hợp đồng: CONFIRMED riêng F02.
- Source và pytest: chưa tạo tại thời điểm ghi phần này.
- Kiểm thử source F02: chưa thực thi tại thời điểm ghi phần này.
- Student Understanding Gate: PENDING; không đánh dấu REVIEWED/ACCEPTED.
- Các bước sinh mã và chạy sơ bộ thực tế sẽ được ghi tiếp bên dưới.

### Bước 4 — source và pytest đã tạo

Đã tạo hai tệp riêng:

- `chapters/ch1_linear_algebra/src/matrix_conjugate_transpose.py`
- `chapters/ch1_linear_algebra/tests/test_matrix_conjugate_transpose.py`

Source có một hàm sản phẩm; kiểm tra dữ liệu, cấp phát `np.empty` cùng dtype,
duyệt hai chỉ số, lấy `value = A[row_index, column_index]` rồi gọi
`value.conjugate()` trên scalar. Không gọi F01 hoặc phép transpose/liên hợp
toàn mảng. Các phép ma trận NumPy chỉ nằm trong mã oracle độc lập của test.

Khi rà test trước lần chạy đầu, đã tách kiểm tra dấu số 0 sang ca signed-zero
riêng. Đáp án literal của các Oracle toán học dùng so giá trị chính xác theo
thành phần; việc dựng một hằng phức có phần ảo 0 không luôn mã hóa dấu IEEE
của số 0 như phép liên hợp. Đây là điều chỉnh test trước thực thi, không phải
một test failure đã quan sát hoặc lỗi chương trình. Không đổi đáp án Oracle.

### Chuẩn bị môi trường thành công

Sau lỗi DNS trong môi trường hạn chế, đã chạy lại việc tải pytest vào thư
mục tạm riêng với quyền truy cập mạng được công cụ chấp thuận. Lệnh thực tế:

```powershell
$f02TestDeps = Join-Path ([IO.Path]::GetTempPath()) 'codex-ch1-f02-7dbe8fb02acc4107a9d417920e4fe67b'
Write-Output ('F02_TEST_DEPS=' + $f02TestDeps)
python -B -m pip install --disable-pip-version-check --no-input --no-compile --no-cache-dir --retries 0 --timeout 20 --target $f02TestDeps pytest
```

Exit code 0. Đã cài pytest 9.2.0 và phụ thuộc vào
`C:\Users\ADMIN\AppData\Local\Temp\codex-ch1-f02-7dbe8fb02acc4107a9d417920e4fe67b`.
Không cài vào Python toàn cục hay thay đổi dependency của dự án.

### Kiểm thử sơ bộ thực sự đã chạy

Thư mục làm việc: `C:\Users\ADMIN\Toán cho ML`.
Môi trường: Windows, Python 3.12.7, NumPy 2.1.3, pytest 9.2.0,
pluggy 1.7.0. Python executable:
`C:\Users\ADMIN\AppData\Local\Programs\Python\Python312\python.exe`.

Lệnh thực tế:

```powershell
$env:PYTHONPATH = 'C:\Users\ADMIN\AppData\Local\Temp\codex-ch1-f02-7dbe8fb02acc4107a9d417920e4fe67b'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
python -B -m pytest -p no:cacheprovider chapters/ch1_linear_algebra/tests/test_matrix_conjugate_transpose.py -v
```

Đầu ra quan sát: `collected 48 items`; tất cả từng ca đều PASSED;
`48 passed in 0.97s`. Exit code 0. Không quan sát lỗi chương trình.
Tắt bytecode/cache và plugin tự nạp để tránh tạo cache trong dự án.

| Nhóm test đã thực thi | Số trường hợp pytest |
| --- | ---: |
| Đáp án cố định, gồm ba phần Oracle bắt buộc | 8 |
| Dtype và NumPy oracle độc lập | 12 |
| Hai lần chuyển vị liên hợp | 3 |
| OP-05 phân biệt với chuyển vị thường | 1 |
| NaN/Infinity theo từng thành phần | 2 |
| Signed zero | 1 |
| Unsigned integer lớn | 1 |
| View chỉ đọc, stride âm, bố trí Fortran | 3 |
| Đối tượng không phải ndarray | 5 |
| Dtype không hỗ trợ | 6 |
| Sai số chiều | 3 |
| Kích thước rỗng | 3 |
| Tổng | 48 |

Ánh xạ thực tế: OP-04 đúng dữ liệu/đáp án chính thức; chỉ nhánh liên hợp
của OP-05; chỉ lời gọi F02 trên dữ liệu chuẩn của PRES-01. Mỗi lời gọi đều
có kiểm tra bảo toàn đầu vào, kể cả nhánh lỗi. Không đánh dấu toàn bộ OP-05
hoặc PRES-01 hoàn tất, và không coi 48 trường hợp là 48 Oracle ID. Các ca
giao diện bổ sung không được gán thành kết quả toàn bộ nhóm IN chính thức.

### Kiểm tra tĩnh và tính toàn vẹn

Đã chạy script qua stdin bằng `python -B -X utf8 -` để kiểm tra AST:

- Cả source và test parse được với `feature_version=(3, 10)`; mỗi dòng
  Python không quá 79 ký tự. Đây là kiểm tra cú pháp, không phải chạy Python 3.10.
- Source có đúng một hàm `matrix_conjugate_transpose`.
- Các lời gọi source: `np.empty`, `range`, `isinstance`, `TypeError`,
  `ValueError`, `value.conjugate`. Đã đọc mã để xác nhận `value` là scalar
  tại một vị trí input trước phép liên hợp.
- Không có `.T`, `transpose`, `swapaxes`, `moveaxis`, phép `@`, phép toán
  `linalg` hoặc phép whole-array conjugation thay thuật toán.

Kết quả script: exit code 0, tất cả kiểm tra trên đạt.

SHA-256 sau khi chạy test:

```text
matrix_conjugate_transpose.py
AB826849103EE75BE855FD7B5AE09EE563A23DB818C691AB57D33F2F257A30B5
test_matrix_conjugate_transpose.py
E19FC80099B1C650648C18DD62295AA2D585AE42A7591ECB043428DF7DA6C4E2
```

Đã đối chiếu hash trước/sau của bốn tệp cần bảo vệ; đều không đổi trong lượt:

```text
src/matrix_transpose.py
6D934D238198248A291BFD6034E67261F14567C44143E2A0C5407426F921E99D
tests/test_matrix_transpose.py
BE37FA0EDD3840787907FC91A9969E1AE718782A1B3AB3A975C55DE0C2727EA7
oracle_test_cases.md
585215D825E76E4FE5A4F79E16AC95E334363B46D6CA7855731B8090309E30FB
PROMPTS.md
A4BA631661AD01A2374DDE00133C02C9EE2C8949101C3A20FC6AAF3BD780E6FF
```

Hash F01 ở đây là bản có sẵn lúc bắt đầu ngày 24/11, không suy ra rằng nó
giống bản của ngày 20/11. Không chạy test F01 trong lượt F02 này.

### Bàn giao và trạng thái sau Bước 4

- Tệp tạo: source F02, pytest F02 và nhật ký gốc `PROMPT_LOG.md` này.
- Tệp sửa: chỉ bổ sung hợp đồng riêng F02 tại Spec §8.1.
- Source F02: GENERATED; 48 trường hợp sơ bộ đã EXECUTED/PASSED.
  Có thể mô tả là TESTED ở mức phản hồi Bước 4, không phải nghiệm thu.
- Gate 1: đủ điều kiện theo phê duyệt riêng F02; không còn BLOCKING.
- Gate 2 / Bước 5: PENDING, sinh viên chưa xác nhận đọc hiểu trong lượt này.
- Gate 3 / Bước 6: PENDING cho kiểm chứng chính thức sau Understanding Gate.
- REVIEWED/ACCEPTED: chưa được xác lập. Không thực hiện F03.
- Giới hạn: chưa cam kết ngữ nghĩa subclass mask/metadata; chưa chạy runtime
  Python 3.10. NaN/Infinity là quy tắc cho giá trị máy ngoài trường số toán học.
- Sinh viên tự kiểm tra cách đảo chỉ số/shape, bước liên hợp scalar, bảo toàn
  input/bộ nhớ, chính sách dtype/lỗi, và tính độc lập của các đáp án kiểm thử.
  Đây là hướng dẫn bàn giao, không thay phần tự giải thích ở Bước 5.

## CH1-F03 — P01 — 24/11/2026 (Asia/Bangkok)

### Nguồn, tương tác và phê duyệt riêng F03

- Công cụ: Codex; không có định danh phiên bản mô hình chính xác để ghi.
- Nguồn đã đọc: Master, Common Execution Contract, CH1-F03 trong PROMPTS;
  Spec §5.1.3, §§6–8; Oracle OP-06, OP-07, PROP-01 và phần F03 của PRES-01;
  đề giảng viên và bốn tệp quy trình flow trong ZIP đã đối chiếu ở phiên này.
- Yêu cầu thực tế: chỉ triển khai `matrix_add(A, B)` và pytest riêng, cộng
  từng phần tử; bảo toàn hai input; không sửa code/test F01/F02, Spec,
  Oracle hoặc triển khai F04; không làm thay Student Understanding Gate.
- AI trước đó đã dừng ở Gate, đề xuất D01–D06. Đề xuất cũ D04 từ chối mất
  chính xác khi chuyển nguyên và D05 từ chối NaN/Infinity KHÔNG được dùng
  làm hợp đồng cuối cùng.

Người dùng phê duyệt “gói A có điều chỉnh”, chỉ dành cho F03. Bản ghi các
quyết định dưới đây là tóm tắt trung thực, không phải toàn văn tin nhắn:

| Mã | Quyết định hiện có hiệu lực | Trạng thái |
| --- | --- | --- |
| D01 | Hai ndarray 2D, kích thước dương, dtype i/u/f/c, shape giống hệt; không chuyển đổi list/tuple hoặc broadcasting. Output mới, không chung bộ nhớ với hai input. TypeError cho đối tượng/dtype; ValueError cho số chiều, kích thước rỗng hoặc lệch shape. | CONFIRMED |
| D02 | Dtype kết quả theo np.result_type của hai dtype. Không dùng np.add hoặc phép cộng toàn ma trận làm thuật toán. Nếu hai dtype đều nguyên mà dtype chung thành floating-point, báo TypeError. result_type không tự giải quyết tràn số. | CONFIRMED |
| D03 | Với dtype kết quả nguyên, cộng bằng Python int, kiểm tra giới hạn trước khi lưu, vượt giới hạn báo OverflowError; bảo toàn hai input cả khi lỗi. | CONFIRMED |
| D04 | Cho phép nguyên ghép float/complex theo dtype chung và chấp nhận làm tròn. Không bắt buộc từ chối nguyên không biểu diễn chính xác; phải nêu rủi ro và kiểm thử minh họa. Không tự dùng độ chính xác cao hơn hoặc đổi dtype output. | CONFIRMED WITH ADJUSTMENT |
| D05 | Nhận NaN/Infinity; cho lan truyền theo IEEE/dtype. Không tự báo lỗi vì input/output không hữu hạn. Kiểm thử cả tràn chấm động; không bỏ qua cảnh báo hoặc sửa kết quả để test đạt. | CONFIRMED WITH ADJUSTMENT |
| D06 | Shape/dtype chính xác; nguyên chính xác. Float/complex đối chiếu NumPy độc lập trên cùng dtype với NaN/Infinity; tách khỏi tính chất toán học có dung sai thích hợp khi cần. Bảo toàn hai input, gồm nhánh ngoại lệ. | CONFIRMED WITH ADJUSTMENT |

Gate 1 đã đủ điều kiện. Không còn BLOCKING hoặc quyết định mới cần duyệt
trong phạm vi triển khai này. Spec giữ nguyên theo phạm vi yêu cầu; nhật ký
này là bản ghi quyết định bổ sung riêng F03, không áp dụng cho F04 trở đi.

### Giải thích và kế hoạch trước sinh mã

Với A,B cùng shape (m,n), C[i,j] = A[i,j] + B[i,j], output cũng shape (m,n).
Cả hai chiều phải khớp trước vòng lặp. Trên số phức dùng cộng thông thường,
không liên hợp. Output được cấp phát riêng nên cả khi A và B cùng đối tượng
hoặc chung backing storage, không cần sửa dữ liệu của người gọi.

Giả mã đã trình bày trước sinh mã:

1. Kiểm tra từng đối tượng, số chiều, dtype, kích thước dương và cùng shape.
2. Lấy dtype chung bằng np.result_type; loại cặp nguyên nếu kiểu chung là float.
3. Cấp phát C riêng theo shape input và dtype chung.
4. Nếu kết quả nguyên: cộng từng cặp bằng Python int, kiểm tra np.iinfo rồi lưu.
5. Nếu float/complex: chuyển từng scalar sang dtype chung rồi cộng scalar;
   over/invalid được báo bằng RuntimeWarning, không bị tắt hoặc thay giá trị.
6. Trả C. Mỗi vị trí được ghi đúng một lần từ đúng cặp phần tử nguồn.

Chi phí với dtype cố định: O(mn) thời gian, O(mn) bộ nhớ output, O(1) bộ nhớ
phụ. Nhánh nguyên dùng int Python để tránh cuộn giá trị trước khi kiểm tra.
Nhánh chấm động chịu làm tròn; các đồng nhất thức toán học không tự bảo đảm
chính xác tuyệt đối cho mọi số máy hoặc NaN/Infinity.

Kế hoạch test trước sinh mã (chưa phải kết quả thực thi):

- OP-06: A=[[1,-2],[3,4]], B=[[0,5],[-1,2]], tổng [[1,3],[2,6]].
- OP-07: 2x2 cộng 1x2 phải báo lỗi shape, dù NumPy có thể broadcasting.
- PROP-01: cả hai vế chuyển vị tổng bằng [[1,2],[3,6]], dùng NumPy transpose
  độc lập và đáp án literal; không phụ thuộc F01 được nghiệm thu.
- PRES-01: riêng lời gọi cộng trên dữ liệu A,B chuẩn, chụp cả hai toán hạng.
- Biên 1x1, cộng ma trận không, cộng hai ma trận đối nhau; hàng/cột/chữ nhật.
- Số phức, dtype hỗn hợp, nguyên signed/unsigned hợp lệ và cặp bị loại.
- Biên int8/int64/uint64; tràn dương/âm và nhánh đã tính một phần output.
- Nguyên lớn ghép float/complex bị làm tròn, float32 vẫn tính ở float32.
- NaN/Infinity theo từng thành phần; overflow/invalid phát RuntimeWarning.
- Cả hai toán hạng: input chỉ đọc/view/chung bộ nhớ và nhánh lỗi giao diện.
- So giá trị máy với NumPy trên cùng dtype không dùng dung sai để che lỗi.
  Ca toán học float64 nhỏ riêng có thể dùng sai số tuyệt đối 4*eps với
  toán hạng có độ lớn dưới 1; đây không phải ngưỡng chung của chương.

Trạng thái tại thời điểm chốt Gate: source/test F03 chưa tạo, chưa chạy;
Bước 5 và kiểm chứng chính thức Bước 6 vẫn PENDING. Bước 4 cho phép kiểm
thử sơ bộ theo Master M8. Sự kiện sinh mã/thực thi được ghi tiếp bên dưới.

### Sinh mã F03 và kiểm tra trước thực thi

Đã tạo `src/matrix_add.py` và `tests/test_matrix_add.py` trong thư mục chương.
Source có đúng một hàm sản phẩm `matrix_add`, có type hints và docstring.
Nhánh nguyên dùng int Python, kiểm tra giới hạn trước lưu. Nhánh còn lại
chuyển hai scalar sang dtype chung rồi cộng; không tạo bản sao ép dtype của
cả ma trận, không dùng A+B, np.add hoặc broadcasting làm thuật toán.

Các chế độ over/invalid được đặt thành `warn` trong context và phục hồi
sau lời gọi. Đây là phát RuntimeWarning thay cho việc tự từ chối giá trị
không hữu hạn; không dùng chế độ ignore, không sửa hoặc thay NaN/Infinity.
Các test cảnh báo dùng pytest.warns để bắt và xác nhận RuntimeWarning từ
cả implementation và oracle; cảnh báo không bị bỏ qua để làm test đạt.

Kiểm tra định dạng trước lần chạy pytest phát hiện ba dòng test dài 80,
82 và 81 ký tự; đã ngắt dòng trước thực thi. Chưa có test số học nào được
chạy hoặc thất bại tại thời điểm sửa định dạng này. Không sửa source sau
lần chạy pytest đạt bên dưới; không tạo lịch sử lỗi giả.

### Lệnh và kết quả kiểm thử sơ bộ F03

Thư mục làm việc: `C:\Users\ADMIN\Toán cho ML`.
Môi trường: Windows, Python 3.12.7, NumPy 2.1.3, pytest 9.2.0,
pluggy 1.7.0. Tái sử dụng thư mục pytest tạm từ lượt F02, không cài thêm gói.

Lệnh thực tế:

```powershell
$env:PYTHONPATH = 'C:\Users\ADMIN\AppData\Local\Temp\codex-ch1-f02-7dbe8fb02acc4107a9d417920e4fe67b'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
python -B -m pytest -p no:cacheprovider chapters/ch1_linear_algebra/tests/test_matrix_add.py -v
```

Đầu ra thực tế: `collected 80 items`, mọi trường hợp đều PASSED,
`80 passed in 0.71s`. Exit code 0. Không có lỗi chương trình hoặc môi trường
trong lần chạy này. Không có test bỏ qua; 18 hàm test được tham số hóa thành
80 trường hợp pytest.

| Nhóm đã chạy | Số trường hợp |
| --- | ---: |
| Đáp án cố định, gồm OP-06 và phần F03 của PRES-01 | 7 |
| Dtype chung và NumPy oracle độc lập | 10 |
| Cặp nguyên có dtype chung floating-point bị từ chối | 4 |
| Tràn nguyên, gồm sau khi đã tính một phần output | 5 |
| Biên kiểu nguyên còn hợp lệ | 3 |
| Nguyên lớn ghép float/complex bị làm tròn | 2 |
| Giữ quy tắc tính float32 | 1 |
| NaN/Infinity đầu vào theo từng thành phần | 2 |
| Tràn float/complex và RuntimeWarning | 5 |
| Infinity đối dấu, NaN và RuntimeWarning invalid | 2 |
| Phục hồi chế độ báo lỗi số học của người gọi | 1 |
| PROP-01 theo dữ liệu và đáp án chính thức | 1 |
| Đáp án toán học float64 nhỏ với dung sai riêng | 1 |
| OP-07 và các lỗi shape có thể bị broadcasting | 3 |
| Lỗi giao diện ở từng phía A/B, kiểm tra cả hai input | 30 |
| Cùng đối tượng, view chồng lấn, input chỉ đọc | 3 |
| Tổng | 80 |

Phân biệt các loại bằng chứng:

- OP-06: đúng dữ liệu A,B và đáp án [[1,3],[2,6]]. Cùng lời gọi có ảnh chụp
  độc lập cả A,B nên kiểm chứng thêm phần F03 của PRES-01.
- OP-07: đúng input 2x2 và 1x2, quan sát ValueError theo D01, hai input giữ nguyên.
- PROP-01: hai vế đều khớp [[1,2],[3,6]]. Dùng chuyển vị NumPy độc lập;
  không nhận đây là nghiệm thu tích hợp F01 hoặc bằng chứng sinh viên hiểu F01.
- Các ca kiểu máy so chính xác shape/dtype và từng thành phần với NumPy
  trên cùng dtype. Đây không phải lời khẳng định mọi phép cộng chấm động
  đều chính xác như số thực lý tưởng.
- Ca toán học float64 nhỏ dùng atol=4*eps, rtol=0, vì toán hạng có độ lớn
  dưới 1 và chỉ một phép cộng. Không áp dụng ngưỡng này cho mọi dtype/thang đo.
- 8 trường hợp test có xác nhận RuntimeWarning dự kiến; chúng đều đạt và
  không được ghi nhầm là lỗi thuật toán. Có cả NaN với thành phần kia hữu hạn.
- 80 trường hợp không phải 80 Oracle ID. Không đánh dấu toàn bộ PRES-01
  hoàn tất hoặc tự nhận các ca IN chính thức đều đã đạt.

### Kiểm tra tĩnh và tính toàn vẹn F03

Đã chạy script AST qua stdin bằng `python -B -X utf8 -`, exit code 0:

- Source và test parse được với feature_version=(3,10); không dòng Python
  nào vượt 79 ký tự sau sửa định dạng. Chưa chạy trên runtime Python 3.10.
- Source có đúng một hàm sản phẩm. Không có np.add, sum, vectorize,
  frompyfunc, einsum, broadcast_to, dot hoặc matmul.
- Chỉ có hai biểu thức cộng: `int(A[i,j]) + int(B[i,j])` và `left + right`.
  Đã đọc dữ liệu của left/right: mỗi biến là một scalar chuyển sang dtype
  chung, không phải toán hạng ma trận.
- Không tạo __pycache__ hoặc .pytest_cache trong thư mục chương.

SHA-256 của hai tệp sau lần chạy đạt:

```text
src/matrix_add.py
3E337DD5ED26825EEFCB91BED48F79D806E57AF71DD8853C36A94D0558EC1C79
tests/test_matrix_add.py
0C803AFA74FE69B53A5B31A3579ECFD39000D4C7F21C54EFD2DE6FC10A92E971
```

Đã so hash đầu/cuối của bảy tệp cần bảo vệ; tất cả không đổi trong lượt:

```text
spec.md
8ADA464D9163AF01469167754FDCEB4965220E525B353AD07D38A435F1E2CFDF
oracle_test_cases.md
585215D825E76E4FE5A4F79E16AC95E334363B46D6CA7855731B8090309E30FB
PROMPTS.md
A4BA631661AD01A2374DDE00133C02C9EE2C8949101C3A20FC6AAF3BD780E6FF
src/matrix_transpose.py
6D934D238198248A291BFD6034E67261F14567C44143E2A0C5407426F921E99D
src/matrix_conjugate_transpose.py
AB826849103EE75BE855FD7B5AE09EE563A23DB818C691AB57D33F2F257A30B5
tests/test_matrix_transpose.py
BE37FA0EDD3840787907FC91A9969E1AE718782A1B3AB3A975C55DE0C2727EA7
tests/test_matrix_conjugate_transpose.py
E19FC80099B1C650648C18DD62295AA2D585AE42A7591ECB043428DF7DA6C4E2
```

### Trạng thái và bàn giao F03 sau Bước 4

- Tạo hai tệp: src/matrix_add.py, tests/test_matrix_add.py.
- Cập nhật duy nhất tài liệu PROMPT_LOG.md: thêm phê duyệt, giải thích và
  bằng chứng F03. Không sửa Spec, Oracle, Master, source/test F01/F02.
- Gate 1 đủ điều kiện; source GENERATED, 80 test sơ bộ EXECUTED/PASSED.
- Không chạy lại test F01/F02 trong lượt này, không triển khai F04.
- Bước 5 / Understanding Gate: PENDING, cần sinh viên tự đọc và giải thích.
- Bước 6 / Gate 3 chính thức: PENDING sau Understanding Gate. Không đánh
  dấu REVIEWED hoặc ACCEPTED chỉ vì kiểm thử sơ bộ đạt.
- Giới hạn được phê duyệt: int64/uint64 có thể bị từ chối theo dtype chung;
  tổng nguyên vượt giới hạn báo OverflowError; số nguyên lớn ghép float/
  complex có thể mất chính xác; số chấm động có thể thành NaN/Infinity và
  phát RuntimeWarning. Các giới hạn này có test minh họa, không được che đi.
- Giới hạn kiểm chứng: chỉ chạy Python 3.12.7/NumPy 2.1.3; chưa chạy mọi
  phiên bản NumPy/Python hoặc ngữ nghĩa subclass ndarray đặc biệt.
- Sinh viên cần tự kiểm tra: shape và broadcasting; dtype chung trước
  phép cộng; Python int và kiểm tra biên; chuyển scalar, rounding, warnings;
  tính độc lập của oracle và bảo toàn cả hai input trên nhánh thành công/lỗi.

## CH1-F04 — P01 — 24/11/2026 (Asia/Bangkok)

### Nguồn và phê duyệt riêng F04

- Công cụ: Codex; không có định danh phiên bản mô hình chính xác để ghi.
- Nguồn đã đối chiếu: Master, Common Execution Contract, prompt CH1-F04;
  Spec §5.1.4, §§6–8; Oracle OP-08–OP-14, PROP-02–PROP-04 và phần F04 của
  PRES-01; đề giảng viên và các quy tắc flow trong ZIP đã đọc ở phiên này.
- Yêu cầu: chỉ matrix_multiply và pytest riêng, ba vòng lặp tổng tích;
  không sửa code/test F01–F03, đáp án Oracle hoặc tự chuyển F05.
- Gate trước đó đã dừng để phân biệt chính sách F03 với F04, đặc biệt giới
  hạn trung gian nguyên và thứ tự tích lũy. Chưa có source/test F04 khi dừng.

Người dùng phê duyệt gói A riêng F04, có điều chỉnh D05. Bảng dưới là bản
tóm tắt quyết định thực tế, không phải trích dẫn toàn văn tin nhắn:

| Mã | Hợp đồng có hiệu lực riêng F04 | Trạng thái |
| --- | --- | --- |
| F04-D01 | Hai ndarray 2D, chiều dương, dtype i/u/f/c; không chuyển đổi ngầm. Với A (m,n), B (n,p), output mới (m,p), không chung bộ nhớ. TypeError cho đối tượng/dtype; ValueError cho số chiều, chiều rỗng hoặc chiều trong không khớp. | CONFIRMED |
| F04-D02 | Dtype output theo np.result_type. Nếu hai dtype đều nguyên nhưng dtype chung floating-point, báo TypeError. Nguyên ghép float/complex được làm tròn theo dtype chung, có test minh họa. | CONFIRMED |
| F04-D03 | Tính toàn bộ tích và tổng mỗi ô bằng Python int. Cho phép trung gian vượt giới hạn dtype; chỉ kiểm tra giới hạn sau khi hoàn tất ô. Kết quả cuối vượt giới hạn báo OverflowError. Hai input giữ nguyên kể cả lỗi. | CONFIRMED |
| F04-D04 | Scalar được chuyển sang dtype chung trước tính. Accumulator là số 0 cùng dtype; k tăng dần, nhân và cộng là hai bước riêng. Không nâng độ chính xác, đổi thứ tự hoặc cộng bù. | CONFIRMED |
| F04-D05 | Nhận NaN/Infinity, lan truyền theo dtype; không bỏ qua tích 0 làm thay đổi IEEE. Chính sách cảnh báo NumPy cục bộ, phục hồi sau lời gọi. Không ép mọi underflow phải cảnh báo, không âm thầm bỏ cảnh báo hoặc sửa kết quả/đổi NaN thành ngoại lệ chưa được duyệt. | CONFIRMED WITH ADJUSTMENT |
| F04-D06 | Shape/dtype chính xác, nguyên chính xác. Float/complex so độc lập với NumPy hoặc đáp án toán học, dung sai theo dtype, chiều tích lũy, thang đo, triệt tiêu; không đòi khớp từng bit np.matmul. NaN/Infinity kiểm theo thành phần, bảo toàn cả hai input. | CONFIRMED |

Đề xuất D05 ban đầu nói underflow phát RuntimeWarning không còn là yêu cầu
bắt buộc cho mọi trường hợp. Implementation có thể yêu cầu NumPy báo warn
khi phát hiện underflow nhưng không tự phát cảnh báo để ép test đạt.

Gate 1 đã đủ điều kiện, không còn BLOCKING. Không tự áp dụng các quyết định
này cho F05 hoặc hàm khác. Quyết định ghi ở nhật ký; Spec/Oracle giữ nguyên.

### Giải thích và kế hoạch trước sinh mã F04

Với A (m,n), B (n,p), C[i,j] = sum(A[i,k]*B[k,j], k=0..n-1), C (m,p).
Nhân phức thông thường, không liên hợp. Mỗi ô là tổng tích một hàng và một
cột; output 1x1 vẫn là ndarray 2D, không phải scalar.

Giả mã đã trình bày trước sinh mã: kiểm tra hai input và chiều trong; chọn
dtype chung; cấp phát C riêng. Với mỗi i,j, khởi tạo accumulator bằng 0;
duyệt k tăng dần, nhân rồi cộng. Nhánh nguyên dùng Python int cho mọi
trung gian và kiểm tra giới hạn chỉ sau vòng k. Nhánh float/complex dùng
scalar cùng dtype trong từng bước, giữ NaN/Infinity và cảnh báo thực tế.

Bất biến vòng k: accumulator chứa tổng của các số hạng đã duyệt, theo số
học chính xác (nguyên) hoặc thứ tự làm tròn đã duyệt (float/complex). Mỗi
ô output được ghi đúng một lần sau khi hoàn tất tổng.

Chi phí: O(mnp) phép toán vô hướng, O(mp) phần tử output. Có O(1) biến vô
hướng phụ; không đồng nhất với O(1) bit cho Python int. Nếu độ rộng input
nguyên tối đa b bit, tích cần khoảng 2b bit và tổng trung gian có thể cần
O(b + log n) bit. Chi phí bit của phép toán nguyên lớn không luôn hằng số.

Kế hoạch trước sinh mã:

- OP-08: AB=[[2,1],[-4,23]], BA=[[15,20],[5,10]], riêng hai thứ tự.
- OP-09: R (2x3), S (3x2), RS=[[13,-5],[11,-10]].
- OP-10: A (2x3), B (2x2) phải báo lỗi chiều trong.
- OP-11: I2 R và R I3; OP-12: R O(3x2) và O(3x2) R, đúng shape khác nhau.
- OP-13: phân số nhị phân, đáp án [[1,6.5],[4,1]].
- OP-14: [i,1]*[i;1]=[[0]], phát hiện liên hợp nhầm và mất shape.
- PRES-01: riêng tích AB trên dữ liệu chuẩn, kiểm tra hai input.
- PROP-02: hai vế bằng [[13,11],[-5,-10]], transpose NumPy độc lập.
- PROP-03: hai cách nhóm bằng [[18],[21]], đáp án cố định độc lập.
- PROP-04: AB=[[4,-2],[10,-4]], det A=det B=-2, det AB=4; định thức
  thư viện chỉ ở test, không triển khai F12/F13.
- Biên 1x1, chiều trong 1, hàng nhân cột, ma trận không/đơn vị.
- Trung gian int8 vượt giới hạn cả tích/tổng nhưng kết quả cuối vừa kiểu;
  kết quả cuối tràn thật, gồm nhánh đã ghi một ô output trước khi lỗi.
- Dtype hỗn hợp; nguyên lớn ghép float/complex bị làm tròn; thứ tự tích lũy
  [1e16,1,-1e16] và [1e16,-1e16,1] trên float64.
- Oracle float hữu hạn quy mô vừa với bound theo gamma và tổng độ lớn tích;
  ca triệt tiêu riêng đối chiếu đáp án toán học, không áp ngưỡng tương đối máy móc.
- NaN/Infinity, 0*Infinity, tràn tích/tràn tổng float, underflow; cảnh báo
  được bắt và kiểm tra, không bị bỏ qua; underflow không ép luôn có warning.
- Input chỉ đọc, stride âm, chung đối tượng/view; nhánh lỗi ở cả hai phía.

Tại thời điểm chốt Gate, source/test F04 chưa tạo hoặc chạy. Bước 5 và kiểm
chứng chính thức Bước 6 vẫn PENDING. Master M8 cho phép test sơ bộ Bước 4.

### Sinh mã và kiểm tra trước chạy F04

Đã tạo `src/matrix_multiply.py` và `tests/test_matrix_multiply.py` trong
thư mục chương. Source chỉ có hàm sản phẩm `matrix_multiply`, có type hints
và docstring. Mỗi nhánh nguyên/chấm động đều dùng ba vòng i,j,k riêng.

Nhánh nguyên: product = int(A[i,k])*int(B[k,j]), cộng vào accumulator Python
int; kiểm tra min/max chỉ sau vòng k, không giới hạn sai các trung gian.
Nhánh còn lại: chuyển scalar sang dtype chung, accumulator bằng 0 cùng dtype,
product và cộng là hai biểu thức riêng theo k tăng dần. Không dùng sản phẩm
ma trận thư viện, không liên hợp, không bỏ qua số hạng có hệ số 0.

Chế độ over/invalid/under được yêu cầu `warn` trong context NumPy và được
phục hồi. Không có warnings.warn thủ công hoặc ép test phải thấy warning
underflow nếu NumPy không báo. Ca underflow kiểm tra giá trị; nếu có cảnh
báo thì kiểm tra đúng loại/thông điệp, không yêu cầu danh sách luôn khác rỗng.

Kiểm tra trước pytest phát hiện ba dòng test dài 84, 80, 80 ký tự; đã ngắt
dòng trước lần thực thi đầu. Tham số u của bound được tính ở float Python
trong mã kiểm chứng, không thay độ chính xác của implementation. Không có
test số học thất bại được dựng lên; không sửa source/test sau lần chạy đạt.

### Lệnh và kết quả thực thi F04

Thư mục làm việc: `C:\Users\ADMIN\Toán cho ML`.
Môi trường: Windows, Python 3.12.7, NumPy 2.1.3, pytest 9.2.0, pluggy 1.7.0.
Tái sử dụng pytest đã có trong thư mục tạm F02; không cài thêm gói.

Lệnh thực tế:

```powershell
$env:PYTHONPATH = 'C:\Users\ADMIN\AppData\Local\Temp\codex-ch1-f02-7dbe8fb02acc4107a9d417920e4fe67b'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
python -B -m pytest -p no:cacheprovider chapters/ch1_linear_algebra/tests/test_matrix_multiply.py -v
```

Đầu ra quan sát: `collected 97 items`, mọi trường hợp đều PASSED,
`97 passed in 1.57s`. Exit code 0. Có 26 hàm test được tham số hóa thành
97 trường hợp; không có test failed/skipped. Không gặp lỗi môi trường
trong lần chạy này. Không chạy lại test F01–F03.

| Nhóm đã thực thi | Số trường hợp pytest |
| --- | ---: |
| Oracle cố định và các biên cơ bản | 12 |
| Dtype chung trên dữ liệu biểu diễn chính xác | 9 |
| So NumPy bằng bound theo dtype/chiều/thang đo | 5 |
| Trung gian nguyên ngoài giới hạn nhưng kết quả cuối hợp lệ | 3 |
| Tràn kết quả nguyên cuối, gồm lỗi sau một ô đã tính | 6 |
| Biên lưu trữ nguyên còn hợp lệ | 3 |
| Từ chối cặp nguyên có dtype chung floating-point | 4 |
| Chuyển nguyên lớn sang float/complex bị làm tròn | 2 |
| Thứ tự cộng dồn float64 và triệt tiêu | 2 |
| Float32 giữ phép nhân/cộng riêng | 1 |
| NaN/Infinity thực đầu vào | 1 |
| Không bỏ qua 0*Infinity | 1 |
| Thành phần phức không hữu hạn | 2 |
| Tràn tích float và cảnh báo | 3 |
| Tràn tổng float và cảnh báo | 1 |
| Tràn chấm động rồi triệt tiêu tạo NaN | 1 |
| Underflow, không bắt buộc warning | 1 |
| Phục hồi chế độ cảnh báo NumPy | 1 |
| PROP-02, PROP-03, PROP-04 | 3 |
| OP-10 và lỗi chiều trong bổ sung | 3 |
| Lỗi giao diện ở từng phía A/B | 30 |
| Cùng đối tượng, view chồng lấn, input chỉ đọc | 3 |
| Tổng | 97 |

### Oracle, dung sai và ý nghĩa kết quả F04

- OP-08 chạy AB và BA riêng, mỗi lời gọi có ảnh chụp hai input.
- OP-09, OP-10 dùng nguyên dữ liệu chính thức; OP-11 và OP-12 chạy cả hai
  phía, giữ đúng shape của từng kết quả; OP-13 dùng các phân số nhị phân.
- OP-14 trả đúng [[0j]], shape 1x1, không liên hợp. PRES-01 chỉ ghi phần
  F04 trên input A,B chuẩn, không tự đánh dấu các phép khác của ID hoàn tất.
- PROP-02 dùng transpose NumPy và đáp án cố định; PROP-03 hai cách nhóm đều
  phải khớp cột [[18],[21]], không lấy một vế làm đáp án cho vế kia.
- PROP-04 kiểm ma trận AB cố định và ba giá trị det -2,-2,4 độc lập bằng
  np.linalg.det ở test. atol=1e-12, rtol=0 cho ca 2x2 nhỏ này; không triển
  khai hoặc nghiệm thu hàm định thức nào.
- Các ca dtype dùng số nhỏ biểu diễn chính xác nên so chính xác. Năm ca
  float/complex hữu hạn dùng RNG seed 404, n=4, độ lớn thành phần từ 0.25
  tới 1 trước đổi dtype. Với u=eps/2, gamma_q=q*u/(1-q*u), q=2n cho thực
  hoặc 8n cho phức, scale=abs(A)@abs(B), kiểm error <= 4*gamma_q*scale.
  Factor bốn dành dư cho hai thuật toán làm tròn và tính scale. Bound chỉ
  dùng cho dữ liệu ngắn/quy mô vừa đã chọn, không có overflow/underflow;
  không được dùng như bảo đảm chung cho mọi input hoặc backend BLAS.
- Với [1e16,1,-1e16]*ones trên float64, kết quả đúng thứ tự đã duyệt là 0,
  trong khi đáp án số thực là 1. Test vừa kiểm kết quả máy 0 vừa kiểm bound
  tuyệt đối gamma_6*(2*10^16+1). Đổi thứ tự input thành [1e16,-1e16,1]
  cho 1. Không xem mất chữ số do triệt tiêu là lỗi thực hiện sai hợp đồng.
- Ca float32 với accumulator -1 và tích (1+2^-13)*(1-2^-13) cho 0 khi nhân
  và cộng tách riêng. Không ép khớp phép tính fused hoặc accumulator rộng hơn.
- 9 trường hợp có xác nhận RuntimeWarning bắt buộc dự kiến (0*Infinity,
  phức không hữu hạn, overflow/invalid và phục hồi cấu hình). Underflow là
  trường hợp riêng không ép phải có warning. Không bỏ qua cảnh báo bằng
  ignore; test bắt và xác nhận cảnh báo, không sửa kết quả để đạt.
- Kiểm tra float/complex riêng phần thực/ảo, vị trí NaN và dấu Infinity.
  Cả hai input được kiểm tra trong finally ngay cả khi có ngoại lệ.
- 97 trường hợp pytest không phải 97 Oracle ID; không suy ra đã nghiệm thu
  F01/F02/F03, các hàm định thức hoặc toàn bộ nhóm PRES/IN.

### Kiểm tra tĩnh và tính toàn vẹn F04

Đã chạy script AST qua stdin bằng `python -B -X utf8 -`, exit code 0:

- Cả source và test parse được với feature_version=(3,10); không dòng
  Python nào vượt 79 ký tự. Đây không phải thực thi runtime Python 3.10.
- Source có đúng một hàm matrix_multiply, không có @, dot, matmul, einsum,
  tensordot, vdot, inner, outer, sum/cumsum, conjugation hoặc vectorize.
- Hai nhánh có vòng lặp range(rows), range(columns), range(inner_size).
- Hai biểu thức nhân là int(A[i,k])*int(B[k,j]) và left*right; đã đọc dữ
  liệu scalar của left/right, vị trí khởi tạo accumulator và kiểm tra biên.
- Không tạo __pycache__ hoặc .pytest_cache trong thư mục chương.

SHA-256 source/test sau lần chạy đạt:

```text
src/matrix_multiply.py
32ACA2416BA500C5FC5F4817322170C927912C6C14D83CA5E876D49003C9864F
tests/test_matrix_multiply.py
3A1C71429B56365A25DE932411D5DA118689213BCFE52DF9A6E6A50EAD02D16F
```

Đã so hash trước/sau của 9 tệp bảo vệ: Spec, Oracle, PROMPTS và toàn bộ
source/test F01–F03; tất cả giữ nguyên. Bản test F01 có sẵn lúc bắt đầu
lượt F04 có hash 5B07F8020AE533F8609500F90CEBB1F6241612C071373E27DD1989253821F59F;
không suy ra nó giống bản ngày trước hoặc tự sửa nội dung đã thay đổi từ trước.

### Bàn giao F04 sau Bước 4

- Tạo hai tệp: src/matrix_multiply.py, tests/test_matrix_multiply.py.
- Cập nhật PROMPT_LOG.md bằng phê duyệt và bằng chứng thực tế F04.
- Source GENERATED; 97 trường hợp sơ bộ EXECUTED/PASSED. Gate 1 đủ điều kiện.
- Student Understanding Gate / Bước 5: PENDING; kiểm chứng chính thức Bước 6:
  PENDING sau Gate 2. Không đánh dấu REVIEWED hoặc ACCEPTED.
- Không sửa source/test F01–F03, Spec, Oracle hoặc Master; không triển khai F05.
- Giới hạn: mất chính xác khi chuyển nguyên lớn, làm tròn/triệt tiêu theo
  thứ tự tích lũy, giá trị IEEE không hữu hạn và overflow cuối của kiểu nguyên
  là hành vi đã ghi rõ. Chưa chạy runtime Python 3.10 hoặc mọi phiên bản NumPy.
- Sinh viên tự xem xét shape/chỉ số, cộng phức không liên hợp, dtype và thứ
  tự k, thời điểm kiểm tra biên nguyên, chính sách warnings và tính độc lập
  của oracle. Đây là hướng dẫn bàn giao, không thay phần tự giải thích Bước 5.

## CH1-F05 — P01 — 24/11/2026 (Asia/Bangkok)

### Nguồn và quyết định riêng F05

- Công cụ: Codex; phiên bản mô hình chính xác không được cung cấp cho log.
- Nguồn: Master, Common Execution Contract, prompt CH1-F05; Spec §5.1.5,
  §§6–8; OP-15–OP-20, IN-05 và phần F05 của PRES-01; quy trình ZIP và đề
  giảng viên đã đọc trong phiên này.
- Phạm vi: chỉ matrix_power và pytest riêng, tái sử dụng trực tiếp F04;
  không sửa code/test F01–F04, đáp án Oracle hoặc triển khai F06/nghịch đảo.
- Gate trước đó đã dừng để xin duyệt miền số mũ, thuật toán, dtype và các
  nhánh 0/1. Chưa tạo hoặc chạy source/test F05 khi dừng.

Người dùng phê duyệt gói A riêng F05 và làm rõ D03/D05. Bảng sau là bản
tóm tắt trung thực quyết định đã được phê duyệt, không phải toàn văn tin nhắn:

| Mã | Quyết định có hiệu lực riêng F05 | Trạng thái |
| --- | --- | --- |
| F05-D01 | Nhận ndarray vuông, 2D, chiều dương, dtype i/u/f/c; không chuyển đổi list/tuple. Output mới, không chung bộ nhớ với A. TypeError cho đối tượng/dtype, ValueError cho số chiều/kích thước/hình dạng không hợp lệ. | CONFIRMED |
| F05-D02 | Nhận Python int và scalar np.integer signed/unsigned; loại bool, np.bool_, mọi float kể cả 1.0, chuỗi, ndarray scalar 0D bằng TypeError. Chỉ k>=0; k<0 báo ValueError, không gọi/phát triển nghịch đảo. | CONFIRMED |
| F05-D03 | k=0 cấp phát ma trận và gán đường chéo để tạo đơn vị, kể cả A không/suy biến/có NaN/Infinity. k=1 trả bản sao độc lập, không tính I*A. Cả hai nhánh theo dtype D05. | CONFIRMED WITH CLARIFICATION |
| F05-D04 | k>=2 bắt đầu R bằng bản sao A, gọi R=matrix_multiply(R,A) đúng k-1 lần. Không bình phương nhanh hoặc thay đổi cách nhóm/thứ tự nhân. | CONFIRMED |
| F05-D05 | Dtype mọi nhánh D=np.result_type(A.dtype,A.dtype), chấp nhận native byte order. Các lần nhân theo F04, không tự tăng chính xác/đổi kiểu. Có thể báo OverflowError ở lũy thừa trung gian dù lũy thừa cuối toán học vừa kiểu; phải công bố và có test minh họa. | CONFIRMED WITH CLARIFICATION |
| F05-D06 | Shape/dtype chính xác; nguyên và ca biểu diễn chính xác đối chiếu chính xác. Float/complex dùng oracle độc lập, dung sai theo dtype/số lần nhân/thang đo/triệt tiêu, không ép khớp từng bit np.linalg.matrix_power. Kiểm tra bảo toàn, ownership và nhánh ngoại lệ. | CONFIRMED |

Gate 1 đủ điều kiện; không còn BLOCKING hoặc quyết định mới cần duyệt.
Không mở rộng các quyết định này thành hợp đồng F06 trở đi. Spec và Oracle
giữ nguyên; nhật ký là hồ sơ phê duyệt riêng. F04 có 97 test sơ bộ đạt ở lượt
trước; việc dùng làm phụ thuộc đã được người dùng yêu cầu, không đồng nghĩa
đánh dấu F04 REVIEWED/ACCEPTED hoặc sinh viên hoàn thành Understanding Gate.

### Giải thích và kế hoạch trước sinh mã F05

Với A cấp dxd, A^1=A, A^(r+1)=A^r A. k=0 dùng I_d theo quy ước đã duyệt.
Giả mã: kiểm tra A và k; chuyển số mũ hợp lệ sang Python int; chọn D;
k=0 cấp phát ma trận 0 theo D rồi gán đường chéo 1; các k còn lại tạo bản
sao A theo D. Lặp k-1 lần R=matrix_multiply(R,A), rồi trả R.

Bất biến: R là lũy thừa tương ứng sau số lần nhân đã thực hiện, theo đúng
thuật toán/số học đã chốt. Không dùng I*A cho k=1; không cần nghịch đảo.
Các input của từng lời gọi F04 được bảo toàn; F05 chỉ thay tham chiếu R.

Chi phí theo số lần nhân: k>=2 có k-1 lần nhân dxd, O((k-1)d^3) phép toán
vô hướng; k=0/1 mất O(d^2) để tạo output. Output O(d^2), dữ liệu làm việc
ngoài output O(d^2) tại các lần nhân. Thêm chi phí bit của Python int trong
F04; không coi phép toán nguyên lớn luôn có thời gian/bộ nhớ bit hằng số.

Kế hoạch trước sinh mã:

- OP-15: J^1=J; OP-16: J^3=[[1,6],[0,1]]; PRES-01 riêng F05 trên hai
  lời gọi J^1 và J^3, giữ input/output riêng.
- OP-17: k=0 trả I2; OP-18 và OP-20: k âm ngoài miền, ValueError cho cả
  ma trận khả nghịch và suy biến, không coi đây là kiểm thử nghịch đảo.
- OP-19: ma trận chữ nhật bị từ chối; IN-05: 1.0 và 1.5 bị TypeError.
- Biên k=0/1, ma trận không/suy biến/nonfinite, output độc lập; số nguyên
  Python/NumPy signed/unsigned; bool/float/chuỗi/ndarray scalar không hợp lệ.
- Đơn vị, đường chéo, lũy thừa nhỏ thực/phức; dtype native/non-native ở cả
  k=0/1/3; không tạo output endian khác với D đã chọn.
- Spy có gọi F04 thật để xác nhận k-1 lần R*A, đồng thời chụp và kiểm tra
  các trung gian. Hai nhánh 0/1 không gọi F04.
- Tràn kết quả nguyên; trung gian scalar của F04 vượt kiểu nhưng A^2 vừa
  kiểu; lũy thừa trung gian A^2 vượt int8 dù A^3=0 phải báo OverflowError.
- Float/complex so oracle toán học dạng đóng và NumPy độc lập; tách làm
  tròn kiểu máy khỏi giá trị lý tưởng và dùng bound phù hợp từng ca.
- NaN/Infinity và cảnh báo được truyền từ F04, không tự sửa hoặc bỏ qua;
  underflow không ép phải có warning; bảo toàn cả khi ngoại lệ/cảnh báo.

Trạng thái tại lúc chốt Gate: source/test F05 chưa tạo hoặc chạy. Bước 5 và
kiểm chứng chính thức Bước 6 PENDING. Test tiếp theo là sơ bộ Bước 4 theo M8.

### Sinh mã và kiểm tra trước thực thi F05

Đã tạo `src/matrix_power.py` và `tests/test_matrix_power.py` trong thư mục
chương. Source chỉ có hàm sản phẩm matrix_power, import trực tiếp F04 bằng
`from .matrix_multiply import matrix_multiply`. Không dùng sản phẩm, lũy
thừa hoặc nghịch đảo ma trận thư viện trong implementation.

k=0 tạo np.zeros theo D rồi gán đường chéo 1. Các k còn lại dùng
`A.astype(D, copy=True)` để bảo đảm dtype và ownership; vòng lặp
`range(exponent - 1)` gọi `matrix_multiply(result, A)` trực tiếp. Do đó k=1
không có phép nhân; không gọi I*A, không tính thêm lũy thừa không cần thiết.

Kiểm tra định dạng trước pytest phát hiện ba dòng test dài 80,80,81 ký tự;
đã ngắt dòng trước lần chạy đầu. Không có test số học thất bại được dựng
lên. Không sửa source/test F05 sau lần chạy đạt dưới đây.

### Lệnh và kết quả kiểm thử sơ bộ F05

Thư mục làm việc: `C:\Users\ADMIN\Toán cho ML`.
Môi trường: Windows, Python 3.12.7, NumPy 2.1.3, pytest 9.2.0, pluggy 1.7.0.
Tái sử dụng thư mục pytest tạm đã có; không cài thêm gói ở lượt này.

Lệnh thực tế:

```powershell
$env:PYTHONPATH = 'C:\Users\ADMIN\AppData\Local\Temp\codex-ch1-f02-7dbe8fb02acc4107a9d417920e4fe67b'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
python -B -m pytest -p no:cacheprovider chapters/ch1_linear_algebra/tests/test_matrix_power.py -v
```

Đầu ra quan sát: `collected 115 items`, mọi trường hợp đều PASSED;
`115 passed in 1.29s`. Exit code 0. Có 18 hàm test, tham số hóa thành 115
trường hợp pytest. Không có failed/skipped hoặc lỗi môi trường trong lần
chạy này. Không chạy lại các bộ test F01–F04; test F05 có gọi F04 thật như
phụ thuộc đã được yêu cầu.

| Nhóm đã thực thi | Số trường hợp pytest |
| --- | ---: |
| Oracle cố định và biên toán học | 9 |
| Nhánh 0/1 không gọi F04, gồm zero/singular/nonfinite | 8 |
| Dtype mọi nhánh 0/1/3, gồm non-native byte order | 30 |
| Python/NumPy scalar integer hợp lệ | 8 |
| Số mũ bool/float/chuỗi/array/khác bị từ chối | 17 |
| Số mũ âm ngoài miền, gồm OP-18/OP-20 | 3 |
| Spy dùng F04 thật, đúng thứ tự/số lần và giữ trung gian | 1 |
| Tràn kết quả nguyên của lũy thừa | 3 |
| A^2 tràn int8 dù A^3 toán học bằng 0 | 1 |
| Trung gian scalar F04 lớn nhưng ma trận lũy thừa vừa kiểu | 2 |
| Float/complex: oracle dạng đóng và NumPy với bound riêng | 5 |
| Ca triệt tiêu lớn được chọn | 2 |
| NaN/Infinity ở lũy thừa dương | 2 |
| Cảnh báo invalid từ F04, không bỏ tích 0 | 1 |
| Cảnh báo overflow và phục hồi cấu hình NumPy | 1 |
| Underflow, không bắt buộc warning | 1 |
| Ma trận đầu vào không hợp lệ | 18 |
| Input chỉ đọc/view/Fortran và backing array | 3 |
| Tổng | 115 |

### Oracle và ý nghĩa chính sách số học F05

- OP-15 và OP-16 dùng J và đáp án chuẩn; đồng thời kiểm riêng hai lời gọi
  J^1, J^3 của phần F05 trong PRES-01. OP-17 dùng nhánh k=0 trả I2 đã duyệt.
- OP-18 và OP-20 dùng đúng dữ liệu với k=-1 nhưng kỳ vọng ValueError vì
  số mũ ngoài miền, không phải vì xác định khả nghịch. Không tuyên bố có
  nghịch đảo được tính hoặc kiểm chứng.
- OP-19 dùng đúng ma trận R chữ nhật với k=2 và ValueError. IN-05 dùng
  1.0 và 1.5, đều TypeError theo miền kiểu đã duyệt.
- Spy cho A=J int16, k=5 quan sát đúng 4 lần gọi F04 thật, mỗi right là A
  gốc. Có ảnh chụp các left/right còn giữ tham chiếu sau toàn bộ quá trình;
  tất cả giữ nguyên. Kết quả vẫn đối chiếu đáp án cố định [[1,10],[0,1]],
  không dùng chính spy hoặc F04 để tạo đáp án mong đợi.
- A int8=[[0,100,0],[0,0,2],[0,0,0]] có A^2 chứa 200, A^3=0. Oracle độc
  lập dùng np.linalg.matrix_power trên int64 kiểm lại số 0, còn F05 phải
  OverflowError do A^2 không lưu được. Dtype rộng chỉ nằm ở oracle test.
- Với A int8=[[100,100],[-100,-100]], tích scalar +/-10000 được Python int
  trong F04 triệt tiêu; A^2 và A^3 đều trả ma trận không (mọi phần tử bằng 0),
  có giá trị hoàn toàn nằm trong dtype.
- Năm ca float/complex dùng họ shear [[1,t],[0,1]], t=0.1 hoặc 0.1+0.2j,
  k=7, công thức đóng A^k=[[1,k*t],[0,1]]. Fraction lấy chính xác các thành
  phần t đã lưu trong input rồi nhân k, tách giá trị máy khỏi số thập phân
  lý tưởng. Không dùng thuật toán nhân lặp để tạo oracle dạng đóng.
- Với họ shear này, phép nhân với 0/1 là chính xác; mỗi bước có một phép
  cộng r+t không tầm thường theo từng thành phần. Bound là
  (gamma_(k-1)+u_ref)*abs(reference), gamma_s=s*u/(1-s*u), u=eps(dtype)/2,
  u_ref=eps(float64)/2. u_ref dành cho đổi Fraction thành tham chiếu float64.
  So NumPy grouping độc lập dùng hai lần bound đó. Chỉ áp dụng cho họ dữ
  liệu này ở quy mô đã chọn, không coi là ngưỡng chung cho mọi A^k.
- Ca triệt tiêu lớn dùng A=[[1e16,1e16],[-1e16,-1e16]], A^2=0. Các tích
  đối nhau được làm tròn giống nhau nên ca được chọn cho 0 chính xác; không
  suy ra mọi ma trận gần nilpotent đều cho 0 chính xác trong chấm động.
- Hai ca có pytest.warns xác nhận invalid/overflow từ F04; underflow chỉ
  xác nhận warning nếu NumPy thực sự phát, không tự ép hoặc bỏ qua cảnh báo.
- Mọi lời gọi kiểm input trong finally, kể cả nhánh ngoại lệ; mọi output
  hợp lệ kiểm ndarray, shape, D và không chia sẻ bộ nhớ với A. Số mũ ndarray
  không hợp lệ cũng được kiểm tra không đổi dữ liệu.
- 115 trường hợp pytest không phải 115 Oracle ID. Không đánh dấu toàn bộ
  PRES-01 hoàn tất hoặc thay đổi đáp án/trạng thái gốc trong Oracle.

### Kiểm tra tĩnh và thay đổi đồng thời quan sát được

Đã chạy script AST qua stdin bằng `python -B -X utf8 -`:

- Source và test parse được với feature_version=(3,10), không dòng Python
  nào vượt 79 ký tự. Chưa chạy runtime Python 3.10.
- Source có đúng một hàm matrix_power; không có @, toán tử power trong
  thân hàm, dot/matmul/einsum/matrix_power thư viện, inverse, eye/identity
  hoặc vectorize. np.zeros chỉ cấp phát cho nhánh đơn vị.
- Import F04 trực tiếp và đúng một vòng gọi F04 trên range(exponent - 1).
- Phần AST đạt, nhưng script so hash ban đầu dừng khi phát hiện hash F03
  khác snapshot. Đây là phát hiện tính toàn vẹn, không phải pytest F05 thất bại.
- Đã kiểm tra lại đầy đủ: 9/11 tệp bảo vệ không đổi, gồm Spec/Oracle/Master,
  nguồn F01/F04 và toàn bộ test F01–F04. Hai source F02/F03 đổi hash trong
  lúc làm F05; nội dung hiện có thêm chú thích tiếng Việt. Không có thao tác
  ghi nào của tác vụ F05 vào hai tệp này; đã giữ nguyên thay đổi đang có.
- F05 chỉ import F04, không import F02/F03. Hash source và test F04 vẫn như
  lúc bắt đầu, nên thay đổi quan sát ở F02/F03 không ảnh hưởng lần test F05.
- Không tạo __pycache__ hoặc .pytest_cache trong thư mục chương.

SHA-256 source/test F05 sau lần chạy đạt:

```text
src/matrix_power.py
CDE663CF44B6E98D8F688E1F10645A1922659DC8ED9E9BC6BD303C37881C94C5
tests/test_matrix_power.py
AB4B96F3BA916A3D4E90CE1D233A712D365EFF94DDED37B17492372828251BB5
```

Các hash thay đổi đồng thời đã quan sát, không bị ghi đè:

```text
src/matrix_add.py
before: 3E337DD5ED26825EEFCB91BED48F79D806E57AF71DD8853C36A94D0558EC1C79
after:  32FA8585DD7023DCD8CFC3CC68095FDEA12D44CCAD88CAF51515793DEFF54C2A
src/matrix_conjugate_transpose.py
before: AB826849103EE75BE855FD7B5AE09EE563A23DB818C691AB57D33F2F257A30B5
after:  3DA9B37C2ED4148F5518433EBC8AB8EFF750642AFAEA4B47C1C8AD4CC8B83A30
```

### Bàn giao F05 sau Bước 4

- Tạo hai tệp: src/matrix_power.py và tests/test_matrix_power.py.
- Cập nhật duy nhất tài liệu PROMPT_LOG.md bằng hợp đồng và bằng chứng F05.
- Không thực hiện chỉnh sửa source/test F01–F04, Spec, Master hoặc Oracle;
  các thay đổi đồng thời nêu trên được giữ nguyên. Không triển khai F06/nghịch đảo.
- Gate 1 đủ điều kiện, source GENERATED, 115 trường hợp sơ bộ EXECUTED/PASSED.
- Bước 5 / Understanding Gate: PENDING; kiểm chứng chính thức Bước 6: PENDING
  sau Gate 2. Không đánh dấu REVIEWED hoặc ACCEPTED cho F05 hoặc F04.
- Giới hạn: chỉ k>=0; nhân lặp k-1 lần; có thể tràn ở ma trận lũy thừa trung
  gian dù kết quả cuối toán học vừa kiểu; float/complex chịu làm tròn/triệt
  tiêu và IEEE từ F04. Dtype có thể dùng native byte order. Chưa chạy mọi
  phiên bản Python/NumPy, số mũ rất lớn hoặc mọi subclass ndarray đặc biệt.
- Sinh viên tự xem xét: kiểm tra kiểu k và boolean; nhánh 0/1 với dữ liệu
  không hữu hạn; D mọi nhánh; số lần/thứ tự gọi F04; biên lưu trữ ở mỗi lũy
  thừa trung gian; input/ownership và sự độc lập của oracle/dung sai.

## CH1-F06 — P01 — 24/11/2026 (Asia/Bangkok)

### Nguồn và phê duyệt riêng F06

- Công cụ: Codex; không có định danh phiên bản mô hình chính xác để ghi.
- Nguồn: Master, Common Execution Contract, CH1-F06; Spec §5.2.1, §§6–8;
  Oracle REC-01–REC-04, REC-07, phần F06 của REC-15/PRES-02; đề giảng viên
  và bốn tài liệu quy trình ZIP đã đọc trong phiên.
- Phạm vi: chỉ nhận dạng is_row_echelon và pytest riêng; không khử hàng,
  tính hạng, sửa code/test F01–F05, Oracle hoặc tự triển khai F07.
- Gate trước đó đã dừng ở giao diện, quy tắc bằng 0, nonfinite và kiểu trả
  về. Khi dừng chưa tạo hoặc chạy source/test F06.

Người dùng phê duyệt toàn bộ gói A riêng F06, không điều chỉnh. Bảng dưới
là tóm tắt trung thực quyết định được duyệt, không phải toàn văn tin nhắn:

| Mã | Hợp đồng riêng F06 | Trạng thái |
| --- | --- | --- |
| F06-D01 | Nhận ndarray 2D, chiều dương, dtype i/u/f/c; không chuyển list/tuple hoặc ép dtype. TypeError cho đối tượng/dtype không hỗ trợ, ValueError cho số chiều hoặc kích thước rỗng. | CONFIRMED |
| F06-D02 | So chính xác với 0, không dung sai. Phức bằng 0 khi hai thành phần bằng 0; +/-0 là 0; số rất nhỏ khác 0 vẫn khác 0. Dùng cùng quy tắc cho hàng không, pivot và dưới pivot. | CONFIRMED |
| F06-D03 | NaN/Infinity ở bất kỳ vị trí nào báo ValueError. Kiểm tra hữu hạn toàn bộ dữ liệu trước kết luận nhận dạng, không kế thừa chính sách IEEE của F01–F05. | CONFIRMED |
| F06-D04 | Trả Python bool. Input hợp lệ không bậc thang trả False; input ngoài hợp đồng báo ngoại lệ. | CONFIRMED |

Gate 1 đủ điều kiện; không còn BLOCKING hoặc quyết định mới cần duyệt.
Không áp dụng các phê duyệt này tự động cho F07 trở đi. Spec/Oracle giữ
nguyên; hồ sơ quyết định nằm trong nhật ký này. F06 không phụ thuộc F01–F05.

### Giải thích và kế hoạch trước sinh mã F06

Ma trận m hàng, n cột ở dạng bậc thang khi hàng không nằm dưới tất cả hàng
khác 0, cột chứa phần tử khác 0 đầu tiên tăng nghiêm ngặt theo các hàng
khác 0. Pivot không cần bằng 1, được bỏ cột và có phần tử phía trên pivot.
Ma trận vuông/chữ nhật đều thuộc miền; ma trận toàn 0 với chiều dương đạt.

Giả mã đã trình bày trước sinh mã:

1. Kiểm tra ndarray, 2D, dtype và kích thước dương.
2. Quét từng scalar bằng np.isfinite; phát hiện nonfinite báo ValueError.
   Chỉ sau khi kiểm tra hữu hạn mới trả bất kỳ kết luận True/False nào.
3. Duyệt hàng; tìm cột khác 0 đầu tiên bằng so sánh chính xác.
4. Hàng không ghi nhận cờ. Hàng khác 0 sau cờ, hoặc pivot không tiến sang
   phải so với pivot trước, trả False.
5. Kiểm tra trực tiếp mọi phần tử dưới pivot bằng 0. Cập nhật pivot trước.
6. Hết hàng trả True. Không thay đổi phần tử, shape, dtype hoặc flags input.

Bất biến: các hàng đã qua đều thỏa thứ tự pivot và hàng không; cột pivot
đã được kiểm trực tiếp phía dưới. Hàng không hoàn toàn không buộc tồn tại
pivot. Hàm nhận dạng, không biến đổi về REF/RREF hoặc kiểm tra hạng.

Chi phí: O(mn) thời gian, O(1) bộ nhớ phụ. Có nhiều nhất min(m,n) pivot,
nên lượt kiểm phía dưới có nhiều nhất m*min(m,n)<=mn lần; thêm quét hữu hạn
và tìm pivot vẫn O(mn). Không cần bản sao làm việc vì chỉ đọc input.

Kế hoạch test trước sinh mã:

- REC-01 True, REC-02 False, REC-03 False, REC-04 True; REC-07 chỉ nhánh
  bậc thang False, REC-15 chỉ nhánh bậc thang chữ nhật True.
- PRES-02 chỉ F06 trên C=[[2,1],[1,3]], False và input nguyên trạng.
- Vuông/cao/rộng, pivot lùi trái, trùng cột, nonzero bên dưới pivot; pivot
  khác 1 và cột nhảy; hàng không ở đầu/giữa/cuối; 1x1/hàng/cột/toàn 0.
- Phức thuần ảo, pivot phức hợp lệ/không hợp lệ; dtype i/u/f/c và byte order.
- +/-0 và complex zero, số nhỏ/subnormal khác 0 ở pivot hoặc dưới pivot,
  giá trị uint64 lớn và complex hữu hạn có độ lớn có thể làm abs tràn.
- NaN/+Infinity/-Infinity ở nhiều vị trí, kể cả sau pivot đầu hoặc sau
  lỗi bậc thang vốn có; luôn phải ValueError trước kết luận bool.
- Đối tượng/dtype/số chiều/chiều rỗng không hợp lệ; input chỉ đọc, view và
  backing array; Python bool cho mọi kết luận; bảo toàn trên mọi nhánh.
- Tính chất đổi thang hàng bằng hệ số khác 0 được chọn nhỏ/hữu hạn, với
  đáp án True/False cố định, không lấy chính F06 làm oracle.

Tại lúc chốt Gate: source/test F06 chưa tạo hoặc chạy. Test tiếp theo là sơ
bộ Bước 4 theo M8; Bước 5 và kiểm chứng chính thức Bước 6 vẫn PENDING.

### Sinh mã và kiểm tra trước thực thi F06

Đã tạo src/is_row_echelon.py và tests/test_is_row_echelon.py trong thư mục
chương. Source chỉ có hàm is_row_echelon, type hints và docstring đầy đủ.

Quét hữu hạn dùng np.isfinite trên từng scalar, trước khi trả kết luận bool.
Sau đó tìm pivot bằng !=0, dùng cờ zero_row_seen và cột previous_pivot;
kiểm trực tiếp các phần tử dưới mỗi pivot. Trả literal True/False, không
trả np.bool_. Không ép dtype, không tính magnitude, không dùng dung sai,
khử hàng hoặc tính hạng. Không cần sao chép input vì không có phép ghi vào A.

Kiểm tra định dạng trước pytest phát hiện một dòng test dài 80 ký tự; đã
ngắt dòng trước lần chạy đầu. Không sửa source/test sau lần pytest đạt.
Không tạo lịch sử test số học thất bại hoặc nghiệm thu sinh viên giả.

### Lệnh và kết quả thực thi F06

Thư mục làm việc: C:\Users\ADMIN\Toán cho ML.
Môi trường: Windows, Python 3.12.7, NumPy 2.1.3, pytest 9.2.0, pluggy 1.7.0.
Tái sử dụng thư mục pytest tạm, không cài thêm gói ở lượt này.

Lệnh thực tế:

```powershell
$env:PYTHONPATH = 'C:\Users\ADMIN\AppData\Local\Temp\codex-ch1-f02-7dbe8fb02acc4107a9d417920e4fe67b'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
python -B -m pytest -p no:cacheprovider chapters/ch1_linear_algebra/tests/test_is_row_echelon.py -v
```

Đầu ra quan sát: collected 88 items, mọi trường hợp PASSED,
`88 passed in 0.33s`. Exit code 0. Không failed/skipped hoặc lỗi môi trường
trong lần chạy. Có 10 hàm test, tham số hóa thành 88 trường hợp pytest.
Chỉ chạy bộ F06, không chạy lại các bộ kiểm thử trước đó.

| Nhóm đã chạy | Số trường hợp pytest |
| --- | ---: |
| Oracle cố định và ma trận biên/đúng/sai bổ sung | 22 |
| Dtype hợp lệ, gồm extended và non-native byte order | 14 |
| Subnormal khác 0 ở pivot/hàng không/phía dưới pivot | 5 |
| Signed real/complex zero | 1 |
| Unsigned integer lớn | 1 |
| Complex hữu hạn lớn, không cần magnitude | 1 |
| NaN/Infinity ở nhiều vị trí trước kết luận nhận dạng | 21 |
| Đổi thang hàng khác 0 với đáp án đã biết | 3 |
| Đối tượng/dtype/số chiều/chiều rỗng sai | 17 |
| Input chỉ đọc/view/Fortran và backing array | 3 |
| Tổng | 88 |

### Truy vết Oracle và giới hạn bằng chứng F06

- REC-01 đúng dữ liệu, True: pivot không đơn vị ở cột 1 và 3 (chỉ số toán
  học). Không bắt cột liên tiếp hoặc phần tử trên pivot bằng 0.
- REC-02 False do hàng không đứng trước hàng khác 0; REC-03 False do cùng
  cột dẫn đầu; REC-04 True cho ma trận không 2x3.
- REC-07 chỉ nhánh bậc thang False; không nhận là đã kiểm hàm đường chéo
  hoặc tam giác. REC-15 chỉ nhánh bậc thang True cho dữ liệu chữ nhật chuẩn;
  không đóng các quyết định về dạng vuông của F07 trở đi.
- PRES-02 chỉ F06 trên C=[[2,1],[1,3]], False. Dữ liệu trước/sau đối chiếu
  riêng, không tự nhận đã hoàn tất sáu hàm nhận dạng của ID.
- Ma trận bổ sung có đáp án cố định từ vị trí dẫn đầu và hàng không: vuông,
  cao/rộng, hàng/cột/1x1, pivot lùi trái/trùng cột, nonzero dưới pivot,
  pure-imaginary pivot, hàng không cuối/đầu/giữa. Có cả Python True/False.
- Các ca subnormal tạo hai phân loại khác nhau nếu dùng sai ngưỡng: pivot
  rất nhỏ ở đầu hàng hợp lệ vẫn là pivot; tiny dưới pivot phải làm False;
  tiny sau hàng không vẫn là hàng khác 0. Cả thực và thuần ảo đều được xét.
- Signed zeros vẫn là 0; byte input, gồm dấu zero và payload NaN hiện có,
  được giữ nguyên. NaN/Infinity luôn ValueError theo hợp đồng riêng F06.
- 21 ca nonfinite gồm các giá trị ở sau pivot đầu, sau hàng không và sau
  một lỗi bậc thang vốn có. Tất cả đều ValueError, không trả False sớm để
  che dữ liệu ngoài miền. Số phức kiểm được cả thành phần thực và ảo.
- Ca complex(max_float64,max_float64) có hai thành phần hữu hạn dù abs có
  thể tràn. Hàm vẫn trả True trong errstate raise vì không tính magnitude.
- Dtype hợp lệ được kiểm cả True lẫn False, giữ shape/dtype/strides/flags
  và byte input. Mỗi test có thể gồm nhiều lời gọi; không đồng nhất số lời
  gọi với số trường hợp pytest hoặc số Oracle ID.
- Tính chất đổi thang dùng các hệ số nhỏ/hữu hạn/khác 0, không gây tràn hoặc
  làm tròn về 0. Expected True/False được xác định trước từ dữ liệu gốc,
  không lấy output F06 làm đáp án của lời gọi khác.
- Không sử dụng np.linalg.matrix_rank, scipy.linalg hoặc khử để tạo kết
  luận mong đợi. Tất cả lời gọi kiểm input trong finally, gồm nhánh ngoại lệ.

### Kiểm tra tĩnh và tính toàn vẹn F06

Đã chạy script AST qua stdin bằng python -B -X utf8 -, exit code 0:

- Source/test parse được với feature_version=(3,10), không dòng Python
  nào vượt 79 ký tự. Chưa chạy runtime Python 3.10.
- Source có một hàm is_row_echelon. Các lời gọi chỉ gồm isinstance,
  TypeError, ValueError, range và np.isfinite trên scalar.
- Không có rank/rref/khử, isclose/allclose, astype/copy, sort/argmax/abs,
  ghi vào phần tử ma trận, hoặc import chức năng của F01–F05.
- Các return đều là literal bool; đã đọc thứ tự validate hữu hạn trước
  nhận dạng và cách dùng chính xác !=0 cho pivot/phía dưới.
- Không tạo __pycache__ hoặc .pytest_cache trong thư mục chương.

SHA-256 F06 sau lần chạy đạt:

```text
src/is_row_echelon.py
452CECBAEDDA68860F22AA70D042B2989E9B3D9486B8CAB37068123C2B4E2E04
tests/test_is_row_echelon.py
F1BC9193E9A6948A7D3B805CF42D0C25344410CE346FA9BA8739BBA4AABFC69D
```

Đối chiếu đầu/cuối 13 tệp cần bảo vệ: 10 không đổi, gồm Spec/Oracle/Master,
toàn bộ test F01–F05 và nguồn F02/F04. Ba source khác đổi hash đồng thời;
không có thao tác ghi của tác vụ F06 vào chúng, giữ nguyên thay đổi đang có:

```text
src/matrix_add.py
before: EA1C6A1269B5FD5A72CBAFF72AFB0280C6C0E20B79B169B96378FC093730E8F0
after:  AEAC7D64C84E639D452AF4EA1E61B0E1C77627D91FF39973967426211064E141
src/matrix_power.py
before: CDE663CF44B6E98D8F688E1F10645A1922659DC8ED9E9BC6BD303C37881C94C5
after:  C58EA32B6EE3D47D49E3E55209A9A20DF898BF98BCF29DBED23C42C637C0ECA5
src/matrix_transpose.py
before: 6D934D238198248A291BFD6034E67261F14567C44143E2A0C5407426F921E99D
after:  59ACB6D528A09B39908DB84EC4990F24B749AB3097E590AC861913480B645969
```

F06 không import hoặc phụ thuộc các source thay đổi đồng thời, nên chúng
không ảnh hưởng lần test F06. Không kết luận kiểm thử trước của các tệp
đang được chỉnh sửa vẫn áp dụng tự động cho phiên bản mới.

### Bàn giao F06 sau Bước 4

- Tạo src/is_row_echelon.py và tests/test_is_row_echelon.py; thêm hồ sơ F06
  vào PROMPT_LOG.md. Không thực hiện chỉnh sửa code/test F01–F05 hoặc Oracle.
- Gate 1 đủ điều kiện; source GENERATED, 88 trường hợp sơ bộ EXECUTED/PASSED.
- Bước 5 / Understanding Gate: PENDING; kiểm chứng chính thức Bước 6: PENDING
  sau Gate 2. Không đánh dấu REVIEWED hoặc ACCEPTED.
- Không triển khai F07, không mở rộng thành biến đổi bậc thang/tính hạng.
- Giới hạn: nhận dạng chính xác trên dữ liệu hữu hạn; không phân loại theo
  dung sai. Tiny khác 0 vẫn khác 0, NaN/Infinity không có kết luận bool.
  Chỉ chạy trên Python 3.12.7/NumPy 2.1.3, chưa chạy mọi runtime/subclass.
- Sinh viên tự xem xét: khác REF/RREF, thứ tự hàng không/pivot và zero dưới
  pivot; vì sao finite validation phải trước early False; Python bool,
  so phức với 0 và bảo toàn input, cùng sự độc lập của đáp án kiểm thử.

## CH1-F07 — P01 — 24/11/2026 (Asia/Bangkok)

### Nguồn và phê duyệt riêng F07

- Công cụ: Codex; không có định danh phiên bản mô hình chính xác để ghi.
- Nguồn: Master, Common Execution Contract, CH1-F07; Spec §5.2.2, §§6–8;
  Oracle REC-05–REC-08, REC-14–REC-15 và nhánh F07 của PRES-02; đề giảng
  viên và flow/RULES.md, prompt_templates.md, checklist.md,
  flow_explanation.md trong ZIP đã đọc trong phiên.
- Chỉ triển khai nhận dạng tam giác trên, không biến đổi hàng; không sửa
  source/test F01–F06, đáp án Oracle hoặc triển khai F08.
- Người dùng đã phê duyệt toàn bộ gói A riêng F07, không điều chỉnh, và
  yêu cầu ghi nhận quyết định rồi triển khai. Bảng sau là bản tóm tắt
  quyết định, không phải bản chép nguyên văn tin nhắn.

| Mã | Hợp đồng riêng F07 | Trạng thái |
| --- | --- | --- |
| F07-D01 | ndarray 2D vuông, chiều dương, dtype i/u/f/c. Không chuyển list/tuple hoặc ép dtype. TypeError cho đối tượng/dtype; ValueError cho sai số chiều, rỗng hoặc chữ nhật. Chữ nhật ngoài miền, không trả False. | CONFIRMED |
| F07-D02 | So chính xác với 0, không dung sai. Phức bằng 0 khi cả hai thành phần bằng 0; +/-0 là 0; subnormal khác 0 dưới chéo làm kết quả False. Đường chéo được phép bằng 0. | CONFIRMED |
| F07-D03 | NaN/Infinity ở mọi vị trí báo ValueError. Kiểm tra hữu hạn toàn bộ ma trận trước bất kỳ kết luận True/False nào. | CONFIRMED |
| F07-D04 | Python bool: True iff mọi A[i,j] với i>j bằng 0; False chỉ cho input hợp lệ vi phạm điều kiện. Input ngoài hợp đồng báo ngoại lệ. | CONFIRMED |

Gate 1 đủ điều kiện, không còn PROPOSED/BLOCKING. Không coi hợp đồng F06
là hợp đồng F07: căn cứ hiện tại là phê duyệt riêng vừa nhận. F07 không
phụ thuộc các hàm F01–F06. Không sửa Spec/Oracle; lưu quyết định tại đây.

### Định nghĩa, thuật toán và kế hoạch trước khi sinh mã

- Với A thuộc R^(n*n) hoặc C^(n*n), n>0: tam giác trên iff A[i,j]=0
  cho mọi 0<=j<i<n. Đường chéo có thể bằng 0, không đòi khả nghịch.
  Ma trận [[0,2],[0,0]] đúng, [[0,0],[2,0]] sai; mọi ma trận 1x1 hữu
  hạn hợp lệ đều đúng vì vùng dưới chéo rỗng.
- Giả mã: validate object/ndim/dtype/positive/square; duyệt n*n scalar
  để kiểm tra hữu hạn; duyệt i=1..n-1, j=0..i-1, nếu A[i,j]!=0 trả
  False; sau tất cả trả True. np.isfinite chỉ kiểm tra scalar, không
  thay thuật toán nhận dạng. Không np.triu/np.tril, rank hay khử hàng.
- Tính đúng: vòng lặp thứ hai duyệt đủ và chỉ vùng i>j. Một chứng cứ
  khác 0 đủ trả False; nếu không có chứng cứ thì mọi điều kiện đều đúng.
  Validation trước kết luận bảo đảm không che lỗi dữ liệu phía trên chéo.
- Thời gian O(n^2), bộ nhớ phụ O(1), đầu ra bool O(1). Chỉ đọc input.
- Kế hoạch: đáp án cố định cho REC-05 True, REC-06 False, REC-07 True,
  kết luận hỗ trợ tam giác trên của REC-08 True, REC-14 True; REC-15
  ValueError theo D01; PRES-02 [[2,1],[1,3]] trả False và giữ input.
  Không kiểm thử các nhánh nhận dạng khác của cùng ID trong F07.
- Bổ sung đơn vị, đường chéo, toàn 0, 1x1 (biên), từng ô dưới chéo,
  phức, signed zero, subnormal (biên), dtype/byte order, NaN/Infinity
  mọi vùng, invalid object/dtype/shape, view/read-only và bảo toàn input
  kể cả khi lỗi. Các expected bool do định nghĩa, không từ hàm cần test.
- Tại thời điểm ghi kế hoạch: source/test F07 chưa tạo, pytest F07 chưa
  chạy. Bước 5 và Bước 6 chính thức vẫn PENDING.

### Source/test đã sinh và kiểm tra tĩnh F07

- Tạo chapters/ch1_linear_algebra/src/is_upper_triangular.py và
  chapters/ch1_linear_algebra/tests/test_is_upper_triangular.py.
- Source có type hint/docstring, validation object/ndim/dtype/positive/
  square, vòng lặp hữu hạn toàn bộ ma trận, rồi vòng lặp strict lower.
  Chỉ đọc A; không chuyển kiểu, so magnitude, dung sai hoặc khử hàng.
- AST ghi nhận các call target duy nhất: TypeError, ValueError,
  isinstance, np.isfinite, range; return là literal True/False, không
  có subscript assignment. Đã đối chiếu trực tiếp source: không dùng
  np.triu, np.tril hoặc thuật toán nhận dạng thư viện.
- Cả hai file parse được theo grammar Python 3.10 và không có dòng dài
  hơn 79 ký tự. Đây là kiểm tra cú pháp, không phải chạy Python 3.10
  hoặc chạy đầy đủ công cụ lint/type checker.
- Expected là bool cố định theo định nghĩa/Oracle; không gọi hàm cần
  kiểm tra để sinh đáp án và không cần thư viện nhận dạng làm oracle.
- Helper snapshot kiểm tra shape/dtype/strides/writeable/raw bytes cho
  ndarray, kể cả signed zero và NaN, trong finally trên cả nhánh lỗi.
  Test view còn snapshot mảng backing để kiểm tra bảo toàn dữ liệu gốc.

### Thực thi pytest sơ bộ trong Bước 4

Môi trường quan sát: Windows, Python 3.12.7, NumPy 2.1.3, pytest 9.2.0,
pluggy 1.7.0. Executable:
C:\Users\ADMIN\AppData\Local\Programs\Python\Python312\python.exe.
Tái sử dụng pytest trong thư mục tạm đã chuẩn bị từ F02; không cài thêm
gói hoặc thay đổi môi trường dự án trong lượt F07.

Chạy một lần từ C:\Users\ADMIN\Toán cho ML:

```powershell
$env:PYTHONPATH = 'C:\Users\ADMIN\AppData\Local\Temp\codex-ch1-f02-7dbe8fb02acc4107a9d417920e4fe67b'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
python -B -m pytest -p no:cacheprovider chapters/ch1_linear_algebra/tests/test_is_upper_triangular.py -v
```

Kết quả thực tế: collected 111 items; 111 passed in 0.17s; exit code 0.
Không có failed/error/skipped hoặc lỗi môi trường trong lần chạy F07.
Không phát sinh vòng sửa lỗi chương trình, không dựng tình huống lỗi giả.
Không chạy lại test F01–F06 hoặc test toàn Chương 1 trong lượt này.

| Nhóm test (10 hàm test) | Số trường hợp pytest thực thi |
| --- | ---: |
| Nhánh Oracle REC-05/06/07/08/14 và PRES-02 | 6 |
| Đáp án bổ sung: đơn vị, đường chéo, toàn 0, 1x1, phức | 9 |
| Dtype i/u/f/c và byte order không native, mỗi ca kiểm tra True/False | 16 |
| Mỗi vị trí strict lower của ma trận 4x4 | 6 |
| Subnormal f16/f32/f64/c64/c128: dưới, trên và trên đường chéo | 5 |
| Signed zero thực/phức | 4 |
| uint64 tối đa, complex hữu hạn lớn không cần tính magnitude | 2 |
| 7 giá trị NaN/Infinity x 5 vị trí/kịch bản | 35 |
| Object/dtype/shape ngoài miền, gồm REC-15 | 22 |
| Fortran/strided/negative-stride, writable/read-only và backing | 6 |
| Tổng | 111 |

111 là số trường hợp pytest sau tham số hóa, không phải số Oracle ID
hoặc số lần gọi hàm (một số ca gọi nhiều lần với đáp án độc lập).

| Oracle ID | Kết luận kiểm thử trong phạm vi F07 |
| --- | --- |
| REC-05 | True trên đúng U có đường chéo bằng 0; PASSED |
| REC-06 | False trên đúng L; PASSED |
| REC-07 | True nhánh tam giác trên, không đòi hàng không ở cuối; PASSED |
| REC-08 | True theo kết luận hỗ trợ tam giác trên; không tuyên bố đã kiểm tra hàm đường chéo; PASSED |
| REC-14 | True trên [[2+1j]], chỉ nhánh tam giác trên; PASSED |
| REC-15 | ValueError trên [[1,0,0],[0,1,0]] theo F07-D01; PASSED. Không thay đáp án Oracle hoặc chốt hợp đồng các hàm khác. |
| PRES-02 | False trên [[2,1],[1,3]], snapshot nguyên vẹn; PASSED chỉ nhánh F07 |

### Bảo toàn phạm vi và bàn giao F07

- SHA-256 source F07:
  78932E17C9EEC12EE24C0DE29F414A389F583A5F51D95FEF1FC0EC8C13A4D8B8
- SHA-256 test F07:
  C0A5138610443CE9A2108B8511E6F2FFC73275D04FBCE9102A32F927FDC56E78
- Đối chiếu snapshot đầu lượt của 15 file .py/.md đã có trong chapter:
  14 file giữ nguyên hash, gồm source F01–F06, test F02–F06 và ba tài
  liệu PROMPTS/Spec/Oracle. Riêng test_matrix_transpose.py thay đổi đồng
  thời ngoài các thao tác chỉnh sửa của tác vụ F07; không chỉnh/hoàn tác
  file đó và không suy ra kết quả test F01 từ lần chạy F07.
  Hash test F01 đầu lượt:
  5B07F8020AE533F8609500F90CEBB1F6241612C071373E27DD1989253821F59F
  Hash quan sát khi đối chiếu:
  54ED1FAF59019DCC9602535A4FAF6527B66E91B33783671E019799CE67000149
- Thao tác ghi của F07 chỉ tạo hai file F07 và thêm hồ sơ này vào root
  PROMPT_LOG.md. Không sửa code/test F01–F06, Spec hoặc đáp án Oracle.
- Trạng thái: source GENERATED; 111 ca sơ bộ EXECUTED/PASSED. Bước 5 /
  Understanding Gate PENDING; Bước 6 chính thức PENDING sau Gate 2.
  Không đánh dấu REVIEWED/ACCEPTED, không triển khai F08.
- Giới hạn: chỉ nhận dạng chính xác trên miền vuông hữu hạn, không nhận
  dạng gần tam giác theo dung sai. Runtime chỉ kiểm chứng Python 3.12.7 /
  NumPy 2.1.3; chưa kiểm chứng mọi runtime hoặc ndarray subclass tùy biến.
- Sinh viên tự xem xét ở Bước 5: miền i>j và vòng lặp, vì sao 1x1/zero
  diagonal trả True, exact zero/phức/subnormal, validation hữu hạn trước
  early False, chữ nhật báo ValueError và input không bị ghi ở mọi nhánh.

## CH1-F08 — P01 — 24/11/2026 (Asia/Bangkok)

### Nguồn, Specification Gate và phê duyệt riêng F08

- Công cụ: Codex; không có định danh phiên bản mô hình chính xác để ghi.
- Đã đọc Master, Common Execution Contract, CH1-F08; Spec §5.2.3, §§6–8;
  Oracle REC-05–REC-08, REC-14–REC-15 và nhánh F08 của PRES-02; đề giảng
  viên cùng flow/RULES.md, prompt_templates.md, checklist.md,
  flow_explanation.md trong ZIP. Các định nghĩa được đối chiếu với tài
  liệu học phần đã đọc trong phiên.
- Lượt Specification Gate F08 trước đã dừng trước sinh mã; nêu bốn
  PROPOSED/BLOCKING về giao diện, exact zero, nonfinite và kiểu trả về.
  Tại lượt Gate đó chưa tạo source/test hoặc chạy pytest, không sửa file.
- Người dùng nay phê duyệt toàn bộ gói A riêng F08, không điều chỉnh,
  yêu cầu ghi quyết định và triển khai. Đây là phê duyệt riêng F08,
  không phải tự kế thừa phê duyệt F07. Bảng sau tóm tắt quyết định được
  duyệt, không phải bản chép nguyên văn toàn bộ tin nhắn.

| Mã | Hợp đồng riêng F08 | Trạng thái |
| --- | --- | --- |
| F08-D01 | ndarray 2D vuông, chiều dương, dtype i/u/f/c; không chuyển list/tuple hoặc ép dtype. TypeError cho đối tượng/dtype không hỗ trợ; ValueError cho sai số chiều, rỗng hoặc chữ nhật. Chữ nhật ngoài miền, không trả False. | CONFIRMED |
| F08-D02 | So chính xác với 0, không dung sai; phức bằng 0 khi cả hai thành phần bằng 0; +/-0 là 0; tiny/subnormal khác 0 phía trên chéo làm kết quả False. Không đòi đường chéo khác 0. | CONFIRMED |
| F08-D03 | NaN/Infinity ở bất kỳ vị trí nào báo ValueError; kiểm tra hữu hạn toàn bộ ma trận trước mọi kết luận nhận dạng. | CONFIRMED |
| F08-D04 | Trả đúng Python bool: True iff mọi A[i,j] với i<j bằng 0; False chỉ cho input hợp lệ vi phạm điều kiện; ngoài hợp đồng báo ngoại lệ. | CONFIRMED |

Gate 1 đủ điều kiện; không còn PROPOSED/BLOCKING. Bảo toàn input, kể cả
trên nhánh ngoại lệ, theo Spec §6 và yêu cầu người dùng. Không có phụ
thuộc thuật toán vào F01–F07; không tự áp dụng quyết định này cho F09.
Không sửa Spec, đáp án Oracle hoặc code/test F01–F07.

### Định nghĩa và kế hoạch trước khi sinh mã

- Với A thuộc R^(n*n) hoặc C^(n*n), n>0: tam giác dưới iff A[i,j]=0
  cho mọi 0<=i<j<n. Diagonal không bắt buộc khác 0, không đòi khả nghịch.
  [[0,0],[2,0]] trả True; [[0,2],[0,0]] trả False. 1x1 hữu hạn hợp lệ
  trả True vì miền phía trên chéo rỗng. Đơn vị/đường chéo/toàn 0 đều đúng.
- Giả mã: kiểm tra object/ndim/dtype/positive/square; duyệt mọi scalar
  kiểm tra hữu hạn; duyệt i=0..n-1, j=i+1..n-1, nếu A[i,j]!=0 trả
  False; sau tất cả trả True. Không biến đổi hàng, không np.triu/np.tril
  hoặc nhận dạng thư viện. np.isfinite chỉ dùng kiểm tra scalar.
- Tính đúng: sau domain validation, vòng lặp xét đủ và chỉ các ô i<j.
  Một ô khác 0 là chứng cứ phủ định; nếu không gặp ô như vậy thì mọi
  điều kiện của định nghĩa thỏa mãn. Full finite validation trước
  early False ngăn dữ liệu lỗi ở vùng khác bị che bởi kết luận âm.
- Thời gian O(n^2) vì full validation và n*(n-1)/2 phép so với 0.
  Bộ nhớ phụ O(1), đầu ra bool O(1). Chỉ đọc input, không cần bản sao.
- Đáp án độc lập: REC-05 False, REC-06 True, REC-07 True, REC-08 False
  (kết luận hỗ trợ tam giác dưới), REC-14 True, REC-15 ValueError theo
  D01, PRES-02 False trên [[2,1],[1,3]] và input nguyên vẹn. Không kiểm
  tra/đánh dấu các hàm nhận dạng khác có cùng Oracle ID.
- Bổ sung ít nhất 5 ca có ý nghĩa: đơn vị/đường chéo, toàn 0 và 1x1
  (hai nhóm biên), số phức, từng ô phía trên chéo, tiny/subnormal,
  signed zero, dtype/byte order, invalid object/shape/dtype, nonfinite
  toàn ma trận, view/read-only và bảo toàn dữ liệu kể cả ngoại lệ.
  Expected lấy từ định nghĩa/Oracle, không từ hàm đang được kiểm tra.
- Tại thời điểm ghi kế hoạch: chưa tạo source/test F08, chưa chạy
  pytest F08. Bước 5 và kiểm chứng chính thức Bước 6 vẫn PENDING.

### Kết quả sinh mã và kiểm tra tĩnh F08

- Đã tạo chapters/ch1_linear_algebra/src/is_lower_triangular.py và
  chapters/ch1_linear_algebra/tests/test_is_lower_triangular.py.
- Source gồm kiểm tra hợp đồng, vòng lặp hữu hạn toàn bộ ma trận và
  vòng lặp i<j để nhận dạng. Không gọi F07 hoặc chuyển vị để thay logic
  duyệt được yêu cầu. Không dùng np.triu/np.tril, rank, khử hàng hoặc
  phép nhận dạng thư viện; input chỉ được đọc.
- AST ghi nhận các call target duy nhất: TypeError, ValueError,
  isinstance, np.isfinite, range. Return là literal True/False; không
  có subscript assignment. Đã đối chiếu trực tiếp miền hai vòng lặp.
- Cả hai file parse được với grammar Python 3.10, không có dòng dài
  hơn 79 ký tự; có type hint/docstring. Chưa chạy trên runtime Python
  3.10 hoặc chạy đầy đủ công cụ lint/type checker.
- Test dùng đáp án độc lập cố định theo Oracle và định nghĩa, không
  sinh expected từ is_lower_triangular hoặc hàm nhận dạng khác.
- Helper snapshot so chính xác shape/dtype/strides/writeable/raw bytes
  trong finally để kiểm tra input trên cả nhánh thành công lẫn ngoại
  lệ; raw bytes bảo toàn vị trí NaN và dấu zero. Test view còn snapshot
  mảng backing trên các nhánh True, False và ValueError.

### Thực thi pytest sơ bộ trong Bước 4

Môi trường thực tế: Windows, Python 3.12.7, NumPy 2.1.3, pytest 9.2.0,
pluggy 1.7.0. Executable:
C:\Users\ADMIN\AppData\Local\Programs\Python\Python312\python.exe.
Tái sử dụng pytest từ thư mục tạm F02, không cài thêm gói hoặc sửa môi
trường dự án trong lượt F08. Chạy một lần từ C:\Users\ADMIN\Toán cho ML:

```powershell
$env:PYTHONPATH = 'C:\Users\ADMIN\AppData\Local\Temp\codex-ch1-f02-7dbe8fb02acc4107a9d417920e4fe67b'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
python -B -m pytest -p no:cacheprovider chapters/ch1_linear_algebra/tests/test_is_lower_triangular.py -v
```

Kết quả quan sát: collected 124 items; 124 passed in 0.23s; exit code 0.
Failed/error/skipped: 0. Không có lỗi môi trường trong lần chạy này,
không có vòng sửa lỗi chương trình hoặc lịch sử debug giả. Không chạy
test F01–F07 hoặc toàn bộ Chương 1 trong lượt F08.

| Nhóm kiểm thử (10 hàm test) | Số trường hợp pytest đã chạy |
| --- | ---: |
| Nhánh Oracle REC-05/06/07/08/14 và PRES-02 | 6 |
| Đáp án bổ sung: đơn vị, đường chéo, zero, 1x1, phức, số rất nhỏ | 10 |
| Dtype i/u/f/c và byte order không native, mỗi ca kiểm tra True/False | 16 |
| Từng vị trí strict upper của ma trận 4x4 | 6 |
| Tiny chuẩn hóa và subnormal f16/f32/f64/c64/c128, ba vùng | 5 |
| Signed zero thực/phức | 4 |
| uint64 tối đa, complex hữu hạn lớn không cần tính magnitude | 2 |
| Nonfinite: 7 cặp dtype/giá trị x 5 vùng/kịch bản | 35 |
| Ngoài miền: object/dtype/shape, bao gồm REC-15 | 22 |
| Fortran/strided/negative x writable/read-only x True/False/error | 18 |
| Tổng | 124 |

124 là số trường hợp pytest sau tham số hóa, không phải số Oracle ID
hoặc số lần gọi hàm. Nhiều trường hợp gọi hàm nhiều lần với expected đã
biết độc lập. Test tiny xác nhận dữ liệu khác 0 còn tồn tại sau lưu vào
dtype trước khi gọi hàm; số phức còn có ca chỉ phần ảo tiny khác 0.

Các nhánh Oracle thực thi đều PASSED:

- REC-05: False trên đúng U; REC-06: True trên đúng L.
- REC-07: True trên D có đường chéo chứa 0.
- REC-08: False theo kết luận hỗ trợ tam giác dưới; không tuyên bố đã
  kiểm thử hàm nhận dạng đường chéo.
- REC-14: True trên [[2+1j]], chỉ nhánh tam giác dưới.
- REC-15: ValueError trên [[1,0,0],[0,1,0]] theo F08-D01; không sửa đáp
  án Oracle, không dùng phản hồi False hoặc chốt hợp đồng các hàm khác.
- PRES-02: False trên [[2,1],[1,3]], snapshot input giữ nguyên.

### Bảo toàn phạm vi và bàn giao F08

- SHA-256 source F08:
  55E371DD5981A9C8BEF3FE94EFF620DA220F24BD003F0474ADA71F28C4E2115A
- SHA-256 test F08:
  B7508BF902326A97C5EE2B21187473AB26FDDFF4850B96AAB6523D1C7090B814
- Đối chiếu hash đầu/cuối lượt: toàn bộ 17 file .py/.md đã có trong
  chapter giữ nguyên, gồm 14 source/test F01–F07 và PROMPTS/Spec/Oracle.
  Thao tác ghi chỉ tạo hai file F08 và thêm hồ sơ root PROMPT_LOG.md.
- Gate 1 đủ điều kiện; source GENERATED, 124 ca sơ bộ EXECUTED/PASSED.
  Bước 5 / Understanding Gate PENDING; Bước 6 chính thức PENDING sau
  Gate 2. Không đánh dấu REVIEWED/ACCEPTED và không triển khai F09.
- Giới hạn: nhận dạng chính xác trên miền vuông hữu hạn, không suy ra
  tính gần tam giác theo dung sai. Chỉ chạy Python 3.12.7 / NumPy 2.1.3;
  chưa kiểm chứng mọi runtime hoặc ndarray subclass tùy biến.
- Sinh viên tự xem xét ở Bước 5: chỉ số i<j, khác tam giác trên, vì sao
  1x1/zero diagonal hợp lệ, exact zero/phức/subnormal, finite validation
  toàn ma trận trước early False, chữ nhật báo ValueError, bảo toàn
  input/view/backing kể cả ngoại lệ và tính độc lập của đáp án kiểm thử.

## CH1-F09 — P01 — 24/11/2026 (Asia/Bangkok)

### Nguồn, Gate và quyết định riêng F09

- Công cụ: Codex; không có định danh phiên bản mô hình chính xác để ghi.
- Nguồn đã đọc trong phiên: Master, Common Execution Contract, CH1-F09;
  Spec §5.2.4, §§6–8; Oracle REC-05–REC-08, REC-14–REC-15 và nhánh F09
  của PRES-02; đề giảng viên, tài liệu học phần và flow/RULES.md,
  prompt_templates.md, checklist.md, flow_explanation.md trong ZIP.
- Lượt Specification Gate F09 đã dừng trước code/test, không chạy
  pytest hoặc sửa file khi bốn quyết định kỹ thuật còn BLOCKING.
- Người dùng phê duyệt toàn bộ gói A riêng F09, không điều chỉnh, và
  yêu cầu triển khai độc lập bằng vòng lặp i!=j, không gọi F07/F08 trong
  source. Có yêu cầu bổ sung kiểm thử tính chất chéo với F07/F08; đây
  chỉ là kiểm thử bổ sung, không thay thế Oracle độc lập.
- Bảng sau tóm tắt trung thực quyết định được duyệt, không phải toàn
  văn tin nhắn. Không coi phê duyệt riêng F07/F08 là phê duyệt F09.

| Mã | Hợp đồng riêng F09 | Trạng thái |
| --- | --- | --- |
| F09-D01 | ndarray 2D vuông, chiều dương, dtype i/u/f/c; không chuyển list/tuple hoặc ép dtype. TypeError cho đối tượng/dtype không hỗ trợ; ValueError cho sai số chiều, rỗng hoặc chữ nhật. Chữ nhật ngoài miền, không trả False. | CONFIRMED |
| F09-D02 | So chính xác với 0, không dung sai; phức bằng 0 khi hai thành phần bằng 0; +/-0 là 0; tiny/subnormal khác 0 tại bất kỳ ô ngoài chéo nào làm kết quả False. Đường chéo có thể bằng 0. | CONFIRMED |
| F09-D03 | NaN/Infinity ở bất kỳ ô nào, gồm trên đường chéo, báo ValueError. Kiểm tra hữu hạn toàn ma trận trước mọi kết luận bool, không trả False thay lỗi. | CONFIRMED |
| F09-D04 | Trả đúng Python bool: True iff mọi A[i,j] với i!=j bằng 0; False cho input hợp lệ vi phạm điều kiện; ngoài hợp đồng báo ngoại lệ. | CONFIRMED |

Gate 1 đủ điều kiện; không còn PROPOSED/BLOCKING. Bảo toàn input kể cả
ngoại lệ theo Spec §6 và phê duyệt hiện tại. Source F09 không phụ thuộc
F07/F08; chỉ test tính chất chéo sử dụng hai hàm đó. Không sửa code/test
F01–F08, Spec hoặc đáp án Oracle; không tự triển khai F10.

### Định nghĩa và kế hoạch trước khi sinh mã

- Với A thuộc R^(n*n) hoặc C^(n*n), n>0: đường chéo iff A[i,j]=0 cho
  mọi 0<=i,j<n có i!=j. Diagonal tùy ý trong miền hữu hạn đã duyệt,
  có thể bằng 0 hoặc phức. Không đòi bằng 1 hoặc khả nghịch.
  [[0,0],[0,3]] đúng; [[0,1],[0,3]] và [[0,0],[1,3]] sai.
- Giả mã: validate object/ndim/dtype/positive/square; quét toàn bộ
  scalar kiểm tra hữu hạn; duyệt i,j, nếu i!=j và A[i,j]!=0 trả False;
  hết vòng lặp trả True. Không np.diag/diagflat/triu/tril, không gọi
  F07/F08 trong source, không thực hiện biến đổi ma trận.
- Tính đúng: vòng lặp xét đủ và chỉ các điều kiện ngoài đường chéo.
  Một ô khác 0 đủ bác bỏ; nếu không gặp thì tất cả điều kiện đúng.
  Vùng i!=j là hợp của i<j và i>j nên nhất quán với phép hội hai nhận
  dạng tam giác khi cùng miền và chính sách zero. Full finite validation
  trước early False tránh che lỗi ở ô chưa xét hoặc trên đường chéo.
- Thời gian O(n^2); bộ nhớ phụ O(1), đầu ra bool O(1); chỉ đọc input.
- Expected độc lập: REC-05 False, REC-06 False, REC-07 True, REC-08 False,
  REC-14 True, REC-15 ValueError theo D01, PRES-02 False trên đúng
  [[2,1],[1,3]] với snapshot nguyên vẹn. Không sửa các đáp án Oracle.
- Ca bổ sung: đường chéo chứa 0/phức, đơn vị, toàn 0 và 1x1 (hai nhóm
  biên), từng ô ngoài chéo ở cả hai phía, dtype/byte order, tiny/subnormal
  thực/phức, signed zero, nonfinite mọi vùng, ngoài miền, read-only/view
  và backing trên True/False/error. Đáp án từ định nghĩa, không từ F09.
- Kiểm thử tính chất chéo bổ sung trên ma trận hợp lệ ở nhiều dtype,
  gồm diagonal/upper-only/lower-only/both và 1x1. Gọi cả F07 và F08
  riêng để kiểm tra bảo toàn, rồi đối chiếu phép hội; không dùng property
  này làm nguồn expected duy nhất của các test Oracle.
- Tại thời điểm ghi kế hoạch: source/test F09 chưa tạo; pytest chưa
  chạy. Bước 5 và kiểm chứng chính thức Bước 6 vẫn PENDING.

### Source/test đã sinh và kiểm tra tĩnh F09

- Tạo chapters/ch1_linear_algebra/src/is_diagonal.py và
  chapters/ch1_linear_algebra/tests/test_is_diagonal.py.
- Source triển khai độc lập: validation, full scalar finite scan, rồi
  vòng lặp i,j xét i!=j. Không gọi F07/F08, không chuyển input, tính
  magnitude, dùng dung sai hoặc ghi phần tử đầu vào.
- AST ghi nhận source chỉ import numpy và numpy.typing; call target chỉ
  có TypeError, ValueError, isinstance, np.isfinite, range. Return là
  literal True/False, không có subscript assignment. Đối chiếu trực tiếp
  xác nhận không có np.diag/diagflat/triu/tril hoặc nhận dạng thư viện.
- Source/test đều parse được theo grammar Python 3.10, không có dòng
  dài hơn 79 ký tự; có type hint/docstring. Chưa chạy runtime Python
  3.10 hoặc đầy đủ công cụ lint/type checker.
- Test Oracle dùng dữ liệu/expected cố định độc lập. Các test bổ sung
  kiểm tra cả hai phía ngoài chéo, tiny/subnormal thực và chỉ phần ảo,
  signed zero, nhiều dtype và input ngoài miền. Snapshot trong finally
  so shape/dtype/strides/writeable/raw bytes ở cả nhánh trả bool và lỗi.
  Test layout còn kiểm tra mảng backing khi input là view/read-only.
- Property chéo là nhóm test riêng (8 dtype x 5 mẫu = 40 trường hợp).
  Các mẫu có expected True/False độc lập theo cách dựng. Gọi rõ cả
  F07/F08 trước phép hội để không bỏ một hàm do short-circuit; kiểm tra
  Python bool và snapshot input sau từng lời gọi. Source F09 không phụ
  thuộc các phép gọi trong test này.

### Thực thi pytest sơ bộ trong Bước 4

Môi trường thực tế: Windows, Python 3.12.7, NumPy 2.1.3, pytest 9.2.0,
pluggy 1.7.0. Executable:
C:\Users\ADMIN\AppData\Local\Programs\Python\Python312\python.exe.
Tái sử dụng pytest tạm từ F02, không cài thêm gói hoặc sửa môi trường
dự án trong lượt F09. Chạy một lần từ C:\Users\ADMIN\Toán cho ML:

```powershell
$env:PYTHONPATH = 'C:\Users\ADMIN\AppData\Local\Temp\codex-ch1-f02-7dbe8fb02acc4107a9d417920e4fe67b'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
python -B -m pytest -p no:cacheprovider chapters/ch1_linear_algebra/tests/test_is_diagonal.py -v
```

Quan sát: collected 171 items; 171 passed in 0.28s; exit code 0.
Failed/error/skipped: 0. Không có lỗi môi trường hoặc vòng sửa lỗi
chương trình trong lượt này; không tạo lịch sử debug giả. Không chạy
suite test F01–F08 hoặc toàn Chương 1. Test F09 có gọi F07/F08 trong nhóm
kiểm thử chéo như yêu cầu, không thay thế việc nghiệm thu hai hàm đó.

| Nhóm (11 hàm test) | Số trường hợp pytest đã thực thi |
| --- | ---: |
| REC-05/06/07/08/14 và PRES-02, chỉ nhánh F09 | 6 |
| Đáp án bổ sung: identity, zero, 1x1, diagonal có 0/phức, hai phía | 11 |
| Dtype i/u/f/c và byte order không native, cả True/False hai phía | 16 |
| Từng vị trí ngoài đường chéo của ma trận 4x4 | 12 |
| Tiny chuẩn hóa và subnormal f16/f32/f64/c64/c128, hai phía/diagonal | 5 |
| Signed zero thực/phức | 4 |
| uint64 tối đa và complex hữu hạn lớn không cần tính magnitude | 2 |
| Nonfinite: 7 cặp dtype/giá trị x 5 vùng/kịch bản | 35 |
| Object/dtype/shape ngoài miền, gồm REC-15 | 22 |
| Layout/view/read-only/backing trên True/False/error | 18 |
| Property chéo F09 == (F07 and F08), 8 dtype x 5 mẫu hợp lệ | 40 |
| Tổng | 171 |

171 là số trường hợp pytest sau tham số hóa, không phải số Oracle ID
hoặc số lần gọi hàm. Một số trường hợp thực hiện nhiều lời gọi với đáp
án đã biết độc lập. Toàn bộ 7 nhánh Oracle yêu cầu thực thi PASSED:

- REC-05 False trên U; REC-06 False trên L.
- REC-07 True trên D có phần tử 0 ở đường chéo.
- REC-08 False trên A có phần tử a[1,2]=1 (chỉ số Python).
- REC-14 True trên [[2+1j]], chỉ nhánh đường chéo.
- REC-15 ValueError trên [[1,0,0],[0,1,0]] theo F09-D01. Không đổi
  đáp án Oracle hoặc chốt phản hồi cho các hàm khác.
- PRES-02 False trên [[2,1],[1,3]], input giữ nguyên theo snapshot.

### Bảo toàn phạm vi và bàn giao F09

- SHA-256 source F09:
  AC42E24A85841C7AA1E1BAF97D568E81C68260B8FFE3097721F2119BCB8912E3
- SHA-256 test F09:
  59D65B202C9CF073A5B5D5C668F65B1802F8AA8C6F2220C57A3A4640DB623497
- Đối chiếu snapshot đầu lượt của 19 file .py/.md có trước trong chapter:
  18 giữ nguyên hash, gồm source F01–F08, test F01–F04/F06–F08 và
  PROMPTS/Spec/Oracle. Riêng tests/test_matrix_power.py thay đổi đồng
  thời ngoài thao tác ghi của F09; không chỉnh hoặc hoàn tác file đó.
  Hash test F05 đầu lượt:
  AB4B96F3BA916A3D4E90CE1D233A712D365EFF94DDED37B17492372828251BB5
  Hash quan sát lúc đối chiếu:
  F0DD8F52C0D0A514941C27F6E36706B5BC417D85F2AFF13BD3523C9A90DD487A
- Thao tác ghi của F09 chỉ tạo hai file F09 và thêm hồ sơ root
  PROMPT_LOG.md. Không sửa code/test F01–F08, Spec hoặc đáp án Oracle.
- Gate 1 đủ điều kiện; source GENERATED; 171 ca sơ bộ EXECUTED/PASSED.
  Bước 5 / Understanding Gate PENDING; kiểm chứng chính thức Bước 6
  PENDING sau Gate 2. Không đánh dấu REVIEWED/ACCEPTED, không làm F10.
- Giới hạn: chỉ nhận dạng chính xác trên miền vuông hữu hạn; không nhận
  dạng gần đường chéo theo dung sai. Runtime chỉ chạy Python 3.12.7 /
  NumPy 2.1.3, chưa kiểm chứng mọi runtime/subclass tùy biến. Property
  chéo là kiểm thử hữu hạn, không thay thế chứng minh hoặc Oracle độc lập.
- Sinh viên tự xem xét ở Bước 5: miền i!=j và sự bao phủ hai phía,
  diagonal khác đơn vị/khả nghịch/Hermitian; exact zero/phức/subnormal;
  finite validation gồm diagonal trước early False; chữ nhật báo lỗi;
  bảo toàn input/view/backing; phân biệt Oracle độc lập và property chéo.

## CH1-F10 — P01 — 24/11/2026 (Asia/Bangkok)

### Nguồn, Gate và quyết định riêng F10

- Công cụ: Codex; không có định danh phiên bản mô hình chính xác để ghi.
- Nguồn đã đọc trong phiên: Master, Common Execution Contract, CH1-F10;
  Spec §5.2.5, §§6–8; Oracle REC-09–REC-12, REC-14–REC-16 và nhánh F10
  của PRES-02; đề giảng viên, tài liệu học phần và flow/RULES.md,
  prompt_templates.md, checklist.md, flow_explanation.md trong ZIP.
- Lượt Gate F10 trước dừng tại ba quyết định kỹ thuật còn BLOCKING,
  không tạo source/test, chạy pytest hoặc sửa file.
- Người dùng nay phê duyệt toàn bộ gói A riêng F10, không điều chỉnh;
  xác nhận riêng Python bool và bảo toàn input; yêu cầu triển khai bằng
  so sánh cặp trong một nửa ma trận. Bảng dưới là tóm tắt quyết định,
  không phải toàn văn tin nhắn. Không kế thừa tự động phê duyệt F09.

| Mã | Hợp đồng riêng F10 | Trạng thái |
| --- | --- | --- |
| F10-D01 | ndarray 2D vuông, chiều dương, dtype i/u/f/c; không chuyển list/tuple hoặc ép dtype. TypeError cho đối tượng/dtype không hỗ trợ; ValueError cho sai số chiều, rỗng hoặc chữ nhật. Ngoài miền báo ngoại lệ, không trả False. | CONFIRMED |
| F10-D02 | So chính xác A[i,j]==A[j,i], không dung sai, không liên hợp. Phức bằng nhau khi hai thành phần bằng nhau; +/-0 bằng nhau. Sai khác nhỏ còn lưu khiến False. REC-16 phải đối chiếu dữ liệu thực sự lưu trong dtype, không sửa Oracle. | CONFIRMED |
| F10-D03 | NaN/Infinity ở bất kỳ ô nào, gồm diagonal, báo ValueError. Kiểm tra hữu hạn toàn bộ ma trận trước mọi kết luận True/False. | CONFIRMED |
| Kết quả và bảo toàn | Python bool; True iff mọi cặp bằng nhau, False cho input hợp lệ có cặp khác nhau. Bảo toàn input kể cả trên nhánh ngoại lệ. | CONFIRMED |

Gate 1 đủ điều kiện, không còn PROPOSED/BLOCKING. Không có phụ thuộc
thuật toán vào F01–F09. Không sửa các source/test đó, Spec hoặc đáp án
Oracle; không triển khai F11 hoặc đồng nhất đối xứng với Hermitian.

### Định nghĩa và kế hoạch trước khi sinh mã

- Với A thuộc R^(n*n) hoặc C^(n*n), n>0: đối xứng iff A[i,j]=A[j,i]
  cho mọi i,j, không lấy liên hợp. [[1j,1+1j],[1+1j,2]] đúng, trong
  khi [[2,1+2j],[1-2j,-3]] không đối xứng dù là Hermitian. Diagonal
  có thể phức; 1x1, identity, zero và diagonal hữu hạn đều đối xứng.
- Giả mã: validate object/ndim/dtype/positive/square; duyệt toàn bộ
  scalar để kiểm tra hữu hạn; duyệt i=0..n-1, j=i+1..n-1, nếu
  A[i,j]!=A[j,i] trả False; hết các cặp trả True. Không phép so sánh
  toàn ma trận, np.transpose/array_equal/allclose hoặc liên hợp.
- Tính đúng: mỗi cặp ngoài chéo không thứ tự được xét đúng một lần,
  tương đương mọi điều kiện a_ij=a_ji. Diagonal tự bằng chính nó sau
  khi finite validation. Một cặp khác nhau đủ bác bỏ; hết các cặp thì
  mọi điều kiện đúng. Full validation trước early False không che lỗi
  ở ô muộn hoặc trên diagonal. Chỉ so trực tiếp, không trừ để so 0,
  tránh phép toán không cần thiết trên số nguyên hoặc số rất lớn.
- Thời gian O(n^2): quét n*n ô và n*(n-1)/2 cặp; bộ nhớ phụ O(1), đầu
  ra bool O(1). Input chỉ được đọc, không cần bản sao làm việc.
- Probe dữ liệu REC-16 thực tế trước sinh mã trên NumPy 2.1.3:
  float64 lưu cặp 1.0 và 1.000000000001, khác nhau; float32 lưu 1.0
  và 1.0, bằng nhau. Đây là kiểm tra dữ liệu Oracle, chưa phải chạy hàm
  F10 hoặc pytest. Kỳ vọng tương ứng False/True theo dữ liệu máy, không
  thay đáp án toán học REC-16 hoặc tự sửa dữ liệu để test đạt.
- Expected độc lập: REC-09 True, REC-10 False, REC-11 False, REC-12 True,
  REC-14 True, REC-15 ValueError; REC-16 theo dữ liệu lưu như trên;
  PRES-02 True trên [[2,1],[1,3]], input nguyên vẹn. Chỉ nhánh F10.
- Bổ sung ít nhất 5 ca có ý nghĩa: zero và 1x1 (hai nhóm biên), identity,
  diagonal phức, symmetric phức không Hermitian, từng cặp có sai khác
  ở hai phía, dtype/byte order, signed zero, tiny/subnormal/epsilon còn
  lưu, số lớn không cần phép trừ, nonfinite mọi vùng, invalid input,
  view/read-only/backing và bảo toàn dữ liệu trên mọi nhánh.
- Tại thời điểm ghi kế hoạch: source/test F10 chưa tạo, pytest F10 chưa
  chạy. Bước 5 và kiểm chứng chính thức Bước 6 vẫn PENDING.

### Source/test đã sinh và kiểm tra tĩnh F10

- Tạo chapters/ch1_linear_algebra/src/is_symmetric.py và
  chapters/ch1_linear_algebra/tests/test_is_symmetric.py.
- Source gồm validation, quét hữu hạn toàn ma trận, rồi so cặp i<j.
  Không có liên hợp, phép trừ hai giá trị, np.transpose, array_equal,
  allclose, .T hoặc phép so sánh toàn ma trận thay logic scalar.
- AST ghi nhận source chỉ import numpy và numpy.typing; call target
  chỉ gồm TypeError, ValueError, isinstance, np.isfinite, range. Return
  là literal True/False, không có subscript assignment. Đã đối chiếu
  trực tiếp các chỉ số cặp và thứ tự validation trước kết luận bool.
- Source/test có type hint/docstring, parse được theo grammar Python
  3.10, không có dòng dài hơn 79 ký tự. Chưa chạy runtime Python 3.10
  hoặc đầy đủ công cụ lint/type checker.
- Đáp án độc lập là các bool cố định từ Oracle/định nghĩa và dữ liệu
  máy kiểm tra riêng. Không dùng F10 để sinh expected, không gọi F11.
- Helper snapshot so shape/dtype/strides/writeable/raw bytes trong
  finally ở cả nhánh thành công/lỗi; test view còn so mảng backing.
  Raw bytes bảo toàn dấu zero và payload dữ liệu có NaN. Test signed
  zero không yêu cầu hai dấu bằng nhau ở mức bit, chỉ kiểm tra chúng
  so bằng nhau và dấu input giữ nguyên sau lời gọi.

### Thực thi pytest sơ bộ trong Bước 4

Môi trường thực tế: Windows, Python 3.12.7, NumPy 2.1.3, pytest 9.2.0,
pluggy 1.7.0. Executable:
C:\Users\ADMIN\AppData\Local\Programs\Python\Python312\python.exe.
Tái sử dụng pytest trong thư mục tạm F02; không cài thêm gói hoặc sửa
môi trường dự án. Chạy một lần từ C:\Users\ADMIN\Toán cho ML:

```powershell
$env:PYTHONPATH = 'C:\Users\ADMIN\AppData\Local\Temp\codex-ch1-f02-7dbe8fb02acc4107a9d417920e4fe67b'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
python -B -m pytest -p no:cacheprovider chapters/ch1_linear_algebra/tests/test_is_symmetric.py -v
```

Quan sát: collected 133 items; 133 passed in 0.24s; exit code 0.
Failed/error/skipped: 0. Không có lỗi môi trường hoặc vòng sửa lỗi
chương trình trong lượt này; không tạo lịch sử debug giả. Không chạy
test F01–F09 hoặc toàn bộ Chương 1 trong lượt F10.

| Nhóm (11 hàm test) | Số trường hợp pytest đã chạy |
| --- | ---: |
| REC-09/10/11/12/14 và PRES-02, chỉ nhánh symmetric | 6 |
| Đáp án bổ sung: identity, zero, 1x1, diagonal phức, hai phía/phần ảo | 9 |
| REC-16 trên float64 và minh họa lưu trữ float32 | 2 |
| Dtype i/u/f/c và byte order không native, cả True/False | 16 |
| Sáu cặp của ma trận 4x4, mỗi cặp thay đổi phía trên hoặc dưới | 12 |
| Tiny/subnormal/epsilon còn lưu, thực/phức | 5 |
| Signed zero thực/phức | 4 |
| Các cực trị i64/u64/float/complex không cần phép trừ hoặc magnitude | 4 |
| Nonfinite: 7 cặp dtype/giá trị x 5 vùng/kịch bản | 35 |
| Object/dtype/shape ngoài miền, gồm REC-15 | 22 |
| Layout/view/read-only/backing trên True/False/error | 18 |
| Tổng | 133 |

133 là số trường hợp pytest sau tham số hóa, không phải số Oracle ID
hoặc số lần gọi hàm. Một số trường hợp thực hiện nhiều lời gọi với
expected độc lập. Tất cả 8 nhánh Oracle yêu cầu đã thực thi PASSED:

- REC-09 True trên [[1,-2,3],[-2,0,4],[3,4,5]].
- REC-10 False trên [[1,2],[3,4]].
- REC-11 False trên [[2,1+2j],[1-2j,-3]], không nhầm với Hermitian.
- REC-12 True trên [[1j,1+1j],[1+1j,2]], không lấy liên hợp.
- REC-14 True trên [[2+1j]], không đòi diagonal thực.
- REC-15 ValueError trên [[1,0,0],[0,1,0]] theo F10-D01.
- REC-16 float64: input lưu 1.0 và 1.000000000001, assertions xác nhận
  sai khác trước lời gọi, expected False. Minh họa float32 cùng biểu
  thức khởi tạo: lưu 1.0 và 1.0, assertions xác nhận đã bằng nhau,
  expected True theo dữ liệu máy. Không sửa Oracle; không tuyên bố ma
  trận với dữ liệu số thực chính xác của REC-16 trở thành đối xứng.
- PRES-02 True trên [[2,1],[1,3]], snapshot input nguyên vẹn.

### Bảo toàn phạm vi và bàn giao F10

- SHA-256 source F10:
  2A37075AA917D8ABD77E3897DE877967CDB7BE8C00E398C369EE4CC16C401FDD
- SHA-256 test F10:
  3C15E9F84DCA51D60B43D38B44338E7D162F2C4F71AB526022DECA0423AAD403
- Snapshot đầu/cuối lượt: toàn bộ 21 file .py/.md có trước trong chapter
  giữ nguyên hash, gồm 18 source/test F01–F09 và PROMPTS/Spec/Oracle.
  Thao tác ghi chỉ tạo hai file F10 và thêm hồ sơ root PROMPT_LOG.md.
- Gate 1 đủ điều kiện; source GENERATED; 133 ca sơ bộ EXECUTED/PASSED.
  Bước 5 / Understanding Gate PENDING; kiểm chứng chính thức Bước 6
  PENDING sau Gate 2. Không đánh dấu REVIEWED/ACCEPTED, không làm F11.
- Giới hạn: exact symmetry trên dữ liệu vuông hữu hạn đã lưu, không
  nhận dạng gần đối xứng hoặc khôi phục sai khác đã mất do làm tròn.
  Chỉ chạy Python 3.12.7 / NumPy 2.1.3; chưa kiểm chứng mọi runtime hoặc
  ndarray subclass tùy biến. Không triển khai Hermitian trong lượt này.
- Sinh viên tự xem xét Bước 5: mỗi cặp i<j được xét một lần, không liên
  hợp; diagonal phức khác điều kiện Hermitian; ý nghĩa REC-16 theo dtype;
  finite validation toàn ma trận trước early False; Python bool và
  bảo toàn input/view/backing kể cả ngoại lệ; độc lập của expected.

## CH1-F11 — P01 — 24/11/2026 (Asia/Bangkok)

### Nguồn, Gate và quyết định riêng F11

- Công cụ: Codex; không có định danh phiên bản mô hình chính xác để ghi.
- Nguồn đã đọc trong phiên: Master, Common Execution Contract, CH1-F11;
  Spec §5.2.6, §§6–8; Oracle REC-09–REC-15 và nhánh F11 của PRES-02;
  đề giảng viên, tài liệu học phần và flow/RULES.md, prompt_templates.md,
  checklist.md, flow_explanation.md trong ZIP.
- Lượt Specification Gate trước dừng tại ba quyết định kỹ thuật còn
  BLOCKING, không tạo source/test, chạy pytest hoặc sửa file.
- Người dùng nay phê duyệt toàn bộ gói A riêng F11, không điều chỉnh;
  xác nhận Python bool, bảo toàn input và tính nhất quán với F10 trên
  số thực; yêu cầu kiểm tra đường chéo riêng và các cặp liên hợp.
- Bảng dưới tóm tắt trung thực quyết định được duyệt, không phải toàn
  văn tin nhắn. Không tự kế thừa phê duyệt F10 cho F11.

| Mã | Hợp đồng riêng F11 | Trạng thái |
| --- | --- | --- |
| F11-D01 | ndarray 2D vuông, chiều dương, dtype i/u/f/c; không chuyển list/tuple hoặc ép dtype. TypeError cho đối tượng/dtype không hỗ trợ; ValueError cho sai số chiều, rỗng hoặc chữ nhật. Ngoài miền báo ngoại lệ, không trả False. | CONFIRMED |
| F11-D02 | So chính xác A[i,j]==A[j,i].conjugate(), không dung sai. Chỉ liên hợp scalar. Kiểm tra A[i,i]==A[i,i].conjugate() ở mọi vị trí đường chéo; phần ảo khác 0 dù tiny/subnormal làm False. +/-0 là 0. Trên số thực nhất quán với F10. | CONFIRMED |
| F11-D03 | NaN/Infinity ở bất kỳ ô nào, gồm đường chéo, báo ValueError. Kiểm tra hữu hạn toàn bộ ma trận trước mọi kết luận bool. | CONFIRMED |
| Kết quả và bảo toàn | Python bool: True khi mọi điều kiện Hermitian đúng; False cho input hợp lệ có vi phạm. Input không thay đổi kể cả khi lỗi. | CONFIRMED |

Gate 1 đủ điều kiện, không còn PROPOSED/BLOCKING. Source không phụ thuộc
F01–F10; chỉ test bổ sung gọi F10. Không sửa code/test F01–F10, Spec hoặc
đáp án Oracle; không triển khai F12.

### Định nghĩa và kế hoạch trước khi sinh mã

- Với A thuộc R^(n*n) hoặc C^(n*n), n>0: Hermitian iff
  A[i,j]=conjugate(A[j,i]) cho mọi i,j. Khi i=j, phần ảo phải bằng 0
  theo chính sách chính xác đã duyệt. [[2,1+2j],[1-2j,-3]] đúng;
  [[1j,1+1j],[1+1j,2]] và [[2+1j,1+2j],[1-2j,3]] sai.
  1x1 thực đúng; 1x1 không thực sai; đường chéo phức chỉ đúng nếu tất
  cả phần tử đường chéo là thực. Zero và identity hữu hạn hợp lệ đúng.
- Giả mã: validate object/ndim/dtype/positive/square; quét toàn bộ
  scalar kiểm tra hữu hạn; duyệt riêng từng i, nếu A[i,i] khác liên hợp
  của chính nó thì False; duyệt i<j, nếu A[i,j] khác liên hợp scalar
  A[j,i] thì False; hết các điều kiện trả True. Không .T, liên hợp toàn
  ma trận, np.allclose/array_equal hoặc phép nhận dạng thư viện.
- Tính đúng: đường chéo được kiểm tra riêng, bao gồm n=1. Mỗi cặp ngoài
  chéo xét một lần đủ vì liên hợp là phép tự nghịch: điều kiện cho cặp
  đảo suy ra từ điều kiện đã xét. Kết hợp hai vùng tương đương định
  nghĩa đầy đủ. Full finite validation trước mọi False tránh che lỗi
  muộn bởi phần ảo đường chéo hoặc cặp không liên hợp.
- Thời gian O(n^2): quét n*n ô, n ô đường chéo và n*(n-1)/2 cặp.
  Bộ nhớ phụ O(1), đầu ra bool O(1); input chỉ đọc, không cần bản sao.
- Expected độc lập: REC-09 True, REC-10 False, REC-11 True, REC-12 False,
  REC-13 False, REC-14 False, REC-15 ValueError; PRES-02 True trên
  [[2,1],[1,3]], input nguyên vẹn. Chỉ nhánh F11, không sửa Oracle.
- Bổ sung ít nhất 5 ca có ý nghĩa: zero/1x1 (hai nhóm biên), identity,
  Hermitian phức, symmetric phức không Hermitian, từng đường chéo có
  phần ảo và từng cặp sai liên hợp, dtype/byte order, signed zero,
  tiny/subnormal, số lớn, nonfinite mọi vùng, invalid input và bảo toàn
  view/read-only/backing trên cả True/False/error.
- Test F10/F11 dùng đáp án toán học độc lập cho cả hai hàm, gồm cặp
  kết quả khác nhau trên REC-11/REC-12/REC-14 và ma trận đường chéo phức.
  Test nhất quán trên số thực là bổ sung, không sinh expected F11 từ F10.
- Tại thời điểm ghi kế hoạch: chưa tạo source/test F11, pytest F11 chưa
  chạy. Bước 5 và kiểm chứng chính thức Bước 6 vẫn PENDING.

### Source/test đã sinh và kiểm tra tĩnh F11

- Tạo chapters/ch1_linear_algebra/src/is_hermitian.py và
  chapters/ch1_linear_algebra/tests/test_is_hermitian.py.
- Source kiểm tra hợp đồng, quét hữu hạn toàn ma trận, kiểm tra riêng
  đường chéo bằng value.conjugate(), rồi xét mỗi cặp i<j bằng liên hợp
  scalar đối ứng. Không gọi F10 hoặc phép nhận dạng toàn ma trận.
- AST ghi nhận source chỉ import numpy/numpy.typing; call target chỉ
  gồm TypeError, ValueError, isinstance, np.isfinite, range và hai dạng
  scalar .conjugate(). Return là literal True/False, không có subscript
  assignment. Đối chiếu trực tiếp xác nhận không dùng .T, np.allclose,
  array_equal, liên hợp toàn ma trận, phép trừ hay magnitude.
- Source/test có type hint/docstring, parse được với grammar Python
  3.10; không có dòng dài hơn 79 ký tự, mọi hàm có return annotation.
  Đã bổ sung annotation cho một hàm test trong lúc hoàn thiện trước
  lần chạy pytest đầu tiên; đây không phải lỗi thực thi hoặc vòng debug.
  Chưa chạy runtime Python 3.10 hoặc đầy đủ công cụ lint/type checker.
- Expected từ định nghĩa/Oracle và các mẫu dựng có đáp án độc lập;
  không dùng is_hermitian hoặc is_symmetric để sinh expected F11.
- Snapshot trong finally so chính xác shape/dtype/strides/writeable/
  raw bytes trên cả nhánh trả bool và lỗi; test view/read-only còn
  snapshot backing. Dấu zero và dữ liệu NaN của input giữ nguyên.
- Đường chéo: kiểm tra cả từng vị trí trong 4x4, 1x1 và phần ảo tiny/
  subnormal trong c64/c128. Cặp: sửa từng phía của đủ sáu cặp 4x4.
  Ca đường chéo đầu sai nhưng ô muộn nonfinite phải báo ValueError.
- Test bổ sung F10/F11: 28 ca thực (7 dtype x 4 mẫu) có expected cố
  định cho cả hai hàm; 4 ca phức có cặp đáp án độc lập khác nhau. F10
  chỉ được gọi trong test, không là dependency source hoặc Oracle F11.

### Thực thi pytest sơ bộ trong Bước 4

Môi trường thực tế: Windows, Python 3.12.7, NumPy 2.1.3, pytest 9.2.0,
pluggy 1.7.0. Executable:
C:\Users\ADMIN\AppData\Local\Programs\Python\Python312\python.exe.
Tái sử dụng pytest trong thư mục tạm F02, không cài thêm gói hoặc sửa
môi trường dự án. Chạy một lần từ C:\Users\ADMIN\Toán cho ML:

```powershell
$env:PYTHONPATH = 'C:\Users\ADMIN\AppData\Local\Temp\codex-ch1-f02-7dbe8fb02acc4107a9d417920e4fe67b'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
python -B -m pytest -p no:cacheprovider chapters/ch1_linear_algebra/tests/test_is_hermitian.py -v
```

Quan sát: collected 169 items; 169 passed in 0.25s; exit code 0.
Failed/error/skipped: 0. Không có lỗi môi trường hoặc lỗi chương trình
trong lần chạy F11; không dựng lịch sử debug giả. Không chạy lại suite
test F01–F10 hoặc toàn Chương 1. Các test F11 gọi F10 như yêu cầu bổ
sung, không thay thế việc nghiệm thu F10 hoặc Understanding Gate.

| Nhóm (14 hàm test) | Số trường hợp pytest đã chạy |
| --- | ---: |
| REC-09/10/11/12/13/14 và PRES-02, chỉ nhánh Hermitian | 7 |
| Đáp án bổ sung: identity, zero, 1x1, đường chéo/cặp phức | 11 |
| Dtype i/u/f/c và byte order không native, cả True/False | 16 |
| Sáu cặp 4x4, thay đổi mỗi phía | 12 |
| Từng vị trí đường chéo của 4x4 có phần ảo khác 0 | 4 |
| Tiny/subnormal/epsilon còn lưu trên đường chéo và cặp c64/c128 | 2 |
| Signed zero và bảo toàn dấu qua liên hợp scalar | 4 |
| Cực trị i64/u64/float/complex, không trừ hoặc tính magnitude | 4 |
| Nonfinite: 7 cặp dtype/giá trị x 5 vùng/kịch bản | 35 |
| Đường chéo sai không che dữ liệu nonfinite muộn | 2 |
| Object/dtype/shape ngoài miền, gồm REC-15 | 22 |
| Layout/view/read-only/backing trên True/False/error | 18 |
| Nhất quán F10/F11 trên số thực, 7 dtype x 4 mẫu | 28 |
| Phân biệt F10/F11 trên số phức, cặp đáp án độc lập | 4 |
| Tổng | 169 |

169 là số trường hợp pytest sau tham số hóa, không phải số Oracle ID
hoặc số lần gọi hàm. Một số trường hợp có nhiều lời gọi với expected
độc lập. Tất cả 8 nhánh Oracle yêu cầu thực thi PASSED:

- REC-09 True trên [[1,-2,3],[-2,0,4],[3,4,5]].
- REC-10 False trên [[1,2],[3,4]].
- REC-11 True trên [[2,1+2j],[1-2j,-3]].
- REC-12 False trên [[1j,1+1j],[1+1j,2]].
- REC-13 False trên [[2+1j,1+2j],[1-2j,3]], không bỏ đường chéo.
- REC-14 False trên [[2+1j]], không bỏ trường hợp 1x1 không thực.
- REC-15 ValueError trên [[1,0,0],[0,1,0]] theo F11-D01.
- PRES-02 True trên [[2,1],[1,3]], snapshot input nguyên vẹn.

Trong nhóm test phức bổ sung, cặp expected (F10,F11) là (False,True)
cho REC-11, (True,False) cho REC-12/REC-14 và đường chéo [[1j,0],[0,2]].
Không sửa đáp án Oracle hoặc dùng F10 làm nguồn đáp án F11.

### Bảo toàn phạm vi và bàn giao F11

- SHA-256 source F11:
  2DAD01A098051629D11BB2A4C03DD73F2EADA0012216A13F320828E9C11A1DD8
- SHA-256 test F11:
  1B41B20FD682CCFA9F942A63B4FA8E395592833A7D36BB68045E0A4F9567B75E
- Snapshot đầu/cuối lượt: toàn bộ 23 file .py/.md có trước trong chapter
  giữ nguyên hash, gồm 20 source/test F01–F10 và PROMPTS/Spec/Oracle.
  Thao tác ghi chỉ tạo hai file F11 và thêm hồ sơ root PROMPT_LOG.md.
- Gate 1 đủ điều kiện; source GENERATED; 169 ca sơ bộ EXECUTED/PASSED.
  Bước 5 / Understanding Gate PENDING; kiểm chứng chính thức Bước 6
  PENDING sau Gate 2. Không đánh dấu REVIEWED/ACCEPTED, không làm F12.
- Giới hạn: chỉ nhận dạng chính xác trên dữ liệu vuông hữu hạn đã lưu,
  không nhận dạng gần Hermitian hoặc khôi phục sai khác mất do làm tròn.
  Chỉ chạy Python 3.12.7 / NumPy 2.1.3; chưa kiểm chứng mọi runtime hoặc
  ndarray subclass tùy biến. Kiểm thử hữu hạn không thay chứng minh.
- Sinh viên tự xem xét Bước 5: điều kiện liên hợp và tự liên hợp trên
  đường chéo, vì sao i<j đủ cho cặp ngoài chéo, phân biệt Symmetric/
  Hermitian, 1x1 phức, exact comparison/signed zero/subnormal, finite
  validation trước mọi kết luận, bảo toàn input/view/backing khi lỗi,
  và expected độc lập khi đối chiếu với F10.

## CH1-F12 — P01 — 25/11/2026 (Asia/Bangkok)

### Nguồn, Specification Gate và phê duyệt riêng F12

- Công cụ: Codex; không có định danh phiên bản mô hình chính xác để ghi.
- Nguồn đã đọc trong phiên: Master, Common Execution Contract, CH1-F12;
  Spec §5.3.1, §§6–8; Oracle DET-01–DET-14, PROP-04–PROP-05, PRES-03 và
  §9.3; đề giảng viên, tài liệu học phần và flow/RULES.md,
  prompt_templates.md, checklist.md, flow_explanation.md trong ZIP.
- Lượt Gate F12 trước đã dừng tại sáu quyết định còn BLOCKING, chưa
  tạo source/test hoặc chạy pytest, không sửa file. Người dùng nay
  phê duyệt toàn bộ gói A F12-D01–D06, kèm các làm rõ về scalar, dtype
  trung gian và cảnh báo; yêu cầu triển khai chỉ F12.
- Bảng sau là tóm tắt phê duyệt, không phải toàn văn tin nhắn. Không
  tự áp dụng số học F04/F05 hoặc hợp đồng này cho F13/BM01.

| Mã | Hợp đồng riêng F12 | Trạng thái |
| --- | --- | --- |
| F12-D01 | ndarray 2D vuông, chiều dương, dtype i/u/f/c; không chuyển list/tuple hoặc ép dtype input. TypeError cho object/dtype không hỗ trợ; ValueError cho sai số chiều, rỗng hoặc chữ nhật; bảo toàn input. | CONFIRMED |
| F12-D02 | i/u: đổi từng scalar sang Python int trước số học; mọi tích/tổng/hiệu đều Python int, trả Python int chính xác không chặn int64/uint64. f/c: np.result_type(A.dtype,A.dtype), trả NumPy scalar cùng dtype ở mọi cấp, không ndarray 0D/Python float/complex hoặc nâng chính xác; kiểm tra cả trung gian. | CONFIRMED |
| F12-D03 | Cấp 1 trả scalar; cấp 2 hai tích ad,bc rồi hiệu; cấp >=3 khai triển hàng 0, cột tăng dần, minor mới sao chép bằng vòng lặp bỏ đúng hàng 0/cột j và giữ thứ tự. Dấu (-1)^j, không bỏ hệ số 0. Không khử hoặc determinant thư viện. | CONFIRMED |
| F12-D04 | f/c giữ dtype tính toán; accumulator 0 cùng dtype; term=coefficient*det(minor), cộng/trừ theo cột chẵn/lẻ tăng dần; không cộng bù/đổi nhóm hoặc làm tròn gần 0 thành 0. Test dtype và hành vi trung gian. | CONFIRMED |
| F12-D05 | Input có NaN/Infinity báo ValueError trước tính. Với input hữu hạn nhưng số học phát sinh overflow/invalid/underflow: giữ kết quả thực tế, np.errstate(all="warn") cục bộ và phục hồi cấu hình; không che cảnh báo hoặc sửa nonfinite. Không ép mọi underflow phải cảnh báo. | CONFIRMED |
| F12-D06 | Chỉ cấp 1..8; cấp >8 ValueError trước đệ quy. Giới hạn riêng F12, không chốt F13/BM01 hoặc hứa thời gian cấp 8. | CONFIRMED |

Gate 1 đủ điều kiện, không còn PROPOSED/BLOCKING. Không sửa source/test
F01–F11, Spec hoặc đáp án Oracle. Không làm F13 hoặc benchmark BM01.

### Định nghĩa, thuật toán và kế hoạch trước khi sinh mã

- Chỉ số từ 0: det(A)=sum_j (-1)^j*A[0,j]*det(M_0j), trong đó minor
  bỏ hàng 0 và cột j, giữ thứ tự phần tử. Cấp 1 trả a; cấp 2 ad-bc.
  Với DET-03, ba hạng tử -18,-2,+57 cho tổng 37. Định thức 0 là kết
  quả hợp lệ, không ngoại lệ; số nhỏ khác 0 không bị ép thành 0.
- Giả mã: validate object/ndim/dtype/positive/square/size/finite; chọn
  scalar_type=int cho nguyên hoặc dtype.type cho f/c. Helper đệ quy:
  cấp 1 trả scalar_type(a); cấp 2 cast bốn scalar, tính hai tích rồi
  hiệu. Cấp lớn hơn: total=scalar_type(0), với từng j tạo minor mới
  bằng vòng lặp, gọi helper, tính coefficient*minor_det, cộng/trừ term
  theo chẵn/lẻ. Không skip hệ số 0 hoặc nhận dạng tam giác để rút tắt.
- Chỉ nhánh f/c bọc helper trong np.errstate(all="warn"); minor lấy
  các phần tử input hữu hạn nhưng kết quả đệ quy có thể nonfinite và
  phải được lan truyền theo số học, không validate lại như input công khai.
- Tính đúng theo quy nạp cấp: cơ sở đúng định nghĩa; mỗi minor cấp nhỏ
  hơn được tạo đúng và tính đúng theo giả thiết, tổng có dấu đúng công
  thức Laplace. Input/minor chỉ đọc khi số học; phép ghi chỉ trên minor
  mới. Public function không phụ thuộc các hàm F01–F11.
- Số phép toán vô hướng O(n!), giả định chi phí scalar O(1); chi phí
  Python int thực tế còn phụ thuộc số bit. Tạo một minor mỗi lần và
  giữ các minor trên ngăn xếp cho bộ nhớ phụ cực đại O(n^3), độ sâu
  đệ quy O(n). Đầu ra một scalar; int có thể có nhiều bit.
- Kế hoạch Oracle: DET-01 -3, DET-02 -1, DET-03 37; DET-04–08 bằng 0;
  DET-09 -24, DET-10 -6, DET-11 1, DET-12 ValueError, DET-13 -3+1j;
  DET-14 theo delta_may, giữ riêng đáp án hữu tỉ 10^-12. PROP-04 ba
  determinant -2,-2,4; PROP-05 -2,-2,2,6,-2; PRES-03 37/-6 và input
  nguyên vẹn. Các ca đổi hàng không buộc Laplace thực hiện pivot/khử.
- Bổ sung: các cơ sở/identity/diagonal/triangular/singular, cấp 4..8,
  cấp 9 lỗi, sign swap, complex; Python int với kết quả và trung gian
  vượt kiểu input; f16/f32/f64/c64/c128 và byte order; typed arithmetic,
  nonfinite input, cảnh báo/errstate phục hồi và bảo toàn mọi nhánh.
- Kiểm tra thuật toán §9.3 bằng quan sát helper/minor/cây gọi trên dữ
  liệu nhỏ có hệ số 0, đối chiếu các minor cố định và thứ tự giảm cấp;
  quan sát dtype thực tế của các scalar trung gian. Thêm ví dụ số học
  nhạy dtype, và nhánh 0 nhân kết quả minor nonfinite để phát hiện skip.
- Test dùng đáp án tay/Oracle và công thức Leibniz độc lập khi phù hợp,
  không dùng helper Laplace để sinh expected. Dung sai f/c được giải
  thích theo epsilon, cấp, thang các tích và triệt tiêu; DET-14 kiểm
  riêng giá trị máy, không áp ngưỡng suy biến.
- Tại thời điểm ghi kế hoạch: source/test F12 chưa tạo, pytest F12 chưa
  chạy. Bước 5 và kiểm chứng chính thức Bước 6 vẫn PENDING.

### Source/test đã sinh và bằng chứng thuật toán F12

- Tạo chapters/ch1_linear_algebra/src/determinant_laplace.py và
  chapters/ch1_linear_algebra/tests/test_determinant_laplace.py.
- Public function validate toàn bộ input, cấp <=8, chọn Python int cho
  i/u hoặc dtype.type từ np.result_type cho f/c. Chỉ nhánh f/c dùng
  np.errstate(all="warn"). Private helper _laplace thực hiện các cơ sở,
  cấp phát minor bằng np.empty và điền bằng vòng lặp, gọi đệ quy trên
  minor rồi cộng/trừ term theo cột tăng dần, không skip hệ số 0.
- AST/source review: call target chỉ gồm TypeError, ValueError,
  _laplace, isinstance, np.empty, np.errstate, np.isfinite,
  np.result_type, range, scalar_type. Import chỉ numpy/numpy.typing.
  Subscript write duy nhất là minor[source_row-1,target_column]. Không
  ghi A/matrix, không determinant thư viện, khử, gọi F13 hoặc shortcut
  tam giác. Đệ quy thực tế có cấp giảm và cơ sở 1/2; không hard-code
  đáp án Oracle.
- Source/test parse được theo grammar Python 3.10, không dòng >79 ký
  tự; có docstring/type hint và return annotation. Hoàn thiện annotation
  test trước lần pytest đầu tiên, không phải sửa lỗi chương trình sau
  test fail. Chưa chạy runtime 3.10 hoặc đầy đủ lint/type checker.
- Oracle §9.3: test quan sát cây depth-first 4x4 gồm 17 nút trên i64,
  f32,c64, đối chiếu danh sách minor cố định viết tay. Root có hệ số
  đầu bằng 0 nhưng vẫn đủ nhánh. Minor bỏ đúng hàng 0/cột j, giữ thứ
  tự; mọi minor không chia sẻ bộ nhớ với root hoặc node trước đó.
  Spy giữ tham chiếu chỉ để kiểm tra trong test, không có trong source.
- Trace helper trên i8/u64/f16/f32/f64/c64/c128 xác nhận kiểu thực tế
  của a,b,c,d, product_ad, product_bc, result, total, coefficient,
  minor_det, term và giá trị trả về: Python int hoặc đúng NumPy scalar,
  không chỉ kiểm tra dtype cuối sau một phép cast. Trace được phục hồi.
- Test thứ tự tính với ba minor đều bằng 1 và các term large,-large,1
  xác nhận (large-large)+1=1 trên năm dtype; việc nhóm (large+1)-large
  có thể mất đơn vị. DET-03 đối chiếu dấu +,-,+ qua kết quả cố định 37.
- Một test finite float32 có hàng khai triển toàn 0 nhưng minor phát
  sinh NaN do overflow/invalid: kết quả phải NaN vì vẫn tính 0*NaN,
  không trả 0 do bỏ nhánh. Đây là hành vi số học được duyệt, không
  thay đổi định thức toán học của dữ liệu gốc.
- Reference độc lập dùng Leibniz trên permutations và Fraction, không
  Laplace/khử. Với float/complex, Fraction lấy từ đúng thành phần máy
  đã lưu, không từ chuỗi decimal ban đầu. Một số ca nhỏ dùng bound
  8*n^2*eps*S trên sai số L1 phần thực/ảo; S là tổng L1 các tích hoán
  vị chính xác. Bound bảo thủ xét dtype, độ sâu phép tính, thang tích
  và triệt tiêu, chỉ áp dụng các ca nhỏ hữu hạn đã chọn; không phải
  ngưỡng suy biến hoặc cam kết cho mọi ma trận. Ca biểu diễn chính xác
  và Oracle nguyên được kiểm tra chính xác, không dựa vào bound này.
- DET-14 tách Fraction(1,10^12) khỏi delta_may của A[1,1]-1. float64
  lưu sai khác khác 0 và khác delta hữu tỉ ban đầu; f16/f32 làm tròn
  hai phần tử thành bằng nhau. Kết quả kiểm tra chính xác với delta_may
  biểu diễn được, không clamp và không sửa đáp án Oracle.
- Snapshot trong finally so shape/dtype/strides/writeable/raw bytes;
  test view/read-only còn snapshot backing trên nonzero/zero/error.

### Thực thi pytest sơ bộ trong Bước 4

Môi trường quan sát: Windows, Python 3.12.7, NumPy 2.1.3. Tái sử dụng
pytest từ thư mục tạm F02, không cài thêm gói hoặc sửa môi trường dự án.
Executable C:\Users\ADMIN\AppData\Local\Programs\Python\Python312\python.exe.
Chạy một lần từ C:\Users\ADMIN\Toán cho ML:

```powershell
$env:PYTHONPATH = 'C:\Users\ADMIN\AppData\Local\Temp\codex-ch1-f02-7dbe8fb02acc4107a9d417920e4fe67b'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
python -B -m pytest -p no:cacheprovider chapters/ch1_linear_algebra/tests/test_determinant_laplace.py -q -rP
```

Kết quả quan sát: 164 passed in 0.67s; exit code 0.
Failed/error/skipped: 0. Không có lỗi môi trường hoặc test fail. Hai ca
inject RuntimeError vào helper là kiểm thử chủ động phục hồi errstate,
không phải lỗi chương trình hoặc vòng debug thực tế. Không chạy lại
suite F01–F11, F13 hoặc benchmark. 0.67s là toàn bộ suite F12 này, không
phải số đo riêng n=8 hoặc so sánh benchmark.

| Nhóm (20 hàm test) | Số trường hợp pytest đã chạy |
| --- | ---: |
| DET-01–DET-11 và DET-13, đáp án cố định | 12 |
| PROP-04/05 và PRES-03, từng giá trị độc lập | 10 |
| DET-14, dữ liệu lưu f16/f32/f64 | 3 |
| Dtype f16/f32/f64/c64/c128 ở cơ sở 1/2 và cấp 3 | 15 |
| Byte order không native ở cả ba nhánh | 4 |
| Python int, kết quả/trung gian vượt dtype input, uint trả âm | 7 |
| Các cấp 4..8: tam giác, identity, singular | 5 |
| Float/complex đối chiếu Leibniz Fraction độc lập | 5 |
| Dense integer 4x4 và đổi hàng đối chiếu Leibniz | 1 |
| Cây minor 17 nút, thứ tự/ownership/nhánh 0 | 3 |
| Quan sát kiểu thực tế các trung gian | 7 |
| Thứ tự tích lũy nhạy dtype | 5 |
| Overflow/invalid, cảnh báo và errstate phục hồi | 5 |
| Không skip nhánh hệ số 0 có minor nonfinite | 1 |
| Underflow: giữ kết quả, không ép phải cảnh báo | 5 |
| Errstate phục hồi sau exception chủ động | 2 |
| Nonfinite input bị từ chối trước đệ quy | 35 |
| Object/dtype/shape ngoài miền, gồm DET-12 | 20 |
| Cấp 9 bị từ chối trước đệ quy | 1 |
| Layout/view/read-only/backing trên nonzero/zero/error | 18 |
| Tổng | 164 |

164 là số trường hợp pytest sau tham số hóa, không phải số Oracle ID
hoặc số lời gọi. Các ca byte order, dtype trace, minor, Fraction và
underflow có thể bao gồm nhiều phép gọi/kiểm tra. Số lượng test không
thay thế bằng chứng thuật toán §9.3 nêu trên.

Các cảnh báo số học được test ghi nhận thực tế (không bị source che):

- Năm ca overflow/invalid f16/f32/f64/c64/c128: mỗi ca 3 RuntimeWarning,
  gồm 2 "overflow encountered in scalar multiply" và 1 "invalid value
  encountered in scalar subtract"; kết quả NaN cùng dtype.
- Ca hệ số 0/minor nonfinite: 3 RuntimeWarning, kết quả NaN.
- Năm ca underflow: mỗi ca quan sát 1 RuntimeWarning và kết quả 0. Test
  cho phép 0 cảnh báo nếu runtime khác không bảo đảm phát cảnh báo.
- Tổng 23 RuntimeWarning dự kiến được ghi nhận/capture trong test; không
  có cảnh báo ngoài kỳ vọng được pytest báo lại. Capture phục vụ kiểm
  chứng và in bằng chứng qua -rP, không phải source đặt ignore/filter.
- Các ca gọi dưới np.errstate(all="raise") vẫn phát cảnh báo theo chính
  sách cục bộ rồi khôi phục trạng thái raise. Exception helper được
  kiểm dưới caller policy raise/ignore, cấu hình đều phục hồi.

Tất cả 17 Oracle ID yêu cầu đã được đối chiếu riêng nhánh Laplace:
DET-01–DET-14 (DET-12 ValueError, DET-14 theo dữ liệu máy), PROP-04,
PROP-05, PRES-03. Các giá trị cố định giữ nguyên như kế hoạch. PRES-03
G=37, P=-6 và cả hai input nguyên vẹn. Không tuyên bố thực thi nhánh
khử của các ID này hoặc BM-01–BM-06.

### Bảo toàn phạm vi và bàn giao F12

- SHA-256 source F12:
  8AD1F34B8AB2BE26273E8A46BD3EE5181C803533296BA32747CF35F8258782DF
- SHA-256 test F12:
  177EBB56403937639AF64FBCE7DB82BC52307DD8BC789727BD3C49E053487134
- Snapshot đầu/cuối lượt: toàn bộ 25 file .py/.md có trước trong chapter
  giữ nguyên hash, gồm 22 source/test F01–F11 và PROMPTS/Spec/Oracle.
  Thao tác ghi chỉ tạo hai file F12 và thêm hồ sơ root PROMPT_LOG.md.
- Gate 1 đủ điều kiện; source GENERATED; 164 ca sơ bộ EXECUTED/PASSED.
  Bước 5 / Understanding Gate PENDING; kiểm chứng chính thức Bước 6
  PENDING sau Gate 2. Không REVIEWED/ACCEPTED, không làm F13/BM01.
- Giới hạn: cấp 1..8, tăng trưởng giai thừa; Python int có chi phí theo
  bit; float/complex có thể triệt tiêu, tràn, underflow hoặc tạo NaN
  từ input hữu hạn. Không ngưỡng suy biến, không khôi phục dữ liệu đã
  mất do làm tròn. Chỉ chạy Python 3.12.7 / NumPy 2.1.3, chưa kiểm
  chứng mọi runtime hoặc subclass tùy biến. Không có benchmark n=8.
- Sinh viên tự xem xét Bước 5: chỉ số minor và dấu, đệ quy giảm cấp,
  cơ sở 1/2, không skip 0, Python int so với NumPy scalar và kiểu trung
  gian, thứ tự tích lũy, errstate/cảnh báo, DET-14 theo dữ liệu máy,
  bảo toàn input, và sự độc lập giữa Laplace và reference Leibniz.

## CH1-F13 — P01 — 25/11/2026 (Asia/Bangkok)

### Nguồn và phê duyệt riêng F13

- Công cụ: Codex; không có định danh phiên bản mô hình chính xác để ghi.
- Nguồn: Master/Common Execution Contract/CH1-F13; Spec §5.3.2, §§6–8;
  Oracle DET-01–DET-14, PROP-04/05, PRES-03 và §9.3; đề giảng viên,
  tài liệu học phần và bốn tài liệu flow trong ZIP đã đọc trong phiên.
- Gate trước dừng tại sáu quyết định còn BLOCKING, không tạo code/test
  F13, không chạy pytest hoặc sửa file. Người dùng nay phê duyệt toàn bộ
  gói A với làm rõ pivot phức, trạng thái số học và kiểm tra trung gian.
- Phê duyệt nằm trong attachment do người dùng chỉ định là yêu cầu:
  C:\Users\ADMIN\.codex\attachments\a28ece57-0b08-4c6d-b6b4-48145b2a4045\Văn bản đã dán.txt.
  Bảng sau tóm tắt quyết định, không phải toàn văn tin nhắn.

| Mã | Hợp đồng riêng F13 | Trạng thái |
| --- | --- | --- |
| F13-D01 | ndarray 2D vuông, chiều dương, dtype i/u/f/c; không chuyển list/tuple hoặc dtype không hỗ trợ. TypeError cho object/dtype; ValueError cho ndim/rỗng/chữ nhật. Không giới hạn cấp cố định, không áp n<=8 từ F12. Bảo toàn mọi input. | CONFIRMED |
| F13-D02 | i/u đổi scalar thành int rồi khử với Fraction, tự chọn pivot/đổi hàng/khử, trả Python int chính xác không chặn int64/uint64. f làm việc/trả NumPy scalar np.result_type(A.dtype,np.float64); c dùng np.result_type(A.dtype,np.complex128), gồm cấp 1/zero, không ndarray 0D. | CONFIRMED |
| F13-D03 | Partial pivoting hàng, lớn nhất về độ lớn, hòa lấy hàng nhỏ nhất; pivot zero so chính xác trên giá trị, không dựa vào magnitude đã làm tròn. Cột hoạt động toàn zero trả zero đúng kiểu. Fraction so độ lớn chính xác, không qua float. Complex chuẩn hóa thành phần theo thang chung của cột trước khi so độ lớn, tránh norm overflow giả. | CONFIRMED |
| F13-D04 | Không chuẩn hóa hàng pivot; j tăng dần, đổi toàn hàng và tăng swaps; i>j tính factor=U[i,j]/U[j,j]; k=j+1..n-1 tính product rồi hiệu riêng; sau đó U[i,j]=0. Thực hiện cả khi factor=0, giữ dtype/thứ tự, không khử/LU thư viện. | CONFIRMED |
| F13-D05 | Sau khử tích khởi tạo 1 đúng kiểu, nhân diagonal tăng dần, đổi dấu cuối nếu swaps lẻ. Không hệ số bù do không scale hàng. Nhánh nguyên trả int sau tính Fraction. Kiểm riêng một/hai swaps. | CONFIRMED |
| F13-D06 | Full finite input validation, NaN/Infinity input ValueError. f/c dùng cục bộ errstate(over/invalid/divide="raise",under="warn"), phục hồi mọi nhánh. Trung gian/kết quả nonfinite FloatingPointError, không coi là suy biến hoặc sửa về 0. Underflow có thể tạo zero, không ép cảnh báo; zero máy không chứng minh suy biến toán học. | CONFIRMED |

Gate 1 đủ điều kiện; không còn PROPOSED/BLOCKING. Chỉ tạo F13 và test,
ghi nhật ký; giữ code/test F01–F12 (gồm bản sửa tương thích F12), Oracle
và Spec. Không triển khai F14 hoặc benchmark BM01.

### Định nghĩa, thuật toán và kế hoạch trước khi sinh mã

- Với pivot khác 0, Ri<-Ri-(Uij/Ujj)Rj giữ định thức. Đổi hàng đảo dấu.
  Khi U tam giác và có q swaps, det(A)=(-1)^q*product_i Uii vì không
  scale hàng. Một phần cột hoạt động toàn 0 cho định thức máy 0.
- Giả mã: validate toàn bộ input; tạo bản Fraction từ int hoặc ndarray
  dtype làm việc; j tăng dần tìm max pivot, kiểm zero giá trị chính xác,
  đổi hàng nếu cần; i>j tính factor, k>j tính tích rồi hiệu, set Uij=0.
  Sau khử, tích diagonal theo thứ tự rồi hiệu chỉnh parity swaps.
- Pivot integer so abs(Fraction) chính xác. Numeric real so abs scalar.
  Numeric complex lấy scale=max(|Re|,|Im|) trên cột; so hypot(Re/scale,
  Im/scale), không abs(complex) hoặc bình phương trực tiếp. Zero quyết
  định bằng value!=0 trước score; strict > giữ hàng đầu khi hòa điểm.
- Kiểm finite trên factor, product/update, score và tích/kết quả trước
  khi cho ra kết luận. Không skip factor=0; không thay công thức chia
  scalar bằng một thuật toán chia khác chưa được duyệt.
- Probe NumPy 2.1.3 chuẩn bị test: ngay cả 0 hoặc 1 chia scalar
  complex(1.7e308,1.7e308) có thể FloatingPointError overflow. Đây là
  giới hạn phép chia thực tế, chưa phải chạy F13, và khác overflow giả
  khi chọn norm pivot mà hợp đồng yêu cầu tránh. D06 cho phép báo lỗi
  dù thương/định thức toán học có thể hữu hạn; không đổi sang số 0.
- Tính đúng theo bất biến biến đổi hàng và dấu; tìm đủ cột trước zero.
  Thời gian O(n^3) phép toán vô hướng, storage O(n^2); Fraction có thêm
  chi phí số bit, không cam kết thời gian thực tế hoặc benchmark.
- Oracle kế hoạch: DET-01 -3, 02 -1, 03 37, 04–08 zero, 09 -24,
  10 -6 với một swap, 11 +1 với hai swaps, 12 ValueError, 13 -3+1j,
  14 theo delta_may. PROP-04 -2/-2/4, PROP-05 -2/-2/2/6/-2;
  PRES-03 G=37 và P=-6, input nguyên vẹn, chỉ nhánh F13.
- Test thêm 1x1/identity/zero/triangular, cấp >8, nhiều swaps; Fraction
  trung gian và int64/uint64 lớn, dtype, pivot tie/nonzero tiny, complex
  lớn và normalization, arithmetic errors/underflow/errstate, input lỗi,
  view/read-only và bảo toàn trên lỗi. Bằng chứng trace trạng thái khử,
  dtype, parity và thứ tự phép tính bổ sung cho các đáp án độc lập.
- Reference độc lập theo Oracle/Leibniz; F12/NumPy chỉ đối chiếu bổ sung.
  Không yêu cầu floating bitwise bằng nhau; tolerance theo dtype làm
  việc, số bước, thang đo/triệt tiêu, DET-14 tách tham chiếu dữ liệu máy.
- Tại thời điểm ghi kế hoạch: chưa tạo source/test F13, chưa chạy pytest.
  Bước 5 và kiểm chứng chính thức Bước 6 vẫn PENDING.

### Source/test đã sinh và kiểm tra phương pháp F13

- Tạo chapters/ch1_linear_algebra/src/determinant_elimination.py và
  chapters/ch1_linear_algebra/tests/test_determinant_elimination.py.
- Source có public validation/copy và các helper riêng cho Fraction,
  numeric, chọn pivot numeric, kiểm finite scalar. Không determinant,
  solve, LU, khử thư viện hoặc F12 trong source. Fraction chỉ cung cấp
  số học vô hướng; các vòng pivot, swap, khử và tích diagonal tự viết.
- AST/source review: import chỉ fractions.Fraction, numpy/numpy.typing;
  phép ghi subscript chỉ vào work/work_numeric, không A. Danh sách work
  Fraction được tạo từng row/value riêng; ndarray numeric cấp phát mới.
  Các row swaps trên dữ liệu riêng, không chia sẻ hàng của input.
- Pivot integer dùng abs(Fraction), tie strict > giữ hàng đầu. Numeric
  real dùng abs scalar, complex dùng scale chung từ thành phần hữu hạn,
  hypot các tỷ số đã chuẩn hóa. Zero quyết định từ value!=0 độc lập
  score; test tiny imag 5e-324 vẫn chọn pivot, hai giá trị phức có norm
  trực tiếp vượt float64 vẫn chọn đúng hàng mà không norm overflow.
- Source/test parse được theo grammar Python 3.10, không dòng >79 ký
  tự, có docstring/type hint và return annotation. Hoàn thiện annotation,
  một dòng docstring và so sánh floating với tolerance trước lần pytest
  đầu tiên; không có vòng sửa lỗi chương trình sau test fail. Chưa chạy
  runtime 3.10 hoặc đầy đủ lint/type checker.
- Test trace dùng names & set(frame.f_locals), giữ tính tương thích đã
  được sửa trong test F12; không sửa lại F12 trong lượt này. Trace được
  phục hồi sau test, observed arithmetic fields có đúng Fraction hoặc
  dtype NumPy làm việc: pivot/factor/product/updated/determinant.
- DET-10: quan sát swaps=1 và U=[[3,4],[0,2]], det=-6; cả factor 0 vẫn
  tạo product/update. DET-11: swaps=2 và U=I3, det=1. Các kiểm tra này
  chạy i64/f32/c64, không chỉ xác nhận scalar cuối.
- DET-03 partial pivoting: swaps=2, U=[[4,1,2],[0,19/4,1/2],
  [0,0,37/19]], det=37. Nhánh Fraction đối chiếu đúng ma trận hữu tỉ;
  numeric dùng tolerance 32*n*eps_work cho các giá trị khác 0, zero
  dưới chéo đối chiếu đúng zero. Trạng thái này khác pivot mẫu H-02
  nhưng đúng chiến lược riêng được duyệt; không chuẩn hóa hàng pivot.
- Nhánh Fraction quan sát factor 2/5 và N/(N+1) với N=2^63, chọn pivot
  N+1 chính xác thay vì chuyển qua float. Kết quả int có thể vượt
  int64/uint64; dtype unsigned vẫn cho định thức âm khi phù hợp.
- Test nhiều swaps dùng ma trận hoán vị vòng ở cấp 1/2/3/4/5/9, đáp án
  độc lập (-1)^(n-1), gồm i64/f32/c64. Cấp 9 hợp lệ, không áp cap F12.
- Reference độc lập theo giá trị Oracle, tính tay hoặc Leibniz Fraction
  trên giá trị máy; float/complex chọn ví dụ nhỏ well-scaled và bound
  64*n^2*eps_work*S (S tổng L1 các tích hoán vị chính xác) để xét dtype,
  số bước, scale/triệt tiêu. Đây là allowance bảo thủ cho ca đã chọn,
  không ngưỡng pivot/suy biến hoặc sai số bảo đảm phổ quát. Các ca
  đơn giản dùng rtol theo số bước/epsilon, các ca nguyên đối chiếu exact.
- F12 và NumPy chỉ dùng test bổ sung trên G hoặc G có a00=2+1j, với
  đáp án tay 37 hoặc 37-9j trước khi so hai phương pháp. Source F13
  không phụ thuộc F12, và test F12 không được chạy trong suite F13.
- DET-14 kiểm Fraction của delta_may trước khi gọi: f16/f32/c64 đã mất
  gap nên trả zero đúng kiểu làm việc; f64/c128 giữ gap, trả delta_may
  không clamp. Không đổi đáp án hữu tỉ gốc 10^-12 hoặc file Oracle.
- Underflow test dùng reference hữu tỉ khác 0 trên input đã lưu nhưng
  phép khử hoặc tích diagonal tạo zero máy; xác nhận giới hạn số học,
  không coi là chứng minh suy biến. Test tiny pivot khác 0 vẫn trả tiny.
- Giá trị numeric không hữu hạn được inject vào work phải báo FPE,
  không trả zero. Các ca inject phép overflow/invalid/divide hoặc
  RuntimeError chỉ nhằm kiểm chính sách và phục hồi errstate, không
  được ghi thành lỗi chương trình hoặc lịch sử debug thực tế.
- Snapshot trong finally so shape/dtype/strides/writeable/raw bytes;
  view/read-only có backing snapshot ở nonzero/zero/input-error/
  arithmetic-error. Error số học sau khi đã khử vẫn bảo toàn caller.

### Thực thi pytest sơ bộ trong Bước 4

Môi trường quan sát: Windows, Python 3.12.7, NumPy 2.1.3, pytest 9.2.0,
pluggy 1.7.0. Tái sử dụng pytest tạm F02, không cài thêm gói hoặc sửa
môi trường dự án. Executable:
C:\Users\ADMIN\AppData\Local\Programs\Python\Python312\python.exe.
Chạy một lần từ C:\Users\ADMIN\Toán cho ML:

```powershell
$env:PYTHONPATH = 'C:\Users\ADMIN\AppData\Local\Temp\codex-ch1-f02-7dbe8fb02acc4107a9d417920e4fe67b'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
python -B -m pytest -p no:cacheprovider chapters/ch1_linear_algebra/tests/test_determinant_elimination.py -q -rP
```

Kết quả thực tế: 223 passed, 1 warning in 0.62s; exit code 0.
Failed/error/skipped: 0. Không có lỗi môi trường hoặc test fail, không
cần vòng debug/sửa source sau pytest. Đã kiểm tra lại inventory mark
parametrize bằng import/read-only: 25 hàm test, tổng 223 trường hợp,
khớp số chạy thực tế; không chạy suite thêm lần nữa.

| Nhóm (25 hàm test) | Số trường hợp pytest đã chạy |
| --- | ---: |
| DET-01–DET-11 và DET-13, đáp án độc lập | 12 |
| PROP-04/05 và PRES-03, từng giá trị cố định | 10 |
| DET-14: dữ liệu máy f16/f32/f64/c64/c128 | 5 |
| Dtype i/u/f/c và byte order: cấp 1/nonzero/zero | 45 |
| Số nguyên lớn, âm từ unsigned, kết quả vượt fixed-width | 6 |
| Trace swaps/U/trung gian trên DET-10/11/03 | 9 |
| Fraction factor, pivot nguyên lớn, tie integer/real | 3 |
| Pivot phức chuẩn hóa, zero/tiny và 1x1 cực trị | 6 |
| Hoán vị nhiều swaps, cấp 9, identity/triangular/zero | 21 |
| Leibniz độc lập, row swap và F12/NumPy bổ sung | 8 |
| Errstate phục hồi sau return nonzero/zero | 4 |
| Overflow thật ở update/diagonal và thứ tự tích | 5 |
| Underflow zero máy, tiny pivot không bị bỏ | 3 |
| Fault injection chính sách/exception/nonfinite work | 7 |
| Nonfinite input bị từ chối trước khử | 35 |
| Input ngoài miền, gồm DET-12 | 20 |
| View/layout/read-only/backing trên bốn nhánh | 24 |
| Tổng | 223 |

223 là số trường hợp pytest, không phải Oracle ID hoặc số lời gọi.
Nhiều ca có nhiều lời gọi hoặc quan sát trung gian. Không dùng số lượng
đạt thay cho bằng chứng thuật toán và reference độc lập nêu trên.

Cảnh báo và ngoại lệ quan sát:

- Pytest summary có 1 RuntimeWarning: "underflow encountered in scalar
  divide" ở factor của test diagonal-product-c16. Source giữ cảnh báo
  underflow theo D06; sau đó test nhận FloatingPointError overflow khi
  nhân diagonal như dự kiến. Không sửa source để che cảnh báo này.
- Hai ca underflow (pivot và determinant) mỗi ca ghi nhận thêm 1
  RuntimeWarning bằng warnings.catch_warnings và in bằng -rP; kết quả
  máy 0 mặc dù Fraction reference khác 0. Không bắt buộc số cảnh báo
  này trên runtime khác.
- Tổng 3 RuntimeWarning được quan sát: 1 trong pytest warning summary,
  2 do test capture. Không đặt ignore cảnh báo trong source. Các ca
  caller all="ignore" chứng minh local policy vẫn raise over/invalid/
  divide và phục hồi caller policy; caller all="raise" vẫn under="warn"
  trong F13 rồi được phục hồi khi return/exception.
- Các FPE dự kiến từ overflow, phép tính inject invalid/divide và
  finite guard được pytest.raises xác nhận, không phải test failure.

Đã đối chiếu đủ 17 Oracle ID, chỉ nhánh F13: DET-01–DET-14, PROP-04,
PROP-05, PRES-03. Các giá trị như kế hoạch; DET-10/11 có bằng chứng
quá trình một/hai swaps; PRES-03 G=37, P=-6 và input nguyên vẹn. Không
sửa đáp án hoặc tuyên bố thực thi benchmark BM-01–BM-06.

### Bảo toàn phạm vi và bàn giao F13

- SHA-256 source F13:
  4E9CB8038D16E89F1A439D7EB4A01B2D69CA16B0109C40CD246A68541B00C06D
- SHA-256 test F13:
  E39C56D23044B6A3FB192B8984CA6CEBC577EBE6DF6D7308F7AF350FB41B9044
- Snapshot đầu/cuối lượt: toàn bộ 27 file .py/.md có trước trong chapter
  giữ nguyên hash, gồm 24 source/test F01–F12 và PROMPTS/Spec/Oracle.
  Hash test F12 hiện tại (bản sửa compatibility) vẫn là:
  F67F7C76B6A7FFDAB23BCAA7E0F7F45C39A2FDF23A26C99F4899F6A4B35D9DD0.
  Thao tác ghi chỉ tạo hai file F13 và thêm root PROMPT_LOG.md.
- Gate 1 đủ điều kiện; source GENERATED; 223 ca sơ bộ EXECUTED/PASSED.
  Bước 5 / Understanding Gate PENDING; kiểm chứng chính thức Bước 6
  PENDING sau Gate 2. Không REVIEWED/ACCEPTED, không làm F14/BM01.
- Giới hạn: Fraction có chi phí số bit; numeric có rounding/cancellation,
  underflow có thể tạo zero, overflow/invalid có thể báo FPE dù định
  thức toán học hữu hạn. Normalized pivot norm không loại bỏ giới hạn
  phép chia phức NumPy đã probe. Không epsilon/clamp để phân loại suy
  biến; không khôi phục gap đã mất trong input. Chỉ chạy Python 3.12.7 /
  NumPy 2.1.3, chưa kiểm chứng mọi runtime/subclass. Không benchmark.
- Sinh viên tự xem xét Bước 5: chọn/tie/zero pivot, Fraction và dtype
  làm việc, normalized complex scores, bất biến row operations và dấu
  swaps, không chuẩn hóa hoặc skip zero factor, thứ tự update/product,
  DET-14/underflow không chứng minh suy biến, finite guard/errstate,
  bảo toàn working storage và độc lập của đáp án kiểm thử.

## CH1-F14 — P01 — 25/11/2026 (Asia/Bangkok)

### Nguồn và phê duyệt riêng F14

- Công cụ: Codex; không có định danh phiên bản mô hình chính xác để ghi.
- Nguồn đã đọc trong phiên: Master/Common Execution Contract/CH1-F14;
  Spec §5.4, §§6–8; Oracle RNK-01–RNK-09, PROP-06, PRES-04, §9.3/H-03;
  đề giảng viên, tài liệu học phần và bốn tài liệu flow trong ZIP.
- Gate trước dừng tại các quyết định PROPOSED/BLOCKING, không tạo code/
  test F14, không chạy pytest hoặc sửa file. Có probe NumPy tham chiếu
  về RNK-08/diag(1,1e-20), không phải test F14 hoặc triển khai rank.
- Người dùng nay phê duyệt toàn bộ gói A F14-D01–D06, không chọn B/C,
  trong attachment được xác định là yêu cầu của người dùng:
  C:\Users\ADMIN\.codex\attachments\0ed55842-43b8-4a56-96eb-a4145f76d9a8\Văn bản đã dán.txt.
  Bảng sau tóm tắt trung thực phê duyệt, không phải toàn văn tin nhắn.

| Mã | Hợp đồng riêng F14 | Trạng thái |
| --- | --- | --- |
| F14-D01 | ndarray 2D chiều dương, i/u/f/c, vuông hoặc chữ nhật; không chuyển list/tuple/dtype không hỗ trợ. Python int trong [0,min(m,n)]. TypeError cho object/dtype; ValueError cho ndim/rỗng. Không cap F12. | CONFIRMED |
| F14-D02 | i/u đổi scalar sang int, khử Fraction cho hạng đại số chính xác. f dùng np.result_type(A.dtype,np.float64), c dùng np.result_type(A.dtype,np.complex128). Dữ liệu làm việc riêng. | CONFIRMED |
| F14-D03 | Partial pivoting hàng tại (r,c), max magnitude trong r..m-1, tie hàng đầu. Fraction so chính xác không qua float; complex score chuẩn hóa tránh overflow giả. Raw zero kiểm riêng. | CONFIRMED |
| F14-D04 | Zero chính xác trên giá trị lưu, không atol/rtol hoặc clamp residual. Tiny nonzero vẫn pivot. Cùng chính sách tìm pivot/đếm hàng. Nguyên exact; f/c chỉ là hạng quá trình khử máy, không cam kết luôn bằng hạng đại số hoặc SVD NumPy. | CONFIRMED |
| F14-D05 | Chỉ biến đổi hàng, không normalize pivot; c tăng dần, thiếu pivot thì giữ r và xét c sau. Có pivot thì swap toàn hàng, factor và product/subtract riêng cho hàng dưới, set ô pivot dưới về 0, kể cả factor 0, tăng r. Sau khử quét đếm hàng khác 0 và đối chiếu pivot counter. | CONFIRMED |
| F14-D06 | Full finite input validation; NaN/Infinity input ValueError. f/c errstate cục bộ over/invalid/divide=raise, under=warn; phục hồi mọi nhánh. Trung gian nonfinite FPE, không coi là bằng chứng thiếu hạng. Underflow có thể tạo zero, không ép cảnh báo; bảo toàn input kể cả lỗi. | CONFIRMED |

Gate 1 đủ điều kiện, không còn BLOCKING. Không tự kế thừa hợp đồng F13;
F14 có tìm pivot từ hàng r độc lập c và hỗ trợ chữ nhật. Giữ code/test
F01–F13, Spec/Oracle; không triển khai F15/F16 hoặc benchmark.

### Định nghĩa và kế hoạch trước khi sinh mã

- Row operations giữ hạng trong số học chính xác. Với E bậc thang,
  rank = số hàng khác 0 = số pivot, trong [0,min(m,n)]. Zero matrix
  rank 0; một hàng/cột khác 0 rank 1; không yêu cầu input vuông.
- Giả mã: validate toàn input; tạo Fraction/numeric copy; r=0, duyệt
  c trái sang phải; tìm pivot trong r..m-1, thiếu thì continue không
  tăng r; có thì swap, khử dưới, set U[i,c]=0 rồi r++. Kết thúc khi
  hết cột hoặc r=m; quét tất cả hàng theo zero exact, kiểm count==r
  và bound rồi trả Python int. Không chỉ đếm hàng input trước khử.
- Source triển khai riêng F14; không gọi determinant F13 hoặc thuật
  toán rank/rút gọn thư viện. Helper pivot numeric nhận cả start_row
  và column, không dùng giả định hàng trụ bằng chỉ số cột của F13.
- Fraction magnitude exact; complex score hypot trên các thành phần
  chia thang chung của cột, raw value !=0 quyết pivot. Numeric factor,
  product, update, score được kiểm finite; quét cuối cũng kiểm finite.
- Tính đúng: mỗi pivot mới sang phải pivot trước, vùng dưới đã khử
  bằng 0; cột bỏ qua có toàn zero trong các hàng còn lại, không làm
  mất pivot ở cột sau. Pivot rows ở đầu, zero rows ở cuối sau hoàn tất;
  quét đếm cuối nhất quán counter. Nhánh máy có sai số row operations,
  nên chỉ bảo đảm ý nghĩa rank theo chính sách máy đã duyệt.
- Thời gian O(m*n*min(m,n)) scalar operations, bộ nhớ phụ O(m*n).
  Fraction có thêm chi phí số bit; không cam kết thời gian hoặc cap.
- Expected Oracle: RNK-01..07 = 0,3,2,2,1,2,2; RNK-08 original exact
  rank 2, dữ liệu máy f32/c64 có thể mất gap còn rank 1; f64/c128 còn
  gap rank 2 theo chính sách. RNK-09 rank 1; PROP-06 W/WT/V rank 2;
  PRES-04 W rank 2 và nguyên vẹn. Không sửa Oracle.
- Kế hoạch test tối thiểu 5 ca, ít nhất hai biên: zero và 1x1/hàng/cột
  đơn; thêm tall/wide, dependent, skip cột trước pivot sau, row swap,
  Fraction intermediate/large integer, complex/tiny, dtype/errors,
  finite guards/errstate, input/view/read-only/backing bảo toàn khi lỗi.
- Quan sát E/pivot counter/count cuối và thứ tự cột trên RNK-03/05/06;
  kiểm REF từ điều kiện độc lập, không dùng hàm cần test sinh expected.
- Probe scalar độc lập trước sinh mã trên NumPy 2.1.3: 1/49 lưu
  0.02040816326530612, nhân 49 cho 0.9999999999999999; residual
  1.1102230246251565e-16. Với [[1,1],[49,49]] exact stored rank 1,
  khử máy dự kiến rank 2; không sửa thuật toán bằng dung sai. Thêm
  ví dụ underflow mất pivot và diag(1,1e-20) để tách rank đại số,
  khử máy và SVD tolerance. NumPy chỉ bổ sung, không oracle duy nhất.
- Tại thời điểm ghi kế hoạch: source/test F14 chưa tạo, pytest F14 chưa
  chạy. Bước 5 và kiểm chứng chính thức Bước 6 vẫn PENDING.

### Source/test đã sinh và bằng chứng thuật toán F14

- Tạo chapters/ch1_linear_algebra/src/matrix_rank.py và
  chapters/ch1_linear_algebra/tests/test_matrix_rank.py.
- Source tách reduction Fraction/numeric và pivot numeric có start_row
  độc lập column. Cột thiếu pivot continue, không tăng pivot_row. Khi
  có pivot thì đổi toàn hàng, khử bên dưới, gán ô dưới pivot bằng zero
  rồi tăng pivot_row. Không normalize, không skip factor zero.
- Sau reduction, _count_nonzero_rows quét mọi scalar của mọi hàng,
  dùng cùng value!=0, numeric scalar còn được kiểm finite. Public kiểm
  count==pivots và [0,min(m,n)] rồi trả count kiểu Python int; mismatch
  là ArithmeticError nội bộ, không âm thầm chọn một counter.
- AST/source review: import chỉ Fraction, numpy/numpy.typing. Không
  np.linalg.matrix_rank, SVD, QR, khử thư viện hoặc gọi F13/F12 trong
  source. Phép ghi chỉ ở work/work_numeric, không A. Fraction rows và
  ndarray numeric được tạo riêng bằng vòng lặp; bảo toàn caller.
- Source/test parse được với grammar Python 3.10, không dòng >79 ký
  tự, có docstring/type hint và return annotation. Hoàn thiện annotation
  và một dòng dài trước lần pytest đầu tiên, không phải vòng debug sau
  failure. Chưa chạy runtime 3.10 hoặc đầy đủ lint/type checker.
- Trace dùng fields & set(frame.f_locals), giữ cách tương thích từ bản
  sửa F12. Quan sát dtype của pivot/factor/product/updated, ownership
  working array, pivot counter, E cuối, và một lần gọi quét hàng sau
  khi reduction đã return trên đúng working object. Trace được phục hồi.
- Kiểm E độc lập bằng cột dẫn đầu tăng nghiêm ngặt, zero rows cuối và
  dưới pivot bằng zero; đối chiếu E/cột dẫn đầu với dữ liệu tay, không
  dùng kết quả F14 để tạo expected của Oracle.
- RNK-03 Fraction partial pivoting: E=[[3,6,10,13],[0,0,1/3,1/3],
  [0,0,0,0]], leading [0,2]; lịch (c,r)=(0,0),(1,1),(2,1),(3,2).
  Chứng minh cột 1 không pivot vẫn giữ r=1 để tìm pivot cột 2.
- RNK-05: leading [1], lịch r theo c là 0,0,1,1; RNK-06: leading
  [0,1], E=[[4,6,8],[0,1,2],[0,0,0]]. Các E này đúng chính sách pivot
  riêng; không buộc trùng chính xác các hàng mẫu H-03.
- Các numeric examples dùng factor nhị phân biểu diễn được cho kiểm
  REF/dtype; một case chỉ có factor zero vẫn quan sát được product và
  updated, không bỏ qua thao tác. Final rows count bằng pivot count.
- Fraction test có factor 2/3,1/3 và 2^63/(2^63+1), chọn đúng pivot
  2^63+1 không qua float. Các ma trận integer lớn có minor -1, rank 2;
  chuyển riêng bản test sang f64 làm mất gap còn stored rank 1, không
  thay cách xử lý input nguyên của source. int64 min/uint64 max hợp lệ.
- Reference độc lập dựa định nghĩa max minor khác 0, tính determinant
  Leibniz bằng Fraction/cặp Fraction cho thành phần phức trên các ma
  trận nhỏ chọn trước. Không dùng khử hoặc F14 để sinh expected. Với
  float/complex, reference đại số này không tự động là expected của
  chính sách khử máy; các test phân biệt rõ hai ý nghĩa.
- RNK-08: đáp án gốc hữu tỉ rank 2 giữ nguyên. f16/f32/c64 mất gap
  trong input nên stored rank 1 và khử máy 1; f64/c128 giữ gap nên
  stored rank 2 và khử máy 2. Kiểm dữ liệu lưu và exact minors trước gọi.
- False pivot: [[1,1],[49,49]] f64 có exact stored rank 1, nhưng
  factor=1/49, product=0.9999999999999999, residual=2^-53 nên E máy có
  hai pivot và F14 trả 2. Nhánh int cùng giá trị trả 1. NumPy mặc định
  trả 1 chỉ là so sánh SVD bổ sung, không dùng để sửa F14 sang dung sai.
- diag(1,1e-20): exact stored rank 2, F14 2, NumPy mặc định 1. Pivot
  f64 nhỏ nhất khác 0 cũng được dùng. Underflow example [[1,tiny],
  [0.5,0]] f64/c128 có minor hữu tỉ khác 0 nhưng product .5*tiny làm
  mất pivot, E máy rank 1; test giữ đây là giới hạn đã duyệt, không
  khẳng định dữ liệu gốc chắc chắn phụ thuộc.
- Numeric final-row scan được inject nonfinite sau leading nonzero để
  kiểm vẫn FPE, không break hàng sớm che lỗi; inject counter sai kiểm
  invariant. Inject over/invalid/divide/RuntimeError chỉ kiểm chính sách
  và phục hồi context, không được gọi là lỗi chương trình/debug thực tế.
- Snapshot trong finally so shape/dtype/strides/writeable/raw bytes;
  view/read-only có backing snapshot trên rank-two/zero/input-error/
  arithmetic-error, gồm nhánh đã khử rồi dừng bằng exception.

### Thực thi pytest sơ bộ trong Bước 4

Môi trường quan sát: Windows, Python 3.12.7, NumPy 2.1.3, pytest 9.2.0,
pluggy 1.7.0. Tái sử dụng pytest tạm F02, không cài thêm gói hoặc sửa
môi trường dự án. Executable:
C:\Users\ADMIN\AppData\Local\Programs\Python\Python312\python.exe.
Chạy một lần từ C:\Users\ADMIN\Toán cho ML:

```powershell
$env:PYTHONPATH = 'C:\Users\ADMIN\AppData\Local\Temp\codex-ch1-f02-7dbe8fb02acc4107a9d417920e4fe67b'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
python -B -m pytest -p no:cacheprovider chapters/ch1_linear_algebra/tests/test_matrix_rank.py -q -rP
```

Kết quả thực tế: 223 passed in 0.34s; exit code 0.
Failed/error/skipped: 0. Không có lỗi môi trường hoặc test fail; không
cần vòng debug/sửa source sau pytest. Inventory mark parametrize bằng
import/read-only sau đó cho 26 hàm test, tổng 223 trường hợp, khớp số
thực thi; không chạy suite thêm lần nữa. Không chạy lại F01–F13/F15/F16.

| Nhóm (26 hàm test) | Số trường hợp pytest đã chạy |
| --- | ---: |
| RNK-01..07/09, RNK-08 nhiều dtype, PROP-06/PRES-04 | 17 |
| Biên/rectangular/hàng/cột đơn, các shape >8 | 17 |
| Dtype i/u/f/c và byte order, Python int trên bốn nhánh | 60 |
| Integer lớn, int64 min/uint64 max, mất hạng khi chuyển float | 3 |
| Trace E, skipped columns, dtype, final row scan | 18 |
| Fraction factors/magnitude và pivot tie | 3 |
| Complex pivot chuẩn hóa/start_row/zero/tiny và 1x1 cực trị | 6 |
| Reference đại số độc lập theo minors | 4 |
| False pivot, SVD threshold khác exact zero, underflow mất pivot | 4 |
| Errstate phục hồi sau return | 4 |
| Overflow thật phải FPE, không là kết quả rank | 2 |
| Fault injection chính sách/exception/nonfinite/counter | 8 |
| Nonfinite input bị từ chối trước reduction | 35 |
| Object/dtype/ndim/rỗng ngoài miền | 18 |
| View/layout/read-only/backing trên bốn nhánh | 24 |
| Tổng | 223 |

223 là số trường hợp pytest, không phải số Oracle ID hoặc số lời gọi.
Con số bằng suite F13 là trùng hợp; lệnh này chỉ chạy file test F14.
Các ca có thể gồm nhiều phép gọi/kiểm tra. Số lượng không thay thế
bằng chứng row reduction, E và expected độc lập nêu trên.

Cảnh báo và ngoại lệ thực tế:

- Hai ca underflow f64/c128 mỗi ca ghi nhận 1 RuntimeWarning trong
  warnings.catch_warnings và in bằng -rP; kết quả rank máy 1 so với
  exact stored rank 2. Không bắt buộc số cảnh báo này trên runtime khác.
- Tổng 2 RuntimeWarning được test ghi nhận. Pytest không có warnings
  summary ngoài các ca đã capture; source không ignore hoặc che cảnh báo.
- Caller all="raise" được override cục bộ under="warn" rồi phục hồi;
  caller all="ignore" vẫn nhận FPE over/invalid/divide theo D06, và
  policy phục hồi khi return/exception, kể cả invariant error.
- Các FPE/ArithmeticError/RuntimeError dự kiến trong pytest.raises là
  kiểm thử đường lỗi, không phải test fail hoặc lỗi môi trường.

Đã đối chiếu đủ 11 Oracle ID: RNK-01–RNK-09, PROP-06, PRES-04. RNK-08
được phân nhánh theo dữ liệu máy như trên; các giá trị còn lại đúng
kế hoạch. PRES-04 W rank 2, shape 3x4 và đủ 12 giá trị giữ nguyên.
Không sửa đáp án hoặc tự gán thêm PRES-06 (thuộc kiểm thử nghịch đảo).

### Bảo toàn phạm vi và bàn giao F14

- SHA-256 source F14:
  341FEE737E4495CBD9BA1915FB69C02BF5CD977ABC099B37B20ED2908CDA19E5
- SHA-256 test F14:
  F352A789F356763B9E517E746BC0991D0A4C5AA6CF8BAB0A6796B0033374CE3F
- Snapshot đầu/cuối lượt: toàn bộ 29 file .py/.md có trước trong chapter
  giữ nguyên hash, gồm 26 source/test F01–F13 và ba tài liệu
  PROMPTS/Spec/Oracle. Thao tác ghi chỉ tạo hai file F14 và
  thêm root PROMPT_LOG.md; không chạm code/test F01–F13 hoặc Oracle.
- Gate 1 đủ điều kiện; source GENERATED; 223 ca sơ bộ EXECUTED/PASSED.
  Bước 5 / Understanding Gate PENDING; kiểm chứng chính thức Bước 6
  PENDING sau Gate 2. Không REVIEWED/ACCEPTED, không làm F15/F16.
- Giới hạn: Fraction tốn chi phí số bit; numeric có thể tạo pivot giả
  do rounding hoặc mất pivot do underflow/cancellation, có thể FPE dù
  hạng đại số tồn tại. Không mặc định bằng hạng đại số hoặc NumPy SVD,
  không ngưỡng/clamp. Chỉ chạy Python 3.12.7 / NumPy 2.1.3, chưa kiểm
  chứng mọi runtime/subclass. Không có benchmark.
- Sinh viên tự xem xét Bước 5: hàng trụ độc lập cột, continue thiếu
  pivot, row operations/partial pivoting, Fraction và dtype làm việc,
  E trước khi đếm, hai counters, zero policy/giới hạn rank máy, finite
  guards/errstate và bảo toàn input; phân biệt reference minors với
  phép so sánh NumPy chỉ bổ sung.

## CH1-F15 — P01 — 25/11/2026 (Asia/Bangkok)

### Nguồn và phê duyệt riêng F15

- Công cụ: Codex; không có định danh phiên bản mô hình chính xác để ghi.
- Nguồn đã đọc: Master/Common Execution Contract/CH1-F15; Spec §5.5.1,
  §§6–8; Oracle INV-01–INV-11, PRES-05/06, §9.3/H-04/H-05; đề giảng viên,
  tài liệu học phần và bốn tài liệu flow trong ZIP đã đọc trong phiên.
- Gate trước dừng tại bảy quyết định PROPOSED/BLOCKING, không tạo
  source/test F15, không chạy pytest hoặc sửa file. Người dùng nay
  phê duyệt toàn bộ gói A và làm rõ trình tự, kiểu, ownership, cảnh báo
  và tiêu chí kiểm chứng trong attachment được xác định là yêu cầu:
  C:\Users\ADMIN\.codex\attachments\05a978f8-8ae8-4e12-973c-b829085d3e35\Văn bản đã dán.txt.
  Bảng dưới tóm tắt trung thực phê duyệt, không phải toàn văn tin nhắn.

| Mã | Hợp đồng riêng F15 | Trạng thái |
| --- | --- | --- |
| F15-D01 | ndarray 2D vuông, chiều dương, i/u/f/c, không chuyển list/tuple/dtype không hỗ trợ. TypeError object/dtype; ValueError ndim/rỗng/chữ nhật. Không cap F12; bảo toàn mọi input. | CONFIRMED |
| F15-D02 | i/u đổi scalar sang int rồi dùng Fraction toàn bộ GJ, trả ndarray mới (n,n) object, mọi ô Fraction kể cả 0/1, không chuyển float. f/c dùng result_type(A.dtype,float64/complex128), trả ndarray cùng dtype làm việc. Output không share input/augmented. Không sửa F03/F04 để hỗ trợ Fraction. | CONFIRMED |
| F15-D03 | Partial pivoting hàng, max magnitude, tie hàng đầu, Fraction exact; complex score chuẩn hóa tránh norm overflow giả. Raw pivot zero exact, không tolerance, tiny khác 0 vẫn dùng. | CONFIRMED |
| F15-D04 | Thiếu pivot báo np.linalg.LinAlgError trước chia; Fraction là kết luận exact; numeric ghi rõ working-precision zero pivot, không chứng nhận suy biến tuyệt đối. FPE không bị đổi thành LinAlgError. | CONFIRMED |
| F15-D05 | Augmented [A|I] tạo bằng loops; forward columns tăng, swap toàn hàng, lưu factor rồi nhân/trừ riêng trên toàn 2n cột, set ô triệt=0, kể cả factor 0. Sau forward, backward columns giảm; lưu pivot rồi chia từng ô toàn hàng, set pivot=1, khử các hàng trên tăng dần trên toàn hàng. Chỉ set các vị trí mục tiêu 0/1, không clamp residual khác; trích B bằng loops vào output riêng. | CONFIRMED |
| F15-D06 | Full finite input validation; NaN/Infinity input ValueError. Numeric errstate cục bộ over/invalid/divide=raise, under=warn, phục hồi mọi nhánh; nonfinite intermediate/result FPE. Underflow có thể zero, không ép cảnh báo; không coi arithmetic error là suy biến. | CONFIRMED |
| F15-D07 | Fraction entries/reference và cả hai tích exact, verification dùng Fraction không float. Numeric kiểm hai tích, rho L/R <=32*n*eps trên ca nhỏ chọn rõ, denominator ||A||inf*||B||inf+1; đối chiếu independent reference/forward error theo 32*n*eps*max(1,kappa_inf). Không universal guarantee hoặc chỉ dựa dư nhỏ khi ill-conditioned; tránh norm overflow giả bằng ca scale phù hợp; NumPy chỉ test, không F13/F14 trong source. | CONFIRMED |

Gate 1 đủ điều kiện; không còn BLOCKING. Giữ source/test F01–F14,
Spec/Oracle; không làm F16/BM01. Fraction output không tự mở rộng miền
input object hoặc thay hợp đồng các hàm trước.

### Định nghĩa, thuật toán và kế hoạch trước khi sinh mã

- Row operations trên toàn augmented giữ invariant [P*A|P]. Forward
  tạo triangular left block, backward normalize và eliminate above
  đưa left block thành I, khi đó right=P=A^-1. Hai giai đoạn bắt buộc
  theo Spec, không thay bằng one-pass hoặc inverse library dù output
  tương đương. Thiếu pivot dừng trước chia; input caller chỉ đọc.
- Khởi tạo n x 2n bằng loops, left A đã chuyển scalar theo D02, right
  identity đúng scalar type. Forward j tăng, pivot candidates j..n-1,
  swap toàn 2n ô, factor lưu trước update từng row, từng k=0..2n-1.
  Backward j giảm, pivot lưu trước divide từng k, rồi i=0..j-1 khử
  với factor đã lưu. Scalar product/subtract tách riêng, không skip 0.
  Chỉ gán ô triệt=0/pivot normalized=1. Copy right block ra ndarray mới.
- Integer augmented có thể là ndarray object nội bộ toàn Fraction;
  public input object vẫn không hợp lệ. Numeric augmented dtype như
  phê duyệt, kiểm finite các scalar quan trọng trong pivot/divide/
  multiply/subtract/extract. Local errstate không đụng cấu hình caller.
- Thời gian O(n^3) scalar ops, auxiliary O(n^2) cho augmented/output;
  Fraction thêm bit-length cost, không cam kết thời gian hoặc cap.
- Oracle kế hoạch: INV-01 [[1,-1],[-1,2]], INV-02 (1/5)*[[-5,-5,5],
  [6,2,-3],[-2,1,1]], INV-03 I3, INV-04 diag(1/2,-1/4,2), INV-05
  [[-2/3,1/3],[1/2,0]], INV-06/09 LinAlgError, INV-07 ValueError,
  INV-08 [[-1/2]], INV-10 (1/(-3+i))*[[1+i,-1],[-2,i]], INV-11 theo
  delta_may nhưng giữ reference hữu tỉ gốc. PRES-05 K inverse exact;
  PRES-06 S báo singular sau đã forward updates, input nguyên vẹn.
  Không có mã PROP inverse riêng trong PROP-01..06; hai tích theo INV/H.
- Test ít nhất 5 ca với ít nhất hai biên: 1x1, identity/singular; thêm
  diagonal/triangular, swaps toàn hai khối, Fraction entries/all 0/1,
  large integers, dtype/native order, complex/large norm/tiny pivot,
  numeric overflow/invalid/underflow/working zero, errstate, shape/dtype
  errors, view/read-only/input preservation, output no-sharing cả aug.
- Bằng chứng thuật toán: observe initial/forward/backward augmented,
  phase order, pivot choices, full-row scalar types/columns, normalize
  sau forward, thiếu pivot trước backward, và extraction độc lập.
- Fraction test dùng reference tay và object Fraction products exact.
  Numeric test dùng independent reference (machine rational khi INV-11),
  hai residual chuẩn hóa và forward error/condition như D07; không
  auto coi residual nhỏ là đủ khi condition làm bound mất ý nghĩa.
- Tại thời điểm ghi kế hoạch: chưa tạo source/test F15, chưa chạy pytest.
  Bước 5 và kiểm chứng chính thức Bước 6 vẫn PENDING.

### Kết quả sinh mã và kiểm chứng sơ bộ F15

Đã tạo riêng hai file, không tái sử dụng F13/F14 làm nghịch đảo:

- chapters/ch1_linear_algebra/src/inverse_gauss_jordan.py
- chapters/ch1_linear_algebra/tests/test_inverse_gauss_jordan.py

Source thực hiện đúng hai giai đoạn. Các helper nội bộ chỉ phục vụ F15:
validation, finite guard, chọn pivot, khử xuôi, khử ngược và cấp phát/
trích xuất augmented. Integer chuyển scalar int rồi Fraction; mọi ô
augmented và kết quả object là Fraction. Numeric dùng đúng result_type
float64/complex128 theo loại đầu vào, giữ dtype đó trong các phép tính.
Source chỉ đọc A, ghi subscript vào augmented/inverse riêng biệt.

Kiểm tra tĩnh AST: không có MatMult hoặc lời gọi inverse/solve/det/
dot/matmul thư viện; không gọi F13/F14. np.linalg.LinAlgError chỉ là
kiểu ngoại lệ, np.hypot chỉ tính score pivot scalar đã chuẩn hóa.
Cả hai file parse được với grammar Python 3.10, có return annotations,
mọi dòng <=79 ký tự. Đây không phải bằng chứng đã chạy trên Python 3.10.

### Oracle, tính độc lập và bằng chứng quy trình

- Đối chiếu đủ 13 Oracle ID: INV-01–INV-11 và PRES-05/PRES-06, chỉ
  nhánh Gauss–Jordan. INV-06/09 báo LinAlgError; INV-07 ValueError.
  PRES-05 inverse K thành công; PRES-06 S thiếu pivot sau khi đã biến
  đổi augmented, cả hai giữ nguyên input. Không gán thêm PROP ID.
- INV-01/02/03/05/08 dùng reference tay hữu tỉ; INV-04 đường chéo,
  INV-10 đáp án phức độc lập. Fraction kiểm entries và cả hai tích
  bằng ndarray object toàn Fraction, tuyệt đối không float hóa nhánh
  kiểm chứng exact. NumPy inv chỉ có trong test đối chiếu bổ sung,
  sau reference độc lập và hai tích; không là Oracle duy nhất.
- INV-11 giữ reference thập phân hữu tỉ gốc, kiểm hai tích của nó
  chính xác bằng Fraction. Sau đó phân biệt delta thực sự được lưu:
  f16/f32/c64 làm tròn mất delta -> LinAlgError working precision;
  f64/c128 dùng Fraction của scalar máy để lập reference độc lập.
  Không sửa Oracle hoặc coi dữ liệu máy là số hữu tỉ thập phân gốc.
- Trace trực tiếp các phase trên P và K với i64/f32/c64 xác nhận:
  [A|I] ban đầu, forward hoàn tất trước backward, pivot choices,
  trạng thái augmented sau forward, left block I và right block B
  sau backward. P thực hiện cả lượt khử có factor 0; mỗi lượt product
  đi đủ 2n cột. Backward normalize columns giảm, các hàng phía trên
  tăng dần; trace cũng kiểm scalar pivot/factor/product/updated/
  normalized đúng Fraction hoặc dtype làm việc. Snapshot K sau forward
  có pivot cuối -5/2 và khối phải đã đổi, không chuẩn hóa sớm.
- PRES-06 trace xác nhận pivot choices (0,1),(1,2),(2,None), thiếu pivot
  ở forward và chưa chạy backward. Theo dõi frame locals dùng giao
  names & set(frame.f_locals), tương thích trường hợp keys là list.
- Kết quả flags.owndata, base None, không share input; trace giữ lại
  augmented để kiểm không share với chính augmented. Có views Fortran,
  strided, negative strides và read-only trên cả success, singular,
  nonfinite-input và arithmetic-error; giữ cả parent storage/metadata.
- Dtype i/u các cấp, f16/f32/f64, c64/c128, nonnative byte order;
  integer lớn 2^62/2^63 giữ rank và inverse Fraction chính xác trong
  khi bản float64 mất thông tin. Int64 min/uint64 max reciprocal exact.
  Ma trận cấp 9 hợp lệ xác nhận không kế thừa cap F12.
- Ca biên khác: 1x1, I, diagonal, upper/lower triangular, singular,
  tiny nonzero pivot, magnitude ties, complex components rất lớn;
  list/tuple/dtype object/Fraction input vẫn ngoài miền. Full finite
  validation xảy ra trước _invert, kể cả phần tử lỗi ở cuối ma trận
  vốn đã thiếu pivot từ đầu. Không skip hoặc xfail test.
- Numeric kiểm rho_L/R <=32*n*eps, forward error theo kappa trên
  selected small cases và kiểm cả hai tích; bound phải <1 trong helper
  kiểm accuracy. Ca diag(1,1e-20) có bound mất ý nghĩa được tách riêng:
  entries đối chiếu reference, không suy accuracy chỉ từ residual 0.
- Arithmetic tests phân biệt FPE với singularity, kiểm khôi phục errstate
  dưới caller all=ignore/raise, và fault injection cho over/invalid/
  divide/RuntimeError cùng nonfinite output guard. Các injected failures
  là đường lỗi có chủ đích, không phải bug hoặc test thất bại.

### Lệnh và kết quả thực thi thực tế

Môi trường dùng Python 3.12.7 tại
C:\Users\ADMIN\AppData\Local\Programs\Python\Python312\python.exe,
NumPy 2.1.3, pytest 9.2.0, pluggy 1.7.0. Reuse pytest target tạm
đã có từ F02; không cài thêm dependency hoặc sửa environment dự án.

```powershell
$env:PYTHONPATH = 'C:\Users\ADMIN\AppData\Local\Temp\codex-ch1-f02-7dbe8fb02acc4107a9d417920e4fe67b'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
python -B -m pytest -p no:cacheprovider chapters/ch1_linear_algebra/tests/test_inverse_gauss_jordan.py -q -rP
```

Kết quả lần chạy F15: **195 passed in 1.05s**, exit code 0;
0 failed, 0 skipped, 0 xfailed. Chỉ suite F15 được chạy, không tuyên bố
đã chạy lại suite F01–F14. 195 là ca pytest parametrized, không phải
195 Oracle ID; coverage chính thức là 13 ID nêu trên. Không dùng số
test đạt thay cho bằng chứng thuật toán hoặc chất lượng reference.
Không có lỗi môi trường hoặc lỗi chương trình trong lần pytest này.

Quan sát số học thực tế từ output -rP:

- INV-11 f64 và c128: kappa_inf khoảng 3.99964e12,
  rho_L=rho_R khoảng 9.32497e-30, relative error so với reference dữ
  liệu máy bằng 0. Không khẳng định mọi input ill-conditioned có accuracy
  tương tự hoặc dùng residual này làm chứng nhận nghịch đảo phổ quát.
- diag(1,1e-20): rho_L=rho_R=0 nhưng forward bound khoảng 1.42109e6;
  test báo rõ bound vacuous, reference được kiểm riêng.
- Underflow f64/c128 mỗi ca ghi nhận 1 RuntimeWarning:
  underflow encountered in scalar multiply. Tổng 2 cảnh báo được capture
  trong test; pytest không có warnings summary ngoài các capture này.
  Exact determinant của dữ liệu lưu trữ khác 0 nhưng forward mất pivot
  do underflow -> LinAlgError working precision. Không bắt buộc số cảnh
  báo cố định trên runtime khác, source không che hoặc ignore cảnh báo.
- Pivot phức components 1.7e308 được chọn không overflow magnitude;
  phép chia scalar NumPy sau đó thực tế phát FloatingPointError.
  Test giữ riêng kết luận pivot selection với arithmetic failure,
  không đổi FPE thành LinAlgError hoặc thay thuật toán chia đã duyệt.

### Bảo toàn phạm vi và bàn giao F15

- SHA-256 source F15:
  5B0EF05E8FD26F1CAA2522D2A6D2E1A4211F20D8D02B6F18452DB24A245C0DF9
- SHA-256 test F15:
  68BC3C89F587E08DBE3BB819DFF9049D799B0D51A398582CFB626DD42F57F3B8
- Snapshot đầu/cuối: 31/31 file .py/.md có trước trong chapter giữ
  nguyên hash, gồm 28 source/test F01–F14 và PROMPTS/Spec/Oracle.
  Chỉ tạo hai file F15 và thêm root PROMPT_LOG.md. Không triển khai
  F16/BM01 hoặc sửa các hợp đồng trước để nhận object/Fraction.
- Gate 1 đủ điều kiện; source GENERATED, preliminary tests
  EXECUTED/PASSED. Bước 5/Understanding Gate PENDING; kiểm chứng chính
  thức Bước 6 PENDING sau Gate 2. Không REVIEWED hoặc ACCEPTED.
- Giới hạn: chi phí Fraction phụ thuộc bit lengths, không benchmark
  thời gian; exact zero trên numeric có thể mất/tạo pivot do rounding/
  underflow, FPE có thể xảy ra dù ma trận toán học khả nghịch. Không
  universal accuracy guarantee. Chưa chạy trên runtime NumPy/Python
  khác hoặc chứng minh mọi ndarray subclass/extended dtype.
- Sinh viên tự đọc Bước 5: invariant [P*A|P], partial pivoting/ties,
  hai giai đoạn và cập nhật đủ hai khối, saved pivot/factor, exact
  Fraction so với working dtype, điều kiện zero và loại ngoại lệ,
  finite guards/errstate, ownership, independent references và giới
  hạn của residual khi condition lớn. Không làm thay phần giải thích
  độc lập hoặc tự xác nhận sinh viên đã hiểu mã.

## CH1-F16 — P01 — 26/11/2026 (Asia/Bangkok)

### Nguồn, Specification Gate và phê duyệt riêng F16

- Công cụ: Codex; không có định danh phiên bản mô hình chính xác để ghi.
- Đã đối chiếu Master/Common/CH1-F16, Spec §5.5.2, §§6–8/Phần III,
  Oracle §§3,8,9.3,H-04/H-05,10.1,12 và bốn tài liệu flow trong ZIP;
  yêu cầu giảng viên và hợp đồng/mã công khai F12/F15. Gate trước chỉ
  đề xuất chính sách riêng F16 và dừng, không tạo source/test.
- Yêu cầu mới là toàn văn attachment người dùng phê duyệt gói A riêng:
  C:\Users\ADMIN\.codex\attachments\080df50d-6a20-490f-b586-280cfb458221\Văn bản đã dán.txt.
  Các dòng dưới tóm tắt quyết định, không thay thế toàn văn tin nhắn.
- F16-D01 CONFIRMED: ndarray 2D vuông, i/u/f/c, 1<=n<=8, không chuyển
  list/tuple/dtype không hỗ trợ. TypeError object/dtype, ValueError
  ndim/rỗng/chữ nhật/n>8. Bảo toàn input mọi nhánh.
- F16-D02 CONFIRMED: i/u gọi F12 trả Python int exact; cofactor/adjugate
  Python int không giới hạn bit; chia trực tiếp Fraction(tử,mẫu).
  Output ndarray (n,n) object toàn Fraction kể cả 0/1. f/c dùng
  result_type(A.dtype,float64/complex128), chuyển scalar trên work
  độc lập trước F12, không tự tăng precision tiếp. Output không share
  input hoặc bất kỳ intermediate array nào.
- F16-D03 CONFIRMED: gọi determinant_laplace công khai cho det(A) và
  từng minor, không helper riêng F12, không sửa F12. n=1 trả 1/a sau
  kiểm det, không minor 0x0. n>=2 duyệt i rồi j tăng, minor bằng loops
  bỏ đúng hàng/cột và giữ thứ tự, cofactor dấu bàn cờ, adj[i,j]=C[j,i]
  bằng chuyển vị thường, chia từng scalar cùng det. Không liên hợp.
- F16-D04 CONFIRMED: det scalar ==0 trực tiếp, không tolerance/clamp;
  LinAlgError trước chia/tạo inverse. Integer kết luận exact; numeric
  thông báo working-precision zero, không chứng nhận suy biến tuyệt đối.
  Det nhỏ khác 0 vẫn dùng, không đổi FPE thành lỗi suy biến.
- F16-D05 CONFIRMED: F12 giữ nguyên thứ tự và errstate(all=warn), không
  bỏ nhánh 0. Sau mỗi return kiểm finite scalar trước so 0/sử dụng;
  det không finite -> FPE. Phép dấu/chia riêng F16 dùng local
  over/invalid/divide=raise, under=warn; kiểm finite kết quả và phục hồi
  policy mọi nhánh, không che cảnh báo. Lưu ý phê duyệt: cảnh báo trung
  gian F12 không tự biến thành lỗi F16 khi scalar cuối vẫn hữu hạn;
  không sửa F12 hoặc áp F15 policy vào bên trong F12.
- F16-D06 CONFIRMED: full finite input validation trước tính; NaN/Inf
  input ValueError. Minor/C/adj/output là dữ liệu làm việc riêng;
  không sửa input khi det0, overflow hoặc chia lỗi.
- F16-D07 CONFIRMED: Fraction kiểm reference entries và hai tích exact
  không float hóa. Numeric kiểm hai tích, independent reference, rho
  L/R <=64*n*n*eps_work cho selected small well-conditioned/scaled cases;
  relative error tham khảo 64*n*n*eps_work*max(1,kappa_inf). Không bound
  phổ quát, không suy accuracy chỉ từ residual khi ill-conditioned.
  INV-11 phân biệt hữu tỉ gốc và dữ liệu máy. F15/NumPy chỉ bổ sung.

Gate 1 đủ điều kiện, không còn BLOCKING; không kế thừa mặc định toàn bộ
F12/F15. Chỉ hai file F16 và root log được phép ghi; giữ F01–F15,
PROMPTS/Spec/Oracle, không BM01/EX01/EX02. Bước 5 do sinh viên thực hiện.

### Toán học và kế hoạch trước khi sinh mã

- C[i,j]=(-1)^(i+j)*det(M_ij), adj[i,j]=C[j,i], B[i,j]=adj[i,j]/d.
  Chỉ số 0-based cho cùng parity dấu. A*adj=adj*A=d*I nên d!=0 cho
  nghịch đảo hai phía; numeric là tính gần đúng trên dtype làm việc.
- Validate -> work copy/scalar conversion -> F12 det(A) -> numeric
  finite guard -> zero check -> n1 reciprocal hoặc lập n^2 minor mới,
  F12 từng minor, guard và dấu -> C -> adj mới bằng loops -> B mới.
  Không gọi inverse/det thư viện, F13/F15 hoặc helper F12 trong source.
- Nguyên work/minor giữ dtype input để F12 dùng Python int khi tính;
  C/adj object lưu Python int, B object toàn Fraction. Numeric work,
  minor,C,adj,B cùng dtype đã chọn. Không dùng phép chia int/int ra float.
- O(n^2*(n-1)!)=O(n*n!) scalar ops, auxiliary peak O(n^3) vì recursion
  minors của F12, output O(n^2); exact bit costs không hằng số.
- Kế hoạch đủ 13 ID INV-01–INV-11/PRES-05/06. INV-02 kiểm riêng
  C=[[-5,6,-2],[-5,2,1],[5,-3,1]], adj=C^T và det=5 theo H-04b.
  INV-10 giữ complex khi chuyển vị; INV-08 không minor rỗng.
  INV-06/09/PRES-06 det0, INV-07 ngoài miền. INV-11 theo stored delta,
  giữ reference hữu tỉ gốc, không sửa Oracle. Không có PROP inverse ID.
- Test >=5 meaningful, >=2 edges: n1/I/singular; thêm triangular,
  diagonal, swaps input P, large integers, unsigned cofactors âm,
  dtype/non-native byte order, float/complex, tiny det, INV-11,
  nonfinite input/returned det, arithmetic overflow/underflow, local
  errstate, views/read-only và no-sharing. Cấp8 hợp lệ/cấp9 ValueError.
  Trace/spy F12 public calls, minor values/order/storage, C/adj stages
  và scalar types để không chỉ dựa vào đáp án cuối hoặc hai hàm cùng lỗi.
- Tại thời điểm ghi kế hoạch: chưa tạo source/test F16, chưa chạy pytest.
  Bước 5 và kiểm chứng chính thức Bước 6 PENDING; không REVIEWED/ACCEPTED.

## CH1-BM01 — 26/11/2026 (Asia/Bangkok)

### Chuyển phạm vi và phê duyệt Experimental Specification Gate

- Người dùng chuyển sang chỉ BM01 khi F16 đang triển khai. Hai file
  source/test F16 đã được tạo nhưng test đang viết dở, chưa chạy pytest.
  Đã báo rõ tình trạng này; giữ nguyên F16 trong lượt BM01. Không xác
  nhận F16 hoàn tất, REVIEWED hoặc ACCEPTED.
- Đã đối chiếu Master/Common/CH1-BM01, Spec §5.3.3/§§6–8, Oracle §11.1/
  §11.2/§3.5, bốn tài liệu flow trong ZIP và source F12/F13 hiện tại.
  Đây là experiment, không áp số test tối thiểu của một hàm toán học.
- Gate trước đã dừng, chưa viết/chạy benchmark. Phê duyệt người dùng:
  C:\Users\ADMIN\.codex\attachments\ce5aed45-b669-48c7-9ac6-65401c9530a1\Văn bản đã dán.txt.
  Ghi dưới đây là tóm tắt thực tế, không thay toàn văn yêu cầu.
- BM01-D01 CONFIRMED: n=2..7 đúng BM-01..06, không thêm n8 hoặc dữ liệu
  khác; không thay giới hạn F12.
- BM01-D02 CONFIRMED: đúng A_n Oracle §11.1, float64 C-contiguous,
  không random; seed=null. Reference 2,6,24,120,720,5040 từ n!, kiểm
  trực tiếp dữ liệu và reference trước đo; điều kiện tính ngoài timer.
  Không thêm integer/Fraction/complex/random benchmark.
- BM01-D03 CONFIRMED: mỗi cấp/phương pháp 1 warm-up, 5 đo riêng lẻ;
  perf_counter, raw giây; median/min/max và ratio hai median. Không
  điền số liệu hoặc kết luận trước khi chạy.
- BM01-D04 CONFIRMED: input mới và snapshot trước từng lời gọi, ngoài
  timer. Timer chỉ quanh public function; validation/copy/allocate
  nội bộ được tính. Không data generation/check/write/cond/plot trong
  timer. Sequential; vòng1/3/5 F12 trước, vòng2/4 F13 trước; warm-up
  hai phương pháp trước năm vòng, lưu thứ tự thực tế.
- BM01-D05 CONFIRMED: chạy lại pytest F12/F13 trước benchmark. Check
  từng matrix trước đo và sau mỗi warm-up/sample: finite đúng scalar,
  abs(result-ref)<=1e-12+1e-10*abs(ref). Mỗi function độc lập với ref,
  bảo toàn input exact; NumPy chỉ supplementary, ngoài timer.
- BM01-D06 CONFIRMED: giữ đủ5 samples, không bỏ outliers/chọn lượt;
  median/min/max và variation. Đọc clock resolution; duration<=0 hoặc
  <100*resolution -> insufficient, không ratio kết luận nhanh/chậm.
  Không batch. Wrong result/input mutation/exception/unexpected numeric
  warning -> stop/save/report incomplete, không rerun để che lỗi.
- BM01-D07 CONFIRMED: script benchmarks/benchmark_determinants.py,
  mỗi run thư mục riêng không overwrite; raw.csv, summary.csv,
  metadata.json, comparison.png (median/min-max, axes/units), report.md.
  Metadata protocol/datetime/Python/NumPy/OS/CPU khi có/clock/dtype/
  seed/source SHA256. Source F01–F16 và Oracle giữ nguyên.
- BM01-D08 CONFIRMED: lý thuyết Laplace O(n!), Gauss O(n^3) scalar-cost;
  thực nghiệm chỉ n2..7 trên dữ liệu/máy đã đo. Một matrix/cấp, 5 mẫu,
  source allocation/validation khác nhau; không suy asymptotics từ
  sáu điểm, không phổ quát mọi matrix hoặc ngoại suy chưa đo.

Gate đủ điều kiện; không BLOCKING. Chưa triển khai EX01/EX02; Bước 5
và REVIEWED/ACCEPTED do sinh viên, không tự thực hiện hoặc xác nhận.

### Prerequisite pytest thực tế trước benchmark

```powershell
$env:PYTHONPATH = 'C:\Users\ADMIN\AppData\Local\Temp\codex-ch1-f02-7dbe8fb02acc4107a9d417920e4fe67b'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
$env:PYTHONIOENCODING = 'utf-8'
python -B -m pytest -p no:cacheprovider chapters/ch1_linear_algebra/tests/test_determinant_laplace.py chapters/ch1_linear_algebra/tests/test_determinant_elimination.py -q -rP
```

Đã chạy: 387 passed, 1 warning in 2.33s, exit0, không fail/skip.
Warning summary thuộc test_real_arithmetic_overflow_is_not_singularity
[diagonal-product-c16]: underflow scalar divide, F13 line111.
Các ca biên khác capture cảnh báo có chủ đích và in -rP: F12 18 over/
invalid +5 underflow; F13 thêm2 underflow. Tổng25 cảnh báo được capture,
1 warning ngoài capture trong summary. Không phải lỗi môi trường hoặc
test thất bại; không tắt cảnh báo nguồn. Không có benchmark nào đã đo
tại thời điểm này. Bằng chứng stdout/command/hashes lưu riêng tại:
chapters/ch1_linear_algebra/benchmarks/pytest_f12_f13_20261126.json.

### Kế hoạch triển khai trước phép đo

- Script đọc lại literal A7/L7 và reference BM-01..06 từ Oracle,
  đối chiếu constants và factorization L*D*L^T ngoài timer; float64
  copies riêng và điều kiện matrix/numpy det bổ sung cũng ngoài timer.
- Reuse kết quả pytest vừa chạy qua evidence JSON, kiểm source/test
  hashes và runtime còn khớp trước lấy mẫu; không chạy lại test đã đạt
  chỉ để lặp bằng chứng. File này lưu lệnh và output thực tế, không
  tuyên bố script đã tự thực thi pytest thêm lần nữa.
- Preflight12 calls (2 methods*6n) trước mọi timed sample. Mỗi n warm-up
  hai methods rồi5 rounds luân phiên. Tổng dự kiến60 timed samples,
  12warm-up; mọi lời gọi kiểm result/input ngoài timer. Không fabricated
  elapsed values, số liệu và kết luận chỉ sinh từ actual raw records.
- Outputdir timestamp/run ID riêng; nếu lỗi giữa chừng vẫn ghi partial
  evidence và trạng thái incomplete, không loại sample hoặc rerun.
- Chưa viết script hoặc chạy timing tại thời điểm ghi kế hoạch này.

### Kết quả triển khai và kiểm chứng BM01 thực tế

Đã tạo script:
chapters/ch1_linear_algebra/benchmarks/benchmark_determinants.py.
Không thêm public mathematical API hoặc chỉnh thuật toán F12/F13.

Chuẩn bị trước đo:

- Script đọc A7/L7 và sáu reference trực tiếp Oracle, so với literal
  approved, kiểm LDL^T bằng số nguyên trong verification ngoài timer.
  Không có benchmark integer: toàn bộ lời gọi đo F12/F13 dùng float64.
- Kiểm evidence pytest387 pass, runtime và hash cả hai source/test
  khớp trước lấy mẫu. Không chạy lại pytest lần thứ hai.
- Kiểm dữ liệu/NumPy reference ngoài timer: kappa_inf của n2..7 lần
  lượt 32;176;547.0833333333;4279.916666667;13825.45;24215.
  Không gọi chung dữ liệu là well-conditioned. Reference vẫn là
  n! độc lập, không thay bằng NumPy det gần đúng.
- Static AST Python3.10 grammar, annotations/line lengths<=79 đạt;
  đã đọc vị trí timer: start, public function call, end; nhánh exception
  chỉ lưu duration chẩn đoán và không được coi sample valid. Chưa chạy
  script trên Python3.10; runtime thực tế Python3.12.7/NumPy2.1.3.

Lệnh thực tế (chỉ một đợt đo):

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONIOENCODING = 'utf-8'
python -B -m chapters.ch1_linear_algebra.benchmarks.benchmark_determinants --pytest-evidence chapters/ch1_linear_algebra/benchmarks/pytest_f12_f13_20261126.json
```

Exit0, BM01 COMPLETED; outputdir:
chapters/ch1_linear_algebra/benchmarks/results/20261126T081517077717+0700_ea89acd8.
Run started 2026-11-26T08:15:17.077717+07:00. Mỗi run mkdir riêng,
không overwrite; chỉ một run, không chạy lại để chọn timing thuận lợi.

Đã xuất raw.csv, summary.csv, metadata.json, comparison.png, report.md.
Metadata giữ protocol, đầy đủ sáu matrix, kappa, NumPy đối chiếu phụ,
24 calls không đo, pytest evidence, hashes, clock và environment.
Matplotlib3.9.3 tạo font cache sau khi tất cả phép đo đã kết thúc;
cache nằm trong outputdir, không nằm trong timer hoặc thay đổi thuật toán.

Số lượng và kiểm chứng thực tế:

- Đủ60 timed samples =6 cấp*2 phương pháp*5 lượt, 12warm-up và12preflight.
  Cả12preflight hoàn tất trước sample đo đầu tiên; mỗi n warm-up hai
  phương pháp trước5vòng. Raw giữ round và order đúng phê duyệt, không
  bỏ mẫu. 84/84 lời gọi finite np.float64, đúng reference theo tolerance
  đã duyệt và giữ input bytes/dtype/shape/strides/writeable flags.
- 0 warning, 0 exception trong84calls benchmark. Đây là số riêng đợt
  benchmark, không phủ nhận cảnh báo dự kiến của prerequisite pytest.
- Laplace max absolute/relative error đều0 trên các dữ liệu này.
  Elimination max absolute error6.730260793119669e-11, relative error
  1.3353692049840613e-14; đều trong tolerance1e-12+1e-10*abs(reference).
- Clock QueryPerformanceCounter, resolution1e-7s; threshold100ticks
  xấp xỉ1e-5s. Sample nhỏ nhất1.4399876818060875e-5s, nên60/60 đủ
  threshold; cả6ratio đủ điều kiện báo. Không suy từ resolution rằng
  mọi mẫu không nhiễu. Không batch, không trừ overhead, không outliers.
- Kiểm lại CSV sau run: đúng60rows/12summaryrows, exact round/order,
  đủ5mẫu/pair, median/min/max và ratio tính lại khớp; source/test/
  Oracle/script hashes trước/sau trong metadata giữ nguyên.
- Đã mở comparison.png kiểm tra trực quan: có hai đường median,
  khoảng min–max, n2..7, trục thời gian ms/log, nhãn và legend rõ;
  không clipped. Không sửa biểu đồ hoặc chạy timing lại.

Median [min;max], đơn vị ms, từ actual raw samples:

| ID | n | Laplace | Gaussian elimination | Ratio median L/G |
| --- | ---: | ---: | ---: | ---: |
| BM-01 | 2 | 0.0156001 [0.0143999;0.0171999] | 0.0445999 [0.0429999;0.0461] | 0.349779 |
| BM-02 | 3 | 0.0351002 [0.034;0.0364] | 0.0889001 [0.0870998;0.0910999] | 0.394827 |
| BM-03 | 4 | 0.105 [0.1044;0.1189] | 0.1617 [0.1593;0.1649] | 0.649351 |
| BM-04 | 5 | 0.4537 [0.4484;0.4755] | 0.2691 [0.2665;0.2722] | 1.68599 |
| BM-05 | 6 | 2.5584 [2.5391;3.8025] | 0.4192 [0.4137;0.5168] | 6.10305 |
| BM-06 | 7 | 15.9618 [15.2376;30.9305] | 0.4502 [0.4178;0.8351] | 35.4549 |

Trong run này median Laplace nhỏ hơn n2..4; median Gauss nhỏ hơn n5..7.
Ở n7 ratio khoảng35.45; độ trải Laplace (max-min)/median khoảng98.32%,
không được diễn giải ratio như một cam kết tốc độ cố định. Validation/
allocation/finite guards nội bộ khác nhau có thể chi phối ở n nhỏ;
đợt đo không cô lập hoặc định lượng riêng từng nguồn overhead.

Lý thuyết Laplace O(n!), Gauss O(n^3) là phân tích scalar ops, không
được chứng minh bằng sáu timing points. Một họ dữ liệu, một matrix/cấp,
5mẫu, một môi trường và chưa kiểm định thống kê; không extrapolate n8,
mọi matrix, runtime khác hoặc integer/complex. det(A_n)=n! là giá trị
reference, không phải lập luận độ phức tạp từ giá trị định thức.

### Bảo toàn phạm vi và bàn giao BM01

- Environment: Python3.12.7, NumPy2.1.3, Windows11 build26200;
  platform CPU: Intel64 Family6 Model186 Stepping2, GenuineIntel.
- SHA-256 script:
  A748DAAC2D3CE40BC0D2757697EB1B69D24C94421826B9DA75FD6AD749B8800A.
  SHA-256 F12/F13 và test/Oracle đầy đủ trong metadata/report.
- Baseline đầu/cuối: 35/35 file .py/.md có trước trong chapter giữ
  nguyên hash, gồm32source/test F01–F16 và PROMPTS/Spec/Oracle. Không
  sửa source/test F16 đang dở; chưa chạy test F16. Chỉ thêm benchmark
  script, actual pytest evidence, result artifacts/cache và root log.
- Trạng thái thực thi thí nghiệm COMPLETED, dữ liệu EXECUTED/VALIDATED.
  Bước 5/Understanding Gate PENDING; formal student verification và
  REVIEWED/ACCEPTED chưa xác nhận. Không triển khai EX01/EX02.
- Sinh viên tự xem timer boundary, input/snapshot, order5rounds,
  reference độc lập, raw/summary consistency, warning/failure path,
  clock threshold, min–max/variation và giới hạn suy luận. Không làm
  thay phần giải thích độc lập hoặc đánh dấu sinh viên đã hiểu.
