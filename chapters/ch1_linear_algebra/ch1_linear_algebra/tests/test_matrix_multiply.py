"""F04: fixed oracles, independent references and numeric-policy tests.

Library matrix operations are used only in this verification module.
Each implementation call checks both inputs, even when the call raises.
"""

from copy import deepcopy
import warnings

import numpy as np
import pytest

from chapters.ch1_linear_algebra.src.matrix_multiply import matrix_multiply


def _snapshot(value: object) -> tuple:
#để chụp lại trạng thái của một giá trị (value) trước và sau khi thực hiện phép nhân ma trận,
#nếu giá trị là một mảng NumPy (np.ndarray), hàm sẽ trả về một tuple chứa thông tin về mảng đó, bao gồm:
#- "array": một chuỗi xác định rằng giá trị là một mảng NumPy.
#- value.shape: hình dạng (shape) của mảng.
#- value.dtype: kiểu dữ liệu (data type) của mảng.
#- value.strides: các bước nhảy (strides) của mảng trong bộ nhớ.
#- value.flags.writeable: cờ xác định xem mảng có thể ghi (writeable) hay không.
#- value.tobytes(): dữ liệu của mảng được chuyển đổi thành dạng byte.
    if isinstance(value, np.ndarray):
        return (
            "array", value.shape, value.dtype, value.strides,
            value.flags.writeable, value.tobytes(),
        )
    return ("object", deepcopy(value))
    #nếu giá trị không phải là một mảng NumPy, hàm sẽ trả về một tuple chứa chuỗi "object" và 
    #một bản sao sâu (deep copy) của giá trị đó.


def _call_preserving(A: object, B: object) -> np.ndarray:
#để gọi hàm matrix_multiply(A, B) trong khi bảo toàn trạng thái của các đối số A và B,
#trước khi gọi hàm, hàm _snapshot được sử dụng để chụp lại trạng thái của A và B, 
#lưu trữ trong các biến before_a và before_b.  
    before_a, before_b = _snapshot(A), _snapshot(B)
    try:
        actual = matrix_multiply(A, B)
        assert type(actual) is np.ndarray
        assert not np.shares_memory(actual, A)
        assert not np.shares_memory(actual, B)
        return actual
    finally:
        assert _snapshot(A) == before_a
        assert _snapshot(B) == before_b
    #nếu có bất kỳ lỗi nào xảy ra trong quá trình gọi hàm matrix_multiply, khối finally sẽ được thực hiện,
    #kiểm tra rằng trạng thái của A và B vẫn giữ nguyên so với trước khi gọi hàm, 
    #đảm bảo rằng các đối số không bị thay đổi trong quá trình thực hiện phép nhân ma trận.


def _assert_components(actual: np.ndarray, expected: np.ndarray) -> None:
#để so sánh các thành phần của hai mảng NumPy actual và expected, 
#đảm bảo rằng chúng có cùng hình dạng (shape) và kiểu dữ liệu (dtype).
    """A NaN in one complex component must not hide errors in the other."""
    assert actual.shape == expected.shape
    assert actual.dtype == expected.dtype
    np.testing.assert_array_equal(actual.real, expected.real)
    np.testing.assert_array_equal(actual.imag, expected.imag)


