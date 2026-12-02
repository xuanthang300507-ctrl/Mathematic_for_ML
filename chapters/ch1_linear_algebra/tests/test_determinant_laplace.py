"""Independent F12 oracles, arithmetic contracts and recursion evidence.

Only Laplace branches are claimed. Small exact references use the
Leibniz permutation formula, not recursive minors or the implementation.
Instrumentation complements numeric oracles for Oracle section 9.3.
"""

import importlib
import sys
import warnings
from copy import deepcopy
from fractions import Fraction
from itertools import permutations
from types import FrameType
from typing import Callable

import numpy as np
import pytest

from chapters.ch1_linear_algebra.src.determinant_laplace import (
    determinant_laplace,
)


laplace_module = importlib.import_module(
    "chapters.ch1_linear_algebra.src.determinant_laplace"
)


def _snapshot(value: object) -> tuple:
    if isinstance(value, np.ndarray):
        return (value.shape, value.dtype, value.strides,
                value.flags.writeable, value.tobytes())
    return (deepcopy(value),)


def _call_preserving(A: object) -> int | np.generic:
    before = _snapshot(A)
    try:
        result = determinant_laplace(A)
        if A.dtype.kind in "iu":
            assert type(result) is int
        else:
            expected_dtype = np.result_type(A.dtype, A.dtype)
            assert type(result) is expected_dtype.type
            assert result.dtype == expected_dtype
            assert not isinstance(result, np.ndarray)
        return result
    finally:
        assert _snapshot(A) == before


def _leibniz_exact(A: np.ndarray) -> tuple:
    """Exact rational real/imaginary parts and absolute-term scale.

    Float components are converted from their actual stored binary
    values. The reference uses permutations and exact rational products,
    independent of Laplace grouping and intermediate dtype rounding.
    """
    size = A.shape[0]
    real_total = imag_total = scale = Fraction(0)
    for order in permutations(range(size)):
        inversions = sum(order[i] > order[j]
                         for i in range(size) for j in range(i + 1, size))
        real_product, imag_product = Fraction(1), Fraction(0)
        for row, column in enumerate(order):
            value = A[row, column]
            if A.dtype.kind in "iu":
                real, imag = Fraction(int(value)), Fraction(0)
            else:
                real = Fraction(float(value.real))
                imag = Fraction(float(value.imag))
            real_product, imag_product = (
                real_product * real - imag_product * imag,
                real_product * imag + imag_product * real,
            )
        sign = -1 if inversions % 2 else 1
        real_total += sign * real_product
        imag_total += sign * imag_product
        scale += abs(real_product) + abs(imag_product)
    return real_total, imag_total, scale


@pytest.mark.parametrize(
    ("A", "expected"),
    [
        pytest.param(np.array([[-3]]), -3, id="DET-01"),
        pytest.param(np.array([[2, 3], [5, 7]]), -1, id="DET-02"),
        pytest.param(np.array([[2, 1, 3], [4, 1, 2], [1, 5, 1]]),
                     37, id="DET-03-all-three-signs"),
        pytest.param(np.array([[1, 2, 3], [2, 4, 6], [0, 1, 1]]),
                     0, id="DET-04"),
        pytest.param(np.array([[1, 2, 3], [0, 0, 0], [4, 5, 6]]),
                     0, id="DET-05"),
        pytest.param(np.array([[1, 0, 2], [3, 0, 4], [5, 0, 6]]),
                     0, id="DET-06"),
        pytest.param(np.array([[1, 2, 3], [4, 5, 6], [1, 2, 3]]),
                     0, id="DET-07"),
        pytest.param(np.array([[1, 1, 2], [3, 3, 4], [5, 5, 6]]),
                     0, id="DET-08"),
        pytest.param(np.array([[2, -1, 4], [0, -3, 5], [0, 0, 4]]),
                     -24, id="DET-09-no-elimination-required"),
        pytest.param(np.array([[0, 2], [3, 4]]), -6, id="DET-10"),
        pytest.param(np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]]),
                     1, id="DET-11"),
        pytest.param(np.array([[1j, 1], [2, 1 + 1j]]),
                     -3 + 1j, id="DET-13"),
    ],
)
def test_official_determinant_values(
    A: np.ndarray, expected: complex,
) -> None:
    assert _call_preserving(A) == expected


