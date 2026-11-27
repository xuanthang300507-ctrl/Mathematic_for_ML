"""
Các phép tính giải tích ma trận và công cụ kiểm chứng đạo hàm.

Quy ước:
- Gradient của hàm vô hướng theo vector x được biểu diễn dạng vector shape (n,).
- Gradient của hàm vô hướng theo ma trận X dùng tích vô hướng Frobenius:
      df = sum(grad_X * dX)
  nên grad_X có cùng shape với X.
- Jacobian của f : R^n -> R^m có shape (m, n).
"""

from __future__ import annotations

from typing import Callable

import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]

ScalarFunction = Callable[[FloatArray], float]
VectorFunction = Callable[[FloatArray], npt.ArrayLike]


# ============================================================
# VALIDATION UTILITIES
# ============================================================

def _as_finite_array(
    value: npt.ArrayLike,
    name: str
) -> FloatArray:
    """Chuyển đầu vào thành ndarray float và từ chối NaN/Inf."""
    array = np.asarray(value, dtype=float)

    if not np.all(np.isfinite(array)):
        raise ValueError(f"{name} không được chứa NaN hoặc Inf")

    return array


def validate_vector(
    x: npt.ArrayLike,
    *,
    allow_empty: bool = False
) -> FloatArray:
    """Kiểm tra vector một chiều hữu hạn."""
    array = _as_finite_array(x, "x")

    if array.ndim != 1:
        raise ValueError("x phải là vector một chiều")

    if not allow_empty and array.size == 0:
        raise ValueError("x không được là vector rỗng")

    return array


def _validate_delta(delta: float) -> float:
    """Kiểm tra bước sai phân."""
    if (
        not np.isscalar(delta)
        or not np.isfinite(delta)
        or delta <= 0
    ):
        raise ValueError(
            "delta phải là số hữu hạn và lớn hơn 0"
        )

    return float(delta)


def _scalar_value(
    f: ScalarFunction,
    x: FloatArray
) -> float:
    """Đảm bảo f trả về đúng 1 giá trị vô hướng hữu hạn."""
    value = np.asarray(f(x), dtype=float)

    if value.ndim != 0:
        raise ValueError(
            "f phải trả về một giá trị vô hướng"
        )

    result = float(value)

    if not np.isfinite(result):
        raise ValueError(
            "f trả về NaN hoặc Inf"
        )

    return result


# ============================================================
# NUMERICAL GRADIENT
# ============================================================

def numerical_gradient_forward(
    f: ScalarFunction,
    x: npt.ArrayLike,
    delta: float = 1e-5
) -> FloatArray:
    """
    Sai phân tiến.
    Sai số cắt cụt O(delta).
    """
    point = validate_vector(x)
    step = _validate_delta(delta)

    grad = np.empty_like(point)

    f0 = _scalar_value(f, point)

    for i in range(point.size):
        xp = point.copy()
        xp[i] += step

        grad[i] = (
            _scalar_value(f, xp) - f0
        ) / step

    return grad


def numerical_gradient_central(
    f: ScalarFunction,
    x: npt.ArrayLike,
    delta: float = 1e-5
) -> FloatArray:
    """
    Sai phân trung tâm.
    Sai số cắt cụt O(delta²).
    """
    point = validate_vector(x)
    step = _validate_delta(delta)

    grad = np.empty_like(point)

    for i in range(point.size):
        xp = point.copy()
        xm = point.copy()

        xp[i] += step
        xm[i] -= step

        grad[i] = (
            _scalar_value(f, xp)
            - _scalar_value(f, xm)
        ) / (2.0 * step)

    return grad


# ============================================================
# NUMERICAL JACOBIAN
# ============================================================

def numerical_jacobian(
    f: VectorFunction,
    x: npt.ArrayLike,
    delta: float = 1e-5
) -> FloatArray:
    """
    Jacobian bằng sai phân trung tâm.

    J[i,j] = d f_i / d x_j
    """
    point = validate_vector(x)
    step = _validate_delta(delta)

    y0 = _as_finite_array(
        f(point.copy()),
        "f(x)"
    )

    if y0.ndim != 1 or y0.size == 0:
        raise ValueError(
            "f phải trả về vector một chiều không rỗng"
        )

    m = y0.size
    n = point.size

    jac = np.empty((m, n))

    for j in range(n):
        xp = point.copy()
        xm = point.copy()

        xp[j] += step
        xm[j] -= step

        fp = _as_finite_array(f(xp), "f(x+)")
        fm = _as_finite_array(f(xm), "f(x-)")

        if fp.shape != y0.shape:
            raise ValueError(
                "Shape của f(x+delta) không hợp lệ"
            )

        if fm.shape != y0.shape:
            raise ValueError(
                "Shape của f(x-delta) không hợp lệ"
            )

        jac[:, j] = (
            fp - fm
        ) / (2.0 * step)

    return jac


