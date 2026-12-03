# Đặc tả hiện hành Chương 1

Cập nhật 03/12/2026. Phạm vi gồm năm nhóm thuật toán bắt buộc, hai bài tự đặt, ví dụ bài giảng, kiểm chứng và phân tích. Chỉ thư mục Chương 1 được thay đổi. Bản đặc tả thiết kế trước đây được giữ ở [evidence/history/spec_before_completion.md](evidence/history/spec_before_completion.md); các mục chờ chốt trong bản lịch sử không phải trạng thái của API hiện hành dưới đây.

## 1 Đầu vào và bảo toàn

Các hàm toán học nhận NumPy ndarray hai chiều, không rỗng, dtype nguyên có/không dấu, thực hoặc phức (`i/u/f/c`). Không tự chuyển list/tuple hoặc broadcasting trong các hàm lõi. Các hàm không sửa giá trị, dtype, shape, strides hay cờ writeable của đầu vào; kết quả ma trận dùng vùng nhớ riêng.

Cộng cần cùng shape; nhân cần số cột A bằng số hàng B; lũy thừa, định thức và nghịch đảo cần ma trận vuông. Bậc thang và hạng chấp nhận ma trận chữ nhật. Năm dạng nhận biết còn lại chỉ nhận ma trận vuông; ma trận chữ nhật gây ValueError.

TypeError dùng cho đối tượng/dtype ngoài giao diện; ValueError dùng cho shape, số mũ hoặc dữ liệu không hợp lệ. Các phép chuyển vị/cộng/nhân/lũy thừa giữ chính sách truyền NaN/Infinity đã ghi trong docstring gốc; các hàm nhận dạng, định thức, hạng và nghịch đảo yêu cầu phần tử hữu hạn. Không coi NaN/Infinity là phần tử của trường số toán học.

## 2 Phép toán tự cài

- `matrix_transpose(A)`: B[j,i]=A[i,j], không liên hợp. O(mn).
- `matrix_conjugate_transpose(A)`: B[j,i]=conj(A[i,j]). O(mn).
- `matrix_add(A,B)`: C[i,j]=A[i,j]+B[i,j]. O(mn).
- `matrix_multiply(A,B)`: C[i,j]=Σk A[i,k]B[k,j], không liên hợp. O(mnp). Không dùng `@`, `np.dot` hoặc `np.matmul` thay thuật toán.
- `matrix_power(A,k)`: k là int/NumPy integer không âm, không nhận bool hoặc float 1.0; k=0 trả I, k=1 trả bản sao; k≥2 nhân lặp k−1 lần. k âm gây ValueError. O((k−1)n³) với k≥2.

Kết quả cộng/nhân dùng `np.result_type`. Khi cả hai toán hạng nguyên mà kiểu chung chuyển sang float (ví dụ int64 với uint64), báo TypeError thay vì mất chính xác ngầm. Tích/tổng nguyên dùng Python int và kiểm tra tràn tại thời điểm lưu kết quả theo hợp đồng từng hàm.

## 3 Nhận dạng

- Bậc thang: hàng 0 ở dưới mọi hàng khác 0; cột của phần tử dẫn đầu tăng nghiêm ngặt. Không yêu cầu pivot bằng 1, không đồng nhất với bậc thang rút gọn.
- Tam giác trên: a[i,j]=0 khi i>j; tam giác dưới: a[i,j]=0 khi i<j.
- Đường chéo: phần tử ngoài chéo bằng 0. Đường chéo có thể bằng 0.
- Đối xứng: A=Aᵀ, không liên hợp cả khi A phức.
- Hermitian: A=Aᴴ; các phần tử chéo phải thực.

Các hàm so sánh đúng giá trị máy, không dùng dung sai. Vì vậy ma trận chỉ gần đối xứng/tam giác có thể bị trả False. Với ma trận thực, Hermitian trùng đối xứng. Ma trận không được nhận là bậc thang, đường chéo và cả hai dạng tam giác theo đúng định nghĩa.

## 4 Định thức và benchmark

`determinant_laplace` khai triển đệ quy theo hàng đầu, dấu xen kẽ, cấp 1 lấy phần tử duy nhất, cấp 2 dùng ad−bc. Không bỏ nhánh hệ số 0. Giới hạn cấp 8 để quản lý chi phí O(n!).

`determinant_elimination` chọn pivot theo độ lớn, khử về tam giác, theo dõi số lần đổi hàng q và trả (−1)^q nhân tích đường chéo. Không chuẩn hóa hàng khi tính định thức. O(n³).

Đầu vào nguyên được tính chính xác (Python int/Fraction). Float/complex có sai số; số rất nhỏ hoặc kết quả 0 sau underflow không tự chứng minh suy biến. Điều kiện khả nghịch được xem cùng chính sách hạng/pivot, không dùng riêng `float_det == 0` cho mọi dữ liệu.

Benchmark dùng sáu khối đầu cấp 2–7 của A7 trong Oracle §11.1, float64, một warm-up và 5 lần đo/hàm/cấp, luân phiên thứ tự bằng perf_counter. Mỗi kết quả so độc lập với n!, không chỉ so hai hàm với nhau. Chuẩn bị input ở ngoài timer, validation/cấp phát trong hàm ở trong timer. Script cần output pytest thật và hash đúng của hai suite định thức. Lệnh `run_chapter --all` tạo hồ sơ này tự động.

