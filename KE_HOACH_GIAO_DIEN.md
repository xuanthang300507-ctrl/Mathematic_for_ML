# Kế hoạch nâng cấp giao diện học tập

Bắt đầu ngày 02/12/2026. Theo dõi tiến độ trong bảng này khi các phần đã có kết quả kiểm tra.

| Thứ tự | Công việc | Kết quả cần kiểm tra | Tiến độ |
| --- | --- | --- | --- |
| 1 | Chương 6. Thiết kế theo câu hỏi về dữ liệu, giả định và cách đọc kết quả. | Người dùng có thể nạp ví dụ, chỉnh dữ liệu, xem điều kiện áp dụng và nhận thông báo phù hợp khi nhập sai. Giữ các phép tính và thử nghiệm hiện có. | Đã triển khai 20 câu hỏi theo phương pháp. Đạt 153 test Chương 6, 25 ca JavaScript và 11 ca HTTP độc lập. |
| 2 | Chương 1, 2 và 3. Áp dụng cấu trúc câu hỏi và bài thực hành tương tự. | Nhập được ma trận, vector hoặc tham số ví dụ. Kết quả gọi mã Python của từng chương và được đối chiếu với phép tính tham chiếu. | Đã triển khai lần lượt 4, 6 và 4 bài. Đã đối chiếu ví dụ với NumPy hoặc tính tay và kiểm tra cả đầu vào sai. |
| 3 | Chương 5. Dùng ví dụ Con thuyền – Đảo để giải thích vì sao bài toán lồi và khi nào điều kiện được thỏa. | Phân biệt tính lồi của hàm mục tiêu, miền khả thi và khả năng tìm nghiệm. | Ví dụ khớp điểm $(4,3)$. Thử đa giác lõm và nhận thông báo điều kiện không thỏa. |
| 4 | Gộp Chương 1, 2, 3, 5, 6 vào một giao diện dùng chung. | Một lệnh chạy máy chủ, điều hướng giữa các chương, các phép tính và dữ liệu mẫu hoạt động cùng địa chỉ. Kiểm tra bố cục máy tính và màn hình hẹp. | Đạt 9 test HTTP tích hợp và kiểm tra JavaScript cho 5 tuyến điều hướng. Đã viết CSS cho màn hình hẹp. Kiểm tra trực quan bị gián đoạn do công cụ trình duyệt mất kết nối và cửa sổ Edge đang thu nhỏ. |
| 5 | Viết lại README gốc và nghiệm thu. | Có hướng dẫn cài đặt, chạy, thử từng chương và kiểm chứng. Ghi rõ phạm vi thực hiện và kết quả test quan sát được. | Đã cập nhật README. Toàn kho đạt 2.388 test, với 2 cảnh báo số học từ các ca biên hiện có. |

## Cấu trúc mỗi bài thực hành

1. Đặt một câu hỏi cụ thể, ví dụ “Ma trận có khả nghịch không?” hoặc “Dữ liệu có đủ để lập khoảng tin cậy này không?”.
2. Nêu điều kiện cần kiểm tra được từ dữ liệu và giả định cần đến từ mô hình hoặc cách lấy mẫu.
3. Cho người dùng nạp dữ liệu mẫu, thay đổi đầu vào và chạy phép tính.
4. Hiển thị câu trả lời và con số cần để đối chiếu. Dùng dữ liệu biên để kiểm tra thông báo sai hoặc trường hợp phép tính không xác định.

Với Con thuyền – Đảo, hàm bình phương khoảng cách có Hessian bằng $I$ khi dùng hệ số $1/2$. Miền ${x\mid Gx\le h}$ là giao các nửa mặt phẳng. Bài toán có điểm cập bờ duy nhất nếu miền này khác rỗng. Các chương khác vận dụng cùng cấu trúc câu hỏi theo điều kiện của phép toán tương ứng.

## Tích hợp và nghiệm thu

Giao diện chung sẽ phục vụ năm chương trên cùng máy chủ cục bộ. Giữ notebook thực hành và các đầu vào đang được dùng. Các phép tính có kết quả tham chiếu được kiểm chứng bằng bộ test Python và yêu cầu HTTP. Kiểm tra thao tác nhập, đổi chương và bố cục bằng trình duyệt khi môi trường hỗ trợ.
