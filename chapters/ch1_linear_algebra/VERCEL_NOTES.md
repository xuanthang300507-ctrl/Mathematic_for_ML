# Những điểm cần điều chỉnh trên Vercel cho Chương 1

Ghi chú này chỉ áp dụng trang `/chapters/ch1_linear_algebra/main.html` và API tính toán của Chương 1. Bản hoàn thiện hiện nằm trên máy local; chưa đưa lên Vercel. Không yêu cầu đổi trang tổng quan, tài nguyên chung hoặc chương khác.

## Việc cần làm khi đưa bản sửa lên website

1. Dùng phiên bản mới của các hàm hạng, nghịch đảo và `view_api.py` trong Chương 1. Khi nhập `0.5 0.5` và `24.5 24.5`, trang phải hiện hạng số 1 và không đưa ra nghịch đảo. Đây là phép thử quan trọng nhất.
2. Giữ cả kiểm tra AA⁻¹ và A⁻¹A. Chỉ báo tính được khi các điều kiện kiểm chứng đạt. Nếu ma trận gần suy biến thì nói rõ giới hạn độ chính xác; không dùng định thức float đúng bằng 0 để quyết định mọi trường hợp.
3. Thử lại nút “Nạp mẫu”, nút mẫu suy biến và dữ liệu cần đổi hàng `0 1 / 1 0`. Mẫu `2 1 / 1 2` phải vẫn cho các phân số ±1/3, 2/3.
4. Chỉ chọn các thay đổi thuộc `chapters/ch1_linear_algebra/` khi ghép vào phiên bản triển khai. Người quản lý dự án dùng quy trình triển khai chung hiện có; không cần sửa mã chương khác để dùng bản sửa này.

## Các nội dung nên bổ sung để demo đầy đủ hơn

- Thêm cộng, lũy thừa có ô nhập k, tính hạng ma trận chữ nhật độc lập.
- Thêm chuyển vị liên hợp, Hermitian và cú pháp nhập số phức được giải thích rõ. Ví dụ thử: `[[2,1+2j],[1−2j,3]]`, Hermitian nhưng không đối xứng.
- Cho chọn Gauss–Jordan hoặc phụ hợp để so sánh nghịch đảo; ghi giới hạn cấp 8 cho phụ hợp.
- Đưa hai bài EX01/EX02 lên phần bài tập hoặc liên kết nội dung riêng của Chương 1. Dữ liệu và đáp án nằm trong `exercises.md`.
- Thêm phần xem pivot/đổi hàng để người phụ trách giải thích thuật toán, ưu tiên ma trận nhỏ.
- Hiển thị kết quả benchmark có sẵn. Nếu đo trực tiếp thì tách thời gian tính toán khỏi thời gian gửi/nhận mạng; không lấy độ trễ Vercel làm bằng chứng O(n!) hay O(n³).

Những mục mở rộng giao diện này là cải thiện demo. Các thuật toán và hai bài tập bắt buộc đã chạy trên local qua `run_chapter.py`, không phụ thuộc việc thêm nút web.

## Checklist kiểm tra riêng trang Chương 1

- Tải được từ trang tổng quan và mở được thẻ riêng.
- Nhân mẫu ra `[[58,64],[139,154]]`; lệch kích thước có giải thích.
- Nghịch đảo mẫu đúng; ma trận suy biến nguyên và thập phân không bị báo thành công.
- Định thức `[[0,2],[3,1]]` bằng −6 theo hai cách; ma trận chữ nhật bị từ chối.
- Nhận dạng ma trận 0, đơn vị, tam giác và hàng 0 ở trên đúng định nghĩa.
- Trường nhập chặn hàng lệch, dữ liệu rỗng, NaN, Infinity, chia 0 và kích thước vượt giới hạn.
- Khi sửa dữ liệu, xóa kết quả cũ; mẫu hợp lệ vẫn tính được sau một lần nhập lỗi.

Kiểm thử web trước đây được lưu trong hồ sơ rà soát ngày 03/12. Sau khi người quản lý triển khai cần chạy lại checklist này trên URL công khai; các kết quả localhost không tự chứng minh bản đang chạy trên Vercel đã cập nhật.
