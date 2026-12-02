"""Compute determinants using explicit Gaussian row elimination."""

from fractions import Fraction

import numpy as np
from numpy.typing import NDArray


def _require_finite(value: np.generic) -> None:
    """Reject nonfinite numeric intermediates rather than declaring zero."""
    if not np.isfinite(value):
        raise FloatingPointError("Elimination produced a nonfinite value.")


def _integer_elimination(work: list[list[Fraction]]) -> int:
    """Eliminate with exact fractions, partial pivoting and swap parity."""
    size = len(work)
    swaps = 0
    for column in range(size):
        pivot_row = column
        largest = abs(work[column][column])
        for row in range(column + 1, size):
            magnitude = abs(work[row][column])
            if magnitude > largest:
                largest = magnitude
                pivot_row = row
        if work[pivot_row][column] == 0:
            return 0
        if pivot_row != column:
            work[column], work[pivot_row] = work[pivot_row], work[column]
            swaps += 1

        pivot = work[column][column]
        for row in range(column + 1, size):
            factor = work[row][column] / pivot
            for index in range(column + 1, size):
                product = factor * work[column][index]
                updated = work[row][index] - product
                work[row][index] = updated
            work[row][column] = Fraction(0)

    determinant = Fraction(1)
    for index in range(size):
        determinant = determinant * work[index][index]
    if swaps % 2:
        determinant = -determinant
    if determinant.denominator != 1:
        raise ArithmeticError("An exact integer determinant must be integral.")
    return determinant.numerator


def _numeric_pivot(work: NDArray[np.generic], column: int) -> int | None:
    """Find a largest pivot; test raw zero separately from magnitude scores."""
    size = work.shape[0]
    best_row = None
    if work.dtype.kind == "f":
        largest = work.dtype.type(0)
        for row in range(column, size):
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
    for row in range(column, size):
        value = work[row, column]
        _require_finite(value)
        if value != 0 and best_row is None:
            best_row = row
        scale = max(scale, abs(value.real), abs(value.imag))
    if best_row is None:
        return None

    largest = real_type(-1)
    for row in range(column, size):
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


def _numeric_elimination(work: NDArray[np.generic]) -> np.generic:
    """Eliminate in work.dtype without row scaling or skipped zero factors."""
    size = work.shape[0]
    scalar_type = work.dtype.type
    swaps = 0
    for column in range(size):
        pivot_row = _numeric_pivot(work, column)
        if pivot_row is None:
            return scalar_type(0)
        if pivot_row != column:
            for index in range(size):
                temporary = work[column, index]
                work[column, index] = work[pivot_row, index]
                work[pivot_row, index] = temporary
            swaps += 1

        pivot = work[column, column]
        for row in range(column + 1, size):
            factor = work[row, column] / pivot
            _require_finite(factor)
            for index in range(column + 1, size):
                product = factor * work[column, index]
                _require_finite(product)
                updated = work[row, index] - product
                _require_finite(updated)
                work[row, index] = updated
            work[row, column] = scalar_type(0)

    determinant = scalar_type(1)
    for index in range(size):
        determinant = determinant * work[index, index]
        _require_finite(determinant)
    if swaps % 2:
        determinant = -determinant
    _require_finite(determinant)
    return determinant


def determinant_elimination(A: NDArray[np.generic]) -> int | np.generic:
    """Return det(A) by Gaussian elimination with row partial pivoting.

    Parameters
    ----------
    A : numpy.ndarray
        Finite, nonempty square 2-D matrix, dtype i/u/f/c. No list/tuple
        or unsupported-dtype conversion is performed. There is no fixed
        order limit; F12's limit of eight does not apply.

    Returns
    -------
    int or numpy scalar
        Integer inputs use exact Fraction arithmetic after scalar int
        conversion and return a Python int, without fixed-width bounds.
        Floating inputs use np.result_type(A.dtype, np.float64); complex
        inputs use np.result_type(A.dtype, np.complex128). The result is
        a NumPy scalar of that dtype, including order one and zero cases.

    Raises
    ------
    TypeError
        If A is not an ndarray or its dtype is unsupported.
    ValueError
        If A is not 2-D, square, nonempty, or finite.
    FloatingPointError
        If numeric arithmetic overflows, divides by zero, is invalid, or
        produces a nonfinite intermediate/result. This can happen even
        when the exact mathematical determinant is finite.

    Notes
    -----
    F13-D01 through F13-D06 were approved on 2026-11-25; PROMPT_LOG.md.
    Independent working storage preserves all input data on every path.
    Pivot candidates are compared by magnitude, with the first row kept
    on ties. Fraction magnitudes are exact. Complex scores normalize
    real/imaginary parts by a shared column scale before hypot, avoiding
    overflow from an unscaled complex norm. Raw value == 0 determines
    zero pivots; tiny nonzero pivots are not treated as zero by tolerance.

    No pivot-row scaling is done. Increasing column/row/index loops use
    factor = U[i,j]/U[j,j], then product and subtraction separately for
    k > j, then set U[i,j] = 0, even for a zero factor. Finally multiply
    the diagonal in order and negate if the swap count is odd. No
    library determinant, elimination, LU, or F12 call is used.

    Numeric errstate is local: over/invalid/divide raise, under warns;
    the previous policy is restored even on errors. Underflow may create
    a stored zero pivot or determinant, which is not a proof of exact
    mathematical singularity. No small-result clamping is used. Rounding
    or cancellation may affect nearly singular floating inputs; promoted
    working precision cannot recover information already lost in input.

    Time is O(n**3) scalar operations and auxiliary storage O(n**2).
    Fraction costs and Python int output size also depend on bit length.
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
        return _integer_elimination(work_exact)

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
        return _numeric_elimination(work_numeric)