## 5 Hạng và nghịch đảo hiện hành

`matrix_rank(A)` cho hạng đại số chính xác với đầu vào nguyên; float/complex cho hạng số bằng khử bậc thang có partial pivoting. Sao chép và chia ma trận cho phần tử thành phần thực/ảo có độ lớn lớn nhất; pivot được nhận khi độ lớn lớn hơn `eps * max(m,n)` trên dữ liệu chuẩn hóa. Tỷ lệ này độc lập với việc nhân toàn bộ ma trận bởi một số thông thường khác 0, trong giới hạn biểu diễn máy. Ngưỡng không làm cho hạng số trở thành hạng đại số chính xác.

`inverse_gauss_jordan(A)` dùng [A|I], khử xuôi rồi khử ngược/chuẩn hóa. Đầu vào nguyên giữ kết quả Fraction. Float/complex được chuẩn hóa thang đo và chọn pivot theo ngưỡng ở trên. Khối phải sau khử được chia lại cho thang đo để lấy nghịch đảo của A gốc.

`inverse_adjugate(A)` tính C[i,j]=(−1)^(i+j) det(Mij), adj(A)[i,j]=C[j,i], rồi chia định thức. Đây là chuyển vị thường, không phải liên hợp. Số nguyên giữ Fraction; float/complex chuẩn hóa trước tính và kiểm tra hạng số. Giới hạn cấp 8; cấp 1 trả [1/a] mà không gọi minor 0×0.

Cả hai API nghịch đảo float/complex đều kiểm tra hữu hạn và hai tích AB, BA với I. Ngưỡng sai lệch phần tử là `100 * eps * n`. Ngoài phép nhân tự cài, còn tính dư bằng Fraction trên chính các thành phần nhị phân đã lưu để tránh việc hai tích lớn làm tròn rồi triệt tiêu thành dư 0 giả. Phép kiểm tra hữu tỉ không thay thuật toán nghịch đảo và không chứng nhận độ chính xác của dữ liệu ban đầu trước khi nhập máy.

Thiếu pivot đủ lớn hoặc dư vượt ngưỡng gây `np.linalg.LinAlgError`, với thông báo giới hạn độ chính xác; không khẳng định mọi ma trận bị từ chối đều suy biến đại số. Tràn/NaN trong tính toán gây FloatingPointError. Hạng dùng O(mn min(m,n)); Gauss–Jordan O(n³); phụ hợp O(n·n!) theo số phép vô hướng. Chi phí Fraction phụ thuộc độ dài bit.

## 6 Phiên bản lịch sử và tích hợp

`matrix_rank_raw`, `inverse_gauss_jordan_raw`, `inverse_adjugate_raw` giữ nguyên thuật toán, docstring và comment cũ. Chúng dùng so sánh đúng với 0 trên float, có thể sinh pivot giả. Mục đích là tái hiện quy trình và phân tích sai số, không làm API mặc định an toàn.

Ba file test lịch sử tương ứng nhập rõ các API raw và giữ nguyên assertion/comment về quy trình cũ. `test_numerical_public.py` kiểm tra độc lập các API mặc định hiện hành. Việc tách này không loại bỏ bằng chứng lỗi cũ hoặc coi kết quả sai của raw là kết quả đúng của API mới.

API `matrix_inverse_gauss_jordan` đang được Chương 6 sử dụng giữ nguyên giao diện và mã. Không sửa adapter hoặc bất kỳ tệp nào của chương khác.

## 7 Hai bài tập và sản phẩm

EX01 khảo sát A(m) 4×4, det=m−1, hạng 3 tại m=1; tính nghịch đảo bằng hai cách tại m=2. EX02 hồi quy dữ liệu x=[0,1,2,3,4], y=[1.1,2.9,5.2,6.8,9.0], dùng phép toán tự cài và Gauss–Jordan; đối chiếu lstsq, w=[1.06,1.97], SSE=0.091. Đề, nguồn, lời giải, điều kiện biên và câu hỏi tự giải thích ở [exercises.md](exercises.md).

Các ví dụ đi từ bài giảng gồm nghịch đảo 3×3, hạng 3×5, tham số 3×3, phương trình (X−A)Aᵀ=B và lũy thừa đường chéo. Có mã chạy và đáp án độc lập, không chỉ mô tả bằng prompt.

## 8 Tiêu chí kiểm chứng và bàn giao

- Đáp án tính tay/SymPy, đối chiếu NumPy độc lập; test thực/phức, đổi hàng, suy biến, gần suy biến, scale, input bất biến và lỗi dữ liệu.
- Không gọi thư viện inverse/det/rank/solver để thay thuật toán tự cài trong src; thư viện được dùng làm oracle trong tests và runner.
- Output test, hash mã/test và benchmark được lưu trong evidence/latest và benchmarks/results; không chép output giả.
- Nhật ký thật nằm trong PROMPT_LOG.md và evidence/history; phần thiếu định danh mô hình được khai báo rõ.
- analysis.md và analysis.pdf là phần phân tích chương; VERCEL_NOTES.md chỉ ghi thay đổi cần đưa lên web, không triển khai.
- Bước người phụ trách tự giải thích và vấn đáp không thể được AI tự xác nhận thay.
