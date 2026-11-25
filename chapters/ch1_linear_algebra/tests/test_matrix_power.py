"""F05 oracles, exponent policy, F04 reuse and numerical limitations."""

from copy import deepcopy
from fractions import Fraction 
#fraction: là mô đun cung cấp các lớp để làm việc với các số hữu tỉ (fractions) trong Python.
import warnings

import numpy as np
import pytest

from chapters.ch1_linear_algebra.src import matrix_power as power_module
from chapters.ch1_linear_algebra.src.matrix_power import matrix_power


def _snapshot(value: object) -> tuple:
#để chụp lại trạng thái của một mảng NumPy hoặc một đối tượng Python khác. 
#Nó trả về một tuple chứa thông tin về mảng (hoặc đối tượng) để có thể so sánh sau này.
    if isinstance(value, np.ndarray):
        return (
            "array", value.shape, value.dtype, value.strides,
            value.flags.writeable, value.tobytes(),
        )
    return ("object", deepcopy(value))
    #nếu value không phải là một mảng NumPy, nó trả về một tuple chứa thông tin về đối tượng Python khác,
    #sử dụng deepcopy để sao chép giá trị của đối tượng đó.


def _call_preserving(A: object, k: object) -> np.ndarray:
#để gọi hàm matrix_power(A, k) trong khi đảm bảo rằng các đối số A và k không bị thay đổi trong quá trình thực hiện.
    before = _snapshot(A)
    exponent_before = _snapshot(k) if isinstance(k, np.ndarray) else None
    try:
        result = matrix_power(A, k)
        assert type(result) is np.ndarray
        assert result.shape == A.shape
        assert result.dtype == np.result_type(A.dtype, A.dtype)
        assert not np.shares_memory(result, A)
        return result
    finally:
        assert _snapshot(A) == before
        if exponent_before is not None:
            assert _snapshot(k) == exponent_before
    #thử gọi hàm matrix_power(A, k) và kiểm tra các điều kiện sau khi thực hiện:
    #- Kết quả phải là một mảng NumPy (np.ndarray).
    #- Kích thước của kết quả phải giống với kích thước của A.
    #- Kiểu dữ liệu của kết quả phải là kiểu dữ liệu kết quả của A.
    #- Kết quả không được chia sẻ bộ nhớ với A (nghĩa là chúng không trỏ đến cùng một vùng nhớ).
    #Cuối cùng, kiểm tra rằng A và k vẫn giữ nguyên trạng thái ban đầu sau khi gọi hàm matrix_power.


def _assert_components(actual: np.ndarray, expected: np.ndarray) -> None:
#để kiểm tra xem hai mảng NumPy actual và expected có cùng hình dạng, kiểu dữ liệu và giá trị thực và ảo hay không.
    assert actual.shape == expected.shape
    assert actual.dtype == expected.dtype
    np.testing.assert_array_equal(actual.real, expected.real)
    np.testing.assert_array_equal(actual.imag, expected.imag)


@pytest.mark.parametrize(
    ("A", "k", "expected"),
    [
        pytest.param(
            np.array([[1, 2], [0, 1]]), 1,
            np.array([[1, 2], [0, 1]]), id="OP-15-PRES-01-F05-k1",
        ),
        pytest.param(
            np.array([[1, 2], [0, 1]]), 3,
            np.array([[1, 6], [0, 1]]), id="OP-16-PRES-01-F05-k3",
        ),
        pytest.param(
            np.array([[1, 2], [0, 1]]), 0,
            np.array([[1, 0], [0, 1]]), id="OP-17-approved-zero-branch",
        ),
        pytest.param(
            np.zeros((2, 2), dtype=np.int64), 3,
            np.zeros((2, 2), dtype=np.int64), id="extra-zero-positive-power",
        ),
        pytest.param(
            np.eye(3, dtype=np.int64), 7,
            np.eye(3, dtype=np.int64), id="extra-identity",
        ),
        pytest.param(
            np.diag([-2, 3]), 3, np.diag([-8, 27]), id="extra-diagonal",
        ),
        pytest.param(
            np.array([[1, 1j], [0, 1]]), 3,
            np.array([[1, 3j], [0, 1]]), id="extra-complex-shear",
        ),
        pytest.param(
            np.array([[1, 2], [3, 4]]), 3,
            np.array([[37, 54], [81, 118]]), id="extra-small-cube",
        ),
        pytest.param(
            np.array([[-3]]), 3, np.array([[-27]]), id="extra-edge-1x1",
        ),
    ],
)
def test_fixed_oracles(A, k, expected):
#kiểm tra các trường hợp cụ thể (oracles) của hàm matrix_power với các ma trận và số mũ đã biết trước.
    _assert_components(_call_preserving(A, k), expected)


