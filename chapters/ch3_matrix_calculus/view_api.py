"""Bộ chuyển đổi đầu vào web cho các bài thực hành giải tích ma trận."""

from __future__ import annotations

from math import hypot
from typing import Any

import numpy as np
from numpy.typing import NDArray

from .src import chapter3_matrix_calculus as math3


def _array(
    data: dict[str, Any],
    field: str,
    label: str,
    ndim: int,
) -> NDArray[np.float64]:
    try:
        array = np.asarray(data.get(field), dtype=float)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{label} phải chứa các số thực hữu hạn.") from exc
    if array.ndim != ndim or array.size == 0 or not np.isfinite(array).all():
        shape = "một dãy số" if ndim == 1 else "một bảng có số cột bằng nhau ở mọi hàng"
        raise ValueError(f"{label} cần là {shape} và các số phải hữu hạn.")
    return array


def _point(data: dict[str, Any], field: str, label: str) -> NDArray[np.float64]:
    point = _array(data, field, label, ndim=1)
    if point.shape != (2,):
        raise ValueError(f"{label} cần đúng hai tọa độ cho hàm thử.")
    return point


def _step(data: dict[str, Any], x: NDArray[np.float64]) -> float:
    try:
        step = float(data.get("step"))
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("Bước sai phân h phải là một số dương hữu hạn.") from exc
    if not np.isfinite(step) or step <= 0:
        raise ValueError("Bước sai phân h phải là một số dương hữu hạn.")
    if step * step == 0 or np.any(x + step == x) or np.any(x - step == x):
        raise ValueError("Bước h quá nhỏ so với tọa độ đang xét. Hãy tăng h.")
    return step


def _sample_function(x: NDArray[np.float64]) -> float:
    """Hàm mẫu f(x₁, x₂) = x₁³ + 3x₂²."""
    return float(x[0] ** 3 + 3 * x[1] ** 2)


def _exact_gradient(x: NDArray[np.float64]) -> NDArray[np.float64]:
    return np.array([3 * x[0] ** 2, 6 * x[1]])


def _exact_hessian(x: NDArray[np.float64]) -> NDArray[np.float64]:
    return np.diag([6 * x[0], 6.0])


def _row(label: str, value: Any) -> dict[str, Any]:
    return {"label": label, "value": value}


def _closer(first: float, second: float, first_name: str, second_name: str) -> str:
    if first == second:
        return "Hai phương pháp cho cùng sai số với dữ liệu này."
    return f"{first_name if first < second else second_name} gần giá trị giải tích hơn với dữ liệu này."


def _gradient(data: dict[str, Any]) -> dict[str, Any]:
    x = _point(data, "point", "Điểm x")
    step = _step(data, x)
    exact = _exact_gradient(x)
    forward = math3.numerical_gradient_forward(_sample_function, x, step)
    central = math3.numerical_gradient_central(_sample_function, x, step)
    forward_error = hypot(*(forward - exact))
    central_error = hypot(*(central - exact))
    return {
        "question": "Sai phân nào gần gradient giải tích hơn?",
        "answer": _closer(forward_error, central_error, "Sai phân tiến", "Sai phân trung tâm"),
        "checks": [
            _row("Bước h đã dùng", step),
            _row("Bậc sai số cắt cụt của hàm mẫu", "Tiến O(h) · Trung tâm O(h²)"),
        ],
        "results": [
            _row("Gradient giải tích", exact.tolist()),
            _row("Sai phân tiến", forward.tolist()),
            _row("Sai số chuẩn Euclid của sai phân tiến", forward_error),
            _row("Sai phân trung tâm", central.tolist()),
            _row("Sai số chuẩn Euclid của sai phân trung tâm", central_error),
        ],
        "notes": ["Thử giảm h một nửa để quan sát tốc độ giảm sai số. Khi h rất nhỏ, sai số làm tròn có thể chi phối."],
    }


def _hessian(data: dict[str, Any]) -> dict[str, Any]:
    x = _point(data, "point", "Điểm x")
    step = _step(data, x)
    exact = _exact_hessian(x)
    estimated = math3.numerical_hessian(_sample_function, x, step)
    if x[0] > 0:
        answer = "Hessian xác định dương tại điểm đang xét."
    elif x[0] == 0:
        answer = "Hessian bán xác định dương tại điểm đang xét, với một trị riêng bằng 0."
    else:
        answer = "Hessian có trị riêng trái dấu tại điểm đang xét."
    return {
        "question": "Hessian cho biết gì về độ cong tại điểm này?",
        "answer": answer,
        "checks": [
            _row("Bước h đã dùng", step),
            _row("Trị riêng nhỏ nhất của Hessian giải tích", float(min(exact.diagonal()))),
        ],
        "results": [
            _row("Hessian giải tích", exact.tolist()),
            _row("Hessian sai phân", estimated.tolist()),
            _row("Sai lệch lớn nhất theo phần tử", float(np.max(np.abs(estimated - exact)))),
        ],
        "notes": ["Kết luận theo dấu trị riêng áp dụng tại điểm đang xét. Độ cong theo x₁ đổi dấu khi x₁ đi qua 0."],
    }


