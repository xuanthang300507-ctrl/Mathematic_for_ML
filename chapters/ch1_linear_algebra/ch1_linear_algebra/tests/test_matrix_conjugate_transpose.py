"""Independent F02 oracles and the approved input/output contract.

Official IDs cover OP-04, only the conjugate branch of OP-05, and only
the F02 part of PRES-01. Other cases are explicitly additional cases.
NumPy matrix operations occur only in this independent verification file.
"""

from copy import deepcopy

import numpy as np
import pytest

from chapters.ch1_linear_algebra.src.matrix_conjugate_transpose import (
    matrix_conjugate_transpose,
)


def _snapshot(matrix: np.ndarray) -> tuple:
#chuyển hóa dữ liệu ma trận thành một tuple chứa các thông tin về hình dạng, 
# kiểu dữ liệu, bước nhảy, cờ ghi và dữ liệu byte của ma trận. 
# Điều này giúp lưu trữ các giá trị và metadata liên quan mà không chia sẻ dữ liệu có thể thay đổi.
    """Capture values and relevant metadata without sharing mutable data."""
    return (
        matrix.shape,
        matrix.dtype,
        matrix.strides,
        matrix.flags.writeable,
        matrix.tobytes(),
    )


def _assert_exact(actual: np.ndarray, expected: np.ndarray) -> None:
#để so sánh chính xác các mảng numpy actual và expected, bao gồm hình dạng, kiểu dữ liệu,
# các thành phần thực và ảo, vị trí NaN và dấu vô cực.
    """Compare shape/dtype/components, NaN positions and infinity signs."""
    assert type(actual) is np.ndarray
    assert actual.shape == expected.shape
    assert actual.dtype == expected.dtype
    for component, reference in (
        (actual.real, expected.real),
        (actual.imag, expected.imag),
    ):
        np.testing.assert_array_equal(component, reference)


@pytest.mark.parametrize(
    ("matrix", "expected"),
    [
        pytest.param(
            np.array([[1, -2, 3], [0, 4, 5]]),
            np.array([[1, 0], [-2, 4], [3, 5]]),
            id="OP-04-real-rectangular",
        ),
        pytest.param(
            np.array([[1 + 1j, 2 - 1j], [3j, -2]]),
            np.array([[1 - 1j, -3j], [2 + 1j, -2]]),
            id="OP-05-conjugate-branch",
        ),
        pytest.param(
            np.array([[1, -2], [3, 4]]),
            np.array([[1, 3], [-2, 4]]),
            id="PRES-01-F02-only",
        ),
        pytest.param(
            np.array([[1 + 2j, 0, -3j], [4 - 1j, -2, 5 + 6j]]),
            np.array([[1 - 2j, 4 + 1j], [0, -2], [3j, 5 - 6j]]),
            id="extra-complex-rectangular",
        ),
        pytest.param(
            np.array([[2 + 3j]]),
            np.array([[2 - 3j]]),
            id="extra-edge-1x1-complex",
        ),
        pytest.param(
            np.array([[1 + 2j, -3j, 4]]),
            np.array([[1 - 2j], [3j], [4]]),
            id="extra-edge-complex-row",
        ),
        pytest.param(
            np.array([[1 + 2j], [-3j], [4]]),
            np.array([[1 - 2j, 3j, 4]]),
            id="extra-edge-complex-column",
        ),
        pytest.param(
            np.zeros((3, 2), dtype=np.int16),
            np.zeros((2, 3), dtype=np.int16),
            id="extra-zero-matrix",
        ),
    ], 
    #so sánh các ma trận đầu vào với kết quả mong đợi của phép chuyển vị liên hợp, 
    # bao gồm các trường hợp thực, phức, ma trận hình chữ nhật, ma trận 1x1, hàng và cột phức, 
    # và ma trận toàn số không.
)
def test_fixed_oracles_and_input_preservation(matrix, expected):
#kiểm tra các ma trận đầu vào với kết quả mong đợi của phép chuyển vị liên hợp,
# đồng thời đảm bảo rằng ma trận đầu vào không bị thay đổi và kết quả không chia sẻ bộ nhớ với ma trận đầu vào.
    """Use literal answers and preserve input for every official call."""
    before = _snapshot(matrix)

    actual = matrix_conjugate_transpose(A=matrix)
    

    assert _snapshot(matrix) == before
    _assert_exact(actual, expected)
    assert not np.shares_memory(actual, matrix)