@pytest.mark.parametrize(
    ("A", "B", "expected"),
    [
        pytest.param(
            np.array([[1, -2], [3, 4]]),
            np.array([[0, 5], [-1, 2]]),
            np.array([[2, 1], [-4, 23]]),
            id="OP-08-AB-and-PRES-01-F04-only",
        ),
        pytest.param(
            np.array([[0, 5], [-1, 2]]),
            np.array([[1, -2], [3, 4]]),
            np.array([[15, 20], [5, 10]]),
            id="OP-08-BA",
        ),
        pytest.param(
            np.array([[1, -2, 3], [0, 4, 5]]),
            np.array([[2, 1], [-1, 0], [3, -2]]),
            np.array([[13, -5], [11, -10]]),
            id="OP-09-rectangular",
        ),
        pytest.param(
            np.eye(2, dtype=np.int64),
            np.array([[1, -2, 3], [0, 4, 5]]),
            np.array([[1, -2, 3], [0, 4, 5]]),
            id="OP-11-left-identity",
        ),
        pytest.param(
            np.array([[1, -2, 3], [0, 4, 5]]),
            np.eye(3, dtype=np.int64),
            np.array([[1, -2, 3], [0, 4, 5]]),
            id="OP-11-right-identity",
        ),
        pytest.param(
            np.array([[1, -2, 3], [0, 4, 5]]),
            np.zeros((3, 2), dtype=np.int64),
            np.zeros((2, 2), dtype=np.int64),
            id="OP-12-right-zero",
        ),
        pytest.param(
            np.zeros((3, 2), dtype=np.int64),
            np.array([[1, -2, 3], [0, 4, 5]]),
            np.zeros((3, 3), dtype=np.int64),
            id="OP-12-left-zero",
        ),
        pytest.param(
            np.array([[0.5, -1.5], [2, 0.25]]),
            np.array([[2, 1], [0, -4]]),
            np.array([[1, 6.5], [4, 1]]),
            id="OP-13-binary-fractions",
        ),
        pytest.param(
            np.array([[1j, 1]]), np.array([[1j], [1]]),
            np.array([[0j]]), id="OP-14-no-conjugation-1x1-output",
        ),
        pytest.param(
            np.array([[2]]), np.array([[-3]]), np.array([[-6]]),
            id="extra-edge-1x1",
        ),
        pytest.param(
            np.array([[2], [-1]]), np.array([[3, 4, -2]]),
            np.array([[6, 8, -4], [-3, -4, 2]]),
            id="extra-edge-inner-dimension-one",
        ),
        pytest.param(
            np.array([[1 + 2j, 3 - 1j]]),
            np.array([[2 - 1j, 1], [1j, -2]]),
            np.array([[5 + 6j, -5 + 4j]]),
            id="extra-complex-row-rectangular",
        ),
    ],
)
def test_fixed_oracles(A, B, expected):
#để kiểm tra các phép nhân ma trận với các giá trị cố định (fixed oracles),
#hàm test_fixed_oracles nhận vào các tham số A, B và expected,
#trong đó A và B là các ma trận đầu vào, và expected là kết quả mong đợi của phép nhân ma trận A @ B.
    _assert_components(_call_preserving(A, B), expected)


@pytest.mark.parametrize(
    ("left_dtype", "right_dtype"),
    [
        (np.int8, np.int16), (np.int16, np.uint8),
        (np.uint16, np.uint16), (np.int16, np.float32),
        (np.float16, np.float16), (np.float32, np.complex64),
        (np.float64, np.complex64), (np.complex64, np.complex128),
        (np.dtype(">i4"), np.int16),
    ],
)
def test_common_dtype_on_exactly_representable_data(left_dtype, right_dtype):
#kiểm tra kiểu dữ liệu chung (common dtype) trên dữ liệu có thể biểu diễn chính xác
    """Small integer-valued data are exact in every selected dtype."""
    left_values = [[1, 2, 3], [4, 5, 6]]
    right_values = [[2, 1], [3, 2], [4, 3]]
    if np.dtype(left_dtype).kind == "c":
        left_values = [[1 + 2j, 2, 3j], [4, 5 - 1j, 6]]
    if np.dtype(right_dtype).kind == "c":
        right_values = [[2 - 1j, 1], [3j, 2], [4, 3 + 2j]]
    A = np.array(left_values, dtype=left_dtype)
    B = np.array(right_values, dtype=right_dtype)
    dtype = np.result_type(A.dtype, B.dtype)
    expected = np.matmul(A.astype(dtype), B.astype(dtype))

    _assert_components(_call_preserving(A, B), expected)
    #nếu A và B có kiểu dữ liệu khác nhau, chúng sẽ được chuyển đổi sang kiểu dữ liệu chung 
    #trước khi thực hiện phép nhân ma trận. Kết quả mong đợi được tính bằng cách 
    #sử dụng np.matmul trên các mảng đã được chuyển đổi sang kiểu dữ liệu chung. 
    #Cuối cùng, kết quả thực tế từ _call_preserving(A, B) được so sánh với expected 
    #để đảm bảo rằng phép nhân ma trận hoạt động đúng với các kiểu dữ liệu khác nhau.


