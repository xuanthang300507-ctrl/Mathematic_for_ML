# Nhật ký prompt và hoàn thiện Chương 1

## Khai báo công cụ và nguồn

- Công cụ sử dụng: Codex desktop.
- Định danh mô hình/phiên bản chính xác: không được cung cấp trong log gốc hoặc các lượt hiện tại. Không suy ra từ tên ứng dụng hay đoán phiên bản. Đây là thông tin nguồn còn thiếu, cần khai báo trung thực khi nộp.
- [Log gốc khôi phục](evidence/history/prompt_log_original.md) là bản sao byte-for-byte từ tệp người bàn giao trên máy. [Manifest](evidence/history/recovery_manifest.json) lưu kích thước và SHA-256 để đối chiếu. Không thay đổi những tương tác và kết quả lịch sử.
- [Prompt F15 gốc](evidence/history/prompt_f15_original.txt) đã được khôi phục từ attachment được hồ sơ cũ dẫn tới.
- [Hai prompt tiêu biểu](prompt_examples.md) giữ trường hợp F15 sinh mã và F12 có test chưa tương thích; phần lịch sử không được biến thành một lần chạy mới.

Log gốc chứa các quyết định, prompt, phản hồi và output đã lưu cho những lượt có chứng cứ. Đây không phải tuyên bố đã có toàn bộ mọi cuộc trò chuyện từ lúc bắt đầu dự án; không tự điền phần lịch sử không được lưu.

## Lượt rà soát và phát hiện lỗi ngày 03/12/2026

Yêu cầu người dùng: “tôi được bàn giao phụ trách chương 1 của toàn bài, kiểm tra lại toàn bộ nội dung chương 1, so với hệ thống có lỗi hay chưa hoàn chỉnh không, phân tích trước khi tôi đồng ý triển khai chỉnh sửa nếu có”. Người dùng còn yêu cầu dùng thử website và ghi ý tưởng, hạn chế của phần cá nhân.

AI đối chiếu đề, mã và UI, tái hiện ma trận `[[0.5,0.5],[24.5,24.5]]`: hạng thực tế 1, nhưng hàm khử float so sánh đúng với 0 trả hạng 2 và một ứng viên nghịch đảo có dư 1.28125. Lỗi được phát hiện bằng quan hệ hàng tỉ lệ, phép tính độc lập và dùng thử giao diện. Hồ sơ tại [review_2026_12_03](review_2026_12_03/GHI_CHU_RA_SOAT_CHUONG_1.txt) là ảnh chụp trước khi sửa, không phải trạng thái hiện hành.

## Lượt sửa đầu và giới hạn của phản hồi AI

Người dùng chốt phạm vi (nguyên văn):

> là sửa code trong nhánh chuong1 thôi đúng không, không được sửa ở bất kì file khác vì đây là code chung. chỉ sửa của chương 1 thôi nhé, các dòng comment giữ nguyên, chỉ sửa code cho đúng thôi nha

AI sửa lớp API để kiểm tra hạng số và cả hai dư, thêm 16 test. Lần chạy sau sửa đạt 2135 test chương 1 và 29 test tích hợp. Bản sửa này mới ngăn UI báo sai, chưa sửa hành vi mặc định của hai hàm lõi. Khi người dùng hỏi lại mức đầy đủ, AI đã nêu rõ giới hạn đó; không coi lớp chặn API là bằng chứng lõi đã đúng.

Bài học: phải thử gọi trực tiếp hàm công khai và nối kết tiêu chí toán học với API, không chỉ kiểm tra thông báo hiển thị. Đây là một phản hồi/giải pháp AI chưa đầy đủ thực sự đã xảy ra, không phải lỗi được dựng thêm.

## Lượt hoàn thiện được người dùng yêu cầu

Yêu cầu nguyên văn:

> hoàn thành các phần còn thiếu cho xong như file đã yêu cầu sao cho phù hợp nhất, chỉ chỉnh ở file chuong1 không sửa hay thêm bất kì gì ở phần khác, chỉ cần hoàn thành trên local, còn vercel thì chỉ cần note ra những điểm cần điều chình của riêng phần tôi, rõ ràng dễ hiểu là được

Các thay đổi đáp ứng yêu cầu:

1. Giữ bản khử cũ dưới tên `_raw` để giữ nguyên comment, giải thích và bằng chứng lịch sử; đưa bản hạng số có thang đo và nghịch đảo có kiểm chứng thành API mặc định. Các suite cũ nhập rõ API raw; bộ `test_numerical_public.py` kiểm tra riêng API mặc định mới, gồm lỗi pivot giả và so sánh NumPy. Không sửa assertion cũ cho một kết quả sai thành pass của API mới.
2. Bổ sung EX01 ma trận 4×4 theo tham số và EX02 hồi quy tuyến tính trên 5 điểm; dùng hàm tự cài, đối chiếu tay/SymPy/NumPy trong test.
3. Bổ sung các ví dụ bài giảng, thí nghiệm số điều kiện, lệnh chạy và bằng chứng thực thi có output/hash.
4. Khôi phục log, đồng bộ đặc tả, oracle, phân tích và ghi chú Vercel trong riêng Chương 1.

Kết quả thực thi hiện hành được dẫn trực tiếp từ [pytest.json](evidence/latest/pytest.json), [results.json](evidence/latest/results.json), [output benchmark](evidence/latest/benchmark_stdout.txt). Các số đo không phải kết quả dự kiến hoặc output giả. Chi tiết trạng thái và số ca nằm trong [SUBMISSION_STATUS.md](SUBMISSION_STATUS.md).

## Trách nhiệm cá nhân

AI hỗ trợ cài đặt, kiểm thử và giải thích. Người phụ trách cần tự đọc, giải thích lại công thức, thuật toán, các ngưỡng số học và hai bài tập khi vấn đáp. Nhật ký này không tự xác nhận cá nhân đã hoàn thành bước hiểu mã hoặc phê duyệt kết quả thay cho người học.
