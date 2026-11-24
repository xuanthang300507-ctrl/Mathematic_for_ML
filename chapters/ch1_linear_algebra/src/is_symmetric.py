"""Recognize real or complex symmetry by directly comparing scalar pairs."""

import numpy as np
from numpy.typing import NDArray


def is_symmetric(A: NDArray[np.generic]) -> bool:
    """Return whether A[i, j] == A[j, i], without complex conjugation.

    Parameters
    ----------
    A : numpy.ndarray
        Nonempty, square, two-dimensional matrix with signed integer,
        unsigned integer, floating-point, or complex dtype (i/u/f/c).
        All entries must be finite. No input conversion is performed.

    Returns
    -------
    bool
        Python True iff every opposing pair is exactly equal. Complex
        diagonal entries are allowed. Every valid diagonal or 1-by-1
        matrix is symmetric; complex symmetry differs from Hermitian.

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
    Implements F10-D01 through F10-D03, approved on 2026-11-24; see
    PROMPT_LOG.md. Comparisons are exact on stored scalar values, without
    a tolerance, subtraction, or conjugation. Complex equality compares
    both components. Signed zeros compare equal; a stored nonzero
    difference, however small, makes the matrix nonsymmetric.
    Differences lost during input rounding cannot be detected.

    Each off-diagonal pair is compared once, using i < j. No library
    transpose or whole-matrix comparison replaces these scalar checks.
    Input values, dtype, shape, and flags are preserved on success and
    error paths. Time is O(n**2), auxiliary and output storage O(1).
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
            if A[row_index, column_index] != A[column_index, row_index]:
                return False

    return True
