"""Bài thực hành ma trận và định thức cho giao diện Chương 1."""

from collections.abc import Callable
from typing import Any

import numpy as np
from numpy.typing import NDArray

from .src.determinant_elimination import determinant_elimination
from .src.determinant_laplace import determinant_laplace
from .src.inverse_gauss_jordan import inverse_gauss_jordan
from .src.is_diagonal import is_diagonal
from .src.is_lower_triangular import is_lower_triangular
from .src.is_row_echelon import is_row_echelon
from .src.is_symmetric import is_symmetric
from .src.is_upper_triangular import is_upper_triangular
from .src.matrix_multiply import matrix_multiply
from .src.matrix_rank import matrix_rank
from .src.matrix_transpose import matrix_transpose
from .view_data import entry, real_matrix

Matrix = NDArray[np.generic]
Result = dict[str, Any]


def _multiply(a: Matrix, data: dict[str, Any]) -> Result:
    b = real_matrix(data.get("b"), "Ma trận B")
    compatible = a.shape[1] == b.shape[0]
    checks = [
        entry("Kích thước A", f"{a.shape[0]} × {a.shape[1]}"),
        entry("Kích thước B", f"{b.shape[0]} × {b.shape[1]}"),
        entry("Số cột A bằng số hàng B", compatible),
    ]
    if not compatible:
        return {
            "answer": "Tích AB chưa xác định với hai kích thước này.",
            "checks": checks,
            "notes": [f"Hãy nhập B có {a.shape[1]} hàng hoặc sửa số cột của A."],
        }
    return {
        "answer": f"Tính được AB, kích thước {a.shape[0]} × {b.shape[1]}.",
        "checks": checks,
        "results": [entry("Tích AB", matrix_multiply(a, b))],
        "notes": ["Mỗi ô là tổng các tích của một hàng của A với một cột của B."],
    }


def _numerical_rank(a: Matrix) -> int:
    return matrix_rank(a)


def _inverse(a: Matrix, _data: dict[str, Any]) -> Result:
    square = a.shape[0] == a.shape[1]
    checks = [entry("A là ma trận vuông", square)]
    if not square:
        return {"answer": "A không có nghịch đảo hai phía vì số hàng và số cột khác nhau.",
                "checks": checks}

    exact = a.dtype.kind in "iu"
    rank = matrix_rank(a) if exact else _numerical_rank(a)
    checks.append(entry("Hạng của A" if exact else "Hạng số của A", rank))
    checks.append(entry("Hạng bằng số cột", rank == a.shape[1]))
    notes = [] if exact else [
        "Hạng số dùng khử hàng với ngưỡng tương đối theo độ lớn dữ liệu; "
        "không phải chứng nhận hạng đại số chính xác."
    ]
    if rank < a.shape[1]:
        return {
            "answer": (
                "A không khả nghịch vì hạng nhỏ hơn số cột." if exact else
                "Không tìm được nghịch đảo ở độ chính xác hiện tại: "
                "hạng số nhỏ hơn số cột."
            ),
            "checks": checks,
            "notes": notes,
        }
    try:
        inverse = inverse_gauss_jordan(a)
    except np.linalg.LinAlgError:
        return {
            "answer": "Không tìm được nghịch đảo. Gauss–Jordan gặp cột thiếu pivot khác 0.",
            "checks": checks,
            "notes": notes + ["Với dữ liệu thập phân, kết luận phản ánh độ chính xác của phép tính số."],
        }
    a_values = a.astype(float)
    inverse_values = inverse.astype(float)
    if not np.isfinite(inverse_values).all():
        return {
            "answer": "Chưa xác nhận được nghịch đảo: kết quả vượt độ chính xác tính toán.",
            "checks": checks,
            "notes": notes,
        }
    identity = np.eye(a.shape[0])
    with np.errstate(over="raise", invalid="raise"):
        residual = float(np.max(np.abs(a_values @ inverse_values - identity)))
        right_residual = float(np.max(np.abs(inverse_values @ a_values - identity)))
    residuals = [
        entry("Sai lệch lớn nhất của AA⁻¹ so với I", residual),
        entry("Sai lệch lớn nhất của A⁻¹A so với I", right_residual),
    ]
    verified = max(residual, right_residual) <= 100 * np.finfo(float).eps * a.shape[0]
    checks.append(entry("Cả hai tích kiểm tra gần ma trận đơn vị", verified))
    if not verified:
        return {
            "answer": "Chưa xác nhận được nghịch đảo: sai lệch kiểm tra vượt ngưỡng cho phép.",
            "checks": checks,
            "results": residuals,
            "notes": notes + ["Không dùng ma trận ứng viên khi một trong hai tích kiểm tra chưa gần I."],
        }
    a_scale = float(np.max(np.abs(a_values)))
    inverse_scale = float(np.max(np.abs(inverse_values)))
    log_condition = (
        np.log(a_scale) + np.log(inverse_scale)
        + np.log(np.max(np.sum(np.abs(a_values / a_scale), axis=1)))
        + np.log(np.max(np.sum(np.abs(inverse_values / inverse_scale), axis=1)))
    )
    if log_condition > -0.5 * np.log(np.finfo(float).eps):
        notes.append("A kém điều kiện: sai lệch kiểm tra nhỏ vẫn không bảo đảm nghiệm ít nhạy với dữ liệu.")
    return {
        "answer": "Tính được ma trận nghịch đảo bằng Gauss–Jordan.",
        "checks": checks,
        "results": [entry("A⁻¹", inverse), *residuals],
        "notes": notes + ["Sai lệch càng nhỏ thì tích kiểm tra càng gần ma trận đơn vị."],
    }


