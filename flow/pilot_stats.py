"""Small from-scratch sample-statistics implementation for the Vibe Coding pilot."""

from __future__ import annotations

import numpy as np


def _as_finite_sample(values: np.ndarray) -> np.ndarray:
    """Validate a finite, non-empty one-dimensional real sample and return a copy."""
    source = np.asarray(values)
    if np.iscomplexobj(source):
        raise ValueError("values must contain real numbers.")
    data = np.array(source, dtype=np.float64, copy=True)
    if data.ndim != 1:
        raise ValueError("values must be a one-dimensional array.")
    if data.size == 0:
        raise ValueError("values must not be empty.")
    if not np.all(np.isfinite(data)):
        raise ValueError("values must contain only finite numbers.")
    return data


def mean(values: np.ndarray) -> float:
    """Compute x̄ = (1/n) Σᵢ xᵢ for a finite, non-empty 1D sample.

    Args:
        values: One-dimensional array of finite real observations.

    Returns:
        The arithmetic mean as a Python float.

    Raises:
        ValueError: If values is empty, not 1D, or contains non-finite values.

    Complexity:
        O(n) time and O(n) auxiliary space for validation and copying.
    """
    data = _as_finite_sample(values)
    total = 0.0
    for value in data:
        total += float(value)
    return total / data.size


def variance(values: np.ndarray, ddof: int = 0) -> float:
    """Compute Σᵢ(xᵢ - x̄)² / (n - ddof), with 0 <= ddof < n.

    Args:
        values: One-dimensional array of finite real observations.
        ddof: Degrees-of-freedom correction; 0 gives population variance
            and 1 gives the unbiased sample variance.

    Returns:
        The variance as a Python float.

    Raises:
        ValueError: If values is empty, not 1D, or non-finite, or if ddof is
            not an integer satisfying 0 <= ddof < sample size.

    Complexity:
        O(n) time and O(n) auxiliary space for validation and copying.
    """
    data = _as_finite_sample(values)
    if isinstance(ddof, bool) or not isinstance(ddof, (int, np.integer)):
        raise ValueError("ddof must be an integer.")
    if ddof < 0 or ddof >= data.size:
        raise ValueError("ddof must satisfy 0 <= ddof < sample size.")

    sample_mean = mean(data)
    squared_deviation_sum = 0.0
    for value in data:
        deviation = float(value) - sample_mean
        squared_deviation_sum += deviation * deviation
    return squared_deviation_sum / (data.size - ddof)