@pytest.mark.parametrize(
    "dtype", [np.float16, np.float32, np.float64, np.complex64, np.complex128]
)
def test_numpy_reference_with_scale_and_inner_size_bound(dtype):
#kiểm tra tham chiếu NumPy với giới hạn về tỷ lệ và kích thước bên trong
    """Allow roundoff differences on bounded, normal finite data.

    For each scalar sum, use gamma_q = q*u/(1-q*u), where u=eps/2,
    q=2*n (real) or 8*n (complex). abs(A) @ abs(B) gives cancellation-
    aware scales. A factor of four covers two independently rounded
    algorithms and roundoff in the scale estimate. This bound is only
    used on these short, well-scaled inputs without overflow/underflow.
    """
    rng = np.random.default_rng(404)
    left = rng.uniform(0.25, 1, (3, 4)) * rng.choice([-1, 1], (3, 4))
    right = rng.uniform(0.25, 1, (4, 2)) * rng.choice([-1, 1], (4, 2))
    if np.dtype(dtype).kind == "c":
        left = left + 1j * rng.uniform(0.25, 1, (3, 4))
        right = right + 1j * rng.uniform(0.25, 1, (4, 2))
    A, B = left.astype(dtype), right.astype(dtype)
    expected = np.matmul(A, B)
    #nếu dtype là kiểu dữ liệu phức, các phần thực và phần ảo của ma trận A và B 
    #được tạo ra bằng cách cộng thêm một ma trận ngẫu nhiên với các giá trị phức.

    actual = _call_preserving(A, B)

    assert actual.shape == expected.shape == (3, 2)
    assert actual.dtype == expected.dtype == np.dtype(dtype)
    u = float(np.finfo(actual.real.dtype).eps) / 2
    q = (8 if actual.dtype.kind == "c" else 2) * A.shape[1]
    gamma = q * u / (1 - q * u)
    reference_dtype = np.complex128 if actual.dtype.kind == "c" else np.float64
    scale = np.matmul(
        np.abs(A.astype(reference_dtype)), np.abs(B.astype(reference_dtype))
    )
    error = np.abs(actual.astype(reference_dtype) - expected)
    assert np.all(error <= 4 * gamma * scale)
    #nếu dtype là kiểu dữ liệu phức, reference_dtype được đặt thành np.complex128,
    #ngược lại, reference_dtype được đặt thành np.float64.


@pytest.mark.parametrize(
    ("dtype", "left", "right", "expected"),
    [
        pytest.param(
            np.int8, [[100, 100]], [[2], [-2]], [[0]],
            id="products-and-partial-sum-outside-int8",
        ),
        pytest.param(
            np.int8, [[100, 100, 100]], [[1], [1], [-1]], [[100]],
            id="only-partial-sum-outside-int8",
        ),
        pytest.param(
            np.int64, [[2**62, 2**62]], [[2], [-2]], [[0]],
            id="products-outside-int64",
        ),
    ],
)
def test_exact_integer_intermediates_may_exceed_dtype(
    dtype, left, right, expected
):
#kiểm tra các giá trị trung gian chính xác của số nguyên có thể vượt quá kiểu dữ liệu
    A, B = np.array(left, dtype=dtype), np.array(right, dtype=dtype)

    _assert_components(_call_preserving(A, B), np.array(expected, dtype=dtype))
    #nếu dtype là np.int8, np.int16, np.int32 hoặc np.int64, các giá trị trung gian trong quá trình tính toán 
    #có thể vượt quá giới hạn của kiểu dữ liệu đó.


