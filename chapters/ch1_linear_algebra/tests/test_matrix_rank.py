"""Independent F14 ranks, echelon evidence and distinct numerical meanings."""

import importlib
import sys
import warnings
from copy import deepcopy
from fractions import Fraction
from itertools import combinations, permutations
from types import FrameType
from typing import Callable

import numpy as np
import pytest

from chapters.ch1_linear_algebra.src.matrix_rank import matrix_rank_raw as matrix_rank


rank_module = importlib.import_module(
    "chapters.ch1_linear_algebra.src.matrix_rank"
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


def _call_preserving(A: object) -> int:
    before = _snapshot(A)
    try:
        result = matrix_rank(A)
        assert type(result) is int
        assert 0 <= result <= min(A.shape)
        return result
    finally:
        assert _snapshot(A) == before


def _minor_exact(A: np.ndarray, rows: tuple, columns: tuple) -> tuple:
    """Use Leibniz and rational component pairs, never row reduction."""
    size = len(rows)
    real_total = imag_total = Fraction(0)
    for order in permutations(range(size)):
        inversions = sum(order[i] > order[j]
                         for i in range(size) for j in range(i + 1, size))
        real_product, imag_product = Fraction(1), Fraction(0)
        for index, offset in enumerate(order):
            value = A[rows[index], columns[offset]]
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
    return real_total, imag_total


def _algebraic_rank_by_minors(A: np.ndarray) -> int:
    """Exact independent reference for the small matrices selected here."""
    rows, columns = A.shape
    for size in range(min(rows, columns), 0, -1):
        for row_set in combinations(range(rows), size):
            for column_set in combinations(range(columns), size):
                real, imag = _minor_exact(A, row_set, column_set)
                if real != 0 or imag != 0:
                    return size
    return 0


@pytest.mark.parametrize(
    ("A", "expected"),
    [
        pytest.param(np.zeros((2, 3), dtype="i8"), 0, id="RNK-01"),
        pytest.param(np.eye(3, dtype="i8"), 3, id="RNK-02"),
        pytest.param(np.array([[1, 2, 3, 4], [2, 4, 7, 9],
                               [3, 6, 10, 13]]), 2, id="RNK-03"),
        pytest.param(np.array([[1, 2], [3, 4], [5, 7]]), 2, id="RNK-04"),
        pytest.param(np.array([[0, 0, 0, 0], [0, 2, 0, 4],
                               [0, 0, 0, 0], [0, 1, 0, 2]]),
                     1, id="RNK-05"),
        pytest.param(np.array([[0, 1, 2], [2, 3, 4], [4, 6, 8]]),
                     2, id="RNK-06"),
        pytest.param(np.array([[0.5, 1, 1.5], [1, 2, 3], [1.5, 1, 2.5]]),
                     2, id="RNK-07"),
        pytest.param(np.array([[1, 1j], [1j, -1]]), 1, id="RNK-09"),
    ],
)
def test_official_rank_values(A: np.ndarray, expected: int) -> None:
    assert _call_preserving(A) == expected


@pytest.mark.parametrize(
    "data",
    [
        pytest.param([[1, 2, 3, 4], [2, 4, 7, 9], [3, 6, 10, 13]],
                     id="PROP-06-W"),
        pytest.param([[1, 2, 3], [2, 4, 6], [3, 7, 10], [4, 9, 13]],
                     id="PROP-06-WT"),
        pytest.param([[3, 6, 10, 13], [4, 8, 14, 18], [1, 2, 3, 4]],
                     id="PROP-06-V"),
        pytest.param([[1, 2, 3, 4], [2, 4, 7, 9], [3, 6, 10, 13]],
                     id="PRES-04-W"),
    ],
)
def test_property_and_preservation_oracle_values(data: list) -> None:
    assert _call_preserving(np.array(data, dtype="i8")) == 2


@pytest.mark.parametrize("dtype", ["f2", "f4", "f8", "c8", "c16"])
def test_rnk08_exact_decimal_and_stored_machine_values(dtype: str) -> None:
    assert Fraction(1, 10**12) != 0  # Original rational matrix has rank 2.
    A = np.array([[1, 1], [1, 1 + 1e-12]], dtype=dtype)
    stored_delta = Fraction(float(A[1, 1].real)) - 1
    if dtype in ("f8", "c16"):
        assert stored_delta != 0
        expected = 2
    else:
        assert stored_delta == 0
        expected = 1
    assert _algebraic_rank_by_minors(A) == expected
    assert _call_preserving(A) == expected


@pytest.mark.parametrize(
    ("A", "expected"),
    [
        pytest.param(np.array([[0]]), 0, id="edge-1x1-zero"),
        pytest.param(np.array([[3]]), 1, id="edge-1x1-nonzero"),
        pytest.param(np.array([[2j]]), 1, id="edge-1x1-imaginary"),
        pytest.param(np.array([[0, 0, 2, 0]]), 1, id="edge-single-row"),
        pytest.param(np.zeros((1, 5)), 0, id="edge-zero-row"),
        pytest.param(np.array([[0], [0], [3], [0]]), 1,
                     id="edge-single-column-swap"),
        pytest.param(np.zeros((5, 1)), 0, id="edge-zero-column"),
        pytest.param(np.array([[0, 0, 1, 2, 0], [0, 0, 0, 0, 3]]), 2,
                     id="wide-skipped-columns-before-and-between-pivots"),
        pytest.param(np.array([[1, 0], [0, 1], [1, 1], [2, 3]]), 2,
                     id="tall-full-column-rank"),
        pytest.param(np.array([[1, 2, 3], [2, 4, 6], [3, 6, 9],
                               [0, 0, 0]]), 1,
                     id="multiple-dependent-rows-and-columns"),
        pytest.param(np.array([[1, 1j, 2], [1j, -1, 2j],
                               [2, 2j, 4]]), 1,
                     id="complex-dependent-rectangular"),
    ],
)
def test_fixed_edges_and_rectangular_cases(
    A: np.ndarray, expected: int,
) -> None:
    assert _call_preserving(A) == expected


@pytest.mark.parametrize(
    "dtype", ["i1", "i2", "i4", "i8", "u1", "u2", "u4", "u8",
              "f2", "f4", "f8", "c8", "c16", ">f4", ">c16"],
)
@pytest.mark.parametrize("case", ["one", "zero", "wide", "tall"])
def test_dtypes_python_int_result_and_shape_domain(
    dtype: str, case: str,
) -> None:
    if case == "one":
        A, expected = np.array([[3]], dtype=dtype), 1
    elif case == "zero":
        A, expected = np.zeros((2, 4), dtype=dtype), 0
    elif case == "wide":
        A = np.array([[0, 1, 0], [0, 0, 2]], dtype=dtype)
        expected = 2
    else:
        A = np.array([[0, 1], [2, 0], [0, 0]], dtype=dtype)
        expected = 2
    assert _call_preserving(A) == expected


@pytest.mark.parametrize("dtype", ["i8", "f8", "c16"])
@pytest.mark.parametrize("shape", [(9, 12), (12, 9)])
def test_shapes_beyond_f12_order_limit(dtype: str, shape: tuple) -> None:
    A = np.eye(*shape, dtype=dtype)
    assert _call_preserving(A) == 9


@pytest.mark.parametrize(
    ("dtype", "large"), [("i8", 2**62), ("u8", 2**63)],
)
def test_large_integer_rank_is_not_lost_by_float_conversion(
    dtype: str, large: int,
) -> None:
    A = np.array([[large, large + 1, 0],
                  [large + 1, large + 2, 0]], dtype=dtype)
    # The leading minor is exactly -1; two rows also give rank <= 2.
    assert large * (large + 2) - (large + 1)**2 == -1
    assert _algebraic_rank_by_minors(A) == 2
    assert _call_preserving(A) == 2
    rounded = A.astype("f8")
    assert rounded[0, 0] == rounded[0, 1] == rounded[1, 1]
    assert _algebraic_rank_by_minors(rounded) == 1
    assert _call_preserving(rounded) == 1


def test_signed_integer_minimum_and_uint64_maximum() -> None:
    A = np.array([[-(2**63), 0], [0, -(2**63)]], dtype="i8")
    assert _call_preserving(A) == 2
    B = np.array([[2**64 - 1, 2**64 - 1]], dtype="u8")
    assert _call_preserving(B) == 1


def _assert_echelon(work: object) -> list:
    """Check leading positions and zero rows independently of reduction."""
    leading = []
    zero_seen = False
    for row in work:
        positions = [index for index, value in enumerate(row) if value != 0]
        if not positions:
            zero_seen = True
        else:
            assert not zero_seen
            assert not leading or positions[0] > leading[-1]
            leading.append(positions[0])
    for row, column in enumerate(leading):
        for lower in range(row + 1, len(work)):
            assert work[lower][column] == 0
    return leading


def _observe_reduction(A: np.ndarray) -> tuple:
    exact = A.dtype.kind in "iu"
    helper = (rank_module._reduce_exact if exact
              else rank_module._reduce_numeric)
    scalar_type = Fraction if exact else _working_dtype(A).type
    fields = {"pivot", "factor", "product", "updated"}
    state = {"columns": {}, "seen": set(), "factors": set(), "count_calls": 0}

    def trace(frame: FrameType, event: str, arg: object) -> Callable | None:
        if frame.f_code is helper.__code__:
            if event == "call":
                work = frame.f_locals["work"]
                state["work_id"] = id(work)
                if not exact:
                    assert not np.shares_memory(work, A)
            for name in fields & set(frame.f_locals):
                assert type(frame.f_locals[name]) is scalar_type
                state["seen"].add(name)
            if "column" in frame.f_locals:
                column = frame.f_locals["column"]
                if column not in state["columns"]:
                    state["columns"][column] = frame.f_locals["pivot_row"]
            if exact and "factor" in frame.f_locals:
                state["factors"].add(frame.f_locals["factor"])
            if event == "return":
                assert type(arg) is int
                state["pivots"] = arg
                state["work"] = deepcopy(frame.f_locals["work"])
            return trace
        if frame.f_code is rank_module._count_nonzero_rows.__code__:
            if event == "call":
                state["count_calls"] += 1
                assert "work" in state  # Reduction completed first.
                assert id(frame.f_locals["work"]) == state["work_id"]
            if event == "return":
                state["rows_count"] = arg
                assert type(arg) is int
            return trace
        return None

    previous_trace = sys.gettrace()
    sys.settrace(trace)
    try:
        result = _call_preserving(A)
    finally:
        sys.settrace(previous_trace)
    assert state["count_calls"] == 1
    assert state["pivots"] == state["rows_count"] == result
    assert len(_assert_echelon(state["work"])) == result
    return result, state


@pytest.mark.parametrize(
    ("data", "expected", "columns", "row_history", "echelon"),
    [
        pytest.param(
            [[1, 2, 3, 4], [2, 4, 7, 9], [3, 6, 10, 13]], 2, [0, 2],
            {0: 0, 1: 1, 2: 1, 3: 2},
            [[3, 6, 10, 13], [0, 0, Fraction(1, 3), Fraction(1, 3)],
             [0, 0, 0, 0]], id="RNK-03-skip-column-one-keep-pivot-row",
        ),
        pytest.param(
            [[0, 0, 0, 0], [0, 2, 0, 4], [0, 0, 0, 0], [0, 1, 0, 2]],
            1, [1], {0: 0, 1: 0, 2: 1, 3: 1},
            [[0, 2, 0, 4], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]],
            id="RNK-05-zero-columns-before-and-after-pivot",
        ),
        pytest.param(
            [[0, 1, 2], [2, 3, 4], [4, 6, 8]], 2, [0, 1],
            {0: 0, 1: 1, 2: 2},
            [[4, 6, 8], [0, 1, 2], [0, 0, 0]], id="RNK-06-row-swaps",
        ),
    ],
)
def test_exact_echelon_process_skipped_columns_and_final_row_scan(
    data: list, expected: int, columns: list, row_history: dict,
    echelon: list,
) -> None:
    result, state = _observe_reduction(np.array(data, dtype="i8"))
    assert result == expected
    assert state["columns"] == row_history
    assert state["work"] == echelon
    assert _assert_echelon(state["work"]) == columns
    assert state["seen"] == {"pivot", "factor", "product", "updated"}


