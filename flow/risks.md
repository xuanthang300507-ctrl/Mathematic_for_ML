# Rủi ro đặc thù khi Vibe Coding toán/ML

| Rủi ro | Hậu quả có thể xảy ra | Cách phòng ngừa cụ thể |
|---|---|---|
| Sai công thức đạo hàm hoặc biến đổi đại số | Gradient/Hessian sai nhưng mã vẫn chạy và có thể hội tụ tới kết quả vô nghĩa. | Viết công thức và giả thiết vào `spec.md` trước khi code; kiểm tra trên ví dụ tính tay; đối chiếu đạo hàm với SymPy hoặc sai phân hữu hạn độc lập; kiểm tra bất biến/toán học liên quan. |
| Nhầm chiều ma trận, quy ước hàng/cột hoặc broadcasting | Kết quả sai hình dạng hoặc phép toán NumPy âm thầm phát broadcast ngoài ý muốn. | Ghi shape cho từng đại lượng trong spec/docstring; kiểm tra shape đầu vào; dùng ví dụ ma trận chữ nhật không đối xứng; assert shape của trung gian và đầu ra. |
| Mất ổn định số học, chia cho số nhỏ hoặc cancellation | Sai số bị khuếch đại, tràn/underflow hoặc kết quả khác xa công thức chính xác. | Ưu tiên công thức số ổn định; phân tích mẫu số và điều kiện bài toán; dùng tolerance có lý do; test số rất lớn/nhỏ và ma trận suy biến/gần suy biến; kiểm tra residual thay vì so sánh tuyệt đối đơn lẻ. |
| AI bịa API hoặc dùng hàm thư viện bị cấm | Mã không chạy hoặc vi phạm yêu cầu phải tự cài thuật toán. | Xác minh API bằng tài liệu chính thức hoặc môi trường Python; kiểm tra `RULES.md` và spec theo từng chương; tách implementation khỏi oracle; tìm kiếm các lời gọi bị cấm trong implementation. |
| Test do AI sinh chỉ kiểm tra shape hoặc điều hiển nhiên | Lỗi công thức lọt qua dù tất cả test “đạt”. | Có ví dụ tính tay với kết quả cụ thể, trường hợp biên, bất biến toán học và oracle độc lập; không dùng chính hàm đang test để tạo expected value; xem xét cả giá trị số, không chỉ shape. |
| Nhầm ký hiệu/quy ước, ví dụ `P(B -> S)` hoặc gradient hàng/cột | Dùng đúng phép tính nhưng diễn giải sai chiều chuyển tọa độ hoặc hướng vector. | Định nghĩa ký hiệu ngay trong spec; nêu rõ phương trình và thứ tự nhân ma trận; kiểm tra bằng một vector tọa độ cụ thể; ghi rõ gradient là vector hàng hay cột và shape tương ứng. |
| Rò rỉ dữ liệu khi ước lượng/chuẩn hóa | Thông tin validation/test ảnh hưởng vào tham số preprocessing, làm metric đánh giá lạc quan. | Chia train/validation/test trước khi fit scaler hoặc estimator; chỉ ước lượng mean/variance trên train; áp dụng tham số train cho các tập còn lại; dùng pipeline và test rằng dữ liệu holdout không tham gia bước fit. |
| Xử lý sai đầu vào rỗng, sai shape hoặc bậc tự do | Chia cho 0, lỗi khó hiểu hoặc kết quả có vẻ hợp lệ nhưng không có nghĩa. | Ghi rõ miền đầu vào và chính sách cho mẫu rỗng/đơn phần tử; kiểm tra shape và tham số trước tính toán; test cả ngoại lệ mong đợi và thông báo/hành vi theo chuẩn dự án. |
| Sửa input tại chỗ hoặc kết quả phụ thuộc ngẫu nhiên | Gây lỗi dây chuyền cho caller và làm test khó tái lập. | Không mutate input trừ khi spec yêu cầu; test so sánh input trước/sau; cố định seed cho thí nghiệm ngẫu nhiên và ghi lại seed. |

## Quy tắc xử lý chung

Khi có nghi ngờ, dừng việc mở rộng mã và quay lại spec/oracle. Lưu đầu vào tối thiểu cùng kết quả thực tế, kết quả kỳ vọng và traceback; sau sửa phải chạy lại test lỗi, test hồi quy và phép đối chiếu độc lập. Không xóa hoặc nới lỏng test chỉ để làm pipeline xanh.