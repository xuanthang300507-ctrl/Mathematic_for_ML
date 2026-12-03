"""F15 independent inverse oracles and two-stage augmented-row evidence."""

import ast
import importlib
import sys
import warnings
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
from types import FrameType
from typing import Callable

import numpy as np
import pytest

from chapters.ch1_linear_algebra.src.inverse_gauss_jordan import (
    inverse_gauss_jordan_raw as inverse_gauss_jordan,
)


inverse_module = importlib.import_module(
    "chapters.ch1_linear_algebra.src.inverse_gauss_jordan"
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


def _fraction_array(data: object) -> np.ndarray:
    values = np.array(data, dtype=object)
    result = np.empty(values.shape, dtype=object)
    for position in np.ndindex(values.shape):
        value = values[position]
        result[position] = (value if type(value) is Fraction
                            else Fraction(int(value)))
    return result


def _call_preserving(A: object) -> np.ndarray:
    before = _snapshot(A)
    try:
        result = inverse_gauss_jordan(A)
        assert type(result) is np.ndarray
        assert result.shape == A.shape
        assert result.flags.owndata and result.base is None
        assert not np.shares_memory(A, result)
        if A.dtype.kind in "iu":
            assert result.dtype == np.dtype(object)
            assert all(type(value) is Fraction for value in result.flat)
        else:
            assert result.dtype == _working_dtype(A)
            assert np.isfinite(result).all()
        return result
    finally:
        assert _snapshot(A) == before


def _verify_exact(A: np.ndarray, B: np.ndarray, reference: object) -> None:
    expected = _fraction_array(reference)
    np.testing.assert_array_equal(B, expected)
    exact_A = _fraction_array(A)
    identity = _fraction_array(np.eye(A.shape[0], dtype="i8"))
    # All operands are Fraction objects. No float conversion or native
    # fixed-width multiplication participates in either verification.
    left, right = exact_A @ B, B @ exact_A
    assert all(type(value) is Fraction for value in left.flat)
    assert all(type(value) is Fraction for value in right.flat)
    np.testing.assert_array_equal(left, identity)
    np.testing.assert_array_equal(right, identity)


def _numeric_metrics(
    A: np.ndarray, B: np.ndarray, reference: object,
) -> dict:
    dtype = _working_dtype(A)
    work_A = A.astype(dtype, copy=True)
    expected = np.array(reference, dtype=dtype)
    identity = np.eye(A.shape[0], dtype=dtype)
    norm_A = float(np.linalg.norm(work_A, ord=np.inf))
    norm_B = float(np.linalg.norm(B, ord=np.inf))
    norm_reference = float(np.linalg.norm(expected, ord=np.inf))
    denominator = norm_A * norm_B + 1
    kappa = norm_A * norm_reference
    assert np.isfinite(denominator) and np.isfinite(kappa)
    assert norm_reference > 0
    left_error = float(np.linalg.norm(work_A @ B - identity, ord=np.inf))
    right_error = float(np.linalg.norm(B @ work_A - identity, ord=np.inf))
    forward_error = float(np.linalg.norm(B - expected, ord=np.inf))
    epsilon = float(np.finfo(dtype).eps)
    base_bound = 32 * A.shape[0] * epsilon
    return {
        "rho_L": left_error / denominator,
        "rho_R": right_error / denominator,
        "left_error": left_error, "right_error": right_error,
        "relative_error": forward_error / norm_reference,
        "kappa": kappa, "base_bound": base_bound,
        "forward_bound": base_bound * max(1, kappa),
    }


def _verify_numeric(
    A: np.ndarray, B: np.ndarray, reference: object,
) -> dict:
    # Selected small, suitably scaled cases only; not a universal bound.
    metrics = _numeric_metrics(A, B, reference)
    assert metrics["forward_bound"] < 1  # Reject a vacuous accuracy test.
    assert metrics["rho_L"] <= metrics["base_bound"]
    assert metrics["rho_R"] <= metrics["base_bound"]
    assert metrics["relative_error"] <= metrics["forward_bound"]
    assert metrics["left_error"] <= metrics["forward_bound"]
    assert metrics["right_error"] <= metrics["forward_bound"]
    return metrics


@pytest.mark.parametrize(
    ("data", "reference"),
    [
        pytest.param([[2, 1], [1, 1]], [[1, -1], [-1, 2]], id="INV-01"),
        pytest.param([[1, 2, 1], [0, 1, 3], [2, 3, 4]],
                     [[-1, -1, 1], [Fraction(6, 5), Fraction(2, 5),
                       Fraction(-3, 5)],
                      [Fraction(-2, 5), Fraction(1, 5), Fraction(1, 5)]],
                     id="INV-02"),
        pytest.param([[1, 0, 0], [0, 1, 0], [0, 0, 1]],
                     [[1, 0, 0], [0, 1, 0], [0, 0, 1]], id="INV-03"),
        pytest.param([[0, 2], [3, 4]],
                     [[Fraction(-2, 3), Fraction(1, 3)],
                      [Fraction(1, 2), 0]], id="INV-05"),
        pytest.param([[-2]], [[Fraction(-1, 2)]], id="INV-08"),
        pytest.param([[1, 2, 1], [0, 1, 3], [2, 3, 4]],
                     [[-1, -1, 1], [Fraction(6, 5), Fraction(2, 5),
                       Fraction(-3, 5)],
                      [Fraction(-2, 5), Fraction(1, 5), Fraction(1, 5)]],
                     id="PRES-05-Gauss-Jordan-only"),
    ],
)
def test_exact_official_inverse_oracles(data: list, reference: list) -> None:
    A = np.array(data, dtype="i8")
    _verify_exact(A, _call_preserving(A), reference)


@pytest.mark.parametrize(
    ("A", "reference"),
    [
        pytest.param(np.array([[2, 0, 0], [0, -4, 0], [0, 0, 0.5]]),
                     [[0.5, 0, 0], [0, -0.25, 0], [0, 0, 2]],
                     id="INV-04"),
        pytest.param(np.array([[1j, 1], [2, 1 + 1j]]),
                     [[-0.2 - 0.4j, 0.3 + 0.1j],
                      [0.6 + 0.2j, 0.1 - 0.3j]], id="INV-10"),
    ],
)
def test_numeric_official_oracles(A: np.ndarray, reference: list) -> None:
    _verify_numeric(A, _call_preserving(A), reference)


@pytest.mark.parametrize("dtype", ["i8", "f8", "c16"])
@pytest.mark.parametrize(
    "data",
    [
        pytest.param([[1, 2], [2, 4]], id="INV-06"),
        pytest.param([[0]], id="INV-09"),
        pytest.param([[1, 2, 3], [2, 4, 6], [1, 1, 1]],
                     id="PRES-06-Gauss-Jordan-only"),
    ],
)
def test_singular_oracles_preserve_input(dtype: str, data: list) -> None:
    A = np.array(data, dtype=dtype)
    message = ("exact arithmetic" if A.dtype.kind in "iu"
               else "working precision")
    with pytest.raises(np.linalg.LinAlgError, match=message):
        _call_preserving(A)


@pytest.mark.parametrize("dtype", ["f2", "f4", "f8", "c8", "c16"])
def test_inv11_reference_uses_stored_delta_not_original_decimal(
    dtype: str,
) -> None:
    original_delta = Fraction(1, 10**12)
    original_A = np.array([[Fraction(1), Fraction(1)],
                           [Fraction(1), 1 + original_delta]], dtype=object)
    original_inverse = _fraction_array(
        [[10**12 + 1, -(10**12)], [-(10**12), 10**12]]
    )
    identity = _fraction_array([[1, 0], [0, 1]])
    np.testing.assert_array_equal(original_A @ original_inverse, identity)
    np.testing.assert_array_equal(original_inverse @ original_A, identity)

    A = np.array([[1, 1], [1, 1 + 1e-12]], dtype=dtype)
    stored = Fraction(float(A[1, 1].real))
    delta = stored - 1
    if dtype in ("f2", "f4", "c8"):
        assert delta == 0
        with pytest.raises(np.linalg.LinAlgError, match="working precision"):
            _call_preserving(A)
    else:
        assert delta != 0 and delta != original_delta
        machine_reference = [[stored / delta, -1 / delta],
                             [-1 / delta, 1 / delta]]
        B = _call_preserving(A)
        metrics = _verify_numeric(A, B, machine_reference)
        print(f"INV-11 {dtype}: kappa={metrics['kappa']:.6g}, "
              f"rho_L={metrics['rho_L']:.6g}, rho_R={metrics['rho_R']:.6g}, "
              f"relative_error={metrics['relative_error']:.6g}")


@pytest.mark.parametrize(
    "dtype", ["i1", "i2", "i4", "i8", "u1", "u2", "u4", "u8",
              "f2", "f4", "f8", "c8", "c16", ">f4", ">c16"],
)
@pytest.mark.parametrize("case", ["one", "two", "identity"])
def test_result_dtype_fraction_entries_and_new_storage(
    dtype: str, case: str,
) -> None:
    if case == "one":
        data, reference = [[2]], [[Fraction(1, 2)]]
    elif case == "two":
        data, reference = [[2, 1], [1, 1]], [[1, -1], [-1, 2]]
    else:
        data = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        reference = data
    A = np.array(data, dtype=dtype)
    B = _call_preserving(A)
    if A.dtype.kind in "iu":
        _verify_exact(A, B, reference)
    else:
        _verify_numeric(A, B, reference)


@pytest.mark.parametrize("dtype", ["i8", "u8"])
def test_large_integer_inverse_does_not_pass_through_float(dtype: str) -> None:
    large = 2**62 if dtype == "i8" else 2**63
    A = np.array([[large, large + 1], [large + 1, large + 2]], dtype=dtype)
    assert large * (large + 2) - (large + 1)**2 == -1
    reference = [[-(large + 2), large + 1], [large + 1, -large]]
    _verify_exact(A, _call_preserving(A), reference)
    rounded = A.astype("f8")
    assert rounded[0, 0] == rounded[1, 1]
    with pytest.raises(np.linalg.LinAlgError, match="working precision"):
        _call_preserving(rounded)


def test_exact_reciprocals_at_integer_type_extremes() -> None:
    A = np.array([[-(2**63)]], dtype="i8")
    _verify_exact(A, _call_preserving(A), [[Fraction(-1, 2**63)]])
    B = np.array([[2**64 - 1]], dtype="u8")
    _verify_exact(B, _call_preserving(B), [[Fraction(1, 2**64 - 1)]])


@pytest.mark.parametrize("dtype", ["i8", "f8", "c16"])
@pytest.mark.parametrize("case", ["diagonal", "upper", "lower", "order-nine"])
def test_diagonal_triangular_and_no_f12_size_cap(
    dtype: str, case: str,
) -> None:
    if case == "order-nine":
        data = np.eye(9, dtype="i8")
        reference = data
    elif case == "diagonal":
        data = [[-2, 0, 0], [0, 4, 0], [0, 0, 2]]
        reference = [[Fraction(-1, 2), 0, 0],
                     [0, Fraction(1, 4), 0], [0, 0, Fraction(1, 2)]]
    else:
        data = np.array([[-2, 1, 3], [0, 3, 2], [0, 0, 4]])
        reference = np.array(
            [[Fraction(-1, 2), Fraction(1, 6), Fraction(7, 24)],
             [Fraction(0), Fraction(1, 3), Fraction(-1, 6)],
             [Fraction(0), Fraction(0), Fraction(1, 4)]], dtype=object,
        )
        if case == "lower":
            data, reference = data.T.copy(), reference.T.copy()
    A = np.array(data, dtype=dtype)
    B = _call_preserving(A)
    if A.dtype.kind in "iu":
        _verify_exact(A, B, reference)
    else:
        _verify_numeric(A, B, reference)


def _observe_reduction(
    A: np.ndarray, error: type[Exception] | None = None,
) -> tuple[np.ndarray | None, dict]:
    """Trace the actual two phases, primitive order and intermediate types."""
    filename = inverse_module.__file__
    tree = ast.parse(Path(filename).read_text(encoding="utf-8"))
    operations = {}
    for function in tree.body:
        if isinstance(function, ast.FunctionDef) and function.name in {
            "_forward_reduce", "_backward_reduce",
        }:
            for node in ast.walk(function):
                if isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name) and target.id in {
                            "factor", "product", "normalized",
                        }:
                            operations[function.name, node.lineno] = target.id
    evidence = {
        "phases": [], "operations": [], "pivots": [], "typed_values": 0,
    }
    scalar_type = (Fraction if A.dtype.kind in "iu"
                   else _working_dtype(A).type)

    def trace(frame: FrameType, event: str, arg: object) -> Callable | None:
        if frame.f_code.co_filename != filename:
            return None
        name = frame.f_code.co_name
        local = frame.f_locals
        if name == "_find_pivot" and event == "return":
            evidence["pivots"].append((local["column"], arg))
        if name in {"_forward_reduce", "_backward_reduce"}:
            if event == "call":
                evidence["phases"].append((name, "enter"))
                evidence[name + "_initial"] = local["augmented"].copy()
                evidence["augmented"] = local["augmented"]
            if event == "return":
                evidence["phases"].append((name, "exit"))
                evidence[name + "_final"] = local["augmented"].copy()
            if event == "line":
                names = {"pivot", "factor", "product", "updated",
                         "normalized"}
                # Some tracing implementations expose keys as lists.
                for variable in names & set(frame.f_locals):
                    assert type(local[variable]) is scalar_type
                    evidence["typed_values"] += 1
                operation = operations.get((name, frame.f_lineno))
                if operation is not None:
                    evidence["operations"].append(
                        (name, operation, local["column"],
                         local.get("row"), local.get("index"))
                    )
        return trace

    previous = sys.gettrace()
    result = None
    try:
        sys.settrace(trace)
        if error is None:
            result = _call_preserving(A)
        else:
            with pytest.raises(error):
                _call_preserving(A)
    finally:
        sys.settrace(previous)
    assert sys.gettrace() is previous
    if result is not None:
        assert not np.shares_memory(result, evidence["augmented"])
    return result, evidence


