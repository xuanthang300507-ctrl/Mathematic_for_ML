
import numpy as np
import pytest

from chapters.ch3_matrix_calculus.src import chapter3_matrix_calculus as mc


@pytest.mark.parametrize(
    "formula",
    [
        "linear", "quadratic", "least_squares", "frobenius",
        "trace_ax", "trace_xtax", "bilinear", "determinant",
        "determinant_singular",
    ],
)
def test_analytic_gradients_against_central_difference(formula: str) -> None:
    a = np.array([1.0, -3.0])
    b = np.array([1.0, 2.0, -1.0])
    A = np.array([[2.0, -1.0], [3.0, 4.0]])
    B = np.array([[2.0, -1.0], [3.0, 4.0], [1.0, 2.0]])
    x = np.array([0.5, -2.0])
    X = np.array([[1.0, 2.0, -1.0], [3.0, 0.5, 2.0]])
    singular = np.array([[1.0, 2.0], [2.0, 4.0]])
    cases = {
        "linear": (x, lambda v: a @ v, lambda: mc.grad_linear(a, x)),
        "quadratic": (x, lambda v: v @ A @ v, lambda: mc.grad_quadratic(A, x)),
        "least_squares": (
            x, lambda v: np.sum((B @ v - b) ** 2), lambda: mc.grad_least_squares(B, x, b)
        ),
        "frobenius": (X, lambda M: np.sum(M ** 2), lambda: mc.grad_frobenius(X)),
        "trace_ax": (A, lambda M: np.trace(A @ M), lambda: mc.grad_trace_AX(A)),
        "trace_xtax": (
            X, lambda M: np.trace(M.T @ A @ M), lambda: mc.grad_trace_XTAX(A, X)
        ),
        "bilinear": (X, lambda M: a @ M @ b, lambda: mc.grad_bilinear_matrix(a, b)),
        "determinant": (A, np.linalg.det, lambda: mc.grad_determinant(A)),
        "determinant_singular": (
            singular, np.linalg.det, lambda: mc.grad_determinant(singular)
        ),
    }
    point, objective, analytic = cases[formula]
    expected = mc.numerical_gradient_central(
        lambda flat: objective(flat.reshape(point.shape)), point.ravel(), delta=1e-5
    ).reshape(point.shape)
    relative_error = np.linalg.norm(analytic() - expected) / np.linalg.norm(expected)
    assert relative_error < 1e-6


def test_product_rule_dot_matches_composite_gradient() -> None:
    def f(x: np.ndarray) -> np.ndarray:
        return np.array([x[0] ** 2, x[1] + x[2]])

    def g(x: np.ndarray) -> np.ndarray:
        return np.array([x[1], x[0] * x[2]])

    x = np.array([2.0, -1.0, 3.0])
    result = mc.product_rule_dot(f, g, x)
    expected = mc.numerical_gradient_central(lambda v: f(v) @ g(v), x)
    np.testing.assert_allclose(result, expected, atol=1e-8, rtol=0)
    np.testing.assert_allclose(result, [2.0, 10.0, 10.0], atol=1e-8, rtol=0)


def test_chain_rule_jacobian_matches_composite_jacobian() -> None:
    def f(x: np.ndarray) -> np.ndarray:
        return x[[1, 2, 0]]

    def g(x: np.ndarray) -> np.ndarray:
        return np.array([x[0] + x[2], x[1] - x[2]])

    x = np.array([1.0, 2.0, 3.0])
    j_f = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]])
    j_g = np.array([[1, 0, 1], [0, 1, -1]])
    result = mc.chain_rule_jacobian(j_g, j_f)
    expected = mc.numerical_jacobian(lambda v: g(f(v)), x)
    np.testing.assert_array_equal(result, [[1, 1, 0], [-1, 0, 1]])
    np.testing.assert_allclose(result, expected, atol=1e-8, rtol=0)


