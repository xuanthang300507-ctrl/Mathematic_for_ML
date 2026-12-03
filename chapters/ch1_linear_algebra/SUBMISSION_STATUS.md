# Đối chiếu yêu cầu Chương 1 khi bàn giao local

Ngày 03/12/2026. Bản này thay trạng thái của ghi chú rà soát trước sửa; không thay thế yêu cầu cả nhóm ở Phần A/C. Phạm vi hoàn thiện chỉ gồm Chương 1.

## Các sản phẩm đã có và đã chạy

- Năm phép toán tự cài: src/matrix_*.py và năm suite tương ứng. Không dùng phép nhân/solver thư viện thay thuật toán.
- Sáu hàm nhận dạng và sáu suite, phân biệt đối xứng/Hermitian, bậc thang/bậc thang rút gọn.
- Hai cách định thức và benchmark có số liệu thật: [20261203T234031698011+0700_f17096bb/report.md](benchmarks/results/20261203T234031698011+0700_f17096bb/report.md). Có 60 mẫu đo, dữ liệu gốc, môi trường và hash.
- Hạng qua khử; Gauss–Jordan có pivot; phụ hợp. API mặc định mới được kiểm riêng trong test_numerical_public.py; bản raw chỉ phục vụ lịch sử và phân tích sai số.
- Hai bài tự đặt hoàn chỉnh: [exercises.md](exercises.md), src/exercises.py, tests/test_exercises.py. EX01 có tham số 4×4; EX02 dùng dữ liệu ML cụ thể và đối chiếu lstsq.
- Các đề xuất phát từ bài giảng: nghịch đảo 3×3, hạng 3×5, tham số 3×3, phương trình ma trận và lũy thừa đường chéo; đã có hàm chạy và đáp án độc lập.
- Đặc tả hiện hành: [spec.md](spec.md). Oracle và các ID cũ được giữ, kèm chính sách hiện tại: [oracle_test_cases.md](oracle_test_cases.md).
- Nhật ký thật: [PROMPT_LOG.md](PROMPT_LOG.md), log gốc và attachment đã khôi phục trong evidence/history. Hai prompt tiêu biểu có trường hợp AI chưa tốt: [prompt_examples.md](prompt_examples.md).
- Phân tích một trang: [analysis.pdf](analysis.pdf), nguồn [analysis.md](analysis.md), gồm độ phức tạp, pivot, suy biến/gần suy biến và phản tư.
- Hướng dẫn cài/chạy một lệnh: [README.md](README.md), requirements riêng của chương và run_chapter.py.
- Ghi chú riêng cho người quản lý website: [VERCEL_NOTES.md](VERCEL_NOTES.md). Không có triển khai Vercel.

## Bằng chứng thực thi cuối

- 2281 test Chương 1 đạt, output và hash ở [pytest.json](evidence/latest/pytest.json); một warning underflow thuộc suite lịch sử, không phải fail.
- 387 test định thức được chạy riêng làm tiên quyết benchmark. Không cộng con số này vào 2281 để thổi số lượng test khác nhau.
- 11 test kiểm tra Chương 6 dùng lại API Chương 1 đạt; chỉ đọc/chạy mã chương đó, không sửa source hoặc test của chương đó. Output lưu tại [ch6_integration_check.txt](evidence/latest/ch6_integration_check.txt).
- Tuyến Flask dùng chung đã được thử với ma trận suy biến và hợp lệ mà không sửa app.py hoặc web_app.py: [local_route_smoke.json](evidence/latest/local_route_smoke.json).
- Kết quả bài tập, các phép toán minh họa và thí nghiệm điều kiện: [results.json](evidence/latest/results.json).

## Những điều không thể tự xác nhận thay cá nhân

1. Log gốc không ghi định danh mô hình AI chính xác. Đã khai báo Codex desktop và tình trạng thiếu nguồn; không đoán phiên bản. Nếu người phụ trách có chứng cứ từ phiên cũ thì bổ sung đúng chứng cứ đó.
2. Người phụ trách tự đọc và giải thích mã, viết nhận xét bằng lời của mình, chuẩn bị câu hỏi trong exercises.md. Test hay tài liệu do AI hỗ trợ không chứng minh đã qua Understanding Gate.
3. Tỷ lệ đóng góp, báo cáo chung, sản phẩm Phần A/C và việc nộp bài thuộc cả nhóm; không tự điền số liệu cá nhân hoặc sửa tệp chung.
4. Bản code hoàn thiện nằm local trên nhánh codex/chuong1-fix. Không khẳng định URL Vercel đang chạy đúng phiên bản này.
