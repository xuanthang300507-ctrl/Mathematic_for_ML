"""Bài tự đặt Chương 5: Ứng dụng ML (Hồi quy Logistic chính quy hoá L2) & LP 2 biến.

Cơ sở toán học (Hồi quy Logistic chính quy hoá L2):
    Cho dữ liệu (X, y) với X in R^(m x d), y in {0, 1}^m và hệ số phạt lam > 0:
    - Xác suất dự đoán: p_i = sigma(x_i^T w) = 1 / (1 + exp(-x_i^T w))
    - Hàm mất mát lồi chặt:
      L(w) = -(1/m) sum_i [y_i log(p_i) + (1 - y_i) log(1 - p_i)] + (lam / 2) ||w||_2^2
    - Gradient:
      grad L(w) = (1/m) X^T (p - y) + lam * w
    - Hessian (xác định dương do p_i(1 - p_i) >= 0 và lam > 0):
      H(w) = (1/m) X^T diag(p * (1 - p)) X + lam * I
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import ArrayLike
from scipy.optimize import minimize

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from optim.descent import gradient_descent_backtracking, newton_method
from optim.lp import check_feasible, solve_lp


def _sigmoid(z: np.ndarray) -> np.ndarray:
    """Tính hàm sigmoid ổn định số học tránh tràn exp."""
    z_clip = np.clip(z, -500.0, 500.0)
    return 1.0 / (1.0 + np.exp(-z_clip))


def logistic_l2_loss(X: ArrayLike, y: ArrayLike, w: ArrayLike, lam: float = 0.1) -> float:
    """Tính hàm mất mát hồi quy Logistic có chính quy hoá L2."""
    X_arr = np.asarray(X, dtype=float)
    y_arr = np.asarray(y, dtype=float).ravel()
    w_arr = np.asarray(w, dtype=float).ravel()
    if X_arr.ndim != 2 or X_arr.shape[0] != y_arr.shape[0] or X_arr.shape[1] != w_arr.shape[0]:
        raise ValueError("Kích thước X, y, w không tương thích.")
    if lam < 0:
        raise ValueError("Hệ số chính quy hoá lam phải >= 0.")

    z = X_arr @ w_arr
    # Dùng logaddexp để ổn định số học: log(1 + exp(z)) - y * z
    bce = float(np.mean(np.logaddexp(0.0, z) - y_arr * z))
    reg = 0.5 * lam * float(np.dot(w_arr, w_arr))
    return bce + reg


def logistic_l2_grad(X: ArrayLike, y: ArrayLike, w: ArrayLike, lam: float = 0.1) -> np.ndarray:
    """Tính gradient của hàm mất mát hồi quy Logistic L2."""
    X_arr = np.asarray(X, dtype=float)
    y_arr = np.asarray(y, dtype=float).ravel()
    w_arr = np.asarray(w, dtype=float).ravel()
    m = X_arr.shape[0]
    p = _sigmoid(X_arr @ w_arr)
    return (X_arr.T @ (p - y_arr)) / m + lam * w_arr


def logistic_l2_hess(X: ArrayLike, y: ArrayLike, w: ArrayLike, lam: float = 0.1) -> np.ndarray:
    """Tính ma trận Hessian của hàm mất mát hồi quy Logistic L2."""
    X_arr = np.asarray(X, dtype=float)
    w_arr = np.asarray(w, dtype=float).ravel()
    m, d = X_arr.shape
    p = _sigmoid(X_arr @ w_arr)
    weights = p * (1.0 - p)
    weighted_X = X_arr * weights[:, None]
    return (X_arr.T @ weighted_X) / m + lam * np.eye(d, dtype=float)


def giai_bai_toan_logistic_l2(
    X: ArrayLike | None = None,
    y: ArrayLike | None = None,
    lam: float = 0.1,
    tol: float = 1e-8,
) -> dict[str, Any]:
    """Huấn luyện hồi quy Logistic L2 bằng GD Backtracking và Newton, đối chiếu scipy.optimize.minimize."""
    if X is None or y is None:
        # Bộ dữ liệu mẫu 2D phân tách được (8 điểm, thêm cột bias = 1)
        X_arr = np.array(
            [
                [1.0, -2.0, -1.0],
                [1.0, -1.5, -0.5],
                [1.0, -1.0, -1.5],
                [1.0, -0.5, -1.0],
                [1.0, 1.0, 1.5],
                [1.0, 1.5, 0.5],
                [1.0, 2.0, 1.0],
                [1.0, 0.8, 1.2],
            ],
            dtype=float,
        )
        y_arr = np.array([0.0, 0.0, 0.0, 0.0, 1.0, 1.0, 1.0, 1.0], dtype=float)
    else:
        X_arr = np.asarray(X, dtype=float)
        y_arr = np.asarray(y, dtype=float).ravel()

    d = X_arr.shape[1]
    w0 = np.zeros(d, dtype=float)

    f_fn = lambda w: logistic_l2_loss(X_arr, y_arr, w, lam=lam)
    g_fn = lambda w: logistic_l2_grad(X_arr, y_arr, w, lam=lam)
    h_fn = lambda w: logistic_l2_hess(X_arr, y_arr, w, lam=lam)

    kq_gd = gradient_descent_backtracking(f_fn, x0=w0, grad=g_fn, alpha0=1.0, tol=tol, max_iter=2000)
    kq_newton = newton_method(f_fn, x0=w0, grad=g_fn, hess=h_fn, damped=True, tol=tol, max_iter=100)
    kq_scipy = minimize(f_fn, w0, jac=g_fn, hess=h_fn, method="Newton-CG", tol=tol)

    w_ref = np.asarray(kq_scipy.x, dtype=float)
    sai_khac_gd = float(np.linalg.norm(kq_gd.x - w_ref))
    sai_khac_newton = float(np.linalg.norm(kq_newton.x - w_ref))

    return {
        "lam": lam,
        "gd_iters": kq_gd.iters,
        "gd_converged": kq_gd.converged,
        "gd_w": [float(v) for v in kq_gd.x],
        "gd_loss": float(kq_gd.f),
        "gd_fs": [float(v) for v in kq_gd.fs],
        "newton_iters": kq_newton.iters,
        "newton_converged": kq_newton.converged,
        "newton_w": [float(v) for v in kq_newton.x],
        "newton_loss": float(kq_newton.f),
        "newton_fs": [float(v) for v in kq_newton.fs],
        "scipy_w": [float(v) for v in w_ref],
        "scipy_loss": float(kq_scipy.fun),
        "sai_khac_gd_vs_scipy": sai_khac_gd,
        "sai_khac_newton_vs_scipy": sai_khac_newton,
    }


def giai_bai_toan_lp_2_bien() -> dict[str, Any]:
    """Bài tự đặt cơ bản: LP 2 biến max 3x1 + 2x2 <=> min -3x1 - 2x2.

    Ràng buộc:
        x1 + x2 <= 4
        2x1 + x2 <= 6
        x1 >= 0, x2 >= 0
    Nghiệm giải tay: giao điểm x1 + x2 = 4 và 2x1 + x2 = 6 => x* = (2, 2), f_max = 10.
    """
    c = np.array([-3.0, -2.0])
    A_ub = np.array([[1.0, 1.0], [2.0, 1.0]])
    b_ub = np.array([4.0, 6.0])
    kq = solve_lp(c=c, A_ub=A_ub, b_ub=b_ub, bounds=(0.0, None), solver="scipy")
    x_opt = np.asarray(kq["x"], dtype=float)
    kt = check_feasible(x_opt, A_ub=A_ub, b_ub=b_ub, bounds=(0.0, None))
    return {
        "x_opt": [float(v) for v in x_opt],
        "gia_tri_max": float(-kq["gia_tri_toi_uu"]),
        "kha_thi": bool(kt["kha_thi"]),
    }
