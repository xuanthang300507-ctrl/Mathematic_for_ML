# Báo cáo kết quả thực nghiệm – Chương 5: Các bài toán tối ưu

*Tạo tự động bởi `scripts/run_all.py` lúc `2026-11-30 08:06:56`.*

## 1. Kiểm tra tính lồi (7 hàm & Tiêu chuẩn Sylvester)
| Hàm | Công thức | Lý thuyết | Định nghĩa (200 mẫu) | Hessian (100 mẫu) | Khớp |
|---|---|---|---|---|---|
| `tong_binh_phuong` | `x1^2 + x2^2` | Lồi | `khong_phat_hien_vi_pham` | `loi_chat_tren_tap_mau` | Đạt |
| `tich_hai_bien` | `x1 * x2` | Không lồi | `khong_loi` | `khong_loi` | Đạt |
| `ham_mu_exp` | `exp(x)` | Lồi | `khong_phat_hien_vi_pham` | `loi_chat_tren_tap_mau` | Đạt |
| `luy_thua_bac_bon` | `x^4` | Lồi | `khong_phat_hien_vi_pham` | `loi_chat_tren_tap_mau` | Đạt |
| `binh_phuong_tong_hai_bien` | `(x1 + x2)^2` | Lồi | `khong_phat_hien_vi_pham` | `loi_tren_tap_mau` | Đạt |
| `tri_tuyet_doi` | `|x|` | Lồi | `khong_phat_hien_vi_pham` | `khong_ap_dung_khong_c2` | Đạt |
| `ham_sin` | `sin(x)` | Không lồi | `khong_loi` | `khong_loi` | Đạt |

- Phản ví dụ Sylvester `[[0, 0], [0, -1]]`: `la_pd=False`, `la_psd=False`, phản ví dụ `I=[2]` (`det=-1`).

## 2. Quy hoạch tuyến tính & Bài toán thực tế

- **Nhà xuất bản (dạng tổng quát):** `x* = [800, 0, 0, 600]`, chi phí = **64000**, khả thi = `True`, khớp nghiệm tay = `True`.
- **Nhà xuất bản ở dạng chuẩn** $Az=b, z\ge 0$ với ma trận $A$ cỡ `4×6` và mục tiêu tối ưu **64000**. Phần dư $\|Az-b\|_\infty$ là `0.00e+00`, vi phạm cận dưới lớn nhất là `0.00e+00`, khả thi sau khôi phục là `True`.
- **Vận tải mở vs Cân bằng:** Mở = **64000** (thêm `diem_thu_gia` = 400), Cân bằng = **64000**.
- **Cắt thanh (`L=10, l=[4,3,2], d=[11,13,7]`):** $Z_{LP}^* = 97/10$, $Z_{MILP}^* = 10$, Integrality Gap = `3.0928%`, quan hệ cận = `True`.
- **Cắt thanh (LP nới lỏng) ở dạng chuẩn** $Az=b, z\ge 0$ với ma trận $A$ cỡ `3×11` và mục tiêu tối ưu **97/10**. Phần dư $\|Az-b\|_\infty$ là `8.88e-16`, vi phạm cận dưới lớn nhất là `0.00e+00`, khả thi sau khôi phục là `True`.
- Hai mô hình, nghiệm chuẩn và nghiệm khôi phục được lưu trong [results.json](results.json) ở mục `standard_lp`.

## 3. Thuật toán lặp không ràng buộc (GD, Momentum, Newton trên $\kappa = 25$)
| Phương pháp | Số vòng lặp | Hội tụ | $f^*$ cuối | $\|\nabla f\|_2$ cuối |
|---|---|---|---|---|
| `gd_fixed` | 315 | True | `4.622e-13` | `9.615e-07` |
| `heavy_ball` | 95 | True | `1.298e-13` | `7.127e-07` |
| `nesterov` | 80 | True | `3.526e-13` | `8.397e-07` |
| `newton_damped` | 1 | True | `0.000e+00` | `0.000e+00` |

![Đường đồng mức và quỹ đạo GD, Momentum, Newton](figures/descent_contours.png)

## 4. Nhân tử Lagrange (SymPy vs Newton-KKT)
- Bài mẫu $\min x^2 + y^2$ s.t. $x+y=1$: Giải tích `{'x': '1/2', 'y': '1/2'}` (`lam={'lam': '-1'}`), Newton-KKT (1 bước): `x=[1/2, 1/2]`, sai khác $\|x_{num} - x_{sym}\|_2 = 0.00e+00$, $\|\lambda_{num} - \lambda_{sym}\|_2 = 0.00e+00$.

## 5. Quy hoạch toàn phương, Con thuyền – Đảo, PGD & Frank–Wolfe

- **Con thuyền – Đảo** ($a=[6,4]$, đảo tứ giác giả định): cập bờ `x* = [4, 3]`, khoảng cách = `2.23607`, `in_polytope = True`.
- Bộ giải QP thực tế là `cvxopt`. Nghiệm khớp điểm chiếu giải tích $(4,3)$ và khoảng cách $\sqrt{5}$ trong dung sai `1e-6`.
- **Tam giác $(0,0)-(2,0)-(0,2)$ ($\min \frac{1}{2}\|x\|^2 - [3,2]^T x$):**
  - `solve_qp`: `x* = [3/2, 1/2]`, khả thi = `True`.
  - `projected_gradient_descent` (21 bước): `x* = [1.5, 0.5]`, `in_polytope = True`.
  - `frank_wolfe` (2 bước): `x* = [3/2, 1/2]`, `in_polytope = True`.

## 6. Quy hoạch hình học (đổi biến log)
- Hình hộp thể tích $V = 8$: kích thước `x* = [2, 2, 2]`, diện tích $S^* = 24$, khả thi = `True`.

## 7. Giới hạn & Phần chưa kiểm chứng
- Toạ độ mẫu của bài Con thuyền – Đảo là giả định minh hoạ do đề gốc chưa cố định số liệu.
