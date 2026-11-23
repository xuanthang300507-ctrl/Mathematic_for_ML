"""Confidence intervals; SciPy supplies quantiles, not interval estimators."""

import numpy as np
from scipy.stats import chi2, norm, t
from numpy.typing import ArrayLike

from .statistics import _array, sample_summary


def _settings(confidence: float, side: str) -> float:
    if not 0 < confidence < 1 or side not in ("two-sided", "lower", "upper"):
        raise ValueError("Invalid confidence or side")
    return (1 + confidence) / 2 if side == "two-sided" else confidence


def _interval(center: float, radius: float, side: str) -> tuple[float, float]:
    return (
        center - radius if side != "upper" else -np.inf,
        center + radius if side != "lower" else np.inf,
    )


def mean_interval(
    x: ArrayLike, confidence: float = 0.95, side: str = "two-sided",
    sigma: float | None = None,
) -> tuple[float, float]:
    """CI xbar +/- q*SE for iid normal x(n,), O(n) time/storage.

    Known sigma>0: norm quantile, SE=sigma/sqrt(n); unknown: t(n-1),
    SE=s/sqrt(n), n>=2. side lower/upper returns a one-sided bound.
    Invalid data/settings raise ValueError. Degenerate unknown s returns
    zero width; normal-model coverage assumes a strictly positive variance.
    """
    q = _settings(confidence, side)
    a = _array(x)
    if sigma is None:
        s = sample_summary(a)
        radius = float(t.ppf(q, a.size - 1) * s["std"] / np.sqrt(a.size))
    else:
        if not np.isfinite(sigma) or sigma <= 0:
            raise ValueError("sigma must be positive and finite")
        radius = float(norm.ppf(q) * sigma / np.sqrt(a.size))
    return _interval(float(np.sum(a) / a.size), radius, side)


def variance_interval(
    x: ArrayLike, confidence: float = 0.95, side: str = "two-sided",
) -> tuple[float, float]:
    """Chi-square CI for iid normal variance, x(n,), n>=2; O(n).

    (n-1)s²/sigma² ~ chi²(n-1). Return [L,U], [L,inf], or [0,U].
    Raises ValueError for invalid input/settings. Exact coverage requires
    normality and positive population variance.
    """
    q = _settings(confidence, side)
    s = sample_summary(x)
    df = s["n"] - 1
    total = df * s["variance"]
    lower = float(total / chi2.ppf(q, df)) if side != "upper" else 0.0
    upper = float(total / chi2.ppf(1 - q, df)) if side != "lower" else np.inf
    return lower, upper


def proportion_interval(
    successes: int, n: int, confidence: float = 0.95,
    side: str = "two-sided",
) -> tuple[float, float]:
    """Wilson score CI from integer 0<=successes<=n, n>0; O(1).

    Solve (phat-p)² <= z²*p*(1-p)/n with z=normal quantile.
    One-sided intervals end at 0 or 1. Approximate coverage for iid
    Bernoulli trials; remains nonzero width for all successes/failures.
    Invalid counts/settings raise ValueError.
    """
    q = _settings(confidence, side)
    if (not isinstance(n, (int, np.integer)) or n <= 0
            or not isinstance(successes, (int, np.integer))
            or not 0 <= successes <= n):
        raise ValueError("Expected integers 0 <= successes <= n, n > 0")
    z = float(norm.ppf(q))
    phat = successes / n
    denominator = 1 + z*z / n
    center = (phat + z*z / (2*n)) / denominator
    radius = z * np.sqrt(phat*(1-phat)/n + z*z/(4*n*n)) / denominator
    return (
        max(0.0, float(center - radius)) if side != "upper" else 0.0,
        min(1.0, float(center + radius)) if side != "lower" else 1.0,
    )