@pytest.mark.parametrize("dtype", ["f2", "f4", "f8", "c8", "c16"])
@pytest.mark.parametrize(
    ("data", "expected", "leading"),
    [
        ([[0, 2, 1, 0], [0, 1, 1, 0], [0, 0, 0, 0]], 2, [1, 2]),
        ([[0, 1, 2], [2, 3, 4], [4, 6, 8]], 2, [0, 1]),
        ([[0, 2, 3], [0, 0, 0]], 1, [1]),
    ],
)
def test_numeric_echelon_dtype_and_zero_factor_are_observed(
    dtype: str, data: list, expected: int, leading: list,
) -> None:
    A = np.array(data, dtype=dtype)
    result, state = _observe_reduction(A)
    assert result == expected
    assert state["work"].dtype == _working_dtype(A)
    assert _assert_echelon(state["work"]) == leading
    assert state["seen"] == {"pivot", "factor", "product", "updated"}


def test_exact_fraction_factors_and_magnitude_order() -> None:
    A = np.array([[1, 2, 3, 4], [2, 4, 7, 9], [3, 6, 10, 13]])
    result, state = _observe_reduction(A)
    assert result == 2
    assert Fraction(2, 3) in state["factors"]
    assert Fraction(1, 3) in state["factors"]
    large = np.array([[2**63, 0], [2**63 + 1, 1]], dtype="u8")
    result, state = _observe_reduction(large)
    assert result == 2
    assert state["work"][0][0] == Fraction(2**63 + 1)
    assert Fraction(2**63, 2**63 + 1) in state["factors"]


