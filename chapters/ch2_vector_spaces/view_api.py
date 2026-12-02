"""Bài thực hành không gian vector cho giao diện Chương 2."""

from collections.abc import Callable
from typing import Any

import numpy as np
from numpy.typing import NDArray

from chapters.ch1_linear_algebra.view_data import entry, real_matrix

from .src.vector_spaces import (
    change_of_basis_matrix,
    cholesky_decompose,
    extract_basis_and_dim,
    gram_schmidt_orthonormal,
    image_and_kernel_basis,
    is_positive_definite_sylvester,
    matrix_rank_rows,
    orthogonal_diagonalize_symmetric,
)

Matrix = NDArray[np.float64]
Result = dict[str, Any]


def _basis(a: Matrix, _data: dict[str, Any]) -> Result:
    basis, dimension = extract_basis_and_dim(a)
    count, ambient = a.shape
    independent = count == dimension
    spans_whole_space = dimension == ambient
    if independent and spans_whole_space:
        answer = f"Cả hệ là một cơ sở của ℝ^{ambient}."
    elif spans_whole_space:
        answer = f"Hệ sinh ℝ^{ambient} nhưng phụ thuộc tuyến tính."
    elif independent:
        answer = f"Hệ độc lập và là cơ sở của một không gian con chiều {dimension}."
    else:
        answer = f"Hệ phụ thuộc và chỉ sinh một không gian con chiều {dimension}."
    return {
        "answer": answer,
        "checks": [
            entry("Số vector đã nhập", count),
            entry("Số tọa độ của mỗi vector", ambient),
            entry("Hạng bằng số vector", independent),
            entry("Hạng bằng số tọa độ", spans_whole_space),
        ],
        "results": [
            entry("Số chiều của không gian sinh", dimension),
            entry("Cơ sở của không gian sinh (mỗi hàng là một vector)",
                  basis if dimension else "Cơ sở rỗng của không gian chỉ chứa vector 0."),
        ],
    }


def _gram_schmidt(a: Matrix, _data: dict[str, Any]) -> Result:
    try:
        q = gram_schmidt_orthonormal(a)
    except ValueError:
        return {
            "answer": "Thuật toán gặp một vector dư gần hoặc bằng 0.",
            "checks": [entry("Mỗi bước có vector dư đủ lớn để chuẩn hóa", False)],
            "notes": ["Thử chọn một hệ độc lập từ bài Cơ sở, sau đó nhập lại các vector đó."],
        }
    gram = q @ q.T
    error = np.max(np.abs(gram - np.eye(len(q))))
    return {
        "answer": "Đã tính hệ trực chuẩn theo Gram–Schmidt.",
        "checks": [entry("Mỗi bước có vector dư đủ lớn để chuẩn hóa", True)],
        "results": [
            entry("Hệ Q (mỗi hàng là một vector)", q),
            entry("Tích QQᵀ", gram),
            entry("Sai lệch lớn nhất của QQᵀ so với I", error),
        ],
        "notes": ["Đường chéo QQᵀ gần 1 cho biết chuẩn gần 1. Các phần tử ngoài đường chéo gần 0 cho biết các hàng gần trực giao."],
    }


def _subspaces(a: Matrix, _data: dict[str, Any]) -> Result:
    image, kernel = image_and_kernel_basis(a)
    rank, nullity = image.shape[1], kernel.shape[1]
    rows, columns = a.shape
    return {
        "answer": f"Ảnh có số chiều {rank}. Hạt nhân có số chiều {nullity}.",
        "checks": [
            entry("Số biến trong phương trình Ax = 0", columns),
            entry("dim(Im A) + dim(Ker A) bằng số cột A", rank + nullity == columns),
        ],
        "results": [
            entry("Cơ sở ảnh (vector cột)", image if rank else "Cơ sở rỗng"),
            entry("Cơ sở hạt nhân K (vector cột)", kernel if nullity else "Cơ sở rỗng"),
            entry("Sai lệch lớn nhất trong AK so với 0", np.max(np.abs(a @ kernel), initial=0.0)),
        ],
        "notes": [f"A biểu diễn ánh xạ từ ℝ^{columns} sang ℝ^{rows}."],
    }