def _taylor(data: dict[str, Any]) -> dict[str, Any]:
    x0 = _point(data, "center", "Tâm x₀")
    x = _point(data, "point", "Điểm x")
    f0, exact = _sample_function(x0), _sample_function(x)
    gradient, hessian = _exact_gradient(x0), _exact_hessian(x0)
    first = math3.taylor_first(f0, gradient, x, x0)
    second = math3.taylor_second(f0, gradient, hessian, x, x0)
    error_first, error_second = abs(first - exact), abs(second - exact)
    return {
        "question": "Taylor bậc nào xấp xỉ tốt hơn tại điểm đã chọn?",
        "answer": _closer(error_first, error_second, "Taylor bậc một", "Taylor bậc hai"),
        "checks": [
            _row("Khoảng cách Euclid từ x đến x₀", hypot(*(x - x0))),
        ],
        "results": [
            _row("Giá trị thật f(x)", exact),
            _row("Taylor bậc một", first),
            _row("Sai số tuyệt đối bậc một", error_first),
            _row("Taylor bậc hai", second),
            _row("Sai số tuyệt đối bậc hai", error_second),
        ],
        "notes": ["Thử đưa x gần x₀ hơn và so sánh lại sai số."],
    }


def _regression(data: dict[str, Any]) -> dict[str, Any]:
    X = _array(data, "design", "Ma trận đặc trưng X", ndim=2)
    y = _array(data, "targets", "Vector quan sát y", ndim=1)
    w = _array(data, "weights", "Vector hệ số w", ndim=1)
    n, p = X.shape
    if y.shape != (n,) or w.shape != (p,):
        raise ValueError("y cần có số phần tử bằng số hàng của X. w cần có số phần tử bằng số cột của X.")
    loss = math3.linear_regression_loss(X, y, w)
    if not np.isfinite(loss):
        raise ValueError("Tổng bình phương sai số vượt phạm vi tính toán.")
    gradient = math3.linear_regression_gradient(X, y, w)
    hessian = math3.linear_regression_hessian(X)
    direction = -gradient
    answer = "Theo hướng đối diện gradient để giảm SSE với bước đủ nhỏ."
    if not np.any(gradient):
        answer = "Gradient bằng 0. Bộ hệ số đang thử đạt một cực tiểu của SSE."
    return {
        "question": "Nên thay đổi hệ số theo hướng nào để giảm SSE?",
        "answer": answer,
        "checks": [
            _row("Số mẫu và số đặc trưng", f"{n} mẫu · {p} đặc trưng"),
            _row("Tích Xw cùng kích thước với y", "Đạt"),
        ],
        "results": [
            _row("Dự đoán Xw", (X @ w).tolist()),
            _row("Tổng bình phương sai số SSE", loss),
            _row("Gradient SSE", gradient.tolist()),
            _row("Hướng đối diện gradient", direction.tolist()),
            _row("Hessian SSE", hessian.tolist()),
        ],
        "notes": ["Hàm thử dùng tổng bình phương sai số. Để tính MSE và gradient MSE, chia các giá trị tương ứng cho số mẫu."],
    }


_OPERATIONS = {
    "gradient": _gradient,
    "hessian": _hessian,
    "taylor": _taylor,
    "regression": _regression,
}


def calculate(data: dict[str, Any]) -> dict[str, Any]:
    """Trả câu trả lời, các phép kiểm tra và giá trị JSON theo phép toán yêu cầu.

    Các bài đạo hàm/Taylor dùng điểm trong ℝ². Bài hồi quy nhận X(n, p),
    y(n,) và w(p,). Dữ liệu sai hoặc vượt miền số hữu hạn gây ValueError.
    """
    operation = data.get("operation")
    if not isinstance(operation, str) or operation not in _OPERATIONS:
        raise ValueError("Hãy chọn một bài thực hành Chương 3.")
    try:
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            return _OPERATIONS[operation](data)
    except ArithmeticError as exc:
        raise ValueError("Giá trị vượt phạm vi tính toán. Hãy kiểm tra lại tọa độ và bước h.") from exc