@pytest.mark.parametrize("dtype", ["i8", "f4", "c8"])
@pytest.mark.parametrize("case", ["swap-zero-factor", "three-by-three"])
def test_actual_two_phase_order_both_blocks_and_scalar_types(
    dtype: str, case: str,
) -> None:
    if case == "swap-zero-factor":
        A = np.array([[0, 2], [3, 4]], dtype=dtype)
        forward = [[3, 4, 0, 1], [0, 2, 1, 0]]
        reference = [[Fraction(-2, 3), Fraction(1, 3)],
                     [Fraction(1, 2), 0]]
        pivots = [(0, 1), (1, 1)]
    else:
        A = np.array([[1, 2, 1], [0, 1, 3], [2, 3, 4]], dtype=dtype)
        forward = [[2, 3, 4, 0, 0, 1], [0, 1, 3, 0, 1, 0],
                   [0, 0, Fraction(-5, 2), 1,
                    Fraction(-1, 2), Fraction(-1, 2)]]
        reference = [[-1, -1, 1],
                     [Fraction(6, 5), Fraction(2, 5), Fraction(-3, 5)],
                     [Fraction(-2, 5), Fraction(1, 5), Fraction(1, 5)]]
        pivots = [(0, 2), (1, 1), (2, 2)]
    B, evidence = _observe_reduction(A)
    n = A.shape[0]
    assert evidence["phases"] == [
        ("_forward_reduce", "enter"), ("_forward_reduce", "exit"),
        ("_backward_reduce", "enter"), ("_backward_reduce", "exit"),
    ]
    assert evidence["pivots"] == pivots
    assert evidence["typed_values"] > 0
    exact = A.dtype.kind in "iu"
    cast = _fraction_array if exact else lambda x: np.array(x, dtype=B.dtype)
    initial = np.concatenate([cast(A), cast(np.eye(n, dtype="i8"))], axis=1)
    np.testing.assert_array_equal(evidence["_forward_reduce_initial"], initial)
    np.testing.assert_array_equal(evidence["_forward_reduce_final"],
                                  cast(forward))
    np.testing.assert_array_equal(evidence["_backward_reduce_initial"],
                                  cast(forward))
    final = evidence["_backward_reduce_final"]
    np.testing.assert_array_equal(final[:, :n], cast(np.eye(n, dtype="i8")))
    np.testing.assert_array_equal(final[:, n:], B)
    if exact:
        _verify_exact(A, B, reference)
    else:
        _verify_numeric(A, B, reference)
    # Product visits must include every 2n slot, even for a zero factor.
    actual_products = [(phase, col, row, index)
                       for phase, op, col, row, index in evidence["operations"]
                       if op == "product"]
    expected_products = [
        ("_forward_reduce", col, row, index)
        for col in range(n) for row in range(col + 1, n)
        for index in range(2 * n)
    ] + [
        ("_backward_reduce", col, row, index)
        for col in range(n - 1, -1, -1) for row in range(col)
        for index in range(2 * n)
    ]
    assert actual_products == expected_products
    actual_normalizations = [(col, index)
                             for _, op, col, _, index in evidence["operations"]
                             if op == "normalized"]
    assert actual_normalizations == [
        (col, index) for col in range(n - 1, -1, -1)
        for index in range(2 * n)
    ]


