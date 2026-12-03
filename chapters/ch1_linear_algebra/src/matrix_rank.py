"""Find matrix rank by manual row-echelon reduction and a final row count."""

from fractions import Fraction

import numpy as np
from numpy.typing import NDArray


def _require_finite(value: np.generic) -> None:
    """Reject nonfinite arithmetic instead of classifying a pivot as zero."""
    if not np.isfinite(value):
        raise FloatingPointError("Rank reduction produced a nonfinite value.")


def _reduce_exact(work: list[list[Fraction]]) -> int:
    """Reduce exact fractions to echelon form; return the pivot count."""
    rows, columns = len(work), len(work[0])
    pivot_row = 0
    for column in range(columns):
        if pivot_row == rows:
            break
        best_row = pivot_row
        largest = abs(work[pivot_row][column])
        for candidate in range(pivot_row + 1, rows):
            magnitude = abs(work[candidate][column])
            if magnitude > largest:
                largest = magnitude
                best_row = candidate
        if work[best_row][column] == 0:
            continue
        if best_row != pivot_row:
            work[pivot_row], work[best_row] = work[best_row], work[pivot_row]

        pivot = work[pivot_row][column]
        for row in range(pivot_row + 1, rows):
            factor = work[row][column] / pivot
            for index in range(column + 1, columns):
                product = factor * work[pivot_row][index]
                updated = work[row][index] - product
                work[row][index] = updated
            work[row][column] = Fraction(0)
        pivot_row += 1
    return pivot_row


def _numeric_pivot(
    work: NDArray[np.generic], start_row: int, column: int,
) -> int | None:
    """Choose a row pivot, keeping raw zero separate from magnitude scores."""
    rows = work.shape[0]
    best_row = None
    if work.dtype.kind == "f":
        largest = work.dtype.type(0)
        for row in range(start_row, rows):
            value = work[row, column]
            _require_finite(value)
            if value != 0:
                magnitude = abs(value)
                if best_row is None or magnitude > largest:
                    largest = magnitude
                    best_row = row
        return best_row

    real_type = work.dtype.type(0).real.dtype.type
    scale = real_type(0)
    for row in range(start_row, rows):
        value = work[row, column]
        _require_finite(value)
        if value != 0 and best_row is None:
            best_row = row
        scale = max(scale, abs(value.real), abs(value.imag))
    if best_row is None:
        return None

    largest = real_type(-1)
    for row in range(start_row, rows):
        value = work[row, column]
        if value != 0:
            real_ratio = value.real / scale
            imag_ratio = value.imag / scale
            score = np.hypot(real_ratio, imag_ratio)
            _require_finite(score)
            if score > largest:
                largest = score
                best_row = row
    return best_row


def _reduce_numeric(work: NDArray[np.generic]) -> int:
    """Reduce using the working dtype, exact zero tests and row operations."""
    rows, columns = work.shape
    scalar_type = work.dtype.type
    pivot_row = 0
    for column in range(columns):
        if pivot_row == rows:
            break
        best_row = _numeric_pivot(work, pivot_row, column)
        if best_row is None:
            continue
        if best_row != pivot_row:
            for index in range(columns):
                temporary = work[pivot_row, index]
                work[pivot_row, index] = work[best_row, index]
                work[best_row, index] = temporary

        pivot = work[pivot_row, column]
        for row in range(pivot_row + 1, rows):
            factor = work[row, column] / pivot
            _require_finite(factor)
            for index in range(column + 1, columns):
                product = factor * work[pivot_row, index]
                _require_finite(product)
                updated = work[row, index] - product
                _require_finite(updated)
                work[row, index] = updated
            work[row, column] = scalar_type(0)
        pivot_row += 1
    return pivot_row


def _count_nonzero_rows(
    work: list[list[Fraction]] | NDArray[np.generic],
) -> int:
    """Scan all final rows with the same exact zero rule used for pivots."""
    count = 0
    for row in work:
        nonzero = False
        for value in row:
            if isinstance(value, np.generic):
                _require_finite(value)
            if value != 0:
                nonzero = True
        if nonzero:
            count += 1
    return count