@pytest.mark.parametrize(
    "dtype",
    [
        np.int8,
        np.int64,
        np.uint8,
        np.uint64,
        np.float16,
        np.float32,
        np.float64,
        np.complex64,
        np.complex128,
        np.dtype(">i4"),
        np.dtype(">f8"),
        np.dtype(">c16"),
    ],
)
def test_dtype_and_independent_numpy_oracle(dtype):
#kiểm tra các ma trận với các kiểu dữ liệu khác nhau, bao gồm số nguyên, số thực và số phức,
# cũng như các kiểu dữ liệu không phải là kiểu gốc, để đảm bảo rằng phép chuyển vị liên hợp 
# hoạt động chính xác và không thay đổi ma trận đầu vào.
    """Check real/complex and non-native byte order without a tolerance."""
    if np.dtype(dtype).kind == "c":
        values = [[1 + 2j, -3j, 4], [5 - 6j, 7, -8 + 1j]] 
    else:
        values = [[1, 2, 3], [4, 5, 6]]
    matrix = np.array(values, dtype=dtype)
    before = _snapshot(matrix)
    expected = np.conjugate(np.transpose(matrix.copy())).astype(dtype)
    #nếu kiểu dữ liệu là phức, tạo một ma trận với các giá trị phức; nếu không, tạo một ma trận với các giá trị thực.
    #sao chép ma trận và tính toán kết quả mong đợi bằng cách chuyển vị và liên hợp, sau đó ép kiểu dữ liệu về dtype ban đầu.

    actual = matrix_conjugate_transpose(matrix)

    assert _snapshot(matrix) == before
    _assert_exact(actual, expected)
    assert not np.shares_memory(actual, matrix)
    #so sánh kết quả thực tế với kết quả mong đợi, đảm bảo rằng ma trận đầu vào
    #không bị thay đổi và kết quả không chia sẻ bộ nhớ với ma trận đầu vào.


@pytest.mark.parametrize(
    "matrix",
    [
        pytest.param(
            np.array([[1.5, -2, 0], [3, 4, 5]], dtype=np.float32),
            id="real",
        ),
        pytest.param(
            np.array([[1 + 2j, -3j], [4, 5 - 6j], [7j, 8]]),
            id="complex",
        ),
        pytest.param(
            np.array([[complex(np.nan, 2), complex(3, np.inf)]]),
            id="machine-nonfinite-components",
        ),
    ],
)
def test_conjugate_transpose_twice(matrix):
#kiểm tra tính chất lặp lại của phép chuyển vị liên hợp, đảm bảo rằng khi áp dụng hai lần,
# ma trận đầu vào được khôi phục lại, đồng thời đảm bảo rằng ma trận đầu
# vào không bị thay đổi và kết quả không chia sẻ bộ nhớ với ma trận đầu vào.
    """Supplement fixed answers with the involution property."""
    before = _snapshot(matrix)

    first = matrix_conjugate_transpose(matrix)
    first_before = _snapshot(first)
    second = matrix_conjugate_transpose(first)

    assert _snapshot(matrix) == before
    assert _snapshot(first) == first_before
    _assert_exact(second, matrix)
    assert not np.shares_memory(first, matrix)
    assert not np.shares_memory(second, first)
    assert not np.shares_memory(second, matrix)
    #so sánh kết quả của phép chuyển vị liên hợp hai lần với ma trận đầu vào ban đầu, 
    #đảm bảo rằng chúng bằng nhau, đồng thời kiểm tra rằng các mảng kết quả 
    # không chia sẻ bộ nhớ với ma trận đầu vào hoặc với nhau.


def test_op05_differs_from_ordinary_transpose():
#kiểm tra rằng phép chuyển vị liên hợp khác với phép chuyển vị thông thường, 
# đảm bảo rằng các phần tử phức được liên hợp đúng cách, 
# đồng thời đảm bảo rằng ma trận đầu vào không bị thay đổi và kết quả không chia sẻ bộ nhớ với ma trận đầu vào.
    """A complex fixed oracle must detect missing conjugation."""
    matrix = np.array([[1 + 1j, 2 - 1j], [3j, -2]])
    before = _snapshot(matrix)

    actual = matrix_conjugate_transpose(matrix)

    assert _snapshot(matrix) == before
    _assert_exact(actual, np.array([[1 - 1j, -3j], [2 + 1j, -2]]))
    assert not np.array_equal(actual, np.transpose(matrix))
    assert not np.shares_memory(actual, matrix)
    


