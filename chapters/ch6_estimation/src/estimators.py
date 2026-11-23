"""Closed-form MLE and conjugate Beta-Bernoulli MAP estimators."""

import numpy as np
from numpy.typing import ArrayLike

from .statistics import Array, _array, sample_summary, vector_summary


def normal_mle(x: ArrayLike) -> tuple[float, float]:
    """Normal moments (mu,var0) from x(n,); O(n) time/storage.

    mu=sum(x)/n, var=sum((x-mu)**2)/n. Invalid input raises ValueError.
    Zero variance is a degenerate limit, not a finite density MLE for var>0.
    """
    s = sample_summary(x, ddof=0)
    return float(s["mean"]), float(s["variance"])


def multivariate_normal_mle(x: ArrayLike) -> tuple[Array, Array]:
    """Mean(p,), covariance(p,p) with divisor n for x(n,p); O(np²).

    Uses centered outer products. Invalid input raises ValueError.
    Singular covariance is a moment estimate: no finite maximum exists
    over positive-definite covariance matrices in that case.
    """
    return vector_summary(x, ddof=0)


def categorical_mle(labels: ArrayLike, categories: int) -> Array:
    """Return p(k,)=counts/n, preserving absent categories; O(n+k).

    Labels(n,) must be integers in [0,k), categories=k positive integer.
    Invalid inputs raise ValueError. Empty data have no unique MLE.
    """
    a = _array(labels)
    if (not isinstance(categories, (int, np.integer)) or categories < 1
            or np.any(a != np.floor(a)) or np.any(a < 0)
            or np.any(a >= categories)):
        raise ValueError("Expected integer labels in [0,categories)")
    return np.bincount(a.astype(int), minlength=categories) / a.size


def poisson_mle(x: ArrayLike) -> float:
    """Poisson rate=sum(x)/n for integer counts x(n,)>=0; O(n).

    Zero rate is a valid boundary maximum. Invalid input raises ValueError.
    """
    a = _array(x)
    if np.any(a < 0) or np.any(a != np.floor(a)):
        raise ValueError("Poisson observations must be nonnegative integers")
    return float(np.sum(a)/a.size)


def binomial_mle(x: ArrayLike, trials: int) -> float:
    """Estimate p=sum(x)/(n*trials), integer x(n,) in [0,trials]; O(n).

    trials must be a positive integer, else ValueError. Includes p=0,1.
    """
    a = _array(x)
    if (not isinstance(trials, (int, np.integer)) or trials < 1
            or np.any(a < 0) or np.any(a > trials)
            or np.any(a != np.floor(a))):
        raise ValueError("Invalid binomial observations/trials")
    return float(np.sum(a)/(a.size*trials))


def exponential_mle(x: ArrayLike) -> float:
    """Exponential rate=n/sum(x), x(n,)>=0 with positive sum; O(n).

    Negative or all-zero data raise ValueError (all-zero gives unbounded
    likelihood as rate tends to infinity). Invalid arrays raise ValueError.
    """
    a = _array(x)
    total = float(np.sum(a))
    if np.any(a < 0) or total <= 0:
        raise ValueError("Expected nonnegative data with positive total")
    return a.size/total


def beta_bernoulli_map(
    successes: int, n: int, alpha: float = 1, beta: float = 1,
) -> tuple[float, ...]:
    """Posterior modes for Beta(alpha+m,beta+n-m); O(1).

    Integer 0<=m<=n, n>=0; positive finite alpha,beta, else ValueError.
    Interior mode (A-1)/(A+B-2) only if A,B>1. Boundary maxima are
    returned explicitly; (0,1) means two boundary modes when A,B<1,
    or the endpoints of the entire mode interval when A=B=1 (uniform).
    """
    if (not isinstance(n, (int, np.integer)) or n < 0
            or not isinstance(successes, (int, np.integer))
            or not 0 <= successes <= n
            or not np.isfinite([alpha, beta]).all() or min(alpha, beta) <= 0):
        raise ValueError("Invalid counts or Beta parameters")
    a, b = alpha+successes, beta+n-successes
    if a > 1 and b > 1:
        return ((a-1)/(a+b-2),)
    if (a < 1 and b < 1) or (a == 1 and b == 1):
        return (0.0, 1.0)
    return (0.0,) if a <= 1 and b >= 1 else (1.0,)
