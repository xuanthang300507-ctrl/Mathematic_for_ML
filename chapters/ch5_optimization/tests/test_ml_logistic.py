"""Kiểm thử cho bài tự đặt Chương 5: Hồi quy Logistic L2 và LP 2 biến."""
import numpy as np

from optim.ml_logistic import (
    giai_bai_toan_logistic_l2,
    giai_bai_toan_lp_2_bien,
    logistic_l2_grad,
    logistic_l2_hess,
    logistic_l2_loss,
)


def test_logistic_l2_grad_va_hess_khop_sai_phan():
    """Kiểm tra gradient và Hessian giải tích khớp sai phân trung tâm."""
    X = np.array([[1.0, 0.5, -1.0], [1.0, -1.2, 0.8], [1.0, 2.0, 1.5]])
    y = np.array([1.0, 0.0, 1.0])
    w = np.array([0.2, -0.4, 0.7])
    lam = 0.15

    g = logistic_l2_grad(X, y, w, lam=lam)
    H = logistic_l2_hess(X, y, w, lam=lam)

    eps = 1e-6
    g_num = np.zeros_like(w)
    H_num = np.zeros_like(H)
    for i in range(len(w)):
        e = np.zeros_like(w)
        e[i] = eps
        g_num[i] = (logistic_l2_loss(X, y, w + e, lam) - logistic_l2_loss(X, y, w - e, lam)) / (2 * eps)
        H_num[:, i] = (logistic_l2_grad(X, y, w + e, lam) - logistic_l2_grad(X, y, w - e, lam)) / (2 * eps)

    assert np.allclose(g, g_num, atol=1e-7)
    assert np.allclose(H, H_num, atol=1e-6)


def test_logistic_l2_gd_newton_khop_scipy():
    """GD Backtracking và Newton hội tụ về cùng nghiệm với scipy.optimize.minimize."""
    kq = giai_bai_toan_logistic_l2(lam=0.1, tol=1e-8)
    assert kq["gd_converged"] is True
    assert kq["newton_converged"] is True
    assert kq["newton_iters"] < kq["gd_iters"]
    assert kq["sai_khac_gd_vs_scipy"] < 1e-5
    assert kq["sai_khac_newton_vs_scipy"] < 1e-6


def test_lp_2_bien_khop_nghiem_tay():
    """Bài tự đặt LP 2 biến cho đúng nghiệm giải tay (2, 2) và giá trị max = 10."""
    kq = giai_bai_toan_lp_2_bien()
    assert kq["kha_thi"] is True
    assert np.allclose(kq["x_opt"], [2.0, 2.0], atol=1e-7)
    assert np.isclose(kq["gia_tri_max"], 10.0, atol=1e-7)