@pytest.mark.parametrize(
    ("A", "expected"),
    [
        pytest.param(np.array([[1, 2], [3, 4]]), -2, id="PROP-04-A"),
        pytest.param(np.array([[2, 0], [1, -1]]), -2, id="PROP-04-B"),
        pytest.param(np.array([[4, -2], [10, -4]]), 4, id="PROP-04-AB"),
        pytest.param(np.array([[1, 2], [3, 4]]), -2, id="PROP-05-A"),
        pytest.param(np.array([[1, 3], [2, 4]]), -2, id="PROP-05-T"),
        pytest.param(np.array([[3, 4], [1, 2]]), 2, id="PROP-05-S"),
        pytest.param(np.array([[-3, -6], [3, 4]]), 6, id="PROP-05-D"),
        pytest.param(np.array([[1, 2], [5, 8]]), -2, id="PROP-05-E"),
        pytest.param(np.array([[2, 1, 3], [4, 1, 2], [1, 5, 1]]),
                     37, id="PRES-03-G-Laplace-only"),
        pytest.param(np.array([[0, 2], [3, 4]]),
                     -6, id="PRES-03-P-Laplace-only"),
    ],
)
def test_property_and_preservation_oracle_values(
    A: np.ndarray, expected: int,
) -> None:
    # Fixed individual determinants avoid relying on a property alone.
    assert _call_preserving(A) == expected


@pytest.mark.parametrize("dtype", ["f2", "f4", "f8"])
def test_det14_distinguishes_exact_decimal_from_stored_input(
    dtype: str,
) -> None:
    exact_decimal = Fraction(1, 10**12)
    A = np.array([[1, 1], [1, 1 + 1e-12]], dtype=dtype)
    stored_delta = Fraction(float(A[1, 1])) - Fraction(1)
    if dtype == "f8":
        assert stored_delta != 0
        assert stored_delta != exact_decimal
    else:
        assert stored_delta == 0
    result = _call_preserving(A)
    # This dyadic difference is exactly representable for these cases.
    assert Fraction(float(result)) == stored_delta


@pytest.mark.parametrize("dtype", ["f2", "f4", "f8", "c8", "c16"])
@pytest.mark.parametrize(
    ("data", "expected"),
    [([[-3]], -3), ([[2, 3], [5, 7]], -1),
     ([[2, 1, 3], [4, 1, 2], [1, 5, 1]], 37)],
)
def test_result_dtype_and_exact_small_values(
    dtype: str, data: list, expected: int,
) -> None:
    assert _call_preserving(np.array(data, dtype=dtype)) == expected


@pytest.mark.parametrize("dtype", [">f4", ">f8", ">c8", ">c16"])
def test_non_native_byte_order_has_native_result_policy(dtype: str) -> None:
    for data, expected in [([[-3]], -3), ([[2, 3], [5, 7]], -1),
                           ([[2, 1, 3], [4, 1, 2], [1, 5, 1]], 37)]:
        assert _call_preserving(np.array(data, dtype=dtype)) == expected


@pytest.mark.parametrize(
    ("A", "expected"),
    [
        pytest.param(np.array([[2, 3], [5, 7]], dtype="u1"), -1,
                     id="unsigned-input-negative-result"),
        pytest.param(np.array([[2**62, 0], [0, 2**62]], dtype="i8"),
                     2**124, id="result-exceeds-int64"),
        pytest.param(np.array([[2**64 - 1, 0], [0, 2**64 - 1]], dtype="u8"),
                     (2**64 - 1)**2, id="result-exceeds-uint64"),
        pytest.param(np.full((2, 2), 2**62, dtype="i8"), 0,
                     id="huge-products-cancel"),
        pytest.param(np.array([[1, 1, 0], [2**62, 2**62, 0],
                               [0, 0, 2**62]], dtype="i8"), 0,
                     id="huge-minor-results-cancel"),
        pytest.param(np.array([[0, 120, 120], [120, 120, 120],
                               [120, 120, 0]], dtype="i1"), 1728000,
                     id="small-integer-dtype-no-overflow"),
        pytest.param(np.array([[2**64 - 1]], dtype="u8"), 2**64 - 1,
                     id="uint64-1x1-is-python-int"),
    ],
)
def test_integer_arithmetic_is_unbounded(
    A: np.ndarray, expected: int,
) -> None:
    with np.errstate(all="raise"):
        assert _call_preserving(A) == expected