@pytest.mark.parametrize(
    ("dtype", "left", "right"),
    [
        pytest.param(np.int8, [[100]], [[2]], id="product-final-overflow"),
        pytest.param(np.int8, [[100, 100]], [[1], [1]], id="sum-overflow"),
        pytest.param(np.int8, [[-100, -100]], [[1], [1]], id="negative"),
        pytest.param(np.int64, [[2**63 - 1]], [[2]], id="int64"),
        pytest.param(np.uint64, [[2**64 - 1]], [[2]], id="uint64"),
        pytest.param(
            np.int8, [[1, 100]], [[1, 0], [0, 2]], id="after-first-output"
        ),
    ],
)
def test_final_integer_overflow_preserves_both_inputs(dtype, left, right):
#kiểm tra tràn số nguyên cuối cùng bảo toàn cả hai đầu vào
    A, B = np.array(left, dtype=dtype), np.array(right, dtype=dtype)

    with pytest.raises(OverflowError):
        _call_preserving(A, B)
    #nếu có tràn số nguyên trong quá trình tính toán, một ngoại lệ OverflowError sẽ được ném ra.


@pytest.mark.parametrize("dtype", [np.int8, np.int64, np.uint64])
def test_integer_storage_boundaries(dtype):
#kiểm tra các ranh giới lưu trữ số nguyên
    limits = np.iinfo(dtype)
    A = np.array([[limits.min, limits.max]], dtype=dtype)
    B = np.eye(2, dtype=dtype)

    _assert_components(_call_preserving(A, B), A)
    #nếu dtype là np.int8, np.int16, np.int32 hoặc np.int64, các giá trị trong mảng A 
    #sẽ được giới hạn trong khoảng từ limits.min đến limits.max, đảm bảo rằng các giá trị này 
    #nằm trong phạm vi lưu trữ của kiểu dữ liệu đó.


@pytest.mark.parametrize("signed_dtype", [np.int8, np.int64])
@pytest.mark.parametrize("reverse", [False, True])
def test_rejects_integer_pair_with_floating_common_dtype(
    signed_dtype, reverse
):
#kiểm tra từ chối cặp số nguyên với kiểu dữ liệu chung là số thực
    A = np.array([[1]], dtype=signed_dtype)
    B = np.array([[2]], dtype=np.uint64)
    if reverse:
        A, B = B, A
    assert np.result_type(A.dtype, B.dtype).kind == "f"

    with pytest.raises(TypeError):
        _call_preserving(A, B)
    #nếu A và B là các mảng số nguyên với kiểu dữ liệu khác nhau,
    #và kiểu dữ liệu chung của chúng là số thực (floating-point),
    #một ngoại lệ TypeError sẽ được ném ra, vì phép nhân ma trận giữa các kiểu dữ liệu số nguyên và số thực không được phép.


@pytest.mark.parametrize("other_dtype", [np.float64, np.complex128])
def test_large_integer_conversion_rounding_is_visible(other_dtype):
#kiểm tra rằng việc chuyển đổi số nguyên lớn sang kiểu dữ liệu khác có thể gây ra làm tròn
    A = np.array([[2**53 + 1]], dtype=np.int64)
    B = np.ones((1, 1), dtype=other_dtype)

    actual = _call_preserving(A, B)

    _assert_components(actual, np.array([[2**53]], dtype=other_dtype))
    assert int(actual[0, 0].real) != int(A[0, 0])
    
    


@pytest.mark.parametrize(
    ("left", "ordered_result"),
    [([1e16, 1, -1e16], 0.0), ([1e16, -1e16, 1], 1.0)],
)
def test_float64_ordered_accumulation_and_cancellation(left, ordered_result):

    """Exact real answer is 1, but prescribed machine order can give 0.

    Compare to the exact answer with an absolute forward-error bound,
    not a small relative tolerance that ignores cancellation. Also
    assert the specifically approved increasing-k machine result.
    """
    A = np.array([left], dtype=np.float64)
    B = np.ones((3, 1), dtype=np.float64)

    actual = _call_preserving(A, B)

    _assert_components(actual, np.array([[ordered_result]]))
    u = np.finfo(np.float64).eps / 2
    gamma = (2 * 3 * u) / (1 - 2 * 3 * u)
    bound = gamma * float(2 * 10**16 + 1)
    assert abs(actual[0, 0] - 1.0) <= bound


