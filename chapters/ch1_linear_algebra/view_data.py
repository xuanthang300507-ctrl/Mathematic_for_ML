"""Kiểm tra dữ liệu và chuyển kết quả cho các bài thực hành ma trận."""

from fractions import Fraction
from typing import Any

import numpy as np
from numpy.typing import NDArray

MAX_MATRIX_DIMENSION = 12


def real_matrix(value: Any, label: str) -> NDArray[np.generic]:
    """Nhận danh sách các hàng có cùng số phần tử thực hữu hạn."""
    if not isinstance(value, list) or not 1 <= len(value) <= MAX_MATRIX_DIMENSION:
        raise ValueError(f"{label} cần từ 1 đến {MAX_MATRIX_DIMENSION} hàng.")
    if not isinstance(value[0], list) or not 1 <= len(value[0]) <= MAX_MATRIX_DIMENSION:
        raise ValueError(f"{label} cần từ 1 đến {MAX_MATRIX_DIMENSION} cột.")
    width = len(value[0])
    for row in value:
        if not isinstance(row, list) or len(row) != width:
            raise ValueError(f"Các hàng của {label} phải có cùng số phần tử.")
        if any(type(number) not in (int, float) for number in row):
            raise ValueError(f"{label} chỉ nhận số thực.")
    matrix = np.asarray(value)
    if matrix.dtype.kind not in "iuf" or not np.isfinite(matrix).all():
        raise ValueError(f"Mọi phần tử của {label} phải là số hữu hạn trong phạm vi tính toán.")
    return matrix


def entry(label: str, value: Any) -> dict[str, Any]:
    """Tạo một trường hiển thị từ số, ma trận hoặc kết luận."""
    return {"label": label, "value": _json_value(value)}


def _json_value(value: Any) -> Any:
    if isinstance(value, np.ndarray):
        return [_json_value(item) for item in value.tolist()]
    if isinstance(value, list):
        return [_json_value(item) for item in value]
    if isinstance(value, Fraction):
        return _json_value(value.numerator) if value.denominator == 1 else str(value)
    if isinstance(value, np.generic):
        return _json_value(value.item())
    if isinstance(value, float) and not np.isfinite(value):
        raise ValueError("Kết quả vượt phạm vi số. Hãy thử các giá trị có độ lớn nhỏ hơn.")
    if isinstance(value, int) and abs(value) > 2**53 - 1:
        return str(value)
    return value