@pytest.mark.parametrize("size", [4, 5, 6, 7, 8])
def test_higher_order_identity_and_triangular_values(size: int) -> None:
    A = np.eye(size, dtype="i8")
    if size == 4:
        A[0, 0] = -2
        A[0, 3] = 7
        expected = -2
    elif size == 5:
        A[4, 4] = 3
        A[3, 0] = -5
        expected = 3
    elif size == 7:
        A[:] = 1  # Singular, yet all recursive branches must be visited.
        expected = 0
    else:
        expected = 1
    assert _call_preserving(A) == expected


@pytest.mark.parametrize("dtype", ["f2", "f4", "f8", "c8", "c16"])
def test_float_complex_against_exact_independent_leibniz(dtype: str) -> None:
    A = np.array([[0.1, -0.2, 0.7], [1.25, 2.5, -0.3],
                  [0.6, 0.4, 1.2]], dtype=dtype)
    if A.dtype.kind == "c":
        A[0, 1] = -0.2 + 0.3j
        A[2, 0] = 0.6 - 0.4j
    reference_real, reference_imag, scale = _leibniz_exact(A)
    result = _call_preserving(A)
    assert np.isfinite(result)
    error = (abs(Fraction(float(result.real)) - reference_real)
             + abs(Fraction(float(result.imag)) - reference_imag))
    # For these small finite cases, use a conservative O(n^2*eps) bound
    # times the sum of absolute permutation terms. This includes dtype,
    # operation depth, scale and cancellation; it is not a zero threshold.
    bound = 8 * A.shape[0]**2 * float(np.finfo(dtype).eps) * float(scale)
    assert float(error) <= bound


def test_dense_integer_and_row_swap_against_leibniz() -> None:
    A = np.array([[3, 2, 0, 1], [4, 0, 1, 2],
                  [3, 0, 2, 1], [9, 2, 3, 1]], dtype="i8")
    reference, imaginary, _ = _leibniz_exact(A)
    assert imaginary == 0 and reference.denominator == 1
    assert _call_preserving(A) == int(reference)
    swapped = A[[1, 0, 2, 3]].copy()
    assert _call_preserving(swapped) == -int(reference)


