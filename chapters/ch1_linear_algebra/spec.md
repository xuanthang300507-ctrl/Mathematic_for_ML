# Ma trận và định thức — Đặc tả bài toán Chương 1

**Phần A · Bước 1 · Tài liệu cho nhóm sinh viên**

## PHẦN I — PHÂN TÍCH TÀI LIỆU

### I.1. Yêu cầu của giảng viên

**Nguồn.** [Đề] là *Bài tập lớn Lập trình Phương pháp toán cho Máy học bằng Python với Vibe Coding*, nhất là mục 2, §3.1, Chương 1 trong mục 4, mục 6, mục 7 và §9.5. [GT] là *Math_for_ML_chapter1,2.pdf*, Chương 1, §§1.1–1.4, trang PDF 3–12 tính từ bìa. Trong tài liệu này, “yêu cầu chính thức” dẫn về [Đề], “cơ sở lý thuyết” dẫn về [GT], “đề xuất” là lựa chọn kỹ thuật để nhóm cân nhắc, và “cần chốt” đánh dấu quyết định còn mở.

- **Nội dung trọng tâm.** Các dạng bậc thang, vuông, tam giác, đường chéo, đơn vị, đối xứng và Hermitian. Phép nhân ma trận và tính chất của nó. Ma trận nghịch đảo. Định thức, phần phụ đại số, khai triển theo hàng hoặc cột, các tính chất và phương pháp đưa về dạng tam giác. Hạng và Gauss–Jordan. Danh sách nội dung lý thuyết rộng hơn danh sách chức năng trong mục “Cài đặt bắt buộc”. [Đề, mục 4, Chương 1]
- **Cài đặt bắt buộc.** Tự viết chuyển vị, chuyển vị liên hợp, cộng, nhân bằng tổng tích hàng–cột và lũy thừa. Nhận dạng bậc thang, tam giác trên, tam giác dưới, đường chéo, đối xứng và Hermitian. Tính định thức bằng Laplace đệ quy và khử về dạng tam giác, theo dõi dấu đổi hàng và đo thời gian cả hai cách để so sánh. Tính hạng bằng đưa về bậc thang. Tìm nghịch đảo bằng Gauss–Jordan có chọn pivot trên ma trận ghép và bằng công thức phụ hợp. Báo trường hợp không khả nghịch đúng khi định thức bằng 0. [Đề, mục 4, Chương 1]
- **Ràng buộc kỹ thuật.** Môi trường chung dùng Python 3.10+ và nêu NumPy, SciPy, Matplotlib, pytest. SymPy dùng đối chiếu ký hiệu. scikit-learn và PyTorch/JAX chỉ dùng đối chiếu trừ khi đề cho phép. Với nhóm phép toán ma trận, bản tự cài không dùng `@` hoặc `np.dot`. §3.1 nêu yêu cầu tránh hàm có sẵn thay thuật toán trong phần ràng buộc của prompt, ví dụ `np.linalg.inv`. §9.5 minh họa vai trò đối chiếu của `np.linalg.inv` và `np.linalg.det`. Việc dùng thư viện phải giữ nguyên các bước tự cài của năm nhóm. [Đề, mục 2, §3.1, Chương 1, §9.5]
- **Quy trình kiểm chứng.** Bước 1 ghi đầu vào, đầu ra, ký hiệu, ràng buộc và điều kiện biên. Quy trình §3.1 đặt việc xác lập oracle trước khi sinh mã, rồi yêu cầu kiểm chứng bằng unit test, đối chiếu thư viện, kiểm thử tính chất, trường hợp biên và sai số. Đo thời gian định thức nằm trong yêu cầu cài đặt. Mục chấm điểm còn xét chất lượng kiểm chứng độc lập. [Đề, §3.1, mục 4, mục 7]
- **Gợi ý kiểm chứng riêng cho Chương 1.** Đề nêu $AA^{-1}\approx I$, đối chiếu định thức và hạng với `np.linalg.det` và `np.linalg.matrix_rank`, kiểm tra $\det(AB)=\det(A)\det(B)$, xét ma trận suy biến và gần suy biến, quan sát sai số theo số điều kiện. §9.5 minh họa đối chiếu nghịch đảo, đổi hàng và báo lỗi suy biến. Các giá trị dung sai và kiểu ngoại lệ trong ví dụ §9.5 thuộc mẫu minh họa. [Đề, mục 4, Chương 1, §9.5]
- **Sản phẩm và tiến độ của bài tập lớn.** Đề nêu `spec.md` cho từng bài ở Bước 1 và liệt kê `spec.md` trong thư mục Chương 1. Mỗi chương còn nộp mã nguồn, kiểm thử, một trang phân tích và ít nhất hai prompt tiêu biểu, trong đó có một prompt mà AI trả lời sai hoặc chưa tốt. Quy định chung yêu cầu khai báo công cụ AI và phiên bản, nộp nhật ký prompt và commit thường xuyên với thông điệp rõ ràng. Đề mẫu làm điểm xuất phát. Nhóm tự đặt ít nhất hai đề, gồm một đề cơ bản và một đề ứng dụng ML, có dữ liệu cụ thể và đáp án đối chiếu được. Câu hỏi phản biện Chương 1 xoay quanh chi phí Laplace, tác dụng của pivot lớn và cách xử lý pivot 0. Đặc tả này giới hạn phạm vi chức năng ở năm nhóm đã được nhóm xác nhận. [Đề, mục 2, §§3.1–3.2, mục 4, mục 6]

### I.2. Hệ thống hóa lý thuyết Chương 1

**§1.1 Ma trận, trang PDF 3–6.** Giáo trình định nghĩa ma trận thực/phức, ma trận hàng/cột, hàng/cột không, ma trận không và ma trận đối. Chuyển vị hoán đổi chỉ số hàng và cột, chuyển vị liên hợp thêm phép liên hợp. Với dữ liệu thực, $A^H=A^T$. Ma trận bậc thang có các hàng không ở cuối và vị trí dẫn đầu dịch sang phải khi đi xuống. Với ma trận vuông, xét các phần tử đường chéo chính để xác định tam giác trên, tam giác dưới, đường chéo và đơn vị, hoặc dùng $A^T=A$ và $A^H=A$ để xác định đối xứng và Hermitian. Phép cộng theo phần tử yêu cầu cùng kích thước. Phép trừ là cộng với ma trận đối và phép nhân với vô hướng tác động theo phần tử. Hai phép này hỗ trợ diễn giải biến đổi sơ cấp. Phép nhân hai ma trận theo (1.1) yêu cầu hai chiều trong bằng nhau, có xét thứ tự. Giáo trình viết $A^k$ là tích của $k$ thừa số là cùng một ma trận vuông. Nghịch đảo thỏa $AB=BA=I_n$.

Các tính chất liên quan gồm giao hoán và kết hợp của phép cộng, phần tử trung hòa $O$, phần tử đối $-A$, phân phối của phép nhân đối với phép cộng và $I_mA=AI_n=A$ với $A$ cấp $m\times n$. Ma trận không cho tích bằng không khi các kích thước phù hợp. Chuyển vị bảo toàn phép cộng và phép nhân vô hướng, $(A^T)^T=A$ và $(AB)^T=B^TA^T$. Với hai ma trận vuông cùng cấp khả nghịch, $(AB)^{-1}=B^{-1}A^{-1}$.

**§1.2 Định thức, trang PDF 7–10.** Định thức là một vô hướng của ma trận vuông. Cấp 1 lấy phần tử duy nhất, cấp 2 dùng hiệu hai tích, cấp 3 có thể khai triển theo hàng đầu với dấu $+,-,+$. Bỏ cùng số hàng và cột để lấy ma trận vuông con. Bỏ hàng $i$ và cột $j$ cho $M_{ij}$ và phần phụ đại số $C_{ij}=(-1)^{i+j}\det(M_{ij})$. (1.2) khai triển theo hàng đầu. (1.2a)–(1.2b) cho khai triển theo hàng hoặc cột bất kỳ. Nếu ghép các phần tử của một hàng với các phần phụ đại số của một hàng khác theo cùng chỉ số cột, tổng bằng 0. Tương tự khi ghép hai cột khác nhau theo cùng chỉ số hàng. Các đồng nhất thức này dẫn đến $A\operatorname{adj}(A)=\operatorname{adj}(A)A=\det(A)I_n$.

Định thức bất biến qua chuyển vị. Đổi chỗ hai hàng hoặc cột đổi dấu. Nhân một hàng hoặc cột với $\lambda$ nhân định thức với $\lambda$, nên $\det(\lambda A)=\lambda^n\det(A)$. Khi giữ nguyên các hàng khác, định thức có tính cộng theo hàng đang xét, tương tự theo cột. Hàng hoặc cột không, hai hàng hoặc cột giống nhau hoặc tỉ lệ, hay một hàng hoặc cột là tổ hợp tuyến tính của các hàng hoặc cột còn lại đều cho định thức 0. Cộng bội của một hàng vào hàng khác giữ nguyên định thức, tương tự cho cột. Định thức tam giác bằng tích đường chéo. Với $A,B$ vuông cùng cấp, $\det(AB)=\det(A)\det(B)$, suy ra $\det(A^k)=\det(A)^k$ cho $k$ nguyên dương. $A$ khả nghịch khi và chỉ khi $\det(A)\ne0$, và nghịch đảo khi đó là ma trận phụ hợp chia cho định thức.

