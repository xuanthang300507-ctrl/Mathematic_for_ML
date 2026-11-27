# PROMPTS.md – Prompt log Chương 3

> Công cụ dùng trong phiên hoàn thiện gói này: ChatGPT (GPT-6). Nếu nhóm còn dùng Gemini/Copilot/Claude hoặc phiên bản khác, bổ sung đúng công cụ và phiên bản thực tế. Prompt 2 bên dưới là tình huống tái hiện từ lỗi có sẵn trong mã nguồn ban đầu, không khẳng định là bản chép nguyên văn một hội thoại cũ.

## Prompt 1 – Prompt chính xây dựng và kiểm chứng Chương 3

**Ngữ cảnh:** Bài tập lớn môn Phương pháp toán cho Máy học; phần được phân công là Chương 3 – Giải tích ma trận. Đầu vào ban đầu gồm mã Python sử dụng NumPy/Matplotlib và tài liệu yêu cầu Chương 3.

**Prompt (chuẩn hóa từ yêu cầu người học đã cung cấp):**

> Hãy rà soát và hoàn thiện chương trình Python cho Chương 3 – Giải tích ma trận. Sử dụng NumPy cho phép tính, Matplotlib cho biểu đồ và pytest cho kiểm thử. Cài đặt gradient số bằng sai phân tiến/trung tâm, Jacobian, Hessian, các công thức đạo hàm giải tích gồm a.T@x, A@x, x.T@A@x, ||A@x-b||², trace(A@X), trace(X.T@A@X), a.T@X@b, ||X||_F² và det(X). Kiểm chứng từng công thức bằng sai phân số, kiểm chứng quy tắc tích và quy tắc chuỗi trên ví dụ bài giảng, chú ý shape và thứ tự nhân Jacobian. Bổ sung Taylor bậc 1/2, hai bài tự đặt (một bài cơ bản, một bài ứng dụng hồi quy tuyến tính), kiểm tra Loss/Gradient/Hessian/Eigenvalues. Thêm kiểm thử dữ liệu biên, type hints, docstring, README, LOG và AUDIT. Không được ghi kết quả chạy hoặc lịch sử công cụ nếu chưa thực sự kiểm tra.

**Kết quả:** đã bổ sung mã, test và tài liệu. Kết quả chạy thực tế ghi trong `LOG.md`.

## Prompt 2 – Trường hợp chưa tốt: biểu đồ gradient không thể hiện bậc sai số

**Prompt tái hiện tình huống chưa tốt:**

> Hãy vẽ đồ thị sai số của sai phân tiến và sai phân trung tâm cho hàm bậc hai, thêm hai đường tham chiếu O(delta) và O(delta^2).

**Kết quả chưa tốt trong mã ban đầu:** hàm thử là `f(x)=x0**2 + 3*x1**2`. Sai phân trung tâm cho đạo hàm chính xác về mặt sai số cắt cụt đối với hàm bậc hai; do đó đường Central gần như nằm ở mức sai số làm tròn, không biểu diễn rõ miền hội tụ bậc hai.

**Prompt sửa:**

> Thay hàm thử bằng hàm có thành phần bậc ba, chẳng hạn `f(x,y)=x^3+2y^3+xy`. Tính gradient giải tích chính xác, khảo sát nhiều delta trên thang log-log, vẽ đường tham chiếu O(delta) và O(delta^2). Phân tích cả sai số cắt cụt và sai số làm tròn; không kết luận delta càng nhỏ thì luôn càng chính xác.

**Bài học:** thiết kế ví dụ/oracle phải làm lộ được đặc tính cần kiểm chứng; một test chạy qua chưa chắc đã chứng minh được bậc hội tụ.

## Thông tin cần người nộp xác nhận
- Công cụ AI và phiên bản thực tế đã dùng trong toàn bộ quá trình.
- Nếu giảng viên yêu cầu prompt log nguyên văn: thay phần chuẩn hóa/tái hiện bằng bản sao prompt và phản hồi thật từ lịch sử hội thoại của nhóm.
