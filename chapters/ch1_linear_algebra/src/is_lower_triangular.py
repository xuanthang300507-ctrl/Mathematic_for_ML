"""Recognize lower triangular matrices by inspecting scalar entries."""

import numpy as np
from numpy.typing import NDArray


def is_lower_triangular(A: NDArray[np.generic]) -> bool:
    """Return whether every entry strictly above A's diagonal is zero.

    Parameters
    ----------
    A : numpy.ndarray
        Nonempty, square, two-dimensional matrix with signed integer,
        unsigned integer, floating-point, or complex dtype (i/u/f/c).
        All entries must be finite. No input conversion is performed.

    Returns
    -------
    bool
        Python True iff A[i, j] == 0 for every i < j. Diagonal entries
        may be zero. Every valid 1-by-1 or all-zero matrix returns True.

    Raises
    ------
    TypeError
        If A is not a NumPy ndarray or its dtype is unsupported.
    ValueError
        If A is not 2-D, is empty, is rectangular, or contains NaN or
        infinity anywhere. Full validation precedes any bool conclusion.

    Notes
    -----
    Implements F08-D01 through F08-D04, approved on 2026-11-24; see
    PROMPT_LOG.md. Zero comparisons are exact, without a tolerance or
    magnitude calculation. Complex zero requires both components zero;
    signed zeros count as zero, but nonzero subnormals do not.

    Only the strict upper triangle determines recognition after domain
    validation. No row operations or library triangular algorithms are
    used. Input values, dtype, shape, and flags are preserved on success
    and error paths. Time is O(n**2), auxiliary and output storage O(1).
    """
    if not isinstance(A, np.ndarray):
        raise TypeError("A must be a NumPy ndarray.")
    if A.ndim != 2:
        raise ValueError("A must be two-dimensional.")
    if A.dtype.kind not in "iufc":
        raise TypeError("A must have an integer, real, or complex dtype.")

    rows, columns = A.shape
    if rows == 0 or columns == 0:
        raise ValueError("A must have positive dimensions.")
    if rows != columns:
        raise ValueError("A must be square.")

    # Validate every region before even an early negative conclusion.
    for row_index in range(rows):
        for column_index in range(columns):
            if not np.isfinite(A[row_index, column_index]):
                raise ValueError("All entries must be finite.")

    for row_index in range(rows):
        for column_index in range(row_index + 1, columns):
            if A[row_index, column_index] != 0:
                return False

    return True
