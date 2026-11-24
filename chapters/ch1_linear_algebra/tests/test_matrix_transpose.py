"""Focused tests for the first matrix_transpose implementation.

Literal expected matrices are hand-calculated oracles for
B[j, i] = A[i, j]. Their shapes define the expected output shapes.
NumPy transpose is used only in the independent dtype/view checks.
"""

from copy import deepcopy
#deepcopy để sao chép các đối tượng phức tạp, bao gồm cả mảng NumPy.
import numpy as np
import pytest
#để kiểm tra các hàm với nhiều tập hợp dữ liệu khác nhau

from chapters.ch1_linear_algebra.src.matrix_transpose import matrix_transpose


@pytest.mark.parametrize( 
#chạy cùng một hàm kiểm tra với nhiều tập hợp dữ liệu khác nhau
    ("matrix", "expected"),
    [
        pytest.param(
        #để kiểm tra các trường hợp khác nhau của ma trận đầu vào và kết quả mong đợi
            np.array([[1, -2], [3, 4]]), #tọa độ của ma trận đầu vào
            np.array([[1, 3], [-2, 4]]), #tọa độ của ma trận kết quả mong đợi
            id="OP-01-square", #id cho trường hợp kiểm tra
        ),
        pytest.param(
            np.array([[1, -2, 3], [0, 4, 5]]),
            np.array([[1, 0], [-2, 4], [3, 5]]),
            id="OP-02-rectangular",
        ),
        pytest.param(
            np.array([[2, -1, 0]]),
            np.array([[2], [-1], [0]]),
            id="OP-03-row",
        ),
        pytest.param(
            np.array([[1 + 1j, 2 - 1j], [3j, -2]]),
            np.array([[1 + 1j, 3j], [2 - 1j, -2]]),
            id="OP-05-complex",
        ),
        pytest.param(
            np.array([[0, 0.5, -1.25], [2, -3, 4.5], [6, 7, 8]]),
            np.array([[0, 2, 6], [0.5, -3, 7], [-1.25, 4.5, 8]]),
            id="extra-square-3x3-fractional",
        ),
        pytest.param(
            np.array([[2 + 3j]]),
            np.array([[2 + 3j]]),
            id="extra-single-element",
        ),
        pytest.param(
            np.array([[-2], [0], [0.5]]),
            np.array([[-2, 0, 0.5]]),
            id="extra-column",
        ),
        pytest.param(
            np.array([[1, -2], [3, 0], [0.5, -0.25]]),
            np.array([[1, 3, 0.5], [-2, 0, -0.25]]),
            id="extra-tall-rectangular",
        ),
        pytest.param(
            np.array([[1 + 2j, 0, -3j], [4 - 1j, -2, 5 + 6j]]),
            np.array([[1 + 2j, 4 - 1j], [0, -2], [-3j, 5 + 6j]]),
            id="extra-complex-rectangular",
        ),
        pytest.param(
            np.array([[0, 0, 0], [0, 0, 0]]),
            np.array([[0, 0], [0, 0], [0, 0]]),
            id="extra-zero-matrix",
        ),
        pytest.param(
            np.array([[np.nan, np.inf, -np.inf], [-0.0, 1, -2]]),
            np.array([[np.nan, -0.0], [np.inf, 1], [-np.inf, -2]]),
            id="approved-nan-and-infinity",
        ),
        pytest.param(
            np.array(
                [
                    [complex(np.nan, 2), complex(3, np.inf)], #complex: số phức với phần thực và phần ảo
                    [complex(-np.inf, 4), complex(5, np.nan)], #-np inf: âm vô cùng, np.nan: không phải số
                ]
            ),
            np.array(
                [
                    [complex(np.nan, 2), complex(-np.inf, 4)],
                    [complex(3, np.inf), complex(5, np.nan)],
                ]
            ),
            id="approved-complex-nonfinite",
        ),
        pytest.param(
            np.array(
                [[2**63 + 1, 2**64 - 1], [0, 2**63 + 3]], #ma trận với các giá trị lớn
                dtype=np.uint64, #kiểu dữ liệu của ma trận
            ),
            np.array(
                [[2**63 + 1, 0], [2**64 - 1, 2**63 + 3]],
                dtype=np.uint64,
            ),
            id="extra-large-unsigned-integers",
        ),
    ],
)
def test_known_results_and_input_preservation(matrix, expected): #hàm kiểm tra các kết quả đã biết và bảo toàn dữ liệu đầu vào
    """Check fixed oracles, shapes, ownership, and PRES-01 for transpose."""
    snapshot = matrix.copy() #sao chép ma trận đầu vào để kiểm tra sau khi gọi hàm
    original_shape = matrix.shape #lưu trữ hình dạng ban đầu của ma trận
    original_dtype = matrix.dtype
    original_bytes = matrix.tobytes() #lưu trữ dữ liệu nhị phân ban đầu của ma trận

    actual = matrix_transpose(A=matrix) 

    assert isinstance(actual, np.ndarray) #kiểm tra xem kết quả trả về có phải là một mảng NumPy hay không
    assert actual.shape == expected.shape
    assert actual.dtype == original_dtype
    np.testing.assert_array_equal(actual.real, expected.real) 
    np.testing.assert_array_equal(actual.imag, expected.imag) 
    assert not np.shares_memory(actual, matrix) #kiểm tra xem kết quả trả về có chia sẻ bộ nhớ với ma trận đầu vào hay không
    assert matrix.shape == original_shape
    assert matrix.dtype == original_dtype
    assert matrix.tobytes() == original_bytes
    np.testing.assert_array_equal(matrix.real, snapshot.real) 
    np.testing.assert_array_equal(matrix.imag, snapshot.imag)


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
    ], #dtype: kiểu dữ liệu của mảng Numby
)
def test_preserves_dtype(dtype): #hàm kiểm tra xem hàm có bảo toàn kiểu dữ liệu của ma trận đầu vào hay không
    """Use NumPy only as an oracle, including a non-native byte order."""
    matrix = np.array([[1, 2, 3], [4, 5, 6]], dtype=dtype)
    snapshot = matrix.copy()
    expected = np.transpose(snapshot)

    actual = matrix_transpose(matrix)

    assert actual.shape == (3, 2) #kiểm tra xem kết quả trả về có hình dạng đúng hay không
    assert actual.dtype == snapshot.dtype
    np.testing.assert_array_equal(actual, expected)
    np.testing.assert_array_equal(matrix, snapshot)
    assert not np.shares_memory(actual, matrix)


