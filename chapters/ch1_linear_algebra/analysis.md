# Phân tích Chương 1

## Thuật toán và hai bài tập

Chương 1 tự cài phép toán ma trận, sáu dạng nhận biết, hai phương pháp định thức, hạng và hai phương pháp nghịch đảo. Bài EX01 dùng ma trận khối 4×4 có det=m−1: hạng giảm từ 4 xuống 3 tại m=1; nghịch đảo tại m=2 khớp tính tay và SymPy. Bài EX02 lập phương trình chuẩn trên 5 điểm tổng hợp, dùng chuyển vị, nhân và Gauss–Jordan của chương: hệ số chặn 1.06, hệ số góc 1.97, SSE=0.091, khớp lstsq. X hạng cột đầy đủ là điều kiện để nghịch đảo XᵀX tồn tại.

## Chi phí và số đo

Laplace có truy hồi T(n)=nT(n−1)+O(n³), tăng theo O(n!); khử có O(n³) phép vô hướng. Đợt đo 03/12/2026 dùng cùng một ma trận float64 mỗi cấp 2–7, một warm-up và 5 lần đo/hàm/cấp; 60 mẫu đo, 12 preflight và 12 warm-up đều hoàn tất. Ở n=7, trung vị Laplace 6.6460 ms, khử 0.2002 ms, tỷ số khoảng 33.20. Đây là số đo một họ ma trận và một máy, không chứng minh tốc độ phổ quát. Cấp 2 chưa đủ độ phân giải theo ngưỡng giao thức nên không dùng tỷ số để kết luận.

## Pivot và sai số số học

Chọn phần tử có độ lớn lớn nhất trong phần cột còn lại giúp hệ số khử không vượt 1 về độ lớn trong số học chính xác, hạn chế khuếch đại sai số. Pivot bằng 0 có thể cần đổi hàng; nếu không có pivot phù hợp thì dừng trước chia. Partial pivoting không khắc phục mọi ma trận kém điều kiện. Hạng số dùng eps nhân kích thước sau chuẩn hóa; không đồng nhất với hạng đại số. Ma trận [[0.5,0.5],[24.5,24.5]] có hạng 1 nhưng quy trình float cũ từng sinh pivot giả và dư nghịch đảo 1.28125.

## Sửa lỗi và kiểm chứng

API mặc định hiện chặn pivot giả, kiểm tra hai tích nghịch đảo và còn kiểm tra dư hữu tỉ trên chính các số máy đã lưu, tránh phép nhân lớn triệt tiêu thành dư 0 giả. Quy trình cũ, comment và test quá trình được giữ rõ dưới tên raw để làm bằng chứng; bộ test API mặc định được tách riêng, không xóa ca chỉ ra lỗi. Lần chạy cuối có 2281 test chương đạt và 11 test tích hợp Chương 6 đạt. Oracle gồm tính tay, SymPy, NumPy, bất biến đầu vào, đổi hàng, thực/phức và nhiều thang đo; test đạt vẫn không chứng minh đúng trên mọi số máy.

## Hạn chế và phản tư

Laplace/phụ hợp bị giới hạn cấp 8; số nguyên/Fraction có chi phí phụ thuộc độ dài bit. Phương trình chuẩn làm vấn đề điều kiện nặng hơn, nên ví dụ hồi quy mang mục đích học thuật. Thí nghiệm delta tiến về 0 được lưu trong results.json để thấy quyết định số học và dư thay đổi. Lượt sửa AI đầu chỉ chặn thông báo UI, chưa sửa lõi; bài học là phải kiểm trực tiếp hàm công khai và kiểm chứng độc lập. Nhật ký thật đã khôi phục nhưng thiếu định danh mô hình chính xác, không được bịa bổ sung. Người phụ trách cần tự giải thích lại công thức, mã và giới hạn trước khi vấn đáp; tài liệu này không tự chứng nhận bước hiểu mã.