**§1.3 Hạng, trang PDF 10–11.** Hạng là cấp lớn nhất của một ma trận vuông con có định thức khác 0, với hạng 0 khi không có ma trận vuông con cấp dương nào như vậy. Đổi chỗ hai hàng hoặc cột, nhân một hàng hoặc cột với số khác 0, cộng bội của một hàng hoặc cột vào hàng hoặc cột khác và chuyển vị đều bảo toàn hạng. Khi đưa về dạng bậc thang, hạng bằng số hàng khác 0. Có $0\le\operatorname{rank}(A)\le\min(m,n)$. Với kích thước thích hợp, $\operatorname{rank}(AB)\le\min(\operatorname{rank}(A),\operatorname{rank}(B))$ và $\operatorname{rank}(A+B)\le\operatorname{rank}(A)+\operatorname{rank}(B)$. Bất đẳng thức dưới của tích là $\operatorname{rank}(A)+\operatorname{rank}(B)-p\le\operatorname{rank}(AB)$ với $p$ là chiều trong chung. Với ma trận vuông cấp $n$, hạng đầy đủ, định thức khác 0 và khả nghịch tương đương nhau.

**§1.4 Gauss–Jordan, trang PDF 12.** Biến đổi sơ cấp trên các hàng của $(A\mid I_n)$ để khối trái về dạng tam giác trên. Nếu khối tam giác có phần tử đường chéo bằng 0 thì $A$ không khả nghịch. Nếu đường chéo toàn phần tử khác 0, tiếp tục biến đổi hàng để khối trái thành $I_n$. Khi đó khối phải chính là $A^{-1}$.

### I.3. Đối chiếu yêu cầu và cơ sở lý thuyết

| Nhóm | Yêu cầu chính thức trong [Đề, Chương 1] | Cơ sở trong [GT] |
| --- | --- | --- |
| Phép toán | Chuyển vị, chuyển vị liên hợp, cộng, nhân theo công thức và lũy thừa | §§1.1.1, 1.1.3, 1.1.5, tr. 3–6. Công thức (1.1) là tổng tích hàng–cột. |
| Nhận dạng | Bậc thang, tam giác trên/dưới, đường chéo, đối xứng, Hermitian | §1.1.2, tr. 4–5. Bậc thang áp dụng cho ma trận chữ nhật. Năm dạng còn lại được định nghĩa cho ma trận vuông. |
| Định thức | Laplace đệ quy, khử về tam giác, theo dõi dấu đổi hàng và đo thời gian | §1.2, tr. 7–9. Công thức (1.2)–(1.2b), tác động của biến đổi sơ cấp và tích đường chéo. Yêu cầu đo thời gian đến từ [Đề]. |
| Hạng | Đưa về bậc thang bằng biến đổi sơ cấp | §§1.1.2, 1.3, tr. 4 và 10–11. Biến đổi giữ hạng, đếm hàng khác 0 sau khi đưa về bậc thang. |
| Nghịch đảo | Gauss–Jordan có chọn pivot và công thức phụ hợp. Báo đúng trường hợp suy biến. | §§1.1.4, 1.2, 1.3, 1.4, tr. 6, 9–12. Điều kiện khả nghịch, công thức phụ hợp và hai giai đoạn trên ma trận ghép. |

### I.4. Điểm cần lưu ý khi đọc hai nguồn

- **Khử định thức.** Sơ đồ ở [GT, tr. 9] dùng phép giữ nguyên định thức. Tính chất 4 ở tr. 8 cho phép suy ra hệ số $-1$ sau mỗi lần đổi hàng. [Đề] yêu cầu theo dõi dấu khi đổi hàng. Hai nội dung cùng dẫn đến công thức hiệu chỉnh ở §5.3.2.
- **Chọn pivot.** [GT, §1.4] trình bày mục tiêu của hai giai đoạn. [Đề] bổ sung yêu cầu chọn pivot và hỏi về pivot lớn nhất trong phần phản biện. Chiến lược cụ thể thuộc quyết định của nhóm.
- **Kích thước trong ví dụ hạng.** [Đề] gợi ý bài tìm hạng của ma trận $3\times5$. Ví dụ đã giải ở [GT, §1.3.3b, tr. 11] dùng ma trận $4\times5$. Hai ví dụ được giữ theo đúng nguồn. Đặc tả hạng dùng kích thước tổng quát $m\times n$.
- **Ký hiệu kích thước trong bất đẳng thức hạng.** [GT, tr. 11] in kích thước với dấu $+$ ở dòng bất đẳng thức dưới cho hạng của tích. §I.2 dùng ký hiệu $p$ cho chiều trong chung của hai ma trận $m\times p$ và $p\times n$, theo điều kiện nhân trong (1.1).
- **Chuyển vị và miền số.** [GT, tr. 3] phát biểu chuyển vị thông thường với ma trận thực, chuyển vị liên hợp với ma trận phức. Theo quyết định miền số tại §8, $A^T$ trên dữ liệu phức dùng cùng phép đổi chỉ số. Quy ước này phân biệt rõ $A^T$ với $A^H$ và theo đúng hai điều kiện nhận dạng ở [GT, tr. 4].
- **Phạm vi lý thuyết và giao diện.** Ma trận vuông và đơn vị là khái niệm hỗ trợ. Phép trừ và nhân vô hướng xuất hiện trong lý thuyết. Danh sách chức năng ở Phần II lấy từ mục cài đặt bắt buộc và phạm vi nhóm xác nhận. Các quyết định về miền số, kiểu dữ liệu, số mũ, dữ liệu rỗng, báo lỗi, sai số và cách đo được ghi tại §8.

## PHẦN II — ĐẶC TẢ BÀI TOÁN

### 1. Tổng quan bài toán

**Tên bài toán**

Phép toán ma trận, nhận dạng ma trận, định thức, hạng và nghịch đảo.

**Mục tiêu.** Mô tả đủ điều kiện toán học và kết quả quan sát được để nhóm có thể thiết kế và kiểm chứng từng chức năng. Các phương pháp bắt buộc được lấy từ [Đề, mục 4, Chương 1]. Định nghĩa và công thức dựa trên [GT, §§1.1–1.4]. Phần I chỉ rõ nguồn và những điểm cần diễn giải.

**Phạm vi.** Năm nhóm trong §5. Bài mẫu và đề tự đặt, chọn oracle, lập ca kiểm thử, triển khai và kiểm chứng thực nghiệm thuộc các bước tiếp theo. Phần III phân tích tác động của hai miền số thực và phức đã được nhóm chọn.

### 2. Quy ước và ký hiệu toán học

- $A=(a_{ij})\in\mathbb F^{m\times n}$ có $m$ hàng và $n$ cột. $a_{ij}$ là phần tử ở hàng $i$, cột $j$. Chỉ số toán học bắt đầu từ 1. Ma trận vuông có $m=n$. Một ma trận chữ nhật không vuông có $m\ne n$. Ma trận hàng và ma trận cột lần lượt có $m=1$ và $n=1$.
- $\mathbb F$ là trường số đang xét, $\mathbb R$ hoặc $\mathbb C$. $\overline z$ là liên hợp của $z$, với $\overline{x+iy}=x-iy$ cho $x,y\in\mathbb R$. Trên $\mathbb R$, $\overline x=x$.
- $A^T$ là chuyển vị với $(A^T)_{ji}=a_{ij}$. $A^H$ là chuyển vị liên hợp với $(A^H)_{ji}=\overline{a_{ij}}$. Cả hai có kích thước $n\times m$.
- $O_{m\times n}$ là ma trận toàn 0. $I_n$ là ma trận đơn vị cấp $n$, có $1$ trên đường chéo và $0$ ngoài đường chéo. $\det(A)$ là định thức của ma trận vuông. $\operatorname{rank}(A)$ là hạng. $A^{-1}$ là nghịch đảo nếu tồn tại. $\operatorname{adj}(A)$ là chuyển vị của ma trận các phần phụ đại số.
- $(A\mid I_n)$ là ghép ngang, có $n$ hàng và $2n$ cột. $R_i$ là hàng thứ $i$. Pivot là phần tử được chọn làm phần tử trụ ở bước khử hiện tại. Trong định nghĩa bậc thang, phần tử dẫn đầu là phần tử khác 0 đầu tiên trong hàng.
- Các đẳng thức, bất đẳng thức và điều kiện bằng 0 trong §5 là tiêu chí toán học chính xác. Cách ánh xạ tiêu chí đó sang dữ liệu hữu hạn hoặc số chấm động được ghi tại §§6–8.

### 3. Đầu vào chung

| Thuộc tính | Điều kiện ở mức đặc tả |
| --- | --- |
| Cấu trúc | Dữ liệu phải xác định được một bảng ma trận hai chiều có cùng số cột cho mọi hàng. Ma trận hàng và ma trận cột vẫn là đối tượng hai chiều. Mảng một chiều cần quyết định riêng nếu muốn có quy ước chuyển đổi. |
| Kích thước | Các công thức được đặc tả cho $m,n\ge1$. Điều kiện cùng kích thước, khớp chiều trong hoặc phải vuông áp dụng theo từng phép. Chính sách đối với chiều bằng 0 còn mở. |
| Kiểu phần tử | Phần tử thuộc $\mathbb R$ hoặc $\mathbb C$ theo miền số đã chốt. Các toán hạng phải có miền chung để thực hiện phép toán. Các giá trị số nguyên thuộc cả hai miền về mặt toán học. Kiểu lưu trữ, quy tắc nâng kiểu, phối hợp kiểu thực/phức và độ chính xác còn mở. |
| Giá trị đặc biệt | Dữ liệu không lập được bảng chữ nhật hoặc phần tử nằm ngoài miền đã chọn là dữ liệu sai về mặt toán học. Điều kiện tiếp nhận dữ liệu như boolean, chuỗi có thể chuyển đổi, NaN và vô cực cần được quy định ở mức giao diện. NaN và vô cực nằm ngoài các trường số được mô tả. |
| Tham số bổ sung | Lũy thừa nhận thêm số mũ $k$. Cộng và nhân nhận hai ma trận. Khối $I_n$ trong Gauss–Jordan được xác định từ kích thước của $A$. Cơ chế cung cấp cấu hình số học, nếu có, còn mở. |

### 4. Đầu ra chung

