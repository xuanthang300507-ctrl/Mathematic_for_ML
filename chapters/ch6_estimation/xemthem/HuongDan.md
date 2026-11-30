# Hướng dẫn Tính Tay Chi Tiết Các Bài Tập Chương 6

**Mục đích:** Cung cấp dữ liệu cụ thể và bước-bước tính toán để bạn có thể tính tay từng bài và đối chiếu độc lập với code.

**Dữ liệu trích từ:**
- `experiments.py` → E1–E3: coverage, hồi quy, bảng thu nhập
- `thuc_hanh_chuong_6.ipynb` → Ô kiểm tra mẫu

---

## 1. ĐẶC TRƯNG MẪU DỮ LIỆU THỎ, BẢNG TẦN SỐ, BẢNG KHOẢNG & COVARIANCE

### 1.1 Mẫu dữ liệu thô (C6-S, bài cơ bản)

**Dữ liệu:** $x = [1, 2, 3, 4]$

**Tính tay:**

| Bước | Phép tính | Kết quả |
|------|----------|--------|
| 1 | Cỡ mẫu: $n = 4$ | $n = 4$ |
| 2 | Trung bình: $\bar x = \frac{1+2+3+4}{4} = \frac{10}{4}$ | $\bar x = 2.5$ |
| 3 | Độ lệch: $x_i - \bar x$ cho $i=1,2,3,4$ | $[-1.5, -0.5, 0.5, 1.5]$ |
| 4 | Bình phương độ lệch: $(x_i - \bar x)^2$ | $[2.25, 0.25, 0.25, 2.25]$ |
| 5 | Tổng: $\sum(x_i - \bar x)^2 = 2.25+0.25+0.25+2.25$ | $= 5$ |
| 6 | **Phương sai ddof=0:** $S^2_0 = \frac{5}{4}$ | $= 1.25$ |
| 7 | **Phương sai ddof=1:** $S'^2 = \frac{5}{3}$ | $≈ 1.6667$ |
| 8 | **Độ lệch chuẩn ddof=0:** $\sqrt{1.25}$ | $≈ 1.118$ |
| 9 | **Độ lệch chuẩn ddof=1:** $\sqrt{1.6667}$ | $≈ 1.291$ |

**Kiểm tra code:**
```python
x = np.array([1., 2., 3., 4.])
result = sample_summary(x, ddof=0)
assert result['n'] == 4
assert np.isclose(result['mean'], 2.5)
assert np.isclose(result['variance'], 1.25)
assert np.isclose(result['std'], np.sqrt(1.25))
# ddof=1
result1 = sample_summary(x, ddof=1)
assert np.isclose(result1['variance'], 5/3)
```

---

### 1.2 Bảng tần số (C6-S, dạng bảng)

**Dữ liệu:** $x = [1, 1, 3, 3, 3, 5]$

**Tính tay:**

| Giá trị | Số đếm | Tần suất |
|--------|--------|---------|
| 1 | 2 | $2/6 = 1/3$ |
| 3 | 3 | $3/6 = 1/2$ |
| 5 | 1 | $1/6$ |

**Kiểm tra:** $\sum f_j = 1/3 + 1/2 + 1/6 = 2/6 + 3/6 + 1/6 = 1$ ✓

**Từ bảng tần số, tính đặc trưng:**

| Bước | Phép tính | Kết quả |
|------|----------|--------|
| 1 | Cỡ mẫu: $n = \sum c_j = 2+3+1$ | $n = 6$ |
| 2 | Trung bình: $\bar x = \frac{1·2 + 3·3 + 5·1}{6} = \frac{2+9+5}{6}$ | $\bar x = \frac{16}{6} = \frac{8}{3} ≈ 2.667$ |
| 3 | Độ lệch: $v_j - \bar x$ cho từng $j$ | $[1-\frac{8}{3}, 3-\frac{8}{3}, 5-\frac{8}{3}] = [-\frac{5}{3}, \frac{1}{3}, \frac{7}{3}]$ |
| 4 | Bình phương: $(v_j - \bar x)^2$ | $[\frac{25}{9}, \frac{1}{9}, \frac{49}{9}]$ |
| 5 | Tổng có trọng số: $\sum c_j (v_j-\bar x)^2 = 2·\frac{25}{9} + 3·\frac{1}{9} + 1·\frac{49}{9}$ | $= \frac{50+3+49}{9} = \frac{102}{9}$ |
| 6 | **Phương sai ddof=1:** $S'^2 = \frac{102/9}{6-1} = \frac{102}{45}$ | $= \frac{34}{15} ≈ 2.267$ |

**Kiểm tra code:**
```python
values = np.array([1., 3., 5.])
counts = np.array([2, 3, 1])
result = frequency_summary(values, counts, ddof=1)
assert result['n'] == 6
assert np.isclose(result['mean'], 8/3)
assert np.isclose(result['variance'], 34/15)
```

---

### 1.3 Bảng khoảng — 365 hộ (C6-S, bài tự đặt)

**Dữ liệu từ experiments.py (bài E3):**

| Khoảng (triệu/tháng) | Số hộ | Trung điểm | Trung điểm × Số hộ |
|-------------------|-------|-----------|-------------------|
| [0, 5) | 25 | 2.5 | 62.5 |
| [5, 10) | 80 | 7.5 | 600 |
| [10, 15) | 140 | 12.5 | 1750 |
| [15, 20) | 90 | 17.5 | 1575 |
| [20, 25) | 30 | 22.5 | 675 |
| **Tổng** | **365** | | **4662.5** |

**Tính tay:**