@pytest.mark.parametrize("dtype", ["i8", "f8"])
def test_tied_real_pivots_keep_first_row_without_normalizing(
    dtype: str,
) -> None:
    A = np.array([[2, 1], [-2, 3]], dtype=dtype)
    result, state = _observe_reduction(A)
    assert result == 2
    assert state["work"][0][0] == 2
    assert state["work"][0][1] == 1


@pytest.mark.parametrize(
    ("first", "second", "expected"),
    [
        (3 + 4j, 4 + 3j, 1),
        (complex(1.7e308, 1.7e308), complex(1.6e308, 1.6e308), 1),
        (0, complex(0, 5e-324), 2),
        (0, 0, None),
    ],
)
def test_complex_pivot_uses_start_row_and_normalized_magnitude(
    first: complex, second: complex, expected: int | None,
) -> None:
    work = np.array([[0, 0, 99 + 99j, 0], [0, 0, first, 0],
                     [0, 0, second, 0]], dtype="c16")
    before = _snapshot(work)
    with np.errstate(**NUMERIC_POLICY):
        assert rank_module._numeric_pivot(work, 1, 2) == expected
    assert _snapshot(work) == before


@pytest.mark.parametrize(
    "value", [complex(1.7e308, 1.7e308), complex(5e-324, 5e-324)],
)
def test_complex_order_one_does_not_overflow_its_pivot_norm(
    value: complex,
) -> None:
    assert _call_preserving(np.array([[value]], dtype="c16")) == 1


