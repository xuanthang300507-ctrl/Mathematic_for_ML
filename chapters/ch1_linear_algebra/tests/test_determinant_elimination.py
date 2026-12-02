"""Independent F13 oracles, elimination traces and numerical-state tests."""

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

from chapters.ch1_linear_algebra.src.determinant_elimination import (
    determinant_elimination,
)
from chapters.ch1_linear_algebra.src.determinant_laplace import (
    determinant_laplace,
)


elimination_module = importlib.import_module(
    "chapters.ch1_linear_algebra.src.determinant_elimination"
)
NUMERIC_POLICY = {
    "over": "raise", "invalid": "raise", "divide": "raise", "under": "warn",
}


def _snapshot(value: object) -> tuple:
    if isinstance(value, np.ndarray):
        return (value.shape, value.dtype, value.strides,
                value.flags.writeable, value.tobytes())
    return (deepcopy(value),)


def _working_dtype(A: np.ndarray) -> np.dtype:
    base = np.complex128 if A.dtype.kind == "c" else np.float64
    return np.result_type(A.dtype, base)


def _call_preserving(A: object) -> int | np.generic:
    before = _snapshot(A)
    try:
        result = determinant_elimination(A)
        if A.dtype.kind in "iu":
            assert type(result) is int
        else:
            expected_dtype = _working_dtype(A)
            assert type(result) is expected_dtype.type
            assert result.dtype == expected_dtype
            assert not isinstance(result, np.ndarray)
        return result
    finally:
        assert _snapshot(A) == before


def _exact_leibniz(A: np.ndarray) -> tuple:
    """Independent exact rational determinant of the stored input values."""
    size = A.shape[0]
    total_real = total_imag = scale = Fraction(0)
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
        total_real += sign * real_product
        total_imag += sign * imag_product
        scale += abs(real_product) + abs(imag_product)
    return total_real, total_imag, scale


@pytest.mark.parametrize(
    ("A", "expected"),
    [
        pytest.param(np.array([[-3]]), -3, id="DET-01"),
        pytest.param(np.array([[2, 3], [5, 7]]), -1, id="DET-02"),
        pytest.param(np.array([[2, 1, 3], [4, 1, 2], [1, 5, 1]]),
                     37, id="DET-03"),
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
                     -24, id="DET-09"),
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
    result = _call_preserving(A)
    if A.dtype.kind in "iu":
        assert result == expected
    else:
        np.testing.assert_allclose(result, expected, rtol=1e-14, atol=0)


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        pytest.param([[1, 2], [3, 4]], -2, id="PROP-04-A"),
        pytest.param([[2, 0], [1, -1]], -2, id="PROP-04-B"),
        pytest.param([[4, -2], [10, -4]], 4, id="PROP-04-AB"),
        pytest.param([[1, 2], [3, 4]], -2, id="PROP-05-A"),
        pytest.param([[1, 3], [2, 4]], -2, id="PROP-05-T"),
        pytest.param([[3, 4], [1, 2]], 2, id="PROP-05-S"),
        pytest.param([[-3, -6], [3, 4]], 6, id="PROP-05-D"),
        pytest.param([[1, 2], [5, 8]], -2, id="PROP-05-E"),
        pytest.param([[2, 1, 3], [4, 1, 2], [1, 5, 1]], 37,
                     id="PRES-03-G-elimination-only"),
        pytest.param([[0, 2], [3, 4]], -6,
                     id="PRES-03-P-elimination-only"),
    ],
)
def test_property_and_preservation_oracle_values(
    data: list, expected: int,
) -> None:
    assert _call_preserving(np.array(data, dtype="i8")) == expected


@pytest.mark.parametrize("dtype", ["f2", "f4", "f8", "c8", "c16"])
def test_det14_stored_delta_is_separate_from_exact_decimal(
    dtype: str,
) -> None:
    A = np.array([[1, 1], [1, 1 + 1e-12]], dtype=dtype)
    stored_delta = Fraction(float(A[1, 1].real)) - 1
    if dtype in ("f8", "c16"):
        assert stored_delta != 0
        assert stored_delta != Fraction(1, 10**12)
    else:
        assert stored_delta == 0
    result = _call_preserving(A)
    assert Fraction(float(result.real)) == stored_delta
    assert result.imag == 0


