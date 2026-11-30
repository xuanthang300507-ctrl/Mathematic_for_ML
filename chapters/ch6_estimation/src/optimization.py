"""Ước lượng số bằng Gradient Descent tái sử dụng trực tiếp từ Chương 5."""

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from numpy.typing import ArrayLike

from chapters.ch5_optimization.optim import descent as ch5_descent
from chapters.ch5_optimization.optim.result import OptResult

from .statistics import Array, _array


@dataclass(frozen=True)
class AscentResult:
    """Parameters, objective history, convergence status and iterations."""

    parameters: Array
    history: Array
    converged: bool
    iterations: int
    descent_result: OptResult


def gradient_descent(
    objective: Callable[[Array], float], gradient: Callable[[Array], Array],
    initial: ArrayLike, step: float = 1.0, tolerance: float = 1e-8,
    max_iterations: int = 10000,
) -> OptResult:
    """Gọi GD Armijo Chương5 cho f:R^p->R, grad:R^p->R^p.

    initial(p,) hữu hạn; step,tolerance>0 hữu hạn, max_iterations nguyên>0.
    Trả OptResult gốc, gồm x, xs, fs, gnorms và trạng thái hội tụ L2<tol.
    ValueError nếu cấu hình, objective đầu hoặc gradient sai miền/shape.
    Không sửa initial. Chi phí mỗi vòng O(cost(f,grad)+p); lưu O(k*p).
    Chỉ bảo đảm cực tiểu toàn cục khi bài toán có các giả định phù hợp.
    """
    point = _array(initial).copy()
    if (not np.isfinite([step, tolerance]).all() or min(step, tolerance) <= 0
            or not isinstance(max_iterations, (int, np.integer))
            or max_iterations <= 0):
        raise ValueError("Invalid optimizer settings")

    def checked_objective(p: Array) -> float:
        value = np.asarray(objective(p))
        if value.ndim != 0 or np.iscomplexobj(value):
            raise ValueError("Objective must be a real scalar")
        return float(value)

    def checked_gradient(p: Array) -> Array:
        direction = _array(gradient(p))
        if direction.shape != point.shape:
            raise ValueError("Gradient dimension mismatch")
        return direction

    if not np.isfinite(checked_objective(point)):
        raise ValueError("Initial objective must be finite")
    checked_gradient(point)
    return ch5_descent.gradient_descent_backtracking(
        checked_objective, point, grad=checked_gradient, alpha0=step,
        tol=tolerance, max_iter=max_iterations, max_bt=60,
    )


def gradient_ascent(
    objective: Callable[[Array], float], gradient: Callable[[Array], Array],
    initial: ArrayLike, step: float = 1.0, tolerance: float = 1e-8,
    max_iterations: int = 10000,
) -> AscentResult:
    """Cực đại ell bằng GD Chương5 trên f=-ell, grad(f)=-score.

    initial(p,), cấu hình và ValueError như gradient_descent; không có vòng
    lặp tối ưu cục bộ. Trả AscentResult với history=-OptResult.fs và giữ
    descent_result gốc để xem xs/gnorms/message. Dừng ||score||2<tol;
    thời gian O(k*cost(f,grad)), bộ nhớ O(k*p), không bảo đảm global maximum.
    """
    result = gradient_descent(
        lambda p: -np.asarray(objective(p)),
        lambda p: -_array(gradient(p)), initial,
        step=step, tolerance=tolerance, max_iterations=max_iterations,
    )
    return AscentResult(result.x, -result.fs, result.converged,
                        result.iters, result)


def normal_log_likelihood(x: ArrayLike, parameters: ArrayLike) -> float:
    """Mean normal log likelihood at [mu,log_variance], x(n,); O(n).

    -0.5*(log(2*pi)+eta+mean((x-mu)²)*exp(-eta)).
    Invalid arrays/parameter shape raise ValueError. Extreme log variances
    may return -inf, allowing the optimizer to reject the proposed step.
    """
    a, p = _array(x), _array(parameters)
    if p.size != 2:
        raise ValueError("Expected [mu,log_variance]")
    with np.errstate(over="ignore", invalid="ignore"):
        return float(-0.5*(np.log(2*np.pi)+p[1]
                           + np.sum((a-p[0])**2)/a.size*np.exp(-p[1])))


def normal_score(x: ArrayLike, parameters: ArrayLike) -> Array:
    """Gradient of mean log likelihood in [mu,log_variance]; O(n).

    g=[mean(x-mu)/v, -1/2+mean((x-mu)²)/(2v)].
    x(n,), parameters(2,) finite; invalid shape raises ValueError.
    Extreme eta may overflow; choose finite, moderate initial parameters.
    """
    a, p = _array(x), _array(parameters)
    if p.size != 2:
        raise ValueError("Expected [mu,log_variance]")
    residual = a-p[0]
    precision = np.exp(-p[1])
    return np.array([np.sum(residual)/a.size*precision,
                     -0.5+0.5*np.sum(residual**2)/a.size*precision])