def _change_basis(basis_b: Matrix, data: dict[str, Any]) -> Result:
    basis_s = real_matrix(data.get("b"), "Hệ cơ sở S")
    matching = basis_b.shape == basis_s.shape and basis_b.shape[0] == basis_b.shape[1]
    checks = [entry("Hai ma trận vuông cùng kích thước", matching)]
    if not matching:
        return {"answer": "Hai cơ sở phải có cùng số chiều và đủ số vector.", "checks": checks}

    order = basis_b.shape[1]
    rank_b = matrix_rank_rows(basis_b.T)
    rank_s = matrix_rank_rows(basis_s.T)
    checks.extend([entry("Hạng của B*", rank_b), entry("Hạng của S*", rank_s)])
    if rank_b != order or rank_s != order:
        return {
            "answer": "Ít nhất một hệ cột phụ thuộc tuyến tính.",
            "checks": checks,
            "notes": [f"Mỗi ma trận cần hạng {order} để các cột tạo thành một cơ sở."],
        }

    transform = change_of_basis_matrix(basis_b, basis_s)
    return {
        "answer": "Tính được C để đổi từ tọa độ trong S sang tọa độ trong B.",
        "checks": checks,
        "results": [
            entry("Ma trận đổi tọa độ C", transform),
            entry("Sai lệch lớn nhất của B*C so với S*", np.max(np.abs(basis_b @ transform - basis_s))),
        ],
        "notes": ["Nhân C với vector [u]ₛ để thu được [u]ᵦ."],
    }


def _symmetry_checks(a: Matrix) -> tuple[list[Result], bool]:
    square = a.shape[0] == a.shape[1]
    checks = [entry("Ma trận vuông", square)]
    if not square:
        return checks, False
    scale = np.max(np.abs(a))
    normalized = a / scale if scale else a
    symmetric = bool(np.allclose(normalized, normalized.T, rtol=0, atol=1e-10))
    checks.append(entry("Đối xứng trong dung sai tương đối 10⁻¹⁰", symmetric))
    return checks, symmetric


def _diagonalize(a: Matrix, _data: dict[str, Any]) -> Result:
    checks, symmetric = _symmetry_checks(a)
    if not symmetric:
        return {
            "answer": "Chưa thỏa điều kiện chéo hóa trực giao trên số thực.",
            "checks": checks,
            "notes": ["Hãy thử một ma trận vuông có aᵢⱼ bằng aⱼᵢ."],
        }
    p, d = orthogonal_diagonalize_symmetric(a)
    return {
        "answer": "Đã tính phân rã A ≈ PDPᵀ bằng phép quay Jacobi.",
        "checks": checks,
        "results": [
            entry("Ma trận P (vector riêng theo cột)", p),
            entry("Ma trận đường chéo D (trị riêng)", d),
            entry("Sai lệch lớn nhất của PDPᵀ so với A", np.max(np.abs(p @ d @ p.T - a))),
        ],
    }


def _cholesky(a: Matrix, _data: dict[str, Any]) -> Result:
    checks, symmetric = _symmetry_checks(a)
    if not symmetric:
        return {"answer": "Cholesky cần ma trận vuông và đối xứng.", "checks": checks}
    positive_definite = is_positive_definite_sylvester(a)
    checks.append(entry("Xác định dương theo tiêu chuẩn Sylvester", positive_definite))
    if not positive_definite:
        return {
            "answer": "Ma trận không đủ điều kiện để khai triển Cholesky.",
            "checks": checks,
            "notes": ["Tiêu chuẩn Sylvester yêu cầu các định thức con chính dẫn đầu dương. "
                      "Giá trị dương quá gần 0 có thể nằm dưới ngưỡng số của thuật toán."],
        }
    lower = cholesky_decompose(a)
    return {
        "answer": "Đã tính tam giác dưới L sao cho A ≈ LLᵀ.",
        "checks": checks,
        "results": [
            entry("Ma trận Cholesky L", lower),
            entry("Sai lệch lớn nhất của LLᵀ so với A", np.max(np.abs(lower @ lower.T - a))),
        ],
    }


OPERATIONS: dict[str, Callable[[Matrix, dict[str, Any]], Result]] = {
    "basis": _basis,
    "orthonormalize": _gram_schmidt,
    "subspaces": _subspaces,
    "change-basis": _change_basis,
    "diagonalize": _diagonalize,
    "cholesky": _cholesky,
}


def calculate(data: dict[str, Any]) -> Result:
    """Chạy bài thực hành trên các vector hoặc ma trận thực."""
    operation = data.get("operation")
    if not isinstance(operation, str) or operation not in OPERATIONS:
        raise ValueError("Hãy chọn một phép tính của Chương 2.")
    a = real_matrix(data.get("a"), "Dữ liệu chính").astype(float)
    try:
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            return OPERATIONS[operation](a, data)
    except (FloatingPointError, OverflowError) as exc:
        raise ValueError("Giá trị quá lớn hoặc quá nhỏ để tính ổn định.") from exc
