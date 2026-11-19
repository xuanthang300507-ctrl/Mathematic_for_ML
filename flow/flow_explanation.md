# A1 — Thiết kế quy trình Vibe Coding có kiểm soát

## 1. Mục tiêu

Xây dựng quy trình sử dụng AI để hỗ trợ lập trình các phương pháp toán cho Machine Learning bằng Python, trong đó sinh viên chịu trách nhiệm về đặc tả, hiểu thuật toán và kiểm chứng kết quả.

Quy trình được áp dụng thống nhất cho các bài tập thuộc sáu chương của học phần.

## 2. Nguyên tắc thiết kế

- Không sinh mã trước khi đặc tả bài toán và xác định oracle.
- Không chấp nhận mã chỉ vì chương trình chạy thành công.
- Mọi kết quả phải được kiểm chứng độc lập.
- Mọi lỗi phát hiện phải được phân tích, sửa chữa và kiểm thử lại.
- Sinh viên phải giải thích được mã và công thức toán học tương ứng.
- Ghi nhận trung thực các bước thực hiện để phục vụ Prompt Log và báo cáo phản tư.

## 3. Quy trình

Quy trình gồm chín bước:

1. Đặc tả bài toán.
2. Xác lập oracle kiểm chứng.
3. Thiết kế prompt có ngữ cảnh.
4. Sinh mã theo từng bước nhỏ.
5. Đọc, hiểu và giải thích mã.
6. Kiểm chứng độc lập.
7. Gỡ lỗi và lặp.
8. Tái cấu trúc và tài liệu hóa.
9. Phản tư.

## 4. Giải thích thứ tự

Đặc tả được thực hiện đầu tiên để xác định chính xác yêu cầu toán học và giới hạn của bài toán.

Oracle được thiết lập trước khi sinh mã nhằm hạn chế việc kiểm thử phụ thuộc vào chính lời giải do AI tạo ra.

Prompt và mã nguồn được xây dựng theo các đơn vị nhỏ để giảm độ phức tạp của việc kiểm tra.

Bước đọc hiểu mã giúp sinh viên phát hiện các sai sót về công thức, thuật toán và điều kiện biên.

Sau đó, mã được kiểm chứng bằng test tự động và các nguồn đối chiếu độc lập. Nếu phát hiện lỗi, nhóm thực hiện vòng gỡ lỗi và kiểm chứng lại.

Khi mã đạt yêu cầu, nhóm hoàn thiện tài liệu và tiến hành phản tư nhằm cải tiến quy trình.

## 5. Các cổng chất lượng

### Gate 1 — Specification Gate

Chỉ cho phép sinh mã khi đặc tả và oracle đã được xác định rõ.

### Gate 2 — Understanding Gate

Chỉ cho phép tiếp tục khi sinh viên giải thích được thuật toán và công thức được cài đặt.

### Gate 3 — Verification Gate

Chỉ chấp nhận kết quả khi các kiểm thử bắt buộc và phép đối chiếu độc lập đạt yêu cầu.

Sau khi tái cấu trúc mã, phải thực hiện kiểm thử hồi quy trước khi hoàn tất.

## 6. Xử lý lỗi

Nếu phát hiện lỗi, nhóm ghi lại đầu vào gây lỗi, kết quả thực tế, kết quả mong đợi và nguyên nhân.

Nhóm sửa đặc tả, prompt hoặc mã tùy theo nguyên nhân, sau đó chạy lại các kiểm thử có liên quan.

## 7. Kết luận

Quy trình Vibe Coding này giúp sử dụng AI có kiểm soát, tăng khả năng tái lập kết quả và đảm bảo sinh viên giữ vai trò chủ động trong việc hiểu và kiểm chứng phương pháp toán học.


## 8. Quy trình flow của 1 bài toán 
```mermaid
flowchart TD
    A["1. Đặc tả bài toán"]
    B["2. Xác lập Oracle"]
    G1{"Gate 1: Spec và Oracle hợp lệ?"}
    C["3. Thiết kế Prompt"]
    D["4. Sinh mã theo bước nhỏ"]
    E["5. Đọc - hiểu - giải thích"]
    G2{"Gate 2: Hiểu mã và công thức?"}
    F["6. Kiểm chứng độc lập"]
    G3{"Gate 3: Test đạt?"}
    H["7. Gỡ lỗi và lặp"]
    I["8. Tái cấu trúc và tài liệu"]
    J["9. Phản tư"]
    K(["Hoàn thành"])

    A --> B --> G1
    G1 -->|Không| A
    G1 -->|Có| C
    C --> D --> E --> G2
    G2 -->|Không| C
    G2 -->|Có| F
    F --> G3
    G3 -->|Không| H
    H --> C
    H -.->|Sai đặc tả hoặc oracle| A
    G3 -->|Có| I
    I --> F
    G3 -->|Test lại sau tái cấu trúc đạt| J
    J --> K
```