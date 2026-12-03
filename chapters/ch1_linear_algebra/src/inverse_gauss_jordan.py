"""Invert square matrices by forward then backward augmented row reduction."""

from fractions import Fraction

import numpy as np
from numpy.typing import NDArray


def _require_finite(value: np.generic) -> None:
    """Keep arithmetic failure distinct from a missing pivot."""
    if not np.isfinite(value):
        raise FloatingPointError("Gauss-Jordan produced a nonfinite value.")


def _singular_error(exact: bool) -> np.linalg.LinAlgError:
    """Describe whether the zero-pivot decision was exact or numerical."""
    if exact:
        return np.linalg.LinAlgError("Singular matrix in exact arithmetic.")
    return np.linalg.LinAlgError(
        "Zero pivot at working precision; exact singularity is not certified."
    )


def _find_pivot(augmented: NDArray[np.generic], column: int) -> int | None:
    """Select a raw-nonzero pivot using safe complex magnitude scores."""
    size = augmented.shape[0]
    kind = augmented.dtype.kind
    best_row = None
    if kind in "Of":
        largest = Fraction(0) if kind == "O" else augmented.dtype.type(0)
        for row in range(column, size):
            value = augmented[row, column]
            if kind != "O":
                _require_finite(value)
            if value != 0:
                magnitude = abs(value)
                if best_row is None or magnitude > largest:
                    largest = magnitude
                    best_row = row
        return best_row

    real_type = augmented.dtype.type(0).real.dtype.type
    scale = real_type(0)
    for row in range(column, size):
        value = augmented[row, column]
        _require_finite(value)
        if value != 0 and best_row is None:
            best_row = row
        scale = max(scale, abs(value.real), abs(value.imag))
    if best_row is None:
        return None

    largest = real_type(-1)
    for row in range(column, size):
        value = augmented[row, column]
        if value != 0:
            real_ratio = value.real / scale
            imag_ratio = value.imag / scale
            score = np.hypot(real_ratio, imag_ratio)
            _require_finite(score)
            if score > largest:
                largest = score
                best_row = row
    return best_row


def _forward_reduce(augmented: NDArray[np.generic]) -> None:
    """Triangularize the left block, updating both blocks before scaling."""
    size, width = augmented.shape
    exact = augmented.dtype.kind == "O"
    scalar_type = Fraction if exact else augmented.dtype.type
    for column in range(size):
        pivot_row = _find_pivot(augmented, column)
        if pivot_row is None:
            raise _singular_error(exact)
        if pivot_row != column:
            for index in range(width):
                temporary = augmented[column, index]
                augmented[column, index] = augmented[pivot_row, index]
                augmented[pivot_row, index] = temporary

        pivot = augmented[column, column]
        for row in range(column + 1, size):
            factor = augmented[row, column] / pivot
            if not exact:
                _require_finite(factor)
            for index in range(width):
                product = factor * augmented[column, index]
                if not exact:
                    _require_finite(product)
                updated = augmented[row, index] - product
                if not exact:
                    _require_finite(updated)
                augmented[row, index] = updated
            augmented[row, column] = scalar_type(0)


def _backward_reduce(augmented: NDArray[np.generic]) -> None:
    """Normalize saved pivots and eliminate above, on entire augmented rows."""
    size, width = augmented.shape
    exact = augmented.dtype.kind == "O"
    scalar_type = Fraction if exact else augmented.dtype.type
    for column in range(size - 1, -1, -1):
        pivot = augmented[column, column]
        if not exact:
            _require_finite(pivot)
        if pivot == 0:
            raise _singular_error(exact)
        for index in range(width):
            normalized = augmented[column, index] / pivot
            if not exact:
                _require_finite(normalized)
            augmented[column, index] = normalized
        augmented[column, column] = scalar_type(1)

        for row in range(column):
            factor = augmented[row, column]
            for index in range(width):
                product = factor * augmented[column, index]
                if not exact:
                    _require_finite(product)
                updated = augmented[row, index] - product
                if not exact:
                    _require_finite(updated)
                augmented[row, index] = updated
            augmented[row, column] = scalar_type(0)


