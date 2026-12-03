# Chương 1 Ma trận và định thức

Phần bàn giao local gồm các thuật toán tự cài, hai bài tự đặt có lời giải, ví dụ từ bài giảng, kiểm thử độc lập, benchmark và hồ sơ prompt. Mọi bổ sung của lượt hoàn thiện nằm trong thư mục này. Không có thao tác triển khai Vercel.

## Chạy và kiểm tra

Từ thư mục gốc dự án, dùng Python 3.10 trở lên:

```powershell
python -m pip install -r chapters/ch1_linear_algebra/requirements.txt
python -m chapters.ch1_linear_algebra.run_chapter --all
```

Lệnh thứ hai chạy ví dụ, hai bài tập, kiểm thử toàn chương, thí nghiệm số điều kiện và benchmark định thức. Đầu ra chỉ nằm trong `chapters/ch1_linear_algebra/evidence/latest/` và `chapters/ch1_linear_algebra/benchmarks/results/`. Benchmark chạy riêng hai suite định thức để có chứng cứ tiên quyết đúng giao thức; đây không phải hai bộ dữ liệu kết quả tự khai.

Chạy nhanh khi không cần đo thời gian hoặc chạy pytest:

```powershell
python -m chapters.ch1_linear_algebra.run_chapter
```

Chỉ chạy test:

```powershell
python -m pytest chapters/ch1_linear_algebra/tests -q -p no:cacheprovider
```

`results.json` chứa dữ liệu đầu vào và kết quả của mọi ví dụ. `pytest.txt`, `pytest.xml`, `pytest.json` lưu output thật, số ca và hash mã/test. Kết quả đã thực thi nằm trong [evidence/latest](evidence/latest/results.json); xem [trạng thái đối chiếu](SUBMISSION_STATUS.md) để biết phạm vi đạt.

## Đọc tài liệu theo thứ tự

1. [Đặc tả hiện hành](spec.md): đầu vào, đầu ra, miền số và chính sách sai số.
2. [Hai bài tự đặt và lời giải](exercises.md).
3. [Oracle và ánh xạ kiểm thử](oracle_test_cases.md).
4. [Phân tích chương](analysis.md) và bản một trang `analysis.pdf`.
5. [Nhật ký prompt hiện tại](PROMPT_LOG.md), [hai trường hợp tiêu biểu](prompt_examples.md), [log gốc khôi phục](evidence/history/prompt_log_original.md).
6. [Ghi chú Vercel của riêng Chương 1](VERCEL_NOTES.md).

## Các API và cách hiểu kết quả

- `matrix_transpose`, `matrix_conjugate_transpose`, `matrix_add`, `matrix_multiply`, `matrix_power` tự cài các phép toán; không dùng `@`, `dot` hoặc solver làm thuật toán thay thế. `matrix_power` nhận số mũ nguyên không âm.
- Sáu hàm `is_*` kiểm tra đúng các giá trị đang lưu; không tự coi một sai khác nhỏ là bằng nhau.
- `determinant_laplace` giới hạn cấp 8; `determinant_elimination` không có giới hạn cấp cố định. Cả hai cho số nguyên chính xác với đầu vào nguyên; float/complex có sai số làm tròn.
- `matrix_rank` mặc định: số nguyên dùng Fraction để tính hạng đại số; float/complex dùng khử có thang đo và ngưỡng tương đối để tính hạng số.
- `inverse_gauss_jordan` mặc định: số nguyên cho ma trận Fraction; float/complex được chọn pivot theo độ lớn, kiểm tra ngưỡng tương đối và hai tích nghịch đảo.
- `inverse_adjugate` mặc định vẫn tính phần phụ đại số, chuyển vị thường và chia định thức; float/complex được chuẩn hóa thang đo và kiểm tra kết quả. Giới hạn cấp 8.
- `matrix_rank_raw`, `inverse_gauss_jordan_raw`, `inverse_adjugate_raw` giữ nguyên quy trình cũ và các chú thích ban đầu để nghiên cứu sai số. Không dùng chúng làm đáp án mặc định cho dữ liệu float chưa kiểm chứng. Ba suite lịch sử kiểm tra rõ các API raw; `test_numerical_public.py` kiểm tra riêng API mặc định mới. Không xóa các ca từng chỉ ra lỗi pivot giả.
- `matrix_inverse_gauss_jordan` là API khác đang được Chương 6 dùng. Bản hoàn thiện không thay đổi API này hoặc mã Chương 6.

## Giới hạn bàn giao

Hạng số và việc từ chối nghịch đảo gần ngưỡng không chứng minh suy biến đại số. Phương trình chuẩn trong ví dụ hồi quy có thể làm số điều kiện tăng mạnh; `lstsq` chỉ dùng để đối chiếu. Trình duyệt hiện vẫn có 4 nhóm thao tác; các hàm còn lại chạy đầy đủ bằng lệnh local, và phần mở rộng giao diện được ghi riêng trong ghi chú Vercel.

Log gốc khai báo Codex nhưng không lưu định danh mô hình chính xác. Hồ sơ giữ nguyên giới hạn này. Không có tài liệu nào tự xác nhận người học đã hiểu mã hoặc đã qua vấn đáp.
