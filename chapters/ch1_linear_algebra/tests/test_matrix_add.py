"""F03: fixed mathematical oracles and independent machine-dtype checks.

NumPy addition/transpose are used only as independent test references.
Integer overflow is checked against explicit bounds, never a wrapped oracle.
Expected RuntimeWarnings are captured and asserted, not silently ignored.
"""

from copy import deepcopy

import numpy as np
import pytest

from chapters.ch1_linear_algebra.src.matrix_add import matrix_add


def _snapshot(value: object) -> tuple:
#để lưu giữ bằng chứng độc lập cho dữ liệu người gọi hợp lệ hoặc không hợp lệ.
    """Keep independent evidence for either valid or invalid caller data."""
    if isinstance(value, np.ndarray):
        return (
            "array",
            value.shape,
            value.dtype,
            value.strides,
            value.flags.writeable,
            value.tobytes(),
        )
    return ("object", deepcopy(value))
    #nếu value là mảng numpy, trả về tuple chứa thông tin về mảng
    #nếu không, trả về tuple chứa thông tin về đối tượng value


def _call_preserving(A: object, B: object) -> np.ndarray:
#để kiểm tra cả hai đầu vào của người gọi về thành công và mọi đường dẫn ngoại lệ.
    """Check both caller inputs on success and every exception path."""
    before_a, before_b = _snapshot(A), _snapshot(B)
    try:
        result = matrix_add(A, B)
        assert type(result) is np.ndarray
        assert not np.shares_memory(result, A)
        assert not np.shares_memory(result, B)
        return result
    finally:
        assert _snapshot(A) == before_a
        assert _snapshot(B) == before_b
    #nếu matrix_add(A, B) thành công, kiểm tra rằng kết quả là mảng numpy và không chia sẻ bộ nhớ với A hoặc B
    #nếu có bất kỳ ngoại lệ nào xảy ra, đảm bảo rằng A và B vẫn giữ nguyên trạng thái ban đầu 
    #bằng cách so sánh snapshot trước và sau khi gọi hàm


def _assert_machine_result(actual: np.ndarray, expected: np.ndarray) -> None:
#để so sánh kết quả thực tế với kết quả mong đợi, đảm bảo rằng chúng có cùng hình dạng và dtype, 
#và các thành phần thực và ảo khớp nhau.
    """Use exact components; a NaN must not hide the other component."""
    assert actual.shape == expected.shape
    assert actual.dtype == expected.dtype
    np.testing.assert_array_equal(actual.real, expected.real)
    np.testing.assert_array_equal(actual.imag, expected.imag)
    #nếu actual và expected có cùng hình dạng và dtype, kiểm tra rằng các thành phần thực 
    #và ảo của chúng bằng nhau


def _numpy_reference(A: np.ndarray, B: np.ndarray) -> np.ndarray:
#để sử dụng dtype chung được chấp thuận trong một oracle vector hóa riêng biệt.
    """Use the approved common dtype in a separate vectorized oracle."""
    dtype = np.result_type(A.dtype, B.dtype)
    return np.add(A.astype(dtype), B.astype(dtype))
    #nếu A và B có dtype khác nhau, xác định dtype chung và chuyển đổi A và B sang dtype đó 
    #trước khi cộng chúng lại với nhau