@pytest.mark.parametrize("k", [0, 1])
@pytest.mark.parametrize(
    "A",
    [
        pytest.param(np.zeros((2, 2)), id="zero"),
        pytest.param(np.array([[1, 2], [2, 4]]), id="singular"),
        pytest.param(
            np.array([[np.nan, np.inf], [-np.inf, -0.0]]), id="nonfinite-real"
        ),
        pytest.param(
            np.array(
                [[complex(np.nan, 2), complex(3, np.inf)], [1j, -2]]
            ),
            id="nonfinite-complex",
        ),
    ],
)
def test_zero_and_one_do_not_call_multiply(A, k, monkeypatch):
#kiểm tra rằng khi số mũ k là 0 hoặc 1, hàm matrix_multiply không được gọi, 
#vì kết quả có thể được xác định trực tiếp mà không cần nhân ma trận.
    def unexpected_product(*args):
    #để kiểm tra rằng hàm matrix_multiply không được gọi khi k là 0 hoặc 1.
        pytest.fail("k=0/1 must not call matrix_multiply")

    monkeypatch.setattr(power_module, "matrix_multiply", unexpected_product)
    dtype = np.result_type(A.dtype, A.dtype)
    expected = np.eye(A.shape[0], dtype=dtype) if k == 0 else A.astype(dtype)

    _assert_components(_call_preserving(A, k), expected)
    #khi k là 0, kết quả mong đợi là ma trận đơn vị (identity matrix) có cùng kích thước với A 
    #và kiểu dữ liệu là dtype.


@pytest.mark.parametrize("k", [0, 1, 3])
@pytest.mark.parametrize(
    "dtype",
    [
        np.int8, np.uint64, np.float16, np.float32, np.float64,
        np.complex64, np.complex128,
        np.dtype(">i4"), np.dtype(">f8"), np.dtype(">c16"),
    ],
)
def test_result_dtype_in_all_branches(dtype, k):
#kiểm tra rằng kiểu dữ liệu của kết quả trả về từ hàm matrix_power là đúng trong 
#tất cả các trường hợp (k=0, k=1, k>1) và với nhiều kiểu dữ liệu khác nhau.
    A = np.array([[1, 2], [0, 1]], dtype=dtype)
    result_dtype = np.result_type(A.dtype, A.dtype)
    # (I + N)^k = I + k*N for this N with N^2=0: a closed oracle.
    expected = np.array([[1, 2 * k], [0, 1]], dtype=result_dtype)

    _assert_components(_call_preserving(A, k), expected)
    #nếu k là một số nguyên (integer), kết quả mong đợi là ma trận [[1, 2*k], [0, 1]] với kiểu dữ liệu result_dtype.


@pytest.mark.parametrize(
    "k",
    [
        0, 1, 3, np.int8(3), np.int64(3),
        np.uint8(3), np.uint64(3), np.uint64(0),
    ],
)
def test_python_and_numpy_integer_exponents(k):
#kiểm tra rằng hàm matrix_power hoạt động đúng với các số mũ nguyên (integer exponents) 
    A = np.array([[1, 2], [0, 1]])
    expected = np.array([[1, 2 * int(k)], [0, 1]])

    _assert_components(_call_preserving(A, k), expected)
    #nếu k là một số nguyên (integer), kết quả mong đợi là ma trận [[1, 2*k], [0, 1]].


@pytest.mark.parametrize(
    "k",
    [
        True, False, np.bool_(True), np.bool_(False),
        pytest.param(1.0, id="IN-05-float-1.0"),
        pytest.param(1.5, id="IN-05-float-1.5"),
        np.float32(2), np.float64(1), np.nan, np.inf, "3", None, 3 + 0j,
        np.array(3), np.array(3.0), np.array([3]), [3],
    ],
)
def test_rejects_non_integer_or_boolean_exponent(k):
#kiểm tra rằng hàm matrix_power sẽ ném ra lỗi TypeError khi số mũ k không phải là một số nguyên (integer) hoặc boolean.
    A = np.array([[1, 2], [0, 1]])

    with pytest.raises(TypeError):
        _call_preserving(A, k)
    #nếu k không phải là một số nguyên (integer) hoặc boolean, hàm matrix_power sẽ ném ra lỗi TypeError.