| Nhóm | Kết quả ở mức toán học hoặc quan sát được |
| --- | --- |
| Phép toán | Một ma trận có kích thước và giá trị theo công thức tương ứng. |
| Nhận dạng | Kết luận đúng/sai cho từng dạng trong miền toán học của dạng đó. Có thể đồng thời thỏa nhiều dạng. Cách trả từng kết luận hay gom các kết luận và cách báo đầu vào ngoài miền cần chốt. |
| Định thức | Một vô hướng trong $\mathbb F$ từ mỗi phương pháp. Việc đo phải cung cấp thời gian của cả hai phương pháp đủ để đối chiếu trên cùng bài toán. Đơn vị và cách trình bày xem §8. |
| Hạng | Một số nguyên trong $[0,\min(m,n)]$. Dạng bậc thang là kết quả trung gian cần có để xác định hạng. |
| Nghịch đảo | Với $A$ khả nghịch, mỗi phương pháp cho ma trận $n\times n$ thỏa định nghĩa nghịch đảo. Với $A$ vuông suy biến, phải báo được trạng thái không khả nghịch. |

Giao diện cần biểu đạt riêng kết quả tính được, đầu vào sai hoặc ngoài miền của phép, và trạng thái của ma trận vuông hợp lệ nhưng không khả nghịch. Định thức bằng 0 và hạng bằng 0 là các kết quả tính hợp lệ. Dạng trả về, kiểu lỗi và thông báo cụ thể thuộc §8.

### 5. Đặc tả chi tiết năm nhóm chức năng

#### 5.1. Phép toán ma trận

##### 5.1.1. Chuyển vị

- **Mục tiêu.** Đổi vai trò hàng và cột, giữ nguyên giá trị từng phần tử.
- **Cơ sở và công thức.** Hàng $i$ của $A$ trở thành cột $i$ của kết quả, với $(A^T)_{ji}=a_{ij}$ và $(A^T)^T=A$. [GT, §§1.1.1 và 1.1.5]
- **Đầu vào và đầu ra.** $A$ cấp $m\times n$. Kết quả $A^T$ cấp $n\times m$.
- **Điều kiện hợp lệ và ràng buộc.** Dùng được cho ma trận vuông và chữ nhật. Giữ thứ tự các phần tử khi chuyển từ hàng thành cột. Trên miền phức, giá trị phức được giữ nguyên khi đổi chỉ số.
- **Trường hợp biên.** Ma trận hàng trở thành ma trận cột, và ngược lại. Ma trận cấp $1\times1$ giữ nguyên giá trị và kích thước.
- **Cần làm rõ.** Kiểu dữ liệu đầu ra và cách trả kết quả bằng bản sao hoặc khung nhìn, tuân thủ quy tắc bảo toàn đầu vào tại §6.

##### 5.1.2. Chuyển vị liên hợp

- **Mục tiêu.** Đổi hàng và cột, đồng thời lấy liên hợp của từng phần tử.
- **Cơ sở và công thức.** $(A^H)_{ji}=\overline{a_{ij}}$. Áp dụng hai lần thu lại $A$. Với ma trận thực, $A^H=A^T$. [GT, §1.1.1, tr. 3–4]
- **Đầu vào và đầu ra.** $A$ cấp $m\times n$. Kết quả $A^H$ cấp $n\times m$.
- **Điều kiện hợp lệ và ràng buộc.** Dùng được với mọi hình dạng ma trận hợp lệ. Phần ảo đổi dấu nếu có. Tại cùng vị trí nguồn, phần thực được giữ nguyên.
- **Trường hợp biên.** Trên $1\times1$ chỉ còn phép liên hợp của phần tử duy nhất. Trên ma trận chỉ có giá trị thực, hai phép chuyển vị cho cùng kết quả.
- **Cần làm rõ.** Kiểu dữ liệu chấp nhận và quy tắc giữ hoặc nâng kiểu đầu ra.

##### 5.1.3. Cộng

- **Mục tiêu.** Cộng hai ma trận theo các vị trí tương ứng.
- **Cơ sở và công thức.** $C=A+B$ với $c_{ij}=a_{ij}+b_{ij}$. Phép cộng kết hợp, giao hoán và có phần tử trung hòa $O_{m\times n}$. [GT, §§1.1.3 và 1.1.5]
- **Đầu vào và đầu ra.** $A,B$ cùng cấp $m\times n$. Kết quả $C$ cấp $m\times n$.
- **Điều kiện hợp lệ và ràng buộc.** Cả hai chiều phải bằng nhau và phần tử phải cộng được trong miền chung. Cơ chế tự mở rộng chiều của thư viện (broadcasting) nằm ngoài định nghĩa phép cộng này.
- **Trường hợp biên.** Cộng với ma trận không cùng cấp trả lại giá trị của toán hạng kia. Cộng hai ma trận đối nhau cho ma trận không. Hai đầu vào lệch dù chỉ một chiều là ngoài miền của phép.
- **Cần làm rõ.** Quy tắc nâng kiểu và cách báo kích thước hoặc miền kiểu không phù hợp.

##### 5.1.4. Nhân hai ma trận

- **Mục tiêu.** Tính tích có thứ tự $AB$ bằng phép cộng dồn các tích hàng–cột.
- **Cơ sở và công thức.** Với $A$ cấp $m\times p$ và $B$ cấp $p\times n$,
  
  $$
  C=AB,\qquad c_{ij}=\sum_{\ell=1}^{p}a_{i\ell}b_{\ell j},\quad i=1,\ldots,m,\ j=1,\ldots,n.
  $$
  
  Thứ tự toán hạng ảnh hưởng cả điều kiện tồn tại lẫn giá trị kết quả. Đây là công thức (1.1). [GT, §1.1.3, tr. 5–6]
- **Đầu vào và đầu ra.** Hai ma trận với kích thước trên. Kết quả cấp $m\times n$. Nếu đầu vào đều là ma trận hai chiều và kết quả chỉ có một phần tử, kết quả toán học vẫn là ma trận $1\times1$.
- **Điều kiện hợp lệ và ràng buộc.** Số cột của $A$ bằng số hàng của $B$. Tự tính từng tổng tích theo công thức trên. [Đề] cấm `@` và `np.dot` trong bản tự cài. Điều kiện tự cài cũng áp dụng khi gọi lại phép nhân trong lũy thừa. Công thức nhân dùng trực tiếp $a_{i\ell}$ và $b_{\ell j}$, kể cả trên $\mathbb C$.
- **Trường hợp biên.** $p=1$ chỉ có một số hạng trong mỗi tổng. Một ma trận hàng nhân một ma trận cột có thể cho kết quả $1\times1$. Tích với ma trận không hoặc đơn vị tuân theo quy tắc kích thước. Nếu $AB$ xác định, vẫn phải kiểm tra chiều riêng khi xét $BA$.
- **Cần làm rõ.** Kiểu tích lũy, xử lý tràn số và quy tắc dùng các tiện ích thư viện mà vẫn bảo toàn phần tự cài.

##### 5.1.5. Lũy thừa

- **Mục tiêu.** Tính tích lặp của cùng một ma trận vuông.
- **Cơ sở và công thức.** Với số nguyên dương $k$, $A^1=A$ và $A^k=\underbrace{A\cdots A}_{k\ \text{thừa số}}$ hay $A^{k+1}=A^k A$. [GT, §1.1.3, tr. 6]
- **Đầu vào và đầu ra.** $A$ cấp $n\times n$ và số mũ $k$. Kết quả cấp $n\times n$ cho số mũ được hỗ trợ.
- **Điều kiện hợp lệ và ràng buộc.** $A$ phải vuông. Tích dùng phép nhân tự cài. Số mũ nguyên dương là trường hợp được mô tả bởi phép nhân lặp. Phương pháp tổ chức các tích là quyết định kỹ thuật.
- **Trường hợp biên.** $k=1$ giữ nguyên giá trị $A$. Lũy thừa nguyên dương của $O_{n\times n}$ vẫn là $O_{n\times n}$ và của $I_n$ vẫn là $I_n$. Nếu nhóm hỗ trợ $k=0$, quy ước toán học tương ứng là $A^0=I_n$. Nếu hỗ trợ $k<0$, dùng $(A^{-1})^{-k}$ với điều kiện $A$ khả nghịch.
- **Cần làm rõ.** Tập số mũ được chấp nhận, cách nhận kiểu của $k$, quy ước cho ma trận không khi $k=0$ nếu hỗ trợ, giới hạn thực thi nếu cần và thông báo nếu $k<0$ gặp ma trận suy biến.

#### 5.2. Nhận dạng dạng ma trận

Các điều kiện dưới đây bám sát [GT, §1.1.2, tr. 4–5]. Mỗi điều kiện là một phép kiểm tra độc lập. Đầu ra chung là kết luận đúng/sai cho từng dạng trên miền của dạng đó. Với đầu vào chữ nhật, chỉ bậc thang được định nghĩa trực tiếp trong danh sách này. Cách giao diện phản hồi khi yêu cầu kiểm tra dạng chỉ định nghĩa trên ma trận vuông vẫn cần chốt.

##### 5.2.1. Bậc thang

