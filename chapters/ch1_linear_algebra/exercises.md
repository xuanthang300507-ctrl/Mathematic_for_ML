# Hai bài tự đặt của Chương 1

Hai bài được cụ thể hóa bằng AI theo yêu cầu hoàn thiện ngày 03/12/2026, dựa trên hai hướng đề xuất trong lượt rà soát. Dữ liệu tổng hợp, không lấy từ người thật. Đây là sản phẩm có hỗ trợ AI, không được mô tả thành bài sinh viên tự làm không dùng AI. Cả hai có thể chạy bằng `python -m chapters.ch1_linear_algebra.run_chapter`; mã ở [src/exercises.py](src/exercises.py), đối chiếu độc lập ở [tests/test_exercises.py](tests/test_exercises.py).

## Bài cơ bản EX01 Khả nghịch theo tham số

Cho ma trận thực

```text
A(m) = [1  2  0  0]
       [0  1  0  0]
       [0  0  1  1]
       [0  0  1  m]
```

Yêu cầu: tìm định thức và điều kiện khả nghịch; tính hạng khi m=1; tính A(2)⁻¹ bằng Gauss–Jordan và phụ hợp; đối chiếu hai cách tính định thức; giải thích hiện tượng khi m tiến gần 1.

A là ma trận khối chéo với hai khối 2×2. Định thức khối đầu bằng 1, khối sau bằng m−1, do đó det A=m−1. A khả nghịch khi m khác 1. Khi m=1, hai hàng cuối giống nhau nhưng ba hàng đầu độc lập, nên rank A=3. Khi m khác 1, rank A=4.

Khử hàng trên [A(2)|I] cho:

```text
A(2)^(-1) = [1 -2  0  0]
            [0  1  0  0]
            [0  0  2 -1]
            [0  0 -1  1]
```

Với m khác 1, nghịch đảo khối cuối là `1/(m−1) * [[m,−1],[−1,1]]`. Công thức phụ hợp cho cùng kết quả; không dùng chuyển vị liên hợp thay chuyển vị thường trong adj(A).

Kiểm chứng thực thi: m∈{−3,0,1,2,7}, định thức bằng m−1; trường hợp m=1 không tính nghịch đảo; các trường hợp còn lại được so với SymPy hữu tỉ và cả hai tích với I. Khi m gần 1, độ lớn nghịch đảo tăng; với float, thiếu pivot đủ lớn phải được báo là chưa phân giải ở độ chính xác hiện tại, không kết luận mọi số m gần 1 đều làm ma trận suy biến chính xác.

## Bài ứng dụng ML EX02 Hồi quy bằng phương trình chuẩn

Dữ liệu tổng hợp gồm 5 cặp:

```text
x = [0,   1,   2,   3,   4]
y = [1.1, 2.9, 5.2, 6.8, 9.0]
```

Tìm mô hình `y ≈ w0 + w1*x` bằng cách cực tiểu tổng bình phương phần dư. Lập X có 5 hàng và 2 cột [1,x], w có 2 hàng và 1 cột, y có 5 hàng và 1 cột. Dùng chuyển vị, nhân ma trận và Gauss–Jordan tự cài để giải `(XᵀX)w=Xᵀy`, sau đó đối chiếu `np.linalg.lstsq`.

Các tổng tính tay: Σx=10, Σx²=30, Σy=25 và Σxy=69.7. Vì vậy:

```text
X^T X = [ 5 10]       X^T y = [25  ]
        [10 30]               [69.7]
```

Định thức ma trận chuẩn bằng 50, nên hệ có nghiệm duy nhất. Công thức khử hoặc nghịch đảo 2×2 cho `w0=1.06`, `w1=1.97`.

```text
y dự đoán = [1.06, 3.03, 5.00, 6.97, 8.94]
y - y dự đoán = [0.04, -0.13, 0.20, -0.17, 0.06]
SSE = 0.04^2 + (-0.13)^2 + 0.20^2 + (-0.17)^2 + 0.06^2 = 0.091
```

Kiểm tra thêm `Xᵀ(y−Xw)≈0`, đầu vào không thay đổi và hệ số khớp `lstsq` với sai số tuyệt đối 1e−13 trên dữ liệu này. Thử x=[1,1,1,1,1] để tạo hai cột phụ thuộc; chương trình báo thiết kế thiếu hạng, không âm thầm thay bằng giả nghịch đảo.

Hạn chế: phương trình chuẩn làm số điều kiện theo chuẩn 2 bị bình phương khi X có hạng cột đầy đủ; ví dụ này nhằm minh họa phép toán ma trận và Gauss–Jordan. Kết quả trên 5 điểm không chứng minh mô hình có khả năng dự đoán ngoài dữ liệu đã cho.

## Các ví dụ xuất phát từ bài giảng

`lecture_examples()` trong cùng module chạy các bài sau:

- Ma trận `[[1,2,−1],[1,2,1],[2,3,0]]`: det=2 và nghịch đảo `[[-3/2,−3/2,2],[1,1,−1],[−1/2,1/2,0]]`.
- Ma trận 3×5 `[[1,2,3,1,2],[2,4,6,3,4],[0,0,1,1,1]]`: khử cho ba pivot nên hạng 3. Đây là biến thể dữ liệu, không khẳng định trùng toàn bộ ví dụ của giảng viên.
- Ma trận tham số `[[m+1,1,3],[2,m+2,0],[2m,1,3]]`: det=−3(m−1)(m+2), khả nghịch khi m khác −2 và 1. Công thức được kiểm bằng SymPy và bằng hàm định thức tự cài ở nhiều giá trị.
- Giải `(X−A)Aᵀ=B` với A=`[[2,1],[0,1]]`, B=`[[1,2],[3,4]]`: `X=A+B(Aᵀ)⁻¹=[[1.5,3],[−0.5,5]]`. Thứ tự phép nhân được giữ nguyên.
- D=diag(2,−1,3): D⁴=diag(16,1,81), đối chiếu lũy thừa tự cài.

## Câu hỏi để tự giải thích

1. Vì sao m=1 làm EX01 mất đúng một hạng? Hãy chỉ ra quan hệ giữa hai hàng cuối.
2. Vì sao X phải có hạng cột đầy đủ để dùng nghịch đảo của XᵀX trong EX02?
3. Khi nào có thể có dư AA⁻¹−I nhỏ nhưng hệ số vẫn rất nhạy với dữ liệu?
4. Nếu thay x bằng dữ liệu gần hằng, cần phân biệt suy biến chính xác với kém điều kiện như thế nào?

Người phụ trách cần tự trả lời và giải thích lại mã trước khi nộp hoặc vấn đáp; kết quả kiểm thử không tự thay cho bước này.