@pytest.mark.parametrize(
    ("A", "k"),
    [
        pytest.param(
            np.array([[1, 2], [0, 1]]), -1, id="OP-18-negative-outside-domain"
        ),
        pytest.param(
            np.array([[1, 2], [2, 4]]), -1, id="OP-20-negative-outside-domain"
        ),
        pytest.param(np.eye(2), np.int64(-3), id="extra-negative-numpy-int"),
    ],
)
def test_negative_exponents_do_not_invoke_an_inverse(A, k):
#kiểm tra rằng hàm matrix_power sẽ ném ra lỗi ValueError khi số mũ k là một số âm (negative exponent),
#vì việc tính toán nghịch đảo (inverse) của ma trận không được phép trong trường hợp này.
    """These are domain-rejection tests, not inverse-correctness tests."""
    with pytest.raises(ValueError):
        _call_preserving(A, k)


def test_reuses_f04_left_to_right_and_preserves_intermediates(monkeypatch):
#kiểm tra rằng hàm matrix_power sử dụng lại các sản phẩm trung gian (intermediate products) 
#theo thứ tự từ trái sang phải (left-to-right) và bảo toàn các giá trị trung gian trong quá trình tính toán.
    A = np.array([[1, 2], [0, 1]], dtype=np.int16)
    original_multiply = power_module.matrix_multiply
    calls = []

    def recording_product(left, right):
    #để ghi lại các lần gọi hàm matrix_multiply và các giá trị trung gian trước khi thực hiện phép nhân ma trận.
        before_left, before_right = _snapshot(left), _snapshot(right)
        assert right is A
        assert not np.shares_memory(left, A)
        product = original_multiply(left, right)
        calls.append((left, right, before_left, before_right))
        return product
    #nếu right là ma trận A, left không chia sẻ bộ nhớ với A, và sau khi thực hiện phép nhân ma trận,
    #nó sẽ ghi lại các giá trị left, right, before_left, before_right vào 
    #danh sách calls và trả về kết quả của phép nhân ma trận.

    monkeypatch.setattr(power_module, "matrix_multiply", recording_product)

    actual = _call_preserving(A, 5)

    _assert_components(actual, np.array([[1, 10], [0, 1]], dtype=np.int16))
    assert len(calls) == 4
    for left, right, before_left, before_right in calls:
        assert _snapshot(left) == before_left
        assert _snapshot(right) == before_right
    #nếu k là 5, hàm matrix_power sẽ thực hiện 4 lần gọi hàm matrix_multiply để tính toán A^5, 
    #và các giá trị trung gian sẽ được bảo toàn trong quá trình tính toán.


@pytest.mark.parametrize(
    ("A", "k"),
    [
        pytest.param(np.array([[12]], dtype=np.int8), 2, id="int8-square"),
        pytest.param(np.array([[-3]], dtype=np.int8), 5, id="negative-int8"),
        pytest.param(np.array([[2**32]], dtype=np.uint64), 2, id="uint64"),
    ],
)
def test_integer_power_overflow_preserves_input(A, k):
#kiểm tra rằng khi tính toán lũy thừa của ma trận với kiểu dữ liệu số nguyên (integer) có thể gây ra tràn số (overflow),
#hàm matrix_power sẽ ném ra lỗi OverflowError và bảo toàn giá trị của ma trận đầu vào A.
    with pytest.raises(OverflowError):
        _call_preserving(A, k)


def test_intermediate_matrix_can_overflow_even_when_final_exact_power_fits():
#kiểm tra rằng trong quá trình tính toán lũy thừa của ma trận, các sản phẩm trung gian 
#có thể gây ra tràn số (overflow) ngay cả khi kết quả cuối cùng là chính xác và không gây tràn số.
    """A^2 contains 200 outside int8, although the exact A^3 is zero."""
    A = np.array([[0, 100, 0], [0, 0, 2], [0, 0, 0]], dtype=np.int8)
    independent_wide_reference = np.linalg.matrix_power(A.astype(np.int64), 3)
    np.testing.assert_array_equal(
        independent_wide_reference, np.zeros((3, 3), dtype=np.int64)
    )

    with pytest.raises(OverflowError):
        _call_preserving(A, 3)
    #nếu A là một ma trận int8, khi tính toán A^3, các sản phẩm trung gian có thể vượt quá giới hạn 
    #của kiểu dữ liệu int8, dẫn đến tràn số (overflow) và ném ra lỗi OverflowError.


