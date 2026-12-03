# Oracle Test Cases – Chapter 1

> Cập nhật hiện hành 03/12/2026: dữ liệu và đáp án toán học bên dưới được giữ để truy vết, đặc biệt nguyên trạng BM-01–BM-06 và A7/L7 phục vụ benchmark. Các trạng thái “chờ”, “chưa triển khai” ở phần thiết kế cũ là lịch sử; giao diện đang dùng theo [spec.md](spec.md), kết quả thực thi theo [SUBMISSION_STATUS.md](SUBMISSION_STATUS.md). Bản nguyên gốc ở [evidence/history/oracle_test_cases_before_completion.md](evidence/history/oracle_test_cases_before_completion.md).
>
> Ánh xạ hiện hành: OP-01–OP-20 → năm suite phép toán; REC-01–REC-16 → sáu suite nhận dạng; DET-01–DET-14 → hai suite định thức; RNK-01–RNK-09 → suite quy trình raw và test_numerical_public.py; INV-01–INV-11 → suite raw, API tích hợp, test_numerical_public.py và test_view_api_inverse.py. EX01/EX02 và bài mẫu được kiểm tại test_exercises.py. Đối chiếu thư viện không thay thuật toán tự cài.
>
> Quyết định đã chốt: không nhận kích thước 0; không ép float 1.0 thành số mũ int; nhận k=0, từ chối k âm; các dạng vuông từ chối chữ nhật; nhận dạng so đúng với 0; hạng/nghịch đảo float mặc định dùng ngưỡng có scale, còn `_raw` giữ so đúng với 0 để phân tích. Không đồng nhất hạng số với hạng đại số. Các kiểm thử quy trình raw không thay kiểm chứng API mặc định mới.


## 1. Mục đích và phạm vi

Tài liệu xác lập oracle cho Bước 2 của Chương 1, gồm phép toán ma trận, nhận dạng sáu dạng ma trận, định thức theo hai phương pháp, hạng qua bậc thang và nghịch đảo theo hai phương pháp. Mỗi ca có dữ liệu cụ thể, đáp án toán học, cơ sở tính và lỗi cần phát hiện.

**Căn cứ đã đối chiếu**

- **[Đề]** *Bài tập lớn Lập trình Phương pháp toán cho Máy học bằng Python với Vibe Coding*, mục 2, §3.1, Chương 1 trong mục 4 và §9.5. Năm nhóm, nhân tự cài theo tổng tích, Laplace đệ quy, khử định thức có theo dõi dấu, đo thời gian, hạng bằng bậc thang, Gauss–Jordan có chọn pivot và nghịch đảo phụ hợp là yêu cầu chính thức. Bài tập lớn Lập trình Phương pháp toán cho Máy học bằng Python với Vibe Coding.md
- **[GT]** *Math_for_ML_chapter1,2.pdf*, riêng Chương 1, §§1.1–1.4, trang PDF 3–12 tính từ bìa. Công thức nhân (1.1), khai triển (1.2)–(1.2b), các tính chất định thức, bất biến hạng và Gauss–Jordan là cơ sở toán học. Math_for_ML_chapter1,2.pdf
- **[Spec]** Phần II §§2–8 và Phần III của bản đặc tả mới nhất xác định miền toán học, phương pháp, quy tắc bảo toàn đầu vào đã chốt tại §6 và các quyết định còn mở. Các ID trong tài liệu này là đề xuất bộ dữ liệu kiểm chứng để nhóm phê duyệt. [Đặc tả Chương 1](spec.md)
- **[ZIP]** Quy trình nhóm trưởng có `flow/RULES.md` §3.4 yêu cầu “Do not silently modify input arrays”, mẫu P01 trong `flow/prompt_templates.md` yêu cầu “Do not modify input arrays”, và `flow/checklist.md` liên kết việc tuân thủ RULES với kiểm chứng độc lập. Mathematic_for_ML-main.zip

Khi đối chiếu, [Đề] xác định yêu cầu chính thức, [GT] xác định công thức và định lý Chương 1, [Spec] xác định hợp đồng chức năng hiện tại, còn [ZIP] xác định quy trình và quy tắc kỹ thuật của nhóm. Quy tắc bảo toàn đã được đưa vào Spec. Các quy ước riêng của pilot về miền thực, dữ liệu không rỗng và `ValueError` được đọc theo phạm vi pilot, còn các quyết định tương ứng của Chương 1 tiếp tục theo Spec.

**Đối chiếu và quyết định còn mở.** [GT, tr. 9] mô tả nhánh khử giữ nguyên định thức, còn [Đề] yêu cầu theo dõi dấu khi đổi hàng. Theo tính chất 4 tại tr. 8 và [Spec, §5.3.2], hiệu chỉnh bằng $(-1)^q$ khi có $q$ lần đổi hàng. [GT, §1.4] nêu hai giai đoạn Gauss–Jordan, [Đề] yêu cầu thêm chọn pivot, và [Spec] còn để mở chiến lược cụ thể. Vì vậy các dãy biến đổi ở §9 là một lời giải hợp lệ để xác định đáp án, kết quả trung gian của chương trình có thể khác theo pivot được chọn.

[Đề] có mẫu ngoại lệ và dung sai tại §9.5. [Spec, §8] giữ mở các quy ước đó. Đáp án lỗi ở đây mô tả ý nghĩa toán học, còn tên ngoại lệ, mã trạng thái và thông báo cần nhóm chốt. Các khác biệt ví dụ kích thước hạng $3\times5$ trong [Đề] và $4\times5$ trong [GT, tr. 11] đã được [Spec, Phần I] ghi nhận. Các ca hạng dưới đây dùng kích thước cụ thể trong miền $m\times n$ của [Spec].

Bộ oracle chuẩn bị cho việc kiểm chứng sau này. Những phép tính đối chiếu thư viện ghi ở §13 chỉ kiểm tra đáp án trong tài liệu. Trạng thái chạy của mọi ca đối với chương trình tự cài hiện là **chưa thực thi**.

## 2. Phương pháp Oracle

### 2.1. Tính tay và tính chất

Dùng đẳng thức theo phần tử, khai triển Laplace, phép biến đổi sơ cấp hoặc ma trận phụ hợp để xác định các đáp án nhỏ. §9 trình bày các lời giải có thể kiểm tra lại. Tính chất liên hệ nhiều phép toán được tổng hợp ở §10 và luôn gắn với dữ liệu cụ thể.

Một kết luận đúng từ hai hàm tự cài có thể cùng chịu một lỗi. Vì vậy mỗi phép có ít nhất một đáp án cố định dựa trên tính tay hoặc thư viện độc lập. Đối với nghịch đảo, các tích kiểm tra phải được tính độc lập với hàm nhân đang kiểm thử. Khi đối chiếu nhận dạng, đánh giá trực tiếp các phần tử theo định nghĩa. Oracle bảo toàn đầu vào dùng ảnh chụp độc lập trước lời gọi theo §3.5, cùng phần rà soát dữ liệu làm việc ở §9.3.

### 2.2. Thư viện đối chiếu