- **Mục tiêu và cơ sở.** Nhận biết dạng hàng phục vụ tính hạng. Mọi hàng không nằm dưới mọi hàng khác 0. Phần tử khác 0 đầu tiên của mỗi hàng khác 0 nằm về bên phải phần tử dẫn đầu của hàng khác 0 ngay phía trên.
- **Công thức.** Nếu có $r$ hàng khác 0, chúng phải chiếm các hàng $1,\ldots,r$. Đặt $p_i=\min\{j:a_{ij}\ne0\}$ cho $i\le r$. Điều kiện vị trí là $p_1<\cdots<p_r$.
- **Đầu vào và đầu ra.** Ma trận $m\times n$. Kết luận ma trận có ở dạng bậc thang hay không.
- **Điều kiện hợp lệ và ràng buộc.** Ma trận vuông hoặc chữ nhật đều hợp lệ. Phần tử dẫn đầu có thể khác 1 và phía trên phần tử dẫn đầu có thể có phần tử khác 0. Dạng bậc thang rút gọn còn yêu cầu phần tử dẫn đầu bằng 1 và là phần tử khác 0 duy nhất trong cột của nó.
- **Trường hợp biên.** Ma trận toàn 0 với kích thước dương đạt điều kiện một cách hiển nhiên. Một hàng khác 0 đứng sau hàng không, hai hàng có cùng cột dẫn đầu hoặc vị trí dẫn đầu lùi về trái đều làm điều kiện sai. Các cột dẫn đầu có thể cách nhau.
- **Cần làm rõ.** Tiêu chí bằng 0 theo kiểu dữ liệu, áp dụng thống nhất cho hàng không và phần tử dẫn đầu.

##### 5.2.2. Tam giác trên

- **Mục tiêu và cơ sở.** Nhận biết ma trận vuông có vùng dưới đường chéo chính toàn 0.
- **Công thức.** $a_{ij}=0$ với mọi $i>j$.
- **Đầu vào và đầu ra.** Ma trận $n\times n$. Kết luận về tính tam giác trên.
- **Điều kiện hợp lệ và ràng buộc.** Phải vuông theo [GT]. Các phần tử trên đường chéo và phía trên đường chéo có thể nhận mọi giá trị trong miền. Tính tam giác trên vẫn có thể đúng nếu đường chéo chứa 0.
- **Trường hợp biên.** $1\times1$ thỏa điều kiện do vùng dưới chéo rỗng. Ma trận đường chéo và ma trận không $O_{n\times n}$ đều thỏa.
- **Cần làm rõ.** Tiêu chí bằng 0 và phản hồi đối với đầu vào chữ nhật.

##### 5.2.3. Tam giác dưới

- **Mục tiêu và cơ sở.** Nhận biết ma trận vuông có vùng trên đường chéo chính toàn 0.
- **Công thức.** $a_{ij}=0$ với mọi $i<j$.
- **Đầu vào và đầu ra.** Ma trận $n\times n$. Kết luận về tính tam giác dưới.
- **Điều kiện hợp lệ và ràng buộc.** Phải vuông. Các phần tử trên đường chéo và phía dưới đường chéo có thể nhận mọi giá trị trong miền.
- **Trường hợp biên.** $1\times1$ thỏa điều kiện. $I_n$ và $O_{n\times n}$ đồng thời là tam giác trên và tam giác dưới.
- **Cần làm rõ.** Cách kiểm tra các giá trị gần 0 và cách phản hồi nếu đầu vào chữ nhật.

##### 5.2.4. Đường chéo

- **Mục tiêu và cơ sở.** Nhận biết ma trận vuông đồng thời là tam giác trên và tam giác dưới.
- **Công thức.** $a_{ij}=0$ với mọi $i\ne j$.
- **Đầu vào và đầu ra.** Ma trận $n\times n$. Kết luận về tính đường chéo.
- **Điều kiện hợp lệ và ràng buộc.** Các phần tử trên đường chéo tùy ý trong miền số. Với cùng chính sách nhận biết 0, kết luận đường chéo phải nhất quán với phép hội của hai kết luận tam giác.
- **Trường hợp biên.** $I_n$, $O_{n\times n}$ và mọi ma trận $1\times1$ đều là ma trận đường chéo. Một ma trận đường chéo có phần tử đường chéo bằng 0 vẫn thuộc dạng này.
- **Cần làm rõ.** Chính sách so sánh với 0 và cách phản hồi đối với đầu vào chữ nhật.

##### 5.2.5. Đối xứng

- **Mục tiêu và cơ sở.** Nhận biết ma trận vuông giữ nguyên qua chuyển vị.
- **Công thức.** $A^T=A$, tức $a_{ij}=a_{ji}$ cho mọi $i,j$.
- **Đầu vào và đầu ra.** Ma trận $n\times n$. Kết luận về tính đối xứng.
- **Điều kiện hợp lệ và ràng buộc.** Phải vuông. So sánh mỗi cặp phần tử đối qua đường chéo bằng đẳng thức thông thường. Trên $\mathbb C$, điều kiện này đối chiếu trực tiếp cả phần thực và phần ảo của cặp phần tử.
- **Trường hợp biên.** Mọi ma trận $1\times1$ và ma trận đường chéo đều đối xứng. Trên $\mathbb R$, kết luận đối xứng trùng với kết luận Hermitian về mặt toán học.
- **Cần làm rõ.** Miền của phép kiểm tra, tiêu chí so sánh gần bằng nhau và cách phản hồi đối với đầu vào chữ nhật.

##### 5.2.6. Hermitian

- **Mục tiêu và cơ sở.** Nhận biết ma trận vuông giữ nguyên qua chuyển vị liên hợp.
- **Công thức.** $A^H=A$, tức $a_{ij}=\overline{a_{ji}}$ cho mọi $i,j$. Khi $i=j$, điều kiện là $a_{ii}=\overline{a_{ii}}$, tương đương phần ảo của $a_{ii}$ bằng 0.
- **Đầu vào và đầu ra.** Ma trận $n\times n$. Kết luận về tính Hermitian.
- **Điều kiện hợp lệ và ràng buộc.** Phải vuông. Kiểm tra cả cặp phần tử ngoài đường chéo lẫn điều kiện đường chéo. Trên $\mathbb R$, phép kiểm tra quy về đối xứng. Trên $\mathbb C$, các cặp ngoài đường chéo phải là liên hợp của nhau.
- **Trường hợp biên.** Ma trận $1\times1$ là Hermitian đúng khi phần tử duy nhất là số thực. Ma trận đường chéo phức là Hermitian đúng khi mọi phần tử đường chéo là thực.
- **Cần làm rõ.** Tiêu chí gần bằng cho cặp liên hợp và phần ảo đường chéo, cùng cách phản hồi đối với đầu vào chữ nhật.

#### 5.3. Tính định thức

Hai phương pháp đều nhận ma trận vuông $A$ cấp $n$ và phải cho cùng giá trị $\det(A)$ trong số học chính xác. Định thức của ma trận vuông suy biến là 0. Đầu vào ngoài miền, chẳng hạn ma trận chữ nhật, được xử lý theo §8. [Đề, mục 4, Chương 1] [GT, §1.2]

##### 5.3.1. Khai triển Laplace đệ quy

- **Mục tiêu.** Tính định thức từ các định thức cấp nhỏ hơn theo khai triển của giáo trình.
- **Cơ sở và công thức.** Với $M_{ij}$ thu được từ $A$ bằng cách bỏ hàng $i$ và cột $j$, đặt $C_{ij}=(-1)^{i+j}\det(M_{ij})$. Khi cố định một hàng $i$ hoặc một cột $j$,
  
  $$
  \det(A)=\sum_{j=1}^{n} a_{ij}C_{ij}\quad(\text{cố định }i),\qquad
  \det(A)=\sum_{i=1}^{n} a_{ij}C_{ij}\quad(\text{cố định }j).
  $$
  
  Giáo trình dùng hàng đầu trong (1.2) và mở rộng ra hàng hoặc cột bất kỳ trong (1.2a)–(1.2b). Cấp 1 có $\det([a])=a$. Cấp 2 có $\det(A)=a_{11}a_{22}-a_{12}a_{21}$. Dùng định thức cấp nhỏ hơn trong mỗi hạng tử cho đến trường hợp cơ sở.
- **Đầu vào và đầu ra.** $A$ cấp $n\times n$. Trả một vô hướng trong $\mathbb F$ ở mức toán học.
- **Điều kiện hợp lệ và ràng buộc.** Chỉ với ma trận vuông. Phải dùng khai triển đệ quy. Xác định chỉ số và dấu trong ma trận hiện tại ở mỗi mức đệ quy. Việc bỏ hàng/cột giữ thứ tự các hàng/cột còn lại. Hạng tử có hệ số đúng bằng 0 đóng góp 0.
- **Trường hợp biên.** Cấp 1 hoặc 2 dùng công thức cơ sở thích hợp. Cấp 3 theo hàng đầu có dấu $+,-,+$. Hàng khai triển toàn 0 cho tổng 0. Hàng hoặc cột trùng, tỉ lệ hoặc phụ thuộc cho kết quả 0 theo tính chất định thức.
- **Cần làm rõ.** Khai triển cố định theo hàng đầu như (1.2) hay chọn hàng/cột theo (1.2a)–(1.2b), có bỏ nhánh hệ số 0 hay không, và kích thước dự kiến dùng để đo.

##### 5.3.2. Đưa về dạng tam giác bằng biến đổi sơ cấp

- **Mục tiêu.** Tính định thức từ đường chéo của ma trận tam giác sau khi hiệu chỉnh tác động của các phép biến đổi.
- **Cơ sở và công thức.** Cộng bội của hàng khác vào hàng đích giữ nguyên định thức. Đổi hai hàng làm đổi dấu. Nhân một hàng với $s\ne0$ nhân định thức với $s$. Nếu $U$ là ma trận tam giác trên sau $q$ lần đổi hàng và các lần nhân riêng từng hàng với các hệ số $s_1,\ldots,s_t$, thì
  
  $$
  \det(U)=(-1)^q\Bigl(\prod_{h=1}^{t}s_h\Bigr)\det(A),\qquad
  \det(A)=\frac{(-1)^q\prod_{i=1}^{n}u_{ii}}{\prod_{h=1}^{t}s_h}.
  $$
  
  Khi chỉ cộng bội và đổi hàng, hệ số do nhân hàng là 1. Cần duy trì dấu theo tính chẵn lẻ của $q$. [GT, §1.2, tính chất 4, 5, 8, 9] [Đề, Chương 1]