@pytest.mark.parametrize(
    ("A", "expected"),
    [
        (np.array([[3, 2, 0, 1], [4, 0, 1, 2],
                   [3, 0, 2, 1], [9, 2, 3, 1]]), 4),
        (np.array([[1, 2, 3, 4], [2, 4, 7, 9], [3, 6, 10, 13]]), 2),
        (np.array([[0.5, 1, 1.5], [1, 2, 3], [1.5, 1, 2.5]]), 2),
        (np.array([[1, 1j], [1j, -1]]), 1),
    ],
)
def test_independent_exact_minors_on_selected_well_behaved_cases(
    A: np.ndarray, expected: int,
) -> None:
    assert _algebraic_rank_by_minors(A) == expected
    assert _call_preserving(A) == expected


def test_rounding_can_create_a_false_pivot_without_algebraic_rank_change(
) -> None:
    A = np.array([[1, 1], [49, 49]], dtype="f8")
    assert _algebraic_rank_by_minors(A) == 1
    factor = np.float64(1) / np.float64(49)
    product = factor * np.float64(49)
    residual = np.float64(1) - product
    assert residual == np.float64(2**-53) and residual != 0
    result, state = _observe_reduction(A)
    assert result == 2  # Approved floating process, not exact algebraic rank.
    assert state["work"][1, 1] == residual
    assert int(np.linalg.matrix_rank(A)) == 1  # Supplemental SVD tolerance.
    assert _call_preserving(A.astype("i8")) == 1


def test_small_nonzero_pivot_differs_from_numpy_default_tolerance() -> None:
    A = np.array([[1, 0], [0, 1e-20]], dtype="f8")
    assert _algebraic_rank_by_minors(A) == 2
    assert _call_preserving(A) == 2
    assert int(np.linalg.matrix_rank(A)) == 1
    tiny = np.finfo("f8").smallest_subnormal
    assert _call_preserving(np.array([[1, 0], [0, tiny]])) == 2


@pytest.mark.parametrize("dtype", ["f8", "c16"])
def test_underflow_can_remove_a_pivot_of_the_exact_stored_matrix(
    dtype: str,
) -> None:
    tiny = np.finfo("f8").smallest_subnormal
    A = np.array([[1, tiny], [0.5, 0]], dtype=dtype)
    assert _algebraic_rank_by_minors(A) == 2
    before = np.geterr().copy()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", RuntimeWarning)
        with np.errstate(all="raise"):
            result, state = _observe_reduction(A)
            assert result == 1
            assert state["work"][1][1] == 0
            assert np.geterr() == dict.fromkeys(before, "raise")
    assert np.geterr() == before
    assert all(issubclass(item.category, RuntimeWarning) for item in caught)
    print(f"{dtype}: pivot lost by underflow; {len(caught)} warnings")


