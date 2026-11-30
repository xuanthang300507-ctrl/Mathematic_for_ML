════════════════════════════════════════════════════════════════════════════════
 BẠN ĐANG XEM: HƯỚNG DẪN TÍNH TAY — BƯỚC ĐẦU TIÊN
════════════════════════════════════════════════════════════════════════════════

Hai file chính:

1️⃣  HuongDan.md (CHI TIẾT — 100KB)
    → Toàn bộ 5 phần: đặc trưng mẫu, CI, hồi quy, MLE, MAP
    → Mỗi bài: bảng tính từng bước, công thức, code kiểm tra
    → 15–20 ví dụ cụ thể

2️⃣  INSTRUCTIONS_QUICK_REF.txt (NHANH — Bạn đang đọc)
    → Tóm tắt các dữ liệu & đáp án
    → Quick lookup để tìm nhanh

════════════════════════════════════════════════════════════════════════════════
 CÁCH SỬ DỤNG
════════════════════════════════════════════════════════════════════════════════

BƯỚC 1 — ĐỌC SƠ LƯỢC (1 phút)
  Mở INSTRUCTIONS_QUICK_REF.txt này
  → Xem dữ liệu & đáp án nhanh
  → Chọn bài muốn tính tay

BƯỚC 2 — TÍNH TAY CHI TIẾT (10–30 phút)
  Mở HuongDan.md
  → Tìm phần bài đó (Ctrl+F tìm tên hàm)
  → Đọc:
    - Dữ liệu
    - Bảng tính từng bước
    - Công thức & giải thích
    - Đáp án

BƯỚC 3 — KIỂM CHỨNG CODE (5 phút)
  Copy code Python từ HuongDan.md
  → Chạy trong notebook hoặc script
  → Xác nhận tính tay = code output

BƯỚC 4 — SO EXPERIMENTS (5 phút)
  Chạy:
    .venv/Scripts/python.exe -m chapters.ch6_estimation.experiments
  → So results.json với tính tay của bạn

════════════════════════════════════════════════════════════════════════════════
 TÓNGDỮ LIỆU NGẮN GỌN
════════════════════════════════════════════════════════════════════════════════

🔢 PHẦN 1: ĐẶC TRƯNG MẪU (C6-S)

Bài 1A — Mẫu thô:
  x = [1, 2, 3, 4]
  → Cần tính: mean, var(ddof=0), var(ddof=1), std
  → Đáp án: mean=2.5, var0=1.25, var1≈1.667, std0≈1.118

Bài 1B — Bảng tần số:
  Giá trị [1, 3, 5], Số đếm [2, 3, 1]
  → Cần tính: mean, variance, std (theo số đếm)
  → Đáp án: mean≈2.667, var≈2.267, std≈1.506

Bài 1C — Bảng khoảng (365 hộ):
  Cạnh [0,5,10,15,20,25], Số [25,80,140,90,30]
  → Cần tính: mean, var, std dùng trung điểm
  → Đáp án: mean≈12.774, var≈26.615, std≈5.159

Bài 1D — Covariance ma trận:
  X = [[1,2], [3,4], [5,8]]
  → Cần tính: mean(2,), cov(2,2)
  → Đáp án: mean=[3, 4.667], cov≈[[4, 10/3], [10/3, 9.333]]

════════════════════════════════════════════════════════════════════════════════
 🔢 PHẦN 2: KHOẢNG TIN CẬY (C6-C)

Bài 2A — Mean Student (3 phía):
  x = [7, 9, 10, 11, 13], γ=0.95
  → Cần tính: 2-sided, lower, upper
  → Đáp án: 2-sided≈[7.224,12.776], lower≈[7.868,∞), upper≈(-∞,12.132]

Bài 2B — Variance χ² (3 phía):
  Từ x trên
  → Cần tính: 2-sided, lower, upper
  → Đáp án: 2-sided≈[1.795,41.322], lower≈[2.108,∞), upper≈(0,28.126]

Bài 2C — Proportion Wilson:
  m=40, n=100, γ=0.95
  → Cần tính: 2-sided, lower, upper
  → Đáp án: 2-sided≈[0.3094,0.4980], lower≈[...,∞), upper≈(-∞,...]

════════════════════════════════════════════════════════════════════════════════
 🔢 PHẦN 3: HỒI QUY TUYẾN TÍNH (C6-O)

Bài 3A — OLS đường thẳng:
  x = [-2,-1,0,1,2], y = [-2.8,-1.1,1.2,2.9,5.1]
  → Cần tính: a, b hay [intercept, slope]
  → Đáp án: w = [1.06, 1.98]

Bài 3B — OLS ma trận:
  X = thêm cột 1 vào x
  → Cần tính: Xᵀ X, Xᵀ y, (Xᵀ X)⁻¹, ŵ
  → Đáp án: w = [1.06, 1.98] (tương tự)

Bài 3C — Gradient OLS tại w=[1.06,1.98]:
  → Cần tính: 2Xᵀ(Xw-y)/n
  → Đáp án: gradient ≈ [0, 0] (tại optimum)

Bài 3D — MAP Gaussian (σ²=1, τ²=2):
  → Cần tính: (Xᵀ X + σ²/τ² I)⁻¹ Xᵀ y
  → Đáp án: w_MAP ≈ [0.964, 1.886]