- **Đầu vào và đầu ra.** $A$ cấp $n\times n$. Trả một vô hướng trong $\mathbb F$ ở mức toán học.
- **Điều kiện hợp lệ và ràng buộc.** Ở cột $j$, tìm một pivot khác 0 trong các hàng từ $j$ trở xuống sau các bước khử trước. Nếu chọn hàng khác hàng $j$, đổi hàng và cập nhật dấu. Với pivot $a_{jj}\ne0$ của trạng thái hiện tại, khử phần tử dưới nó bằng $R_i\leftarrow R_i-\tfrac{a_{ij}}{a_{jj}}R_j$ cho $i>j$. Nếu toàn bộ phần cột đang xét trong các hàng còn lại bằng 0, khối vuông còn lại có cột đầu toàn 0 và định thức của $A$ bằng 0. Kết luận này cần xét mọi hàng ứng viên, kể cả khi phần tử trên đường chéo hiện tại bằng 0.
- **Trường hợp biên.** Ma trận tam giác sẵn có định thức bằng tích đường chéo, kể cả khi tích bằng 0. Một số lẻ lần đổi hàng đảo dấu, một số chẵn lần đổi hàng giữ dấu. Cấp 1 cho phần tử duy nhất. Ma trận có cột pivot bị triệt tiêu hoàn toàn trong phần hoạt động cho kết quả 0.
- **Cần làm rõ.** Chiến lược chọn pivot, chính sách nhận biết pivot gần 0 và có chuẩn hóa hàng hay không. Nếu chuẩn hóa, phải theo dõi hệ số nhân hàng trong công thức.

##### 5.3.3. Đo thời gian và so sánh hai phương pháp

- **Mục tiêu và cơ sở.** [Đề] yêu cầu đo thời gian để quan sát khác biệt giữa $O(n!)$ và $O(n^3)$. Khai triển đầy đủ có tối đa $n$ bài toán cấp $n-1$ ở cấp $n$. Với lượng công việc đa thức để lập các ma trận con tại mỗi nút, $T(n)=nT(n-1)+O(n^3)$ là một mô hình cho bản khai triển đầy đủ có sao chép các ma trận con. Chia cho $n!$ cho một tổng hội tụ, nên mức tăng tiệm cận là $O(n!)$. Khử tam giác dạng đặc có tối đa $O((n-j)^2)$ phép cập nhật ở bước $j$, cộng qua các bước là $O(n^3)$. Các phân tích này tính số phép toán với giả định chi phí mỗi phép vô hướng là hằng số.
- **Đầu vào và đầu ra.** Các ma trận vuông hợp lệ ở các cấp đã chọn. Từng kết quả đo gắn được với cấp hoặc dữ liệu đầu vào và với phương pháp đã chạy. Kết quả so sánh ghi được thời gian của cả hai phương pháp và giải thích xu hướng theo cấp $n$.
- **Điều kiện hợp lệ và ràng buộc.** Đề xuất chạy hai cách trên cùng dữ liệu và cùng điều kiện đo. Nếu khử làm biến đổi ma trận làm việc, cả hai phép đo phải bắt đầu từ cùng giá trị đầu vào. Nêu rõ cách tính thời gian tạo bản sao hoặc chuẩn bị dữ liệu để kết quả có thể diễn giải được.
- **Trường hợp biên.** Ma trận nhỏ có thể cho thời gian gần mức nhiễu của phép đo. Ma trận thưa, nhánh 0 hoặc suy biến có thể làm dừng sớm. Cấp quá lớn có thể vượt thời gian hoặc độ sâu đệ quy khả dụng. Thời gian đo là kết quả thực nghiệm, còn công thức độ phức tạp dựa trên cách thuật toán tăng khối lượng tính.
- **Cần làm rõ.** Chọn dữ liệu và dải kích thước, đơn vị thời gian, số lần lặp, thống kê báo cáo, phần công việc được tính vào thời gian và hình thức trình bày. [Đề] yêu cầu đo và so sánh, các lựa chọn này chưa được ấn định.

#### 5.4. Tính hạng ma trận

- **Mục tiêu.** Tính số hàng khác 0 sau khi đưa $A$ về dạng bậc thang bằng phép biến đổi sơ cấp.
- **Cơ sở và công thức.** Hạng là cấp lớn nhất của một ma trận vuông con có định thức khác 0, với quy ước hạng 0 khi không có cấp dương nào thỏa. Các phép biến đổi sơ cấp bảo toàn hạng. Nếu $E=(e_{ij})$ là một dạng bậc thang thu được từ $A$, thì
  
  $$
  \operatorname{rank}(A)=\operatorname{rank}(E)
  =\#\{i:\ \text{tồn tại } j \text{ với } e_{ij}\ne0\}.
  $$
  
  Số này bằng số vị trí dẫn đầu của $E$. [GT, §§1.1.2 và 1.3]
- **Đầu vào và đầu ra.** $A$ cấp $m\times n$, kể cả chữ nhật. Kết quả là số nguyên $r$ với $0\le r\le\min(m,n)$.
- **Điều kiện hợp lệ và ràng buộc.** [Đề] yêu cầu biến đổi sơ cấp đến bậc thang rồi đếm hàng khác 0. Một phương án triển khai bằng biến đổi hàng là xét cột từ trái sang phải tại hàng trụ hiện tại, tìm hàng có phần tử khác 0 để đưa lên, rồi khử bên dưới và chuyển sang hàng trụ kế tiếp. Nếu phần hoạt động của một cột toàn 0, bỏ qua cột đó và giữ nguyên hàng trụ cho lần xét tiếp theo. Phải đạt hai điều kiện ở §5.2.1 trước khi đếm. Có thể dừng ở dạng bậc thang. Chuyển vị bảo toàn hạng theo [GT], phép tính vẫn phải thực hiện bước biến đổi đến bậc thang theo [Đề].
- **Trường hợp biên.** Ma trận toàn 0 có hạng 0. Một hàng hoặc một cột khác 0 có hạng 1. Cột không hoặc cột không có ứng viên pivot có thể nằm trước một cột có pivot. Hàng phụ thuộc có thể trở thành hàng không sau khử. Ma trận vuông khả nghịch có hạng $n$. Với dữ liệu gần phụ thuộc, hạng số học có thể phụ thuộc chính sách nhận biết 0.
- **Cần làm rõ.** Phạm vi biến đổi hàng/cột của bản cài, chiến lược chọn pivot, quy tắc nhận biết hàng khác 0 và có công bố dạng bậc thang trung gian hay không.

#### 5.5. Tìm ma trận nghịch đảo

Hai phương pháp đều nhận $A$ cấp $n\times n$. Trong số học chính xác, $A$ khả nghịch khi và chỉ khi $\det(A)\ne0$, tương đương $\operatorname{rank}(A)=n$. Khi tồn tại, $B=A^{-1}$ là duy nhất và thỏa $AB=BA=I_n$. Nếu $A$ suy biến, cả hai phương pháp phải báo được trạng thái không khả nghịch. [Đề, Chương 1] [GT, §§1.1.4, 1.2, 1.3, 1.4]

##### 5.5.1. Gauss–Jordan trên ma trận ghép

**API triển khai ngày 2026-11-26:**
`src/matrix_inverse_gauss_jordan.py::matrix_inverse_gauss_jordan(A)`.
Nhận NumPy ndarray vuông, không rỗng, dtype nguyên/thực/phức, dữ liệu hữu hạn;
tính bằng float64 hoặc complex128 và trả mảng độc lập, không sửa đầu vào kể cả
khi báo lỗi. Kiểu đầu vào/dtype không hỗ trợ gây TypeError; shape sai, dữ liệu
không hữu hạn, suy biến số hoặc tràn số gây ValueError.

Chọn pivot có trị tuyệt đối lớn nhất trong phần cột còn lại, hòa chọn hàng
đầu tiên. Ngưỡng loại pivot là `eps*n*max(abs(A))`, với eps của float64.
Ngưỡng này có thể loại ma trận khả nghịch nhưng kém điều kiện; không phải
kiểm tra suy biến chính xác. Bản cài đặt chuẩn hóa pivot rồi khử cả phía
trên và dưới ngay ở mỗi cột, thực hiện cùng các phép biến đổi hàng trên
`[A | I]`. Chi phí O(n³) thời gian, O(n²) bộ nhớ; không dùng inverse/solver
thư viện. Các lựa chọn này cụ thể hóa các mục còn mở bên dưới cho API này.

```python
import numpy as np
from chapters.ch1_linear_algebra.src.matrix_inverse_gauss_jordan import (
    matrix_inverse_gauss_jordan,
)

A = np.array([[4, 7], [2, 6]])
B = matrix_inverse_gauss_jordan(A)  # [[0.6, -0.7], [-0.2, 0.4]]
```

**Kiểm chứng thực tế 2026-11-26:**
`.venv/Scripts/python.exe -m pytest chapters/ch1_linear_algebra/tests -q`
đạt **1041 passed in 1.80s**. Test mới ở
`tests/test_matrix_inverse_gauss_jordan.py`: đáp án tay, NumPy inv trên cùng
dữ liệu máy được nâng kiểu, cả hai dư `AB-I` và `BA-I`, số phức, đổi hàng,
đổi thang đo, ma trận suy biến/gần suy biến, đầu vào sai, tràn số và bảo toàn
đầu vào. Dung sai oracle `rtol=1e-12, atol=1e-14`; dư tuyệt đối `1e-12`
cho các ma trận kiểm thử có điều kiện tốt. Chương 6 đã dùng API này qua
adapter `inverse_gj`; xem `chapters/ch6_estimation/tests/test_ch1_integration.py`.

Hàm F15 [inverse_gauss_jordan](src/inverse_gauss_jordan.py) là API riêng. Hàm
này dùng số hữu tỉ chính xác cho đầu vào nguyên và báo lỗi suy biến bằng
`numpy.linalg.LinAlgError`. Chương 6 tiếp tục dùng API mô tả ở trên.