@pytest.mark.parametrize("k", [2, 3])
def test_f04_exact_scalar_intermediates_are_not_prematurely_limited(k):
#kiểm tra rằng trong quá trình tính toán lũy thừa của ma trận, các sản phẩm trung gian là các số vô hướng (scalar) chính xác
#sẽ không bị giới hạn quá sớm (prematurely limited) và vẫn giữ nguyên giá trị chính xác của chúng.
    """Scalar products +/-10000 cancel; the intermediate matrix fits."""
    A = np.array([[100, 100], [-100, -100]], dtype=np.int8)

    _assert_components(
        _call_preserving(A, k), np.zeros((2, 2), dtype=np.int8)
    )
    #nếu A là một ma trận int8, khi tính toán A^k, các sản phẩm trung gian là các 
    #số vô hướng (scalar) chính xác sẽ không bị giới hạn quá sớm và kết quả cuối cùng sẽ là 
    #ma trận không (zero matrix) với kiểu dữ liệu int8.


@pytest.mark.parametrize(
    "dtype", [np.float16, np.float32, np.float64, np.complex64, np.complex128]
)
def test_float_shear_against_closed_oracle_and_numpy(dtype):
#kiểm tra rằng khi tính toán lũy thừa của ma trận shear với các kiểu dữ liệu số thực (float) và số phức (complex),
#kết quả trả về từ hàm matrix_power sẽ gần đúng với kết quả từ công thức đóng (closed formula) 
#và kết quả từ hàm np.linalg.matrix_power của NumPy.
    """Use a closed power formula and a bound specific to this family.

    For [[1,t],[0,1]], A^k=[[1,k*t],[0,1]]. The only nontrivial rounding
    in each repeated product is the addition r+t, per real/imaginary
    component. Bound it by gamma_(k-1)*abs(k*t), with u=eps/2. An extra
    float64 unit roundoff covers conversion of the exact Fraction oracle.
    Two such bounds allow independently rounded NumPy grouping. This
    is not a bound for arbitrary matrix powers or ill-conditioned data.
    """
    k = 7
    t = 0.1 + 0.2j if np.dtype(dtype).kind == "c" else 0.1
    A = np.array([[1, t], [0, 1]], dtype=dtype)
    stored_t = A[0, 1]
    exact_real = Fraction.from_float(float(stored_t.real)) * k
    exact_imag = Fraction.from_float(float(stored_t.imag)) * k
    #k = 7, t = 0.1 + 0.2j (nếu dtype là complex) hoặc t = 0.1 (nếu dtype là float).
    if A.dtype.kind == "c":
        reference = np.array(
            [[1, complex(float(exact_real), float(exact_imag))], [0, 1]]
        )
    else:
        reference = np.array([[1, float(exact_real)], [0, 1]])
    #nếu dtype là complex, reference là ma trận [[1, k*t], [0, 1]] với t là số phức.
    #nếu dtype là float, reference là ma trận [[1, k*t], [0, 1]] với t là số thực.

    actual = _call_preserving(A, k)
    independent_numpy = np.linalg.matrix_power(A, k)

    assert actual.shape == independent_numpy.shape == reference.shape
    assert actual.dtype == independent_numpy.dtype == np.dtype(dtype)
    u = float(np.finfo(actual.real.dtype).eps) / 2
    gamma = (k - 1) * u / (1 - (k - 1) * u)
    oracle_u = np.finfo(np.float64).eps / 2
    #u là nửa độ chính xác (half precision) của kiểu dữ liệu float, gamma là một hằng số liên quan đến 
    #số lần nhân ma trận, và oracle_u là nửa độ chính xác của float64.
    for component, numpy_component, expected in (
        (actual.real, independent_numpy.real, reference.real),
        (actual.imag, independent_numpy.imag, reference.imag),
    ):
        bound = (gamma + oracle_u) * np.abs(expected)
        assert np.all(np.abs(component.astype(float) - expected) <= bound)
        assert np.all(
            np.abs(component.astype(float) - numpy_component) <= 2 * bound
        )
    #kiểm tra rằng các thành phần thực (real) và ảo (imaginary) của kết quả actual, 
    #independent_numpy và reference đều nằm trong giới hạn (bound) đã xác định trước.