@pytest.mark.parametrize(
    ("A", "B", "expected"),
    [
        pytest.param(
            np.array([[1, -2], [3, 4]]),
            np.array([[0, 5], [-1, 2]]),
            np.array([[1, 3], [2, 6]]),
            id="OP-06-and-PRES-01-F03-only",
        ),
        pytest.param(
            np.array([[2]]), np.array([[-3]]), np.array([[-1]]),
            id="extra-edge-1x1",
        ),
        pytest.param(
            np.array([[1, -2, 3], [0, 4, 5]]),
            np.zeros((2, 3), dtype=np.int64),
            np.array([[1, -2, 3], [0, 4, 5]]),
            id="extra-edge-zero-identity",
        ),
        pytest.param(
            np.array([[1, -2], [3, 4]]),
            np.array([[-1, 2], [-3, -4]]),
            np.zeros((2, 2), dtype=np.int64),
            id="extra-edge-opposite-matrices",
        ),
        pytest.param(
            np.array([[1, -2, 3]]),
            np.array([[4, 5, -6]]),
            np.array([[5, 3, -3]]),
            id="extra-row",
        ),
        pytest.param(
            np.array([[1], [-2], [3]]),
            np.array([[4], [5], [-6]]),
            np.array([[5], [3], [-3]]),
            id="extra-column",
        ),
        pytest.param(
            np.array([[1 + 2j, 3 - 4j, 0], [2j, -1, 5]]),
            np.array([[-1 + 1j, 2 + 4j, 3j], [1, -2j, -5]]),
            np.array([[3j, 5, 3j], [1 + 2j, -1 - 2j, 0]]),
            id="extra-complex-rectangular",
        ),
    ],
)
def test_fixed_oracles(A, B, expected):
#kiểm tra các trường hợp kiểm tra cố định với các ma trận đầu vào và kết quả mong đợi, 
#đảm bảo rằng kết quả thực tế khớp với kết quả mong đợi.
    """Fixed answers are independent of the implementation under test."""
    _assert_machine_result(_call_preserving(A, B), expected)


@pytest.mark.parametrize(
    ("left_dtype", "right_dtype"),
    [
        (np.int8, np.int16),
        (np.int16, np.uint8),
        (np.uint16, np.uint16),
        (np.int16, np.float32),
        (np.float16, np.float16),
        (np.float32, np.complex64),
        (np.int64, np.float64),
        (np.float64, np.complex64),
        (np.complex64, np.complex128),
        (np.dtype(">i4"), np.int16),
    ],
)
def test_common_dtype_and_numpy_reference(left_dtype, right_dtype):
#kiểm tra việc thăng cấp trước khi thực hiện các phép toán, bao gồm cả các đầu vào thực/phức.
    """Verify promotion before arithmetic, including real/complex inputs."""
    left_values = [[1, 2, 3], [4, 5, 6]]
    right_values = [[6, 5, 4], [3, 2, 1]]
    if np.dtype(left_dtype).kind == "c":
        left_values = [[1 + 2j, -3j, 4], [5 - 6j, 7, 8j]]
    if np.dtype(right_dtype).kind == "c":
        right_values = [[2 - 3j, 4j, 5], [6, 7 + 2j, 8]]
    A = np.array(left_values, dtype=left_dtype)
    B = np.array(right_values, dtype=right_dtype)
    expected = _numpy_reference(A, B)

    _assert_machine_result(_call_preserving(A, B), expected)
    #kiểm tra rằng kết quả thực tế khớp với kết quả mong đợi được tính toán bằng cách sử dụng dtype chung 
    #và tham chiếu NumPy.
    #nếu A hoặc B có dtype phức, thay đổi giá trị của chúng để đảm bảo rằng các phép toán vẫn hoạt động đúng 
    #với các đầu vào phức.


@pytest.mark.parametrize("signed_dtype", [np.int8, np.int64])
@pytest.mark.parametrize("reverse", [False, True])
def test_rejects_integer_pair_with_floating_common_dtype(
    signed_dtype, reverse
):
#kiểm tra rằng cặp số nguyên bị từ chối ngay cả đối với các giá trị chính xác nhỏ.
    """The policy rejects this dtype pair even for small exact values."""
    A = np.array([[1]], dtype=signed_dtype)
    B = np.array([[2]], dtype=np.uint64)
    if reverse:
        A, B = B, A
    assert np.result_type(A.dtype, B.dtype).kind == "f"

    with pytest.raises(TypeError):
        _call_preserving(A, B)
    #nếu A và B có dtype khác nhau, xác định dtype chung và kiểm tra rằng nó là kiểu float
    #nếu dtype chung là float, kiểm tra rằng matrix_add(A, B) raise TypeError


