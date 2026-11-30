# Phân tích toán học và phản tư — Chương 6

## Bản phân tích ban đầu — 2026-11-19

### Công thức và cách mã hóa

Với mẫu iid kích thước n, trung bình là tổng/n. Tính tổng bình phương độ lệch
quanh trung bình thay vì E[X²]−E[X]² giảm triệt tiêu khi dữ liệu có offset lớn.
Mã thống kê dùng mẫu số n−ddof và kiểm tra n>ddof. Với bảng tần số, mỗi phần
tử được nhân số đếm; bảng khoảng thay mọi quan sát bằng trung điểm nên có
sai số xấp xỉ không thể đo nếu không biết dữ liệu gốc. Vector mẫu có các hàng
là quan sát, vì vậy `(X-mean).T@(X-mean)` cho ma trận p×p.

Từ đẳng thức Σ(Xi−Xbar)²=Σ(Xi−mu)²−n(Xbar−mu)², lấy kỳ vọng được
(n−1)sigma². Do đó S² chia n bị chệch xuống, còn S'² chia n−1 không chệch.
Mô phỏng n=25, sigma²=4 cho trung bình S²=3.83509 so lý thuyết 3.84,
S'²=3.99488 so lý thuyết 4. Sai lệch còn lại là nhiễu Monte Carlo.

Khoảng tin cậy đảo các pivot chuẩn/Student/chi-square. Biết sigma dùng chuẩn;
ước lượng sigma dùng Student n−1 bậc tự do. CI phương sai chia tổng bình
phương độ lệch cho hai phân vị chi-square theo thứ tự đảo. Một phía chỉ dùng
phân vị gamma, hai phía dùng (1+gamma)/2. Khoảng Wilson đảo kiểm định score
Bernoulli, vẫn có độ rộng khi m=0 hoặc m=n; nó là xấp xỉ, không bảo đảm
độ phủ đúng 95% cho mọi n,p. Trên 10.000 mẫu, 12 kịch bản đạt 94.64–96.02%.
MC SE khoảng 0.002; sai lệch Wilson còn có thành phần do tính rời rạc.

OLS đường thẳng lấy đạo hàm tổng bình phương sai số theo a,b bằng 0.
Đa biến: gradient MSE=2Xᵀ(Xw−y)/n, đặt bằng 0 cho XᵀXw=Xᵀy.
`inverse_gj` chọn pivot lớn nhất trong cột, đổi hàng, chuẩn hóa pivot rồi
khử các hàng khác. Nhân nghịch đảo này với Xᵀy thu được nghiệm. Chi phí
O(np²+p³); normal equations làm số điều kiện bị bình phương. Test độc lập
lstsq dùng phương pháp ổn định hơn, không dùng nó thay bản cài đặt.

MLE chuẩn cực đại hóa ℓ=−n/2 log(2πv)−Σ(x−mu)²/(2v): đạo hàm theo mu
cho xbar, theo v cho S². Nhiều chiều thay bình phương bằng outer product.
Categorical: Lagrange với Σp=1 cho pi=count_i/n; Poisson từ
ℓ=Σxi log(lambda)−n*lambda−Σlog(xi!) cho lambda=xbar. Binomial cho
p=Σxi/(n*trials), mũ cho lambda=n/Σxi. Với dữ liệu chuẩn hằng hoặc covariance
suy biến, moment estimate vẫn trả được nhưng không có cực đại hữu hạn trong
miền covariance xác định dương. Gradient ascent kiểm chứng normal dùng
eta=log(v), tránh bước cập nhật tạo v âm; backtracking chỉ nhận bước tăng
likelihood theo điều kiện Armijo. Thí nghiệm hội tụ sau 27 bước, sai số tham số
so công thức đóng khoảng 1.08e−7. Tỷ lệ RMSE mean theo 1/sqrt(n) được kiểm
tra qua 10.000 mẫu mỗi cỡ, không khẳng định từng mẫu riêng lẻ luôn tốt lên.

### MAP, tiên nghiệm liên hợp và bài ML

Posterior tỉ lệ likelihood×prior. Prior Beta(alpha,beta) và likelihood
Bernoulli theta^m(1−theta)^(n−m) tạo posterior Beta(alpha+m,beta+n−m).
Đó là liên hợp: posterior cùng họ, cập nhật chỉ hai tham số, không cần tích
phân số. MAP là mode posterior, MLE là cực đại likelihood; prior uniform
alpha=beta=1 cho cùng nghiệm khi n>0. Không được áp dụng công thức mode nội
miền khi một tham số posterior <=1. Với prior cố định và tỷ lệ thành công .6,
MAP Beta(4,4) từ .54545 ở n=5 đến .59940 ở n=1000, tiến về MLE=.6.

Gaussian likelihood cho hồi quy có noise variance sigma², Gaussian prior
w~N(0,tau²I) cho negative log posterior là SSE/(2sigma²)+||w||²/(2tau²).
Đạo hàm cho ridge MAP=(XᵀX+sigma²/tau² I)^−1Xᵀy. Bài E2 phạt cả intercept,
fit chỉ trên train; test không tham gia chọn prior. OLS=[1.06,1.98],
MAP≈[.96364,1.88571]; MSE test MAP lớn hơn OLS trên ví dụ này. Prior tạo
shrinkage, không tự động làm mọi tập test tốt hơn.

## Bổ sung 2026-11-23 — Tái sử dụng GD Chương 5

