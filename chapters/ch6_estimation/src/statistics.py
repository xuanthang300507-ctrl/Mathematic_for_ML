"""Sample moments using centered sums, never library estimator shortcuts."""

import numpy as np
from numpy.typing import ArrayLike, NDArray

Array = NDArray[np.float64]


def _array(x: ArrayLike, ndim: int = 1) -> Array:
    """Validate a nonempty finite real array without mutating the input."""
    if np.iscomplexobj(x):
        raise ValueError("Expected real data")
    a = np.asarray(x, dtype=float)
    if a.ndim != ndim or 0 in a.shape or not np.all(np.isfinite(a)):
        raise ValueError("Expected nonempty finite data of the specified dimension")
    return a


def _ddof(ddof: int, n: int) -> None:
    if ddof not in (0, 1) or n <= ddof:
        raise ValueError("ddof must be 0 or 1 and n > ddof")


def sample_summary(x: ArrayLike, ddof: int = 1) -> dict[str, float | int]:
    """Return n, mean, variance, std for real x(n,); O(n) time/storage.

    Variance = sum((x-xbar)**2)/(n-ddof). Raises ValueError on invalid
    data or n<=ddof. Centered sums avoid cancellation in E[X²]-E[X]².
    """
    a = _array(x)
    _ddof(ddof, a.size)
    mean = float(np.sum(a) / a.size)
    variance = float(np.sum((a - mean) ** 2) / (a.size - ddof))
    return dict(n=a.size, mean=mean, variance=variance, std=variance**0.5)


def frequency_table(x: ArrayLike) -> tuple[Array, NDArray[np.int64], Array]:
    """Return sorted values, integer counts and relative frequencies of x(n,).

    Uses sorting O(n log n), O(n) storage. Invalid data raise ValueError.
    Counts/n are the empirical categorical probabilities.
    """
    a = _array(x)
    values, counts = np.unique(a, return_counts=True)
    return values, counts, counts / a.size


def frequency_summary(
    values: ArrayLike, counts: ArrayLike, ddof: int = 1,
) -> dict[str, float | int]:
    """Weighted moments of values(k,) and integer counts(k,); O(k).

    mean=sum(c*v)/n, variance=sum(c*(v-mean)**2)/(n-ddof).
    Counts must be nonnegative integers and n>ddof, else ValueError.
    """
    v, c = _array(values), _array(counts)
    if v.shape != c.shape or np.any(c < 0) or np.any(c != np.floor(c)):
        raise ValueError("Counts must be matching nonnegative integers")
    n = int(np.sum(c))
    _ddof(ddof, n)
    mean = float(np.sum(v * c) / n)
    variance = float(np.sum(c * (v - mean) ** 2) / (n - ddof))
    return dict(n=n, mean=mean, variance=variance, std=variance**0.5)


def grouped_summary(
    edges: ArrayLike, counts: ArrayLike, ddof: int = 1,
) -> dict[str, float | int]:
    """Approximate moments using interval midpoints; O(k) time/storage.

    edges(k+1,) must increase strictly and match counts(k,), else ValueError.
    The midpoint assumption cannot recover within-bin variance.
    """
    e, c = _array(edges), _array(counts)
    if e.size != c.size + 1 or np.any(np.diff(e) <= 0):
        raise ValueError("Expected k+1 increasing edges for k counts")
    return frequency_summary(e[:-1] + np.diff(e) / 2, c, ddof)


def vector_summary(x: ArrayLike, ddof: int = 1) -> tuple[Array, Array]:
    """Mean(p,) and covariance(p,p) of rows x(n,p), O(np²) time.

    covariance=(x-mean).T@(x-mean)/(n-ddof); O(np+p²) storage.
    Finite real data, ddof in {0,1}, n>ddof required; otherwise ValueError.
    Singular covariance is returned as a legitimate sample moment.
    """
    a = _array(x, 2)
    _ddof(ddof, a.shape[0])
    mean = np.sum(a, axis=0) / a.shape[0]
    centered = a - mean
    return mean, centered.T @ centered / (a.shape[0] - ddof)