# ============================================================
# NUMERICAL HESSIAN
# ============================================================

def numerical_hessian(
    f: ScalarFunction,
    x: npt.ArrayLike,
    delta: float = 1e-5
) -> FloatArray:
    """
    Hessian bằng sai phân trung tâm.
    """
    point = validate_vector(x)
    step = _validate_delta(delta)

    n = point.size

    hess = np.empty((n, n))

    for i in range(n):
        for j in range(n):

            xpp = point.copy()
            xpm = point.copy()
            xmp = point.copy()
            xmm = point.copy()

            xpp[i] += step
            xpp[j] += step

            xpm[i] += step
            xpm[j] -= step

            xmp[i] -= step
            xmp[j] += step

            xmm[i] -= step
            xmm[j] -= step

            hess[i, j] = (
                _scalar_value(f, xpp)
                - _scalar_value(f, xpm)
                - _scalar_value(f, xmp)
                + _scalar_value(f, xmm)
            ) / (4.0 * step * step)

    return hess


# ============================================================
# TAYLOR APPROXIMATION
# ============================================================

def taylor_first(
    f0: float,
    grad0: FloatArray,
    x: FloatArray,
    x0: FloatArray
) -> float:
    dx = x - x0

    return float(
        f0 + grad0 @ dx
    )


def taylor_second(
    f0: float,
    grad0: FloatArray,
    hess0: FloatArray,
    x: FloatArray,
    x0: FloatArray
) -> float:
    dx = x - x0

    return float(
        f0
        + grad0 @ dx
        + 0.5 * dx @ hess0 @ dx
    )


# ============================================================
# LINEAR REGRESSION
# ============================================================

def linear_regression_loss(
    X: npt.ArrayLike,
    y: npt.ArrayLike,
    w: npt.ArrayLike
) -> float:

    design = _as_finite_array(X, "X")
    target = validate_vector(y)
    weights = validate_vector(w)

    if design.ndim != 2:
        raise ValueError(
            "X phải là ma trận hai chiều"
        )

    if design.shape != (
        target.size,
        weights.size,
    ):
        raise ValueError(
            "X phải có shape (len(y), len(w))"
        )

    residual = design @ weights - target

    return float(residual @ residual)


def linear_regression_gradient(
    X: npt.ArrayLike,
    y: npt.ArrayLike,
    w: npt.ArrayLike
) -> FloatArray:

    design = _as_finite_array(X, "X")
    target = validate_vector(y)
    weights = validate_vector(w)

    if design.ndim != 2:
        raise ValueError(
            "X phải là ma trận hai chiều"
        )

    if design.shape != (
        target.size,
        weights.size,
    ):
        raise ValueError(
            "X phải có shape (len(y), len(w))"
        )

    return 2.0 * design.T @ (
        design @ weights - target
    )


def linear_regression_hessian(
    X: npt.ArrayLike
) -> FloatArray:
    """
    Hessian của L(w)=||Xw-y||².
    """
    design = _as_finite_array(X, "X")

    if design.ndim != 2 or 0 in design.shape:
        raise ValueError(
            "X phải là ma trận hai chiều không rỗng"
        )

    return 2.0 * design.T @ design


# ============================================================
# PLOTS
# ============================================================

