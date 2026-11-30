"""Kiểm thử cho module optim/descent.py (Gradient Descent bước cố định)."""
import json

import numpy as np

from optim.descent import (
    gradient_descent_backtracking,
    gradient_descent_diminishing,
    gradient_descent_fixed,
    gradient_descent_heavy_ball,
    gradient_descent_nesterov,
    newton_method,
    so_sanh_ba_kieu_buoc,
)
from optim.result import OptResult
from optim.test_functions import HAM_TONG_BINH_PHUONG


def test_backtracking_exhaustion_does_not_accept_an_unchecked_step():
    """Nếu hết ngân sách Armijo, giữ điểm cũ và báo không hội tụ."""
    result = gradient_descent_backtracking(
        lambda x: float(x[0]**2), [1.],
        grad=lambda x: 2*x, alpha0=10., max_bt=1,
    )
    assert not result.converged
    assert result.iters == 0
    np.testing.assert_array_equal(result.x, [1.])
    np.testing.assert_array_equal(result.fs, [1.])
    assert "Armijo" in result.message


def test_backtracking_rejects_invalid_budget():
    # Giữ tương thích với scripts/run_tests.py (gọi các test không tham số).
    for max_bt in (0, -1, 1.5):
        with np.testing.assert_raises(ValueError):
            gradient_descent_backtracking(lambda x: float(x[0]**2), [1.],
                                          grad=lambda x: 2*x, max_bt=max_bt)


def test_gd_buoc_co_dinh_hoi_tu_ham_toan_phuong():
    """GD bước cố định hội tụ về (0, 0) trên hàm x1^2 + x2^2."""
    kq = gradient_descent_fixed(
        HAM_TONG_BINH_PHUONG,
        x0=[3.0, -4.0],
        step_size=0.1,
        tol=1e-6,
        max_iter=1000,
    )
    assert isinstance(kq, OptResult)
    assert kq.method == "gd_fixed"
    assert kq.converged is True
    assert np.allclose(kq.x, [0.0, 0.0], atol=1e-5)
    assert kq.f < 1e-10
    assert kq.gnorms[-1] < 1e-6
    assert kq.xs.shape == (kq.iters + 1, 2)
    assert kq.fs.shape == (kq.iters + 1,)
    assert kq.gnorms.shape == (kq.iters + 1,)
    # Kiểm tra lịch sử bước JSON-serializable cho HTML
    assert '"ten_ham": "tong_binh_phuong"' in json.dumps(kq.extra, ensure_ascii=False)


def test_gd_ham_callable_tuy_chinh():
    """Hỗ trợ hàm callable (f, grad) cho f(x) = (x1 - 2)^2 + 3*(x2 + 1)^2."""
    def f(x):
        return float((x[0] - 2.0) ** 2 + 3.0 * (x[1] + 1.0) ** 2)

    def grad(x):
        return np.array([2.0 * (x[0] - 2.0), 6.0 * (x[1] + 1.0)], dtype=float)

    # mu = 2, L = 6 => alpha* = 2/(2+6) = 0.25 (hội tụ nhanh trong khoảng < 2/L = 1/3)
    kq = gradient_descent_fixed(f, x0=[0.0, 0.0], grad=grad, step_size=0.25, tol=1e-6, max_iter=200)
    assert kq.converged is True
    assert np.allclose(kq.x, [2.0, -1.0], atol=1e-5)


def test_gd_phan_ky_khi_buoc_qua_lon():
    """Khi alpha >= 2/L (vd alpha=2.0 với L=2 trên x1^2+x2^2), thuật toán không hội tụ."""
    kq = gradient_descent_fixed(
        HAM_TONG_BINH_PHUONG,
        x0=[1.0, 1.0],
        step_size=2.0,
        tol=1e-6,
        max_iter=50,
    )
    assert kq.converged is False


def test_gd_dung_ngay_tai_diem_dung():
    """Nếu x0 đã thỏa ||grad f(x0)|| < tol thì dừng ngay tại iters == 0."""
    kq = gradient_descent_fixed(
        HAM_TONG_BINH_PHUONG,
        x0=[0.0, 0.0],
        step_size=0.1,
        tol=1e-6,
    )
    assert kq.converged is True
    assert kq.iters == 0
    assert kq.xs.shape == (1, 2)


