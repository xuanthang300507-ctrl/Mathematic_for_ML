# Phân tích toán học và phản tư — Chương 6

## Công thức và cách mã hóa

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

## MAP, tiên nghiệm liên hợp và bài ML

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

## Phản tư và phần sinh viên cần tự trình bày

Hai lỗi thật đã được giữ bằng chứng: đáp án test tính nhầm Σxy và nhánh MAP
cho Beta(1,.5). Lỗi đầu thuộc test, không phải estimator; oracle thư viện và
phép tính độc lập giúp phân biệt. Lỗi thứ hai cho thấy chỉ test các tham số
<1 hoặc >1 chưa đủ: cần trường hợp đúng bằng 1. Không bịa prompt sửa lỗi
hay coi các bước tự rà soát của trợ lý là prompt người dùng đã gửi.

Các hàm chương 1/3/5 chưa tồn tại nên dùng helper cục bộ; cần tích hợp lại khi
API các chương đó sẵn sàng. Sinh viên tự giải thích: vì sao mất một bậc tự do;
vì sao đổi thứ tự phân vị trong CI phương sai; vì sao gradient theo log-variance
có hạng −1/2; vì sao prior uniform trùng MLE nhưng posterior mean có thể khác;
vì sao normal equations nhạy với điều kiện. Phần hiểu mã cá nhân chưa được
trợ lý xác nhận thay sinh viên. Công cụ hỗ trợ: Codex (GPT-6); kiểm chứng thực
tế bằng Python/NumPy/SciPy/pytest, phiên bản nằm trong environment.json.