@pytest.mark.parametrize("k", [2, 3])
def test_selected_large_term_cancellation(k):
#kiểm tra rằng khi tính toán lũy thừa của ma trận với các số lớn, các sản phẩm trung gian có thể bị 
#hủy bỏ và kết quả cuối cùng là ma trận không 
    """These identical rounded opposite products cancel exactly, A^2=0."""
    A = np.array([[1e16, 1e16], [-1e16, -1e16]])

    _assert_components(_call_preserving(A, k), np.zeros((2, 2)))
    #nếu A là một ma trận với các số lớn, khi tính toán A^k, 
    #các sản phẩm trung gian có thể bị hủy bỏ và kết quả cuối cùng sẽ là ma trận không (zero matrix).


@pytest.mark.parametrize("value", [np.nan, np.inf])
def test_nonfinite_positive_power(value):
#kiểm tra rằng khi tính toán lũy thừa của ma trận với các giá trị không hữu hạn (non-finite values) như NaN hoặc Inf,
#kết quả cuối cùng sẽ là ma trận chứa các giá trị không hữu hạn tương ứng.
    A = np.array([[value]])

    _assert_components(_call_preserving(A, 3), np.array([[value]]))


def test_f04_invalid_warnings_are_propagated_without_zero_skipping():
#kiểm tra rằng khi tính toán lũy thừa của ma trận với các giá trị không hợp lệ (invalid values) như Inf,
#cảnh báo RuntimeWarning sẽ được phát ra và kết quả cuối cùng sẽ chứa các giá trị không hợp lệ tương ứng.
    A = np.array([[np.inf, 0.0], [0.0, 1.0]])

    with pytest.warns(RuntimeWarning, match="invalid"):
        actual = _call_preserving(A, 2)

    _assert_components(actual, np.array([[np.inf, np.nan], [np.nan, 1.0]]))
    #nếu A là một ma trận với các giá trị không hợp lệ (invalid values) như Inf, khi tính toán A^2,
    #cảnh báo RuntimeWarning sẽ được phát ra và kết quả cuối cùng sẽ chứa các giá trị không hợp lệ tương ứng, 
    #ví dụ như [[Inf, NaN], [NaN


def test_floating_overflow_warning_and_configuration_preservation():
#kiểm tra rằng khi tính toán lũy thừa của ma trận với các giá trị lớn có thể gây ra tràn số (overflow),
#cảnh báo RuntimeWarning sẽ được phát ra và cấu hình lỗi của NumPy sẽ được bảo toàn sau khi thực hiện.
    A = np.array([[np.finfo(np.float32).max]], dtype=np.float32)
    with np.errstate(over="raise", invalid="raise", under="raise"):
        before = np.geterr()
        with pytest.warns(RuntimeWarning, match="overflow"):
            actual = _call_preserving(A, 2)
        assert np.geterr() == before

    _assert_components(actual, np.array([[np.inf]], dtype=np.float32))
    #nếu A là một ma trận với các giá trị lớn có thể gây ra tràn số (overflow), khi tính toán A^2,
    #cảnh báo RuntimeWarning sẽ được phát ra và kết quả cuối cùng sẽ là ma trận chứa giá trị Inf, 
    #và cấu hình lỗi của NumPy sẽ được bảo toàn sau khi thực


def test_underflow_does_not_require_a_warning():
#kiểm tra rằng khi tính toán lũy thừa của ma trận với các giá trị nhỏ có thể gây ra tràn số (underflow),
#cảnh báo RuntimeWarning sẽ được phát ra và kết quả cuối cùng sẽ là ma trận chứa giá trị 0, 
#và cấu hình lỗi của NumPy sẽ được bảo toàn sau khi thực hiện 
    A = np.array([[np.finfo(np.float32).smallest_subnormal]], dtype=np.float32)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", RuntimeWarning)
        actual = _call_preserving(A, 2)

    for item in caught:
        assert issubclass(item.category, RuntimeWarning)
        assert "underflow" in str(item.message)
    _assert_components(actual, np.array([[0]], dtype=np.float32))
    #nếu A là một ma trận với các giá trị nhỏ có thể gây ra tràn số (underflow), khi tính toán A^2,
    #cảnh báo RuntimeWarning sẽ được phát ra và kết quả cuối cùng sẽ là ma trận chứa giá trị 0, 
    #và cấu hình lỗi của NumPy sẽ được bảo toàn sau khi thực hiện.


