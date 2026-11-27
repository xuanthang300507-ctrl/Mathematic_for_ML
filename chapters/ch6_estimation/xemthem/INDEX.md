# Chương 6 — Hệ Thống Tài Liệu & Hướng Dẫn

## 🎯 MỤC ĐÍCH DÙNG

| Nhu cầu | File | Thời gian | Nội dung |
|--------|------|----------|---------|
| **Muốn tính tay từng bài** | `HuongDan.md` | 1–2h | 15–20 bài cụ thể với bảng tính từng bước |
| **Muốn xem nhanh đáp án** | `INSTRUCTIONS_QUICK_REF.txt` | 5 phút | Tóm tắt dữ liệu & đáp án mỗi bài |
| **Muốn biết cách bắt đầu** | `README_STEP_BY_STEP.txt` | 1 phút | Hướng dẫn 4 bước sử dụng (đang đọc) |
| **Cần lý thuyết toán học** | `spec.md` | 30 phút | Đặc tả chính thức 9 mục |
| **Cần giải thích lý thuyết** | `analysis.md` | 30 phút | Phân tích chi tiết từng khái niệm |
| **Cần kiểm tra code** | `test_report.md` | 20 phút | Kết quả mong đợi, format kiểm tra |
| **Cần dữ liệu E1–E3** | `experiments.py` | 10 phút | Code tạo dữ liệu, chạy được |
| **Cần notebook thực hành** | `thuc_hanh_chuong_6.ipynb` | 1–2h | Ô trống để bạn tự viết code |

---

## 📂 HỆ THỐNG TÀI LIỆU

```
chapters/ch6_estimation/
├── 📋 HỌC VÀ THỰC HÀNH
│   ├── spec.md                    → Đặc tả chính thức (toán học)
│   ├── analysis.md                → Giải thích lý thuyết (tiếng Việt)
│   ├── README.md                  → API & hướng dẫn chạy
│   ├── test_report.md             → Kết quả kiểm tra, Gate 2 lời giải
│   ├── review_2026_11_23.md       → Báo cáo rà soát tích hợp Chương 5
│   │
│   └── 🆕 HƯỚNG DẪN TÍNH TAY (Nhiệm vụ 2)
│       ├── HuongDan.md                      ← CHI TIẾT NHẤT (100KB)
│       ├── INSTRUCTIONS_QUICK_REF.txt       ← NHANH NHẤT
│       └── README_STEP_BY_STEP.txt          ← BƯỚC ĐẦU TIÊN
│
├── 🔬 MÃ NGUỒN & TEST
│   ├── src/
│   │   ├── statistics.py          → Đặc trưng mẫu (5 hàm)
│   │   ├── intervals.py           → Khoảng tin cậy (3 hàm × 3 phía)
│   │   ├── regression.py          → OLS & MAP (6 hàm + adapter)
│   │   ├── estimators.py          → MLE (6 phân phối)
│   │   └── optimization.py        → GD & Ascent (5 hàm)
│   ├── tests/                     → 153 test đạt ✓
│   ├── experiments.py             → E1–E3 dữ liệu (chạy được)
│   ├── verify_results.py          → Oracle kiểm chứng
│   └── thuc_hanh_chuong_6.ipynb   → Notebook ô trống
│
├── 📊 KẾT QUẢ & BẰNG CHỨNG
│   ├── evidence/
│   │   ├── results.json           → Kết quả E1–E3 JSON
│   │   ├── coverage.png, estimation.png, regression.png
│   │   └── environment.json       → Python version đúng
│   └── review_2026_11_23/         → Rà soát chi tiết Chương 5
│
└── 📄 TỔNG HỢP & ĐÁNH GIÁ
    ├── COMPLETION_ASSESSMENT_2026_11_27.md  → Báo cáo toàn diện 4 tiêu chí
    ├── CRITERIA_CHECKLIST.md                → Danh sách kiểm tra
    ├── QUICK_STATUS.txt                     → Tóm tắt nhanh trạng thái
    ├── EXECUTIVE_SUMMARY.txt                → Tóm tắt điều hành
    ├── issues.md                            → Nhật ký 6 lỗi thực tế
    └── prompts.md                           → 6 lần prompt log
```

---

## 🎓 TUYẾN ĐƯỜNG HỌC

### Lần 1: NẮM NHANH (45 phút)

1. **Đọc INSTRUCTIONS_QUICK_REF.txt** (5 phút)
   - Hiểu tóm tắt dữ liệu & đáp án

2. **Tính tay 2–3 bài** từ HuongDan.md (20 phút)
   - 1A: Mẫu thô [1,2,3,4]
   - 2A: Mean Student [7,9,10,11,13]
   - 3A: OLS đường thẳng

3. **Chạy code kiểm tra** (10 phút)
   - Copy từ HuongDan.md
   - So kết quả

4. **Chạy experiments.py** (10 phút)
   ```bash
   cd C:\Mathematic_for_ML
   .venv/Scripts/python.exe -m chapters.ch6_estimation.experiments
   ```

