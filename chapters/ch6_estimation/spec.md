# Chương 6 — Đặc tả và oracle (Gate 1)

Ngày: 2026-11-19. Phạm vi: yêu cầu Chương 6 trong đề bài người dùng cung cấp;
tuân thủ `flow/RULES.md` và `flow/checklist.md`. Các tài liệu là đặc tả bài tập,
không phải yêu cầu thực hiện các chương khác hoặc tự gửi/nộp bài.

## 1. Quy ước chung

Python >=3.10, NumPy cho mảng và phép toán cơ bản; tự viết các estimator.
SciPy chỉ cung cấp phân vị norm/t/chi2 cho khoảng tin cậy; đề không yêu cầu
tự tính hàm phân phối ngược. Hàm fit, lstsq, polyfit, optimize chỉ ở test/oracle.
Mảng thực float64 hữu hạn, không rỗng, không sửa dữ liệu truyền vào.
Đầu vào ngoài miền gây ValueError. `side` = two-sided/lower/upper, trong đó
lower là [L,+inf), upper là (-inf,U]; tỷ lệ bị chặn trong [0,1], phương sai >=0.
Mức tin cậy 0<confidence<1. Seed cố định cho tất cả thí nghiệm.

## 2. Đặc trưng mẫu — C6-S

`sample_summary(x, ddof=1)`: x shape (n,), n>ddof, ddof thuộc {0,1}; trả
n, mean, variance, std. Mean=sum(x)/n; variance=sum((x-mean)^2)/(n-ddof).
Tần suất: bảng giá trị duy nhất, số đếm và số đếm/n.
`frequency_summary(values, counts, ddof)`: values/counts shape (k,), counts
nguyên không âm, tổng >ddof; trung bình và phương sai có trọng số số đếm.
`grouped_summary(edges, counts, ddof)`: k+1 cạnh tăng nghiêm ngặt, dùng trung
điểm; kết quả xấp xỉ, không khôi phục được dữ liệu thô.
`vector_summary(X, ddof)`: X shape (n,p), trả mean (p,), covariance (p,p),
cov=(X-mean).T@(X-mean)/(n-ddof). Chi phí O(np²), thống kê vô hướng O(n).
Oracle: [1,2,3,4] -> mean=2.5, var0=1.25, var1=5/3; np.var/cov/unique,
so bảng tần số với np.repeat. Biên: hằng số, singleton ddof0, count0,
rỗng, NaN, số phức, ddof sai.

## 3. Khoảng tin cậy — C6-C

Mẫu iid chuẩn cho mean/variance chính xác. Mean: xbar ± q*SE;
SE=sigma/sqrt(n) nếu biết sigma, ngược lại s/sqrt(n), q từ norm hoặc t(n-1).
Hai phía q=ppf((1+gamma)/2), một phía q=ppf(gamma).
Variance: [(n-1)s²/chi2.ppf((1+gamma)/2),
(n-1)s²/chi2.ppf((1-gamma)/2)] và biến thể một phía.
Proportion: Wilson score, giải |phat-p|<=z*sqrt(p(1-p)/n), ổn định khi
m=0 hoặc m=n; độ phủ nhị thức rời rạc không nhất thiết bằng gamma chính xác.
Trả tuple(lower,upper). n>=2 cho s², n>=1 nếu biết sigma hoặc tỷ lệ.
Oracle: scipy.stats interval/ppf, công thức Wilson tính độc lập trong test.
Mô phỏng >=10.000 lần cho mỗi loại/side; so gamma với sai số Monte Carlo
sqrt(gamma*(1-gamma)/R), không ép coverage đúng gamma tuyệt đối.

## 4. OLS — C6-O

`ols_line(x,y)` trả [a,b], b=sum((x-xbar)(y-ybar))/sum((x-xbar)^2), a=ybar-b*xbar.
`ols_normal(X,y)` trả w shape(p,), X(n,p) có hạng cột đầy đủ, n>=p;
w=inverse_gj(X.T@X)@X.T@y. Ma trận thiết kế bao gồm cột intercept do người
gọi cung cấp. `polynomial_design(x,degree)` gồm [1,x,...,x^degree].
`ols_gradient(X,y,w)` = 2 X.T@(Xw-y)/n cho MSE.
Chương 1/3 hiện rỗng: tự cài Gauss–Jordan pivot từng phần và gradient trong
module hỗ trợ cục bộ; không giả vờ đã tái sử dụng hàm chưa tồn tại.
Chi phí O(np²+p³), normal equations bình phương số điều kiện; từ chối pivot
nhỏ tương đối (eps*p*maxabs), không bảo đảm chính xác với X kém điều kiện.
Oracle: x=[0,1,2,3],y=[1,3,5,7] -> [1,2]; np.linalg.lstsq/polyfit,
gradient sai phân trung tâm. Biên: hạng thiếu, x hằng, shape sai, đa thức.

