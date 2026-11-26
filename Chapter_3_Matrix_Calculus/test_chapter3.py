
import numpy as np
import chapter3_matrix_calculus as mc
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
# =========================================================
# 7. GRADIENT CHECKING - KIEM CHUNG DU 8 CONG THUC
# =========================================================
def numerical_matrix_gradient(func, X, delta=1e-6):
    """Tinh gradient so cho ham nhan ma tran va tra ve scalar."""
    X = np.asarray(X, dtype=float)
    result = np.zeros_like(X)
    for i in range(X.shape[0]):
        for j in range(X.shape[1]):
            X_plus = X.copy()
            X_minus = X.copy()
            X_plus[i, j] += delta
            X_minus[i, j] -= delta
            result[i, j] = (
                func(X_plus) - func(X_minus)
            ) / (2 * delta)
    return result
def test_grad_linear_checking():
    a = np.array([2.0, -1.0, 3.0])
    x = np.array([0.5, 1.0, -2.0])
    f = lambda z: a @ z
    numerical = mc.numerical_gradient_central(f, x)
    analytical = mc.grad_linear(a)
    assert np.allclose(numerical, analytical, atol=1e-5)

def test_grad_quadratic_checking():
    A = np.array([[2.0, 1.0], [3.0, 4.0]])
    x = np.array([1.0, 2.0])
    f = lambda z: z @ A @ z
    numerical = mc.numerical_gradient_central(f, x)
    analytical = mc.grad_quadratic(A, x)
    assert np.allclose(numerical, analytical, atol=1e-5)

def test_grad_least_squares_checking():
    A = np.array([[1.0, 2.0], [3.0, 1.0]])
    x = np.array([0.5, 1.0])
    b = np.array([2.0, 1.0])
    f = lambda z: np.linalg.norm(A @ z - b) ** 2
    numerical = mc.numerical_gradient_central(f, x)
    analytical = mc.grad_least_squares(A, x, b)
    assert np.allclose(numerical, analytical, atol=1e-5)

def test_grad_frobenius_checking():
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    f = lambda Z: np.linalg.norm(Z, "fro") ** 2
    numerical = numerical_matrix_gradient(f, X)
    analytical = mc.grad_frobenius(X)
    assert np.allclose(numerical, analytical, atol=1e-5)

def test_grad_trace_AX_checking():
    A = np.array([[1.0, 2.0], [3.0, 4.0]])
    X = np.array([[2.0, 1.0], [0.5, 3.0]])
    f = lambda Z: np.trace(A @ Z)
    numerical = numerical_matrix_gradient(f, X)
    analytical = mc.grad_trace_AX(A)
    assert np.allclose(numerical, analytical, atol=1e-5)

def test_grad_trace_XTAX_checking():
    A = np.array([[2.0, 1.0], [3.0, 4.0]])
    X = np.array([[1.0, 2.0], [0.5, 1.5]])
    f = lambda Z: np.trace(Z.T @ A @ Z)
    numerical = numerical_matrix_gradient(f, X)
    analytical = mc.grad_trace_XTAX(A, X)
    assert np.allclose(numerical, analytical, atol=1e-5)

def test_grad_bilinear_matrix_checking():
    a = np.array([1.0, 2.0])
    b = np.array([3.0, -1.0])
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    f = lambda Z: a @ Z @ b
    numerical = numerical_matrix_gradient(f, X)
    analytical = mc.grad_bilinear_matrix(a, b)
    assert np.allclose(numerical, analytical, atol=1e-5)
def test_grad_determinant_checking():
    X = np.array([[2.0, 1.0], [1.0, 3.0]])
    f = lambda Z: np.linalg.det(Z)
    numerical = numerical_matrix_gradient(f, X)
    analytical = mc.grad_determinant(X)
    assert np.allclose(numerical, analytical, atol=1e-5)

# =========================================================
# 8. KIEM CHUNG QUY TAC TICH
# =========================================================
def test_product_rule_dot_checking():
    def f(x):
        return np.array([
            x[0] ** 2,
            np.sin(x[1])
        ])
    def g(x):
        return np.array([
            np.exp(x[0]),
            x[0] * x[1]
        ])
    def h(x):
        return f(x) @ g(x)
    x = np.array([0.5, 0.8])
    result = mc.product_rule_dot(f, g, x)
    expected = mc.numerical_gradient_central(h, x)
    assert np.allclose(result, expected, atol=1e-5)
    
# =========================================================
# 9. KIEM CHUNG QUY TAC CHUOI
# =========================================================
def test_chain_rule_jacobian_checking():
    def inner(x):
        return np.array([
            x[0] + x[1] ** 2,
            x[0] * x[1]
        ])
    def outer(z):
        return np.array([
            z[0] ** 2 + z[1],
            np.sin(z[0] * z[1])
        ])
    def composed(x):
        return outer(inner(x))
    x = np.array([1.0, 0.5])
    z = inner(x)
    J_inner = mc.numerical_jacobian(inner, x)
    J_outer = mc.numerical_jacobian(outer, z)
    result = mc.chain_rule_jacobian(
        J_outer, J_inner
    )
    expected = mc.numerical_jacobian(composed, x)
    assert np.allclose(result, expected, atol=1e-5)