---

### Lần 2: CHI TIẾT (2 giờ)

**Làm tuần tự từng phần:**

| Phần | Bài | Thời gian |
|------|-----|----------|
| **1. Đặc trưng mẫu** | 1A–1D | 20 phút |
| **2. Khoảng tin cậy** | 2A–2C | 25 phút |
| **3. Hồi quy** | 3A–3E | 35 phút |
| **4. MLE** | 4A–4F | 25 phút |
| **5. MAP Beta** | 5A–5D | 15 phút |

---

## 💡 CÁCH TÍNH TÍNH TAY TỪ HUONGDAN.MD

### Format chuẩn của mỗi bài:

```
### X.Y Tiêu đề bài

**Dữ liệu:** 
  x = [a, b, c, ...]

**Tính tay:**

| Bước | Phép tính | Kết quả |
|------|----------|--------|
| 1 | n = ... | ... |
| 2 | mean = ... | ... |
| ... | | |

**Công thức:**
  $ \bar x = ... $

**Đáp án:** ... 

**Kiểm tra code:**
  ```python
  ...
  ```
```

### Cách làm:

1. **Dừng tại "Tính tay:"** → Tính tay trước
2. **So bảng** → Xem bảng từng bước nếu stuck
3. **Kiểm tra công thức** → Hiểu tại sao
4. **Chạy code** → Xác nhận

---

## 🔍 TÌM KIẾM NHANH

**Bài muốn tính → Mở HuongDan.md → Ctrl+F:**

| Muốn tìm | Từ khóa | Phần |
|----------|---------|------|
| Mẫu thô | "1.1 Mẫu" | Đặc trưng mẫu |
| Bảng tần số | "1.2 Bảng" | Đặc trưng mẫu |
| 365 hộ | "1.3 Bảng khoảng" | Đặc trưng mẫu |
| Covariance | "1.4 Ma trận" | Đặc trưng mẫu |
| Mean Student | "2.1 Student" | Khoảng tin cậy |
| Variance χ² | "2.2 Chi-square" | Khoảng tin cậy |
| Proportion Wilson | "2.3 Wilson" | Khoảng tin cậy |
| OLS đường | "3.1 đường" | Hồi quy |
| OLS ma trận | "3.2 Đa biến" | Hồi quy |
| Gradient | "3.3 Gradient" | Hồi quy |
| MAP Gaussian | "3.4 MAP" | Hồi quy |
| MLE Chuẩn | "4.1 Chuẩn" | MLE |
| MLE Categorical | "4.2 Categorical" | MLE |
| Beta MAP | "5.1 Interior" | MAP Beta |

---

## ✅ KHI NÀO DỪNG & CHUYỂN BƯỚC

**Cho mỗi bài:**

✓ Tính tay = bảng bước ✓
✓ Hiểu công thức ✓
✓ Code kiểm tra PASS ✓

→ Chuyển bài tiếp theo

**Nếu kết quả khác:**

1. Kiểm tra lại bảng từng bước
2. Xem lại công thức
3. Dùng SciPy để xác minh phân vị (CI bài)
4. So kết quả code

---

## 🚀 CHẠY EXPERIMENTS.PY & KO

Sau khi tính tay ~10 bài:

```bash
cd C:\Mathematic_for_ML

# Chạy thí nghiệm
.venv/Scripts/python.exe -m chapters.ch6_estimation.experiments
# → Tạo results.json (E1–E3)

# Xem kết quả
cat chapters/ch6_estimation/evidence/results.json | python -m json.tool

# So sánh tính tay với JSON
# → coverage, bias, mean, variance, ci, regression, ...
```

---

## 📚 THAM CHIẾU NHANH

**Công thức thường dùng:** → Xem `spec.md` mục 2–7

**Lỗi thường gặp:** → Xem `analysis.md` phần phản tư

**Code tham khảo:** → Xem `src/` trực tiếp

**Expected output:** → Xem `test_report.md` Mô phỏng độ phủ

---

## 🎯 MỤC TIÊU CUỐI CÙNG

✅ Tính tay được 10–15 bài từ HuongDan.md
✅ Hiểu từng công thức & quy trình
✅ Chạy code kiểm tra PASS
✅ So kết quả với experiments.py
✅ Giải thích được lý do mỗi bước

→ **Sẵn sàng cho vấn đáp Gate 2!**

---

## 📞 CẦN GIÚP?

| Vấn đề | Giải pháp |
|--------|----------|
| Không hiểu bài nào | Mở HuongDan.md, tìm phần đó |
| Kết quả khác | Kiểm tra bảng bước, dùng code kiểm tra |
| Muốn thêm bài | Tạo dữ liệu riêng, áp dụng công thức |
| Code không chạy | Kiểm tra NumPy version, copy đúng |

---

**Cập nhật:** 27/11/2026
**Trạng thái:** ✅ Hoàn thành hướng dẫn tính tay chi tiết
