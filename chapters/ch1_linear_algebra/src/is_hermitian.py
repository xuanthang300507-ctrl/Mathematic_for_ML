"""Recognize Hermitian matrices using scalar conjugation and pair checks."""

import numpy as np
from numpy.typing import NDArray


def is_hermitian(A: NDArray[np.generic]) -> bool:
    """Return whether A[i, j] equals the conjugate of A[j, i].

    Parameters
    ----------
    A : numpy.ndarray
        Nonempty, square, two-dimensional matrix with signed integer,
        unsigned integer, floating-point, or complex dtype (i/u/f/c).
        All entries must be finite. No input conversion is performed.

    Returns
    -------
    bool
        Python True iff all diagonal entries equal their own conjugates
        and every opposing off-diagonal pair consists of conjugates.
        A valid 1-by-1 matrix is Hermitian iff its entry is real.
        Real Hermitian matrices are exactly real symmetric matrices.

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
    Implements F11-D01 through F11-D03, approved on 2026-11-24; see
    PROMPT_LOG.md. Comparisons are exact on stored scalar values, without
    a tolerance, subtraction, or magnitude calculation. Only individual
    scalars are conjugated. Any stored nonzero imaginary diagonal part,
    including a subnormal, makes the matrix non-Hermitian. Signed zeros
    compare equal. Differences lost during input rounding are not known.

    The entire diagonal is checked separately, then each off-diagonal
    pair is compared once using i < j. No library whole-matrix operation
    or call to a symmetric recognizer replaces these checks. Input
    values, dtype, shape, and flags are preserved on success and error
    paths. Time is O(n**2), auxiliary and output storage O(1).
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

    # Validate every region before any diagonal or pair can yield False.
    for row_index in range(rows):
        for column_index in range(columns):
            if not np.isfinite(A[row_index, column_index]):
                raise ValueError("All entries must be finite.")

    for diagonal_index in range(rows):
        value = A[diagonal_index, diagonal_index]
        if value != value.conjugate():
            return False

    for row_index in range(rows):
        for column_index in range(row_index + 1, columns):
            if (
                A[row_index, column_index]
                != A[column_index, row_index].conjugate()
            ):
                return False

    return True