@pytest.mark.parametrize(
    ("dtype", "left_values", "right_values"),
    [
        pytest.param(np.int8, [[1, 127]], [[1, 1]], id="after-partial-output"),
        pytest.param(np.int8, [[-128]], [[-1]], id="negative-int8"),
        pytest.param(np.uint8, [[255]], [[1]], id="positive-uint8"),
        pytest.param(np.int64, [[2**63 - 1]], [[1]], id="positive-int64"),
        pytest.param(np.uint64, [[2**64 - 1]], [[1]], id="positive-uint64"),
    ],
)
def test_integer_overflow_preserves_both_inputs(
#kiểm tra rằng các tổng chính xác bên ngoài dtype được chọn phải raise thay vì wrap.
    dtype, left_values, right_values
):
    """Exact sums outside the chosen dtype must raise rather than wrap."""
    A = np.array(left_values, dtype=dtype)
    B = np.array(right_values, dtype=dtype)

    with pytest.raises(OverflowError):
        _call_preserving(A, B)
    #nếu A và B có dtype giống nhau, kiểm tra rằng matrix_add(A, B) raise OverflowError 
    #khi tổng vượt quá giới hạn của dtype


@pytest.mark.parametrize("dtype", [np.int8, np.int64, np.uint64])
def test_integer_bounds_are_valid_results(dtype):
#kiểm tra rằng các điểm cuối có thể biểu diễn được không bị từ chối hoặc ép buộc sang float.
    """Do not reject the representable endpoints or coerce them to float."""
    limits = np.iinfo(dtype)
    A = np.array([[limits.min, limits.max]], dtype=dtype)
    B = np.zeros((1, 2), dtype=dtype)

    _assert_machine_result(_call_preserving(A, B), A)
    #kiểm tra rằng matrix_add(A, B) trả về A khi B là mảng không, 
    #đảm bảo rằng các điểm cuối có thể biểu diễn được không bị từ chối hoặc ép buộc sang float.


@pytest.mark.parametrize("other_dtype", [np.float64, np.complex128])
def test_large_integer_rounding_is_accepted_and_visible(other_dtype):
#kiểm tra rằng các số nguyên lớn được làm tròn sang float64 hoặc complex128, và điều này có thể nhìn thấy được.
    """D04 permits loss during conversion; this is not exact integer math."""
    A = np.array([[2**53 + 1]], dtype=np.int64)
    B = np.zeros((1, 1), dtype=other_dtype)

    actual = _call_preserving(A, B)

    _assert_machine_result(actual, _numpy_reference(A, B))
    assert int(actual[0, 0].real) == 2**53
    assert int(actual[0, 0].real) != int(A[0, 0])
    #kiểm tra rằng matrix_add(A, B) trả về kết quả được làm tròn sang float64 hoặc complex128, 
    #và giá trị thực của kết quả không bằng giá trị thực của A, chứng minh rằng đã xảy ra làm tròn.


def test_float32_arithmetic_does_not_silently_use_float64():
#kiểm tra rằng các phép toán float32 không sử dụng float64 một cách im lặng, 
#và dtype chung kiểm soát việc làm tròn cũng như lưu trữ đầu ra.
    """The common dtype controls rounding as well as output storage."""
    A = np.array([[2**24]], dtype=np.float32)
    B = np.array([[1]], dtype=np.float32)

    actual = _call_preserving(A, B)

    _assert_machine_result(actual, np.array([[2**24]], dtype=np.float32))
    #kiểm tra rằng matrix_add(A, B) trả về kết quả float32, và giá trị thực của kết quả bằng 2**24, 
    #chứng minh rằng không có làm tròn sang float64 xảy ra.


