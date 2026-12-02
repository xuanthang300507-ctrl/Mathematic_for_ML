
import numpy as np
import matplotlib.pyplot as plt
# =====================================================
# 1. KIEM TRA DU LIEU DAU VAO
# =====================================================
def validate_vector(x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 1:
        raise ValueError("x phai la vector 1 chieu")
    return x
# =====================================================
# 2. NUMERICAL GRADIENT
# =====================================================
def numerical_gradient_forward(f, x, delta=1e-5):
    x = validate_vector(x)
    if delta <= 0:
        raise ValueError("delta phai duong")

    grad = np.zeros(len(x))
    for i in range(len(x)):
        xp = x.copy()
        xp[i] += delta
        grad[i] = (f(xp) - f(x)) / delta

    return grad
def numerical_gradient_central(f, x, delta=1e-5):
    x = validate_vector(x)
    if delta <= 0:
        raise ValueError("delta phai duong")

    grad = np.zeros(len(x))
    for i in range(len(x)):
        xp = x.copy()
        xm = x.copy()
        xp[i] += delta
        xm[i] -= delta
        grad[i] = (f(xp) - f(xm)) / (2 * delta)

    return grad
# =====================================================
# 3. NUMERICAL JACOBIAN
# =====================================================
def numerical_jacobian(f, x, delta=1e-5):
    x = validate_vector(x)
    if delta <= 0:
        raise ValueError("delta phai duong")
    y = np.asarray(f(x.copy()), dtype=float)
    if y.ndim != 1:
        raise ValueError("f phai tra ve vector")
    J = np.zeros((len(y), len(x)))
    for i in range(len(x)):
        xp = x.copy()
        xm = x.copy()
        xp[i] += delta
        xm[i] -= delta
        J[:, i] = (
            np.asarray(f(xp)) - np.asarray(f(xm))
        ) / (2 * delta)
    return J
# =====================================================
# 4. NUMERICAL HESSIAN
# =====================================================
def numerical_hessian(f, x, delta=1e-4):
    x = validate_vector(x)
    if delta <= 0:
        raise ValueError("delta phai duong")

    n = len(x)
    H = np.zeros((n, n))
    f0 = f(x)

    for i in range(n):
        # Dao ham bac hai theo tung bien
        xp = x.copy()
        xm = x.copy()
        xp[i] += delta
        xm[i] -= delta

        H[i, i] = (f(xp) - 2 * f0 + f(xm)) / delta**2

        # Dao ham rieng phan hon hop
        for j in range(i + 1, n):
            xpp = x.copy()
            xpm = x.copy()
            xmp = x.copy()
            xmm = x.copy()

            xpp[i] += delta
            xpp[j] += delta

            xpm[i] += delta
            xpm[j] -= delta

            xmp[i] -= delta
            xmp[j] += delta

            xmm[i] -= delta
            xmm[j] -= delta

            value = (
                f(xpp) - f(xpm) - f(xmp) + f(xmm)
            ) / (4 * delta**2)

            H[i, j] = value
            H[j, i] = value

    return H
# =====================================================
# 5. BANG 8 CONG THUC DAO HAM
# =====================================================
def grad_linear(a, x=None):
    """Gradient cua f(x) = a.T @ x."""
    return np.asarray(a, dtype=float)
def grad_quadratic(A, x):
    """Gradient cua f(x) = x.T @ A @ x."""
    return (A + A.T) @ x
def grad_least_squares(A, x, b):
    """Gradient cua ||Ax-b||^2."""
    return 2 * A.T @ (A @ x - b)
def grad_frobenius(X):
    """Gradient cua ||X||_F^2."""
    return 2 * X
def grad_trace_AX(A):
    """Gradient cua trace(AX)."""
    return A.T
def grad_trace_XTAX(A, X):
    """Gradient cua trace(X.T @ A @ X)."""
    return (A + A.T) @ X
def grad_bilinear_matrix(a, b):
    """Gradient cua a.T @ X @ b."""
    return np.outer(a, b)
def grad_determinant(X):
    """Gradient cua det(X), dung ma tran cofactor."""
    X = np.asarray(X, dtype=float)
    if X.ndim != 2 or X.shape[0] != X.shape[1]:
        raise ValueError("X phai la ma tran vuong")
    n = X.shape[0]
    C = np.zeros_like(X)
    for i in range(n):
        for j in range(n):
            minor = np.delete(
                np.delete(X, i, axis=0), j, axis=1
            )
            C[i, j] = ((-1) ** (i + j)) * np.linalg.det(minor)

    return C
# =====================================================
# 6. QUY TAC TICH
# =====================================================
def product_rule_dot(f, g, x, delta=1e-5):
    """Gradient cua h(x) = f(x).T @ g(x)."""
    x = validate_vector(x)
    fx = np.asarray(f(x.copy()), dtype=float)
    gx = np.asarray(g(x.copy()), dtype=float)
    if fx.ndim != 1 or gx.ndim != 1 or fx.shape != gx.shape:
        raise ValueError("f va g phai tra ve vector cung kich thuoc")
    Jf = numerical_jacobian(f, x, delta)
    Jg = numerical_jacobian(g, x, delta)
    return Jf.T @ gx + Jg.T @ fx
# =====================================================
# 7. QUY TAC CHUOI
# =====================================================
def chain_rule_jacobian(J_outer, J_inner):
    """Jacobian ham hop: J_outer @ J_inner."""
    J_outer = np.asarray(J_outer, dtype=float)
    J_inner = np.asarray(J_inner, dtype=float)

    if J_outer.ndim != 2 or J_inner.ndim != 2:
        raise ValueError("Jacobian phai la ma tran")

    if J_outer.shape[1] != J_inner.shape[0]:
        raise ValueError("Kich thuoc khong tuong thich")

    return J_outer @ J_inner
# =====================================================
# 8. TAYLOR BAC 1 VA BAC 2
# =====================================================
def taylor_first(f0, gradient, x, x0):
    """Taylor bac 1."""
    d = validate_vector(x) - validate_vector(x0)
    gradient = validate_vector(gradient)

    if d.shape != gradient.shape:
        raise ValueError("Kich thuoc khong tuong thich")

    return float(f0 + gradient @ d)

def taylor_second(f0, gradient, hessian, x, x0):
    """Taylor bac 2."""
    d = validate_vector(x) - validate_vector(x0)
    gradient = validate_vector(gradient)
    H = np.asarray(hessian, dtype=float)

    if H.shape != (len(d), len(d)):
        raise ValueError("Hessian sai kich thuoc")

    return float(
        f0 + gradient @ d + 0.5 * d @ H @ d
    )
# =====================================================
# 9. UNG DUNG HOI QUY TUYEN TINH
# =====================================================
def linear_regression_loss(X, y, w):
    """L(w) = ||Xw-y||^2."""
    X = np.asarray(X, dtype=float)
    y = validate_vector(y)
    w = validate_vector(w)

    if X.ndim != 2 or X.shape != (len(y), len(w)):
        raise ValueError("Kich thuoc du lieu khong hop le")

    residual = X @ w - y
    return float(residual @ residual)

def linear_regression_gradient(X, y, w):
    """SSE gradient 2X.T(Xw-y); no division by sample count n.

    X(n,p), y(n,), w(p,); returns shape (p,) in O(np) time.
    Incompatible dimensions raise ValueError. For MSE, divide by n.
    """
    X = np.asarray(X, dtype=float)
    y = validate_vector(y)
    w = validate_vector(w)

    if X.ndim != 2 or X.shape != (len(y), len(w)):
        raise ValueError("Kich thuoc du lieu khong hop le")
    return 2 * X.T @ (X @ w - y)

def linear_regression_hessian(X):
    """Hessian = 2X.T @ X."""
    X = np.asarray(X, dtype=float)

    if X.ndim != 2:
        raise ValueError("X phai la ma tran")

    return 2 * X.T @ X
# =====================================================
# 10. VE BIEU DO SAI SO GRADIENT
# =====================================================
def plot_gradient_error() -> None:
    """Vẽ sai số sai phân tiến và trung tâm của hàm thử bậc ba."""
    def f(x: np.ndarray) -> float:
        return float(x[0] ** 3 + 3 * x[1] ** 2)

    x = np.array([2.0, 1.0])
    exact = np.array([12.0, 6.0])

    deltas = np.logspace(-1, -8, 30)

    error_forward = []
    error_central = []

    for d in deltas:
        gf = numerical_gradient_forward(f, x, d)
        gc = numerical_gradient_central(f, x, d)

        error_forward.append(np.linalg.norm(gf - exact))
        error_central.append(np.linalg.norm(gc - exact))

    plt.figure(figsize=(8, 5))
    plt.loglog(deltas, error_forward, label="Forward")
    plt.loglog(deltas, error_central, label="Central")
    plt.loglog(deltas, deltas, "--", label="O(delta)")
    plt.loglog(deltas, deltas**2, ":", label="O(delta^2)")

    plt.xlabel("Delta")
    plt.ylabel("Error")
    plt.title("Numerical Gradient Error")
    plt.legend()
    plt.grid(True, which="both")
    plt.gca().invert_xaxis()
    plt.tight_layout()
    plt.savefig("gradient_error.png", dpi=300)
    plt.show()
# =====================================================
# 11. VE BIEU DO SAI SO TAYLOR
# =====================================================
def plot_taylor_error():
    def f(x):
        return x[0]**3 + x[1]**3 + x[0]*x[1]

    def grad(x):
        return np.array([
            3*x[0]**2 + x[1],
            3*x[1]**2 + x[0]
        ])

    def hessian(x):
        return np.array([
            [6*x[0], 1.0],
            [1.0, 6*x[1]]
        ])

    x0 = np.array([1.0, 1.0])
    f0 = f(x0)
    g0 = grad(x0)
    H0 = hessian(x0)

    distances = np.logspace(-3, -0.5, 30)
    errors1 = []
    errors2 = []

    direction = np.array([1.0, 1.0])
    direction /= np.linalg.norm(direction)

    for r in distances:
        x = x0 + r * direction

        t1 = taylor_first(f0, g0, x, x0)
        t2 = taylor_second(f0, g0, H0, x, x0)

        errors1.append(abs(f(x) - t1))
        errors2.append(abs(f(x) - t2))

    plt.figure(figsize=(8, 5))
    plt.loglog(distances, errors1, label="Taylor bac 1")
    plt.loglog(distances, errors2, label="Taylor bac 2")
    plt.loglog(distances, distances**2, "--", label="O(r^2)")
    plt.loglog(distances, distances**3, ":", label="O(r^3)")

    plt.xlabel("Distance to expansion point")
    plt.ylabel("Approximation error")
    plt.title("Taylor Approximation Error")
    plt.legend()
    plt.grid(True, which="both")
    plt.gca().invert_xaxis()
    plt.tight_layout()
    plt.savefig("taylor_error.png", dpi=300)
    plt.show()
# =====================================================
# 12. HAI BAI TAP TU DAT
# =====================================================

def basic_problem():
    """Bai tap co ban: ham ba bien."""
    def f(x):
        return (
            x[0]**2 + 2*x[1]**2
            + 3*x[2]**2 + x[0]*x[1]
        )
    x = np.array([1.0, -2.0, 0.5])

    grad_exact = np.array([
        2*x[0] + x[1],
        4*x[1] + x[0],
        6*x[2]
    ])

    H_exact = np.array([
        [2, 1, 0],
        [1, 4, 0],
        [0, 0, 6]
    ], dtype=float)

    print("\nBAI TAP CO BAN")
    print("Gradient so:", numerical_gradient_central(f, x))
    print("Gradient giai tich:", grad_exact)
    print("Hessian so:", numerical_hessian(f, x))
    print("Hessian giai tich:\n", H_exact)

def ml_problem():
    """Bai tap ung dung: hoi quy tuyen tinh."""
    X = np.array([
        [1, 0],
        [1, 1],
        [1, 2],
        [1, 3]
    ], dtype=float)

    y = np.array([1, 2, 2.5, 4], dtype=float)
    w = np.array([0.5, 1.0])

    loss = lambda w: linear_regression_loss(X, y, w)

    H = linear_regression_hessian(X)

    print("\nBAI TAP HOI QUY TUYEN TINH")
    print("Loss:", loss(w))
    print("Gradient:", linear_regression_gradient(X, y, w))
    print("Hessian:\n", H)
    print("Eigenvalues:", np.linalg.eigvalsh(H))
# =====================================================
# 13. CHAY CHUONG TRINH
# =====================================================
if __name__ == "__main__":
    basic_problem()
    ml_problem()
    plot_gradient_error()
    plot_taylor_error()