def test_gd_buoc_giam_dan_va_backtracking():
    """Kiểm tra bước giảm dần và backtracking hội tụ về cực tiểu."""
    kq_dim = gradient_descent_diminishing(
        HAM_TONG_BINH_PHUONG,
        x0=[3.0, -4.0],
        alpha0=0.5,
        tol=1e-6,
        max_iter=2000,
    )
    assert kq_dim.converged is True
    assert np.allclose(kq_dim.x, [0.0, 0.0], atol=1e-5)

    # Hàm xấu điều kiện: f(x) = x1^2 + 10*x2^2 (L=20 => bước cố định alpha=1.0 phân kỳ, nhưng backtracking hội tụ)
    kq_bt = gradient_descent_backtracking(
        lambda x: float(x[0] ** 2 + 10.0 * x[1] ** 2),
        x0=[3.0, 2.0],
        grad=lambda x: np.array([2.0 * x[0], 20.0 * x[1]], dtype=float),
        alpha0=1.0,
        tol=1e-6,
        max_iter=500,
    )
    assert kq_bt.converged is True
    assert np.allclose(kq_bt.x, [0.0, 0.0], atol=1e-5)


def test_so_sanh_ba_kieu_buoc_gd():
    """Bảng so sánh 3 kiểu bước GD phải trả về đủ 3 phương pháp và serialize được."""
    ss = so_sanh_ba_kieu_buoc()
    assert len(ss["bang_so_sanh"]) == 3
    assert [d["method"] for d in ss["bang_so_sanh"]] == ["gd_fixed", "gd_diminishing", "gd_backtracking"]
    assert all(d["converged"] for d in ss["bang_so_sanh"])
    assert '"method": "gd_fixed"' in json.dumps(ss["bang_so_sanh"], ensure_ascii=False)


def test_momentum_it_vong_lap_hon_gd_tren_ham_xau_dieu_kien():
    """Trên hàm toàn phương xấu điều kiện (kappa = 25), Heavy-ball và Nesterov ít vòng lặp hơn GD."""
    def f(x):
        return float(0.5 * (x[0] ** 2 + 25.0 * x[1] ** 2))

    def grad(x):
        return np.array([x[0], 25.0 * x[1]], dtype=float)

    x0 = [10.0, 2.0]
    kq_gd = gradient_descent_fixed(f, x0=x0, grad=grad, step_size=0.05, tol=1e-6, max_iter=1000)
    kq_hb = gradient_descent_heavy_ball(f, x0=x0, grad=grad, step_size=0.05, beta=0.7, tol=1e-6, max_iter=1000)
    kq_nag = gradient_descent_nesterov(f, x0=x0, grad=grad, step_size=0.05, beta=0.7, tol=1e-6, max_iter=1000)

    assert kq_gd.converged is True
    assert kq_hb.converged is True
    assert kq_nag.converged is True
    assert np.allclose(kq_hb.x, [0.0, 0.0], atol=1e-5)
    assert np.allclose(kq_nag.x, [0.0, 0.0], atol=1e-5)
    assert kq_hb.iters < kq_gd.iters
    assert kq_nag.iters < kq_gd.iters


def test_newton_mot_buoc_tren_ham_toan_phuong():
    """Newton hội tụ đúng sau 1 bước trên hàm toàn phương lồi chặt."""
    kq1 = newton_method(HAM_TONG_BINH_PHUONG, x0=[3.0, -4.0])
    assert kq1.converged is True
    assert kq1.iters == 1
    assert np.allclose(kq1.x, [0.0, 0.0], atol=1e-12)

    # Hàm toàn phương xấu điều kiện kappa = 25 cũng chỉ cần 1 bước Newton
    kq2 = newton_method(
        lambda x: float(0.5 * (x[0] ** 2 + 25.0 * x[1] ** 2)),
        x0=[10.0, 2.0],
        grad=lambda x: np.array([x[0], 25.0 * x[1]], dtype=float),
        hess=lambda x: np.array([[1.0, 0.0], [0.0, 25.0]], dtype=float),
    )
    assert kq2.converged is True
    assert kq2.iters == 1
    assert np.allclose(kq2.x, [0.0, 0.0], atol=1e-12)


def test_damped_newton_hoi_tu_khi_newton_thuan_phan_ky():
    """Trên f(x) = sqrt(1 + x^2) tại x0 = 2.0, Newton thuần phân kỳ còn Damped Newton hội tụ."""
    def f(x):
        return float(np.sqrt(1.0 + x[0] ** 2))

    def grad(x):
        return np.array([x[0] / np.sqrt(1.0 + x[0] ** 2)], dtype=float)

    def hess(x):
        return np.array([[(1.0 + x[0] ** 2) ** (-1.5)]], dtype=float)

    kq_thuan = newton_method(f, x0=[2.0], grad=grad, hess=hess, damped=False, max_iter=20)
    assert kq_thuan.converged is False

    kq_giam_chan = newton_method(f, x0=[2.0], grad=grad, hess=hess, damped=True, max_iter=30)
    assert kq_giam_chan.converged is True
    assert np.allclose(kq_giam_chan.x, [0.0], atol=1e-6)