@pytest.mark.parametrize("dtype", ["i8", "f4", "c8"])
def test_minor_tree_order_ownership_and_zero_coefficient(
    dtype: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    A = np.array([[0, 2, 3, 4], [5, 6, 7, 8],
                  [9, 10, 11, 12], [13, 14, 15, 16]], dtype=dtype)
    original = laplace_module._laplace
    nodes = []

    def observe(matrix: np.ndarray, scalar_type: type) -> int | np.generic:
        nodes.append(matrix)
        return original(matrix, scalar_type)

    monkeypatch.setattr(laplace_module, "_laplace", observe)
    reference, imaginary, _ = _leibniz_exact(A)
    assert imaginary == 0
    assert _call_preserving(A) == int(reference)
    # Manually listed depth-first tree: root, then each 3x3 minor and
    # its three 2x2 children. The root coefficient of column zero is 0.
    expected = [
        A.copy(),
        [[6, 7, 8], [10, 11, 12], [14, 15, 16]],
        [[11, 12], [15, 16]], [[10, 12], [14, 16]],
        [[10, 11], [14, 15]],
        [[5, 7, 8], [9, 11, 12], [13, 15, 16]],
        [[11, 12], [15, 16]], [[9, 12], [13, 16]],
        [[9, 11], [13, 15]],
        [[5, 6, 8], [9, 10, 12], [13, 14, 16]],
        [[10, 12], [14, 16]], [[9, 12], [13, 16]],
        [[9, 10], [13, 14]],
        [[5, 6, 7], [9, 10, 11], [13, 14, 15]],
        [[10, 11], [14, 15]], [[9, 11], [13, 15]],
        [[9, 10], [13, 14]],
    ]
    assert len(nodes) == 17
    for index, (node, data) in enumerate(zip(nodes, expected)):
        np.testing.assert_array_equal(node, np.array(data, dtype=dtype))
        if index:
            for earlier in nodes[:index]:
                assert not np.shares_memory(node, earlier)


@pytest.mark.parametrize("dtype", ["i1", "u8", "f2", "f4", "f8", "c8",
                                   "c16"])
def test_observed_arithmetic_intermediates_keep_approved_type(
    dtype: str,
) -> None:
    A = np.array([[2, 1, 3], [4, 1, 2], [1, 5, 1]], dtype=dtype)
    expected_type = (int if A.dtype.kind in "iu"
                     else np.result_type(A.dtype, A.dtype).type)
    names = {"a", "b", "c", "d", "product_ad", "product_bc", "result",
             "total", "coefficient", "minor_det", "term"}
    seen = set()
    code = laplace_module._laplace.__code__

    def trace(frame: FrameType, event: str, arg: object) -> Callable | None:
        if frame.f_code is not code:
            return None
        for name in names & set(frame.f_locals):
            assert type(frame.f_locals[name]) is expected_type
            seen.add(name)
        if event == "return":
            assert type(arg) is expected_type
        return trace

    previous_trace = sys.gettrace()
    sys.settrace(trace)
    try:
        assert _call_preserving(A) == 37
    finally:
        sys.settrace(previous_trace)
    assert seen == names


@pytest.mark.parametrize(
    ("dtype", "large"),
    [("f2", 2048), ("f4", 2**24), ("f8", 2**53),
     ("c8", 2**24), ("c16", 2**53)],
)
def test_accumulation_order_is_first_to_last_column(
    dtype: str, large: int,
) -> None:
    # All three minor determinants are 1: (large-large)+1 == 1.
    # Regrouping as (large+1)-large loses the unit in this dtype.
    A = np.array([[large, large, 1], [1, 1, 0], [0, 1, 1]], dtype=dtype)
    assert _call_preserving(A) == 1


@pytest.mark.parametrize(
    ("dtype", "large"),
    [("f2", 256), ("f4", 1e20), ("f8", 1e308),
     ("c8", 1e20), ("c16", 1e308)],
)
def test_overflow_invalid_warnings_and_error_policy_restoration(
    dtype: str, large: float,
) -> None:
    A = np.full((2, 2), large, dtype=dtype)
    before = np.geterr().copy()
    with np.errstate(all="raise"):
        with pytest.warns(RuntimeWarning) as caught:
            result = _call_preserving(A)
        assert np.geterr() == dict.fromkeys(before, "raise")
    assert np.geterr() == before
    assert np.isnan(result)
    messages = [str(item.message) for item in caught]
    assert any("overflow" in message for message in messages)
    assert any("invalid" in message for message in messages)
    print(f"{dtype}: observed {len(messages)} warnings: {messages}")


def test_zero_coefficient_does_not_skip_nonfinite_minor() -> None:
    A = np.array([[0, 0, 0], [0, 1e20, 1e20],
                  [0, 1e20, 1e20]], dtype="f4")
    with pytest.warns(RuntimeWarning) as caught:
        result = _call_preserving(A)
    assert np.isnan(result)  # 0 * NaN must be evaluated, not skipped.
    print(f"zero coefficient: observed {len(caught)} arithmetic warnings")


@pytest.mark.parametrize("dtype", ["f2", "f4", "f8", "c8", "c16"])
def test_underflow_keeps_result_without_requiring_a_warning(
    dtype: str,
) -> None:
    tiny = np.finfo(dtype).smallest_subnormal
    A = np.array([[tiny, 0], [0, 0.5]], dtype=dtype)
    assert A[0, 0] != 0
    before = np.geterr().copy()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", RuntimeWarning)
        with np.errstate(all="raise"):
            result = _call_preserving(A)
            assert np.geterr() == dict.fromkeys(before, "raise")
    assert np.geterr() == before
    assert result == 0
    assert all(issubclass(item.category, RuntimeWarning) for item in caught)
    print(f"{dtype}: underflow result zero; observed {len(caught)} warnings")


@pytest.mark.parametrize("outer_policy", ["raise", "ignore"])
def test_error_policy_restored_when_helper_raises(
    outer_policy: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(matrix: np.ndarray, scalar_type: type) -> int:
        assert np.geterr() == dict.fromkeys(np.geterr(), "warn")
        raise RuntimeError("injected helper exception")

    monkeypatch.setattr(laplace_module, "_laplace", fail)
    before = np.geterr().copy()
    with np.errstate(all=outer_policy):
        with pytest.raises(RuntimeError, match="injected helper"):
            _call_preserving(np.eye(3, dtype="f4"))
        assert np.geterr() == dict.fromkeys(before, outer_policy)
    assert np.geterr() == before


@pytest.mark.parametrize(
    ("dtype", "bad"),
    [("f4", np.nan), ("f8", np.inf), ("f8", -np.inf),
     ("c8", complex(np.nan, 0)), ("c16", complex(0, np.nan)),
     ("c16", complex(np.inf, 0)), ("c8", complex(0, -np.inf))],
)
@pytest.mark.parametrize("position", [(0, 1), (1, 1), (2, 0), (2, 2),
                                      None])
def test_nonfinite_input_rejected_before_recursion(
    dtype: str, bad: complex, position: tuple | None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(*args: object) -> None:
        pytest.fail("Input validation must finish before recursion.")

    monkeypatch.setattr(laplace_module, "_laplace", fail)
    if position is None:
        A = np.array([[bad]], dtype=dtype)
    else:
        A = np.zeros((3, 3), dtype=dtype)
        A[position] = bad
    before = np.geterr().copy()
    with pytest.raises(ValueError):
        _call_preserving(A)
    assert np.geterr() == before


@pytest.mark.parametrize(
    ("A", "error"),
    [
        pytest.param([[1, 0], [0, 1]], TypeError, id="list"),
        pytest.param(((1, 0), (0, 1)), TypeError, id="tuple"),
        pytest.param([[1, 2], [3]], TypeError, id="ragged-list"),
        pytest.param(None, TypeError, id="none"),
        pytest.param(1, TypeError, id="scalar"),
        pytest.param(np.array(1), ValueError, id="0d-array"),
        pytest.param(np.array([1, 2]), ValueError, id="1d-array"),
        pytest.param(np.ones((1, 1, 1)), ValueError, id="3d-array"),
        pytest.param(np.empty((0, 0)), ValueError, id="empty-square"),
        pytest.param(np.empty((0, 2)), ValueError, id="empty-rows"),
        pytest.param(np.empty((2, 0)), ValueError, id="empty-columns"),
        pytest.param(np.array([[1, -2, 3], [0, 4, 5]]), ValueError,
                     id="DET-12-outside-domain"),
        pytest.param(np.zeros((3, 2)), ValueError, id="tall-rectangle"),
        pytest.param(np.eye(2, dtype=bool), TypeError, id="boolean-dtype"),
        pytest.param(np.array([["1"]]), TypeError, id="unicode-dtype"),
        pytest.param(np.array([[b"1"]]), TypeError, id="bytes-dtype"),
        pytest.param(np.array([[1]], dtype=object), TypeError,
                     id="object-dtype"),
        pytest.param(np.array([["2026-11-25"]], dtype="datetime64[D]"),
                     TypeError, id="datetime-dtype"),
        pytest.param(np.array([[1]], dtype="timedelta64[D]"), TypeError,
                     id="timedelta-dtype"),
        pytest.param(np.zeros((1, 1), dtype=[("x", "i4")]), TypeError,
                     id="structured-dtype"),
    ],
)
def test_invalid_inputs_raise_and_preserve(A: object, error: type) -> None:
    with pytest.raises(error):
        _call_preserving(A)


def test_order_nine_rejected_before_recursion(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(*args: object) -> None:
        pytest.fail("Order nine must not enter the recursive helper.")

    monkeypatch.setattr(laplace_module, "_laplace", fail)
    with pytest.raises(ValueError):
        _call_preserving(np.eye(9, dtype="i8"))


@pytest.mark.parametrize("layout", ["fortran", "strided", "negative"])
@pytest.mark.parametrize("read_only", [False, True])
@pytest.mark.parametrize("outcome", ["nonzero", "zero", "error"])
def test_views_layouts_and_backing_preservation(
    layout: str, read_only: bool, outcome: str,
) -> None:
    data = np.array([[2, 1, 3], [4, 1, 2], [1, 5, 1]], dtype="f8")
    expected = 37
    if outcome == "zero":
        data[2] = data[0]
        expected = 0
    elif outcome == "error":
        data[2, 2] = np.nan
    if layout == "fortran":
        base = np.asfortranarray(data)
        A = base.view()
    elif layout == "strided":
        base = np.full((6, 6), 17.0)
        A = base[::2, ::2]
        A[:] = data
    else:
        base = data[::-1, ::-1].copy()
        A = base[::-1, ::-1]
    A.flags.writeable = not read_only
    before_base = _snapshot(base)
    if outcome == "error":
        with pytest.raises(ValueError):
            _call_preserving(A)
    else:
        assert _call_preserving(A) == expected
    assert _snapshot(base) == before_base