@pytest.mark.parametrize(
    ("matrix", "expected"), 
    [
        pytest.param(
            np.array([[np.nan, np.inf, -np.inf], [-0.0, 1, -2]]),
            np.array([[np.nan, -0.0], [np.inf, 1], [-np.inf, -2]]),
            id="real-components",
        ),
        pytest.param(
            np.array(
                [
                    [complex(np.nan, 2), complex(3, np.inf)],
                    [complex(-np.inf, 4), complex(5, np.nan)],
                ]
            ),
            np.array(
                [
                    [complex(np.nan, -2), complex(-np.inf, -4)],
                    [complex(3, -np.inf), complex(5, np.nan)],
                ]
            ),
            id="complex-components",
        ),
    ],
)
def test_nonfinite_values_component_by_component(matrix, expected):
#kiểm tra rằng các giá trị không hữu hạn (NaN, vô cực) được xử lý đúng cách trong từng thành phần của ma trận,
# đảm bảo rằng các thành phần thực và ảo được liên hợp đúng cách,
# đồng thời đảm bảo rằng ma trận đầu vào không bị thay đổi và kết quả không chia sẻ bộ nhớ với ma trận đầu vào.
    """Do not let a NaN in one component hide errors in the other."""
    before = _snapshot(matrix)

    actual = matrix_conjugate_transpose(matrix)

    assert _snapshot(matrix) == before
    _assert_exact(actual, expected)
    assert not np.shares_memory(actual, matrix)


def test_signed_zero_conjugation():
#kiểm tra rằng các số 0 thực và ảo được xử lý đúng cách, giữ nguyên dấu của số 0 thực và đảo dấu của số 0 ảo,
# đồng thời đảm bảo rằng ma trận đầu vào không bị thay đổi và kết quả không chia sẻ bộ nhớ với ma trận đầu vào.
    """Preserve real zero signs and flip imaginary zero signs."""
    matrix = np.empty((1, 2), dtype=np.complex128)
    matrix.real = [[-0.0, 0.0]]
    matrix.imag = [[0.0, -0.0]]
    expected = np.empty((2, 1), dtype=np.complex128)
    expected.real = [[-0.0], [0.0]]
    expected.imag = [[-0.0], [0.0]]
    before = _snapshot(matrix)

    actual = matrix_conjugate_transpose(matrix)

    assert _snapshot(matrix) == before
    _assert_exact(actual, expected)
    np.testing.assert_array_equal(np.signbit(actual.real), [[True], [False]])
    np.testing.assert_array_equal(np.signbit(actual.imag), [[True], [False]])
    assert not np.shares_memory(actual, matrix)


def test_large_unsigned_integers_remain_exact():
#kiểm tra rằng các giá trị số nguyên không dấu lớn (uint64) được xử lý chính xác mà không bị chuyển đổi ngầm sang số thực,
# đồng thời đảm bảo rằng ma trận đầu vào không bị thay đổi và kết quả không chia sẻ bộ nhớ với ma trận đầu vào.
    """Catch implicit conversion of uint64 values to floating-point."""
    matrix = np.array([[2**64 - 1, 2**63 + 1], [0, 7]], dtype=np.uint64)
    expected = np.array([[2**64 - 1, 0], [2**63 + 1, 7]], dtype=np.uint64)
    before = _snapshot(matrix)

    actual = matrix_conjugate_transpose(matrix)

    assert _snapshot(matrix) == before
    _assert_exact(actual, expected)
    assert not np.shares_memory(actual, matrix)


@pytest.mark.parametrize("layout", ["reversed-real", "reversed-complex", "F"])
def test_read_only_views_and_fortran_layout(layout):
#kiểm tra rằng các ma trận có chế độ chỉ đọc và các ma trận có bố cục Fortran được xử lý đúng cách,
# đảm bảo rằng ma trận đầu vào không bị thay đổi và kết quả không chia sẻ bộ nhớ với ma trận đầu vào, 
#đồng thời kiểm tra rằng các cờ và mảng cơ sở
    """Preserve the input view and its backing array, including flags."""
    if layout == "reversed-real":
        base = np.arange(12, dtype=np.int16).reshape(3, 4)
        matrix = base[:, ::-2]
    else:
        base = np.array([[1 + 2j, 3j, 4], [5, 6 - 7j, 8]])
        if layout == "reversed-complex":
            matrix = base[::-1, ::-1]
        else:
            base = np.asfortranarray(base)
            matrix = base.view()
    #nếu layout là "reversed-real", tạo một ma trận cơ sở 3x4 với các số nguyên và 
    #lấy một lát cắt của nó với bước nhảy -2.
    #nếu layout là "reversed-complex", tạo một ma trận cơ sở phức và lấy một lát cắt đảo ngược của nó.
    #nếu layout là "F", tạo một ma trận cơ sở phức và chuyển nó sang bố cục Fortran, sau đó tạo một view của nó.
    matrix.setflags(write=False)
    before = _snapshot(matrix)
    base_before = _snapshot(base)
    expected = np.conjugate(np.transpose(matrix.copy()))

    actual = matrix_conjugate_transpose(matrix)

    assert _snapshot(matrix) == before
    assert _snapshot(base) == base_before
    _assert_exact(actual, expected)
    assert not np.shares_memory(actual, base)