def _determinant(a: Matrix, _data: dict[str, Any]) -> Result:
    square = a.shape[0] == a.shape[1]
    checks = [entry("A là ma trận vuông", square)]
    if not square:
        return {"answer": "Định thức chỉ xác định cho ma trận vuông.", "checks": checks}

    results = [entry("Định thức bằng phép khử", determinant_elimination(a))]
    if a.shape[0] > 8:
        return {
            "answer": "Đã tính định thức bằng phép khử.",
            "checks": checks,
            "results": results,
            "notes": ["Khai triển Laplace trong dự án áp dụng đến ma trận cấp 8."],
        }
    results.append(entry("Định thức bằng khai triển Laplace", determinant_laplace(a)))
    return {
        "answer": "Đã tính định thức theo hai cách.",
        "checks": checks,
        "results": results,
        "notes": ["Với dữ liệu thập phân, hai giá trị có thể chênh nhẹ do làm tròn."],
    }


def _recognize(a: Matrix, _data: dict[str, Any]) -> Result:
    square = a.shape[0] == a.shape[1]
    checks = [
        entry("A là ma trận vuông", square),
        entry("A có dạng bậc thang", is_row_echelon(a)),
    ]
    if square:
        checks.extend([
            entry("A đối xứng", is_symmetric(a)),
            entry("A là ma trận đường chéo", is_diagonal(a)),
            entry("A là ma trận tam giác trên", is_upper_triangular(a)),
            entry("A là ma trận tam giác dưới", is_lower_triangular(a)),
        ])
    return {
        "answer": "Đã đối chiếu các tính chất của A.",
        "checks": checks,
        "results": [entry("Ma trận chuyển vị Aᵀ", matrix_transpose(a))],
        "notes": ["Dạng bậc thang dùng được cho ma trận chữ nhật. "
                  "Thử so sánh A với Aᵀ để hiểu phép kiểm tra đối xứng."],
    }


OPERATIONS: dict[str, Callable[[Matrix, dict[str, Any]], Result]] = {
    "multiply": _multiply,
    "inverse": _inverse,
    "determinant": _determinant,
    "recognize": _recognize,
}


def calculate(data: dict[str, Any]) -> Result:
    """Chạy một bài bằng ma trận A và thêm B khi thực hiện phép nhân."""
    operation = data.get("operation")
    if not isinstance(operation, str) or operation not in OPERATIONS:
        raise ValueError("Hãy chọn một phép tính của Chương 1.")
    a = real_matrix(data.get("a"), "Ma trận A")
    try:
        return OPERATIONS[operation](a, data)
    except (FloatingPointError, OverflowError) as exc:
        raise ValueError("Giá trị quá lớn hoặc quá nhỏ để tính ổn định.") from exc