@pytest.mark.parametrize(
    ("A", "B", "expected"),
    [
        pytest.param(
            np.array([[np.nan, np.inf, -np.inf]]),
            np.array([[1.0, 2.0, 3.0]]),
            np.array([[np.nan, np.inf, -np.inf]]),
            id="real-nonfinite-input",
        ),
        pytest.param(
            np.array(
                [[complex(np.nan, 2), complex(np.inf, 2), complex(1, np.inf)]]
            ),
            np.array([[3 + 4j, 1 + 3j, 2 + 3j]]),
            np.array(
                [[complex(np.nan, 6), complex(np.inf, 5), complex(3, np.inf)]]
            ),
            id="complex-components",
        ),
    ],
)
def test_nonfinite_input_propagation(A, B, expected):
#kiểm tra rằng các giá trị không hữu hạn (NaN, inf, -inf) được truyền qua các phép toán 
#mà không làm mất thông tin.
    """A nonfinite component does not hide an error in the other component."""
    actual = _call_preserving(A, B)

    _assert_machine_result(actual, expected)
    _assert_machine_result(actual, _numpy_reference(A, B))
    #kiểm tra rằng matrix_add(A, B) trả về kết quả mong đợi, và kết quả khớp với tham chiếu NumPy,
    #đảm bảo rằng các giá trị không hữu hạn được truyền qua các phép toán mà không làm mất thông tin.


@pytest.mark.parametrize(
    "dtype", [np.float16, np.float32, np.float64, np.complex64, np.complex128]
)
def test_floating_overflow_warns_and_returns_dtype_result(dtype):
#kiểm tra rằng các phép toán float gây ra overflow raise RuntimeWarning và trả về kết quả dtype.
    """Assert expected warnings from both implementation and NumPy oracle."""
    maximum = np.finfo(dtype).max
    value = maximum
    if np.dtype(dtype).kind == "c":
        value = complex(maximum, maximum)
    A = np.array([[value]], dtype=dtype)
    B = A.copy()

    with pytest.warns(RuntimeWarning, match="overflow"):
        actual = _call_preserving(A, B)
    with pytest.warns(RuntimeWarning, match="overflow"):
        expected = _numpy_reference(A, B)

    _assert_machine_result(actual, expected)
    assert np.isinf(actual.real).all()
    #nếu dtype là phức, kiểm tra rằng phần thực và phần ảo của kết quả là vô hạn.
    #nếu dtype là thực, kiểm tra rằng phần thực của kết quả là vô hạn.


@pytest.mark.parametrize("complex_input", [False, True])
def test_opposite_infinities_warn_and_propagate_nan(complex_input):
#kiểm tra rằng các phép toán với vô hạn trái dấu raise RuntimeWarning và trả về NaN,
#và các thành phần thực và ảo được xử lý đúng cách.
    """Invalid IEEE addition is allowed, not converted to a custom error."""
    if complex_input:
        A = np.array([[complex(np.inf, 2), complex(1, np.inf)]])
        B = np.array([[complex(-np.inf, 3), complex(2, -np.inf)]])
    else:
        A = np.array([[np.inf, -np.inf]])
        B = np.array([[-np.inf, np.inf]])

    with pytest.warns(RuntimeWarning, match="invalid"):
        actual = _call_preserving(A, B)
    with pytest.warns(RuntimeWarning, match="invalid"):
        expected = _numpy_reference(A, B)

    _assert_machine_result(actual, expected)
    if complex_input:
        assert np.isnan(actual[0, 0].real)
        assert actual[0, 0].imag == 5
        assert actual[0, 1].real == 3
        assert np.isnan(actual[0, 1].imag)
    #nếu complex_input là False, kiểm tra rằng cả hai phần tử của actual đều là NaN.
    #nếu complex_input là True, kiểm tra rằng phần thực và phần ảo của các phần tử của actual được xử lý đúng cách.



