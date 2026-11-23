"""Small chapter-local gradient ascent helper; Chapter 5 is not yet present."""

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from numpy.typing import ArrayLike

from .statistics import Array, _array


@dataclass(frozen=True)
class AscentResult:
    """Parameters, objective history, convergence status and iterations."""

    parameters: Array
    history: Array
    converged: bool
    iterations: int


def gradient_ascent(
    objective: Callable[[Array], float], gradient: Callable[[Array], Array],
    initial: ArrayLike, step: float = 1.0, tolerance: float = 1e-8,
    max_iterations: int = 10000,
) -> AscentResult:
    """Maximize differentiable objective by ascent with Armijo backtracking.

    initial(p,) finite; g(p,), objective scalar, never mutate initial.
    step,tolerance positive finite; max_iterations integer>0, else ValueError.
    Stop at ||g||inf<=tolerance; record nonconvergence on iteration/line-search
    exhaustion. Per iteration O(cost(f,g)+p), history O(iterations+p).
    No global-optimum guarantee for nonconcave objectives.
    """
    point = _array(initial).copy()
    if (not np.isfinite([step, tolerance]).all() or min(step, tolerance) <= 0
            or not isinstance(max_iterations, (int, np.integer))
            or max_iterations <= 0):
        raise ValueError("Invalid optimizer settings")
    value = float(objective(point))
    if not np.isfinite(value):
        raise ValueError("Initial objective must be finite")
    history = [value]
    for _ in range(max_iterations):
        direction = _array(gradient(point))
        if direction.shape != point.shape:
            raise ValueError("Gradient dimension mismatch")
        if np.max(np.abs(direction)) <= tolerance:
            return AscentResult(point, np.array(history), True, len(history)-1)
        learning_rate = step
        for _ in range(60):
            candidate = point + learning_rate*direction
            next_value = float(objective(candidate))
            if (np.isfinite(next_value)
                    and next_value >= value + 1e-4*learning_rate*np.sum(direction**2)):
                break
            learning_rate *= 0.5
        else:
            return AscentResult(point, np.array(history), False, len(history)-1)
        point, value = candidate, next_value
        history.append(value)
    direction = _array(gradient(point))
    return AscentResult(point, np.array(history),
                        bool(np.max(np.abs(direction)) <= tolerance), len(history)-1)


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