def plot_gradient_error(
    output_path: str = "gradient_error.png"
) -> None:

    import matplotlib.pyplot as plt

    def f(z: FloatArray) -> float:
        return float(
            z[0] ** 3
            + 2.0 * z[1] ** 3
            + z[0] * z[1]
        )

    point = np.array([0.7, -0.4])

    exact = np.array([
        3.0 * point[0] ** 2 + point[1],
        6.0 * point[1] ** 2 + point[0],
    ])

    deltas = np.logspace(-1, -7, 40)

    err_forward = []
    err_central = []

    for step in deltas:
        err_forward.append(
            np.linalg.norm(
                numerical_gradient_forward(
                    f,
                    point,
                    step,
                ) - exact
            )
        )

        err_central.append(
            np.linalg.norm(
                numerical_gradient_central(
                    f,
                    point,
                    step,
                ) - exact
            )
        )

    plt.figure(figsize=(8, 5))

    plt.loglog(
        deltas,
        err_forward,
        "o-",
        ms=3,
        label="Sai phân tiến",
    )

    plt.loglog(
        deltas,
        err_central,
        "o-",
        ms=3,
        label="Sai phân trung tâm",
    )

    plt.loglog(
        deltas,
        deltas,
        "--",
        label="O(delta)",
    )

    plt.loglog(
        deltas,
        deltas ** 2,
        ":",
        label="O(delta²)",
    )

    plt.xlabel("Bước sai phân delta")
    plt.ylabel("Sai số")

    plt.grid(True, which="both")
    plt.legend()

    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()


def plot_taylor_error(
    output_path: str = "taylor_error.png"
) -> None:

    import matplotlib.pyplot as plt

    def f(z: FloatArray) -> float:
        return float(
            z[0]**3 + z[1]**3 + z[0]*z[1]
        )

    def grad(z: FloatArray) -> FloatArray:
        return np.array([
            3*z[0]**2 + z[1],
            3*z[1]**2 + z[0]
        ])

    def hess(z: FloatArray) -> FloatArray:
        return np.array([
            [6*z[0], 1.0],
            [1.0, 6*z[1]]
        ])

    x0 = np.array([1.0, 1.0])

    direction = np.array(
        [1.0, 1.0]
    ) / np.sqrt(2.0)

    distances = np.logspace(-3, -0.5, 35)

    err1 = []
    err2 = []

    for radius in distances:
        x = x0 + radius * direction

        t1 = taylor_first(
            f(x0),
            grad(x0),
            x,
            x0
        )

        t2 = taylor_second(
            f(x0),
            grad(x0),
            hess(x0),
            x,
            x0
        )

        err1.append(abs(f(x) - t1))
        err2.append(abs(f(x) - t2))

    plt.figure(figsize=(8, 5))

    plt.loglog(distances, err1, label="Taylor bậc 1")
    plt.loglog(distances, err2, label="Taylor bậc 2")

    plt.legend()
    plt.grid(True)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()


# ============================================================
# DEMONSTRATIONS
# ============================================================

def basic_problem() -> None:

    def f(x: FloatArray) -> float:
        return float(
            x[0]**2
            + 2*x[1]**2
            + 3*x[2]**2
            + x[0]*x[1]
        )

    x = np.array([1.0, -2.0, 0.5])

    grad_exact = np.array([
        2*x[0] + x[1],
        4*x[1] + x[0],
        6*x[2]
    ])

    hess_exact = np.array([
        [2.0, 1.0, 0.0],
        [1.0, 4.0, 0.0],
        [0.0, 0.0, 6.0]
    ])

    print("\n=== BAI TAP CO BAN ===")
    print("Gradient số:", numerical_gradient_central(f, x))
    print("Gradient giải tích:", grad_exact)

    print("Hessian số:")
    print(numerical_hessian(f, x))

    print("Hessian giải tích:")
    print(hess_exact)


def ml_problem() -> None:

    design = np.array([
        [1.0, 0.0],
        [1.0, 1.0],
        [1.0, 2.0],
        [1.0, 3.0]
    ])

    target = np.array([
        1.0,
        2.0,
        2.5,
        4.0
    ])

    weights = np.array([
        0.5,
        1.0
    ])

    print("\n=== BAI TAP HOI QUY ===")

    print(
        "Loss:",
        linear_regression_loss(
            design,
            target,
            weights
        )
    )

    print(
        "Gradient:",
        linear_regression_gradient(
            design,
            target,
            weights
        )
    )

    hess = linear_regression_hessian(design)

    print("Hessian:")
    print(hess)

    print(
        "Eigenvalues:",
        np.linalg.eigvalsh(hess)
    )


def run_demonstrations() -> None:
    basic_problem()
    ml_problem()

    plot_gradient_error()
    plot_taylor_error()

    print(
        "\nĐã lưu:"
        "\n- gradient_error.png"
        "\n- taylor_error.png"
    )


if __name__ == "__main__":
    run_demonstrations()
