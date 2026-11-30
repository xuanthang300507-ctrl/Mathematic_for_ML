# Đặc tả Chương 6 — Đặc trưng mẫu và phương pháp ước lượng

**Phạm vi:** thống kê mẫu, khoảng tin cậy, OLS, MLE và MAP. **Cập nhật:** 25/11/2026. Áp dụng quy trình và tiêu chí trong flow/RULES.md, flow/checklist.md. Kết quả thực nghiệm và nghiệm thu được ghi trong [báo cáo kiểm thử](test_report.md).

## 1. Quy ước và ràng buộc chung

- Python ≥ 3.10; dữ liệu số thực hữu hạn, mảng không rỗng, không sửa đầu vào. Đầu vào sai miền hoặc kích thước theo từng hàm gây ValueError.
- Một quan sát vector là một hàng của $X\in\mathbb R^{n\times p}$; $y\in\mathbb R^n$, $w\in\mathbb R^p$. Người gọi thêm cột đơn vị nếu cần hệ số chặn.
- Ký hiệu $d=\mathrm{ddof}\in\{0,1\}$, $n>d$; mức tin cậy $\gamma\in(0,1)$, $\alpha=1-\gamma$.
- NumPy dùng cho mảng và phép toán cơ bản. SciPy cung cấp phân vị cho khoảng tin cậy. Các hàm fit, lstsq, polyfit và optimize chỉ dùng làm oracle.
- Khoảng hai phía trả $(L,U)$; cận dưới trả $(L,+\infty)$; cận trên trả $(-\infty,U)$. Miền tỷ lệ giới hạn $[0,1]$, miền phương sai $[0,+\infty)$.

## 2. Đặc trưng mẫu — C6-S

**Mục tiêu:** tính các đặc trưng từ dữ liệu thô, bảng tần số, bảng khoảng và mẫu vector.

$$
\bar x=\frac1n\sum_{i=1}^n x_i,\quad
S^2=\frac1n\sum_{i=1}^n(x_i-\bar x)^2,\quad
S'^2=\frac1{n-1}\sum_{i=1}^n(x_i-\bar x)^2.
$$

Với mẫu iid có phương sai hữu hạn $\sigma^2$:

$$
\mathbb E[S^2]=\frac{n-1}{n}\sigma^2,\qquad
\mathbb E[S'^2]=\sigma^2.
$$

| Hàm | Đầu vào, ràng buộc | Đầu ra |
|---|---|---|
| sample_summary | Mẫu shape (n,), ddof=0 hoặc 1, $n>d$ | Dict n, mean, variance chia $n-d$, std |
| frequency_table | Mẫu shape (n,) | Ba mảng shape (k,): giá trị tăng dần, số đếm, tần suất $c_j/n$ |
| frequency_summary | Giá trị và số đếm shape (k,), $c_j$ nguyên không âm, $n=\sum c_j>d$ | Dict đặc trưng theo trọng số số đếm |
| grouped_summary | k+1 cạnh tăng nghiêm ngặt và k số đếm | Dict đặc trưng xấp xỉ theo trung điểm |
| vector_summary | $X$ shape (n,p), $n>d$ | Trung bình shape (p,), covariance shape (p,p) |

Với bảng tần số, $\bar x=\sum_j c_jv_j/n$, $s_d^2=\sum_jc_j(v_j-\bar x)^2/(n-d)$. Bảng khoảng lấy $v_j=(e_j+e_{j+1})/2$, không khôi phục biến thiên bên trong khoảng.

$$
\bar{\boldsymbol x}=\frac1n\sum_i\boldsymbol x_i,\qquad
\widehat\Sigma_d=\frac1{n-d}\sum_i
(\boldsymbol x_i-\bar{\boldsymbol x})(\boldsymbol x_i-\bar{\boldsymbol x})^\mathsf T.
$$

**Oracle và biên:** mẫu $[1,2,3,4]$ cho $\bar x=2.5$, $S^2=1.25$, $S'^2=5/3$; so với NumPy var, cov, repeat. Thử mẫu hằng, singleton với $d=0$, số đếm 0, rỗng, NaN, shape và ddof sai. Chi phí $O(n)$ cho mẫu một chiều, $O(np^2)$ cho covariance.

## 3. Khoảng tin cậy — C6-C

Gọi $z_q,t_{\nu,q},\chi^2_{\nu,q}$ là các phân vị; $\nu=n-1$. CI trung bình và phương sai chính xác theo giả định mẫu iid chuẩn có phương sai tổng thể dương.

### 3.1. Trung bình

Hàm mean_interval nhận mẫu shape (n,), confidence mặc định 0.95, side và sigma. Với $q=(1+\gamma)/2$ cho hai phía, $q=\gamma$ cho một phía:

$$
r=\begin{cases}
z_q\sigma/\sqrt n,&\sigma>0\text{ đã biết},\\
t_{\nu,q}S'/\sqrt n,&\sigma\text{ chưa biết},\ n\ge2.
\end{cases}
$$

Đầu ra hai phía $(\bar x-r,\bar x+r)$, cận dưới $(\bar x-r,+\infty)$, cận trên $(-\infty,\bar x+r)$. Khi biết sigma, $n\ge1$; sigma là độ lệch chuẩn, dương và hữu hạn. Mẫu hằng với sigma chưa biết tạo khoảng độ rộng 0; bảo đảm độ phủ cần phương sai tổng thể dương.

### 3.2. Phương sai

Hàm variance_interval nhận mẫu shape (n,), $n\ge2$, confidence và side; đặt $Q=(n-1)S'^2$. Các khoảng hai phía, cận dưới, cận trên lần lượt:

$$
\left(\frac Q{\chi^2_{\nu,1-\alpha/2}},\frac Q{\chi^2_{\nu,\alpha/2}}\right),\quad
\left(\frac Q{\chi^2_{\nu,\gamma}},+\infty\right),\quad
\left(0,\frac Q{\chi^2_{\nu,1-\gamma}}\right).
$$

### 3.3. Tỷ lệ

Hàm proportion_interval nhận số thành công $m$, số thử $n$, $0\le m\le n$, $m,n$ nguyên, $n>0$, confidence và side. Với $\hat p=m/n$, $z=z_q$:

$$
c=\frac{\hat p+z^2/(2n)}{1+z^2/n},\qquad
r=\frac{z}{1+z^2/n}\sqrt{\frac{\hat p(1-\hat p)}n+\frac{z^2}{4n^2}}.
$$

Khoảng Wilson hai phía là $(\max(0,c-r),\min(1,c+r))$; một phía thay đầu không cần thiết bằng 0 hoặc 1. Đây là xấp xỉ cho Bernoulli iid, độ phủ không nhất thiết đúng bằng $\gamma$.

**Oracle:** phân vị SciPy, Student interval và phương trình Wilson $(\hat p-p)^2=z^2p(1-p)/n$. Thử $m=0,n$, mẫu đơn, confidence và side sai. Mô phỏng ít nhất 10.000 mẫu cho mỗi loại khoảng và mỗi phía.

## 4. Bình phương tối thiểu — C6-O

Hàm ols_line nhận x, y shape (n,), cùng kích thước, x không hằng; trả vector $[a,b]$:

$$
b=\frac{\sum_i(x_i-\bar x)(y_i-\bar y)}
        {\sum_i(x_i-\bar x)^2},\qquad a=\bar y-b\bar x.
$$

Hàm polynomial_design nhận x shape (n,), degree nguyên không âm; trả $X_{ij}=x_i^j$, shape $(n,\mathrm{degree}+1)$. Hàm ols_normal nhận $X$ shape (n,p), $y$ shape (n,), $n\ge p$, $X$ hạng cột đầy đủ; trả $w$ shape (p,):

$$
\widehat w=(X^\mathsf TX)^{-1}X^\mathsf Ty,\qquad
\nabla_w\operatorname{MSE}(w)=\frac2nX^\mathsf T(Xw-y).
$$

Hàm ols_gradient kiểm tra dữ liệu rồi gọi `chapters.ch3_matrix_calculus.src.chapter3_matrix_calculus.linear_regression_gradient(X, y, w)` và chia cho $n$. Chương 3 giữ quy ước SSE với gradient $2X^\mathsf T(Xw-y)$; chương 6 giữ quy ước MSE với gradient trên. Không chia thêm cho 2 trong ols_gradient. Hàm inverse_gj nhận $A$ vuông, trả nghịch đảo bằng Gauss–Jordan chọn pivot từng phần; pivot không vượt $\epsilon p\max\lvert A_{ij}\rvert$ bị xem là suy biến số và gây ValueError.

**Tích hợp và giới hạn (2026-11-26):** GD dùng chương 5 (§6). `inverse_gj` là adapter kiểm tra ArrayLike số thực rồi gọi `matrix_inverse_gauss_jordan` trong chương 1; OLS và Gaussian MAP dùng chung backend này, không có vòng khử riêng ở chương 6. Gradient OLS dùng chương 3 qua adapter SSE/MSE. Phương trình chuẩn có thể bình phương số điều kiện của $X$, chi phí $O(np^2+p^3)$. Kiểm thử tái sử dụng nằm ở `tests/test_ch1_integration.py` và `tests/test_ch3_integration.py`.

**Oracle và biên:** $x=[0,1,2,3],y=[1,3,5,7]$ cho $[a,b]=[1,2]$. So với NumPy polyfit, lstsq, sai phân trung tâm; thử x hằng, ma trận suy biến/gần suy biến và shape sai.

## 5. Ước lượng hợp lý cực đại — C6-M

| Hàm | Đầu vào | Đầu ra |
|---|---|---|
| normal_mle | $x\in\mathbb R^n$ | $(\hat\mu,\hat\sigma^2)=(\bar x,S^2)$ |
| multivariate_normal_mle | $X\in\mathbb R^{n\times p}$ | $(\bar{\boldsymbol x},\widehat\Sigma_0)$, shape (p,) và (p,p) |
| categorical_mle | Nhãn nguyên $0\le x_i<K$, số lớp $K>0$ | $\hat p_j=c_j/n$, shape (K,), giữ lớp vắng |
| poisson_mle | $x_i\in\mathbb Z_{\ge0}$ | $\hat\lambda=\bar x$, cho phép 0 |
| binomial_mle | $x_i\in\{0,\ldots,T\}$, $T>0$ nguyên | $\hat p=\sum_i x_i/(nT)$ |
| exponential_mle | $x_i\ge0$, $\sum_i x_i>0$ | $\hat\lambda=n/\sum_i x_i$, $\lambda$ là tốc độ |

Mẫu chuẩn hằng hoặc covariance suy biến cho moment bằng 0/suy biến; không tồn tại cực đại hữu hạn trong miền phương sai dương/covariance xác định dương. Mẫu mũ toàn 0 bị từ chối vì likelihood không bị chặn. Oracle: SciPy norm.fit, covariance ddof=0, đếm tay, SciPy optimize và nghiệm đóng. Thử dữ liệu âm, số không nguyên, lớp vắng và mẫu hằng.

## 6. Tối ưu số và tái sử dụng chương 5 — C6-GD

Hàm gradient_descent nhận $f:\mathbb R^p\to\mathbb R$, gradient shape (p,), điểm đầu hữu hạn shape (p,); step và tolerance dương hữu hạn, max_iterations nguyên dương. Hàm gọi gradient_descent_backtracking chương 5, trả OptResult gồm nghiệm, quỹ đạo, mục tiêu, chuẩn gradient, trạng thái và lý do dừng.

Hàm gradient_ascent cực đại $\ell$ bằng cách truyền $f=-\ell$, $\nabla f=-\nabla\ell$ cho GD. Đầu ra AscentResult gồm parameters, history=-fs, converged, iterations và descent_result. Thuật toán dừng khi $\lVert \nabla f\rVert_2<\mathrm{tolerance}$. Nếu hết số vòng lặp hoặc không tìm được bước Armijo, kết quả báo không hội tụ. Không bảo đảm cực trị toàn cục cho mục tiêu tùy ý.

Với $\eta=\log\sigma^2$, log-likelihood chuẩn **trung bình** và score:

$$
\bar\ell(\mu,\eta)=-\frac12\left[
\log(2\pi)+\eta+e^{-\eta}\frac1n\sum_i(x_i-\mu)^2\right],
$$

$$
\nabla\bar\ell=
\begin{bmatrix}
e^{-\eta}n^{-1}\sum_i(x_i-\mu)\\
-\frac12+\frac{e^{-\eta}}{2n}\sum_i(x_i-\mu)^2
\end{bmatrix}.
$$

normal_log_likelihood và normal_score nhận mẫu x shape (n,), parameters=[mu, eta] shape (2,), trả scalar và vector (2,). Eta cực đoan có thể tràn số.

regression_gradient_descent nhận $X$, $y$, sigma2 dương hữu hạn, tau2 dương hữu hạn hoặc None, initial shape (p,) mặc định zero; trả OptResult. Với prior Gaussian phạt cả hệ số chặn:

$$
f(w)=\frac1{2n}\left(\frac{\|Xw-y\|_2^2}{\sigma^2}
+\frac{\|w\|_2^2}{\tau^2}\right),\qquad
\nabla f(w)=\frac{X^\mathsf T(Xw-y)}{n\sigma^2}
+\frac{w}{n\tau^2}.
$$

Bỏ hạng prior khi tau2=None. regression_map trả nghiệm đóng $(X^\mathsf TX+\sigma^2I/\tau^2)^{-1}X^\mathsf Ty$.

**Oracle:** nghiệm đóng, lstsq/solve, sai phân trung tâm; kiểm tra từng bước Armijo, callback/shape sai, điểm đầu tối ưu, hết vòng và hết ngân sách tìm bước. Test spy xác nhận backend chương 5 thực sự được gọi.

## 7. MAP Beta–Bernoulli — C6-B

beta_bernoulli_map nhận $0\le m\le n$, $m,n$ nguyên, $n\ge0$, $\alpha,\beta>0$ hữu hạn; trả tuple các mode. Posterior:

$$
\theta\mid m,n\sim\operatorname{Beta}(A,B),\qquad
A=\alpha+m,\quad B=\beta+n-m.
$$

$$
\widehat\theta_{\rm MAP}=
\begin{cases}
(A-1)/(A+B-2),&A>1,\ B>1,\\
0,&A\le1,\ B\ge1,\ (A,B)\ne(1,1),\\
1,&A\ge1,\ B\le1,\ (A,B)\ne(1,1),\\
\{0,1\},&A<1,\ B<1.
\end{cases}
$$

Khi $A=B=1$, mọi $\theta\in[0,1]$ là mode; tuple (0,1) biểu diễn hai đầu đoạn. Khi $A,B<1$, tuple đó biểu diễn hai mode biên theo giới hạn mật độ. Prior đều $\alpha=\beta=1$ cho MAP trùng MLE khi $n>0$.

**Oracle:** tính tay, Beta logpdf trên lưới và so sánh ảnh hưởng prior cố định khi n tăng; kiểm tra tham số bằng 1 và nhỏ hơn 1.

## 8. Bài tập có dữ liệu cụ thể

**E1 — Cơ bản:** Sinh $R=10\,000$ mẫu iid $\mathcal N(10,4)$, $n=25$, seed 2026; mẫu Bernoulli $p=0.4,n=100$. Tính bốn loại CI ở ba phía, đếm tỷ lệ chứa tham số thật. Kỳ vọng $\mathbb E[S^2]=3.84$, $\mathbb E[S'^2]=4$; oracle là pivot, bias và sai số Monte Carlo $\sqrt{\hat c(1-\hat c)/R}$.

**E2 — Ứng dụng ML:** Train $x=(-2,-1,0,1,2)$, $y=(-2.8,-1.1,1.2,2.9,5.1)$, $X=[\boldsymbol1,x]$, $\sigma^2=1,\tau^2=2$:

$$
\widehat w_{\rm MLE}=(1.06,1.98),\qquad
\widehat w_{\rm MAP}=(5.3/5.5,\;19.8/10.5).
$$

Dự đoán trên $x_{\rm test}=(-1.5,0.5,2.5)$, $y_{\rm test}=(-2,2,6)$; không dùng test để fit. Oracle: lstsq, solve và tính tay; so GD với nghiệm đóng.

**E3 — Bảng khoảng thu nhập:** Bảng tự chọn: cạnh [0,5,10,15,20,25], số hộ [25,80,140,90,30], tổng 365, đơn vị triệu đồng/tháng. Tính trung bình, phương sai hiệu chỉnh, độ lệch chuẩn và CI Student dựa trên trung điểm. Oracle: lặp trung điểm theo số hộ và SciPy Student interval. Kết quả là xấp xỉ do nhóm dữ liệu.

**E4 — Bài mẫu:** Với $x=[0,1,2,3]$, $y=[1,3,5,7]$, đáp án OLS $[1,2]$. MLE chuẩn, nhị thức, Poisson, mũ và Beta–Bernoulli dùng dữ liệu cụ thể và oracle trong tests/test_estimators.py.

## 9. Kiểm chứng và nghiệm thu

- Mỗi nhóm hàm có test tính tay, trường hợp thường, biên, đầu vào sai và oracle độc lập. Với đại số điều kiện tốt dùng rtol $10^{-8}$, atol $10^{-10}$; gradient sai phân rtol $10^{-6}$; tham số tối ưu atol $10^{-5}$.
- E1: ngưỡng sai khác coverage 0.015 cho CI chuẩn/Student/chi-square, 0.03 cho Wilson; sai khác bias không quá 0.06 cho thiết lập đã nêu. Các ngưỡng áp dụng cho mô phỏng này, không phải bảo đảm cho mọi tham số.
- Từ gốc project chạy lệnh sau; đối chiếu thêm chương 5 khi thay backend. Lưu lệnh, kết quả thật, sai số, môi trường và chứng cứ vào evidence; báo cáo theo mục 5 flow/checklist.md.

      .venv/Scripts/python.exe -m pytest chapters/ch6_estimation/tests -v

- Gate 1: đặc tả và oracle; Gate 2: sinh viên tự giải thích công thức, code và giới hạn; Gate 3: test và oracle đạt. Không tự xác nhận Gate 2 thay sinh viên. Tổng hợp prompt log khi người dùng yêu cầu; ghi đúng tương tác và lỗi thực tế.