def test_float32_keeps_separate_product_and_addition():
    """Fused/wider arithmetic could retain -2**-26; separate steps give 0."""
    A = np.array([[-1, 1 + 2**-13]], dtype=np.float32)
    B = np.array([[1], [1 - 2**-13]], dtype=np.float32)

    _assert_components(
        _call_preserving(A, B), np.array([[0]], dtype=np.float32)
    )


def test_real_nonfinite_inputs_propagate():
    A = np.array([[np.nan], [np.inf], [-np.inf]])
    B = np.array([[2.0]])
    expected = np.array([[np.nan], [np.inf], [-np.inf]])

    _assert_components(_call_preserving(A, B), expected)


def test_zero_times_infinity_is_not_skipped():
    A, B = np.array([[0.0]]), np.array([[np.inf]])

    with pytest.warns(RuntimeWarning, match="invalid"):
        actual = _call_preserving(A, B)

    _assert_components(actual, np.array([[np.nan]]))


@pytest.mark.parametrize("imaginary_infinity", [False, True])
def test_complex_nonfinite_components(imaginary_infinity):
    """Use an independent elementwise oracle for this closed 1x1 product."""
    value = complex(2, np.inf) if imaginary_infinity else complex(np.inf, 2)
    A, B = np.array([[value]]), np.array([[1 + 0j]])
    with pytest.warns(RuntimeWarning, match="invalid"):
        expected = np.multiply(A, B)
    with pytest.warns(RuntimeWarning, match="invalid"):
        actual = _call_preserving(A, B)

    _assert_components(actual, expected)
    if imaginary_infinity:
        assert np.isnan(actual[0, 0].real)
        assert np.isposinf(actual[0, 0].imag)
    else:
        assert np.isposinf(actual[0, 0].real)
        assert np.isnan(actual[0, 0].imag)


@pytest.mark.parametrize("dtype", [np.float16, np.float32, np.float64])
def test_floating_product_overflow_warns(dtype):
    A = np.array([[np.finfo(dtype).max]], dtype=dtype)
    B = np.array([[2]], dtype=dtype)

    with pytest.warns(RuntimeWarning, match="overflow"):
        actual = _call_preserving(A, B)

    _assert_components(actual, np.array([[np.inf]], dtype=dtype))


def test_floating_accumulator_overflow_warns():
    maximum = np.finfo(np.float64).max
    A, B = np.array([[maximum, maximum]]), np.ones((2, 1))

    with pytest.warns(RuntimeWarning, match="overflow"):
        actual = _call_preserving(A, B)

    _assert_components(actual, np.array([[np.inf]]))


def test_floating_overflow_is_not_repaired_by_exact_cancellation():
    maximum = np.finfo(np.float64).max
    A, B = np.array([[maximum, maximum]]), np.array([[2.0], [-2.0]])

    with pytest.warns(RuntimeWarning) as caught:
        actual = _call_preserving(A, B)

    messages = [str(item.message) for item in caught]
    assert any("overflow" in message for message in messages)
    assert any("invalid" in message for message in messages)
    _assert_components(actual, np.array([[np.nan]]))


def test_underflow_result_without_requiring_a_warning():
    """D05 does not guarantee that every underflow emits RuntimeWarning."""
    tiny = np.finfo(np.float32).smallest_subnormal
    A = np.array([[tiny]], dtype=np.float32)
    B = np.array([[0.5]], dtype=np.float32)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", RuntimeWarning)
        actual = _call_preserving(A, B)

    for item in caught:
        assert issubclass(item.category, RuntimeWarning)
        assert "underflow" in str(item.message)
    _assert_components(actual, np.array([[0]], dtype=np.float32))


def test_numpy_warning_modes_are_restored():
    A = np.array([[np.finfo(np.float64).max]])
    B = np.array([[2.0]])
    with np.errstate(over="raise", invalid="raise", under="raise"):
        before = np.geterr()
        with pytest.warns(RuntimeWarning, match="overflow"):
            actual = _call_preserving(A, B)
        assert np.geterr() == before
    assert np.isposinf(actual[0, 0])


