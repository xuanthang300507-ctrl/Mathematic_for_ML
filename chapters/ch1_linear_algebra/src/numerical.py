"""Scale-aware manual elimination for the public floating-point APIs.

Integer APIs retain their exact Fraction implementation. Float/complex
rank means numerical rank at eps * max(shape) relative to the largest
input component. A rejected inverse is numerically unresolved, not a
proof of exact algebraic singularity. No library solver is used.
"""

import numpy as np
from numpy.typing import NDArray
from fractions import Fraction

from .matrix_multiply import matrix_multiply


def validate_matrix(a: NDArray[np.generic], *, square: bool = False) -> None:
    """Validate before any conversion or mutation of caller-owned data."""
    if not isinstance(a, np.ndarray):
        raise TypeError("A must be a NumPy ndarray.")
    if a.ndim != 2:
        raise ValueError("A must be two-dimensional.")
    if a.dtype.kind not in "iufc":
        raise TypeError("A must have an integer, real, or complex dtype.")
    if 0 in a.shape:
        raise ValueError("A must have positive dimensions.")
    if square and a.shape[0] != a.shape[1]:
        raise ValueError("A must be square.")
    if not np.isfinite(a).all():
        raise ValueError("All input entries must be finite.")


def _scaled_copy(a: NDArray[np.generic]) -> tuple:
    dtype = np.result_type(a.dtype, np.complex128 if a.dtype.kind == "c" else np.float64)
    work = np.array(a, dtype=dtype, copy=True)
    scale = np.max(np.abs(work.real))
    if work.dtype.kind == "c":
        scale = max(scale, np.max(np.abs(work.imag)))
    if scale != 0:
        with np.errstate(under="ignore"):
            work /= scale
    real_dtype = work.real.dtype
    tolerance = np.finfo(real_dtype).eps * max(work.shape)
    return work, scale, tolerance


def numerical_rank(a: NDArray[np.generic]) -> int:
    """Count pivots of scaled row-echelon reduction using a relative cutoff."""
    validate_matrix(a)
    work, scale, tolerance = _scaled_copy(a)
    if scale == 0:
        return 0
    rows, columns = work.shape
    pivot_row = 0
    with np.errstate(over="raise", invalid="raise", divide="raise", under="ignore"):
        for column in range(columns):
            if pivot_row == rows:
                break
            best = pivot_row + int(np.argmax(np.abs(work[pivot_row:, column])))
            if abs(work[best, column]) <= tolerance:
                continue
            work[[pivot_row, best]] = work[[best, pivot_row]]
            for row in range(pivot_row + 1, rows):
                factor = work[row, column] / work[pivot_row, column]
                for index in range(column + 1, columns):
                    work[row, index] -= factor * work[pivot_row, index]
                work[row, column] = 0
            pivot_row += 1
    return pivot_row


def numerical_inverse(a: NDArray[np.generic]) -> NDArray[np.generic]:
    """Reduce a scaled [A | I] in two phases and verify both inverse products.

    Missing relative pivots raise LinAlgError. Nonfinite arithmetic raises
    FloatingPointError; a finite candidate with excessive residual also
    raises LinAlgError. The cutoff can reject an algebraically invertible,
    poorly scaled/conditioned matrix. Inputs and global errstate survive.
    """
    validate_matrix(a, square=True)
    work, scale, tolerance = _scaled_copy(a)
    if scale == 0:
        raise np.linalg.LinAlgError("Numerically singular matrix at working precision.")
    size = work.shape[0]
    augmented = np.empty((size, 2 * size), dtype=work.dtype)
    augmented[:, :size] = work
    augmented[:, size:] = np.eye(size, dtype=work.dtype)
    with np.errstate(over="raise", invalid="raise", divide="raise", under="ignore"):
        for column in range(size):
            best = column + int(np.argmax(np.abs(augmented[column:, column])))
            if abs(augmented[best, column]) <= tolerance:
                raise np.linalg.LinAlgError("Numerically singular matrix at working precision.")
            augmented[[column, best]] = augmented[[best, column]]
            for row in range(column + 1, size):
                factor = augmented[row, column] / augmented[column, column]
                for index in range(2 * size):
                    augmented[row, index] -= factor * augmented[column, index]
                augmented[row, column] = 0
        for column in range(size - 1, -1, -1):
            pivot = augmented[column, column]
            for index in range(2 * size):
                augmented[column, index] /= pivot
            augmented[column, column] = 1
            for row in range(column):
                factor = augmented[row, column]
                for index in range(2 * size):
                    augmented[row, index] -= factor * augmented[column, index]
                augmented[row, column] = 0
        inverse = augmented[:, size:].copy() / scale
        if not np.isfinite(inverse).all():
            raise FloatingPointError("Inverse exceeds floating-point range.")
        verify_inverse(a, inverse)
    return inverse


def verify_inverse(a: NDArray[np.generic], inverse: NDArray[np.generic]) -> None:
    """Reject nonfinite candidates and excessive left or right product error."""
    size = a.shape[0]
    with np.errstate(over="raise", invalid="raise", divide="raise", under="ignore"):
        if not np.isfinite(inverse).all():
            raise FloatingPointError("Inverse exceeds floating-point range.")
        identity = np.eye(size, dtype=inverse.dtype)
        bound = 100 * np.finfo(inverse.real.dtype).eps * size
        left = matrix_multiply(a.astype(inverse.dtype), inverse) - identity
        right = matrix_multiply(inverse, a.astype(inverse.dtype)) - identity
        if not np.isfinite(left).all() or not np.isfinite(right).all():
            raise FloatingPointError("Inverse verification produced nonfinite values.")
        if max(np.max(np.abs(left)), np.max(np.abs(right))) > bound:
            raise np.linalg.LinAlgError("Inverse residual is too large at working precision.")
        exact_bound = Fraction(*bound.as_integer_ratio()) ** 2
        for first, second in [(a, inverse), (inverse, a)]:
            first_pairs = [[_fraction_pair(value) for value in row] for row in first]
            second_pairs = [[_fraction_pair(value) for value in row] for row in second]
            for row in range(size):
                for column in range(size):
                    real = Fraction(-int(row == column))
                    imag = Fraction(0)
                    for index in range(size):
                        ar, ai = first_pairs[row][index]
                        br, bi = second_pairs[index][column]
                        real += ar * br - ai * bi
                        imag += ar * bi + ai * br
                    if real * real + imag * imag > exact_bound:
                        raise np.linalg.LinAlgError(
                            "Stored-value inverse residual is too large at working precision."
                        )


def _fraction_pair(value: np.generic) -> tuple[Fraction, Fraction]:
    real = Fraction(*value.real.as_integer_ratio())
    imag = Fraction(*value.imag.as_integer_ratio())
    return real, imag