def test_warning_modes_are_restored_after_call():
#kiểm tra rằng chính sách cảnh báo cục bộ không thay đổi các chế độ NumPy của người gọi.
    """The local warning policy must not change the caller's NumPy modes."""
    A = np.array([[np.finfo(np.float64).max]])
    B = A.copy()
    with np.errstate(over="raise", invalid="raise"):
        before = np.geterr()
        with pytest.warns(RuntimeWarning, match="overflow"):
            actual = _call_preserving(A, B)
        assert np.geterr() == before
    assert np.isposinf(actual[0, 0])
    #nếu chế độ cảnh báo cục bộ được đặt thành "raise", kiểm tra rằng matrix_add(A, B) raise RuntimeWarning 
    #và trả về kết quả vô hạn dương.


def test_prop01_fixed_transpose_of_sum():
#kiểm tra rằng phép cộng ma trận tuân theo quy tắc phân phối của phép chuyển vị,
#và kết quả khớp với kết quả mong đợi được tính toán bằng cách sử dụng tham chiếu NumPy.
    """Use the official fixed result and independent NumPy transpose."""
    A = np.array([[1, -2], [3, 4]])
    B = np.array([[0, 5], [-1, 2]])
    expected = np.array([[1, 2], [3, 6]])

    left = np.transpose(_call_preserving(A, B))
    right = _call_preserving(np.transpose(A), np.transpose(B))

    _assert_machine_result(left, expected)
    _assert_machine_result(right, expected)
    #kiểm tra rằng matrix_add(A, B) và matrix_add(np.transpose(A), np.transpose(B)) đều trả về kết quả mong đợi,
    #và kết quả khớp với kết quả mong đợi được tính toán bằng cách sử dụng tham chiếu NumPy.


def test_small_float64_mathematical_answer_with_justified_tolerance():
#kiểm tra rằng các phép toán float64 nhỏ có kết quả chính xác với dung sai hợp lý,
#và kết quả khớp với kết quả mong đợi được tính toán bằng cách sử dụng tham chiếu NumPy.
    """A separate real-number oracle allows decimal input/add rounding.

    These inputs have magnitude below 1. Four float64 epsilons provide
    a conservative absolute bound for their representation and one sum;
    this is not a global tolerance for arbitrary dtype or input scale.
    """
    A = np.array([[0.1, 0.2], [0.3, -0.4]], dtype=np.float64)
    B = np.array([[0.2, 0.1], [-0.1, 0.3]], dtype=np.float64)
    mathematical_reference = np.array([[0.3, 0.3], [0.2, -0.1]])

    actual = _call_preserving(A, B)

    assert actual.shape == mathematical_reference.shape
    assert actual.dtype == np.dtype(np.float64)
    np.testing.assert_allclose(
        actual, mathematical_reference, rtol=0, atol=4 * np.finfo(float).eps
    ) 
    #kiểm tra rằng matrix_add(A, B) trả về kết quả có cùng hình dạng và dtype với mathematical_reference,
    #và các phần tử của actual gần bằng các phần tử của mathematical_reference với 
    #dung sai tuyệt đối là 4 lần epsilon của float64.


@pytest.mark.parametrize(
    ("A", "B"),
    [
        pytest.param(
            np.array([[1, 2], [3, 4]]), np.array([[10, 20]]), id="OP-07"
        ),
        pytest.param(np.ones((2, 2)), np.ones((2, 1)), id="extra-column"),
        pytest.param(np.ones((1, 3)), np.ones((3, 1)), id="extra-outer-shape"),
    ],
)
def test_shape_mismatch_rejects_broadcasting(A, B):
#kiểm tra rằng các ma trận có hình dạng không tương thích raise ValueError thay vì thực hiện broadcasting.
    with pytest.raises(ValueError):
        _call_preserving(A, B)