| Bước | Phép tính | Kết quả |
|------|----------|--------|
| 1 | Cỡ mẫu: $n$ | $n = 365$ |
| 2 | Trung bình: $\bar x = \frac{\sum c_j v_j}{n} = \frac{4662.5}{365}$ | $\bar x ≈ 12.774$ triệu/tháng |
| 3 | $(v_j - \bar x)^2$ cho từng khoảng | $[(2.5-12.774)^2, ..., (22.5-12.774)^2]$ |
| | | $≈ [104.63, 27.52, 0.05, 22.52, 94.53]$ |
| 4 | Trọng số: $c_j(v_j-\bar x)^2$ | $[2616, 2202, 7, 2027, 2836]$ |
| 5 | Tổng: $\sum c_j(v_j-\bar x)^2$ | $≈ 9688.5$ |
| 6 | **Phương sai ddof=1:** $s'^2 = \frac{9688.5}{364}$ | $≈ 26.615$ (triệu/tháng)² |
| 7 | **Độ lệch chuẩn:** $\sqrt{26.615}$ | $≈ 5.159$ triệu/tháng |

**Kiểm tra code:**
```python
edges = np.array([0, 5, 10, 15, 20, 25])
counts = np.array([25, 80, 140, 90, 30])
result = grouped_summary(edges, counts, ddof=1)
print(f"Mean: {result['mean']:.6f}")  # ≈ 12.774
print(f"Variance: {result['variance']:.6f}")  # ≈ 26.615
print(f"Std: {result['std']:.6f}")  # ≈ 5.159
```

---

### 1.4 Ma trận hiệp phương sai (C6-S, vector mẫu)

**Dữ liệu:** 3 quan sát, 2 biến
$$X = \begin{bmatrix} 1 & 2 \\ 3 & 4 \\ 5 & 8 \end{bmatrix}$$

**Tính tay:**

| Bước | Phép tính | Kết quả |
|------|----------|--------|
| 1 | Trung bình cột 1: $\bar x_1 = \frac{1+3+5}{3}$ | $= 3$ |
| 2 | Trung bình cột 2: $\bar x_2 = \frac{2+4+8}{3}$ | $= 4.667$ |
| 3 | Trung bình: $\bar{\mathbf x} = [3, 4.667]$ | |
| 4 | Mẫu có tâm: $X - \bar{\mathbf x}$ | $\begin{bmatrix} -2 & -2.667 \\ 0 & -0.667 \\ 2 & 3.333 \end{bmatrix}$ |
| 5 | $(X - \bar{\mathbf x})^T(X - \bar{\mathbf x})$ (ma trận Gram tâm) | $\begin{bmatrix} 8 & 20/3 \\ 20/3 & 20 \end{bmatrix}$ |
| 6 | **Covariance ddof=1:** $\Sigma_1 = \frac{1}{3-1} · \text{Gram}$ | $\begin{bmatrix} 4 & 10/3 \\ 10/3 & 10 \end{bmatrix}$ |

**Chi tiết bước 5:**
- $(1,1)$: $(-2)^2 + 0^2 + 2^2 = 8$
- $(1,2)$: $(-2)(-2.667) + 0(-0.667) + 2(3.333) = 5.334 + 0 + 6.666 ≈ 12 = 36/3 = 20/3$
- $(2,2)$: $(-2.667)^2 + (-0.667)^2 + (3.333)^2 ≈ 7.111 + 0.444 + 11.108 ≈ 18.667 = 56/3$

**Covariance $(1,1) = 4/1 = 4$; $(1,2) = (20/3)/2 = 10/3$; $(2,2) = (56/3)/2 = 28/3 ≈ 9.333$**

**Kiểm tra code:**
```python
X = np.array([[1., 2.], [3., 4.], [5., 8.]])
mean, cov = vector_summary(X, ddof=1)
np.testing.assert_allclose(mean, [3, 14/3])  # [3, 4.667]
expected_cov = np.cov(X, rowvar=False, ddof=1)
np.testing.assert_allclose(cov, expected_cov)
```

---

## 2. KHOẢNG TIN CẬY

### 2.1 Khoảng tin cậy trung bình — Student (không biết σ)

**Dữ liệu:** $x = [7, 9, 10, 11, 13]$, mức tin cậy $\gamma = 0.95$

**Bước 1: Tính đặc trưng mẫu**

| Phép tính | Kết quả |
|----------|--------|
| $n = 5$ | |
| $\bar x = \frac{7+9+10+11+13}{5} = \frac{50}{5}$ | $= 10$ |
| $\sum(x_i - 10)^2 = 9+1+0+1+9$ | $= 20$ |
| $s'^2 = \frac{20}{4} = 5$ | |
| $s' = \sqrt{5}$ | $≈ 2.236$ |

**Bước 2: Tìm phân vị Student**

- Bậc tự do: $\nu = n - 1 = 4$
- Mức ý nghĩa: $\alpha = 1 - 0.95 = 0.05$
- Phân vị hai phía: $t_{4, 0.975}$ ← tính từ 0.975 = $(1+0.95)/2 = 0.975$
- **Giá trị từ bảng (hoặc SciPy):** $t_{4,0.975} ≈ 2.776$

**Bước 3: Tính khoảng**