@pytest.mark.parametrize("dtype", ["i8", "f8", "c16"])
def test_pres06_failure_after_work_does_not_start_backward(dtype: str) -> None:
    A = np.array([[1, 2, 3], [2, 4, 6], [1, 1, 1]], dtype=dtype)
    _, evidence = _observe_reduction(A, np.linalg.LinAlgError)
    assert evidence["phases"] == [
        ("_forward_reduce", "enter"), ("_forward_reduce", "exit"),
    ]
    assert evidence["pivots"] == [(0, 1), (1, 2), (2, None)]
    partial = [[2, 4, 6, 0, 1, 0],
               [0, -1, -2, 0, Fraction(-1, 2), 1],
               [0, 0, 0, 1, Fraction(-1, 2), 0]]
    expected = (_fraction_array(partial) if dtype == "i8"
                else np.array(partial, dtype=_working_dtype(A)))
    np.testing.assert_array_equal(evidence["_forward_reduce_final"], expected)
    assert not any(op == "normalized" for _, op, *_ in evidence["operations"])


@pytest.mark.parametrize("case", ["large-fraction", "fraction-tie",
                                 "complex-tie", "complex-huge", "tiny"])
def test_pivot_selection_magnitude_ties_and_extremes(case: str) -> None:
    if case == "large-fraction":
        column = [Fraction(2**100), Fraction(2**100 + 1)]
        dtype, expected = object, 1
    elif case == "fraction-tie":
        column = [Fraction(-7, 3), Fraction(7, 3)]
        dtype, expected = object, 0
    elif case == "complex-tie":
        column, dtype, expected = [3 + 4j, 4 + 3j], "c16", 0
    elif case == "complex-huge":
        column = [complex(1.6e308, 1.6e308), complex(1.7e308, 1.7e308)]
        dtype, expected = "c16", 1
    else:
        column, dtype, expected = [0j, complex(0, 5e-324)], "c16", 1
    augmented = np.zeros((2, 4), dtype=dtype)
    augmented[:, 0] = column
    before = _snapshot(augmented)
    with np.errstate(**NUMERIC_POLICY):
        assert inverse_module._find_pivot(augmented, 0) == expected
    assert _snapshot(augmented) == before


