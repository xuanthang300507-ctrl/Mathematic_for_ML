"""Invert a small square matrix using manual cofactors and the F12 Laplace."""

from fractions import Fraction

import numpy as np
from numpy.typing import NDArray

from .determinant_laplace import determinant_laplace


def _require_finite(value: np.generic) -> None:
    """Check returned numeric scalars without reclassifying arithmetic errors."""
    if not np.isfinite(value):
        raise FloatingPointError("Adjugate calculation returned nonfinite data.")


def _minor(
    work: NDArray[np.generic], excluded_row: int, excluded_column: int,
) -> NDArray[np.generic]:
    """Copy all remaining entries in their original row/column order."""
    size = work.shape[0]
    minor = np.empty((size - 1, size - 1), dtype=work.dtype)
    target_row = 0
    for row in range(size):
        if row != excluded_row:
            target_column = 0
            for column in range(size):
                if column != excluded_column:
                    minor[target_row, target_column] = work[row, column]
                    target_column += 1
            target_row += 1
    return minor


def _cofactor_matrix(
    work: NDArray[np.generic], exact: bool,
) -> NDArray[np.generic]:
    """Build signed cofactors using the public F12 function on owned minors."""
    size = work.shape[0]
    dtype = np.dtype(object) if exact else work.dtype
    cofactors = np.empty((size, size), dtype=dtype)
    for row in range(size):
        for column in range(size):
            minor = _minor(work, row, column)
            minor_det = determinant_laplace(minor)
            if not exact:
                _require_finite(minor_det)
            cofactor = minor_det if (row + column) % 2 == 0 else -minor_det
            if not exact:
                _require_finite(cofactor)
            cofactors[row, column] = cofactor
    return cofactors


def _adjugate(cofactors: NDArray[np.generic]) -> NDArray[np.generic]:
    """Transpose cofactors by indexing, with no conjugation and no view."""
    size = cofactors.shape[0]
    adjugate = np.empty((size, size), dtype=cofactors.dtype)
    for row in range(size):
        for column in range(size):
            adjugate[row, column] = cofactors[column, row]
    return adjugate


def _calculate_inverse(
    work: NDArray[np.generic], exact: bool,
) -> NDArray[np.generic]:
    """Check det first, then build and divide an independent adjugate."""
    determinant = determinant_laplace(work)
    if not exact:
        _require_finite(determinant)
    if determinant == 0:
        if exact:
            raise np.linalg.LinAlgError("Singular matrix in exact arithmetic.")
        raise np.linalg.LinAlgError(
            "Zero determinant at working precision; "
            "exact singularity is not certified."
        )

    size = work.shape[0]
    dtype = np.dtype(object) if exact else work.dtype
    if size == 1:
        inverse = np.empty((1, 1), dtype=dtype)
        if exact:
            value = Fraction(1, determinant)
        else:
            value = work.dtype.type(1) / determinant
            _require_finite(value)
        inverse[0, 0] = value
        return inverse

    cofactors = _cofactor_matrix(work, exact)
    adjugate = _adjugate(cofactors)
    inverse = np.empty((size, size), dtype=dtype)
    for row in range(size):
        for column in range(size):
            numerator = adjugate[row, column]
            if exact:
                value = Fraction(numerator, determinant)
            else:
                value = numerator / determinant
                _require_finite(value)
            inverse[row, column] = value
    return inverse