@pytest.mark.parametrize("outer", ["ignore", "raise"])
@pytest.mark.parametrize("case", ["full", "zero"])
def test_error_state_restored_after_success(outer: str, case: str) -> None:
    A = np.eye(2, dtype="f4") if case == "full" else np.zeros((2, 3))
    expected = 2 if case == "full" else 0
    before = np.geterr().copy()
    with np.errstate(all=outer):
        assert _call_preserving(A) == expected
        assert np.geterr() == dict.fromkeys(before, outer)
    assert np.geterr() == before


@pytest.mark.parametrize("dtype", ["f8", "c16"])
def test_overflow_is_an_error_not_a_rank_result(dtype: str) -> None:
    A = np.array([[1, 1e308], [1, -1e308]], dtype=dtype)
    before = np.geterr().copy()
    with np.errstate(all="ignore"):
        with pytest.raises(FloatingPointError, match="overflow"):
            _call_preserving(A)
        assert np.geterr() == dict.fromkeys(before, "ignore")
    assert np.geterr() == before


@pytest.mark.parametrize("operation", ["overflow", "invalid", "divide",
                                       "runtime"])
def test_numeric_policy_and_exception_restoration_with_injected_operation(
    operation: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    def injected(work: np.ndarray) -> int:
        assert np.geterr() == NUMERIC_POLICY
        scalar = work.dtype.type
        if operation == "overflow":
            value = scalar(1e308) * scalar(1e308)
        elif operation == "invalid":
            value = scalar(0) / scalar(0)
        elif operation == "divide":
            value = scalar(1) / scalar(0)
        else:
            raise RuntimeError("injected exception, not a program defect")
        assert value is not None
        return 0

    monkeypatch.setattr(rank_module, "_reduce_numeric", injected)
    before = np.geterr().copy()
    with np.errstate(all="ignore"):
        error = RuntimeError if operation == "runtime" else FloatingPointError
        with pytest.raises(error):
            _call_preserving(np.eye(2, dtype="f8"))
        assert np.geterr() == dict.fromkeys(before, "ignore")
    assert np.geterr() == before


@pytest.mark.parametrize("bad", [np.nan, np.inf, complex(0, np.inf)])
def test_final_count_rejects_nonfinite_even_after_a_leading_nonzero(
    bad: complex, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = rank_module._reduce_numeric

    def inject(work: np.ndarray) -> int:
        pivots = original(work)
        work[0, 1] = bad
        return pivots

    monkeypatch.setattr(rank_module, "_reduce_numeric", inject)
    with pytest.raises(FloatingPointError, match="nonfinite"):
        _call_preserving(np.eye(2, dtype="c16"))


def test_final_row_count_must_agree_with_pivot_counter(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(rank_module, "_reduce_numeric", lambda work: 0)
    before = np.geterr().copy()
    with np.errstate(all="ignore"):
        with pytest.raises(ArithmeticError, match="inconsistent"):
            _call_preserving(np.eye(2))
        assert np.geterr() == dict.fromkeys(before, "ignore")
    assert np.geterr() == before


@pytest.mark.parametrize(
    ("dtype", "bad"),
    [("f4", np.nan), ("f8", np.inf), ("f8", -np.inf),
     ("c8", complex(np.nan, 0)), ("c16", complex(0, np.nan)),
     ("c16", complex(np.inf, 0)), ("c8", complex(0, -np.inf))],
)
@pytest.mark.parametrize("position", [(0, 1), (1, 1), (2, 0), (2, 3),
                                      None])
def test_nonfinite_input_rejected_before_reduction(
    dtype: str, bad: complex, position: tuple | None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(*args: object) -> None:
        pytest.fail("Input validation must finish before row reduction.")

    monkeypatch.setattr(rank_module, "_reduce_numeric", fail)
    A = (np.array([[bad]], dtype=dtype) if position is None
         else np.zeros((3, 4), dtype=dtype))
    if position is not None:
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
@pytest.mark.parametrize("outcome", ["rank-two", "zero", "input-error",
                                     "arithmetic-error"])
def test_views_layouts_and_backing_preservation(
    layout: str, read_only: bool, outcome: str,
) -> None:
    # Binary-exact factors avoid confusing preservation with rounding rank.
    data = np.array([[0, 2, 1], [0, 1, 1], [0, 0, 0]], dtype="f8")
    if outcome == "zero":
        data[:] = 0
    elif outcome == "input-error":
        data[2, 2] = np.nan
    elif outcome == "arithmetic-error":
        data = np.array([[1, 1e308, 0], [1, -1e308, 0], [0, 0, 0]])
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
        assert _call_preserving(A) == (2 if outcome == "rank-two" else 0)
    assert _snapshot(base) == before_base
