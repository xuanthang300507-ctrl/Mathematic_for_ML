"""Recognize row echelon form without transforming the input matrix."""

import numpy as np
from numpy.typing import NDArray


def is_row_echelon(A: NDArray[np.generic]) -> bool:
    """Return whether A is in row echelon form using exact zero tests.

    Parameters
    ----------
    A : numpy.ndarray
        Nonempty 2-D real/complex matrix, square or rectangular. Signed
        integer, unsigned integer, floating-point, and complex dtypes
        are accepted without conversion. All entries must be finite.

    Returns
    -------
    bool
        Python True iff zero rows follow all nonzero rows, leading
        nonzero columns strictly increase, and entries below each pivot
        are zero. Nonunit pivots and skipped columns are allowed.
        Every nonempty all-zero matrix is in row echelon form.

    Raises
    ------
    TypeError
        If A is not an ndarray or its dtype is not i/u/f/c, including
        boolean, string, object, datetime, and timedelta dtypes.
    ValueError
        If A is not 2-D, has an empty axis, or contains NaN/infinity.
        Finiteness is checked before any True/False conclusion.

    Notes
    -----
    F06-D01 through F06-D04 were approved on 2026-11-24 (PROMPT_LOG.md).
    All zero decisions use exact scalar comparisons: complex zero has
    both components zero, signed zeros count as zero, and a tiny/subnormal
    nonzero value still counts as nonzero. No magnitude or tolerance is
    used. This recognizes REF, not reduced REF, and does not compute rank.

    A is only read; its values, dtype, shape, and flags are preserved,
    including on errors. Time is O(m*n), with O(1) auxiliary storage.
    There are at most min(m,n) pivots, so explicit below-pivot scans
    add at most m*min(m,n) <= m*n scalar checks.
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

    # Complete validation precedes even an early negative recognition.
    for row_index in range(rows):
        for column_index in range(columns):
            if not np.isfinite(A[row_index, column_index]):
                raise ValueError("All entries must be finite.")

    previous_pivot = -1
    zero_row_seen = False
    for row_index in range(rows):
        pivot = -1
        for column_index in range(columns):
            if A[row_index, column_index] != 0:
                pivot = column_index
                break

        if pivot == -1:
            zero_row_seen = True
            continue
        if zero_row_seen or pivot <= previous_pivot:
            return False

        for lower_row in range(row_index + 1, rows):
            if A[lower_row, pivot] != 0:
                return False
        previous_pivot = pivot

    return True
