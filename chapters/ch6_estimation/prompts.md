# Trạng thái bằng chứng prompt Chương 6

Theo yêu cầu người dùng, **chưa tổng hợp prompt log**. File này chỉ chỉ dẫn
nguồn bằng chứng để tổng hợp sau, không phải bộ hai prompt hoàn chỉnh.

- Nguồn tương tác: hội thoại hiện tại. Yêu cầu thật của người dùng: đọc toàn
  project, thực hiện Chương 6 tại `chapters/ch6_estimation`, tuân thủ yêu cầu
  project, kiểm thử đúng format, tổng hợp prompt log khi được yêu cầu.
- Các quyết định triển khai của trợ lý được ghi ở `spec.md`, giải thích ở
  `analysis.md`; không gán những quyết định đó thành prompt riêng của người dùng.
- Phản hồi AI chưa tốt có thật: test hồi quy ghi hệ số 1.99 thay vì 1.98
  (`evidence/iteration_1_pytest.txt`) và mode Beta(1,.5) bị trả nhầm 0
  (`evidence/beta_boundary_before_fix.txt`). Sửa lỗi và kiểm thử cuối ở
  `test_report.md`, `evidence/final_pytest.txt`.
- Khi người dùng yêu cầu, tổng hợp theo phụ lục 9.1 đề bài và P01–P04 của
  `flow/prompt_templates.md`, ghi rõ prompt thật, kết quả AI, kiểm chứng,
  nguyên nhân, prompt sửa nếu thực sự có, kết quả cuối và bài học.
- Hiện chỉ có một lượt yêu cầu của người dùng trong phạm vi này; không dựng
  thêm lượt để đủ hai prompt. Yêu cầu nộp >=2 prompt và prompt log đầy đủ
  còn chờ bước tổng hợp/tương tác tiếp theo đúng chỉ đạo của người dùng.
