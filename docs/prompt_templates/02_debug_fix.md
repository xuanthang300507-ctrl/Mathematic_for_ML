# Mẫu 02 – Sửa lỗi / test đỏ

```text
Đọc AI_RULES.md trước.

TRIỆU CHỨNG
{{mô tả: test nào đỏ / kết quả sai ở đâu}}

DỮ LIỆU TÁI HIỆN
Lệnh chạy: {{python ...}}
Log/traceback (dán nguyên văn):
{{...}}

KỲ VỌNG
{{kết quả đúng + nguồn: nghiệm tay / công thức / bài giảng}}

YÊU CẦU
1. Tìm NGUYÊN NHÂN GỐC (giả thuyết → cách kiểm chứng → kết luận) trước khi sửa.
2. Sửa tối thiểu; KHÔNG sửa test hay nới sai số để test qua trừ khi chứng minh test sai.
3. Thêm test hồi quy để lỗi này không quay lại.
4. Chạy lại toàn bộ test và dán kết quả thật.

BÁO CÁO: nguyên nhân, cách sửa, test hồi quy, rủi ro còn lại.
```
