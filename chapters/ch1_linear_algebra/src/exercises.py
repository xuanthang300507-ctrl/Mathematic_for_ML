"""Two reproducible Chapter 1 exercises and variants of lecture examples.

Statements and provenance are in ../exercises.md. These implementations
use chapter functions; NumPy linalg is reserved for tests and reporting.
"""

import numpy as np

from .determinant_elimination import determinant_elimination
from .determinant_laplace import determinant_laplace
from .inverse_adjugate import inverse_adjugate
from .inverse_gauss_jordan import inverse_gauss_jordan
from .matrix_add import matrix_add
from .matrix_multiply import matrix_multiply
from .matrix_power import matrix_power
from .matrix_rank import matrix_rank
from .matrix_transpose import matrix_transpose


def _numeric(a: np.ndarray) -> np.ndarray:
    return a.astype(np.complex128 if np.iscomplexobj(a) else np.float64)


def parameter_matrix(m: int | float) -> np.ndarray:
    """EX01: det(A(m)) = m - 1; rank drops to three at m = 1."""
    if isinstance(m, (bool, np.bool_)) or not np.isscalar(m) or np.iscomplexobj(m):
        raise TypeError("m must be a finite real scalar.")
    if not np.isfinite(m):
        raise ValueError("m must be finite.")
    return np.array([[1, 2, 0, 0], [0, 1, 0, 0], [0, 0, 1, 1], [0, 0, 1, m]])


def basic_exercise(m: int | float = 2) -> dict:
    """Evaluate rank, both determinants and both inverses where meaningful."""
    a = parameter_matrix(m)
    result = {
        "m": m, "matrix": a, "rank": matrix_rank(a),
        "det_laplace": determinant_laplace(a),
        "det_elimination": determinant_elimination(a),
        "inverse_gj": None, "inverse_adjugate": None,
    }
    if result["rank"] == 4:
        result["inverse_gj"] = inverse_gauss_jordan(a)
        result["inverse_adjugate"] = inverse_adjugate(a)
    return result


def fit_normal_equations(x: np.ndarray, y: np.ndarray) -> dict:
    """EX02: solve (X^T X)w = X^T y with the chapter's own operations.

    x contains scalar features and y contains targets. Constant features
    make the design rank deficient. No pseudoinverse or library least
    squares solver is substituted when the normal matrix is singular.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if x.ndim != 1 or y.ndim != 1 or x.size != y.size or x.size < 2:
        raise ValueError("x and y must be same-length vectors with at least two values.")
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Training data must be finite.")
    design = np.empty((x.size, 2), dtype=float)
    design[:, 0] = 1
    design[:, 1] = x
    transpose = matrix_transpose(design)
    gram = matrix_multiply(transpose, design)
    rhs = matrix_multiply(transpose, y.reshape(-1, 1))
    if matrix_rank(design) != 2:
        raise np.linalg.LinAlgError("Design matrix is rank deficient at working precision.")
    weights = matrix_multiply(_numeric(inverse_gauss_jordan(gram)), rhs)
    fitted = matrix_multiply(design, weights)
    residuals = matrix_add(y.reshape(-1, 1), -fitted)
    sse = matrix_multiply(matrix_transpose(residuals), residuals)[0, 0]
    return {
        "x": x.copy(), "y": y.copy(), "design": design, "gram": gram, "rhs": rhs,
        "weights": weights, "fitted": fitted, "residuals": residuals, "sse": float(sse),
    }


def ml_exercise() -> dict:
    """Fit the stated five-point synthetic dataset; expected w=(1.06, 1.97)."""
    return fit_normal_equations(
        np.array([0, 1, 2, 3, 4]), np.array([1.1, 2.9, 5.2, 6.8, 9.0]),
    )


def lecture_examples() -> dict:
    """Run explicit variants covering the lecture's starting-point problems."""
    a = np.array([[1, 2, -1], [1, 2, 1], [2, 3, 0]])
    rectangular = np.array([[1, 2, 3, 1, 2], [2, 4, 6, 3, 4], [0, 0, 1, 1, 1]])
    equation_a = np.array([[2, 1], [0, 1]])
    equation_b = np.array([[1, 2], [3, 4]])
    x = matrix_add(
        equation_a,
        matrix_multiply(equation_b, _numeric(inverse_gauss_jordan(matrix_transpose(equation_a)))),
    )
    diagonal = np.diag([2, -1, 3])
    return {
        "sample_matrix": a, "sample_det": determinant_elimination(a),
        "sample_inverse": inverse_gauss_jordan(a),
        "rectangular_matrix": rectangular, "rectangular_rank": matrix_rank(rectangular),
        "equation_a": equation_a, "equation_b": equation_b, "equation_x": x,
        "diagonal": diagonal, "diagonal_power_4": matrix_power(diagonal, 4),
        "parameter_determinant": "-3*(m-1)*(m+2)",
        "parameter_excluded_values": [-2, 1],
    }


def lecture_parameter_matrix(m: int | float) -> np.ndarray:
    """The lecture's 3x3 parameter family; its determinant has roots -2 and 1."""
    parameter_matrix(m)
    return np.array([[m + 1, 1, 3], [2, m + 2, 0], [2 * m, 1, 3]])