@pytest.mark.parametrize("dtype", ["f8", "c16"])
def test_tiny_nonzero_pivot_is_not_rejected_by_tolerance(dtype: str) -> None:
    A = np.array([[1e-200]], dtype=dtype)
    reference = [[float(1 / Fraction(float(A[0, 0].real)))]]
    _verify_numeric(A, _call_preserving(A), reference)


def test_one_by_one_imaginary_inverse_is_not_conjugate_transpose() -> None:
    A = np.array([[1j]])
    B = _call_preserving(A)
    _verify_numeric(A, B, [[-1j]])


def test_ill_conditioning_prevents_accuracy_claim_from_residual() -> None:
    A = np.diag([1.0, 1e-20])
    B = _call_preserving(A)
    reference = [[1.0, 0], [0, float(1 / Fraction(float(A[1, 1])))]]
    np.testing.assert_array_equal(B, reference)
    metrics = _numeric_metrics(A, B, reference)
    assert metrics["kappa"] >= 1e20
    assert metrics["forward_bound"] > 1
    assert metrics["rho_L"] <= metrics["base_bound"]
    assert metrics["rho_R"] <= metrics["base_bound"]
    print("ill-conditioned: reference checked separately; the bound is "
          f"vacuous ({metrics['forward_bound']:.6g}); "
          f"rho_L={metrics['rho_L']:.6g}, rho_R={metrics['rho_R']:.6g}")


