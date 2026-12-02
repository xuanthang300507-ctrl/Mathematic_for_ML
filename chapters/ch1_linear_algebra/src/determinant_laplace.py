"""Compute a small square determinant by explicit recursive Laplace minors."""

import numpy as np
from numpy.typing import NDArray


def _laplace(
    matrix: NDArray[np.generic], scalar_type: type,
) -> int | np.generic:
    """Expand row zero using the chosen scalar type and owned minor arrays."""
    size = matrix.shape[0]
    if size == 1:
        return scalar_type(matrix[0, 0])
    if size == 2:
        a = scalar_type(matrix[0, 0])
        b = scalar_type(matrix[0, 1])
        c = scalar_type(matrix[1, 0])
        d = scalar_type(matrix[1, 1])
        product_ad = a * d
        product_bc = b * c
        result = product_ad - product_bc
        return result

    total = scalar_type(0)
    for column in range(size):
        minor = np.empty((size - 1, size - 1), dtype=matrix.dtype)
        for source_row in range(1, size):
            target_column = 0
            for source_column in range(size):
                if source_column != column:
                    minor[source_row - 1, target_column] = matrix[
                        source_row, source_column
                    ]
                    target_column += 1

        minor_det = _laplace(minor, scalar_type)
        coefficient = scalar_type(matrix[0, column])
        term = coefficient * minor_det
        if column % 2 == 0:
            total = total + term
        else:
            total = total - term

    return total


def determinant_laplace(A: NDArray[np.generic]) -> int | np.generic:
    """Return det(A) by recursive first-row Laplace expansion, for n <= 8.

    Parameters
    ----------
    A : numpy.ndarray
        Finite, square, 2-D matrix of order 1 through 8. Signed integer,
        unsigned integer, floating-point and complex dtypes (i/u/f/c)
        are accepted without input conversion.

    Returns
    -------
    int or numpy scalar
        Integer input returns an exact Python int: every intermediate
        product, sum and difference is also a Python int, without bounds
        imposed by the input dtype. Float/complex input returns a NumPy
        scalar with dtype np.result_type(A.dtype, A.dtype), in all cases.
        No higher precision is introduced. Native byte order is allowed.

    Raises
    ------
    TypeError
        If A is not an ndarray or its dtype is not i/u/f/c.
    ValueError
        If A is not 2-D, square, nonempty, at most order 8, or finite.

    Notes
    -----
    F12-D01 through F12-D06 were approved on 2026-11-25; PROMPT_LOG.md.
    det([a]) = a; the 2-by-2 base computes ad, bc, then ad-bc. Larger
    matrices use sum_j (-1)**j * A[0,j] * det(M_0j), with columns visited
    in increasing order and separately allocated minors filled by loops.
    Zero coefficients still recurse. No elimination, triangular shortcut,
    library determinant, compensated sum or regrouping is used.

    Float/complex arithmetic uses scalars of the result dtype, including
    the zero accumulator. np.errstate(all="warn") applies locally and is
    restored on return or exception. Overflow, invalid and underflow may
    produce nonfinite values or zero; observed warnings are not hidden.
    Even a zero coefficient can multiply a nonfinite minor determinant.
    Small determinants are not clamped to zero, and floating zero is not
    a general certificate of mathematical singularity. Input values,
    dtype, shape and flags are preserved, including on error paths.

    With constant-cost scalars, time is O(n!) and peak auxiliary storage
    O(n**3) for minors along the recursion stack; depth is O(n). Python
    int costs and scalar output size additionally depend on bit length.
    The size limit is specific to F12 and is not a runtime guarantee.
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
        raise ValueError("Laplace input order must not exceed 8.")
    for row in range(rows):
        for column in range(columns):
            if not np.isfinite(A[row, column]):
                raise ValueError("All input entries must be finite.")

    if A.dtype.kind in "iu":
        return _laplace(A, int)

    scalar_type = np.result_type(A.dtype, A.dtype).type
    with np.errstate(all="warn"):
        return _laplace(A, scalar_type)