@pytest.mark.parametrize(
    ("A", "k", "error"),
    [
        pytest.param([[1, 2], [3, 4]], 0, TypeError, id="list"),
        pytest.param(((1, 2), (3, 4)), 1, TypeError, id="tuple"),
        pytest.param([[1, 2], [3]], 2, TypeError, id="ragged-list"),
        pytest.param(None, 0, TypeError, id="none"),
        pytest.param(3, 1, TypeError, id="scalar"),
        pytest.param(np.array(3), 0, ValueError, id="0-D"),
        pytest.param(np.array([1, 2]), 1, ValueError, id="1-D"),
        pytest.param(np.ones((1, 2, 2)), 2, ValueError, id="3-D"),
        pytest.param(np.empty((0, 0)), 0, ValueError, id="empty-both"),
        pytest.param(np.empty((0, 2)), 1, ValueError, id="empty-rows"),
        pytest.param(np.empty((2, 0)), 2, ValueError, id="empty-columns"),
        pytest.param(
            np.array([[1, -2, 3], [0, 4, 5]]), 2, ValueError, id="OP-19"
        ),
        pytest.param(
            np.ones((2, 3)), 0, ValueError, id="nonsquare-zero-power"
        ),
        pytest.param(
            np.ones((2, 2), dtype=bool), 0, TypeError, id="bool-dtype"
        ),
        pytest.param(np.full((2, 2), "1"), 1, TypeError, id="string-dtype"),
        pytest.param(np.ones((2, 2), dtype=object), 2, TypeError, id="object"),
        pytest.param(
            np.full((2, 2), "2026-11-24", dtype="datetime64[D]"),
            0, TypeError, id="datetime",
        ),
        pytest.param(
            np.ones((2, 2), dtype="timedelta64[D]"),
            1, TypeError, id="timedelta",
        ),
    ],
)
def test_invalid_matrix_inputs(A, k, error):
#kiểm tra rằng hàm matrix_power sẽ ném ra lỗi TypeError hoặc ValueError khi ma trận đầu vào A không hợp lệ,
#ví dụ như không phải là ma trận vuông (non-square), có kiểu dữ liệu không hợp lệ, 
#hoặc có số chiều không hợp lệ
    with pytest.raises(error):
        _call_preserving(A, k)


@pytest.mark.parametrize("layout", ["reversed-real", "reversed-complex", "F"])
def test_read_only_views_preserve_backing_array(layout):
#kiểm tra rằng khi tính toán lũy thừa của ma trận với các mảng NumPy chỉ đọc (read-only views),
#các mảng gốc (backing arrays) sẽ được bảo toàn và không bị thay đổi trong quá trình tính toán.
    if layout == "reversed-real":
        base = np.array([[1, 2], [3, 4]])
        A = base[::-1, ::-1]
    else:
        base = np.array([[1 + 2j, 3j], [4, 5 - 1j]], dtype=np.complex64)
        if layout == "reversed-complex":
            A = base[::-1, ::-1]
        else:
            base = np.asfortranarray(base)
            A = base.view()
    #nếu layout là "reversed-real", base là ma trận [[1, 2], [3, 4]] và A là một view đảo ngược của base.
    #nếu layout là "reversed-complex", base là ma trận [[1 + 2j, 3j], [4, 5 - 1j]] và A là một view đảo ngược của base.
    #nếu layout là "F", base là ma trận [[1 + 2j, 3j], [4, 5 - 1j]] 
    #được lưu trữ theo thứ tự cột (Fortran order) và A là một view của base.
    A.setflags(write=False)
    before = _snapshot(base)
    # Small integer-valued real/complex data are exactly representable here.
    expected = np.linalg.matrix_power(A, 3)

    actual = _call_preserving(A, 3)

    assert _snapshot(base) == before
    _assert_components(actual, expected)
