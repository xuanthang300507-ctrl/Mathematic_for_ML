"""Regression reusing Chapter 1 inversion, Chapter 3 gradients and Chapter 5 GD."""

import numpy as np
from numpy.typing import ArrayLike

from chapters.ch1_linear_algebra.src import matrix_inverse_gauss_jordan as ch1_inverse
from chapters.ch3_matrix_calculus.src import chapter3_matrix_calculus as ch3_calculus
from chapters.ch5_optimization.optim.result import OptResult

from .statistics import Array, _array
from .optimization import gradient_descent


def inverse_gj(matrix: ArrayLike) -> Array:
    """Adapt Chapter 1 Gauss-Jordan to finite real ArrayLike A(n,n).

    Reduce [A|I] to [I|A^-1]. Reject pivots <= eps*n*max(abs(A)),
    so numerically singular inputs raise ValueError. No input mutation.
    Validation retains the Chapter 6 real-data contract; elimination is
    delegated to Chapter 1. Time O(n³), storage O(n²).
    """
    return ch1_inverse.matrix_inverse_gauss_jordan(_array(matrix, 2))


def _xy(x: ArrayLike, y: ArrayLike) -> tuple[Array, Array]:
    design, target = _array(x, 2), _array(y)
    if design.shape[0] != target.size:
        raise ValueError("X and y must have matching sample counts")
    return design, target


def ols_line(x: ArrayLike, y: ArrayLike) -> Array:
    """Return [intercept,slope] for x(n,),y(n,); O(n) time/storage.

    b=sum((x-xbar)*(y-ybar))/sum((x-xbar)**2), a=ybar-b*xbar.
    Invalid shapes or constant x raise ValueError. Input is unchanged.
    """
    a, b = _array(x), _array(y)
    if a.shape != b.shape:
        raise ValueError("x and y must match")
    xm, ym = np.sum(a)/a.size, np.sum(b)/b.size
    denominator = np.sum((a-xm)**2)
    if denominator == 0:
        raise ValueError("Constant predictor has no unique OLS slope")
    slope = np.sum((a-xm)*(b-ym)) / denominator
    return np.array([ym-slope*xm, slope])


def ols_normal(x: ArrayLike, y: ArrayLike) -> Array:
    """Return OLS w(p,)=(X.T X)^-1 X.T y, X(n,p); O(np²+p³).

    Include an intercept column explicitly if desired. Requires full column
    rank, n>=p; rejects invalid/singular input with ValueError. Normal
    equations square the condition number; use only well-scaled designs.
    """
    design, target = _xy(x, y)
    if design.shape[0] < design.shape[1]:
        raise ValueError("Need n >= p")
    return inverse_gj(design.T @ design) @ design.T @ target


def polynomial_design(x: ArrayLike, degree: int) -> Array:
    """Return X(n,degree+1) with X[i,j]=x[i]**j, O(n*degree).

    x(n,) real finite; degree integer>=0, otherwise ValueError.
    High powers may be ill-conditioned; this is not an orthogonal basis.
    """
    a = _array(x)
    if not isinstance(degree, (int, np.integer)) or degree < 0:
        raise ValueError("degree must be a nonnegative integer")
    return a[:, None] ** np.arange(degree + 1)


def ols_gradient(x: ArrayLike, y: ArrayLike, w: ArrayLike) -> Array:
    """MSE gradient 2*X.T@(Xw-y)/n, shape(p,), O(np) time.

    X(n,p), y(n,), w(p,) finite real; invalid dimensions raise ValueError.
    Chapter 3 returns the SSE gradient; divide by n to obtain the MSE
    gradient. This adapter keeps Chapter 6 validation and normalization.
    """
    design, target = _xy(x, y)
    weights = _array(w)
    if weights.size != design.shape[1]:
        raise ValueError("w must have p entries")
    return ch3_calculus.linear_regression_gradient(design, target, weights) / target.size


def regression_map(
    x: ArrayLike, y: ArrayLike, sigma2: float = 1, tau2: float = 2,
) -> Array:
    """Gaussian regression MAP w=(X.T X+sigma²/tau² I)^-1 X.T y.

    X(n,p),y(n,), known noise/prior variances positive finite; zero-mean
    isotropic prior penalizes ALL weights including intercept. O(np²+p³).
    Raises ValueError on invalid inputs; no training/test leakage.
    """
    design, target = _xy(x, y)
    if not np.isfinite([sigma2, tau2]).all() or min(sigma2, tau2) <= 0:
        raise ValueError("Variances must be positive finite")
    gram = design.T @ design + sigma2/tau2 * np.eye(design.shape[1])
    return inverse_gj(gram) @ design.T @ target


def regression_gradient_descent(
    x: ArrayLike, y: ArrayLike, sigma2: float = 1,
    tau2: float | None = None, initial: ArrayLike | None = None,
    tolerance: float = 1e-8, max_iterations: int = 10000,
) -> OptResult:
    """Hồi quy MLE/MAP bằng GD Armijo Chương5; không dùng nghiệm đóng.

    X(n,p), y(n,), initial(p,) mặc định zero; sigma2>0, tau2>0 nếu có prior.
    f=[SSE/sigma2+||w||²/tau2]/(2n); gradient=X.T@(Xw-y)/(n*sigma2)
    +w/(n*tau2). tau2=None cho OLS/MLE; prior phạt cả intercept.
    Trả OptResult, dừng theo chuẩn L2 gradient, không sửa dữ liệu.
    ValueError nếu shape, variance hoặc settings sai. O(k*np) thời gian,
    O(np+k*p) bộ nhớ. Hội tụ chậm nếu X kém điều kiện; nghiệm OLS chỉ
    duy nhất khi X có hạng cột đầy đủ, MAP hữu hạn tau2 cho nghiệm duy nhất.
    """
    design, target = _xy(x, y)
    if not np.isfinite(sigma2) or sigma2 <= 0:
        raise ValueError("sigma2 must be positive finite")
    if tau2 is not None and (not np.isfinite(tau2) or tau2 <= 0):
        raise ValueError("tau2 must be positive finite")
    point = np.zeros(design.shape[1]) if initial is None else _array(initial)
    if point.size != design.shape[1]:
        raise ValueError("initial must have p entries")
    penalty = 0.0 if tau2 is None else 1.0 / tau2
    n = target.size

    def objective(w: Array) -> float:
        residual = design @ w - target
        return float((np.sum(residual**2)/sigma2 + penalty*np.sum(w**2))/(2*n))

    def gradient(w: Array) -> Array:
        return (ols_gradient(design, target, w)/(2*sigma2) + penalty*w/n)

    return gradient_descent(objective, gradient, point, tolerance=tolerance,
                            max_iterations=max_iterations)