@pytest.mark.parametrize(
    "invalid_input",
    [
        pytest.param([[1, 2], [3, 4]], id="list"),
        pytest.param(((1, 2), (3, 4)), id="tuple"),
        pytest.param([[1, 2], [3]], id="ragged-list"),
        pytest.param(3, id="scalar"),
        pytest.param(None, id="none"),
    ],
)
def test_rejects_non_ndarray_without_modification(invalid_input):
#kiểm tra rằng các đầu vào không phải là mảng numpy (list, tuple, ragged list, scalar, None) bị từ chối với lỗi TypeError,
# đồng thời đảm bảo rằng đầu vào không bị thay đổi.
    """Reject unsupported representations without implicit conversion."""
    before = deepcopy(invalid_input)

    with pytest.raises(TypeError):
        matrix_conjugate_transpose(invalid_input)

    assert invalid_input == before


@pytest.mark.parametrize(
    "matrix",
    [
        pytest.param(np.array([[True, False]]), id="bool"),
        pytest.param(np.array([["1", "2"]]), id="string"),
        pytest.param(np.array([[b"1", b"2"]]), id="bytes"),
        pytest.param(np.array([[1, 2]], dtype=object), id="object"),
        pytest.param(
            np.array([["2026-11-24"]], dtype="datetime64[D]"),
            id="datetime",
        ),
        pytest.param(np.array([[1]], dtype="timedelta64[D]"), id="timedelta"),
    ],
)
def test_rejects_unsupported_dtype_without_modification(matrix):
#kiểm tra rằng các ma trận với kiểu dữ liệu không được hỗ trợ (bool, string, bytes, object, datetime, timedelta) bị từ chối với lỗi TypeError,
# đồng thời đảm bảo rằng ma trận đầu vào không bị thay đổi.
    """Only i/u/f/c dtypes are in the approved interface."""
    before = _snapshot(matrix)

    with pytest.raises(TypeError):
        matrix_conjugate_transpose(matrix)

    assert _snapshot(matrix) == before


@pytest.mark.parametrize(
    "matrix",
    [np.array(3), np.array([1, 2, 3]), np.ones((1, 2, 3))],
    ids=["0-D", "1-D", "3-D"], 
    #ids để xác định các trường hợp kiểm tra với số chiều không hợp lệ (0-D, 1-D, 3-D)
    #0-D: ma trận là một số vô hướng, 1-D: ma trận là một vector, 3-D: ma trận có ba chiều
)
def test_rejects_wrong_dimensions_without_modification(matrix):
#kiểm tra rằng các ma trận có số chiều không hợp lệ (0-D, 1-D, 3-D) bị từ chối với lỗi ValueError,
# đồng thời đảm bảo rằng ma trận đầu vào không bị thay đổi.
    """Require 2-D data instead of guessing row/column orientation."""
    before = _snapshot(matrix)

    with pytest.raises(ValueError):
        matrix_conjugate_transpose(matrix)

    assert _snapshot(matrix) == before


@pytest.mark.parametrize("shape", [(0, 0), (0, 3), (2, 0)])
def test_rejects_empty_dimensions_without_modification(shape):
#kiểm tra rằng các ma trận có một hoặc nhiều chiều bằng 0 (0x0, 0x3, 2x0) bị từ chối với lỗi ValueError,
# đồng thời đảm bảo rằng ma trận đầu vào không bị thay đổi.
    """Reject each empty-axis orientation under the F02 contract."""
    matrix = np.empty(shape, dtype=np.complex128)
    before = _snapshot(matrix)

    with pytest.raises(ValueError):
        matrix_conjugate_transpose(matrix)

    assert _snapshot(matrix) == before