@pytest.mark.parametrize("dtype", ["f8", "c16"])
def test_numpy_inverse_is_only_a_supplemental_reference(dtype: str) -> None:
    A = np.array([[0, 2], [3, 4]], dtype=dtype)
    reference = [[Fraction(-2, 3), Fraction(1, 3)], [Fraction(1, 2), 0]]
    B = _call_preserving(A)
    _verify_numeric(A, B, reference)
    # Fixed independent entries and both products have already been checked.
    _verify_numeric(A, B, np.linalg.inv(A))


@pytest.mark.parametrize("dtype", ["f8", "c16"])
@pytest.mark.parametrize("case", ["reciprocal-overflow", "update-overflow"])
def test_arithmetic_failure_is_not_singularity_and_restores_policy(
    dtype: str, case: str,
) -> None:
    data = ([[5e-324]] if case == "reciprocal-overflow"
            else [[1, 1e308], [1, -1e308]])
    A = np.array(data, dtype=dtype)
    with np.errstate(all="ignore"):
        before = np.geterr().copy()
        with pytest.raises(FloatingPointError):
            _call_preserving(A)
        assert np.geterr() == before


@pytest.mark.parametrize("dtype", ["f8", "c16"])
def test_underflow_can_lose_a_true_pivot_at_working_precision(
    dtype: str,
) -> None:
    A = np.array([[1, 5e-324], [0.5, 0]], dtype=dtype)
    # Exact determinant of the stored binary data is nonzero. No tolerance
    # is involved: underflow may nevertheless erase the second pivot.
    determinant = -Fraction(float(A[0, 1].real)) / 2
    assert determinant != 0
    with np.errstate(all="raise"):
        before = np.geterr().copy()
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", RuntimeWarning)
            with pytest.raises(np.linalg.LinAlgError,
                               match="working precision"):
                _call_preserving(A)
        assert np.geterr() == before
    assert all(issubclass(item.category, RuntimeWarning) for item in caught)
    print(f"{dtype}: underflow/working-zero case captured "
          f"{len(caught)} RuntimeWarning(s): "
          + "; ".join(str(item.message) for item in caught))