`gradient_ascent` nay chỉ là adapter: đưa f=-ell và grad(f)=-score vào
`gradient_descent_backtracking` của Chương5. Công thức cập nhật trở thành
theta_new=theta+alpha*score, đúng gradient ascent nhưng dùng chung vòng lặp
và Armijo của project. Lịch sử likelihood=-fs; giữ OptResult để truy vết
xs, gnorms, số vòng lặp, lý do dừng. Chuẩn dừng thống nhất là L2, thay cho
L-infinity của bản ban đầu. Không còn vòng lặp tối ưu riêng ở Chương6.

Bài ML bổ sung `regression_gradient_descent`: f=[SSE/sigma²+||w||²/tau²]/(2n).
Chia cả likelihood và prior cho n giữ nguyên nghiệm MAP; gradient là
Xᵀ(Xw-y)/(n*sigma²)+w/(n*tau²). Bỏ prior cho OLS/MLE. Không khởi tạo bằng
nghiệm đóng. Với x0=0: MLE hội tụ2 bước, sai số tham số2.22e−16; MAP hội tụ
13 bước, sai số3.60e−9. Đây là số đo thật của E2, không bảo đảm tốc độ cho
mọi dữ liệu. Nghiệm MLE chuẩn hội tụ27 bước, sai số1.08e−7.

Review tìm thấy import tuyệt đối `optim.*` không dùng được từ package gốc;
đã sửa import tương đối, giữ chế độ chạy script trực tiếp. Backtracking cũ
trả một alpha chưa được kiểm chứng khi hết max_bt; nay dừng không hội tụ,
không cập nhật điểm. Test có spy xác nhận gọi backend thật, kiểm tra từng
bước Armijo, gradient sai phân, quỹ đạo, iteration limit, overflow ở bước thử
và không sửa input. MLE normal/multivariate/categorical/Poisson/binomial/mũ
đều có đối chiếu số bằng backend dùng chung (multivariate score sai phân trong
test oracle).

## Bổ sung 2026-11-26 — Nghịch đảo dùng chung chương 1

`inverse_gj` chỉ kiểm tra dữ liệu bằng `_array(matrix, 2)` rồi gọi
`matrix_inverse_gauss_jordan` của chương 1. Vì vậy `ols_normal` vẫn tính
`(X.T @ X)^-1 @ X.T @ y`, còn `regression_map` nghịch đảo
`X.T @ X + sigma2/tau2 * I` bằng cùng backend. Không còn vòng khử riêng
ở chương 6. Giữ API ArrayLike số thực và lỗi ValueError; chương 1 có thể
hỗ trợ phức nhưng adapter chương 6 vẫn tuân thủ miền dữ liệu thực.
Pivot từng phần và ngưỡng `eps*n*max(abs(A))` được thực hiện tại chương 1.
Phương trình chuẩn vẫn bình phương số điều kiện, nên dùng thiết kế có điều
kiện tốt.

## Bổ sung 2026-11-26 — Gradient dùng chung chương 3

Chương 3 định nghĩa `linear_regression_gradient` cho SSE=||Xw-y||², trả
2Xᵀ(Xw-y). Adapter `ols_gradient` kiểm tra dữ liệu rồi chia kết quả đó
cho n, trả đúng gradient MSE. Không còn công thức gradient OLS riêng ở
chương 6. Việc nhân bản toàn bộ mẫu không đổi gradient MSE; đây là một
kiểm tra giúp phát hiện thiếu hoặc thừa hệ số n.

`regression_gradient_descent` giữ mục tiêu
f=[SSE/sigma²+||w||²/tau²]/(2n), do đó dùng
`ols_gradient/(2*sigma2) + w/(n*tau2)`. Cả likelihood và prior cùng chia
cho n nên nghiệm MAP vẫn là (XᵀX+sigma²/tau² I)^−1 Xᵀy. Sai phân trung tâm
kiểm tra gradient tại điểm chưa tối ưu để phát hiện sai hệ số, vì chỉ kiểm
tra nghiệm cuối không phân biệt được việc nhân toàn bộ mục tiêu với hằng số.

## Phản tư và phần sinh viên cần tự trình bày

Hai lỗi thật đã được giữ bằng chứng: đáp án test tính nhầm Σxy và nhánh MAP
cho Beta(1,.5). Lỗi đầu thuộc test, không phải estimator; oracle thư viện và
phép tính độc lập giúp phân biệt. Lỗi thứ hai cho thấy chỉ test các tham số
<1 hoặc >1 chưa đủ: cần trường hợp đúng bằng 1. Không bịa prompt sửa lỗi
hay coi các bước tự rà soát của trợ lý là prompt người dùng đã gửi.

Phiên bản ban đầu dùng các hàm phụ cục bộ. Chương 6 lần lượt tích hợp
gradient descent với tìm bước Armijo của chương 5 cho hồi quy Gaussian và
ước lượng số bằng gradient ascent, nghịch đảo Gauss–Jordan của chương 1
qua `inverse_gj`, rồi gradient SSE của chương 3. Hàm `ols_gradient` chia
gradient SSE cho số mẫu `n` để thu được gradient MSE. Kết quả kiểm thử
tích hợp được ghi trong [báo cáo kiểm chứng](test_report.md).

Sinh viên tự giải thích vì sao mất một bậc tự do khi ước lượng phương sai,
vì sao đổi thứ tự phân vị trong CI phương sai, vì sao gradient theo
log-variance có hạng −1/2, vì sao với prior đều thì MAP trùng MLE trong
ví dụ Beta–Bernoulli nhưng trung bình hậu nghiệm có thể khác, và vì sao
phương trình chuẩn nhạy với số điều kiện của ma trận thiết kế. Việc xác nhận
mức độ hiểu mã thuộc về sinh viên. Codex (GPT-6) hỗ trợ thực hiện. Phiên bản
Python, NumPy, SciPy và pytest dùng cho lần kiểm chứng ban đầu được ghi trong
[environment.json](evidence/environment.json).