def test_prop02_transpose_reverses_product_order():
    R = np.array([[1, -2, 3], [0, 4, 5]])
    S = np.array([[2, 1], [-1, 0], [3, -2]])
    expected = np.array([[13, 11], [-5, -10]])

    left = np.transpose(_call_preserving(R, S))
    right = _call_preserving(np.transpose(S), np.transpose(R))

    _assert_components(left, expected)
    _assert_components(right, expected)


def test_prop03_two_groupings_match_fixed_answer():
    R = np.array([[1, -2, 3], [0, 4, 5]])
    S = np.array([[2, 1], [-1, 0], [3, -2]])
    column = np.array([[1], [-1]])
    expected = np.array([[18], [21]])

    left = _call_preserving(_call_preserving(R, S), column)
    right = _call_preserving(R, _call_preserving(S, column))

    _assert_components(left, expected)
    _assert_components(right, expected)


def test_prop04_fixed_product_and_independent_determinants():
    A, B = np.array([[1, 2], [3, 4]]), np.array([[2, 0], [1, -1]])

    product = _call_preserving(A, B)

    _assert_components(product, np.array([[4, -2], [10, -4]]))
    # Only an independent test oracle, not a determinant implementation.
    determinants = [np.linalg.det(x.astype(float)) for x in (A, B, product)]
    np.testing.assert_allclose(determinants, [-2, -2, 4], rtol=0, atol=1e-12)
    np.testing.assert_allclose(
        determinants[2], determinants[0] * determinants[1], rtol=0, atol=1e-12
    )


@pytest.mark.parametrize(
    ("A", "B"),
    [
        pytest.param(
            np.array([[1, 2, 3], [4, 5, 6]]),
            np.eye(2, dtype=np.int64), id="OP-10",
        ),
        pytest.param(np.ones((2, 1)), np.ones((2, 2)), id="extra-inner-1-2"),
        pytest.param(np.ones((1, 3)), np.ones((2, 1)), id="extra-inner-3-2"),
    ],
)
def test_incompatible_inner_dimensions(A, B):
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
        pytest.param(np.ones((1, 2, 2)), ValueError, id="3-D"),
        pytest.param(np.empty((0, 0)), ValueError, id="empty-both"),
        pytest.param(np.empty((0, 2)), ValueError, id="empty-rows"),
        pytest.param(np.empty((2, 0)), ValueError, id="empty-columns"),
        pytest.param(np.ones((2, 2), dtype=bool), TypeError, id="bool"),
        pytest.param(np.full((2, 2), "1"), TypeError, id="string"),
        pytest.param(np.ones((2, 2), dtype=object), TypeError, id="object"),
        pytest.param(
            np.full((2, 2), "2026-11-24", dtype="datetime64[D]"),
            TypeError, id="datetime",
        ),
        pytest.param(
            np.ones((2, 2), dtype="timedelta64[D]"), TypeError, id="timedelta"
        ),
    ],
)
def test_invalid_inputs_preserve_both_operands(invalid_side, invalid, error):
    valid = np.array([[1, 2], [3, 4]])
    A, B = (invalid, valid) if invalid_side == "A" else (valid, invalid)
    with pytest.raises(error):
        _call_preserving(A, B)


def test_same_array_as_both_operands():
    A = np.array([[1, 2], [3, 4]])
    _assert_components(_call_preserving(A, A), np.array([[7, 10], [15, 22]]))


def test_overlapping_views_preserve_backing_array():
    base = np.array([[1, 2, 3], [4, 5, 6]])
    before = _snapshot(base)

    actual = _call_preserving(base[:, :2], base[:, 1:])

    assert _snapshot(base) == before
    _assert_components(actual, np.array([[12, 15], [33, 42]]))


def test_read_only_negative_stride_inputs():
    base = np.array([[1 + 2j, 3j, 4], [5, 6 - 7j, 8]])
    A = base[:, ::-1]
    B = np.asfortranarray([[2, 3], [4, 5], [6, 7]], dtype=np.float32)
    A.setflags(write=False)
    B.setflags(write=False)
    before = _snapshot(base)
    expected = np.matmul(A, B)

    actual = _call_preserving(A, B)

    assert _snapshot(base) == before
    _assert_components(actual, expected)