def test_very_large_complex_pivot_does_not_overflow_in_selection() -> None:
    A = np.array([[complex(1.7e308, 1.7e308)]])
    augmented = np.array([[A[0, 0], 1 + 0j]])
    with np.errstate(**NUMERIC_POLICY):
        assert inverse_module._find_pivot(augmented, 0) == 0
    # Magnitude selection and scalar division are separate. The approved
    # NumPy scalar division may fail even though the mathematical inverse
    # is finite; preserve that arithmetic failure rather than classifying
    # the matrix as singular or silently changing the division algorithm.
    arithmetic_failed = False
    with np.errstate(**NUMERIC_POLICY):
        try:
            normalized = A[0, 0] / A[0, 0]
            expected = np.complex128(1) / A[0, 0]
            arithmetic_failed = not (
                np.isfinite(normalized) and np.isfinite(expected)
            )
        except FloatingPointError:
            arithmetic_failed = True
    if arithmetic_failed:
        with pytest.raises(FloatingPointError):
            _call_preserving(A)
        print("huge complex: pivot selected; scalar division raised "
              "FloatingPointError, not LinAlgError")
    else:
        B = _call_preserving(A)
        np.testing.assert_array_equal(B, [[expected]])
        print("huge complex: pivot selected; scalar division remained finite")