| Chức năng | Phương tiện đối chiếu đề xuất | Điều cần kiểm soát |
| --- | --- | --- |
| Chuyển vị và liên hợp | NumPy chuyển vị hai chiều và liên hợp phần tử | Kiểm tra shape riêng và giữ đúng phần ảo. |
| Cộng, nhân và lũy thừa | Phép cộng NumPy, `np.matmul` hoặc `np.dot`, `np.linalg.matrix_power` | Chuẩn bị đúng bảng hai chiều và số mũ đã được duyệt. Oracle cộng chỉ dùng cặp cùng shape. |
| Nhận dạng | So trực tiếp với các điều kiện phần tử và bảng đáp án cố định | So đồng thời mọi cặp cần thiết, kể cả đường chéo Hermitian. |
| Định thức | `np.linalg.det` cho đối chiếu chấm động. SymPy với số nguyên hoặc hữu tỉ cho đối chiếu chính xác | NumPy dùng phân tích LU. Gần suy biến và thay đổi thang đo cần xem cùng oracle chính xác. [Tài liệu NumPy](https://numpy.org/doc/stable/reference/generated/numpy.linalg.det.html) |
| Hạng | `np.linalg.matrix_rank` và lời giải biến đổi sơ cấp. SymPy với hữu tỉ khi cần | NumPy dùng SVD và ngưỡng xác định hạng số học. Kết luận gần phụ thuộc có thể khác hạng chính xác. [Tài liệu NumPy](https://numpy.org/doc/stable/reference/generated/numpy.linalg.matrix_rank.html) |
| Nghịch đảo | `np.linalg.inv`, đáp án hữu tỉ và hai tích trái/phải độc lập | Ma trận kém điều kiện có thể cho kết quả thiếu chính xác, kể cả khi thư viện trả kết quả. [Tài liệu NumPy](https://numpy.org/doc/stable/reference/generated/numpy.linalg.inv.html) |

Vai trò thư viện ở bảng trên là tạo và đối chiếu đáp án. Phần tự cài tiếp tục tuân thủ [Đề] và [Spec]. Trong giai đoạn kiểm chứng thuật toán, cần đọc mã hoặc quan sát bước biến đổi để xác nhận dùng đúng phương pháp được giao.

### 2.3. Quy ước trạng thái và dữ liệu

- **Xác định** có đáp án toán học dùng được trong miền đầu vào đã nêu. Các lựa chọn giao diện còn mở được ghi kèm nếu có.
- **Điều kiện** có đáp án toán học nhưng còn phụ thuộc quyết định chưa chốt được ghi cụ thể trong ca, chẳng hạn phạm vi số mũ.
- **Chờ quy tắc** có dữ liệu cụ thể và các nhánh cần quyết định. Tiêu chí đạt ở mức giao diện đang chờ phê duyệt.

Bảo toàn đầu vào là yêu cầu đã xác định theo [Spec, §6]. Trạng thái điều kiện hoặc chờ quy tắc của một ca áp dụng cho kiểu dữ liệu, phạm vi số mũ, sai số hoặc giao diện được ghi trong ca. Khi thực hiện lời gọi tương ứng, tiêu chí bảo toàn tại §3.5 được đánh giá cùng ca. Mọi ca PRES đang ở trạng thái chưa thực thi đối với chương trình tự cài.

Ký hiệu $[a,b;c,d]$ trong các ca là ma trận hai hàng, hàng đầu $(a,b)$, hàng sau $(c,d)$. Dấu phẩy phân cách phần tử và dấu chấm là dấu thập phân. $i^2=-1$, $I_n$ là đơn vị và $O_{m\times n}$ là ma trận toàn 0 với $m,n\ge1$. Số thập phân trong đáp án biểu thị giá trị toán học chính xác, chẳng hạn $0.5=1/2$. Việc biểu diễn bằng chấm động áp dụng theo §3.

Một ID có thể yêu cầu nhiều phép kiểm tra trên cùng dữ liệu, chẳng hạn hai chiều tích hoặc hai phương pháp định thức. Số ca ở §13 tính theo ID duy nhất. Các câu hỏi cần chốt được gắn nhãn trong ca, không được hiểu là kết quả đạt/thất bại đã có.

### 2.4. Quyết định miền số đã chốt

Nhóm hỗ trợ cả $\mathbb R$ và $\mathbb C$ cho cả năm nhóm chức năng theo [Spec, §8]. Chuyển vị thường chỉ đổi hàng và cột. Chuyển vị liên hợp đồng thời lấy liên hợp từng phần tử. Đối xứng và Hermitian lần lượt dùng $A^T=A$ và $A^H=A$. Phép nhân phức dùng tổng tích thông thường. Định thức và nghịch đảo được xét trên trường số của ma trận, hạng vẫn là số nguyên.

OP-05, OP-14, REC-11–REC-14, DET-13, RNK-09 và INV-10 đã xác định về miền số. Các ca này vẫn **chưa thực thi** đối với chương trình tự cài. Kiểu dữ liệu, quy tắc nâng kiểu, dung sai, pivot, ngoại lệ, ma trận rỗng, số mũ và các lựa chọn benchmark tiếp tục theo các quyết định còn mở trong Spec.

## 3. Quy tắc so sánh kết quả

### 3.1. Kết quả chính xác

Kiểm tra shape trước, rồi kiểm tra từng phần tử hoặc giá trị vô hướng. Với số học nguyên, hữu tỉ hoặc phức chính xác, đối chiếu đẳng thức. Hạng là số nguyên và kết luận nhận dạng là giá trị đúng/sai. Đối với ma trận khử, một dạng bậc thang hợp lệ khác lời giải mẫu vẫn có thể đúng nếu chứng minh được tương đương bằng biến đổi sơ cấp và cùng số pivot.

### 3.2. Sai số số thực và phức

Với giá trị tính $\widehat x$ và tham chiếu $x$, sai số tuyệt đối là $\lvert\widehat x-x\rvert$, sai số tương đối là $\lvert\widehat x-x\rvert/\lvert x\rvert$ khi $x\ne0$. Có thể đề xuất tiêu chí kết hợp

$$
\lvert\widehat x-x\rvert\le a+r\lvert x\rvert.
$$

Đối với ma trận, xét từng phần tử theo cùng công thức và kiểm tra đúng shape. Trên $\mathbb C$, dùng độ lớn phức. Tham chiếu được đặt ở vị trí $x$ trong tiêu chí vì phần sai số tương đối dựa trên nó. NumPy `allclose` hỗ trợ tiêu chí này nhưng có broadcasting, nên shape cần được xác nhận trước. Giá trị mặc định của thư viện chưa phải tiêu chí của nhóm. [Tài liệu NumPy](https://numpy.org/doc/stable/reference/generated/numpy.allclose.html)

| Nhóm | Đề xuất kiểm tra | Trạng thái |
| --- | --- | --- |
| Chuyển vị và liên hợp | Với cùng dữ liệu máy đầu vào, đây là thao tác đổi vị trí/đổi dấu, có thể đối chiếu chính xác nếu giữ độ chính xác kiểu số. | Đề xuất, cần gắn với chính sách kiểu dữ liệu. |
| Cộng, nhân, lũy thừa | Với các ca nhỏ, quy mô vừa và `float64`, có thể bắt đầu xem xét $a=10^{-12}$, $r=10^{-12}$. Tăng số phép tính hoặc thay kiểu đòi hỏi đánh giá riêng. | Đề xuất cho các ca cơ bản, chưa chốt. |
| Định thức cơ bản | Có thể xem xét $a=10^{-12}$, $r=10^{-10}$ cho các ca nhỏ ổn định. Tham chiếu 0 dùng sai số tuyệt đối được duyệt. DET-14 cần quy tắc riêng. | Đề xuất, không dùng ngưỡng này để kết luận suy biến. |
| Hạng và nhận dạng | So đáp án nguyên/bool chính xác sau khi đã chốt cách nhận biết 0 hoặc gần bằng trên dữ liệu máy. Các ca xa ngưỡng có đáp án cố định, ca gần ngưỡng giữ mở. | Ngưỡng quyết định bên trong thuật toán chưa chốt. |
| Nghịch đảo cơ bản | Có thể xem xét $a=10^{-12}$, $r=10^{-10}$ đối với các ca nhỏ ổn định. Kiểm tra cả sai lệch so với nghịch đảo chuẩn và dư của hai tích. | Đề xuất, INV-11 cần chính sách riêng. |
| Benchmark | Mỗi cấp có đáp án định thức chính xác, đánh giá sai số ở ngoài vùng đo. Chọn giới hạn sai số phù hợp sau khi duyệt kiểu dữ liệu. | Dung sai chưa chốt. |

Đối với nghịch đảo tính được $\widehat B$, có thể theo dõi thêm

$$
\rho_L=\frac{\lVert A\widehat B-I_n\rVert_\infty}
{\lVert A\rVert_\infty\lVert\widehat B\rVert_\infty+1},
\qquad
\rho_R=\frac{\lVert\widehat B A-I_n\rVert_\infty}
{\lVert A\rVert_\infty\lVert\widehat B\rVert_\infty+1}.
$$

Ở đây chuẩn vô cùng của ma trận là tổng trị tuyệt đối theo hàng lớn nhất, được dùng làm thước đo kiểm chứng. Các ngưỡng cho $\rho_L,\rho_R$ còn mở. Dư nhỏ hỗ trợ đánh giá tính nhất quán của nghiệm. Với ma trận kém điều kiện, cần xét thêm sai lệch với tham chiếu và độ nhạy, vì dư nhỏ vẫn có thể đi cùng sai số nghiệm đáng kể.

Sai số tích lũy xuất hiện qua tổng tích dài, phép khử và phép tính nhiều lần. Pivot nhỏ có thể tạo hệ số khử lớn. Tiêu chí chọn pivot, ngưỡng bỏ pivot và dung sai so kết quả có vai trò riêng. Các đề xuất trên phục vụ đánh giá kết quả, còn tiêu chí bên trong thuật toán phải được duyệt riêng theo [Spec, §8].

### 3.3. Gần suy biến và dữ liệu thực được lưu trên máy

Đặt $\delta=10^{-12}$ chính xác và

$$
N_\delta=\begin{bmatrix}1&1\\1&1+\delta\end{bmatrix}.
$$

Trong hữu tỉ, $\det(N_\delta)=\delta$, hạng là 2 và nghịch đảo tồn tại. Nếu nhập `float64`, phần tử máy ở góc dưới phải là $\widehat t$ đã làm tròn. Tham chiếu đúng cho dữ liệu máy phải dùng $\delta_{\rm máy}=\widehat t-1$, có thể khác $\delta$. Nhóm cần chọn đang kiểm chứng dữ liệu hữu tỉ gốc hay giá trị máy thực nhận. Có thể dùng SymPy với giá trị hữu tỉ chính xác, hoặc chuyển chính xác giá trị máy sang hữu tỉ để xây tham chiếu tương ứng. Phương án dùng số hữu tỉ được mô tả trong tài liệu SymPy. [Tài liệu SymPy](https://docs.sympy.org/latest/modules/matrices/matrices.html)

Đối với DET-14, RNK-08 và INV-11, phần đáp án hữu tỉ được cố định. Kết luận số học và dung sai trên dữ liệu máy chờ quyết định của nhóm. Một định thức rất nhỏ vẫn có thể ứng với ma trận khả nghịch. Đổi thang đo $A$ thành $\lambda A$ nhân định thức với $\lambda^n$.

### 3.4. Kết quả không xác định và đầu vào không hợp lệ

Phép định thức, nghịch đảo và lũy thừa ma trận trong miền hiện tại yêu cầu ma trận vuông. Cộng và nhân có điều kiện kích thước riêng. Dữ liệu vi phạm điều kiện đó cần được xử lý như đầu vào ngoài miền. Định thức bằng 0 và hạng bằng 0 vẫn là kết quả hợp lệ. Ma trận vuông suy biến phải được báo không khả nghịch khi tìm nghịch đảo.

Các ca lỗi chỉ cố định ý nghĩa toán học. Việc yêu cầu một ngoại lệ cụ thể, trả một đối tượng trạng thái hoặc một thông báo vẫn chờ nhóm duyệt. Các ca dữ liệu rỗng hoặc chưa xác định quy tắc chuyển đổi được ghi ở §12.

### 3.5. Kiểm tra bảo toàn dữ liệu đầu vào

**Căn cứ đã chốt.** [Spec, §6] yêu cầu bảo toàn ma trận đầu vào cho cả năm nhóm chức năng. Mọi ca ở §§4–8, §10 và §11 áp dụng thêm tiêu chí này khi thực hiện lời gọi thuộc giao diện được duyệt. Nhóm PRES tại §10.1 dùng dữ liệu cụ thể để truy vết yêu cầu qua các chức năng và nhánh thành công hoặc báo không khả nghịch.

**Trình tự kiểm chứng cho từng lời gọi**

1. Tạo đầu vào đúng dữ liệu của ca. Với hai toán hạng, ghi nhận riêng cả hai.
2. Lưu một ảnh chụp độc lập của hình dạng và toàn bộ giá trị đầu vào trước lời gọi. Với bảng gồm các hàng có thể sửa, ảnh chụp cần độc lập tới từng hàng và từng giá trị thuộc dữ liệu được hỗ trợ.
3. Gọi đúng một hàm hoặc một phương pháp đang kiểm tra. Giữ đầu vào của người gọi để quan sát, để hàm tự quản lý dữ liệu làm việc riêng theo Spec.
4. Ngay khi hàm trả về hoặc phát sinh lỗi, đối chiếu tất cả toán hạng gốc với ảnh chụp, trước khi khôi phục dữ liệu, chuyển sang phương pháp khác hoặc để mã kiểm chứng chỉnh sửa chúng. Nếu nhận ngoại lệ, vẫn phải thực hiện bước đối chiếu.
5. Kiểm tra kết quả hoặc trạng thái theo oracle của ca. Với ca có nhiều lời gọi, tạo lại đầu vào từ dữ liệu chuẩn và lặp đầy đủ các bước cho từng lời gọi.
6. Ghi kết quả bảo toàn riêng cho từng hàm/phương pháp và từng toán hạng, cùng kết quả kiểm tra đáp án hoặc trạng thái trả về.

Đối với dữ liệu hữu hạn, tiêu chí bảo toàn là **cùng hình dạng và bằng chính xác ở từng vị trí**. Phép toán bên trong có thể dùng chấm động, nhưng dữ liệu đầu vào của người gọi vẫn phải giữ đúng giá trị ban đầu. Các dung sai ở §3.2 áp dụng cho kết quả tính toán. Nếu giao diện chấp nhận nhiều kiểu dữ liệu, kiểm tra bảo toàn theo cấu trúc đã nhận, gồm số hàng, độ dài hàng, thứ tự và giá trị tương ứng. Khi áp dụng cho IN-04, đối chiếu vị trí NaN, dấu/vị trí vô cực và các phần tử hữu hạn để tránh coi chính NaN ban đầu là một thay đổi.

**Tiêu chí đạt.** Kết quả hoặc trạng thái đúng theo hợp đồng tương ứng và mọi ma trận đầu vào đều giữ đúng trạng thái đã chụp. **Tiêu chí không đạt.** Bất kỳ ma trận đầu vào nào đổi hình dạng hoặc giá trị, dù đáp án cuối đúng. Nếu ca còn chờ kiểu báo lỗi, có thể ghi riêng kết quả bảo toàn, còn kết luận nghiệm thu toàn ca chờ quyết định giao diện.

Kiểm tra này áp dụng cả khi hàm trả kết quả thành công, trả trạng thái không khả nghịch hoặc phát sinh lỗi sau khi đã thực hiện phép biến đổi. Với dữ liệu ngoài miền, thực hiện đối chiếu khi lời gọi đã được xác định theo giao diện được duyệt, đồng thời kiểm tra phản hồi lỗi tương ứng. PRES-06 chú trọng nhánh đã khử rồi dừng vì suy biến. Định thức 0 và hạng thiếu vẫn là kết quả thành công hợp lệ của hai phép đó.

Ngoài đối chiếu sau lời gọi, đọc luồng dữ liệu tại các phép ghi để xác nhận biến đổi thực hiện trên dữ liệu làm việc riêng theo §9.3. Chính sách kết quả trả về bằng bản sao hay khung nhìn vẫn thuộc phần giao diện còn mở của Spec. Việc bảo toàn được đánh giá trên đầu vào khi lời gọi kết thúc.

## 4. Test Cases – Matrix Operations

Ánh xạ [Spec, §§5.1.1–5.1.5 và §6]. Mỗi kết quả ma trận dưới đây bao gồm cả shape được thể hiện bởi số hàng và số cột. Mọi OP áp dụng thêm §3.5, đối chiếu riêng từng toán hạng và cả nhánh báo lỗi khi được gọi theo giao diện đã duyệt. PRES-01 tập trung kiểm tra bảo toàn cho đủ năm phép.

### OP-01 — Chuyển vị vuông

- **Chức năng** chuyển vị. **Loại Test** cơ bản. **Trạng thái** xác định.
- **Mục tiêu** phát hiện giữ nguyên ma trận vuông hoặc đảo sai thứ tự.
- **Đầu vào** $A=[1,-2;3,4]$.
- **Kết quả kỳ vọng** $A^T=[1,3;-2,4]$.
- **Cách kiểm chứng** tính tay theo chỉ số và chuyển vị NumPy.
- **Giải thích** phần tử $a_{12}=-2$ chuyển tới vị trí $(2,1)$, $a_{21}=3$ tới $(1,2)$, đường chéo giữ nguyên.

### OP-02 — Chuyển vị chữ nhật

- **Chức năng** chuyển vị. **Loại Test** cơ bản. **Trạng thái** xác định.
- **Mục tiêu** phát hiện cấp phát shape cũ hoặc bỏ phần tử.
- **Đầu vào** $R=[1,-2,3;0,4,5]$ cấp $2\times3$.
- **Kết quả kỳ vọng** $R^T=[1,0;-2,4;3,5]$ cấp $3\times2$.
- **Cách kiểm chứng** tính tay và chuyển vị NumPy.
- **Giải thích** ba cột của $R$ trở thành ba hàng theo đúng thứ tự.

### OP-03 — Ma trận hàng thành ma trận cột

- **Chức năng** chuyển vị. **Loại Test** biên. **Trạng thái** xác định.
- **Mục tiêu** phát hiện làm mất chiều hai chiều.
- **Đầu vào** $A=[2,-1,0]$ cấp $1\times3$.
- **Kết quả kỳ vọng** $A^T=[2;-1;0]$ cấp $3\times1$.
- **Cách kiểm chứng** định nghĩa và kiểm tra shape, chuyển vị NumPy.
- **Giải thích** mỗi phần tử của hàng thành một hàng của cột kết quả.

### OP-04 — Chuyển vị liên hợp trên miền thực

- **Chức năng** chuyển vị liên hợp. **Loại Test** cơ bản. **Trạng thái** xác định.
- **Mục tiêu** kiểm tra trường hợp chỉ có số thực.
- **Đầu vào** $R=[1,-2,3;0,4,5]$.
- **Kết quả kỳ vọng** $R^H=[1,0;-2,4;3,5]=R^T$.
- **Cách kiểm chứng** liên hợp từng phần tử rồi chuyển vị, đối chiếu NumPy.
- **Giải thích** liên hợp của mỗi số thực bằng chính nó.

### OP-05 — Hai phép chuyển vị trên số phức

- **Chức năng** chuyển vị và chuyển vị liên hợp. **Loại Test** đặc biệt. **Trạng thái** xác định về miền số, chưa thực thi.
- **Mục tiêu** phát hiện bỏ liên hợp hoặc tự liên hợp ở phép chuyển vị thường.
- **Đầu vào** $Z=[1+i,2-i;3i,-2]$.
- **Kết quả kỳ vọng** $Z^T=[1+i,3i;2-i,-2]$, $Z^H=[1-i,-3i;2+i,-2]$.
- **Cách kiểm chứng** tính tay theo vị trí, đối chiếu chuyển vị và liên hợp NumPy.
- **Giải thích** riêng $3i$ giữ nguyên trong $Z^T$ và thành $-3i$ trong $Z^H$. Miền số phức đã được chốt, ca vẫn chưa thực thi đối với chương trình tự cài.

### OP-06 — Cộng cùng kích thước

- **Chức năng** cộng. **Loại Test** cơ bản. **Trạng thái** xác định.
- **Mục tiêu** phát hiện sai dấu hoặc sai vị trí khi cộng.
- **Đầu vào** $A=[1,-2;3,4]$, $B=[0,5;-1,2]$.
- **Kết quả kỳ vọng** $A+B=[1,3;2,6]$.
- **Cách kiểm chứng** tính tay bốn tổng và cộng NumPy.
- **Giải thích** $1+0=1$, $-2+5=3$, $3-1=2$, $4+2=6$.

### OP-07 — Cộng lệch shape

- **Chức năng** cộng. **Loại Test** lỗi đầu vào. **Trạng thái** xác định ngoài miền, chờ kiểu báo lỗi.
- **Mục tiêu** phát hiện tự broadcasting thành một kết quả có vẻ hợp lệ.
- **Đầu vào** $A=[1,2;3,4]$ cấp $2\times2$, $B=[10,20]$ cấp $1\times2$.
- **Kết quả kỳ vọng** phép cộng ma trận theo spec không xác định do khác số hàng, cần báo kích thước không phù hợp.
- **Cách kiểm chứng** kiểm tra kích thước theo định nghĩa.
- **Giải thích** không có cặp $b_{21},b_{22}$ để cộng với hàng thứ hai của $A$.

### OP-08 — Nhân vuông có xét thứ tự

- **Chức năng** nhân. **Loại Test** cơ bản. **Trạng thái** xác định.
- **Mục tiêu** phát hiện nhân theo phần tử, đảo toán hạng hoặc giả định giao hoán.
- **Đầu vào** $A=[1,-2;3,4]$, $B=[0,5;-1,2]$.
- **Kết quả kỳ vọng** $AB=[2,1;-4,23]$, $BA=[15,20;5,10]$.
- **Cách kiểm chứng** tổng tích hàng–cột và NumPy.
- **Giải thích** $AB$ có các tổng $0+2$, $5-4$, $0-4$, $15+8$. Đổi thứ tự cho các tổng khác.

### OP-09 — Nhân chữ nhật

- **Chức năng** nhân. **Loại Test** cơ bản. **Trạng thái** xác định.
- **Mục tiêu** kiểm tra cả chiều trong và shape kết quả.
- **Đầu vào** $R=[1,-2,3;0,4,5]$, $S=[2,1;-1,0;3,-2]$.
- **Kết quả kỳ vọng** $RS=[13,-5;11,-10]$ cấp $2\times2$.
- **Cách kiểm chứng** bài tính tay H-01 tại §9 và NumPy.
- **Giải thích** mỗi tổng có ba số hạng, bao gồm số âm và 0.

### OP-10 — Nhân lệch chiều trong

- **Chức năng** nhân. **Loại Test** lỗi đầu vào. **Trạng thái** xác định ngoài miền, chờ kiểu báo lỗi.
- **Mục tiêu** phát hiện kiểm tra nhầm hai chiều ngoài.
- **Đầu vào** $A=[1,2,3;4,5,6]$ cấp $2\times3$, $B=[1,0;0,1]$ cấp $2\times2$.
- **Kết quả kỳ vọng** $AB$ không xác định do $3\ne2$, cần báo kích thước không phù hợp.
- **Cách kiểm chứng** điều kiện tồn tại tích.
- **Giải thích** hàng của $A$ có ba phần tử trong khi cột của $B$ có hai phần tử.

### OP-11 — Nhân đơn vị ở hai phía

- **Chức năng** nhân. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** phát hiện dùng nhầm cấp đơn vị bên trái hoặc bên phải.
- **Đầu vào** $R=[1,-2,3;0,4,5]$, $I_2=[1,0;0,1]$, $I_3=[1,0,0;0,1,0;0,0,1]$.
- **Kết quả kỳ vọng** $I_2R=RI_3=R$ cấp $2\times3$.
- **Cách kiểm chứng** tính chất đơn vị và NumPy.
- **Giải thích** mỗi hàng hoặc cột đơn vị chỉ chọn đúng một hàng hoặc cột tương ứng.

### OP-12 — Nhân ma trận không ở hai phía

- **Chức năng** nhân. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** kiểm tra tổng ban đầu, phần tử 0 và shape.
- **Đầu vào** $R=[1,-2,3;0,4,5]$, $O_{3\times2}=[0,0;0,0;0,0]$.
- **Kết quả kỳ vọng** $RO_{3\times2}=O_{2\times2}$ và $O_{3\times2}R=O_{3\times3}$.
- **Cách kiểm chứng** từng tổng tích và NumPy.
- **Giải thích** mọi số hạng đều có một thừa số 0, trong khi kích thước hai kết quả khác nhau.

### OP-13 — Nhân có số thực phân số

- **Chức năng** nhân. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** phát hiện ép về nguyên hoặc làm mất phần thập phân.
- **Đầu vào** $A=[0.5,-1.5;2,0.25]$, $B=[2,1;0,-4]$.
- **Kết quả kỳ vọng** $AB=[1,6.5;4,1]$.
- **Cách kiểm chứng** tính bằng phân số và NumPy.
- **Giải thích** bốn phần tử là $1+0$, $0.5+6$, $4+0$, $2-1$. Các đầu vào đều có biểu diễn nhị phân hữu hạn.

### OP-14 — Nhân số phức ra ma trận một phần tử

- **Chức năng** nhân. **Loại Test** đặc biệt. **Trạng thái** xác định về miền số, chưa thực thi.
- **Mục tiêu** phát hiện tự liên hợp trong công thức nhân hoặc trả vô hướng mất shape.
- **Đầu vào** $A=[i,1]$ cấp $1\times2$, $B=[i;1]$ cấp $2\times1$.
- **Kết quả kỳ vọng** $AB=[0]$ cấp $1\times1$.
- **Cách kiểm chứng** $i^2+1=0$ và NumPy.
- **Giải thích** công thức (1.1) dùng tích trực tiếp của các phần tử. Nếu liên hợp một thừa số $i$, kết quả có thể bị thành 2.

### OP-15 — Lũy thừa bằng một

- **Chức năng** lũy thừa. **Loại Test** biên. **Trạng thái** xác định.
- **Mục tiêu** phát hiện sai điểm dừng hoặc trả đơn vị.
- **Đầu vào** $J=[1,2;0,1]$, $k=1$.
- **Kết quả kỳ vọng** $J^1=[1,2;0,1]$.
- **Cách kiểm chứng** định nghĩa tích một thừa số.
- **Giải thích** giá trị đầu ra bằng ma trận ban đầu, đầu vào phải được bảo toàn theo §3.5. Cách trả kết quả bằng bản sao hay khung nhìn tiếp tục theo phần giao diện còn mở trong Spec.

### OP-16 — Lũy thừa nguyên dương

- **Chức năng** lũy thừa. **Loại Test** cơ bản. **Trạng thái** xác định.
- **Mục tiêu** phát hiện lũy thừa từng phần tử hoặc sai số lần nhân.
- **Đầu vào** $J=[1,2;0,1]$, $k=3$.
- **Kết quả kỳ vọng** $J^3=[1,6;0,1]$.
- **Cách kiểm chứng** $J^2=[1,4;0,1]$, rồi $J^2J=[1,6;0,1]$, đối chiếu NumPy.
- **Giải thích** phần tử ngoài đường chéo tăng do cộng dồn tích, còn $2^3=8$ là giá trị của cách tính từng phần tử sai.

### OP-17 — Lũy thừa bằng không

- **Chức năng** lũy thừa. **Loại Test** biên. **Trạng thái** điều kiện hỗ trợ $k=0$.
- **Mục tiêu** chuẩn bị oracle cho quy ước số mũ 0.
- **Đầu vào** $J=[1,2;0,1]$, $k=0$.
- **Kết quả kỳ vọng** nếu được hỗ trợ theo [Spec, §5.1.5], $J^0=I_2=[1,0;0,1]$. Nếu miền số mũ chỉ gồm số nguyên dương, đầu vào ngoài miền.
- **Cách kiểm chứng** quy ước lũy thừa đã được nhóm duyệt.
- **Giải thích** nhóm cần chọn nhánh trước khi đặt tiêu chí đạt cho chương trình.

### OP-18 — Số mũ âm và ma trận khả nghịch

- **Chức năng** lũy thừa. **Loại Test** biên. **Trạng thái** điều kiện hỗ trợ số mũ âm.
- **Mục tiêu** xác định đáp án khi miền số mũ được mở tới số nguyên âm.
- **Đầu vào** $J=[1,2;0,1]$, $k=-1$.
- **Kết quả kỳ vọng** nếu hỗ trợ, $J^{-1}=[1,-2;0,1]$. Nếu số âm ngoài miền, xử lý theo quy tắc lỗi đã duyệt.
- **Cách kiểm chứng** nhân hai phía với $J$ cho $I_2$.
- **Giải thích** $\det(J)=1$ nên nghịch đảo tồn tại.

### OP-19 — Lũy thừa ma trận chữ nhật

- **Chức năng** lũy thừa. **Loại Test** lỗi đầu vào. **Trạng thái** xác định ngoài miền, chờ kiểu báo lỗi.
- **Mục tiêu** phát hiện lũy thừa từng phần tử trên ma trận chữ nhật.
- **Đầu vào** $R=[1,-2,3;0,4,5]$, $k=2$.
- **Kết quả kỳ vọng** $R^2$ ngoài miền của lũy thừa ma trận trong spec.
- **Cách kiểm chứng** $R$ có hai hàng, ba cột và $RR$ không tồn tại.
- **Giải thích** số cột của thừa số trước khác số hàng của thừa số sau.

### OP-20 — Số mũ âm và ma trận suy biến

- **Chức năng** lũy thừa. **Loại Test** biên. **Trạng thái** điều kiện hỗ trợ số mũ âm.
- **Mục tiêu** tránh chia cho 0 hoặc trả kết quả hữu hạn khi cần nghịch đảo suy biến.
- **Đầu vào** $A=[1,2;2,4]$, $k=-1$.
- **Kết quả kỳ vọng** nếu hỗ trợ số âm, phải báo không tồn tại lũy thừa âm do $A$ không khả nghịch. Nếu số âm ngoài miền, áp dụng quy tắc miền số mũ.
- **Cách kiểm chứng** $\det(A)=4-4=0$.
- **Giải thích** cả hai nhánh cần quy định cách biểu đạt lỗi, phần toán học đã xác định.


## 5. Test Cases – Matrix Recognition

Ánh xạ [Spec, §§5.2.1–5.2.6 và §6]. Ký hiệu đúng/sai thể hiện kết luận toán học. Các ca số phức thuộc miền số đã chốt và vẫn chưa thực thi đối với chương trình tự cài. Mọi REC áp dụng thêm §3.5, gồm kết luận đúng, sai và phản hồi ngoài miền theo giao diện được duyệt. PRES-02 tập trung kiểm tra bảo toàn cho đủ sáu phép nhận dạng.

### REC-01 — Bậc thang với pivot khác một và có cột nhảy

- **Chức năng** nhận dạng bậc thang. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** phát hiện áp nhầm điều kiện bậc thang rút gọn hoặc bắt pivot nằm ở đường chéo.
- **Đầu vào** $E=[2,3,1,0;0,0,-4,5;0,0,0,0]$ cấp $3\times4$.
- **Kết quả kỳ vọng** bậc thang đúng.
- **Cách kiểm chứng** kiểm tra trực tiếp hai điều kiện của định nghĩa.
- **Giải thích** các cột dẫn đầu là 1 rồi 3, hàng không ở cuối. Pivot 2 và $-4$, cùng phần tử 1 phía trên pivot cột 3, vẫn hợp lệ.

### REC-02 — Hàng không ở giữa

- **Chức năng** nhận dạng bậc thang. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** phát hiện bỏ qua thứ tự hàng không.
- **Đầu vào** $A=[1,0;0,0;0,1]$.
- **Kết quả kỳ vọng** bậc thang sai.
- **Cách kiểm chứng** định nghĩa.
- **Giải thích** hàng 2 toàn 0 nằm trước hàng 3 khác 0.

### REC-03 — Hai hàng cùng cột dẫn đầu

- **Chức năng** nhận dạng bậc thang. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** phát hiện chỉ kiểm tra hàng không hoặc cho vị trí dẫn đầu bằng nhau.
- **Đầu vào** $A=[1,2,0;2,0,1]$.
- **Kết quả kỳ vọng** bậc thang sai.
- **Cách kiểm chứng** xác định vị trí khác 0 đầu tiên của từng hàng.
- **Giải thích** cả hai vị trí đều ở cột 1, vi phạm tăng nghiêm ngặt.

### REC-04 — Ma trận không chữ nhật

- **Chức năng** nhận dạng bậc thang. **Loại Test** biên. **Trạng thái** xác định.
- **Mục tiêu** phát hiện yêu cầu phải có ít nhất một pivot.
- **Đầu vào** $A=[0,0,0;0,0,0]$ cấp $2\times3$.
- **Kết quả kỳ vọng** bậc thang đúng.
- **Cách kiểm chứng** hai điều kiện theo định nghĩa.
- **Giải thích** mọi hàng đều không, và điều kiện giữa hai hàng khác 0 được thỏa hiển nhiên.

### REC-05 — Tam giác trên có đường chéo bằng không

- **Chức năng** nhận dạng tam giác trên/dưới và đường chéo. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** phát hiện đòi đường chéo khác 0 hoặc kiểm tra nhầm phía.
- **Đầu vào** $U=[0,2,3;0,0,4;0,0,0]$.
- **Kết quả kỳ vọng** tam giác trên đúng, tam giác dưới sai, đường chéo sai.
- **Cách kiểm chứng** xét phần tử ở từng miền $i>j$, $i<j$, $i\ne j$.
- **Giải thích** mọi phần tử dưới chéo bằng 0, nhưng $u_{12}=2$ và $u_{23}=4$ khác 0.

### REC-06 — Tam giác dưới

- **Chức năng** nhận dạng tam giác trên/dưới và đường chéo. **Loại Test** cơ bản. **Trạng thái** xác định.
- **Mục tiêu** phát hiện hoán đổi tên hai dạng tam giác.
- **Đầu vào** $L=[0,0,0;2,0,0;3,4,0]$.
- **Kết quả kỳ vọng** tam giác dưới đúng, tam giác trên sai, đường chéo sai.
- **Cách kiểm chứng** xét các miền phần tử.
- **Giải thích** phía trên chéo toàn 0, phía dưới có 2, 3 và 4.

### REC-07 — Đường chéo có hàng không đầu tiên

- **Chức năng** nhận dạng đường chéo, tam giác và bậc thang. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** phát hiện yêu cầu đường chéo khác 0 hoặc suy ra mọi ma trận tam giác đều ở dạng bậc thang.
- **Đầu vào** $D=[0,0,0;0,-2,0;0,0,3]$.
- **Kết quả kỳ vọng** đường chéo đúng, tam giác trên đúng, tam giác dưới đúng, bậc thang sai.
- **Cách kiểm chứng** điều kiện theo phần tử và thứ tự hàng.
- **Giải thích** phần tử ngoài chéo toàn 0, nhưng hàng 1 không nằm trước các hàng khác 0.

### REC-08 — Tam giác trên chưa phải đường chéo

- **Chức năng** nhận dạng đường chéo. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** phát hiện chỉ kiểm tra một phía của đường chéo.
- **Đầu vào** $A=[1,0,0;0,2,1;0,0,3]$.
- **Kết quả kỳ vọng** đường chéo sai. Kết luận hỗ trợ là tam giác trên đúng, tam giác dưới sai.
- **Cách kiểm chứng** kiểm tra $a_{23}=1$.
- **Giải thích** một phần tử ngoài đường chéo khác 0 đủ bác bỏ đường chéo.

### REC-09 — Đối xứng thực và Hermitian thực

- **Chức năng** nhận dạng đối xứng và Hermitian. **Loại Test** cơ bản. **Trạng thái** xác định.
- **Mục tiêu** kiểm tra các cặp qua đường chéo và sự trùng nhau của hai dạng trên $\mathbb R$.
- **Đầu vào** $A=[1,-2,3;-2,0,4;3,4,5]$.
- **Kết quả kỳ vọng** đối xứng đúng, Hermitian đúng.
- **Cách kiểm chứng** so ba cặp $(-2,-2)$, $(3,3)$, $(4,4)$ và đường chéo thực.
- **Giải thích** $A^T=A$ và liên hợp giữ nguyên mọi phần tử.

### REC-10 — Ma trận thực không đối xứng

- **Chức năng** nhận dạng đối xứng và Hermitian. **Loại Test** cơ bản. **Trạng thái** xác định.
- **Mục tiêu** phát hiện chỉ kiểm tra đường chéo hoặc chấp nhận mọi ma trận vuông.
- **Đầu vào** $A=[1,2;3,4]$.
- **Kết quả kỳ vọng** đối xứng sai, Hermitian sai.
- **Cách kiểm chứng** so $a_{12}$ và $a_{21}$.
- **Giải thích** $2\ne3$, liên hợp của 3 vẫn bằng 3.

### REC-11 — Hermitian phức và không đối xứng

- **Chức năng** nhận dạng Hermitian và đối xứng. **Loại Test** đặc biệt. **Trạng thái** xác định về miền số, chưa thực thi.
- **Mục tiêu** phát hiện dùng $A^T$ thay cho $A^H$.
- **Đầu vào** $H=[2,1+2i;1-2i,-3]$.
- **Kết quả kỳ vọng** Hermitian đúng, đối xứng sai.
- **Cách kiểm chứng** liên hợp các cặp đối ứng và kiểm tra đường chéo.
- **Giải thích** $\overline{1-2i}=1+2i$, đường chéo thực, trong khi $1+2i\ne1-2i$.

### REC-12 — Đối xứng phức và không Hermitian

- **Chức năng** nhận dạng đối xứng và Hermitian. **Loại Test** đặc biệt. **Trạng thái** xác định về miền số, chưa thực thi.
- **Mục tiêu** phát hiện đồng nhất hai định nghĩa trên miền phức.
- **Đầu vào** $A=[i,1+i;1+i,2]$.
- **Kết quả kỳ vọng** đối xứng đúng, Hermitian sai.
- **Cách kiểm chứng** so $A$ với $A^T$ và $A^H$ theo phần tử.
- **Giải thích** hai phần tử ngoài chéo bằng nhau. Liên hợp đổi $i$ thành $-i$ và $1+i$ thành $1-i$.

### REC-13 — Cặp liên hợp đúng nhưng đường chéo có phần ảo

- **Chức năng** nhận dạng Hermitian. **Loại Test** đặc biệt. **Trạng thái** xác định về miền số, chưa thực thi.
- **Mục tiêu** phát hiện bỏ kiểm tra đường chéo.
- **Đầu vào** $A=[2+i,1+2i;1-2i,3]$.
- **Kết quả kỳ vọng** Hermitian sai.
- **Cách kiểm chứng** kiểm tra điều kiện $a_{11}=\overline{a_{11}}$.
- **Giải thích** $2+i\ne2-i$ dù cặp ngoài chéo đúng.

### REC-14 — Ma trận phức cấp một

- **Chức năng** nhận dạng tam giác, đường chéo, đối xứng và Hermitian. **Loại Test** biên. **Trạng thái** xác định về miền số, chưa thực thi.
- **Mục tiêu** phát hiện kết luận mọi ma trận cấp một đều Hermitian.
- **Đầu vào** $A=[2+i]$ cấp $1\times1$.
- **Kết quả kỳ vọng** tam giác trên, tam giác dưới, đường chéo và đối xứng đều đúng. Hermitian sai.
- **Cách kiểm chứng** miền ngoài chéo rỗng, còn điều kiện liên hợp trên phần tử duy nhất.
- **Giải thích** $2+i\ne\overline{2+i}=2-i$.

### REC-15 — Nhận dạng dạng vuông trên đầu vào chữ nhật

- **Chức năng** sáu phép nhận dạng. **Loại Test** lỗi đầu vào. **Trạng thái** chờ quy tắc cho dạng vuông.
- **Mục tiêu** phân biệt miền của bậc thang với miền của năm dạng còn lại.
- **Đầu vào** $A=[1,0,0;0,1,0]$ cấp $2\times3$.
- **Kết quả kỳ vọng** bậc thang đúng. Với tam giác trên/dưới, đường chéo, đối xứng và Hermitian, spec yêu cầu miền vuông và để mở trả sai hay báo ngoài miền.
- **Cách kiểm chứng** điều kiện dẫn đầu ở cột 1 và 2, cùng kiểm tra shape.
- **Giải thích** cần nhóm chốt phản hồi cho năm yêu cầu ngoài miền trước khi tự động hóa.

### REC-16 — Gần đối xứng

- **Chức năng** nhận dạng đối xứng. **Loại Test** biên số học. **Trạng thái** chờ quy tắc.
- **Mục tiêu** làm rõ khác biệt giữa đẳng thức toán học và so gần bằng.
- **Đầu vào** $A=[1,1;1+10^{-12},2]$, số liệu được hiểu chính xác.
- **Kết quả kỳ vọng** đối xứng sai trong số học chính xác. Kết luận trên chấm động cần chính sách so sánh nhóm duyệt.
- **Cách kiểm chứng** hiệu hai phần tử đối ứng là $10^{-12}$.
- **Giải thích** chuyển sang dữ liệu máy còn cần xét sai khác thực lưu. Ngưỡng nhận dạng chưa được xác định.

## 6. Test Cases – Determinant

Ánh xạ [Spec, §§5.3.1–5.3.3]. Mọi ID DET đều áp dụng riêng cho **Laplace** và **khử về tam giác**. Ghi hai kết quả độc lập và đối chiếu từng kết quả với oracle. Các ca DET-03, DET-09–DET-11 còn cần kiểm tra những yêu cầu thuật toán trong §9.3. Mỗi phương pháp trên mọi DET áp dụng thêm §3.5, gồm kết quả khác 0, kết quả 0 và nhánh ngoài miền. PRES-03 kiểm tra bảo toàn trong khử, đổi hàng và quá trình lập ma trận con của Laplace.

### DET-01 — Cấp một âm

- **Chức năng** hai phương pháp định thức. **Loại Test** biên. **Trạng thái** xác định.
- **Mục tiêu** kiểm tra trường hợp cơ sở và giữ dấu.
- **Đầu vào** $A=[-3]$.
- **Kết quả kỳ vọng** $\det(A)=-3$.
- **Cách kiểm chứng** định nghĩa cấp một.
- **Giải thích** định thức bằng phần tử duy nhất. Có thể đối chiếu NumPy.

### DET-02 — Cấp hai đầy đủ

- **Chức năng** hai phương pháp định thức. **Loại Test** cơ bản. **Trạng thái** xác định.
- **Mục tiêu** phát hiện đảo dấu hai tích hoặc làm tròn sớm trong khử.
- **Đầu vào** $A=[2,3;5,7]$.
- **Kết quả kỳ vọng** $\det(A)=-1$.
- **Cách kiểm chứng** $2\cdot7-3\cdot5=14-15=-1$, đối chiếu NumPy.
- **Giải thích** đây là ma trận khả nghịch và chưa ở dạng tam giác.

### DET-03 — Cấp ba với đầy đủ dấu khai triển

- **Chức năng** hai phương pháp định thức. **Loại Test** cơ bản. **Trạng thái** xác định.
- **Mục tiêu** phát hiện sai dấu phần phụ đại số, bỏ ma trận con hoặc bù hệ số khử sai.
- **Đầu vào** $G=[2,1,3;4,1,2;1,5,1]$.
- **Kết quả kỳ vọng** $\det(G)=37$.
- **Cách kiểm chứng** bài H-02 tại §9 bằng cả Laplace và khử, đối chiếu NumPy.
- **Giải thích** khai triển hàng đầu cho $-18-2+57=37$. Ba số hạng đều có đóng góp.

### DET-04 — Hàng phụ thuộc nhưng không trùng

- **Chức năng** hai phương pháp định thức. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** phát hiện chỉ nhận biết hai hàng bằng nhau hoặc chia cho pivot bị triệt.
- **Đầu vào** $A=[1,2,3;2,4,6;0,1,1]$.
- **Kết quả kỳ vọng** $\det(A)=0$.
- **Cách kiểm chứng** $R_2\leftarrow R_2-2R_1$ tạo hàng không.
- **Giải thích** hai hàng đầu tỉ lệ, định thức bằng 0 theo [GT, §1.2]. Đối chiếu NumPy hoặc hữu tỉ nếu cần.

### DET-05 — Hàng không

- **Chức năng** hai phương pháp định thức. **Loại Test** biên. **Trạng thái** xác định.
- **Mục tiêu** kiểm tra nhánh hàng không và tránh chia cho 0.
- **Đầu vào** $A=[1,2,3;0,0,0;4,5,6]$.
- **Kết quả kỳ vọng** $\det(A)=0$.
- **Cách kiểm chứng** khai triển theo hàng 2.
- **Giải thích** tất cả hệ số của khai triển đều bằng 0.

### DET-06 — Cột không

- **Chức năng** hai phương pháp định thức. **Loại Test** biên. **Trạng thái** xác định.
- **Mục tiêu** phát hiện chỉ xét hàng không hoặc tiếp tục khử sau cột hoạt động toàn 0.
- **Đầu vào** $A=[1,0,2;3,0,4;5,0,6]$.
- **Kết quả kỳ vọng** $\det(A)=0$.
- **Cách kiểm chứng** khai triển theo cột 2.
- **Giải thích** mọi hệ số ở cột khai triển bằng 0.

### DET-07 — Hai hàng giống nhau

- **Chức năng** hai phương pháp định thức. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** kiểm tra suy biến với mọi hàng ban đầu đều khác 0.
- **Đầu vào** $A=[1,2,3;4,5,6;1,2,3]$.
- **Kết quả kỳ vọng** $\det(A)=0$.
- **Cách kiểm chứng** $R_3\leftarrow R_3-R_1$ tạo hàng không.
- **Giải thích** phép cộng bội giữ nguyên định thức, ma trận sau biến đổi có định thức 0.

### DET-08 — Hai cột giống nhau

- **Chức năng** hai phương pháp định thức. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** phát hiện kiểm tra suy biến chỉ dựa trên so hàng.
- **Đầu vào** $A=[1,1,2;3,3,4;5,5,6]$.
- **Kết quả kỳ vọng** $\det(A)=0$.
- **Cách kiểm chứng** $C_2\leftarrow C_2-C_1$ tạo cột không.
- **Giải thích** biến đổi cột này giữ định thức, cung cấp oracle toán học độc lập với khử hàng của chương trình.

### DET-09 — Ma trận tam giác và hệ số chuẩn hóa

- **Chức năng** hai phương pháp định thức. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** kiểm tra tích đường chéo và hệ số nếu thuật toán có chuẩn hóa hàng.
- **Đầu vào** $U=[2,-1,4;0,-3,5;0,0,4]$.
- **Kết quả kỳ vọng** $\det(U)=-24$.
- **Cách kiểm chứng** $2(-3)4=-24$.
- **Giải thích** nếu chuẩn hóa các hàng, phải hoàn lại hệ số của từng phép nhân hàng. Chiến lược không chuẩn hóa vẫn hợp lệ.

### DET-10 — Bắt buộc đổi hàng để tránh pivot không

- **Chức năng** hai phương pháp định thức. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** phát hiện kết luận suy biến từ pivot hiện tại bằng 0 hoặc quên dấu đổi hàng.
- **Đầu vào** $P=[0,2;3,4]$.
- **Kết quả kỳ vọng** $\det(P)=-6$.
- **Cách kiểm chứng** $0\cdot4-2\cdot3=-6$. Đổi hàng được $[3,4;0,2]$ có định thức 6 nên định thức gốc là $-6$.
- **Giải thích** có đúng một hàng ứng viên khác 0 trong cột đầu. Cần cập nhật dấu của bước đổi hàng.

### DET-11 — Hai lần đổi hàng

- **Chức năng** hai phương pháp định thức. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** phát hiện chỉ lưu cờ “đã từng đổi hàng” thay cho tính chẵn lẻ.
- **Đầu vào** $P=[0,1,0;0,0,1;1,0,0]$.
- **Kết quả kỳ vọng** $\det(P)=1$.
- **Cách kiểm chứng** đổi $R_1\leftrightarrow R_3$, rồi $R_2\leftrightarrow R_3$ được $I_3$, hệ số $(-1)^2=1$.
- **Giải thích** trong khử với pivot theo cột như spec, mỗi cột đang xét chỉ có một ứng viên khác 0 và cần hai lần đổi hàng.

### DET-12 — Định thức của ma trận chữ nhật

- **Chức năng** hai phương pháp định thức. **Loại Test** lỗi đầu vào. **Trạng thái** xác định ngoài miền, chờ kiểu báo lỗi.
- **Mục tiêu** phát hiện tự lấy khối vuông hoặc trả 0.
- **Đầu vào** $R=[1,-2,3;0,4,5]$ cấp $2\times3$.
- **Kết quả kỳ vọng** định thức theo spec không xác định, cần báo yêu cầu ma trận vuông.
- **Cách kiểm chứng** kiểm tra miền của định nghĩa.
- **Giải thích** cấp hai chiều khác nhau, nên không có một định thức của toàn ma trận trong phạm vi hiện tại.

### DET-13 — Định thức phức

- **Chức năng** hai phương pháp định thức. **Loại Test** đặc biệt. **Trạng thái** xác định về miền số, chưa thực thi.
- **Mục tiêu** phát hiện loại bỏ phần ảo hoặc không dùng được pivot thuần ảo.
- **Đầu vào** $A=[i,1;2,1+i]$.
- **Kết quả kỳ vọng** $\det(A)=-3+i$.
- **Cách kiểm chứng** $i(1+i)-2=i-1-2=-3+i$, đối chiếu NumPy.
- **Giải thích** độ lớn pivot $i$ bằng 1, phần thực bằng 0 vẫn có thể dùng để chia.

### DET-14 — Định thức rất nhỏ nhưng khác không

- **Chức năng** hai phương pháp định thức. **Loại Test** biên số học. **Trạng thái** chờ quy tắc số học.
- **Mục tiêu** phát hiện đồng nhất gần 0 với suy biến mà chưa có chính sách.
- **Đầu vào** $N_\delta=[1,1;1,1+\delta]$, $\delta=10^{-12}$ chính xác.
- **Kết quả kỳ vọng** $\det(N_\delta)=10^{-12}$ trong hữu tỉ. Với dữ liệu máy, tham chiếu là $\delta_{\rm máy}$ theo §3.3.
- **Cách kiểm chứng** hiệu hai tích hoặc $R_2\leftarrow R_2-R_1$ cho hàng $[0,\delta]$.
- **Giải thích** không áp dụng dung sai chung của ca ổn định để tự chốt kết luận suy biến ở đây.

## 7. Test Cases – Rank

Ánh xạ [Spec, §5.4]. Các lời giải hàng cụ thể dưới đây là oracle tính tay. Khi có mã, cần xác nhận thuật toán thực sự đưa về bậc thang trước khi đếm. Đối chiếu NumPy áp dụng thêm cho các ca ở xa ranh giới hạng số học. Với dữ liệu gần phụ thuộc, dùng §3.3. Mọi RNK áp dụng thêm §3.5. Dạng bậc thang phải được tạo trên dữ liệu làm việc riêng theo [Spec, §6]. PRES-04 tập trung vào ma trận chữ nhật cần khử trước khi đếm.

### RNK-01 — Ma trận không

- **Chức năng** tính hạng. **Loại Test** biên. **Trạng thái** xác định.
- **Mục tiêu** phát hiện khởi tạo hạng bằng 1 hoặc đếm số hàng.
- **Đầu vào** $A=[0,0,0;0,0,0]$ cấp $2\times3$.
- **Kết quả kỳ vọng** $\operatorname{rank}(A)=0$.
- **Cách kiểm chứng** dạng bậc thang đã có và NumPy.
- **Giải thích** số hàng khác 0 bằng 0.

### RNK-02 — Hạng tối đa vuông

- **Chức năng** tính hạng. **Loại Test** cơ bản. **Trạng thái** xác định.
- **Mục tiêu** kiểm tra hạng đầy đủ và cận trên bằng cấp.
- **Đầu vào** $I_3=[1,0,0;0,1,0;0,0,1]$.
- **Kết quả kỳ vọng** $\operatorname{rank}(I_3)=3$.
- **Cách kiểm chứng** đếm ba hàng khác 0 ở dạng bậc thang và NumPy.
- **Giải thích** mỗi hàng có một vị trí dẫn đầu riêng.

### RNK-03 — Chữ nhật có phụ thuộc và cột không có pivot

- **Chức năng** tính hạng. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** phát hiện dừng ở cột thiếu pivot hoặc đếm hàng trước khử.
- **Đầu vào** $W=[1,2,3,4;2,4,7,9;3,6,10,13]$ cấp $3\times4$.
- **Kết quả kỳ vọng** $\operatorname{rank}(W)=2$.
- **Cách kiểm chứng** bài H-03 tại §9 và NumPy.
- **Giải thích** dạng bậc thang có hai hàng khác 0, các cột dẫn đầu là 1 và 3. Hàng 3 ban đầu bằng tổng hai hàng đầu.

### RNK-04 — Ma trận cao có hạng tối đa theo số cột

- **Chức năng** tính hạng. **Loại Test** cơ bản. **Trạng thái** xác định.
- **Mục tiêu** phát hiện nhầm hạng với số hàng hoặc dùng $\max(m,n)$.
- **Đầu vào** $A=[1,2;3,4;5,7]$ cấp $3\times2$.
- **Kết quả kỳ vọng** $\operatorname{rank}(A)=2$.
- **Cách kiểm chứng** $R_2\leftarrow R_2-3R_1$, $R_3\leftarrow R_3-5R_1$ cho $[1,2;0,-2;0,-3]$, rồi $R_3\leftarrow R_3-\tfrac32R_2$ cho hàng cuối 0. Đối chiếu NumPy.
- **Giải thích** còn hai hàng khác 0 và $2=\min(3,2)$.

### RNK-05 — Nhiều hàng không và cột không

- **Chức năng** tính hạng. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** kiểm tra cột đầu toàn 0, hàng không ở đầu và phụ thuộc còn lại.
- **Đầu vào** $A=[0,0,0,0;0,2,0,4;0,0,0,0;0,1,0,2]$.
- **Kết quả kỳ vọng** $\operatorname{rank}(A)=1$.
- **Cách kiểm chứng** bỏ qua cột 1, đổi $R_1\leftrightarrow R_2$, rồi $R_4\leftarrow R_4-\tfrac12R_1$. Dạng bậc thang còn hàng $[0,2,0,4]$ và ba hàng không. Đối chiếu NumPy.
- **Giải thích** chỉ có một hàng độc lập dù có hai hàng khác 0 ban đầu.

### RNK-06 — Đổi hàng tìm pivot

- **Chức năng** tính hạng. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** phát hiện coi pivot đầu bằng 0 là toàn ma trận có hạng thấp hơn thực tế.
- **Đầu vào** $A=[0,1,2;2,3,4;4,6,8]$.
- **Kết quả kỳ vọng** $\operatorname{rank}(A)=2$.
- **Cách kiểm chứng** đổi $R_1\leftrightarrow R_2$, rồi $R_3\leftarrow R_3-2R_1$ được $[2,3,4;0,1,2;0,0,0]$. Đối chiếu NumPy.
- **Giải thích** pivot ở cột 1 và 2, hàng cuối phụ thuộc.

### RNK-07 — Hạng với số thực phân số

- **Chức năng** tính hạng. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** phát hiện ép nguyên hoặc đếm sai hàng tạo ra sau phép trừ.
- **Đầu vào** $A=[0.5,1,1.5;1,2,3;1.5,1,2.5]$.
- **Kết quả kỳ vọng** $\operatorname{rank}(A)=2$.
- **Cách kiểm chứng** $R_2\leftarrow R_2-2R_1$ và $R_3\leftarrow R_3-3R_1$ cho $[0.5,1,1.5;0,0,0;0,-2,-2]$. Đổi hai hàng cuối để được bậc thang. Đối chiếu NumPy.
- **Giải thích** hai pivot ở cột 1 và 2. Số liệu đều là các phân số nhị phân hữu hạn.

### RNK-08 — Hạng của ma trận gần phụ thuộc

- **Chức năng** tính hạng. **Loại Test** biên số học. **Trạng thái** chờ quy tắc số học.
- **Mục tiêu** tách hạng chính xác khỏi quyết định hạng số học.
- **Đầu vào** $N_\delta=[1,1;1,1+\delta]$, $\delta=10^{-12}$ chính xác.
- **Kết quả kỳ vọng** hạng chính xác là 2.
- **Cách kiểm chứng** $R_2\leftarrow R_2-R_1$ cho $[1,1;0,\delta]$ với hai hàng khác 0.
- **Giải thích** kết luận trên chấm động phải dùng giá trị máy và chính sách nhận biết 0. Ngưỡng SVD của thư viện và ngưỡng pivot có thể tạo quyết định khác nhau.

### RNK-09 — Hàng phụ thuộc với hệ số phức

- **Chức năng** tính hạng. **Loại Test** đặc biệt. **Trạng thái** xác định về miền số, chưa thực thi.
- **Mục tiêu** phát hiện bỏ phần ảo hoặc khử không được với hệ số phức.
- **Đầu vào** $A=[1,i;i,-1]$.
- **Kết quả kỳ vọng** $\operatorname{rank}(A)=1$.
- **Cách kiểm chứng** $R_2\leftarrow R_2-iR_1$ cho $[1,i;0,0]$, đối chiếu NumPy.
- **Giải thích** $i[1,i]=[i,-1]$ và hàng đầu khác 0.

## 8. Test Cases – Matrix Inverse

Ánh xạ [Spec, §§5.5.1–5.5.2]. Mọi ID INV áp dụng riêng cho **Gauss–Jordan** và **phụ hợp/định thức**. Với ca khả nghịch, so từng kết quả với ma trận chuẩn, so hai kết quả với nhau, kiểm tra cả $AB=I_n$ và $BA=I_n$ bằng phép nhân độc lập. Dạng trả về khi không khả nghịch hoặc ngoài miền còn chờ nhóm chốt. Mỗi phương pháp trên mọi INV áp dụng thêm §3.5, cả khi tính thành công lẫn khi báo không khả nghịch. PRES-05 và PRES-06 kiểm tra riêng nhánh thành công và nhánh dừng vì suy biến, gồm nguy cơ sửa dữ liệu qua ma trận ghép hoặc ma trận con.

### INV-01 — Khả nghịch cấp hai

- **Chức năng** hai phương pháp nghịch đảo. **Loại Test** cơ bản. **Trạng thái** xác định.
- **Mục tiêu** phát hiện sai chia định thức hoặc sai dấu phần tử.
- **Đầu vào** $A=[2,1;1,1]$.
- **Kết quả kỳ vọng** $A^{-1}=[1,-1;-1,2]$.
- **Cách kiểm chứng** bài H-04a tại §9, hai tích bằng $I_2$ và NumPy.
- **Giải thích** $\det(A)=1$, phụ hợp bằng $[1,-1;-1,2]$.

### INV-02 — Khả nghịch cấp ba và phụ hợp không đối xứng

- **Chức năng** hai phương pháp nghịch đảo. **Loại Test** cơ bản. **Trạng thái** xác định.
- **Mục tiêu** phát hiện quên chuyển vị ma trận phần phụ đại số hoặc biến đổi riêng khối trái.
- **Đầu vào** $K=[1,2,1;0,1,3;2,3,4]$.
- **Kết quả kỳ vọng** $K^{-1}=\tfrac15[-5,-5,5;6,2,-3;-2,1,1]$.
- **Cách kiểm chứng** bài H-04b tại §9 bằng Gauss–Jordan và phụ hợp, hai tích với $K$ và NumPy.
- **Giải thích** $\det(K)=5$, các phần tử không đối xứng giúp phát hiện chuyển vị sai.

### INV-03 — Đơn vị

- **Chức năng** hai phương pháp nghịch đảo. **Loại Test** biên. **Trạng thái** xác định.
- **Mục tiêu** kiểm tra phần tử trung hòa và khởi tạo khối phải.
- **Đầu vào** $A=I_3=[1,0,0;0,1,0;0,0,1]$.
- **Kết quả kỳ vọng** $A^{-1}=I_3$.
- **Cách kiểm chứng** $I_3I_3=I_3$ và $\det(I_3)=1$.
- **Giải thích** ma trận ghép đã có khối trái là đơn vị, phụ hợp cũng là đơn vị.

### INV-04 — Đường chéo có số âm và phân số

- **Chức năng** hai phương pháp nghịch đảo. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** kiểm tra nghịch đảo từng giá trị đường chéo và phần tử ngoài chéo bằng 0.
- **Đầu vào** $D=[2,0,0;0,-4,0;0,0,1/2]$.
- **Kết quả kỳ vọng** $D^{-1}=[1/2,0,0;0,-1/4,0;0,0,2]$.
- **Cách kiểm chứng** hai tích đường chéo, $\det(D)=-4$ và NumPy.
- **Giải thích** mọi phần tử đường chéo khác 0, tích với nghịch đảo vô hướng tương ứng bằng 1.

### INV-05 — Đổi hàng trên cả ma trận ghép

- **Chức năng** hai phương pháp nghịch đảo. **Loại Test** đặc biệt. **Trạng thái** xác định.
- **Mục tiêu** phát hiện dừng tại pivot 0 hoặc đổi hàng mà quên khối phải.
- **Đầu vào** $P=[0,2;3,4]$.
- **Kết quả kỳ vọng** $P^{-1}=[-2/3,1/3;1/2,0]$.
- **Cách kiểm chứng** bài H-04c tại §9, hai tích bằng $I_2$ và NumPy.
- **Giải thích** $\det(P)=-6\ne0$, hàng dưới cung cấp pivot khác 0.

### INV-06 — Suy biến cấp hai

- **Chức năng** hai phương pháp nghịch đảo. **Loại Test** biên. **Trạng thái** xác định, chờ dạng báo không khả nghịch.
- **Mục tiêu** phát hiện chia cho định thức hoặc pivot bằng 0.
- **Đầu vào** $A=[1,2;2,4]$.
- **Kết quả kỳ vọng** báo không khả nghịch.
- **Cách kiểm chứng** $\det(A)=0$, $R_2-2R_1=[0,0]$.
- **Giải thích** khối trái không thể trở thành $I_2$. Một kết quả NaN hoặc vô cực không biểu đạt được trạng thái không khả nghịch theo yêu cầu.

### INV-07 — Ma trận chữ nhật

- **Chức năng** hai phương pháp nghịch đảo. **Loại Test** lỗi đầu vào. **Trạng thái** xác định ngoài miền, chờ kiểu báo lỗi.
- **Mục tiêu** phát hiện trả giả nghịch đảo thay cho yêu cầu nghịch đảo vuông.
- **Đầu vào** $R=[1,-2,3;0,4,5]$ cấp $2\times3$.
- **Kết quả kỳ vọng** báo đầu vào ngoài miền do phải vuông.
- **Cách kiểm chứng** điều kiện trong [Spec, §5.5].
- **Giải thích** phép tìm nghịch đảo ở đây chỉ xác định cho ma trận vuông.

### INV-08 — Cấp một khác không

- **Chức năng** hai phương pháp nghịch đảo. **Loại Test** biên. **Trạng thái** đáp án xác định, cách xử lý phụ hợp nội bộ còn mở.
- **Mục tiêu** phát hiện thiếu trường hợp cơ sở của phụ hợp hoặc dùng nhầm phần tử gốc.
- **Đầu vào** $A=[-2]$.
- **Kết quả kỳ vọng** $A^{-1}=[-1/2]$.
- **Cách kiểm chứng** $(-2)(-1/2)=1$ và Gauss–Jordan chia hàng ghép cho $-2$.
- **Giải thích** có thể dùng công thức cấp một trực tiếp hoặc quy ước nội bộ $\operatorname{adj}([-2])=[1]$ theo lựa chọn nhóm. Đáp án cuối giống nhau.

### INV-09 — Cấp một bằng không

- **Chức năng** hai phương pháp nghịch đảo. **Loại Test** biên. **Trạng thái** xác định, chờ dạng báo không khả nghịch.
- **Mục tiêu** kiểm tra nhánh suy biến ngay ở cấp cơ sở.
- **Đầu vào** $A=[0]$ cấp $1\times1$.
- **Kết quả kỳ vọng** báo không khả nghịch.
- **Cách kiểm chứng** $\det(A)=0$, tích của $[0]$ với mọi ma trận cấp một là $[0]$.
- **Giải thích** không thể có tích bằng $[1]$.

### INV-10 — Nghịch đảo phức

- **Chức năng** hai phương pháp nghịch đảo. **Loại Test** đặc biệt. **Trạng thái** xác định về miền số, chưa thực thi.
- **Mục tiêu** phát hiện dùng chuyển vị liên hợp khi lập phụ hợp hoặc bỏ pivot thuần ảo.
- **Đầu vào** $A=[i,1;2,1+i]$.
- **Kết quả kỳ vọng** $A^{-1}=\tfrac1{-3+i}[1+i,-1;-2,i]$.
- **Cách kiểm chứng** bài H-04d tại §9, hai tích bằng $I_2$ và NumPy.
- **Giải thích** $\det(A)=-3+i\ne0$. Các phần phụ đại số được chuyển vị thông thường khi tạo phụ hợp.

### INV-11 — Gần suy biến

- **Chức năng** hai phương pháp nghịch đảo. **Loại Test** biên số học. **Trạng thái** chờ quy tắc số học.
- **Mục tiêu** phát hiện tự coi ma trận khả nghịch là suy biến hoặc chỉ dựa vào dư nhỏ.
- **Đầu vào** $N_\delta=[1,1;1,1+\delta]$, $\delta=10^{-12}$ chính xác.
- **Kết quả kỳ vọng** $N_\delta^{-1}=[10^{12}+1,-10^{12};-10^{12},10^{12}]$ trong hữu tỉ.
- **Cách kiểm chứng** công thức cấp hai, hai tích chính xác ở H-05 và tham chiếu cho dữ liệu máy theo §3.3.
- **Giải thích** kết quả có độ lớn cao và nhạy với phần tử góc dưới phải. Chính sách chấm động, khả nghịch số học và tiêu chí đạt giữ mở.

## 9. Các bài tính tay làm Oracle chuẩn

Các bài H dưới đây giải thích các ca đã có ID tại §§4–8. Chúng không được tính thành ca mới trong thống kê.

### 9.1. H-01 — Nhân chữ nhật của OP-09

Với $R=[1,-2,3;0,4,5]$ và $S=[2,1;-1,0;3,-2]$, chiều trong đều bằng 3 nên kết quả có shape $2\times2$. Tính đủ bốn phần tử

$$
\begin{aligned}
c_{11}&=1\cdot2+(-2)(-1)+3\cdot3=13,\\
c_{12}&=1\cdot1+(-2)\cdot0+3(-2)=-5,\\
c_{21}&=0\cdot2+4(-1)+5\cdot3=11,\\
c_{22}&=0\cdot1+4\cdot0+5(-2)=-10.
\end{aligned}
$$

Vậy $RS=[13,-5;11,-10]$. Đáp án này kiểm tra đủ tổng tích, vị trí phần tử và kích thước.

### 9.2. H-02 — Định thức cấp ba của DET-03

Đặt

$$
G=\begin{bmatrix}2&1&3\\4&1&2\\1&5&1\end{bmatrix}.
$$

**Laplace.** Ba ma trận con theo hàng đầu lần lượt có định thức $1-10=-9$, $4-2=2$ và $20-1=19$. Vì vậy

$$
\det(G)=2(-9)-1(2)+3(19)=-18-2+57=37.
$$

**Khử.** Dùng $R_2\leftarrow R_2-2R_1$ và $R_3\leftarrow R_3-\tfrac12R_1$, được

$$
\begin{bmatrix}2&1&3\\0&-1&-4\\0&9/2&-1/2\end{bmatrix}.
$$

Tiếp tục $R_3\leftarrow R_3+\tfrac92R_2$ cho

$$
U=\begin{bmatrix}2&1&3\\0&-1&-4\\0&0&-37/2\end{bmatrix}.
$$

Các phép cộng bội giữ nguyên định thức, nên $\det(G)=2(-1)(-37/2)=37$.

### 9.3. Kiểm chứng đặc điểm thuật toán

| Phương pháp | Ca có giá trị kiểm chứng | Bằng chứng cần xem khi có mã |
| --- | --- | --- |
| Laplace đệ quy | DET-03 và các cấp BM-01–BM-06 | Có ma trận con bằng bỏ đúng hàng/cột, dấu $(-1)^{i+j}$, lời gọi đệ quy trên cấp giảm và trường hợp cơ sở. Đáp án số đúng cần đi cùng bước tự cài đúng. |
| Khử định thức | DET-03, DET-10, DET-11 | Với phép khử theo cột của spec, DET-10 cần đổi hàng một lần và DET-11 hai lần. Lưu dấu theo tính chẵn lẻ và nhân với tích đường chéo của ma trận tam giác. |
| Nhân chuẩn hóa hàng nếu có | DET-09 | Nếu đã nhân từng hàng với các hệ số $s_h$, hoàn lại tích hệ số. Tổng quát $\det(A)=(-1)^q\prod u_{ii}/\prod s_h$. |
| Hạng | RNK-03, RNK-05, RNK-06 | Có bước đưa đến bậc thang, bỏ qua cột thiếu pivot hợp lệ, rồi đếm hàng khác 0. Hai pivot của RNK-03 nằm ở cột 1 và 3 trong lời giải mẫu. |
| Gauss–Jordan | INV-02, INV-05, INV-06 | Áp dụng mọi phép biến đổi hàng trên cả khối trái và khối phải, tìm ứng viên khi pivot hiện tại bằng 0, dừng trước khi chia cho pivot không hợp lệ. |
| Phụ hợp | INV-02, INV-08, INV-10 | Lập phần phụ đại số có dấu rồi chuyển vị thông thường. Xử lý cấp một theo lựa chọn được duyệt. Xét điều kiện định thức trước phép chia. |
| Nhân và lũy thừa tự cài | OP-08, OP-09, OP-16 | Có tổng tích theo (1.1), giữ thứ tự toán hạng và sử dụng phép nhân tự cài trong lũy thừa. |
| Dữ liệu làm việc riêng | PRES-01–PRES-06, mọi OP/REC/DET/RNK/INV và BM | Theo dõi nguồn của dữ liệu được ghi trong phép khử, ghép ma trận hoặc lập ma trận con, xác nhận các thay đổi chỉ tác động dữ liệu làm việc riêng. Kiểm tra ảnh chụp theo §3.5 cả sau kết quả thành công và sau phản hồi lỗi. |

Đây là tiêu chí kiểm tra tuân thủ phương pháp. Nếu hàm chỉ công bố kết quả cuối, có thể đọc mã và đối chiếu tính tay. Việc yêu cầu giao diện trả toàn bộ lịch sử biến đổi còn mở theo spec. Các dãy hàng khác do chiến lược pivot được duyệt vẫn hợp lệ nếu giữ bất biến và cho kết quả chuẩn.

### 9.4. H-03 — Hạng của RNK-03

Với

$$
W=\begin{bmatrix}
1&2&3&4\\
2&4&7&9\\
3&6&10&13
\end{bmatrix},
$$

thực hiện $R_2\leftarrow R_2-2R_1$ và $R_3\leftarrow R_3-3R_1$ được

$$
\begin{bmatrix}
1&2&3&4\\
0&0&1&1\\
0&0&1&1
\end{bmatrix}.
$$

Tiếp tục $R_3\leftarrow R_3-R_2$ được

$$
E=\begin{bmatrix}
1&2&3&4\\
0&0&1&1\\
0&0&0&0
\end{bmatrix}.
$$

$E$ có hai hàng khác 0 và cột dẫn đầu tăng từ 1 lên 3. Các phép biến đổi đều giữ hạng, suy ra $\operatorname{rank}(W)=2$. Ma trận vuông con lấy hàng 1, 2 và cột 1, 3 có định thức $1\cdot7-2\cdot3=1\ne0$, xác nhận thêm cận dưới 2.

### 9.5. H-04 — Các nghịch đảo chuẩn

**H-04a cho INV-01.** Với $A=[2,1;1,1]$,

$$
\det(A)=2\cdot1-1\cdot1=1,\qquad
\operatorname{adj}(A)=\begin{bmatrix}1&-1\\-1&2\end{bmatrix}.
$$

Do đó $B=A^{-1}=[1,-1;-1,2]$. Nhân theo hai thứ tự

$$
AB=\begin{bmatrix}2-1&-2+2\\1-1&-1+2\end{bmatrix}=I_2,\qquad
BA=\begin{bmatrix}2-1&1-1\\-2+2&-1+2\end{bmatrix}=I_2.
$$

**H-04b cho INV-02.** Khử trên ma trận ghép

$$
\left[\begin{array}{ccc|ccc}
1&2&1&1&0&0\\
0&1&3&0&1&0\\
2&3&4&0&0&1
\end{array}\right].
$$

Bước $R_3\leftarrow R_3-2R_1$, rồi $R_3\leftarrow R_3+R_2$ cho

$$
\left[\begin{array}{ccc|ccc}
1&2&1&1&0&0\\
0&1&3&0&1&0\\
0&0&5&-2&1&1
\end{array}\right].
$$

Chuẩn hóa $R_3\leftarrow R_3/5$, sau đó $R_2\leftarrow R_2-3R_3$ và $R_1\leftarrow R_1-R_3$ được

$$
\left[\begin{array}{ccc|ccc}
1&2&0&7/5&-1/5&-1/5\\
0&1&0&6/5&2/5&-3/5\\
0&0&1&-2/5&1/5&1/5
\end{array}\right].
$$

Cuối cùng $R_1\leftarrow R_1-2R_2$ cho

$$
\left[\begin{array}{ccc|ccc}
1&0&0&-1&-1&1\\
0&1&0&6/5&2/5&-3/5\\
0&0&1&-2/5&1/5&1/5
\end{array}\right].
$$

Lấy khối phải làm $K^{-1}$. Từ các pivot khử xuôi, $\det(K)=1\cdot1\cdot5=5$.

Đối chiếu riêng bằng phụ hợp. Chín phần phụ đại số được tính như sau

$$
\begin{aligned}
C_{11}&=1\cdot4-3\cdot3=-5,&
C_{12}&=-(0\cdot4-3\cdot2)=6,&
C_{13}&=0\cdot3-1\cdot2=-2,\\
C_{21}&=-(2\cdot4-1\cdot3)=-5,&
C_{22}&=1\cdot4-1\cdot2=2,&
C_{23}&=-(1\cdot3-2\cdot2)=1,\\
C_{31}&=2\cdot3-1\cdot1=5,&
C_{32}&=-(1\cdot3-1\cdot0)=-3,&
C_{33}&=1\cdot1-2\cdot0=1.
\end{aligned}
$$

Vì thế

$$
C=\begin{bmatrix}-5&6&-2\\-5&2&1\\5&-3&1\end{bmatrix},\quad
Q=C^T=\begin{bmatrix}-5&-5&5\\6&2&-3\\-2&1&1\end{bmatrix},\quad
K^{-1}=Q/5.
$$

Khai triển theo hàng đầu cũng cho $-5+2\cdot6-2=5$. Hai tích để rà độc lập là

$$
KQ=
\begin{bmatrix}
-5+12-2&-5+4+1&5-6+1\\
6-6&2+3&-3+3\\
-10+18-8&-10+6+4&10-9+4
\end{bmatrix}=5I_3,
$$

$$
QK=
\begin{bmatrix}
-5+10&-10-5+15&-5-15+20\\
6-6&12+2-9&6+6-12\\
-2+2&-4+1+3&-2+3+4
\end{bmatrix}=5I_3.
$$

**H-04c cho INV-05.** Với $P=[0,2;3,4]$, ghép $(P\mid I_2)$ và đổi hai hàng

$$
\left[\begin{array}{cc|cc}0&2&1&0\\3&4&0&1\end{array}\right]
\longrightarrow
\left[\begin{array}{cc|cc}3&4&0&1\\0&2&1&0\end{array}\right].
$$

Lấy $R_2\leftarrow R_2/2$, rồi $R_1\leftarrow R_1-4R_2$ và $R_1\leftarrow R_1/3$ cho

$$
\left[\begin{array}{cc|cc}1&0&-2/3&1/3\\0&1&1/2&0\end{array}\right].
$$

Công thức phụ hợp cũng cho $\operatorname{adj}(P)=[4,-2;-3,0]$ và $\det(P)=-6$. Kiểm tra hai tích

$$
PP^{-1}=\begin{bmatrix}1&0\\-2+2&1\end{bmatrix}=I_2,\qquad
P^{-1}P=\begin{bmatrix}1&-4/3+4/3\\0&1\end{bmatrix}=I_2.
$$

**H-04d cho INV-10, miền phức.** Với $A=[i,1;2,1+i]$, đặt $d=-3+i$, $Q=[1+i,-1;-2,i]$. Công thức cấp hai cho $d\ne0$ và $A^{-1}=Q/d$. Tính trực tiếp

$$
AQ=
\begin{bmatrix}
i(1+i)-2&-i+i\\
2(1+i)-2(1+i)&-2+(1+i)i
\end{bmatrix}=dI_2,
$$

$$
QA=
\begin{bmatrix}
(1+i)i-2&(1+i)-(1+i)\\
-2i+2i&-2+i(1+i)
\end{bmatrix}=dI_2.
$$

Hai tích xác nhận đáp án mà không cần tự chọn chiến lược pivot phức.

### 9.6. H-05 — Ma trận gần suy biến

Với $N_\delta$ ở §3.3, khử $R_2-R_1$ cho đường chéo $1,\delta$. Vì $\delta=10^{-12}\ne0$, hạng chính xác là 2 và định thức là $\delta$. Công thức cấp hai cho

$$
B_\delta=\frac1\delta
\begin{bmatrix}1+\delta&-1\\-1&1\end{bmatrix}.
$$

Nhân tử số của $B_\delta$ với $N_\delta$ theo cả hai thứ tự cho

$$
N_\delta
\begin{bmatrix}1+\delta&-1\\-1&1\end{bmatrix}
=
\begin{bmatrix}\delta&0\\0&\delta\end{bmatrix},
\quad
\begin{bmatrix}1+\delta&-1\\-1&1\end{bmatrix}
N_\delta
=
\begin{bmatrix}\delta&0\\0&\delta\end{bmatrix}.
$$

Vậy $B_\delta=[10^{12}+1,-10^{12};-10^{12},10^{12}]$. Đây là đáp án hữu tỉ cho dữ liệu hữu tỉ đã nêu. Với dữ liệu máy, thay bằng $\delta_{\rm máy}$ để có cùng cách tính tham chiếu.

## 10. Kiểm chứng bằng tính chất toán học

Sáu ca PROP bổ sung các quan hệ giữa chức năng. Đáp án cố định được tính trước để tránh chỉ so hai biểu thức cùng được tính sai.

### PROP-01 — Chuyển vị của tổng

- **Chức năng** cộng và chuyển vị. **Loại Test** tính chất. **Trạng thái** xác định.
- **Mục tiêu** phát hiện sai ánh xạ chỉ số hoặc cộng trước/sau chuyển vị không nhất quán.
- **Đầu vào** $A=[1,-2;3,4]$, $B=[0,5;-1,2]$.
- **Kết quả kỳ vọng** $(A+B)^T=A^T+B^T=[1,2;3,6]$.
- **Cách kiểm chứng** tính $A+B=[1,3;2,6]$ và hai ma trận chuyển vị theo phần tử.
- **Giải thích** công thức $(A+B)^T=A^T+B^T$ cần $A,B$ cùng shape. Mỗi vế phải khớp ma trận chuẩn.

### PROP-02 — Chuyển vị của tích

- **Chức năng** nhân và chuyển vị. **Loại Test** tính chất. **Trạng thái** xác định.
- **Mục tiêu** phát hiện giữ nguyên thứ tự thừa số khi chuyển vị tích.
- **Đầu vào** $R=[1,-2,3;0,4,5]$, $S=[2,1;-1,0;3,-2]$.
- **Kết quả kỳ vọng** $(RS)^T=S^TR^T=[13,11;-5,-10]$.
- **Cách kiểm chứng** H-01 và nhân độc lập hai ma trận chuyển vị.
- **Giải thích** công thức $(RS)^T=S^TR^T$ dùng khi tích $RS$ tồn tại. Thứ tự bị đảo và shape của mỗi vế là $2\times2$.

### PROP-03 — Kết hợp của phép nhân

- **Chức năng** nhân. **Loại Test** tính chất. **Trạng thái** xác định.
- **Mục tiêu** phát hiện xử lý sai shape trung gian hoặc sai chỉ số tích.
- **Đầu vào** $R=[1,-2,3;0,4,5]$, $S=[2,1;-1,0;3,-2]$, $C=[1;-1]$.
- **Kết quả kỳ vọng** $(RS)C=R(SC)=[18;21]$ cấp $2\times1$.
- **Cách kiểm chứng** $RS=[13,-5;11,-10]$, $SC=[1;-1;5]$, rồi nhân với cột tương ứng.
- **Giải thích** kích thước $2\times3$, $3\times2$, $2\times1$ bảo đảm cả hai cách nhóm đều tồn tại.

### PROP-04 — Định thức tích

- **Chức năng** nhân và hai phương pháp định thức. **Loại Test** tính chất. **Trạng thái** xác định.
- **Mục tiêu** đối chiếu đồng thời tích và dấu định thức qua đáp án độc lập.
- **Đầu vào** $A=[1,2;3,4]$, $B=[2,0;1,-1]$.
- **Kết quả kỳ vọng** $AB=[4,-2;10,-4]$, $\det(A)=-2$, $\det(B)=-2$, $\det(AB)=4=\det(A)\det(B)$.
- **Cách kiểm chứng** tính tay bốn tổng tích và ba định thức cấp hai.
- **Giải thích** $\det(AB)=\det(A)\det(B)$ cần hai ma trận vuông cùng cấp. Giá trị 4 giúp tránh dùng tính chất đơn lẻ như một kết luận đầy đủ.

### PROP-05 — Chuyển vị và các biến đổi định thức

- **Chức năng** hai phương pháp định thức. **Loại Test** tính chất. **Trạng thái** xác định.
- **Mục tiêu** phát hiện sai dấu đổi hàng, sai hệ số nhân hàng hoặc nhầm cộng bội làm đổi định thức.
- **Đầu vào** $A=[1,2;3,4]$, $T=A^T=[1,3;2,4]$, $S=[3,4;1,2]$, $D=[-3,-6;3,4]$, $E=[1,2;5,8]$.
- **Kết quả kỳ vọng** $\det(A)=-2$, $\det(T)=-2$, $\det(S)=2$, $\det(D)=6$, $\det(E)=-2$.
- **Cách kiểm chứng** tính tay từng hiệu hai tích.
- **Giải thích** ma trận vuông cho $\det(A^T)=\det(A)$. Đổi hai hàng tạo $S$ và đổi dấu. Nhân riêng hàng 1 với $-3$ tạo $D$ và nhân định thức với $-3$. Cộng $2R_1$ vào $R_2$ tạo $E$ và giữ định thức. Các phép biến đổi dùng hai hàng khác nhau.

### PROP-06 — Hạng qua chuyển vị và biến đổi sơ cấp

- **Chức năng** hạng. **Loại Test** tính chất. **Trạng thái** xác định.
- **Mục tiêu** phát hiện lệ thuộc sai vào chiều ma trận, thứ tự hàng hoặc độ lớn hàng.
- **Đầu vào** $W=[1,2,3,4;2,4,7,9;3,6,10,13]$, $W^T=[1,2,3;2,4,6;3,7,10;4,9,13]$, $V=[3,6,10,13;4,8,14,18;1,2,3,4]$.
- **Kết quả kỳ vọng** cả ba hạng đều bằng 2.
- **Cách kiểm chứng** H-03 cho $W$. Với $W^T$, trừ $2,3,4$ lần hàng 1 lần lượt khỏi hàng 2, 3, 4 cho các hàng $[0,0,0]$, $[0,1,1]$, $[0,1,1]$, rồi đổi hàng và khử để còn hai hàng khác 0.
- **Giải thích** $\operatorname{rank}(W^T)=\operatorname{rank}(W)$. Đổi hàng 1 với 3 của $W$, rồi nhân hàng 2 với $2\ne0$ cho $V$. Các phép này bảo toàn hạng, cùng phép cộng bội đã dùng ở H-03.

Các tính chất còn lại được kiểm chứng bằng các ID chức năng đã có.

| Công thức | Điều kiện | Ca minh họa và kết quả chuẩn | Ý nghĩa |
| --- | --- | --- | --- |
| $I_mA=AI_n=A$ | $A$ cấp $m\times n$ | OP-11 cho $R$ cấp $2\times3$, cả hai tích bằng $[1,-2,3;0,4,5]$ | Kiểm tra hai cấp đơn vị đúng phía. |
| $AO_{n\times p}=O_{m\times p}$, $O_{p\times m}A=O_{p\times n}$ | Các chiều khớp như công thức | OP-12 cho kết quả $O_{2\times2}$ và $O_{3\times3}$ | Kiểm tra shape và phép tích với 0. |
| $\det(U)=\prod u_{ii}$ | $U$ vuông, tam giác | DET-09 cho $-24$ | Kiểm tra đường chéo và hệ số nếu có chuẩn hóa. |
| $\operatorname{rank}(O)=0$, $\operatorname{rank}(I_n)=n$ | Kích thước dương | RNK-01 bằng 0, RNK-02 bằng 3 | Xác nhận hai đầu của miền hạng. |
| $AA^{-1}=A^{-1}A=I_n$ | $A$ vuông khả nghịch | INV-01, INV-02, INV-05, INV-10, lời giải H-04 | Kiểm tra cả hai tích và đối chiếu đáp án cố định. |
| $I_n^{-1}=I_n$ | Đơn vị cấp dương | INV-03 cho $I_3$ | Kiểm tra khởi tạo và nghịch đảo của phần tử trung hòa. |
| $\operatorname{diag}(d_j)^{-1}=\operatorname{diag}(1/d_j)$ | Mọi $d_j\ne0$ | INV-04 cho $\operatorname{diag}(1/2,-1/4,2)$ | Kiểm tra phép chia và giá trị ngoài chéo. |
| $A$ khả nghịch $\Leftrightarrow\det(A)\ne0$ | $A$ vuông trên trường số, số học chính xác | INV-05 cùng DET-10 có $\det=-6$ và có nghịch đảo. INV-06 có $\det=0$ và không có nghịch đảo. | Kiểm tra trạng thái suy biến. Gần suy biến áp dụng §3.3. |

### 10.1. Các ca bảo toàn đầu vào

Các ca PRES xác nhận hợp đồng bảo toàn tại [Spec, §6] và dùng trình tự §3.5. Dữ liệu có nhiều lời gọi được tạo lại từ chuẩn cho từng lời gọi, mỗi lời gọi có ảnh chụp độc lập và kết quả đối chiếu riêng. Các đáp án toán học được dẫn tới ID gốc để truy vết. Sáu ID này kiểm tra thêm trạng thái đầu vào và được thống kê riêng.

| Nhóm chức năng | Điều khoản Spec | ID bảo toàn tập trung | Áp dụng rộng trên bộ ca hiện có |
| --- | --- | --- | --- |
| Phép toán ma trận | §§5.1.1–5.1.5 và §6 | PRES-01 | Mọi OP, gồm cả hai toán hạng của cộng/nhân và các nhánh lỗi đã được duyệt |
| Nhận dạng | §§5.2.1–5.2.6 và §6 | PRES-02 | Mọi REC, gồm ma trận phức thuộc miền số đã chốt |
| Định thức Laplace và khử | §§5.3.1–5.3.2 và §6 | PRES-03 | Mọi DET và BM, kiểm riêng từng phương pháp |
| Hạng | §5.4 và §6 | PRES-04 | Mọi RNK, gồm hạng 0 và hạng thiếu |
| Nghịch đảo Gauss–Jordan và phụ hợp | §§5.5.1–5.5.2 và §6 | PRES-05, PRES-06 | Mọi INV, gồm khả nghịch, suy biến và ngoài miền |

#### PRES-01 — Bảo toàn trong năm phép toán

- **Chức năng** chuyển vị, chuyển vị liên hợp, cộng, nhân và lũy thừa. **Loại Test** hợp đồng đầu vào. **Trạng thái** yêu cầu xác định, chưa thực thi.
- **Mục tiêu** phát hiện dùng ma trận của người gọi làm nơi chứa kết quả, thay đổi một trong hai toán hạng, hoặc làm đổi cơ số khi tính lũy thừa.
- **Đầu vào** $A=[1,-2;3,4]$, $B=[0,5;-1,2]$ và $J=[1,2;0,1]$. Các lời gọi riêng gồm chuyển vị $A$, chuyển vị liên hợp $A$, cộng $A+B$, nhân $AB$, lũy thừa $J^1$ và $J^3$.
- **Kết quả kỳ vọng** hai phép chuyển vị trên $A$ cho $[1,3;-2,4]$, tổng cho $[1,3;2,6]$, tích cho $[2,1;-4,23]$, hai lũy thừa lần lượt cho $J$ và $[1,6;0,1]$. Sau mỗi lời gọi, mọi toán hạng đã truyền giữ nguyên hình dạng $2\times2$ và các giá trị ban đầu ghi trên.
- **Cách kiểm chứng** chụp độc lập dữ liệu trước mỗi lời gọi và so chính xác ngay sau lời gọi theo §3.5. Đối chiếu đáp án với OP-01, định nghĩa liên hợp trên số thực, OP-06, OP-08, OP-15 và OP-16.
- **Giải thích** năm phép có kết quả rõ ràng với dữ liệu thực. Quy tắc bảo toàn áp dụng cả trường hợp $k=1$. Các ca phức áp dụng §3.5 trên miền số đã chốt. Các ca số mũ còn mở tiếp tục áp dụng §3.5 khi nhánh phạm vi tương ứng được duyệt.

#### PRES-02 — Bảo toàn khi nhận dạng

- **Chức năng** sáu phép nhận dạng. **Loại Test** hợp đồng đầu vào. **Trạng thái** yêu cầu xác định, chưa thực thi.
- **Mục tiêu** phát hiện nhận dạng bằng cách khử, sắp xếp hàng hoặc đặt phần tử về 0 ngay trên đầu vào.
- **Đầu vào** $C=[2,1;1,3]$, mỗi phép nhận dạng dùng một đầu vào mới có giá trị $C$.
- **Kết quả kỳ vọng** theo thứ tự bậc thang, tam giác trên, tam giác dưới, đường chéo, đối xứng, Hermitian là $(\text{sai},\text{sai},\text{sai},\text{sai},\text{đúng},\text{đúng})$. Sau mỗi lời gọi, đầu vào vẫn là $[2,1;1,3]$ cấp $2\times2$.
- **Cách kiểm chứng** ảnh chụp độc lập và so chính xác theo §3.5, kết hợp kiểm tra phần tử theo [Spec, §5.2].
- **Giải thích** hai hàng cùng cột dẫn đầu 1, cả hai phía đường chéo đều có phần tử khác 0, và hai phần tử đối ứng bằng nhau. Ma trận thực đối xứng cũng là Hermitian.

#### PRES-03 — Bảo toàn trong cả hai cách tính định thức

- **Chức năng** Laplace đệ quy và khử về tam giác. **Loại Test** hợp đồng đầu vào. **Trạng thái** yêu cầu xác định, chưa thực thi.
- **Mục tiêu** phát hiện sửa ma trận gốc khi tạo ma trận con hoặc khử, và sửa hàng của người gọi khi chọn pivot.
- **Đầu vào** $G=[2,1,3;4,1,2;1,5,1]$ và $P=[0,2;3,4]$, từng ma trận được gọi riêng với từng phương pháp.
- **Kết quả kỳ vọng** định thức $G$ bằng 37, của $P$ bằng $-6$. Sau từng lời gọi, $G$ giữ nguyên cả chín phần tử và shape $3\times3$, $P$ giữ nguyên bốn phần tử và shape $2\times2$.
- **Cách kiểm chứng** ảnh chụp độc lập theo §3.5, đối chiếu DET-03, DET-10 và H-02. Rà luồng tạo ma trận con và dữ liệu làm việc trong §9.3.
- **Giải thích** $G$ kích hoạt bài toán con trong Laplace và phép cập nhật phần tử trong khử. $P$ có pivot đầu bằng 0 nhưng có hàng để đổi. Mỗi phương pháp phải tự bảo toàn đầu vào, mỗi kết quả được đánh giá riêng.

#### PRES-04 — Bảo toàn khi khử để tìm hạng

- **Chức năng** tính hạng. **Loại Test** hợp đồng đầu vào. **Trạng thái** yêu cầu xác định, chưa thực thi.
- **Mục tiêu** phát hiện trả đúng hạng nhưng để lại dạng bậc thang trên ma trận của người gọi.
- **Đầu vào** $W=[1,2,3,4;2,4,7,9;3,6,10,13]$.
- **Kết quả kỳ vọng** hạng bằng 2. Sau lời gọi, đầu vào vẫn là $W$ cấp $3\times4$ với đủ 12 giá trị ban đầu.
- **Cách kiểm chứng** ảnh chụp độc lập và so chính xác theo §3.5, đáp án hạng theo RNK-03 và H-03.
- **Giải thích** biến đổi hàng cần tạo hàng không và các pivot ở những cột khác nhau trong lời giải mẫu. Dạng bậc thang thuộc dữ liệu làm việc hoặc kết quả trung gian theo giao diện được duyệt.

#### PRES-05 — Bảo toàn khi tìm nghịch đảo khả nghịch

- **Chức năng** Gauss–Jordan và phụ hợp/định thức. **Loại Test** hợp đồng đầu vào. **Trạng thái** yêu cầu xác định, chưa thực thi.
- **Mục tiêu** phát hiện sửa khối $A$ của người gọi khi ghép với đơn vị, hoặc sửa $A$ qua ma trận con khi tính các phần phụ đại số.
- **Đầu vào** $K=[1,2,1;0,1,3;2,3,4]$, tạo lại giá trị $K$ cho mỗi phương pháp.
- **Kết quả kỳ vọng** mỗi nghịch đảo là $\tfrac15[-5,-5,5;6,2,-3;-2,1,1]$. Sau từng lời gọi, ma trận của người gọi vẫn là $K$ cấp $3\times3$ với đủ chín giá trị ban đầu.
- **Cách kiểm chứng** ảnh chụp độc lập theo §3.5, đối chiếu INV-02 và hai tích trong H-04b. Với nhánh phụ hợp, rà tính độc lập của các ma trận làm việc khi xác định định thức của $K$ và các ma trận con.
- **Giải thích** cả hai phương pháp đều có thao tác trung gian có thể sửa dữ liệu. Những thao tác đó phải giữ riêng khỏi $K$ của người gọi. Ca này đồng thời giữ tiêu chí kết quả đúng và đầu vào nguyên trạng.

#### PRES-06 — Bảo toàn khi báo suy biến sau biến đổi

- **Chức năng** tìm nghịch đảo, ưu tiên nhánh Gauss–Jordan và đối chiếu thêm nhánh phụ hợp. **Loại Test** hợp đồng đầu vào và nhánh báo không khả nghịch. **Trạng thái** yêu cầu bảo toàn xác định, dạng báo không khả nghịch chờ giao diện, chưa thực thi.
- **Mục tiêu** phát hiện dữ liệu bị sửa dở khi hàm kết thúc bằng trạng thái hoặc ngoại lệ sau khi đã biến đổi một phần.
- **Đầu vào** $S=[1,2,3;2,4,6;1,1,1]$, tạo lại giá trị $S$ trước mỗi phương pháp.
- **Kết quả kỳ vọng** báo không khả nghịch vì $\det(S)=0$ và hạng bằng 2. Ngay sau khi hàm trả trạng thái hoặc phát sinh lỗi, đầu vào vẫn là $[1,2,3;2,4,6;1,1,1]$ cấp $3\times3$.
- **Cách kiểm chứng** chụp độc lập $S$ trước lời gọi. Thu nhận phản hồi của hàm rồi luôn đối chiếu $S$ với ảnh chụp theo §3.5 trước mọi thao tác khôi phục. Một chứng chỉ tính tay là $R_2\leftarrow R_2-2R_1$, $R_3\leftarrow R_3-R_1$, sau đó đổi hai hàng cuối, cho $[1,2,3;0,-1,-2;0,0,0]$.
- **Giải thích** dãy trên có các phép khử trước khi kết luận thiếu pivot cuối. Dãy thực tế có thể khác theo pivot. Khi rà hiện thực, ghi nhận nhánh đã đi qua. Nếu một phương pháp kết luận suy biến sớm, ghi kết quả kiểm tra nhánh thoát sớm đó. Việc bao phủ nhánh Gauss–Jordan đã khử rồi dừng cần bằng chứng về nhánh thực tế trước khi xác nhận hoàn thành kiểm chứng. Giá trị định thức 0 cũng theo quan hệ hàng 2 bằng hai lần hàng 1. Định thức con ở hàng 1, 3 và cột 1, 2 bằng $1-2=-1\ne0$ xác nhận hạng ít nhất 2.

## 11. Oracle cho Benchmark định thức

### 11.1. Dữ liệu xác định và đáp án

Đề xuất dùng sáu ma trận đặc có cấp từ 2 tới 7. Đặt $A_n$ là khối gồm $n$ hàng đầu và $n$ cột đầu của ma trận cụ thể

$$
A_7=\begin{bmatrix}
1&2&3&1&2&3&1\\
2&6&10&8&6&10&8\\
3&10&20&21&19&20&21\\
1&8&21&35&34&33&35\\
2&6&19&34&54&53&49\\
3&10&20&33&53&82&75\\
1&8&21&35&49&75&111
\end{bmatrix}.
$$

Như vậy mỗi $A_n$ được xác định đầy đủ, không cần chọn dữ liệu ngẫu nhiên. Cơ sở đáp án là đẳng thức nhân ma trận

$$
A_7=L_7D_7L_7^T,\qquad D_7=\operatorname{diag}(1,2,3,4,5,6,7),
$$

$$
L_7=\begin{bmatrix}
1&0&0&0&0&0&0\\
2&1&0&0&0&0&0\\
3&2&1&0&0&0&0\\
1&3&2&1&0&0&0\\
2&1&3&2&1&0&0\\
3&2&1&3&2&1&0\\
1&3&2&1&3&2&1
\end{bmatrix}.
$$

Khối đầu $A_n$ tương ứng với $L_nD_nL_n^T$, vì $L_7$ tam giác dưới. Tính chất định thức tích, chuyển vị và tam giác cho $\det(A_n)=1\cdot(1\cdot2\cdots n)\cdot1=n!$. Ví dụ phần tử $(3,2)$ bằng $3\cdot1\cdot2+2\cdot2\cdot1=10$, phần tử $(4,4)$ bằng $1^2+3^2\cdot2+2^2\cdot3+4=35$. Toàn bộ ma trận được kiểm tra bằng phép nhân thư viện độc lập. Dùng phân tích này để xác định oracle của dữ liệu.

### BM-01 — Cấp hai

- **Chức năng** benchmark hai cách tính định thức. **Loại Test** benchmark. **Trạng thái** bộ đo đề xuất, chưa thực thi.
- **Mục tiêu** có điểm đầu cho so sánh chi phí, nhận diện chi phí cố định.
- **Đầu vào** $A_2=[1,2;2,6]$.
- **Kết quả kỳ vọng** cả hai định thức bằng $2!=2$. Thời gian chưa xác định.
- **Cách kiểm chứng** $1\cdot6-2\cdot2=2$ và đẳng thức phân tích tại §11.1.
- **Giải thích** cấp nhỏ có thể chịu ảnh hưởng lớn của chi phí gọi hàm.

### BM-02 — Cấp ba

- **Chức năng** benchmark hai cách tính định thức. **Loại Test** benchmark. **Trạng thái** bộ đo đề xuất, chưa thực thi.
- **Mục tiêu** bắt đầu quan sát khai triển thành các định thức con cấp hai.
- **Đầu vào** $A_3=[1,2,3;2,6,10;3,10,20]$.
- **Kết quả kỳ vọng** cả hai định thức bằng $3!=6$. Thời gian chưa xác định.
- **Cách kiểm chứng** $20-2(40-30)+3(20-18)=20-20+6=6$ và §11.1.
- **Giải thích** dữ liệu đặc, định thức khác 0.

### BM-03 — Cấp bốn

- **Chức năng** benchmark hai cách tính định thức. **Loại Test** benchmark. **Trạng thái** bộ đo đề xuất, chưa thực thi.
- **Mục tiêu** tăng độ sâu và số nhánh đệ quy trên cùng họ dữ liệu.
- **Đầu vào** $A_4=[1,2,3,1;2,6,10,8;3,10,20,21;1,8,21,35]$.
- **Kết quả kỳ vọng** cả hai định thức bằng $4!=24$. Thời gian chưa xác định.
- **Cách kiểm chứng** $A_4=L_4D_4L_4^T$ và đối chiếu định thức thư viện ở ngoài vùng đo.
- **Giải thích** $L_4$ có đường chéo toàn 1, nên định thức bằng tích 1, 2, 3, 4.

### BM-04 — Cấp năm

- **Chức năng** benchmark hai cách tính định thức. **Loại Test** benchmark. **Trạng thái** bộ đo đề xuất, chưa thực thi.
- **Mục tiêu** cung cấp cấp trung gian để quan sát xu hướng tăng.
- **Đầu vào** $A_5$ là khối $5\times5$ đầu của $A_7$ ở §11.1, hàng cuối là $[2,6,19,34,54]$.
- **Kết quả kỳ vọng** cả hai định thức bằng $5!=120$. Thời gian chưa xác định.
- **Cách kiểm chứng** phân tích $L_5D_5L_5^T$ và đối chiếu thư viện.
- **Giải thích** dữ liệu được cố định bằng toàn bộ khối chỉ định, không phụ thuộc phiên sinh ngẫu nhiên.

### BM-05 — Cấp sáu

- **Chức năng** benchmark hai cách tính định thức. **Loại Test** benchmark. **Trạng thái** bộ đo đề xuất, chưa thực thi.
- **Mục tiêu** tăng khối lượng công việc để so xu hướng Laplace và khử.
- **Đầu vào** $A_6$ là khối $6\times6$ đầu của $A_7$, hàng cuối là $[3,10,20,33,53,82]$.
- **Kết quả kỳ vọng** cả hai định thức bằng $6!=720$. Thời gian chưa xác định.
- **Cách kiểm chứng** phân tích $L_6D_6L_6^T$ và đối chiếu thư viện.
- **Giải thích** ma trận đặc và khả nghịch, tránh trường hợp dừng ngay do hàng hoặc cột không.

### BM-06 — Cấp bảy

- **Chức năng** benchmark hai cách tính định thức. **Loại Test** benchmark. **Trạng thái** bộ đo đề xuất, chưa thực thi.
- **Mục tiêu** có điểm cấp cao nhất của dải đề xuất.
- **Đầu vào** toàn bộ $A_7$ tại §11.1.
- **Kết quả kỳ vọng** cả hai định thức bằng $7!=5040$. Thời gian chưa xác định.
- **Cách kiểm chứng** $L_7D_7L_7^T$ và đối chiếu thư viện.
- **Giải thích** phép nhân đường chéo của $D_7$ cho đáp án độc lập với hai hàm tự cài.

### 11.2. Kế hoạch đo đề xuất

Khi có mã và được duyệt, kiểm tra tính đúng của từng phương pháp với sáu đáp án chuẩn ở ngoài vùng đo. Giữ dữ liệu chuẩn $A_n$ tại §11.1 làm nguồn đối chiếu. Trước từng lời gọi của từng phương pháp và từng lần lặp, chuẩn bị một ma trận đầu vào mới có cùng hình dạng và giá trị với $A_n$, đồng thời lưu ảnh chụp độc lập theo §3.5. Hàm phải tạo dữ liệu làm việc riêng nếu cần khử hoặc sửa phần tử. Ngay sau mỗi lời gọi, kiểm tra kết quả và đối chiếu ma trận đã truyền với ảnh chụp, ở ngoài vùng đo. Dữ liệu dùng cho phương pháp tiếp theo cũng được tạo lại từ chuẩn $A_n$. Dữ liệu của thư viện đối chiếu được giữ độc lập.

Cần phân biệt dữ liệu chuẩn, đầu vào của người gọi, dữ liệu làm việc riêng bên trong hàm và ảnh chụp phục vụ kiểm chứng. Chi phí chuẩn bị đầu vào, chụp/so trạng thái và đối chiếu đáp án được ghi tách khỏi vùng đo theo phương án được duyệt. Nếu hàm tạo bản sao bên trong để đáp ứng Spec, chi phí đó thuộc hoạt động của lời gọi và cần được phản ánh trong mô tả phép đo. Một kết quả đúng nhưng làm đổi đầu vào phải được ghi là vi phạm Spec. Chỉ các lượt đáp ứng cả tính đúng và bảo toàn mới đủ cơ sở cho phân tích hiệu năng hợp lệ.

Có thể đề xuất một lần chạy chuẩn bị và năm lần đo cho mỗi cặp cấp/phương pháp, báo trung vị cùng giá trị nhỏ nhất và lớn nhất. Số lần này, dải cấp 2–7, đồng hồ, đơn vị và cách tổ chức lượt đo đều là đề xuất để phê duyệt. Một phương án là chuẩn bị và sao chép dữ liệu ở ngoài vùng đo, còn chi phí xử lý nội bộ của hàm thuộc thời gian thực thi. Cần công bố ranh giới thời gian cho cả hai phương pháp và giữ cùng nguyên tắc.

Mỗi bản ghi sau này cần có ID dữ liệu, cấp, kiểu số, phiên bản môi trường, phương pháp, kết quả tính và sai số, thời gian từng lượt và thống kê tổng hợp. Tách thời gian sinh dữ liệu, đối chiếu thư viện và xuất kết quả khỏi thời gian thuật toán theo phương án được duyệt.

Phân tích lý thuyết của [Đề] và [Spec, §5.3.3] là $O(n!)$ cho khai triển Laplace đầy đủ và $O(n^3)$ cho khử tam giác thông thường. Việc dữ liệu chuẩn có $\det(A_n)=n!$ là công thức giá trị của định thức. Độ phức tạp Laplace xuất phát từ cây đệ quy $n$ nhánh cấp $n-1$.

Dải nhỏ và một họ ma trận có cấu trúc chỉ cung cấp dữ liệu quan sát. Tối ưu bỏ nhánh 0, nhận biết sớm ma trận con suy biến, chọn hàng/cột khai triển và chi phí sao chép có thể ảnh hưởng thời gian thực. Cần ghi cách thuật toán xử lý các tình huống đó trước khi diễn giải. Một lần đo nhanh hơn hoặc chậm hơn ở cấp nhỏ chưa xác lập được độ phức tạp tiệm cận. Dải lớn hơn hoặc họ dữ liệu bổ sung được cân nhắc khi đã biết chi phí thực thi và có quyết định của nhóm.

## 12. Các vấn đề chưa chốt

### 12.1. Ảnh hưởng của quyết định trong spec

Bảo toàn dữ liệu đầu vào đã được chốt tại [Spec, §6] và được kiểm chứng bằng §3.5 cùng PRES-01–PRES-06. Miền số thực và phức đã được chốt tại [Spec, §8] và §2.4 của tài liệu này. Các nội dung còn mở về kiểu dữ liệu hoặc quan hệ bộ nhớ của kết quả trả về tiếp tục theo Spec.

| Vấn đề mở | Ca chịu ảnh hưởng | Quyết định cần xem xét |
| --- | --- | --- |
| Số mũ 0, âm và quy tắc kiểu số mũ | OP-17, OP-18, OP-20, IN-05 | Chấp nhận những số mũ nào, có chuyển số thực nguyên sang số nguyên hay không, cách báo trường hợp không khả nghịch. Nếu hỗ trợ $k=0$, cần chốt riêng cách áp dụng cho ma trận không. |
| Dung sai kiểm chứng | Các ca số thực/phức, đặc biệt DET-14 và INV-11 | Duyệt tiêu chí theo nhóm, kiểu dữ liệu và quy mô. Các con số ở §3.2 là đề xuất. |
| Quyết định bằng 0 và gần bằng bên trong hàm | REC-16, DET-14, RNK-08, INV-11 | Chốt ý nghĩa hạng số học, nhận dạng gần đối xứng và khả nghịch số học. Nêu cách xử lý nếu các phương pháp cho kết luận khác nhau. |
| Dữ liệu hữu tỉ hay dữ liệu máy làm tham chiếu | DET-14, RNK-08, INV-11 | Chọn giá trị gốc hay giá trị thực nhận, áp dụng §3.3. |
| Chiến lược pivot và xử lý hòa | Khử định thức, hạng và Gauss–Jordan | Chọn cách tìm ứng viên. Với số phức, tiêu chí theo độ lớn cần dùng môđun. Lời giải mẫu không khóa thứ tự pivot. |
| Dạng lỗi và phản hồi ngoài miền | OP-07, OP-10, OP-19, REC-15, DET-12, INV-06, INV-07, INV-09, IN-01–IN-05 | Chốt ngoại lệ hoặc trạng thái, phân biệt đầu vào ngoài miền và ma trận vuông suy biến. |
| Rỗng, một chiều, hàng lệch, kiểu và dữ liệu không hữu hạn | IN-01–IN-05 | Chốt kiểu dữ liệu công khai và quy tắc chuyển đổi. Boolean, chuỗi có thể chuyển đổi và kiểu thực/phức hỗn hợp cũng cần được ghi trong quyết định giao diện. |
| Các lựa chọn nội bộ | DET, INV và tiêu chí thuật toán ở §9.3 | Chốt hàng/cột khai triển, bỏ nhánh 0, chuẩn hóa khử, cách tính định thức cho phụ hợp và xử lý nội bộ cấp một. |
| Giao diện nhận dạng và kết quả trung gian | REC, RNK | Chốt kiểm tra riêng từng dạng hay trả bộ kết luận, có công bố dạng bậc thang/lịch sử biến đổi hay không. |
| Quy trình benchmark | BM-01–BM-06 | Duyệt dải dữ liệu, số lần lặp, đồng hồ, phần công việc tính giờ và cách báo cáo. |

### 12.2. Năm ca đầu vào chung cần quy tắc giao diện

Những ca này áp dụng cho lớp tiếp nhận dữ liệu của các chức năng tương ứng. Mỗi ca có một ID riêng và được thống kê riêng với năm nhóm toán học.

### IN-01 — Các hàng không cùng độ dài

- **Chức năng** tiếp nhận dữ liệu cho chuyển vị, áp dụng lại cho các hàm nhận ma trận.
- **Loại Test** lỗi đầu vào. **Trạng thái** ý nghĩa ngoài miền xác định, chờ dạng lỗi.
- **Mục tiêu** phát hiện âm thầm cắt hàng hoặc tự bù phần tử.
- **Đầu vào** bảng liệt kê hàng thứ nhất $[1,2]$, hàng thứ hai $[3]$.
- **Kết quả kỳ vọng** dữ liệu chưa xác định ma trận chữ nhật hợp lệ, cần phản hồi lỗi cấu trúc theo giao diện được duyệt.
- **Cách kiểm chứng** so độ dài hai hàng là 2 và 1.
- **Giải thích** không có phần tử thứ hai của hàng 2 theo đầu vào đã cho.

### IN-02 — Đầu vào một chiều

- **Chức năng** tiếp nhận dữ liệu cho chuyển vị.
- **Loại Test** lỗi đầu vào. **Trạng thái** chờ quy tắc.
- **Mục tiêu** tránh suy đoán ma trận hàng hoặc ma trận cột.
- **Đầu vào** dãy một chiều $(1,2,3)$, chưa có shape hai chiều.
- **Kết quả kỳ vọng** nếu chuyển thành hàng $1\times3$, chuyển vị là $[1;2;3]$. Nếu chuyển thành cột $3\times1$, chuyển vị là $[1,2,3]$. Nếu giao diện yêu cầu hai chiều trực tiếp, cần báo lỗi.
- **Cách kiểm chứng** quy tắc chuyển đổi được duyệt và định nghĩa chuyển vị.
- **Giải thích** chưa có một đáp án giao diện duy nhất.

### IN-03 — Ma trận rỗng

- **Chức năng** tiếp nhận đầu vào cho định thức, hạng, chuyển vị và nghịch đảo.
- **Loại Test** biên. **Trạng thái** chờ quy tắc.
- **Mục tiêu** ghi nhận khoảng trống về kích thước 0.
- **Đầu vào** một bảng hai chiều có shape $(0,0)$ và không có phần tử.
- **Kết quả kỳ vọng** hiện chưa xác định theo spec. Nếu nhóm chỉ chấp nhận kích thước dương, báo ngoài miền. Nếu hỗ trợ kích thước 0, cần định nghĩa riêng từng kết quả trước khi nghiệm thu.
- **Cách kiểm chứng** đối chiếu quyết định về miền kích thước.
- **Giải thích** quy ước ma trận con $0\times0$ nội bộ trong phụ hợp cấp một không tự xác định hành vi của đầu vào công khai này.

### IN-04 — NaN và vô cực

- **Chức năng** tiếp nhận dữ liệu cho định thức, áp dụng lại cho các hàm nhận ma trận.
- **Loại Test** lỗi đầu vào. **Trạng thái** chờ quy tắc giao diện.
- **Mục tiêu** tránh biến dữ liệu ngoài trường số thành đáp án hoặc trạng thái suy biến.
- **Đầu vào** bảng $[\,\mathrm{NaN},1;0,+\infty\,]$ cấp $2\times2$.
- **Kết quả kỳ vọng** không có giá trị định thức theo miền $\mathbb R$ hoặc $\mathbb C$ của spec. Đề xuất báo dữ liệu không hữu hạn, cách báo chờ duyệt.
- **Cách kiểm chứng** điều kiện phần tử thuộc trường số.
- **Giải thích** NaN và vô cực không thuộc hai trường số đang đặc tả.

### IN-05 — Kiểu và giá trị số mũ

- **Chức năng** tiếp nhận số mũ cho lũy thừa.
- **Loại Test** lỗi đầu vào. **Trạng thái** quy tắc kiểu còn mở.
- **Mục tiêu** phát hiện tự ép mọi số mũ thực thành số nguyên.
- **Đầu vào** $J=[1,2;0,1]$ với hai dữ liệu số mũ được xét riêng $k=1.0$ và $k=1.5$.
- **Kết quả kỳ vọng** với $1.0$, nếu quy tắc chuyển kiểu chấp nhận số thực có giá trị nguyên, kết quả là $J$, nếu yêu cầu kiểu nguyên, báo ngoài miền kiểu. Với $1.5$, phép lũy thừa nguyên trong spec không xác định, cần báo ngoài miền.
- **Cách kiểm chứng** miền số mũ đã duyệt.
- **Giải thích** số mũ có phần lẻ không trở thành số nguyên qua một phép ép kiểu tùy ý.

## 13. Tổng kết

### 13.1. Mức bao phủ

| Nhóm | Các ID | Số ID |
| --- | --- | --- |
| Phép toán ma trận | OP-01–OP-20 | 20 |
| Nhận dạng ma trận | REC-01–REC-16 | 16 |
| Định thức | DET-01–DET-14 | 14 |
| Hạng | RNK-01–RNK-09 | 9 |
| Nghịch đảo | INV-01–INV-11 | 11 |
| Cộng năm nhóm chức năng |  | **70** |
| Tính chất bổ sung | PROP-01–PROP-06 | 6 |
| Dữ liệu benchmark | BM-01–BM-06 | 6 |
| Đầu vào chung cần quy tắc | IN-01–IN-05 | 5 |
| Bảo toàn đầu vào, truy vết xuyên năm nhóm | PRES-01–PRES-06 | 6 |
| Tổng số ID duy nhất |  | **93** |

Mỗi ID DET và INV được áp dụng cho cả hai phương pháp tương ứng. Số 93 tính theo ID dữ liệu và mục tiêu, gồm cả ca có điều kiện và đang chờ quy tắc. Sáu PRES được đếm riêng, mỗi ID có thể chứa nhiều lời gọi cần ghi kết quả riêng theo §3.5. Các lời giải H giải thích ca đã có ID.

Bộ ca bao phủ đủ năm nhóm và các tình huống được yêu cầu ở Bước 2, gồm cả đúng/sai cho sáu dạng nhận biết, số phức thuộc miền số đã chốt, số mũ 0/âm có điều kiện, lỗi kích thước, dấu đổi hàng, suy biến và gần suy biến. Tiêu chí bảo toàn áp dụng cho mọi nhóm, được truy vết tại §10.1 và gắn với từng phương pháp trong các ca định thức, nghịch đảo và benchmark. H-01–H-05 cung cấp oracle tính tay cho nhân chữ nhật, định thức cấp ba, hạng có cột nhảy pivot, các nghịch đảo chuẩn và dữ liệu gần suy biến.

### 13.2. Rà đáp án trước khi bàn giao

**Kết quả rà soát độc lập của lần cập nhật này.** Đã đọc toàn bộ oracle hiện có, đối chiếu Spec mới nhất, đề bài, Chương 1 của giáo trình và các phần quy tắc/kiểm chứng của ZIP. Các đáp án toán học hiện có phù hợp với phép tính độc lập. Nội dung chỉnh sửa tập trung vào hợp đồng bảo toàn, phương pháp kiểm chứng, benchmark, trạng thái quyết định và thống kê ID.

| Phần được rà | Kết quả và căn cứ |
| --- | --- |
| OP-01–OP-20 | Kiểm tra ma trận và shape của các phép chuyển vị, cộng, nhân, lũy thừa. Các đáp án trên miền phức đã xác định về miền số. Các đáp án phụ thuộc phạm vi số mũ tiếp tục theo Spec. Các trường hợp lệch kích thước được đối chiếu điều kiện tồn tại. |
| REC-01–REC-16 | Rà hai điều kiện bậc thang và các miền phần tử cần bằng 0. Đối chiếu trực tiếp đối xứng/Hermitian, kể cả phần ảo trên đường chéo. REC-15 và REC-16 tiếp tục chờ quy tắc được nêu trong ca. |
| DET-01–DET-14 | Kiểm lại giá trị định thức, các dấu khai triển, ảnh hưởng đổi hàng và hệ số chuẩn hóa. Các giá trị hữu tỉ và nguyên được kiểm bằng phép toán chính xác. DET-13 giữ đủ phần thực/ảo. DET-14 phân biệt số liệu hữu tỉ và dữ liệu máy theo §3.3. |
| RNK-01–RNK-09 | Đối chiếu lời giải bậc thang và xác nhận hạng bằng định thức các ma trận vuông con. Các hạng chuẩn lần lượt là $0,3,2,2,1,2,2,2,1$, trong đó RNK-08 là hạng hữu tỉ chính xác và RNK-09 dùng miền phức đã chốt. |
| INV-01–INV-11 | Kiểm cả hai tích với các nghịch đảo chuẩn. Kiểm riêng chín phần phụ đại số, ma trận phụ hợp và các trạng thái biến đổi của H-04b. INV-06 và INV-09 suy biến, INV-07 ngoài miền vuông, INV-11 cần chính sách dữ liệu máy để nghiệm thu số học. |
| H-01–H-05 và PROP-01–PROP-06 | Rà số học trong lời giải, trạng thái sau các phép biến đổi hàng và điều kiện áp dụng của từng tính chất. Đáp án các quan hệ tổng/tích/chuyển vị/hạng khớp phép tính độc lập. |
| BM-01–BM-06 | Kiểm đẳng thức $A_7=L_7D_7L_7^T$ bằng phép toán nguyên/hữu tỉ và kiểm lại định thức chính xác của từng khối đầu. Đáp án lần lượt là $2,6,24,120,720,5040$. |
| IN-01–IN-05 | Đối chiếu miền và các nhánh quyết định với Spec. Các trường hợp chưa có đáp án giao diện duy nhất giữ trạng thái chờ quy tắc. |
| PRES-01–PRES-06 | Đáp án tính toán và chứng chỉ suy biến của ca mới được xác minh. Tiêu chí bảo toàn lấy từ Spec §6, ảnh chụp/so trạng thái theo §3.5 và ánh xạ theo §10.1. |

Đã rà soát độc lập các đáp án toán học, lời giải, tính chất kiểm chứng và dữ liệu benchmark trong tài liệu. Các kết luận REC và trạng thái biến đổi của H-02, H-04 được rà riêng. Đây là kiểm tra các giá trị oracle. Kết quả chạy của các hàm tự cài và tiêu chí bảo toàn vẫn chưa được thực thi.

Các đáp án của các ca tính toán có lời giải trong từng ca hoặc tại §9. Đã dùng NumPy **2.3.5** để đối chiếu độc lập các phép toán OP-06, OP-08, OP-09, OP-13, OP-14, OP-16, các định thức hữu hạn thông thường, các hạng RNK và các nghịch đảo khả nghịch thông thường. Các kết luận về dạng tam giác, đường chéo, đối xứng và Hermitian được rà thêm theo phần tử, cùng các đáp án của sáu ca PROP. Hai tích của INV-02 được kiểm lại bằng phép nhân trên dữ liệu nguyên cho $5I_3$. Hai tích của nghịch đảo hữu tỉ trong INV-11 được kiểm lại bằng số hữu tỉ cho $I_2$. Dữ liệu benchmark được đối chiếu với phép nhân $L_nD_nL_n^T$ và định thức thư viện. Các lời giải và bất biến là căn cứ cho đáp án chính xác.

Quan sát khi rà oracle cho DET-08, dữ liệu có hai cột giống nhau cho định thức toán học bằng 0, còn NumPy trả khoảng $1.776\times10^{-15}$. Ví dụ này minh họa giới hạn của tham chiếu chấm động. Đề xuất SymPy tại §2 là phương án đối chiếu chính xác khi tổ chức kiểm chứng sau này. SymPy chưa được chạy trong lần chuẩn bị này do môi trường hiện có thiếu gói.

Các thao tác trên xác minh các hằng số và công thức làm oracle. Chưa có chương trình tự cài để đánh giá đạt/thất bại cho bất kỳ ID nào. Thời gian benchmark chưa được đo.

### 13.3. Nội dung cần phê duyệt

Yêu cầu bảo toàn đầu vào là căn cứ nghiệm thu đã xác định. Sáu ca PRES và các điểm đồng bộ trong tài liệu này được trình nhóm xem xét trong bộ oracle Bước 2.

Nhóm cần xem xét các phương án ở §12, nhất là số mũ, dữ liệu máy, sai số, chính sách pivot, dạng lỗi và dữ liệu rỗng. Miền số thực và phức đã được chốt theo §2.4 và Spec §8. Các ca toán học xa ngưỡng đã có đáp án chuẩn. Ca có điều kiện cần được gắn với quyết định phạm vi trước khi dùng làm tiêu chí nghiệm thu.

Sau khi giao diện và dung sai được duyệt, bổ sung các ca tại ranh giới của chính các ngưỡng đó, các dạng kiểu dữ liệu công khai được chấp nhận và các trường hợp dữ liệu rỗng cụ thể nếu hỗ trợ. Một dải benchmark lớn hơn hoặc nhiều họ dữ liệu chỉ được lên kế hoạch khi đã có cơ sở về chi phí thực thi. Các bổ sung này phụ thuộc quyết định nhóm và chưa có đáp án giao diện duy nhất ở thời điểm hiện tại.

Tài liệu Bước 2 chờ nhóm kiểm tra và phê duyệt. Bước 3 bắt đầu sau khi có phê duyệt của người dùng.