- **Mục tiêu.** Khảo sát khả nghịch bằng biến đổi hàng trên $(A\mid I_n)$ và lấy nghịch đảo từ khối phải nếu quá trình thành công.
- **Cơ sở và công thức.** Một dãy phép biến đổi hàng tương ứng với nhân trái cả hai khối bởi cùng một ma trận khả nghịch $P$. Vì vậy $(A\mid I_n)$ trở thành $(PA\mid P)$. Khi $PA=I_n$, ta có $P=A^{-1}$.
- **Đầu vào và đầu ra.** $A$ cấp $n\times n$. Kết quả là ma trận $n\times n$ hoặc trạng thái không khả nghịch. Ma trận ghép làm việc có kích thước $n\times 2n$.
- **Điều kiện hợp lệ và ràng buộc.** Sau khi ghép, thực hiện hai giai đoạn của [GT, §1.4]. [Đề] yêu cầu chọn pivot trong quá trình khử.
  1. **Khử xuôi.** Ở cột $j$ của khối trái, chọn pivot từ hàng $j$ trở xuống theo chiến lược sẽ được nhóm chốt. Nếu cần, đổi toàn bộ hai hàng của ma trận ghép. Dùng phép cộng bội để triệt các phần tử bên dưới trụ. Nếu không có ứng viên pivot khác 0 trong cột đang xét của phần còn lại, báo không khả nghịch và dừng trước phép chia. Nếu khử xuôi hoàn tất với mọi phần tử đường chéo khác 0, chuyển sang giai đoạn 2.
  2. **Khử ngược và chuẩn hóa.** Nhân hàng với nghịch đảo của pivot để đưa pivot về 1, rồi triệt các phần tử ở trên pivot để khối trái thành $I_n$. Mọi phép tác động trên toàn bộ hàng, gồm cả $n$ cột bên phải. Kết quả là $(I_n\mid B)$ với $B=A^{-1}$.
- **Trường hợp biên.** Phần tử đường chéo bằng 0 tại một bước vẫn có thể có pivot khác 0 ở hàng dưới. Cột hoạt động toàn 0 làm phương pháp dừng với trạng thái không khả nghịch. Với $[a]$ và $a\ne0$, đầu ra là $[1/a]$. Với $I_n$, khối kết quả là $I_n$. Ma trận gần suy biến cần chính sách sai số ở §8.
- **Cần làm rõ.** Tiêu chí xếp thứ tự ứng viên pivot, xử lý hòa và gần 0, cùng kiểu báo không khả nghịch. Kết luận khả nghịch về mặt lý thuyết có thể lấy từ khử trên $(A\mid I_n)$. Cách phối hợp với nhánh tính định thức trong số học hữu hạn cần chốt nếu nhóm muốn thực hiện thêm bước đối chiếu nội bộ.

##### 5.5.2. Công thức ma trận phụ hợp

- **Mục tiêu.** Tính nghịch đảo từ các phần phụ đại số và định thức.
- **Cơ sở và công thức.** Với $C_{ij}=(-1)^{i+j}\det(M_{ij})$, ma trận phụ hợp có phần tử $\operatorname{adj}(A)_{ij}=C_{ji}$. Dùng chuyển vị thông thường của ma trận $(C_{ij})$. Vì $A\operatorname{adj}(A)=\operatorname{adj}(A)A=\det(A)I_n$, khi $\det(A)\ne0$ ta có
  
  $$
  A^{-1}=\frac{\operatorname{adj}(A)}{\det(A)},\qquad
  (A^{-1})_{ij}=\frac{C_{ji}}{\det(A)}.
  $$
  
  Công thức theo [GT, §1.2, tính chất 11], với ký hiệu $\operatorname{adj}$ như [Đề].
- **Đầu vào và đầu ra.** $A$ cấp $n\times n$. Đầu ra là ma trận $n\times n$ nếu khả nghịch, hoặc trạng thái không khả nghịch khi suy biến.
- **Điều kiện hợp lệ và ràng buộc.** Xét $\det(A)$ trước khi chia. Nếu định thức bằng 0, báo không khả nghịch. Nếu khác 0, lập phần phụ đại số có dấu, chuyển vị và chia từng phần tử cho cùng định thức. Trên miền phức, thao tác chuyển vị này giữ nguyên giá trị của từng phần phụ đại số.
- **Trường hợp biên.** Với $n=1$, $[a]^{-1}=[1/a]$ khi $a\ne0$, có thể xử lý trực tiếp. Nếu muốn dùng một công thức phụ hợp thống nhất, quy ước nội bộ $\det(M_{11})=1$ cho ma trận con $0\times0$ dẫn đến $\operatorname{adj}([a])=[1]$. Quy ước nội bộ này là một phương án và độc lập với chính sách chấp nhận đầu vào rỗng. Với $n=2$ phần phụ đại số dùng định thức cấp 1. Với ma trận suy biến, phép chia không xác định.
- **Cần làm rõ.** Chọn cách tính định thức của $A$ và các ma trận con từ hai phương pháp tự cài. Chốt cách xử lý nội bộ cấp 1, quy tắc số học cho mẫu số rất nhỏ và cách báo không khả nghịch.

### 6. Ràng buộc toán học và kỹ thuật

- **Kích thước.** Kiểm tra cấu trúc hai chiều và điều kiện của phép trước khi tính. Cộng yêu cầu hai kích thước giống nhau. Nhân yêu cầu khớp chiều trong. Lũy thừa, định thức, nghịch đảo và năm dạng nhận biết nêu tại §§5.2.2–5.2.6 dùng ma trận vuông. Chuyển vị, chuyển vị liên hợp, nhận dạng bậc thang và tính hạng áp dụng cho ma trận chữ nhật.
- **Bảo toàn dữ liệu đầu vào.** Các hàm thuộc năm nhóm chức năng Chương 1 phải bảo toàn dữ liệu ma trận đầu vào của người gọi. Khi thuật toán cần biến đổi sơ cấp, khử, cập nhật phần tử hoặc sửa ma trận trung gian, phải thực hiện trên dữ liệu làm việc riêng, bảo đảm các thay đổi không tác động đến đầu vào. Quy tắc này đặc biệt áp dụng cho tính định thức bằng biến đổi sơ cấp, tính hạng và tìm nghịch đảo bằng Gauss–Jordan. [Quy tắc nhóm trưởng trong ZIP, `flow/RULES.md`, §3.4 và `flow/prompt_templates.md`, P01]
- **Phép biến đổi sơ cấp.** Cho $i\ne j$, đổi $R_i$ với $R_j$, nhân $R_i$ với $s\ne0$, hoặc thay $R_i$ bằng $R_i+\lambda R_j$ với $\lambda\in\mathbb F$. Các thao tác tương ứng trên cột cũng là phép biến đổi sơ cấp. Tất cả bảo toàn hạng. Ảnh hưởng đối với định thức lần lượt là nhân với $-1$, nhân với $s$ và giữ nguyên. Gauss–Jordan ở §5.5.1 chỉ dùng biến đổi hàng và áp dụng trên cả hai khối của ma trận ghép.
- **Điều kiện khả nghịch.** $\det(A)\ne0$ và hạng đầy đủ là các điều kiện tương đương trên ma trận vuông trong số học chính xác. Phải kiểm tra mẫu số hoặc pivot theo phương pháp tương ứng trước khi chia. Ma trận chữ nhật là ngoài miền của phép tìm nghịch đảo, còn ma trận vuông suy biến thuộc miền đầu vào và phải báo không khả nghịch.
- **Phương pháp và thư viện.** Giữ các phương pháp ở §5 và quy định tại §I.1. Các hàm thư viện cho trực tiếp tích, lũy thừa, định thức, hạng hoặc nghịch đảo nằm ngoài phần tính toán tự cài khi chúng thay thế thuật toán được giao. Tiện ích lưu trữ, kiểm tra dữ liệu hoặc thực hiện phép toán vô hướng có thể được cân nhắc theo quy tắc chung. Vai trò đối chiếu thư viện và kiểm thử tự động thực hiện ở các bước được nêu trong [Đề].
- **Sai số số học.** Nếu dùng chấm động, phép khử và định thức có thể tích lũy sai số làm tròn. Triệt tiêu, tràn số hoặc số quá nhỏ có thể làm thay đổi kết luận dựa trên giá trị tính được. Quy tắc nhận biết số bằng 0 cho pivot và hạng, quy tắc so sánh cặp phần tử cho nhận dạng, và dung sai kiểm chứng kết quả là những quyết định có mục đích khác nhau. Có thể cân nhắc độ lớn phần tử, quy mô của hàng hoặc ma trận, kiểu dữ liệu và sai số tuyệt đối/tương đối. Áp dụng cùng ý nghĩa “bằng 0” ở những quyết định phải nhất quán, chẳng hạn xác định hàng khác 0 ở dạng bậc thang. [Đề, Chương 1] nêu tình huống suy biến, gần suy biến và số điều kiện để nhóm xem xét khi kiểm chứng.
- **Suy biến và gần suy biến.** Với số học chính xác, ma trận có định thức khác 0 vẫn khả nghịch dù độ lớn định thức nhỏ. Độ lớn tuyệt đối của định thức phụ thuộc mạnh vào thang đo vì $\det(\lambda A)=\lambda^n\det(A)$. Vì vậy một định thức tính ra rất nhỏ, hoặc một pivot được xem là 0 theo chính sách số học, cần được diễn giải theo chính sách nhóm chốt. Nếu các phương pháp đưa ra kết luận số học khác nhau gần ngưỡng, quy tắc phản hồi và cách kiểm chứng cần được xác định trước khi cài đặt.

### 7. Trường hợp biên và ngoại lệ

