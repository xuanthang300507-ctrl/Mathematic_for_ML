"""Manual normal equations and chapter-local integration helpers."""

import numpy as np
from numpy.typing import ArrayLike

from .statistics import Array, _array


def inverse_gj(matrix: ArrayLike) -> Array:
    """Gauss-Jordan inverse A(n,n), partial pivoting; O(n³)/O(n²).

    Reduce [A|I] to [I|A^-1]. Reject pivots <= eps*n*max(abs(A)),
    so numerically singular inputs raise ValueError. No input mutation.
    This helper can be replaced by the verified Chapter 1 API later.
    """
    a = _array(matrix, 2)
    n = a.shape[0]
    if a.shape[1] != n:
        raise ValueError("Expected a square matrix")
    threshold = np.finfo(float).eps * n * np.max(np.abs(a))
    augmented = np.concatenate((a.copy(), np.eye(n)), axis=1)
    for col in range(n):
        pivot = col + int(np.argmax(np.abs(augmented[col:, col])))
        if abs(augmented[pivot, col]) <= threshold:
            raise ValueError("Singular or numerically singular matrix")
        augmented[[col, pivot]] = augmented[[pivot, col]]
        augmented[col] /= augmented[col, col]
        for row in range(n):
            if row != col:
                augmented[row] -= augmented[row, col] * augmented[col]
    return augmented[:, n:]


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
    Local analytical Chapter 3 helper; does not use automatic derivatives.
    """
    design, target = _xy(x, y)
    weights = _array(w)
    if weights.size != design.shape[1]:
        raise ValueError("w must have p entries")
    return 2 * design.T @ (design @ weights - target) / target.size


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