Bài 3E — Dự đoán & MSE test:
  x_test = [-1.5, 0.5, 2.5], y_test = [-2, 2, 6]
  → Cần tính: X_test·w_OLS, X_test·w_MAP, MSE mỗi cái
  → Đáp án: MSE_OLS≈0.00357, MSE_MAP≈0.0436

════════════════════════════════════════════════════════════════════════════════
 🔢 PHẦN 4: MLE CÁC PHÂN PHỐI (C6-M)

Bài 4A — MLE Chuẩn 1D:
  x = [1, 2, 3, 4, 5]
  → Cần tính: μ̂, σ̂² (ddof=0)
  → Đáp án: μ̂=3, σ̂²=2

Bài 4B — MLE Categorical:
  labels = [0,0,1,1,1,2], K=3
  → Cần tính: p̂ = [p̂₀, p̂₁, p̂₂]
  → Đáp án: [2/6, 3/6, 1/6]

Bài 4C — MLE Nhị thức:
  x = [2,4,3,5,2], T=5
  → Cần tính: p̂ = Σx/(n·T)
  → Đáp án: p̂ = 0.64

Bài 4D — MLE Poisson:
  x = [0,1,2,2,3]
  → Cần tính: λ̂ = mean(x)
  → Đáp án: λ̂ = 1.6

Bài 4E — MLE Mũ:
  x = [1, 2, 2, 3, 2]
  → Cần tính: λ̂ = n/Σx
  → Đáp án: λ̂ = 0.5

Bài 4F — Gradient chuẩn:
  x = [2, 3, 4], params = [2.5, 0] (μ=2.5, η=0)
  → Cần tính: ∇_μ ℓ, ∇_η ℓ
  → Đáp án: gradient ≈ [0.5, -0.0417]

════════════════════════════════════════════════════════════════════════════════
 🔢 PHẦN 5: MAP BETA–BERNOULLI (C6-B)

Bài 5A — Mode interior:
  m=3, n=5, α=β=2
  → A=5, B=4
  → Cần tính: θ̂ = (A-1)/(A+B-2)
  → Đáp án: θ̂ = 4/7 ≈ 0.5714

Bài 5B — Biên dưới:
  m=0, n=5, α=0.5, β=2
  → A=0.5, B=7
  → Cần tính: Mode
  → Đáp án: θ̂ = 0

Bài 5C — Biên trên:
  m=5, n=5, α=2, β=0.5
  → A=7, B=0.5
  → Cần tính: Mode
  → Đáp án: θ̂ = 1

Bài 5D — Hai mode (uniform):
  m=0, n=0, α=β=1
  → A=1, B=1
  → Cần tính: Mode
  → Đáp án: (0, 1) [hai đầu đoạn]

════════════════════════════════════════════════════════════════════════════════
 HOW TO READ HUONGDAN.MD
════════════════════════════════════════════════════════════════════════════════

Mỗi bài được chia làm phần:

📌 Dữ liệu:
   Liệt kê cụ thể array, số, ký hiệu

📋 Bảng Tính Từng Bước:
   | Bước | Phép tính | Kết quả |
   |------|----------|--------|
   Giúp bạn theo dõi

🧮 Công Thức:
   LaTeX hoặc text cụ thể

✅ Đáp Án:
   Số cuối cùng & ký hiệu

🐍 Kiểm Tra Code:
   Python + assert, copy được ngay

════════════════════════════════════════════════════════════════════════════════
 MẸO NHANH
════════════════════════════════════════════════════════════════════════════════

▸ Tìm bài: Ctrl+F "1.1" hoặc "MLE Chuẩn"
▸ Tính tay trước khi xem đáp án
▸ Dùng numpy/scipy chỉ để kiểm chứng, không tính
▸ Nếu kết quả khác: xem lại bảng từng bước
▸ Chạy experiments.py để so kết quả lớn

════════════════════════════════════════════════════════════════════════════════
 TÀI LIỆU THAM KHẢO
════════════════════════════════════════════════════════════════════════════════

HuongDan.md                     ← Chi tiết 100% (ĐỌC TIẾP)
INSTRUCTIONS_QUICK_REF.txt      ← Nhanh gọn (BẠN ĐANG ĐỌC)
spec.md                         ← Công thức chính thức
analysis.md                     ← Lý thuyết
experiments.py                  ← Code + data
test_report.md                  ← Kết quả expected

════════════════════════════════════════════════════════════════════════════════
 🎯 BƯỚC TIẾP THEO
════════════════════════════════════════════════════════════════════════════════

→ Mở HuongDan.md
→ Chọn phần 1 bài 1A (Mẫu thô [1,2,3,4])
→ Đọc dữ liệu
→ Tính tay từng bước
→ So code kiểm tra
→ Chuyển bài tiếp theo

Cứ 20 phút mỗi bài. Tổng ~1–2 giờ cho 10 bài ví dụ.

════════════════════════════════════════════════════════════════════════════════
Mỗi bài được thiết kế độc lập để bạn có thể bỏ qua nếu đã biết.
Good luck! 🚀
════════════════════════════════════════════════════════════════════════════════