| Nhóm hoặc tình huống | Kết quả hoặc cách hiểu ở mức toán học | Điểm cần quyết định ở mức kỹ thuật |
| --- | --- | --- |
| Dữ liệu đầu vào chung | Một ma trận xác định bảng hai chiều. Hàng khác độ dài, phần tử ngoài miền hoặc đầu vào một chiều chưa quy đổi không xác định đầu vào hợp lệ của phép. | Kiểu nhận, quy tắc chuyển đổi, dữ liệu không hữu hạn và cách báo lỗi. |
| Chiều bằng 0 | Các hợp đồng hiện tại mô tả kích thước dương. | Xác định có tiếp nhận các dạng $0\times0$, $0\times n$, $m\times0$ và quy ước tương ứng hay không. |
| Chuyển vị và chuyển vị liên hợp | Ma trận hàng thành ma trận cột và ngược lại. $1\times1$ giữ kích thước. Liên hợp đổi dấu phần ảo nếu có. | Chính sách bản sao, kiểu và miền phần tử. |
| Cộng, nhân | Lệch kích thước ở phép cộng hoặc lệch chiều trong ở phép nhân là ngoài miền. Kết quả $1\times1$ vẫn là ma trận. | Biểu diễn lỗi kích thước và kiểu tích lũy. |
| Lũy thừa | Ma trận vuông với $k=1$ trả giá trị $A$. Với $k>0$, ma trận không và đơn vị giữ giá trị tương ứng. | Hỗ trợ $k=0$, $k<0$, phạm vi và kiểu của $k$. |
| Nhận dạng bậc thang | Ma trận toàn 0 kích thước dương ở dạng bậc thang. Hàng không xen trước hàng khác 0 hoặc cột dẫn đầu không tăng nghiêm ngặt làm điều kiện sai. | Chính sách nhận biết số và hàng bằng 0. |
| Các dạng vuông | $1\times1$ là tam giác trên/dưới, đường chéo và đối xứng. Hermitian còn cần phần tử duy nhất là thực. | Phản hồi cho đầu vào chữ nhật và chính sách bằng nhau. |
| Định thức | Cấp 1 lấy phần tử duy nhất. Cấp 2 là hiệu hai tích. Khi khử, đổi hàng phải cập nhật dấu. Không có pivot trong phần hoạt động của cột cần khử cho định thức 0. | Chọn pivot, chính sách gần 0, giới hạn kích thước đo và độ sâu Laplace. |
| Hạng | Ma trận không có hạng 0. Thiếu pivot tại một cột có thể vẫn còn pivot ở cột sau. Một hàng hoặc cột khác 0 có hạng 1. | Quy tắc nhận biết hạng số học của ma trận gần phụ thuộc và có trả dạng bậc thang hay không. |
| Nghịch đảo | Ma trận vuông suy biến phải được báo đúng. Nếu phần tử trụ hiện tại bằng 0, vẫn phải xét khả năng đổi hàng. Cấp 1 khả nghịch khi $a\ne0$. | Chính sách pivot, gần suy biến, phản hồi khi kết luận số học khác nhau và xử lý cấp 1 trong công thức phụ hợp. |

### 8. Nội dung cần chốt

| Quyết định | Nội dung cần ghi trước khi thiết kế phần phụ thuộc |
| --- | --- |
| Miền số | **ĐÃ CHỐT.** Hỗ trợ cả ma trận thực và ma trận phức cho cả năm nhóm chức năng trong miền toán học phù hợp của từng phép. Quy tắc cho toán hạng hỗn hợp và kiểu trả về còn mở. |
| Biểu diễn đầu vào và đầu ra | Chọn kiểu bảng ma trận và kiểu số. Nêu cách xử lý mảng một chiều, hàng lệch, chuỗi, boolean, NaN, vô cực và chính sách nâng kiểu. Bảo toàn đầu vào theo §6. Chốt kiểu dữ liệu làm việc của phép khử để lưu kết quả phép chia. |
| Kích thước bằng 0 | Chốt tiếp nhận hay báo lỗi cho kích thước bằng 0. Nếu tiếp nhận, quy định riêng các phép được định nghĩa và hình dạng kết quả. Chốt cách xử lý nội bộ $M_{11}$ của phụ hợp tách khỏi quyết định về đầu vào công khai. |
| Số mũ ma trận | Chốt tập giá trị và kiểu của $k$, gồm quyết định riêng cho 0 và số âm. Nếu hỗ trợ số âm, chốt cách báo khi ma trận suy biến. |
| Nhận dạng ngoài miền | Quyết định trả sai hay báo kích thước không phù hợp khi gọi phép nhận dạng dạng vuông với ma trận chữ nhật. Chốt cách trình bày kết luận nếu kiểm tra nhiều dạng cùng lúc. |
| Pivot | Chọn chiến lược cho mỗi phép khử, bao gồm cách tìm ứng viên và giải quyết khi có nhiều ứng viên ngang nhau. Phương án có thể cân nhắc là phần tử khác 0 đầu tiên, độ lớn lớn nhất trong phần cột còn lại hoặc độ lớn tương đối theo hàng. [Đề] bắt buộc chọn pivot cho Gauss–Jordan. |
| Sai số và gần suy biến | Chọn số học chính xác hoặc số chấm động nếu phù hợp. Với số chấm động, chốt cách so sánh với 0, so sánh phần tử, xử lý thang đo và phản hồi khi hai phương pháp có kết luận khác nhau. Quyết định dung sai kiểm chứng ở bước tương ứng. |
| Một số lựa chọn thuật toán | Chốt hàng/cột khai triển Laplace, có rút gọn nhánh hệ số 0 hay không, có nhân chuẩn hóa hàng khi tính định thức hay không, và cách dùng các hàm định thức tự cài để tính phụ hợp. Chốt kiểu thông báo “không khả nghịch” và cách phân biệt với đầu vào sai. |
| Đo thời gian | Chốt ma trận và dải cấp, đồng hồ đo, đơn vị, số lần lặp, cách tổng hợp, cách xử lý sao chép đầu vào và hình thức trình bày so sánh. |

**Quyết định miền số đã chốt**

Nhóm hỗ trợ cả ma trận thực và ma trận phức, với $\mathbb F\in\{\mathbb R,\mathbb C\}$, cho cả năm nhóm chức năng trong miền toán học phù hợp của từng phép. $A^T$ chỉ đổi hàng và cột, còn $A^H$ đồng thời liên hợp từng phần tử. Đối xứng dùng điều kiện $A^T=A$, Hermitian dùng $A^H=A$. Phép nhân trên số phức dùng tổng tích thông thường. Định thức và nghịch đảo tính trên trường số đang xét, hạng luôn là số nguyên. Kiểu dữ liệu, quy tắc nâng kiểu và các quyết định kỹ thuật khác tiếp tục theo các mục còn mở trong bảng trên.

#### 8.1. Hợp đồng riêng CH1-F02 — CONFIRMED ngày 24/11/2026

**Nguồn phê duyệt:** người dùng xác nhận “CONFIRMED — APPROVED GÓI A
RIÊNG CHO CH1-F02” trong cuộc trò chuyện triển khai. Quyết định này chỉ áp
dụng cho `matrix_conjugate_transpose(A)`, độc lập với nghiệm thu F01. Các
quyết định còn mở ở bảng §8 tiếp tục áp dụng cho các hàm chưa được duyệt.

- Nhận NumPy ndarray hai chiều với số hàng và số cột dương; dtype signed
  integer, unsigned integer, floating-point hoặc complex (`i/u/f/c`).
  Không chuyển đổi ngầm list, tuple, mảng một chiều hoặc dtype khác.
- Trả ndarray mới có shape đảo chiều, giữ dtype và không chia sẻ bộ nhớ
  với đầu vào. Bảo toàn đầu vào theo §6.
- Chấp nhận NaN/Infinity. Chuyển vị và liên hợp từng phần tử: giữ phần
  thực, đổi dấu phần ảo; không dùng phép toán toàn ma trận thay thuật toán.
  Đây là quy tắc giao diện cho giá trị máy, không coi NaN/Infinity là phần
  tử của trường số trong định nghĩa toán học.
- `TypeError` cho loại đối tượng hoặc dtype không hỗ trợ; `ValueError`
  cho sai số chiều hoặc chiều bằng 0. Không cố định thông báo lỗi hoặc
  thứ tự kiểm tra khi có nhiều vi phạm đồng thời.
- Kiểm tra chính xác shape, dtype và giá trị; với số phức kiểm tra riêng
  từng thành phần, vị trí NaN và dấu Infinity. Không dùng dung sai.
- Chưa mở rộng cam kết ngữ nghĩa mask/metadata của các subclass đặc biệt.
  Kiểm thử có thể dùng ndarray thông thường, view không liên tục và input
  chỉ đọc mà không thay đổi giao diện đã duyệt.

**Gate 1:** đủ hợp đồng để triển khai riêng F02 sau khi đối chiếu OP-04,
nhánh liên hợp OP-05 và phần F02 của PRES-01. Không có quyết định BLOCKING
còn lại cho phạm vi này. Các lựa chọn cũ trong gói A đã được chuyển từ
PROPOSED sang CONFIRMED; không có đề xuất bổ sung chặn triển khai.
Phê duyệt giao diện không xác nhận mã, kết quả test hoặc Understanding Gate.
Nhật ký tương tác và thực thi được ghi riêng trong `../../PROMPT_LOG.md`.

### 9. Tiêu chí hoàn thành Bước 1