def test_numerical_gradient_convergence_order() -> None:
    def f(x: np.ndarray) -> float:
        return float(x[0] ** 3 + 3 * x[1] ** 2)

    x = np.array([2.0, 1.0])
    exact = np.array([12.0, 6.0])
    for gradient, ratio in [
        (mc.numerical_gradient_forward, 2.0),
        (mc.numerical_gradient_central, 4.0),
    ]:
        errors = [
            np.linalg.norm(gradient(f, x, delta) - exact)
            for delta in [0.02, 0.01, 0.005]
        ]
        np.testing.assert_allclose(np.array(errors[:-1]) / errors[1:], ratio, rtol=0.01)


# =========================================================
# 1. TEST NUMERICAL GRADIENT
# =========================================================
def test_numerical_gradient_central():
    def f(x):
        return x[0]**3 + np.sin(x[1])
    x = np.array([2.0, 0.5])
    expected = np.array([12.0, np.cos(0.5)])
    result = mc.numerical_gradient_central(f, x)
    assert np.allclose(result, expected, atol=1e-5)
def test_numerical_gradient_forward():
    def f(x):
        return x[0]**3 + np.sin(x[1])
    x = np.array([2.0, 0.5])
    expected = np.array([12.0, np.cos(0.5)])
    result = mc.numerical_gradient_forward(f, x)
    assert np.allclose(result, expected, atol=1e-3)
# =========================================================
# 2. TEST NUMERICAL JACOBIAN
# =========================================================
def test_numerical_jacobian():
    def f(x):
        return np.array([
            x[0]**2 + x[1],
            x[0] * x[1]
        ])
    x = np.array([2.0, 3.0])
    expected = np.array([
        [4.0, 1.0],
        [3.0, 2.0]
    ])
    result = mc.numerical_jacobian(f, x)
    assert np.allclose(result, expected, atol=1e-5)
# =========================================================
# 3. TEST NUMERICAL HESSIAN
# =========================================================
def test_numerical_hessian():
    def f(x):
        return x[0]**2 + 3*x[1]**2 + x[0]*x[1]
    x = np.array([1.0, 2.0])
    expected = np.array([
        [2.0, 1.0],
        [1.0, 6.0]
    ])
    result = mc.numerical_hessian(f, x)
    assert np.allclose(result, expected, atol=1e-4)
# =========================================================
# 4. TEST ANALYTICAL GRADIENT
# =========================================================
def test_grad_linear():
    a = np.array([2.0, 3.0, 4.0])
    x = np.array([1.0, 2.0, 3.0])
    result = mc.grad_linear(a, x)
    assert np.allclose(result, a)
def test_grad_quadratic():
    A = np.array([
        [2.0, 1.0],
        [3.0, 4.0]
    ])
    x = np.array([1.0, 2.0])
    expected = (A + A.T) @ x
    result = mc.grad_quadratic(A, x)
    assert np.allclose(result, expected)
def test_grad_least_squares():
    A = np.array([
        [1.0, 2.0],
        [3.0, 4.0]
    ])
    x = np.array([1.0, 1.0])
    b = np.array([1.0, 2.0])
    expected = 2 * A.T @ (A @ x - b)
    result = mc.grad_least_squares(A, x, b)
    assert np.allclose(result, expected)
# =========================================================
# 5. TEST TAYLOR APPROXIMATION
# =========================================================
def test_taylor_first():
    f0 = 5.0
    g0 = np.array([2.0, 3.0])
    x0 = np.array([1.0, 1.0])
    x = np.array([2.0, 3.0])
    expected = 13.0
    result = mc.taylor_first(f0, g0, x, x0)
    assert np.isclose(result, expected)
def test_taylor_second():
    f0 = 5.0
    g0 = np.array([2.0, 3.0])
    H0 = np.array([
        [2.0, 0.0],
        [0.0, 4.0]
    ])
    x0 = np.array([1.0, 1.0])
    x = np.array([2.0, 3.0])
    expected = 22.0
    result = mc.taylor_second(f0, g0, H0, x, x0)
    assert np.isclose(result, expected)
# =========================================================
# 6. TEST HESSIAN SYMMETRY
# =========================================================
def test_hessian_symmetry():
    def f(x):
        return x[0]**2 + 3*x[1]**2 + x[0]*x[1]
    x = np.array([1.0, 2.0])
    H = mc.numerical_hessian(f, x)
    assert np.allclose(H, H.T, atol=1e-5)