@pytest.mark.parametrize("operation", ["overflow", "invalid", "divide",
                                       "runtime-error"])
def test_local_policy_and_restoration_even_on_injected_failure(
    monkeypatch: pytest.MonkeyPatch, operation: str,
) -> None:
    def fail_inside_reduction(augmented: np.ndarray) -> None:
        assert np.geterr() == NUMERIC_POLICY
        if operation == "overflow":
            _ = np.float64(1e308) * np.float64(1e308)
        elif operation == "invalid":
            _ = np.float64(0) / np.float64(0)
        elif operation == "divide":
            _ = np.float64(1) / np.float64(0)
        else:
            raise RuntimeError("injected non-arithmetic failure")
        pytest.fail("The selected arithmetic operation should have raised.")

    monkeypatch.setattr(inverse_module, "_forward_reduce",
                        fail_inside_reduction)
    error = (RuntimeError if operation == "runtime-error"
             else FloatingPointError)
    with np.errstate(all="ignore"):
        before = np.geterr().copy()
        with pytest.raises(error):
            _call_preserving(np.array([[2.0]]))
        assert np.geterr() == before


@pytest.mark.parametrize("value", [np.nan, np.inf, -np.inf])
def test_nonfinite_result_guard_does_not_return_corrupt_output(
    monkeypatch: pytest.MonkeyPatch, value: float,
) -> None:
    backward = inverse_module._backward_reduce

    def inject_after_backward(augmented: np.ndarray) -> None:
        backward(augmented)
        augmented[0, augmented.shape[0]] = value

    monkeypatch.setattr(inverse_module, "_backward_reduce",
                        inject_after_backward)
    with np.errstate(all="ignore"):
        before = np.geterr().copy()
        with pytest.raises(FloatingPointError, match="nonfinite"):
            _call_preserving(np.array([[2.0]]))
        assert np.geterr() == before


@pytest.mark.parametrize(
    ("dtype", "value"),
    [("f8", np.nan), ("f8", np.inf), ("f8", -np.inf),
     ("c16", complex(np.nan, 0)), ("c16", complex(0, np.nan)),
     ("c16", complex(0, np.inf)), ("c16", complex(-np.inf, 0))],
)
@pytest.mark.parametrize("position", [(0, 0), (0, 2), (2, 0), (2, 2)])
def test_full_nonfinite_validation_happens_before_any_reduction(
    monkeypatch: pytest.MonkeyPatch, dtype: str, value: complex,
    position: tuple,
) -> None:
    def forbidden_reduction(*args: object) -> None:
        pytest.fail("Nonfinite input must be rejected before work is built.")

    monkeypatch.setattr(inverse_module, "_invert", forbidden_reduction)
    # Start from a singular matrix; an early pivot decision must not hide
    # nonfinite input in a later row or outside the current pivot column.
    A = np.zeros((3, 3), dtype=dtype)
    A[position] = value
    with np.errstate(all="raise"):
        before = np.geterr().copy()
        with pytest.raises(ValueError, match="finite"):
            _call_preserving(A)
        assert np.geterr() == before