- [x] Tài liệu mô tả đủ năm nhóm, chỉ rõ quan hệ với yêu cầu Chương 1 và nguồn giáo trình.
- [x] Từng phép có mục tiêu, công thức, đầu vào, đầu ra, điều kiện, ràng buộc, trường hợp biên và quyết định còn mở.
- [x] Các yêu cầu về tự cài, chọn pivot ở Gauss–Jordan, dấu của định thức, đo thời gian và thông báo không khả nghịch có vị trí cụ thể trong đặc tả.
- [x] Phân biệt được kết quả toán học chính xác với cách biểu diễn và so sánh trên máy. Phần III mô tả ảnh hưởng của lựa chọn miền số.
- [ ] Nhóm ghi lại các quyết định ở §8 có ảnh hưởng đến kết quả mong đợi hoặc miền đầu vào trước khi xác lập oracle cho các tình huống phụ thuộc. Các tình huống đã có kết quả toán học rõ ràng có thể được đưa sang bước xác lập oracle trước.
- [ ] Nhóm chốt các quy ước đo thời gian trước khi đánh giá thực nghiệm hai cách tính định thức. Các quyết định tổ chức mã và trình bày kết quả có thể được chốt khi thiết kế phần tương ứng.

## PHẦN III — PHÂN TÍCH SỐ PHỨC

### III.1. Tác động theo chức năng

| Chức năng | Thực và phức dùng chung điều gì | Điểm phụ thuộc miền số |
| --- | --- | --- |
| Chuyển vị | Đổi chỉ số hàng–cột, giữ giá trị. | Trên $\mathbb C$, dùng cùng công thức với phần tử phức. |
| Chuyển vị liên hợp | Đổi chỉ số, sau đó lấy liên hợp từng phần tử. | Trên $\mathbb R$, liên hợp giữ nguyên và kết quả trùng chuyển vị. Trên $\mathbb C$, phần ảo đổi dấu. |
| Cộng | Cộng theo phần tử, cùng kích thước. | Toán hạng hỗn hợp cần quy tắc nâng kiểu nếu được tiếp nhận. |
| Nhân | Cùng điều kiện chiều trong và tổng tích $a_{i\ell}b_{\ell j}$. | Trên $\mathbb C$, dùng phép nhân và cộng phức trong tổng. Số tích và tổng theo kích thước giữ nguyên. |
| Lũy thừa | Cùng cấu trúc tích lặp cho số mũ nguyên dương. | Cần giữ phần ảo qua từng tích. Miền số đã chốt, tập số mũ tiếp tục còn mở. |
| Bậc thang | Cùng điều kiện về hàng không và cột của phần tử dẫn đầu. | $z=0$ đúng khi cả phần thực và phần ảo bằng 0. Nếu dùng xấp xỉ, có thể dựa trên độ lớn $\lvert z\rvert$. |
| Tam giác trên/dưới và đường chéo | Cùng vị trí cần bằng 0. | Điều kiện 0 áp dụng cho toàn bộ phần tử phức. Đường chéo của các dạng này có thể chứa số phức. |
| Đối xứng | So $a_{ij}$ với $a_{ji}$. | Trên số phức, giá trị đối ứng phải bằng nhau trực tiếp. Số phức trên đường chéo vẫn phù hợp với đối xứng. |
| Hermitian | So $a_{ij}$ với $\overline{a_{ji}}$. | Trên $\mathbb R$, điều kiện trùng đối xứng. Trên $\mathbb C$, đường chéo phải thực và các cặp ngoài chéo phải liên hợp. |
| Định thức Laplace | Cùng hệ số $(-1)^{i+j}$, ma trận con và công thức đệ quy. | Kết quả tổng quát có thể phức. Với dữ liệu phức, dấu $(-1)^{i+j}$ vẫn là hệ số nhân. |
| Định thức qua khử và đo thời gian | Cùng phép biến đổi hàng, dấu đổi hàng và công thức tích đường chéo. Vẫn đo hai phương pháp. | Phép chia và tích có thể phức. Khi so độ lớn của ứng viên pivot, dùng độ lớn số phức. Cấu trúc tăng theo $n$ giữ nguyên nếu mỗi phép vô hướng có chi phí hằng số. |
| Hạng | Cùng định nghĩa bằng định thức con và cách tính qua bậc thang. Kết quả luôn nguyên. | Hệ số khử có thể phức. Với ma trận có toàn phần tử thực, xét trên $\mathbb R$ hay $\mathbb C$ cho cùng hạng chính xác vì các định thức con vẫn giữ nguyên giá trị. |
| Nghịch đảo Gauss–Jordan | Cùng ma trận ghép, biến đổi hàng và điều kiện hạng đầy đủ. | Khối phải và hệ số khử có thể phức. Chọn pivot và nhận biết 0 cần dùng tiêu chí có nghĩa trên số phức. |
| Nghịch đảo bằng phụ hợp | Cùng các phần phụ đại số, chuyển vị và chia cho định thức. | Dùng $C_{ji}$ trong tử số, giữ nguyên giá trị phức của phần phụ đại số. |

### III.2. Chọn pivot và xử lý sai số trên miền phức

- Trong số học chính xác, phép chia hợp lệ khi pivot là $z\ne0$. Muốn xếp hạng các ứng viên phức theo độ lớn cần dùng một tiêu chí nhận giá trị thực. Nếu nhóm lựa chọn pivot lớn nhất theo độ lớn, tiêu chí là $\lvert z\rvert=\sqrt{(\Re z)^2+(\Im z)^2}$. Tiêu chí theo độ lớn cũng chính là trị tuyệt đối khi $z$ là số thực.
- Nếu tiếp nhận chấm động, có thể dùng độ lớn của sai khác để so sánh phần tử. Ví dụ, đại lượng để xét hai cặp liên hợp là $\lvert a_{ij}-\overline{a_{ji}}\rvert$. Điều kiện đường chéo của Hermitian tương ứng với phần ảo gần 0 theo chính sách nhóm chọn. Quy tắc xấp xỉ nên xác định rõ quan hệ giữa kiểm tra đường chéo riêng và so sánh $A$ với $A^H$.
- Với định thức và nghịch đảo, kết quả có thể cần giữ phần thực lẫn phần ảo. Từ các công thức suy ra $\det(A^H)=\overline{\det(A)}$, nên một ma trận Hermitian chính xác có định thức thực. Hạng vẫn là số nguyên. Những điều này là tính chất toán học của kết quả, còn kiểu trả về trên máy phụ thuộc chính sách kiểu dữ liệu.
- Số phức mở rộng lớp dữ liệu cần xét khi kiểm chứng, nhất là trường hợp phần ảo ảnh hưởng kết luận, số phức có phần thực bằng 0 và ghép dữ liệu thực/phức. Các phép vô hướng phức có thể tốn thêm thời gian và bộ nhớ. Phần tăng công thiết kế tập trung vào kiểu dữ liệu, nhận biết 0, so sánh và kiểm chứng. Cấu trúc các thuật toán bắt buộc giữ nguyên. Nếu dùng kiểu phức có sẵn, có thể dùng chung phần lớn phép toán vô hướng và các bước khử, nên phần cài đặt thuật toán tăng ít. Nếu tự xây dựng số học phức chính xác, công sức tăng do phải hiện thực và kiểm chứng thêm các phép vô hướng.

### III.3. Phương án và quyết định của nhóm

| Phương án | Hệ quả đối với phạm vi | Trạng thái và nội dung còn mở |
| --- | --- | --- |
| Hỗ trợ ma trận thực | Có đủ năm nhóm. Chuyển vị liên hợp cho cùng kết quả với chuyển vị. Hermitian cho cùng kết luận với đối xứng trên mọi dữ liệu hợp lệ. | Phương án tham khảo trong phân tích. Nhóm đã chọn hỗ trợ cả ma trận thực và phức. |
| Hỗ trợ ma trận thực và phức | Có thể biểu hiện sự khác nhau giữa hai phép chuyển vị và giữa hai dạng đối xứng/Hermitian. Cùng các công thức và quy trình khử. | **ĐÃ CHỐT về miền số.** Kiểu dữ liệu phức, quy tắc nâng kiểu khi trộn thực/phức, thước đo cho pivot và tiêu chí bằng 0 còn mở. |

Nhóm đã chọn hỗ trợ cả số thực và số phức theo quyết định tại §8. Các chức năng chuyển vị, chuyển vị liên hợp, đối xứng và Hermitian được phân biệt theo định nghĩa trên cả hai miền. Kiểu dữ liệu, quy tắc nâng kiểu, chiến lược pivot, dung sai và các quyết định kỹ thuật khác tiếp tục còn mở tại §8.

## PHẦN IV — TỰ KIỂM TRA

- [x] Đủ năm nhóm chức năng, gồm năm phép toán và sáu dạng nhận biết.
- [x] Giữ công thức nhân tự cài và quy định về `@`, `np.dot`. Có Laplace đệ quy, khử định thức có theo dõi dấu, yêu cầu đo thời gian, hạng qua dạng bậc thang, và hai cách tính nghịch đảo.
- [x] Công thức và điều kiện bám [GT, §§1.1–1.4]. Đọc đối chiếu các dấu của phần phụ đại số, hai giai đoạn Gauss–Jordan và chuyển vị thường trong công thức phụ hợp.
- [x] Đầu vào, hình dạng đầu ra, điều kiện tồn tại, trường hợp biên và tình huống không khả nghịch được nêu theo từng phép.
- [x] Phân biệt bậc thang với bậc thang rút gọn và phân biệt đối xứng với Hermitian. Phân tích tác động của số phức cho mọi chức năng.
- [x] Phân biệt yêu cầu trong [Đề], cơ sở từ [GT], lựa chọn kỹ thuật và các quyết định mở. Miền số triển khai đã chốt là cả thực và phức. Dung sai, chiến lược pivot, số mũ 0 hoặc âm và dữ liệu rỗng được ghi để nhóm chốt.
- [x] Sản phẩm giới hạn ở Bước 1. Các mục kiểm chứng của [Đề] được ghi ở mức yêu cầu nguồn. Bài mẫu, đề tự đặt, oracle, ca kiểm thử, mã và số đo thực nghiệm thuộc các bước sau.
