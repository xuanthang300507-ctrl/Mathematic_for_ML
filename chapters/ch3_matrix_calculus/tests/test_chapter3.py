
import numpy as np
from chapters.ch3_matrix_calculus.src import chapter3_matrix_calculus as mc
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