@pytest.mark.parametrize(
    ("A", "error"),
    [
        pytest.param([[1, 0], [0, 1]], TypeError, id="list"),
        pytest.param(((1, 0), (0, 1)), TypeError, id="tuple"),
        pytest.param([[1], [1, 2]], TypeError, id="ragged-list"),
        pytest.param(None, TypeError, id="none"),
        pytest.param(1, TypeError, id="scalar"),
        pytest.param(np.array(1), ValueError, id="0d"),
        pytest.param(np.array([1]), ValueError, id="1d"),
        pytest.param(np.ones((1, 1, 1)), ValueError, id="3d"),
        pytest.param(np.empty((0, 0)), ValueError, id="empty-square"),
        pytest.param(np.empty((0, 2)), ValueError, id="empty-rows"),
        pytest.param(np.empty((2, 0)), ValueError, id="empty-columns"),
        pytest.param(np.array([[1, -2, 3], [0, 4, 5]]), ValueError,
                     id="INV-07"),
        pytest.param(np.ones((3, 2)), ValueError, id="tall"),
        pytest.param(np.array([[True]]), TypeError, id="bool"),
        pytest.param(np.array([["1"]]), TypeError, id="unicode"),
        pytest.param(np.array([[b"1"]]), TypeError, id="bytes"),
        pytest.param(np.array([[1]], dtype=object), TypeError, id="object"),
        pytest.param(np.array([[Fraction(1, 2)]], dtype=object), TypeError,
                     id="Fraction-is-output-only"),
        pytest.param(np.array([["2026-01-01"]], dtype="datetime64[D]"),
                     TypeError, id="datetime"),
        pytest.param(np.array([[1]], dtype="timedelta64[D]"), TypeError,
                     id="timedelta"),
        pytest.param(np.zeros((1, 1), dtype=[("x", "i4")]), TypeError,
                     id="structured"),
    ],
)
def test_invalid_interface_preserves_input(A: object, error: type) -> None:
    with pytest.raises(error):
        _call_preserving(A)


@pytest.mark.parametrize("layout", ["fortran", "strided", "negative"])
@pytest.mark.parametrize("readonly", [False, True])
@pytest.mark.parametrize("case", ["exact", "numeric", "singular",
                                 "nonfinite", "arithmetic"])
def test_views_readonly_and_parent_storage_preserved_on_all_paths(
    layout: str, readonly: bool, case: str,
) -> None:
    dtype = "i8" if case == "exact" else "f8"
    if layout == "fortran":
        parent = np.zeros((3, 3), dtype=dtype, order="F")
        A = parent.view()
    else:
        parent = np.zeros((6, 6), dtype=dtype)
        A = parent[::2, ::2] if layout == "strided" else parent[::-2, ::-2]
    reference = [[-1, -1, 1],
                 [Fraction(6, 5), Fraction(2, 5), Fraction(-3, 5)],
                 [Fraction(-2, 5), Fraction(1, 5), Fraction(1, 5)]]
    A[:] = [[1, 2, 1], [0, 1, 3], [2, 3, 4]]
    error = None
    if case == "singular":
        A[:] = [[1, 2, 3], [2, 4, 6], [1, 1, 1]]
        error = np.linalg.LinAlgError
    elif case == "nonfinite":
        A[2, 2] = np.nan
        error = ValueError
    elif case == "arithmetic":
        A[:] = [[5e-324, 0, 0], [0, 1, 0], [0, 0, 1]]
        error = FloatingPointError
    A.flags.writeable = not readonly
    before = _snapshot(parent)
    if error is not None:
        with pytest.raises(error):
            _call_preserving(A)
    else:
        B = _call_preserving(A)
        assert not np.shares_memory(B, parent)
        if case == "exact":
            _verify_exact(A, B, reference)
        else:
            _verify_numeric(A, B, reference)
    assert _snapshot(parent) == before