@pytest.mark.parametrize(
    "dtype", ["i1", "i2", "i4", "i8", "u1", "u2", "u4", "u8",
              "f2", "f4", "f8", "c8", "c16", ">f4", ">c16"],
)
@pytest.mark.parametrize("case", ["one", "nonzero", "zero"])
def test_result_types_all_branches(dtype: str, case: str) -> None:
    if case == "one":
        A = np.array([[3]], dtype=dtype)
        expected = 3
    elif case == "zero":
        A = np.array([[1, 2], [2, 4]], dtype=dtype)
        expected = 0
    else:
        A = np.array([[2, 3], [5, 7]], dtype=dtype)
        expected = -1
    result = _call_preserving(A)
    if A.dtype.kind in "iu" or expected == 0:
        assert result == expected
    else:
        # A few divisions/updates in the promoted (at least double) dtype.
        eps = np.finfo(_working_dtype(A)).eps
        np.testing.assert_allclose(result, expected, rtol=32 * eps, atol=0)


@pytest.mark.parametrize(
    ("A", "expected"),
    [
        pytest.param(np.array([[2**62, 0], [0, 2**62]], dtype="i8"),
                     2**124, id="beyond-int64"),
        pytest.param(np.array([[2**64 - 1, 0], [0, 2**64 - 1]], dtype="u8"),
                     (2**64 - 1)**2, id="beyond-uint64"),
        pytest.param(np.array([[0, -(2**63)], [-(2**63), 0]], dtype="i8"),
                     -(2**126), id="int64-minimum-magnitude"),
        pytest.param(np.array([[2**63, 0], [2**63 + 1, 1]], dtype="u8"),
                     2**63, id="exact-large-integer-pivot-order"),
        pytest.param(np.full((3, 3), 2**62, dtype="i8"), 0,
                     id="large-singular-exact-zero"),
        pytest.param(np.array([[0, 120, 120], [120, 120, 120],
                               [120, 120, 0]], dtype="i1"), 1728000,
                     id="small-input-dtype-large-result"),
    ],
)
def test_large_integer_exact_arithmetic(
    A: np.ndarray, expected: int,
) -> None:
    with np.errstate(all="raise"):
        assert _call_preserving(A) == expected


def _observe_elimination(A: np.ndarray) -> tuple:
    exact = A.dtype.kind in "iu"
    helper = (elimination_module._integer_elimination if exact else
              elimination_module._numeric_elimination)
    expected_type = Fraction if exact else _working_dtype(A).type
    fields = {"pivot", "factor", "product", "updated", "determinant"}
    seen = set()
    state = {"counts": set(), "factors": set()}

    def trace(frame: FrameType, event: str, arg: object) -> Callable | None:
        if frame.f_code is not helper.__code__:
            return None
        if "swaps" in frame.f_locals:
            state["counts"].add(frame.f_locals["swaps"])
        # Explicit set conversion also works with alternate locals mappings.
        for name in fields & set(frame.f_locals):
            assert type(frame.f_locals[name]) is expected_type
            seen.add(name)
        if "factor" in frame.f_locals and exact:
            state["factors"].add(frame.f_locals["factor"])
        if event == "return":
            state["work"] = deepcopy(frame.f_locals["work"])
            state["swaps"] = frame.f_locals["swaps"]
            assert type(arg) is (int if exact else expected_type)
        return trace

    previous_trace = sys.gettrace()
    sys.settrace(trace)
    try:
        result = _call_preserving(A)
    finally:
        sys.settrace(previous_trace)
    assert seen == fields
    return result, state