@pytest.mark.parametrize(
    "matrix",
    [
        np.array([[1, -2, 3], [0, 4, 5]], dtype=np.int16),
        np.array(
            [[1 + 2j, 3j], [-2, 4 - 1j], [0, 5 + 6j]],
            dtype=np.complex64, #kiểu dữ liệu phức tạp với phần thực và phần ảo
        ),
    ],
    ids=["real-2x3", "complex-3x2"], #ids: các tên gọi cho từng trường hợp kiểm tra
)
def test_double_transpose(matrix): #hàm kiểm tra xem việc chuyển vị hai lần có trả về ma trận ban đầu hay không
    """Check (A^T)^T = A without changing either call's input."""
    snapshot = matrix.copy()

    first = matrix_transpose(matrix)
    first_snapshot = first.copy()
    second = matrix_transpose(first)

    assert second.shape == snapshot.shape
    assert second.dtype == snapshot.dtype
    np.testing.assert_array_equal(second, snapshot)
    np.testing.assert_array_equal(matrix, snapshot)
    np.testing.assert_array_equal(first, first_snapshot)
    assert not np.shares_memory(first, matrix)
    assert not np.shares_memory(second, first)
    assert not np.shares_memory(second, matrix)


def test_read_only_noncontiguous_input(): #hàm kiểm tra xem hàm có thể đọc một ma trận không liên tục và chỉ đọc được hay không
    """Read a reversed-stride view while preserving its underlying array."""
    base = np.array([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]])
    matrix = base[:, ::-2]
    matrix.setflags(write=False) #setflags: đặt các cờ cho mảng NumPy, write=False: chỉ đọc được
    snapshot = matrix.copy()
    base_snapshot = base.copy()
    expected = np.transpose(snapshot)

    actual = matrix_transpose(matrix)

    assert actual.shape == (2, 3)
    assert actual.dtype == matrix.dtype
    np.testing.assert_array_equal(actual, expected)
    np.testing.assert_array_equal(matrix, snapshot)
    np.testing.assert_array_equal(base, base_snapshot)
    assert not matrix.flags.writeable
    assert not np.shares_memory(actual, base)


