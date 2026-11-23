# Mẫu 03 – Review code

```text
Đọc AI_RULES.md. Review {{file/module}} theo thứ tự ưu tiên:

1. ĐÚNG ĐẮN TOÁN HỌC: công thức, dấu (min/max, quy ước Lagrange), điều kiện dừng, trường hợp suy biến
   (Hessian suy biến, LP vô nghiệm/không giới nội, hàng ràng buộc phụ thuộc).
2. ĐÚNG ĐẮN SỐ HỌC: dung sai, solve vs inv, tràn số (exp), ép kiểu cvxopt 'd'.
3. TÁI LẬP: seed, phụ thuộc thứ tự, trạng thái toàn cục.
4. TEST: thiếu trường hợp biên nào? Test nào "qua cho có" (assert yếu)?
5. ĐỌC HIỂU: tên biến, docstring, chỗ cần chú thích.

ĐỊNH DẠNG TRẢ LỜI
Bảng: [Mức độ: Lỗi/Rủi ro/Gợi ý] | vị trí (file:dòng) | vấn đề | đề xuất sửa.
KHÔNG tự sửa code; chỉ báo cáo. Nói rõ phần nào bạn không chắc.
```