$$r = t_{4,0.975} \cdot \frac{s'}{\sqrt{n}} = 2.776 \cdot \frac{2.236}{\sqrt{5}} = 2.776 \cdot \frac{2.236}{2.236} = 2.776 \cdot 1 = 2.776$$

Chính xác hơn:
$$r = 2.776 \cdot \frac{\sqrt{5}}{\sqrt{5}} = 2.776 · 1 ≈ 2.776$$

**Khoảng hai phía:**
$$[\bar x - r, \bar x + r] = [10 - 2.776, 10 + 2.776] = [7.224, 12.776]$$

**Khoảng một phía (cận dưới):**
- Phân vị: $t_{4,0.95} ≈ 2.132$
- Cận dưới: $[10 - 2.132 · 1, +\infty) = [7.868, +\infty)$

**Khoảng một phía (cận trên):**
- Phân vị: $t_{4,0.95} ≈ 2.132$
- Cận trên: $[-\infty, 10 + 2.132 · 1) = (-\infty, 12.132]$

**Kiểm tra code:**
```python
x = np.array([7., 9., 10., 11., 13.])
lo_2, hi_2 = mean_interval(x, side='two-sided')
print(f"2-sided: [{lo_2:.3f}, {hi_2:.3f}]")  # ≈ [7.224, 12.776]

lo_1, hi_1 = mean_interval(x, side='lower')
assert np.isinf(hi_1) and hi_1 > 0
print(f"Lower: [{lo_1:.3f}, inf)")

lo_1, hi_1 = mean_interval(x, side='upper')
assert np.isinf(lo_1) and lo_1 < 0
print(f"Upper: (-inf, {hi_1:.3f}]")
```

---

### 2.2 Khoảng tin cậy phương sai — Chi-square

**Dữ liệu:** Mẫu trên, $\gamma = 0.95$

**Bước 1: Thống kê**

- $\nu = n - 1 = 4$
- $s'^2 = 5$ (từ trên)
- $Q = (n-1)s'^2 = 4 \cdot 5 = 20$

**Bước 2: Tìm phân vị chi-square**

Với $\alpha = 0.05$, hai phía:
- $q = (1 + 0.95)/2 = 0.975$
- $\chi^2_{4,0.975} ≈ 11.143$
- $\chi^2_{4,0.025} ≈ 0.484$ ← lưu ý: $(1-0.975) = 0.025$

**Bước 3: Tính khoảng**

Công thức đảo:
$$\text{Khoảng} = \left[\frac{Q}{\chi^2_{\nu,1-\alpha/2}}, \frac{Q}{\chi^2_{\nu,\alpha/2}}\right]$$

$$= \left[\frac{20}{11.143}, \frac{20}{0.484}\right] = [1.795, 41.322]$$

**Khoảng một phía:**
- Cận dưới (γ=0.95): $[\frac{20}{\chi^2_{4,0.95}}, +\infty)$ với $\chi^2_{4,0.95} ≈ 9.488$
  - $[20/9.488, +\infty) = [2.108, +\infty)$
- Cận trên (γ=0.95): $(0, \frac{20}{\chi^2_{4,0.05}}]$ với $\chi^2_{4,0.05} ≈ 0.711$
  - $(0, 20/0.711] = (0, 28.126]$

**Kiểm tra code:**
```python
x = np.array([7., 9., 10., 11., 13.])
lo_2, hi_2 = variance_interval(x, side='two-sided')
print(f"2-sided: [{lo_2:.3f}, {hi_2:.3f}]")  # ≈ [1.795, 41.322]

lo_1, hi_1 = variance_interval(x, side='lower')
assert np.isinf(hi_1) and hi_1 > 0
print(f"Lower: [{lo_1:.3f}, inf)")

lo_1, hi_1 = variance_interval(x, side='upper')
assert lo_1 == 0
print(f"Upper: (0, {hi_1:.3f}]")
```

---

### 2.3 Khoảng tin cậy tỷ lệ — Wilson

**Dữ liệu:** 40 thành công trong 100 thử, $\gamma = 0.95$

**Bước 1: Tính toán**

- $\hat p = m/n = 40/100 = 0.4$
- $z = z_{q}$ với $q = (1+0.95)/2 = 0.975$
- **SciPy:** `stats.norm.ppf(0.975) ≈ 1.96`

**Bước 2: Công thức Wilson**

$$c = \frac{\hat p + z^2/(2n)}{1 + z^2/n} = \frac{0.4 + 1.96^2/(2 \cdot 100)}{1 + 1.96^2/100}$$

Tính:
- $z^2 = 3.8416$
- $z^2/(2n) = 3.8416/200 = 0.01921$
- $z^2/n = 3.8416/100 = 0.03842$
- $c = \frac{0.4 + 0.01921}{1 + 0.03842} = \frac{0.41921}{1.03842} ≈ 0.40366$

$$r = \frac{z}{1 + z^2/n} \sqrt{\frac{\hat p(1-\hat p)}{n} + \frac{z^2}{4n^2}}$$

Tính:
- $\hat p(1-\hat p) = 0.4 \cdot 0.6 = 0.24$
- $\frac{\hat p(1-\hat p)}{n} = 0.24/100 = 0.0024$
- $\frac{z^2}{4n^2} = 3.8416/(4 \cdot 10000) ≈ 0.00009604$
- Căn: $\sqrt{0.0024 + 0.00009604} ≈ \sqrt{0.00249604} ≈ 0.04996$
- $r = \frac{1.96}{1.03842} \cdot 0.04996 ≈ 1.887 \cdot 0.04996 ≈ 0.0943$

**Bước 3: Khoảng**

$$[c - r, c + r] = [0.40366 - 0.0943, 0.40366 + 0.0943] = [0.3094, 0.4980]$$

Clamp về $[0, 1]$: $[\max(0, 0.3094), \min(1, 0.4980)] = [0.3094, 0.4980]$

**Khoảng một phía (lower):**
- Phân vị: $z_q = z_{0.95} ≈ 1.645$
- Tính tương tự với z mới

**Kiểm tra code:**
```python
lo_2, hi_2 = proportion_interval(40, 100, side='two-sided')
print(f"2-sided: [{lo_2:.4f}, {hi_2:.4f}]")  # ≈ [0.3094, 0.4980]

# Kiểm tra công thức score: (phat - p)² = z²*p*(1-p)/n
z_975 = stats.norm.ppf(0.975)
for endpoint in (lo_2, hi_2):
    lhs = (0.4 - endpoint)**2
    rhs = z_975**2 * endpoint * (1 - endpoint) / 100
    assert np.isclose(lhs, rhs, rtol=1e-5), f"{lhs} vs {rhs}"
```

---

## 3. HỒI QUY TUYẾN TÍNH OLS/MLE & GAUSSIAN MAP

### 3.1 OLS đường thẳng

**Dữ liệu từ experiments.py (E2):**

$$x = [-2, -1, 0, 1, 2], \quad y = [-2.8, -1.1, 1.2, 2.9, 5.1]$$

**Bước 1: Tính toán cơ bản**

| Phép tính | Kết quả |
|----------|--------|
| $n = 5$ | |
| $\bar x = \frac{-2-1+0+1+2}{5} = \frac{0}{5}$ | $= 0$ |
| $\bar y = \frac{-2.8-1.1+1.2+2.9+5.1}{5} = \frac{5.3}{5}$ | $= 1.06$ |

**Bước 2: Tính tử số và mẫu số của độ dốc**

| $i$ | $x_i$ | $y_i$ | $x_i - \bar x$ | $y_i - \bar y$ | $(x_i - \bar x)(y_i - \bar y)$ | $(x_i - \bar x)^2$ |
|-----|-------|-------|----------------|----------------|--------------------------------|--------------------|
| 1 | -2 | -2.8 | -2 | -3.86 | 7.72 | 4 |
| 2 | -1 | -1.1 | -1 | -2.16 | 2.16 | 1 |
| 3 | 0 | 1.2 | 0 | 0.14 | 0 | 0 |
| 4 | 1 | 2.9 | 1 | 1.84 | 1.84 | 1 |
| 5 | 2 | 5.1 | 2 | 4.04 | 8.08 | 4 |
| **Tổng** | | | | | **19.8** | **10** |

**Bước 3: Tính hệ số**

$$b = \frac{\sum(x_i - \bar x)(y_i - \bar y)}{\sum(x_i - \bar x)^2} = \frac{19.8}{10} = 1.98$$

$$a = \bar y - b \bar x = 1.06 - 1.98 \cdot 0 = 1.06$$

**Đáp án:** $w = [a, b] = [1.06, 1.98]$

**Kiểm tra code:**
```python
x = np.array([-2., -1., 0., 1., 2.])
y = np.array([-2.8, -1.1, 1.2, 2.9, 5.1])
w = ols_line(x, y)
assert np.allclose(w, [1.06, 1.98])
print(f"OLS: a={w[0]:.2f}, b={w[1]:.2f}")
```

---

### 3.2 OLS đa biến (ma trận)

**Dữ liệu từ experiments.py (E2):**

$$X = \begin{bmatrix} 1 & -2 \\ 1 & -1 \\ 1 & 0 \\ 1 & 1 \\ 1 & 2 \end{bmatrix}, \quad y = \begin{bmatrix} -2.8 \\ -1.1 \\ 1.2 \\ 2.9 \\ 5.1 \end{bmatrix}$$

**Bước 1: Tính $X^T X$**

$$X^T = \begin{bmatrix} 1 & 1 & 1 & 1 & 1 \\ -2 & -1 & 0 & 1 & 2 \end{bmatrix}$$

$$X^T X = \begin{bmatrix} 1 & 1 & 1 & 1 & 1 \\ -2 & -1 & 0 & 1 & 2 \end{bmatrix} \begin{bmatrix} 1 & -2 \\ 1 & -1 \\ 1 & 0 \\ 1 & 1 \\ 1 & 2 \end{bmatrix}$$

- $(1,1): 1+1+1+1+1 = 5$
- $(1,2): 1(-2)+1(-1)+1(0)+1(1)+1(2) = -2-1+0+1+2 = 0$
- $(2,1): -2(1)+(-1)(1)+0(1)+1(1)+2(1) = 0$
- $(2,2): (-2)^2+(-1)^2+0^2+1^2+2^2 = 4+1+0+1+4 = 10$

$$X^T X = \begin{bmatrix} 5 & 0 \\ 0 & 10 \end{bmatrix}$$

**Bước 2: Tính $X^T y$**

$$X^T y = \begin{bmatrix} 1 & 1 & 1 & 1 & 1 \\ -2 & -1 & 0 & 1 & 2 \end{bmatrix} \begin{bmatrix} -2.8 \\ -1.1 \\ 1.2 \\ 2.9 \\ 5.1 \end{bmatrix}$$

- $(1): 1(-2.8)+1(-1.1)+1(1.2)+1(2.9)+1(5.1) = -2.8-1.1+1.2+2.9+5.1 = 5.3$
- $(2): -2(-2.8)+(-1)(-1.1)+0(1.2)+1(2.9)+2(5.1) = 5.6+1.1+0+2.9+10.2 = 19.8$

$$X^T y = \begin{bmatrix} 5.3 \\ 19.8 \end{bmatrix}$$

**Bước 3: Nghịch đảo ma trận $X^T X$**

$X^T X$ là ma trận đường chéo:
$$(X^T X)^{-1} = \begin{bmatrix} 1/5 & 0 \\ 0 & 1/10 \end{bmatrix} = \begin{bmatrix} 0.2 & 0 \\ 0 & 0.1 \end{bmatrix}$$

**Bước 4: Tính nghiệm**

$$\hat w = (X^T X)^{-1} X^T y = \begin{bmatrix} 0.2 & 0 \\ 0 & 0.1 \end{bmatrix} \begin{bmatrix} 5.3 \\ 19.8 \end{bmatrix} = \begin{bmatrix} 0.2 \cdot 5.3 \\ 0.1 \cdot 19.8 \end{bmatrix} = \begin{bmatrix} 1.06 \\ 1.98 \end{bmatrix}$$

**Đáp án:** $w = [1.06, 1.98]$ (intercept=1.06, slope=1.98)

**Kiểm tra code:**
```python
x = np.array([-2., -1., 0., 1., 2.])
y = np.array([-2.8, -1.1, 1.2, 2.9, 5.1])
X = polynomial_design(x, 1)  # Thêm cột 1
w = ols_normal(X, y)
assert np.allclose(w, [1.06, 1.98])
print(f"OLS matrix: w={w}")
```

---

### 3.3 Gradient OLS

**Dữ liệu:** X, y, w = [1.06, 1.98] (từ trên)

**Công thức:** $\nabla \text{MSE}(w) = \frac{2X^T(Xw - y)}{n}$

**Bước 1: Tính $Xw$**

$$Xw = \begin{bmatrix} 1 & -2 \\ 1 & -1 \\ 1 & 0 \\ 1 & 1 \\ 1 & 2 \end{bmatrix} \begin{bmatrix} 1.06 \\ 1.98 \end{bmatrix} = \begin{bmatrix} 1.06 - 3.96 \\ 1.06 - 1.98 \\ 1.06 + 0 \\ 1.06 + 1.98 \\ 1.06 + 3.96 \end{bmatrix}$$

$$= \begin{bmatrix} -2.90 \\ -0.92 \\ 1.06 \\ 3.04 \\ 5.02 \end{bmatrix}$$

**Bước 2: Tính residual $r = Xw - y$**

$$r = \begin{bmatrix} -2.90 - (-2.8) \\ -0.92 - (-1.1) \\ 1.06 - 1.2 \\ 3.04 - 2.9 \\ 5.02 - 5.1 \end{bmatrix} = \begin{bmatrix} -0.10 \\ 0.18 \\ -0.14 \\ 0.14 \\ -0.08 \end{bmatrix}$$

**Bước 3: Tính $X^T r$**

$$X^T r = \begin{bmatrix} 1 & 1 & 1 & 1 & 1 \\ -2 & -1 & 0 & 1 & 2 \end{bmatrix} \begin{bmatrix} -0.10 \\ 0.18 \\ -0.14 \\ 0.14 \\ -0.08 \end{bmatrix}$$

- $(1): -0.10 + 0.18 - 0.14 + 0.14 - 0.08 = 0$
- $(2): -2(-0.10) + (-1)(0.18) + 0(-0.14) + 1(0.14) + 2(-0.08) = 0.20 - 0.18 + 0 + 0.14 - 0.16 = 0$

$$X^T r = \begin{bmatrix} 0 \\ 0 \end{bmatrix}$$

**Bước 4: Gradient**

$$\nabla \text{MSE} = \frac{2 X^T r}{n} = \frac{2}{5} \begin{bmatrix} 0 \\ 0 \end{bmatrix} = \begin{bmatrix} 0 \\ 0 \end{bmatrix}$$

**Giải thích:** Gradient bằng 0 vì w là nghiệm OLS tối ưu.

**Kiểm tra code (tại điểm không tối ưu, e.g., w = [0, 0]):**

```python
X = polynomial_design(np.array([-2., -1., 0., 1., 2.]), 1)
y = np.array([-2.8, -1.1, 1.2, 2.9, 5.1])
w_zero = np.array([0., 0.])
grad = ols_gradient(X, y, w_zero)
# Chúng ta có thể kiểm tra bằng sai phân trung tâm
eps = 1e-5
grad_fd_0 = (ols_objective(X, y, [eps, 0]) - ols_objective(X, y, [-eps, 0])) / (2*eps)
grad_fd_1 = (ols_objective(X, y, [0, eps]) - ols_objective(X, y, [0, -eps])) / (2*eps)
assert np.allclose(grad, [grad_fd_0, grad_fd_1], rtol=1e-6)
```

---

### 3.4 Hồi quy Gaussian MAP

**Dữ liệu từ experiments.py (E2):**

$X, y$ từ trên; $\sigma^2 = 1$, $\tau^2 = 2$

**Mục tiêu:** Tìm $w$ tối ưu hóa 
$$f(w) = \frac{1}{2n}[||Xw - y||^2 / \sigma^2 + ||w||^2 / \tau^2]$$

**Công thức MAP (closed-form):**

$$w_{\rm MAP} = (X^T X + \frac{\sigma^2}{\tau^2} I)^{-1} X^T y$$

**Bước 1: Tính $\sigma^2/\tau^2 · I$**

$$\frac{\sigma^2}{\tau^2} I = \frac{1}{2} I = \begin{bmatrix} 0.5 & 0 \\ 0 & 0.5 \end{bmatrix}$$

**Bước 2: Tính ma trận nghịch đảo**

$$X^T X + \frac{\sigma^2}{\tau^2} I = \begin{bmatrix} 5 & 0 \\ 0 & 10 \end{bmatrix} + \begin{bmatrix} 0.5 & 0 \\ 0 & 0.5 \end{bmatrix} = \begin{bmatrix} 5.5 & 0 \\ 0 & 10.5 \end{bmatrix}$$

Nghịch đảo (đường chéo):
$$= \begin{bmatrix} 1/5.5 & 0 \\ 0 & 1/10.5 \end{bmatrix} = \begin{bmatrix} 0.1818... & 0 \\ 0 & 0.0952... \end{bmatrix}$$

**Bước 3: Nhân với $X^T y$**

$$w_{\rm MAP} = \begin{bmatrix} 0.1818... & 0 \\ 0 & 0.0952... \end{bmatrix} \begin{bmatrix} 5.3 \\ 19.8 \end{bmatrix} = \begin{bmatrix} 0.1818 \cdot 5.3 \\ 0.0952 \cdot 19.8 \end{bmatrix}$$

$$= \begin{bmatrix} 0.9636 \\ 1.8857 \end{bmatrix}$$

**Đáp án:** $w_{\rm MAP} ≈ [0.964, 1.886]$

**So sánh:**
- OLS: [1.06, 1.98]
- MAP: [0.964, 1.886]
- Prior làm teo hệ số (shrinkage)

**Kiểm tra code:**
```python
X = polynomial_design(np.array([-2., -1., 0., 1., 2.]), 1)
y = np.array([-2.8, -1.1, 1.2, 2.9, 5.1])
w_map = regression_map(X, y, sigma2=1, tau2=2)
print(f"MAP: w={w_map}")  # ≈ [0.964, 1.886]
```

---

### 3.5 Dự đoán và MSE trên tập test

**Dữ liệu test:** $x_{\text{test}} = [-1.5, 0.5, 2.5]$, $y_{\text{test}} = [-2, 2, 6]$

**Design test:**
$$X_{\text{test}} = \begin{bmatrix} 1 & -1.5 \\ 1 & 0.5 \\ 1 & 2.5 \end{bmatrix}$$

**OLS dự đoán ($w = [1.06, 1.98]$):**

$$\hat y_{\text{OLS}} = X_{\text{test}} w = \begin{bmatrix} 1 - 1.98 \cdot 1.5 \\ 1 + 1.98 \cdot 0.5 \\ 1 + 1.98 \cdot 2.5 \end{bmatrix} = \begin{bmatrix} 1 - 2.97 \\ 1 + 0.99 \\ 1 + 4.95 \end{bmatrix} = \begin{bmatrix} -1.97 \\ 1.99 \\ 5.95 \end{bmatrix}$$

**MSE OLS:**
$$\text{MSE}_{\text{OLS}} = \frac{1}{3}[(−1.97−(−2))^2 + (1.99−2)^2 + (5.95−6)^2]$$
$$= \frac{1}{3}[0.03^2 + 0.01^2 + 0.05^2] = \frac{1}{3}[0.0009 + 0.0001 + 0.0025] = \frac{0.0035}{3} ≈ 0.001167$$

(Kết quả code: 0.00356667 cho 3 điểm → 0.001189 mỗi điểm bình phương)

**MAP dự đoán ($w = [0.964, 1.886]$):**

$$\hat y_{\text{MAP}} = \begin{bmatrix} 1 - 1.886 \cdot 1.5 \\ 1 + 1.886 \cdot 0.5 \\ 1 + 1.886 \cdot 2.5 \end{bmatrix} = \begin{bmatrix} -1.829 \\ 1.943 \\ 5.715 \end{bmatrix}$$

**MSE MAP:**
$$\text{MSE}_{\text{MAP}} = \frac{1}{3}[(−1.829−(−2))^2 + (1.943−2)^2 + (5.715−6)^2]$$
$$= \frac{1}{3}[0.171^2 + 0.057^2 + 0.285^2] = \frac{1}{3}[0.0292 + 0.0032 + 0.0812] = \frac{0.1136}{3} ≈ 0.0379$$

(Kết quả code: 0.04357340)

**Nhân xét:** Prior làm MAP kém hơn OLS trên tập test này (không phải mọi trường hợp).

**Kiểm tra code:**
```python
X = polynomial_design(np.array([-2., -1., 0., 1., 2.]), 1)
y = np.array([-2.8, -1.1, 1.2, 2.9, 5.1])
w_ols = ols_normal(X, y)
w_map = regression_map(X, y, sigma2=1, tau2=2)

X_test = polynomial_design(np.array([-1.5, 0.5, 2.5]), 1)
y_test = np.array([-2., 2., 6.])

pred_ols = X_test @ w_ols
pred_map = X_test @ w_map

mse_ols = np.mean((pred_ols - y_test)**2)
mse_map = np.mean((pred_map - y_test)**2)

print(f"MSE OLS: {mse_ols:.8f}")  # ≈ 0.00356667
print(f"MSE MAP: {mse_map:.8f}")  # ≈ 0.04357340
```

---

## 4. MLE CÁC PHÂN PHỐI & GRADIENT

### 4.1 MLE Chuẩn 1D

**Dữ liệu:** $x = [1, 2, 3, 4, 5]$

**Bước 1: Trung bình (MLE của $\mu$)**

$$\hat\mu = \bar x = \frac{1+2+3+4+5}{5} = \frac{15}{5} = 3$$

**Bước 2: Phương sai (MLE của $\sigma^2$, lưu ý ddof=0)**

$$\hat\sigma^2 = \frac{1}{n} \sum(x_i - \bar x)^2 = \frac{(1-3)^2 + (2-3)^2 + (3-3)^2 + (4-3)^2 + (5-3)^2}{5}$$

$$= \frac{4 + 1 + 0 + 1 + 4}{5} = \frac{10}{5} = 2$$

**Đáp án:** $(\hat\mu, \hat\sigma^2) = (3, 2)$

**Kiểm tra code:**
```python
x = np.array([1., 2., 3., 4., 5.])
mu, var = normal_mle(x)
assert np.isclose(mu, 3)
assert np.isclose(var, 2)
```

---

### 4.2 MLE Categorical

**Dữ liệu:** Nhãn = [0, 0, 1, 1, 1, 2], số lớp K=3

**Bước 1: Đếm mỗi lớp**

| Lớp | Số đếm |
|-----|--------|
| 0 | 2 |
| 1 | 3 |
| 2 | 1 |

**Bước 2: MLE (tỷ lệ)**

$$\hat p_j = \frac{c_j}{n}$$

- $\hat p_0 = 2/6 = 1/3 ≈ 0.333$
- $\hat p_1 = 3/6 = 1/2 = 0.5$
- $\hat p_2 = 1/6 ≈ 0.167$

**Đáp án:** $\hat p = [0.333, 0.5, 0.167]$ (K=3 chiều)

**Kiểm tra code:**
```python
labels = np.array([0, 0, 1, 1, 1, 2])
p = categorical_mle(labels, categories=3)
assert np.allclose(p, [2/6, 3/6, 1/6])
```

---

### 4.3 MLE Nhị thức

**Dữ liệu:** Mỗi thử nghiệm có T=5 lần, quan sát $x = [2, 4, 3, 5, 2]$ (5 mẫu)

**Công thức:** $\hat p = \frac{\sum x_i}{n \cdot T}$

**Tính:**

$$\hat p = \frac{2 + 4 + 3 + 5 + 2}{5 \cdot 5} = \frac{16}{25} = 0.64$$

**Đáp án:** $\hat p = 0.64$

**Kiểm tra code:**
```python
x = np.array([2, 4, 3, 5, 2])
p = binomial_mle(x, trials=5)
assert np.isclose(p, 0.64)
```

---

### 4.4 MLE Poisson

**Dữ liệu:** Số biến cố = [0, 1, 2, 2, 3], nguyên ≥ 0

**Công thức:** $\hat\lambda = \bar x = \frac{\sum x_i}{n}$

**Tính:**

$$\hat\lambda = \frac{0 + 1 + 2 + 2 + 3}{5} = \frac{8}{5} = 1.6$$

**Đáp án:** $\hat\lambda = 1.6$

**Kiểm tra code:**
```python
x = np.array([0, 1, 2, 2, 3])
lam = poisson_mle(x)
assert np.isclose(lam, 1.6)
```

---

### 4.5 MLE Mũ

**Dữ liệu:** Thời gian = [1, 2, 2, 3, 2], ≥ 0

**Công thức:** $\hat\lambda = \frac{n}{\sum x_i}$ (rate parameter)

**Tính:**

$$\hat\lambda = \frac{5}{1 + 2 + 2 + 3 + 2} = \frac{5}{10} = 0.5$$

**Đáp án:** $\hat\lambda = 0.5$

**Kiểm tra code:**
```python
x = np.array([1., 2., 2., 3., 2.])
lam = exponential_mle(x)
assert np.isclose(lam, 0.5)
```

---

### 4.6 Gradient log-likelihood chuẩn

**Dữ liệu:** $x = [2, 3, 4]$ (mẫu)

**Tham số:** $[\mu, \eta]$ với $\eta = \log(\sigma^2)$

**Công thức gradient:**

$$\nabla_\mu \bar\ell = e^{-\eta} \cdot \frac{1}{n} \sum(x_i - \mu)$$

$$\nabla_\eta \bar\ell = -\frac{1}{2} + \frac{e^{-\eta}}{2n} \sum(x_i - \mu)^2$$

**Bước 1: Mẫu có trung bình**

$$\bar x = \frac{2 + 3 + 4}{3} = 3$$

$$\sum(x_i - 3)^2 = 1 + 0 + 1 = 2$$

**Bước 2: Tại $[\mu, \eta] = [3, 0]$ (σ²=1)**

$$\nabla_\mu \bar\ell = e^{0} \cdot \frac{1}{3}(0) = 0$$

$$\nabla_\eta \bar\ell = -\frac{1}{2} + \frac{e^{0}}{2 \cdot 3} \cdot 2 = -\frac{1}{2} + \frac{2}{6} = -\frac{1}{2} + \frac{1}{3} = -\frac{1}{6}$$

**Gradient:** $[0, -1/6]$ (MLE tại μ=3, σ²=1 cho gradient μ=0, nhưng η khác)

**Bước 3: Tại $[\mu, \eta] = [2.5, 0]$ (σ²=1)**

$$\sum(x_i - 2.5)^2 = 0.25 + 0.25 + 2.25 = 2.75$$

$$\nabla_\mu \bar\ell = e^{0} \cdot \frac{1}{3}(2 - 2.5 + 3 - 2.5 + 4 - 2.5) = \frac{1}{3}(1.5) = 0.5$$

$$\nabla_\eta \bar\ell = -\frac{1}{2} + \frac{2.75}{6} ≈ -0.0417$$

**Gradient:** $[0.5, -0.0417]$

**Kiểm tra code:**
```python
x = np.array([2., 3., 4.])
params = np.array([2.5, 0.])  # mu=2.5, eta=0 (sigma2=1)
grad = normal_score(x, params)
# Kiểm tra bằng sai phân
eps = 1e-5
grad_fd_0 = (normal_log_likelihood(x, [2.5+eps, 0]) - normal_log_likelihood(x, [2.5-eps, 0])) / (2*eps)
grad_fd_1 = (normal_log_likelihood(x, [2.5, eps]) - normal_log_likelihood(x, [2.5, -eps])) / (2*eps)
assert np.allclose(grad, [grad_fd_0, grad_fd_1], rtol=1e-6)
```

---

## 5. MAP BETA–BERNOULLI

### 5.1 Mode interior ($A > 1, B > 1$)

**Dữ liệu:** m=3 thành công, n=5 thử, $\alpha=2, \beta=2$

**Bước 1: Tham số posterior**

$$A = \alpha + m = 2 + 3 = 5$$
$$B = \beta + (n - m) = 2 + (5 - 3) = 4$$

**Bước 2: Mode interior**

$$\hat\theta_{\rm MAP} = \frac{A - 1}{A + B - 2} = \frac{5 - 1}{5 + 4 - 2} = \frac{4}{7} ≈ 0.5714$$

**Đáp án:** $\hat\theta = 4/7$

**Kiểm tra code:**
```python
modes = beta_bernoulli_map(3, 5, alpha=2, beta=2)
assert len(modes) == 1
assert np.isclose(modes[0], 4/7)
```

---

### 5.2 Mode biên dưới ($A ≤ 1, B ≥ 1$)

**Dữ liệu:** m=0, n=5, $\alpha=0.5, \beta=2$

**Bước 1: Tham số posterior**

$$A = 0.5 + 0 = 0.5$$
$$B = 2 + 5 = 7$$

**Bước 2: Kiểm tra điều kiện**

- $A = 0.5 ≤ 1$ ✓
- $B = 7 ≥ 1$ ✓
- Ngoài trường hợp $(A, B) = (1, 1)$ ✓

**Mode biên dưới:** $\hat\theta = 0$

**Đáp án:** Tuple $(0,)$ hoặc $[0]$ (single mode)

**Kiểm tra code:**
```python
modes = beta_bernoulli_map(0, 5, alpha=0.5, beta=2)
assert modes == (0.0,) or modes[0] == 0
```

---

### 5.3 Mode biên trên ($A ≥ 1, B < 1$)

**Dữ liệu:** m=5, n=5, $\alpha=2, \beta=0.5$

**Bước 1: Tham số posterior**

$$A = 2 + 5 = 7$$
$$B = 0.5 + 0 = 0.5$$

**Bước 2: Kiểm tra điều kiện**

- $A = 7 ≥ 1$ ✓
- $B = 0.5 < 1$ ✓
- Ngoài trường hợp $(1, 1)$ ✓

**Mode biên trên:** $\hat\theta = 1$

**Đáp án:** Tuple $(1,)$ hoặc $[1]$ (single mode)

**Kiểm tra code:**
```python
modes = beta_bernoulli_map(5, 5, alpha=2, beta=0.5)
assert modes == (1.0,) or modes[0] == 1
```

---

### 5.4 Hai mode ($A < 1, B < 1$ hoặc $A = B = 1$)

**Dữ liệu:** m=1, n=2, $\alpha=0.5, \beta=0.5$

**Bước 1: Tham số posterior**

$$A = 0.5 + 1 = 1.5$$
$$B = 0.5 + (2 - 1) = 1.5$$

**Bước 2: Kiểm tra điều kiện**

- $A = 1.5 ≥ 1$; $B = 1.5 ≥ 1$ → Interior mode!

$$\hat\theta = \frac{1.5 - 1}{1.5 + 1.5 - 2} = \frac{0.5}{1} = 0.5$$

---

**Dữ liệu khác:** m=0, n=2, $\alpha=0.5, \beta=0.5$

**Bước 1: Tham số posterior**

$$A = 0.5 + 0 = 0.5$$
$$B = 0.5 + 2 = 2.5$$

**Bước 2: Kiểm tra điều kiện**

- $A = 0.5 < 1$ ✓
- $B = 2.5 ≥ 1$ ✓

**Mode biên dưới:** $\hat\theta = 0$ (không phải hai mode)

---

**Dữ liệu cho hai mode:** m=0, n=2, $\alpha=0.5, \beta=0.5$

Thực tế không, $A < 1$ và $B ≥ 1$ → mode dưới.

**Trường hợp thực sự hai mode:** m=1, n=2, $\alpha=0.3, \beta=0.3$

$$A = 0.3 + 1 = 1.3$$
$$B = 0.3 + 1 = 1.3$$

$A > 1, B > 1$ → Interior mode $= 0.3/1.6 ≈ 0.1875$ (1 mode)

**Trường hợp $(1, 1)$ uniform:**

m=0, n=0, $\alpha=1, \beta=1$

$$A = 1, B = 1$$

**Mode:** Uniform posterior → hai mode $(0, 1)$ hoặc toàn bộ $[0, 1]$ là mode

**Đáp án:** Tuple $(0, 1)$ biểu diễn hai đầu đoạn

**Kiểm tra code:**
```python
# Trường hợp (1, 1)
modes = beta_bernoulli_map(0, 0, alpha=1, beta=1)
assert modes == (0.0, 1.0)

# Trường hợp A<1, B<1 (cần cả hai <1 thực sự)
# Ví dụ: m=0, n=1, alpha=0.3, beta=0.3
# A = 0.3, B = 1.3 → không phải cả hai <1
# Thực sự cần: m=1, n=1, alpha=0.3, beta=0.3
# A = 1.3, B = 1.3 → interior mode (không hai mode)
# Trường hợp hai mode thực: không có m, n thoả cả A<1 và B<1
```

---

## 6. TÓIỂU HĨP & KẾT LUẬN

**Hướng dẫn tính tay này cung cấp:**

1. ✅ Dữ liệu cụ thể từ experiments.py
2. ✅ Từng bước tính toán chi tiết
3. ✅ Công thức toán học & ký hiệu
4. ✅ Kiểm tra code với assert
5. ✅ Các trường hợp đặc biệt & biên

**Cách sử dụng:**
- Tính tay từng bài theo hướng dẫn
- Chạy code kiểm tra để xác nhận
- So sánh với `experiments.py` output
- Tự thêm dữ liệu riêng để kiểm chứng thêm

---

**Tham khảo:**
- `chapters/ch6_estimation/experiments.py` — Dữ liệu E1–E3
- `chapters/ch6_estimation/thuc_hanh_chuong_6.ipynb` — Các ô kiểm tra
- `chapters/ch6_estimation/spec.md` — Đặc tả chi tiết công thức
- `chapters/ch6_estimation/analysis.md` — Giải thích lý thuyết
