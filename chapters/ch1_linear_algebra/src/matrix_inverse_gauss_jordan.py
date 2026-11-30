"""Matrix inversion by manual Gauss–Jordan elimination with partial pivoting."""

import numpy as np
from numpy.typing import NDArray


def matrix_inverse_gauss_jordan(
    A: NDArray[np.generic],
) -> NDArray[np.float64] | NDArray[np.complex128]:
    """Return A^-1 by reducing [A | I] to [I | A^-1].

    A must be a nonempty square NumPy array with finite integer, real or
    complex entries. Computation uses float64 or complex128. The returned
    (n, n) array is independent of A; even failed elimination preserves A.

    At each column, select the largest-magnitude remaining pivot (first
    occurrence breaks ties). Reject pivots <= eps*n*max(abs(A)), where eps
    is float64 machine epsilon. This relative cutoff can reject invertible
    but poorly conditioned matrices; it is not an exact singularity test.

    Raises TypeError for unsupported representations/dtypes, ValueError for
    invalid shapes, nonfinite data, numerical singularity or arithmetic
    overflow. Uses no library inverse/solver. Time O(n^3), storage O(n^2).
    """
    if not isinstance(A, np.ndarray):
        raise TypeError("A must be a NumPy ndarray.")
    if A.dtype.kind not in "iufc":
        raise TypeError("A must have an integer, real or complex dtype.")
    if A.ndim != 2 or 0 in A.shape or A.shape[0] != A.shape[1]:
        raise ValueError("A must be a nonempty square matrix.")
    dtype = np.complex128 if np.iscomplexobj(A) else np.float64
    try:
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            a = np.array(A, dtype=dtype, copy=True)
            if not np.isfinite(a).all():
                raise ValueError("A must contain finite entries.")
            n = a.shape[0]
            threshold = (np.finfo(float).eps * n) * np.max(np.abs(a))
            augmented = np.concatenate((a, np.eye(n, dtype=dtype)), axis=1)
            for col in range(n):
                pivot = col + int(np.argmax(np.abs(augmented[col:, col])))
                if abs(augmented[pivot, col]) <= threshold:
                    raise ValueError("Singular or numerically singular matrix.")
                augmented[[col, pivot]] = augmented[[pivot, col]]
                augmented[col] /= augmented[col, col]
                for row in range(n):
                    if row != col:
                        augmented[row] -= augmented[row, col] * augmented[col]
            inverse = augmented[:, n:].copy()
    except FloatingPointError as error:
        raise ValueError("Matrix inversion exceeded floating-point range.") from error
    if not np.isfinite(inverse).all():
        raise ValueError("Matrix inversion produced nonfinite entries.")
    return inverse