@pytest.mark.parametrize("dtype", ["i8", "f4", "c8"])
@pytest.mark.parametrize(
    ("data", "expected", "swaps", "upper"),
    [
        pytest.param([[0, 2], [3, 4]], -6, 1, [[3, 4], [0, 2]],
                     id="DET-10-one-swap-zero-factor-still-updated"),
        pytest.param([[0, 1, 0], [0, 0, 1], [1, 0, 0]], 1, 2,
                     [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
                     id="DET-11-two-swaps"),
        pytest.param([[2, 1, 3], [4, 1, 2], [1, 5, 1]], 37, 2,
                     [[4, 1, 2], [0, Fraction(19, 4), Fraction(1, 2)],
                      [0, 0, Fraction(37, 19)]],
                     id="DET-03-partial-pivoting-no-normalization"),
    ],
)
def test_elimination_process_swap_count_and_intermediate_types(
    dtype: str, data: list, expected: int, swaps: int, upper: list,
) -> None:
    A = np.array(data, dtype=dtype)
    result, state = _observe_elimination(A)
    assert state["swaps"] == swaps
    assert state["counts"] == set(range(swaps + 1))
    if A.dtype.kind in "iu":
        assert result == expected
        assert state["work"] == upper
    else:
        tolerance = 32 * A.shape[0] * np.finfo(_working_dtype(A)).eps
        np.testing.assert_allclose(result, expected, rtol=tolerance, atol=0)
        np.testing.assert_allclose(
            state["work"], np.array(upper, dtype=_working_dtype(A)),
            rtol=tolerance, atol=0,
        )


def test_fractional_factors_and_exact_integer_magnitude_selection() -> None:
    result, state = _observe_elimination(np.array([[2, 3], [5, 7]]))
    assert result == -1
    assert Fraction(2, 5) in state["factors"]
    large = np.array([[2**63, 0], [2**63 + 1, 1]], dtype="u8")
    result, state = _observe_elimination(large)
    assert result == 2**63
    assert state["swaps"] == 1
    assert state["work"][0][0] == Fraction(2**63 + 1)
    assert Fraction(2**63, 2**63 + 1) in state["factors"]


@pytest.mark.parametrize("dtype", ["i8", "f8"])
def test_tied_integer_and_real_pivots_keep_first_row(dtype: str) -> None:
    result, state = _observe_elimination(
        np.array([[2, 1], [-2, 3]], dtype=dtype)
    )
    assert result == 8
    assert state["swaps"] == 0


@pytest.mark.parametrize(
    ("data", "expected_row"),
    [
        pytest.param([[3 + 4j, 0], [4 + 3j, 0]], 0,
                     id="equal-complex-magnitudes"),
        pytest.param([[complex(1.6e308, 1.6e308), 0],
                      [complex(1.7e308, 1.7e308), 0]], 1,
                     id="unscaled-norm-would-overflow"),
        pytest.param([[0, 0], [complex(0, 5e-324), 0]], 1,
                     id="subnormal-imaginary-pivot-is-nonzero"),
        pytest.param([[0, 0], [0, 0]], None, id="raw-zero-column"),
    ],
)
def test_complex_pivot_normalization_and_exact_zero(
    data: list, expected_row: int | None,
) -> None:
    work = np.array(data, dtype="c16")
    before = _snapshot(work)
    with np.errstate(**NUMERIC_POLICY):
        assert elimination_module._numeric_pivot(work, 0) == expected_row
    assert _snapshot(work) == before


@pytest.mark.parametrize(
    "value", [complex(1.7e308, 1.7e308), complex(5e-324, 5e-324)],
)
def test_finite_complex_order_one_avoids_unscaled_norm(
    value: complex,
) -> None:
    A = np.array([[value]], dtype="c16")
    assert _call_preserving(A) == value


@pytest.mark.parametrize("dtype", ["i8", "f4", "c8"])
@pytest.mark.parametrize("size", [1, 2, 3, 4, 5, 9])
def test_permutation_parity_many_swaps_and_no_f12_size_limit(
    dtype: str, size: int,
) -> None:
    A = np.zeros((size, size), dtype=dtype)
    for row in range(size):
        A[row, (row + 1) % size] = 1
    assert _call_preserving(A) == (-1)**(size - 1)


@pytest.mark.parametrize("dtype", ["i8", "f8", "c16"])
def test_triangular_diagonal_identity_and_zero(dtype: str) -> None:
    cases = [
        (np.eye(4, dtype=dtype), 1),
        (np.zeros((4, 4), dtype=dtype), 0),
        (np.array([[-2, 3, 4], [0, 3, 5], [0, 0, 4]], dtype=dtype), -24),
        (np.array([[-2, 0, 0], [3, 3, 0], [4, 5, 4]], dtype=dtype), -24),
        (np.array([[0, 0], [0, 3]], dtype=dtype), 0),
    ]
    for A, expected in cases:
        result = _call_preserving(A)
        if A.dtype.kind in "iu" or expected == 0:
            assert result == expected
        else:
            tolerance = 32 * A.shape[0] * np.finfo(_working_dtype(A)).eps
            np.testing.assert_allclose(result, expected,
                                       rtol=tolerance, atol=0)


@pytest.mark.parametrize("dtype", ["f2", "f4", "f8", "c8", "c16"])
def test_independent_exact_leibniz_reference(dtype: str) -> None:
    A = np.array([[0.1, -0.2, 0.7], [1.25, 2.5, -0.3],
                  [0.6, 0.4, 1.2]], dtype=dtype)
    if A.dtype.kind == "c":
        A[0, 1] = -0.2 + 0.3j
        A[2, 0] = 0.6 - 0.4j
    reference_real, reference_imag, scale = _exact_leibniz(A)
    result = _call_preserving(A)
    error = (abs(Fraction(float(result.real)) - reference_real)
             + abs(Fraction(float(result.imag)) - reference_imag))
    # Conservative bound for these small, well-scaled finite examples:
    # working epsilon, O(n^2) error-depth allowance, and absolute product
    # scale account for cancellation. It is not a singularity threshold.
    bound = 64 * A.shape[0]**2 * np.finfo(_working_dtype(A)).eps * float(scale)
    assert float(error) <= bound


def test_dense_integer_and_row_swap_with_independent_reference() -> None:
    A = np.array([[3, 2, 0, 1], [4, 0, 1, 2],
                  [3, 0, 2, 1], [9, 2, 3, 1]], dtype="i8")
    real, imag, _ = _exact_leibniz(A)
    assert real == 24 and imag == 0
    assert _call_preserving(A) == 24
    assert _call_preserving(A[[1, 0, 2, 3]].copy()) == -24


@pytest.mark.parametrize("dtype", ["f8", "c16"])
def test_laplace_and_numpy_are_only_supplemental(dtype: str) -> None:
    A = np.array([[2, 1, 3], [4, 1, 2], [1, 5, 1]], dtype=dtype)
    expected = 37
    if A.dtype.kind == "c":
        A[0, 0] = 2 + 1j
        expected = 37 - 9j  # First cofactor is -9, independently by hand.
    result = _call_preserving(A)
    tolerance = 64 * A.shape[0]**2 * np.finfo(_working_dtype(A)).eps
    np.testing.assert_allclose(result, expected, rtol=tolerance, atol=0)
    before = _snapshot(A)
    try:
        laplace = determinant_laplace(A)
        np.testing.assert_allclose(laplace, expected, rtol=tolerance, atol=0)
        assert _snapshot(A) == before
        numpy_result = np.linalg.det(A)
        np.testing.assert_allclose(numpy_result, expected,
                                   rtol=tolerance, atol=0)
        np.testing.assert_allclose(result, laplace, rtol=tolerance, atol=0)
    finally:
        assert _snapshot(A) == before


@pytest.mark.parametrize("outer_policy", ["raise", "ignore"])
@pytest.mark.parametrize("case", ["nonzero", "zero"])
def test_error_state_restored_after_normal_return(
    outer_policy: str, case: str,
) -> None:
    A = (np.eye(3, dtype="f4") if case == "nonzero"
         else np.zeros((3, 3), dtype="c8"))
    before = np.geterr().copy()
    with np.errstate(all=outer_policy):
        assert _call_preserving(A) == (1 if case == "nonzero" else 0)
        assert np.geterr() == dict.fromkeys(before, outer_policy)
    assert np.geterr() == before


@pytest.mark.parametrize("dtype", ["f8", "c16"])
@pytest.mark.parametrize("case", ["update", "diagonal-product"])
def test_real_arithmetic_overflow_is_not_singularity(
    dtype: str, case: str,
) -> None:
    data = ([[1, 1e308], [1, -1e308]] if case == "update"
            else [[1e308, 0], [0, 1e308]])
    A = np.array(data, dtype=dtype)
    before = np.geterr().copy()
    with np.errstate(all="ignore"):
        with pytest.raises(FloatingPointError, match="overflow"):
            _call_preserving(A)
        assert np.geterr() == dict.fromkeys(before, "ignore")
    assert np.geterr() == before


def test_diagonal_product_order_can_overflow_before_finite_exact_result(
) -> None:
    A = np.array([[1e200, 0, 0], [0, 1e200, 0], [0, 0, 1e-300]])
    exact = Fraction(float(A[0, 0]))**2 * Fraction(float(A[2, 2]))
    assert np.isfinite(float(exact)) and exact != 0
    with pytest.raises(FloatingPointError, match="overflow"):
        _call_preserving(A)


@pytest.mark.parametrize("case", ["pivot", "determinant"])
def test_underflow_can_create_numeric_zero_without_exact_singularity(
    case: str,
) -> None:
    tiny = np.finfo("f8").smallest_subnormal
    A = (np.array([[1, tiny], [0.5, 0]]) if case == "pivot"
         else np.array([[tiny, 0], [0, 0.5]]))
    reference, imag, _ = _exact_leibniz(A)
    assert reference != 0 and imag == 0
    before = np.geterr().copy()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", RuntimeWarning)
        with np.errstate(all="raise"):
            assert _call_preserving(A) == 0
            assert np.geterr() == dict.fromkeys(before, "raise")
    assert np.geterr() == before
    assert all(issubclass(item.category, RuntimeWarning) for item in caught)
    print(f"{case}: numeric zero from underflow; {len(caught)} warnings")


def test_tiny_nonzero_real_pivot_is_used() -> None:
    tiny = np.finfo("f8").smallest_subnormal
    A = np.array([[tiny, 0], [0, 1]])
    assert A[0, 0] != 0
    assert _call_preserving(A) == tiny


@pytest.mark.parametrize("operation", ["overflow", "invalid", "divide",
                                       "runtime"])
def test_numeric_policy_and_exception_restoration_with_injected_operation(
    operation: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    def injected(work: np.ndarray) -> np.generic:
        assert np.geterr() == NUMERIC_POLICY
        scalar = work.dtype.type
        if operation == "overflow":
            return scalar(1e308) * scalar(1e308)
        if operation == "invalid":
            return scalar(0) / scalar(0)
        if operation == "divide":
            return scalar(1) / scalar(0)
        raise RuntimeError("injected exception, not a program defect")

    monkeypatch.setattr(elimination_module, "_numeric_elimination", injected)
    before = np.geterr().copy()
    with np.errstate(all="ignore"):
        error = RuntimeError if operation == "runtime" else FloatingPointError
        with pytest.raises(error):
            _call_preserving(np.eye(2, dtype="f8"))
        assert np.geterr() == dict.fromkeys(before, "ignore")
    assert np.geterr() == before


@pytest.mark.parametrize("bad", [np.nan, np.inf, complex(0, np.inf)])
def test_nonfinite_working_value_is_not_a_zero_pivot(
    bad: complex, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = elimination_module._numeric_pivot

    def inject(work: np.ndarray, column: int) -> int | None:
        work[0, column] = bad
        return original(work, column)

    monkeypatch.setattr(elimination_module, "_numeric_pivot", inject)
    with pytest.raises(FloatingPointError, match="nonfinite"):
        _call_preserving(np.eye(2, dtype="c16"))


@pytest.mark.parametrize(
    ("dtype", "bad"),
    [("f4", np.nan), ("f8", np.inf), ("f8", -np.inf),
     ("c8", complex(np.nan, 0)), ("c16", complex(0, np.nan)),
     ("c16", complex(np.inf, 0)), ("c8", complex(0, -np.inf))],
)
@pytest.mark.parametrize("position", [(0, 1), (1, 1), (2, 0), (2, 2),
                                      None])
def test_nonfinite_input_rejected_before_elimination(
    dtype: str, bad: complex, position: tuple | None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(*args: object) -> None:
        pytest.fail("Input validation must complete before elimination.")

    monkeypatch.setattr(elimination_module, "_numeric_elimination", fail)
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


@pytest.mark.parametrize("layout", ["fortran", "strided", "negative"])
@pytest.mark.parametrize("read_only", [False, True])
@pytest.mark.parametrize("outcome", ["nonzero", "zero", "input-error",
                                     "arithmetic-error"])
def test_views_layouts_and_backing_preservation(
    layout: str, read_only: bool, outcome: str,
) -> None:
    data = np.array([[2, 1, 3], [4, 1, 2], [1, 5, 1]], dtype="f8")
    if outcome == "zero":
        data[2] = data[0]
    elif outcome == "input-error":
        data[2, 2] = np.nan
    elif outcome == "arithmetic-error":
        data = np.array([[1e308, 0, 0], [0, 1e308, 0], [0, 0, 1]])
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
    if outcome.endswith("error"):
        error = ValueError if outcome == "input-error" else FloatingPointError
        with pytest.raises(error):
            _call_preserving(A)
    else:
        expected = 37 if outcome == "nonzero" else 0
        np.testing.assert_allclose(_call_preserving(A), expected,
                                   rtol=1e-14, atol=0)
    assert _snapshot(base) == before_base