def _invert(
    A: NDArray[np.generic], working_dtype: np.dtype, exact: bool,
) -> NDArray[np.generic]:
    """Build [A|I], perform both phases, then copy the right block out."""
    size = A.shape[0]
    scalar_type = Fraction if exact else working_dtype.type
    augmented = np.empty((size, 2 * size), dtype=working_dtype)
    for row in range(size):
        for column in range(size):
            value = (Fraction(int(A[row, column])) if exact
                     else scalar_type(A[row, column]))
            if not exact:
                _require_finite(value)
            augmented[row, column] = value
            augmented[row, size + column] = scalar_type(
                1 if row == column else 0
            )

    _forward_reduce(augmented)
    _backward_reduce(augmented)

    inverse = np.empty((size, size), dtype=working_dtype)
    for row in range(size):
        for column in range(size):
            value = augmented[row, size + column]
            if not exact:
                _require_finite(value)
            inverse[row, column] = value
    return inverse


def inverse_gauss_jordan_raw(A: NDArray[np.generic]) -> NDArray[np.generic]:
    """Invert A using two-stage Gauss-Jordan on independent [A | I] storage.

    Parameters
    ----------
    A : numpy.ndarray
        Finite, nonempty square 2-D matrix, dtype i/u/f/c. No list/tuple
        or unsupported-dtype conversion is performed. No fixed size cap.

    Returns
    -------
    numpy.ndarray
        New (n,n) array independent of A and the augmented working array.
        Integer inputs use exact Fraction arithmetic and return dtype
        object with every entry a Fraction, including zero and one.
        Floating inputs use np.result_type(A.dtype, np.float64); complex
        inputs use np.result_type(A.dtype, np.complex128) for work/output.
        Fraction output does not extend the input domain of this or
        other chapter functions to object arrays.

    Raises
    ------
    TypeError
        If A is not an ndarray or its dtype is unsupported.
    ValueError
        If A is not 2-D, square, nonempty, or finite.
    numpy.linalg.LinAlgError
        If a pivot is zero after searching all remaining rows. This is
        exact for Fraction; numeric messages report working precision,
        not a certificate of exact algebraic singularity.
    FloatingPointError
        If numeric arithmetic overflows, is invalid, divides by zero,
        or produces nonfinite intermediates/results. Not a singularity
        classification; it may occur even for an invertible input.

    Notes
    -----
    F15-D01 through F15-D07 were approved on 2026-11-25; PROMPT_LOG.md.
    Partial row pivoting keeps the first candidate on magnitude ties.
    Fraction comparisons are exact; complex magnitudes use a shared
    component scale before hypot. Raw scalar zero tests have no tolerance.

    First triangularize without pivot normalization. Then visit pivots
    in reverse order, save the pivot, divide the entire row by it, and
    eliminate above. Swaps, normalization and separate product/subtraction
    loops update all 2n columns, even for zero factors. Only the entries
    just eliminated/normalized are assigned exact 0/1. No inverse, solve,
    LU, determinant or rank algorithm from a library or F13/F14 is used.

    Numeric errstate is local: over/invalid/divide raise, under warns;
    prior policy is restored on every exit. Underflow/rounding may lose
    pivots or create spurious ones. Successful floating reduction alone
    does not certify exact invertibility or accuracy. Numerical residual
    and reference comparisons belong to independent tests, not hidden
    runtime acceptance rules. Input data/metadata remain unchanged on
    success and on errors. Time is O(n**3) scalar operations, storage
    O(n**2); Fraction costs additionally depend on numerator/denominator
    bit lengths.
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
        return _invert(A, np.dtype(object), True)

    base_type = np.float64 if A.dtype.kind == "f" else np.complex128
    working_dtype = np.result_type(A.dtype, base_type)
    with np.errstate(over="raise", invalid="raise", divide="raise",
                     under="warn"):
        return _invert(A, working_dtype, False)


def inverse_gauss_jordan(A: NDArray[np.generic]) -> NDArray[np.generic]:
    """Return an exact integer inverse or a verified floating-point inverse.

    Integer inputs retain Fraction outputs. Float/complex inputs use
    scaled two-stage Gauss-Jordan, relative pivot checks and both product
    residuals. Numerical rejection raises LinAlgError, arithmetic failure
    raises FloatingPointError. The historical process and its unchanged
    explanation remain explicitly available as inverse_gauss_jordan_raw.
    """
    from .numerical import numerical_inverse, validate_matrix

    validate_matrix(A, square=True)
    if A.dtype.kind in "iu":
        return inverse_gauss_jordan_raw(A)
    return numerical_inverse(A)