@pytest.mark.parametrize(
    "invalid_input",
    [
        pytest.param([[1, 2], [3, 4]], id="nested-list"),
        pytest.param(((1, 2), (3, 4)), id="nested-tuple"),
        pytest.param(3, id="scalar"),
        pytest.param(None, id="none"),
    ], #invalid_input: các đầu vào không hợp lệ để kiểm tra xem hàm có xử lý đúng hay không
)
def test_rejects_non_ndarray_without_modification(invalid_input): 
#kiểm tra xem hàm có từ chối các đầu vào không phải là mảng NumPy mà không thay đổi dữ liệu đầu vào hay không
    """Apply the approved TypeError contract and preserve caller data."""
    snapshot = deepcopy(invalid_input)

    with pytest.raises(TypeError): #kiểm tra xem hàm có ném ra ngoại lệ TypeError hay không
        matrix_transpose(invalid_input)

    assert invalid_input == snapshot


@pytest.mark.parametrize(
    "matrix",
    [
        pytest.param(np.array([[True, False]]), id="boolean"),
        pytest.param(np.array([["1", "2"]]), id="string"),
        pytest.param(np.array([[1, 2]], dtype=object), id="object"),
        pytest.param(
            np.array([["2026-01-01", "2026-01-02"]], dtype="datetime64[D]"),
            id="datetime",
        ),
        pytest.param(
            np.array([[1, 2]], dtype="timedelta64[D]"),
            id="timedelta",
        ),
    ], #kiểm tra xem hàm có từ chối các kiểu dữ liệu không được hỗ trợ mà không thay đổi dữ liệu đầu vào hay không
)
def test_rejects_unsupported_dtype_without_modification(matrix): 
    """Reject unsupported dtypes before changing any input data."""
    snapshot = matrix.copy()
    original_bytes = matrix.tobytes()

    with pytest.raises(TypeError): 
        matrix_transpose(matrix)

    assert matrix.shape == snapshot.shape
    assert matrix.dtype == snapshot.dtype
    assert matrix.tobytes() == original_bytes
    np.testing.assert_array_equal(matrix, snapshot)


@pytest.mark.parametrize(
    "matrix",
    [
        pytest.param(np.array(3), id="zero-dimensional"),
        pytest.param(np.array([1, 2, 3]), id="one-dimensional"),
        pytest.param(np.ones((1, 2, 3)), id="three-dimensional"),
    ], #kiểm tra xem hàm có từ chối các ma trận không phải 2-D mà không thay đổi dữ liệu đầu vào hay không
)
def test_rejects_invalid_dimensions_without_modification(matrix):
    """Apply ValueError to dimensions outside the approved 2-D interface."""
    snapshot = matrix.copy()
    original_bytes = matrix.tobytes()

    with pytest.raises(ValueError): #kiểm tra xem hàm có ném ra ngoại lệ ValueError hay không
        matrix_transpose(matrix)
    #sử dụng valueerror để báo lỗi khi ma trận không phải là 2-D, kích thước không hợp lệ hoặc có số chiều không được hỗ trợ
    #sử dụng typeerror để báo lỗi khi ma trận không phải là ndarray hoặc có kiểu dữ liệu không được hỗ trợ

    assert matrix.shape == snapshot.shape
    assert matrix.dtype == snapshot.dtype
    assert matrix.tobytes() == original_bytes
    np.testing.assert_array_equal(matrix, snapshot)


@pytest.mark.parametrize("shape", [(0, 0), (0, 3), (2, 0)])
def test_rejects_empty_dimensions_without_modification(shape): 
#kiểm tra xem hàm có từ chối các ma trận có kích thước trống mà không thay đổi dữ liệu đầu vào hay không
    """Reject each empty-axis orientation and preserve its shape."""
    matrix = np.empty(shape)
    snapshot = matrix.copy()

    with pytest.raises(ValueError):
        matrix_transpose(matrix)

    assert matrix.shape == snapshot.shape
    assert matrix.dtype == snapshot.dtype
    np.testing.assert_array_equal(matrix, snapshot)