def inverse_adjugate_raw(A: NDArray[np.generic]) -> NDArray[np.generic]:
    """Return adj(A)/det(A), using F12 and explicit minor/cofactor loops.

    Parameters
    ----------
    A : numpy.ndarray
        Finite 2-D square matrix of order 1 through 8, dtype i/u/f/c.
        No implicit list/tuple or unsupported-dtype conversion.

    Returns
    -------
    numpy.ndarray
        New (n,n) array, independent of input and intermediate arrays.
        Integer input uses F12 Python int determinants/cofactors and
        returns dtype object with every entry a Fraction, including 0/1.
        Float work/output dtype is np.result_type(A.dtype, np.float64);
        complex uses np.result_type(A.dtype, np.complex128). Conversion
        takes place on an independent work array before calling F12.

    Raises
    ------
    TypeError
        If A is not an ndarray or has an unsupported dtype.
    ValueError
        If A is not 2-D, square, finite, or of order 1 through 8.
    numpy.linalg.LinAlgError
        If the scalar determinant is zero, before division. Integer
        singularity is exact; numeric messages describe working precision,
        not a certificate of exact algebraic singularity.
    FloatingPointError
        If a returned numeric determinant is nonfinite, or F16 sign/division
        overflows, is invalid, divides by zero or returns nonfinite data.

    Notes
    -----
    F16-D01 through F16-D07 approved on 2026-11-26; see PROMPT_LOG.md.
    For n>=2, C[i,j]=(-1)**(i+j)*det(M_ij); adj[i,j]=C[j,i]. Minors
    preserve original ordering. The transpose is ordinary, even for
    complex input. Each public F12 call retains its first-row recursion,
    base cases, no-zero-branch skipping and local errstate(all='warn').
    F16 checks each returned determinant before use, without upgrading
    an internal F12 warning alone to an exception if its return is finite.
    No F12 source/helper changes, Gauss-Jordan or library inverse/det.

    A local over/invalid/divide='raise', under='warn' policy governs F16
    numeric sign/division; F12 temporarily applies its own approved
    policy. Prior NumPy policy is restored on all exits, and warnings
    are not hidden. Underflow/cancellation may make a computed determinant
    zero even for invertible data. A tiny nonzero determinant is used
    without tolerance or clamping; overflow may prevent a finite inverse
    even when the mathematical inverse exists. No hidden accuracy test
    is performed. Input data/metadata remain unchanged, including errors.

    At n=1, check det then return [1/a], without a 0x0 minor. Fraction
    output does not extend accepted input to object arrays. Time is
    O(n**2*(n-1)!)=O(n*n!) scalar operations; peak auxiliary storage is
    O(n**3) for recursive minors and O(n**2) for output. Exact integer/
    Fraction arithmetic has additional bit-length costs. The order-8
    cap is specific to this contract, not a runtime guarantee.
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
    if rows > 8:
        raise ValueError("Adjugate input order must not exceed 8.")
    for row in range(rows):
        for column in range(columns):
            if not np.isfinite(A[row, column]):
                raise ValueError("All input entries must be finite.")

    exact = A.dtype.kind in "iu"
    if exact:
        working_dtype = A.dtype
    else:
        base = np.float64 if A.dtype.kind == "f" else np.complex128
        working_dtype = np.result_type(A.dtype, base)
    work = np.empty(A.shape, dtype=working_dtype)
    for row in range(rows):
        for column in range(columns):
            work[row, column] = working_dtype.type(A[row, column])

    if exact:
        return _calculate_inverse(work, True)
    with np.errstate(over="raise", invalid="raise", divide="raise",
                     under="warn"):
        return _calculate_inverse(work, False)


def inverse_adjugate(A: NDArray[np.generic]) -> NDArray[np.generic]:
    """Compute the cofactor inverse, with scale and numerical safety checks.

    Integer inputs keep exact Fraction output. Floating/complex inputs
    are scaled before Laplace/cofactor arithmetic and checked for numerical
    rank and both inverse products. The unchanged historical algorithm is
    explicitly exposed as inverse_adjugate_raw for process demonstrations.
    """
    from .numerical import _scaled_copy, numerical_rank, validate_matrix, verify_inverse

    validate_matrix(A, square=True)
    if A.shape[0] > 8:
        raise ValueError("Adjugate input order must not exceed 8.")
    if A.dtype.kind in "iu":
        return inverse_adjugate_raw(A)
    if numerical_rank(A) != A.shape[0]:
        raise np.linalg.LinAlgError("Numerically singular matrix at working precision.")
    work, scale, _ = _scaled_copy(A)
    with np.errstate(over="raise", invalid="raise", divide="raise", under="ignore"):
        result = inverse_adjugate_raw(work) / scale
        verify_inverse(A, result)
    return result