@pytest.mark.parametrize("invalid_side", ["A", "B"])
@pytest.mark.parametrize(
    ("invalid", "error"),
    [
        pytest.param([[1, 2], [3, 4]], TypeError, id="list"),
        pytest.param(((1, 2), (3, 4)), TypeError, id="tuple"),
        pytest.param([[1, 2], [3]], TypeError, id="ragged-list"),
        pytest.param(None, TypeError, id="none"),
        pytest.param(np.array(3), ValueError, id="0-D"),
        pytest.param(np.array([1, 2]), ValueError, id="1-D"),
        pytest.param(np.ones((1, 2, 3)), ValueError, id="3-D"),
        pytest.param(np.empty((0, 0)), ValueError, id="empty-both-axes"),
        pytest.param(np.empty((0, 2)), ValueError, id="empty-rows"),
        pytest.param(np.empty((2, 0)), ValueError, id="empty-columns"),
        pytest.param(np.array([[True]]), TypeError, id="bool-dtype"),
        pytest.param(np.array([["1"]]), TypeError, id="string-dtype"),
        pytest.param(np.array([[1]], dtype=object), TypeError, id="object"),
        pytest.param(
            np.array([["2026-11-24"]], dtype="datetime64[D]"),
            TypeError, id="datetime",
        ),
        pytest.param(
            np.array([[1]], dtype="timedelta64[D]"), TypeError, id="timedelta"
        ),
    ],
)
def test_invalid_input_preserves_both_operands(invalid_side, invalid, error):
#kiểm tra rằng các đầu vào không hợp lệ raise lỗi thích hợp và không thay đổi các toán hạng ban đầu.
    valid = np.array([[1, 2], [3, 4]])
    A, B = (invalid, valid) if invalid_side == "A" else (valid, invalid)

    with pytest.raises(error):
        _call_preserving(A, B)
    #kiểm tra rằng matrix_add(A, B) raise lỗi thích hợp khi A hoặc B không hợp lệ,
    #và đảm bảo rằng các toán hạng ban đầu không thay đổi bằng cách snapshot trước và sau khi gọi hàm.
    #snapshot: để lưu giữ bằng chứng độc lập cho dữ liệu người gọi hợp lệ hoặc không hợp lệ.


def test_same_object_as_both_operands():
#kiểm tra rằng khi cùng một đối tượng được sử dụng làm cả hai toán hạng, 
#kết quả vẫn chính xác và không thay đổi toán hạng ban đầu.
    A = np.array([[1, -2], [3, 4]])

    _assert_machine_result(_call_preserving(A, A), np.array([[2, -4], [6, 8]]))


def test_overlapping_views_preserve_entire_backing_array():
#kiểm tra rằng khi các view chồng lên nhau được sử dụng làm toán hạng,
#kết quả vẫn chính xác và không thay đổi toàn bộ mảng cơ sở.
    base = np.array([[1, 2, 3], [4, 5, 6]])
    before = _snapshot(base)
    A, B = base[:, :2], base[:, 1:]

    actual = _call_preserving(A, B)

    assert _snapshot(base) == before
    _assert_machine_result(actual, np.array([[3, 5], [9, 11]]))
    #nếu A và B là các view chồng lên nhau của base, kiểm tra rằng matrix_add(A, B) trả về kết quả mong đợi,
    #và đảm bảo rằng toàn bộ mảng cơ sở base không thay đổi bằng cách snapshot trước và sau khi gọi hàm.


def test_read_only_noncontiguous_operands():
#kiểm tra rằng khi các toán hạng không liên tục và chỉ đọc được sử dụng,
#kết quả vẫn chính xác và không thay đổi mảng cơ sở.
    base = np.array([[1 + 2j, 3j, 4], [5, 6 - 7j, 8]])
    A = base[:, ::-1]
    B = np.asfortranarray([[2, 3, 4], [5, 6, 7]], dtype=np.float32)
    A.setflags(write=False)
    B.setflags(write=False)
    before_base = _snapshot(base)
    expected = _numpy_reference(A, B)

    actual = _call_preserving(A, B)

    assert _snapshot(base) == before_base
    _assert_machine_result(actual, expected)
    #nếu A và B là các toán hạng không liên tục và chỉ đọc được, kiểm tra rằng matrix_add(A, B) trả về kết quả mong đợi,
    #và đảm bảo rằng mảng cơ sở base không thay đổi bằng cách snapshot trước và sau khi gọi hàm.