def matrix_rank_raw(A: NDArray[np.generic]) -> int:
    """Return the rank from row-echelon reduction followed by row counting.

    Parameters
    ----------
    A : numpy.ndarray
        Finite, nonempty 2-D matrix, square or rectangular, dtype i/u/f/c.
        No list/tuple or unsupported-dtype conversion is performed. No
        fixed order limit applies.

    Returns
    -------
    int
        Python int between 0 and min(A.shape). Integer input uses exact
        Fraction elimination after scalar int conversion and gives the
        algebraic rank, including for large integers. Floating input uses
        np.result_type(A.dtype, np.float64); complex input uses
        np.result_type(A.dtype, np.complex128) as its working dtype.

        For float/complex, this counts pivots of the floating elimination
        with exact stored-zero comparisons. Rounding can create a false
        nonzero residual or lose a pivot. This need not equal the exact
        algebraic rank of stored values or a tolerance-based SVD rank.

    Raises
    ------
    TypeError
        If A is not an ndarray or its dtype is unsupported.
    ValueError
        If A is not 2-D, has an empty axis, or contains NaN/infinity.
    FloatingPointError
        If numeric arithmetic overflows, is invalid, divides by zero, or
        produces nonfinite intermediates. This is not a low-rank result.
    ArithmeticError
        If the final row count and pivot counter violate their invariant.

    Notes
    -----
    F14-D01 through F14-D06 were approved on 2026-11-25; PROMPT_LOG.md.
    Partial pivoting chooses a largest magnitude, retaining the first row
    on ties. Fraction magnitudes are exact; complex scores normalize
    components by a shared column scale before hypot, avoiding an unsafe
    unscaled norm. Raw value != 0 determines pivot availability.

    Columns advance left to right. A missing pivot keeps the pivot row
    unchanged. A found pivot moves into that row, eliminates below using
    division, multiplication and subtraction separately, sets the lower
    pivot entries to zero and advances the row. Zero factors still run;
    pivot rows are not normalized. Final nonzero rows are counted and
    checked against the pivot count. No SVD, QR or library reduction is
    used. All transformations use independent working storage.

    Numeric errstate is local: over/invalid/divide raise, under warns;
    prior settings are restored on success or error. Underflow can create
    a stored zero; no tolerance or small-residual clamping is applied.
    Input values, dtype, shape and flags are preserved on every path.

    Time is O(m*n*min(m,n)) scalar operations and auxiliary storage O(m*n).
    Fraction arithmetic has additional bit-length costs.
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
    for row in range(rows):
        for column in range(columns):
            if not np.isfinite(A[row, column]):
                raise ValueError("All input entries must be finite.")

    if A.dtype.kind in "iu":
        work_exact = []
        for row in range(rows):
            work_row = []
            for column in range(columns):
                work_row.append(Fraction(int(A[row, column])))
            work_exact.append(work_row)
        pivots = _reduce_exact(work_exact)
        rank = _count_nonzero_rows(work_exact)
    else:
        base_type = np.float64 if A.dtype.kind == "f" else np.complex128
        working_dtype = np.result_type(A.dtype, base_type)
        with np.errstate(over="raise", invalid="raise", divide="raise",
                         under="warn"):
            work_numeric = np.empty((rows, columns), dtype=working_dtype)
            for row in range(rows):
                for column in range(columns):
                    value = working_dtype.type(A[row, column])
                    _require_finite(value)
                    work_numeric[row, column] = value
            pivots = _reduce_numeric(work_numeric)
            rank = _count_nonzero_rows(work_numeric)

    if rank != pivots or not 0 <= rank <= min(rows, columns):
        raise ArithmeticError("Final row and pivot counts are inconsistent.")
    return rank


def matrix_rank(A: NDArray[np.generic]) -> int:
    """Return exact rank for integers and scale-aware numerical rank otherwise.

    The original zero-comparison process remains available explicitly as
    matrix_rank_raw for teaching and reproducing historical experiments.
    Floating numerical rank uses eps * max(shape) after global scaling;
    it is not a certificate of exact algebraic rank near that threshold.
    """
    from .numerical import numerical_rank, validate_matrix

    validate_matrix(A)
    if A.dtype.kind in "iu":
        return matrix_rank_raw(A)
    return numerical_rank(A)