## 5. MLE và cực đại hóa số — C6-M

Normal: mu=xbar, variance=var0; multivariate normal: mean, cov với ddof0.
Cov có thể suy biến: đó là moment estimate nhưng không có cực đại hữu hạn
trong miền covariance xác định dương; normal hằng tương tự variance=0.
Categorical: xác suất bằng counts/n, khai báo số lớp K để giữ lớp không xuất hiện.
Poisson: lambda=xbar, x là số nguyên >=0. Thêm binomial p=mean(x)/trials
và exponential rate=n/sum(x), yêu cầu tổng dương.
Log likelihood normal: -n/2 log(2*pi*v)-sum((x-mu)^2)/(2v).
Để kiểm tra số, tham số hóa eta=log(v), gradient trung bình theo mu là
mean(x-mu)/v, theo eta là -1/2+mean((x-mu)^2)/(2v).
Tự cài gradient ascent với backtracking, bước dương, giới hạn vòng lặp và
trạng thái hội tụ; dùng lại cho tham số log-rate Poisson và logits categorical.
Kiểm tra số multivariate bằng Cholesky parameterization trong test oracle
SciPy minimize (ngoài mã cài đặt), bên cạnh gradient ascent normal/Poisson/categorical.
Oracle: scipy.stats.norm.fit, multivariate covariance, tần suất tính tay,
scipy.optimize và nghiệm đóng; biên lớp vắng, rate0, x âm, trials sai.

## 6. MAP — C6-B

Bernoulli với m thành công/n, prior Beta(alpha,beta), alpha,beta>0;
posterior A=m+alpha, B=n-m+beta. A,B>1: mode=(A-1)/(A+B-2).
A<=1,B>=1 (trừ uniform): mode0; B<=1,A>=1: mode1.
A=B=1: mọi điểm là mode, trả (0,1) biểu diễn hai đầu miền tối ưu.
A<1,B<1: hai mode biên (0,1), không dùng sai công thức mode nội miền.
Trả tuple các mode; n=0 được phép. Uniform prior n>0 trùng MLE.
Oracle: Beta.logpdf trên lưới, tính tay, prior cố định ảnh hưởng giảm khi n tăng.

## 7. Bài tập có dữ liệu cụ thể

- **C6-E1 cơ bản tự đặt:** sinh iid N(10,4), n=25, seed=2026,
  R=10000; CI mean biết/chưa biết sigma, variance và Wilson cho Bernoulli(0.4),
  n=100; đủ ba side. Báo cáo coverage và bias S²/S'² (E[S²]=3.84, E[S'²]=4).
- **C6-E2 ứng dụng ML tự đặt:** hồi quy y=1+2x+noise, x_train=[-2,-1,0,1,2],
  y_train=[-2.8,-1.1,1.2,2.9,5.1]; X=[1,x]. MLE w là OLS;
  Gaussian prior w~N(0,tau²I), sigma²=1, tau²=2 => ridge MAP
  w=(X.T X+0.5 I)^-1 X.T y. Dự đoán tại x_test=[-1.5,0.5,2.5],
  y_test=[-2,2,6]; oracle giải hệ NumPy, báo cáo MSE trên test riêng.
- **C6-E3 biến thể đề mẫu:** bảng thu nhập 365 hộ, edges=[0,5,10,15,20,25],
  counts=[25,80,140,90,30], đơn vị triệu đồng/tháng. Tính mean,var,std,CI Student;
  đề chỉ nêu tổng hộ, bảng này do trợ lý tự chọn, không phải dữ liệu bài giảng.
- **C6-E4 đề mẫu:** OLS [0,1,2,3] -> [1,3,5,7]; MLE normal,
  binomial/Poisson/exponential và Beta–Bernoulli có test riêng.

## 8. Tiêu chí kiểm thử trước triển khai

pytest: analytic, typical, edge, invalid, independent oracle cho từng nhóm;
rtol=1e-8/atol=1e-10 cho đại số điều kiện tốt, sai phân gradient 1e-6,
nghiệm tối ưu 1e-5; coverage tolerance 0.015 (Wilson 0.03), bias tolerance0.06.
Lưu stdout, JUnit XML, kết quả JSON và environment thật vào evidence/.
Báo cáo theo đủ trường tại mục 5 checklist. Gate hiểu mã của sinh viên
không tự xác nhận. Prompt log tổng hợp chỉ làm khi người dùng yêu cầu;
giữ ghi chú tương tác thật, không dựng thêm prompt hoặc lỗi giả.
