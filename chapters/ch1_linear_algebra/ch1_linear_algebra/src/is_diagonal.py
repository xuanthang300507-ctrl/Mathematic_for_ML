"""Recognize diagonal matrices by inspecting off-diagonal scalars."""

import numpy as np
from numpy.typing import NDArray


def is_diagonal(A: NDArray[np.generic]) -> bool:
    """Return whether A[i, j] == 0 for every pair with i != j.

    Parameters
    ----------
    A : numpy.ndarray
        Nonempty, square, two-dimensional matrix with signed integer,
        unsigned integer, floating-point, or complex dtype (i/u/f/c).
        All entries must be finite. No input conversion is performed.

    Returns
    -------
    bool
        Python True iff every off-diagonal entry is exactly zero.
        Diagonal entries may be zero or complex. Every valid 1-by-1,
        identity, or all-zero matrix is diagonal, even if singular.

    Raises
    ------
    TypeError
        If A is not a NumPy ndarray or its dtype is unsupported.
    ValueError
        If A is not 2-D, is empty, is rectangular, or contains NaN or
        infinity anywhere, including on the diagonal. Full validation
        precedes any bool conclusion.

    Notes
    -----
    Implements F09-D01 through F09-D04, approved on 2026-11-24; see
    PROMPT_LOG.md. Zero comparisons are exact, without a tolerance or
    magnitude calculation. Complex zero requires both components zero;
    signed zeros count as zero, but nonzero subnormals do not.

    Recognition directly inspects i != j, without calling triangular
    recognizers or library diagonal algorithms. On the same valid domain
    and zero policy, the result equals the conjunction of upper and lower
    triangular recognition. Input values, dtype, shape, and flags are
    preserved on success and error paths. Time is O(n**2), auxiliary and
    output storage O(1).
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
        for column_index in range(columns):
            if row_index != column_index and A[row_index, column_index] != 0:
                return False

    return True
