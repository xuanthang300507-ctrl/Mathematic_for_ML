"""F16 independent inverse oracles and explicit minor/cofactor evidence."""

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

from chapters.ch1_linear_algebra.src.inverse_adjugate import inverse_adjugate_raw as inverse_adjugate
from chapters.ch1_linear_algebra.src.inverse_gauss_jordan import (
    inverse_gauss_jordan_raw as inverse_gauss_jordan,
)


inverse_module = importlib.import_module(
    "chapters.ch1_linear_algebra.src.inverse_adjugate"
)
f12_module = importlib.import_module(
    "chapters.ch1_linear_algebra.src.determinant_laplace"
)
NUMERIC_POLICY = {
    "over": "raise", "invalid": "raise", "divide": "raise", "under": "warn",
}
K = [[1, 2, 1], [0, 1, 3], [2, 3, 4]]
K_INVERSE = [[-1, -1, 1],
             [Fraction(6, 5), Fraction(2, 5), Fraction(-3, 5)],
             [Fraction(-2, 5), Fraction(1, 5), Fraction(1, 5)]]
K_COFACTORS = [[-5, 6, -2], [-5, 2, 1], [5, -3, 1]]
K_ADJUGATE = [[-5, -5, 5], [6, 2, -3], [-2, 1, 1]]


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
        result = inverse_adjugate(A)
        assert type(result) is np.ndarray
        assert result.shape == A.shape
        assert result.flags.owndata and result.base is None
        assert not np.shares_memory(result, A)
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
    np.testing.assert_array_equal(B, _fraction_array(reference))
    exact_A = _fraction_array(A)
    identity = _fraction_array(np.eye(A.shape[0], dtype="i8"))
    # These products contain only exact Fraction arithmetic, not int64
    # matrix multiplication or a conversion of the rational inverse to float.
    left, right = exact_A @ B, B @ exact_A
    assert all(type(value) is Fraction for value in left.flat)
    assert all(type(value) is Fraction for value in right.flat)
    np.testing.assert_array_equal(left, identity)
    np.testing.assert_array_equal(right, identity)


def _numeric_metrics(
    A: np.ndarray, B: np.ndarray, reference: object,
) -> dict:
    dtype = _working_dtype(A)
    work = A.astype(dtype, copy=True)
    expected = np.array(reference, dtype=dtype)
    identity = np.eye(A.shape[0], dtype=dtype)
    norm_A = float(np.linalg.norm(work, ord=np.inf))
    norm_B = float(np.linalg.norm(B, ord=np.inf))
    norm_reference = float(np.linalg.norm(expected, ord=np.inf))
    denominator = norm_A * norm_B + 1
    kappa = norm_A * norm_reference
    assert np.isfinite(denominator) and np.isfinite(kappa)
    assert norm_reference > 0
    left_error = float(np.linalg.norm(work @ B - identity, ord=np.inf))
    right_error = float(np.linalg.norm(B @ work - identity, ord=np.inf))
    forward_error = float(np.linalg.norm(B - expected, ord=np.inf))
    base_bound = 64 * A.shape[0]**2 * float(np.finfo(dtype).eps)
    return {
        "rho_L": left_error / denominator,
        "rho_R": right_error / denominator,
        "left_error": left_error, "right_error": right_error,
        "relative_error": forward_error / norm_reference,
        "base_bound": base_bound, "kappa": kappa,
        "forward_bound": base_bound * max(1, kappa),
    }


def _verify_numeric(
    A: np.ndarray, B: np.ndarray, reference: object,
) -> dict:
    # Approved reference bounds for selected small, suitably scaled cases;
    # not a theorem about all adjugate computations or all conditioning.
    metrics = _numeric_metrics(A, B, reference)
    assert metrics["forward_bound"] < 1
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
        pytest.param(K, K_INVERSE, id="INV-02"),
        pytest.param([[1, 0, 0], [0, 1, 0], [0, 0, 1]],
                     [[1, 0, 0], [0, 1, 0], [0, 0, 1]], id="INV-03"),
        pytest.param([[0, 2], [3, 4]],
                     [[Fraction(-2, 3), Fraction(1, 3)],
                      [Fraction(1, 2), 0]], id="INV-05"),
        pytest.param([[-2]], [[Fraction(-1, 2)]], id="INV-08"),
        pytest.param(K, K_INVERSE, id="PRES-05-adjugate-only"),
    ],
)
def test_exact_official_inverse_oracles(data: list, reference: list) -> None:
    A = np.array(data, dtype="i8")
    _verify_exact(A, _call_preserving(A), reference)


@pytest.mark.parametrize(
    ("A", "reference"),
    [
        pytest.param(np.array([[2, 0, 0], [0, -4, 0], [0, 0, 0.5]]),
                     [[0.5, 0, 0], [0, -0.25, 0], [0, 0, 2]], id="INV-04"),
        pytest.param(np.array([[1j, 1], [2, 1 + 1j]]),
                     [[-0.2 - 0.4j, 0.3 + 0.1j],
                      [0.6 + 0.2j, 0.1 - 0.3j]], id="INV-10"),
    ],
)
def test_numeric_official_inverse_oracles(
    A: np.ndarray, reference: list,
) -> None:
    _verify_numeric(A, _call_preserving(A), reference)


@pytest.mark.parametrize("dtype", ["i8", "f8", "c16"])
@pytest.mark.parametrize("data", [
    pytest.param([[1, 2], [2, 4]], id="INV-06"),
    pytest.param([[0]], id="INV-09"),
    pytest.param([[1, 2, 3], [2, 4, 6], [1, 1, 1]], id="PRES-06"),
])
def test_singular_oracles_preserve_input(dtype: str, data: list) -> None:
    A = np.array(data, dtype=dtype)
    message = ("exact arithmetic" if A.dtype.kind in "iu"
               else "working precision")
    with pytest.raises(np.linalg.LinAlgError, match=message):
        _call_preserving(A)


@pytest.mark.parametrize("dtype", ["f2", "f4", "f8", "c8", "c16"])
def test_inv11_original_rational_and_stored_binary_references(
    dtype: str,
) -> None:
    delta = Fraction(1, 10**12)
    exact_A = np.array([[Fraction(1), Fraction(1)],
                        [Fraction(1), 1 + delta]], dtype=object)
    exact_inverse = _fraction_array(
        [[10**12 + 1, -(10**12)], [-(10**12), 10**12]]
    )
    identity = _fraction_array([[1, 0], [0, 1]])
    np.testing.assert_array_equal(exact_A @ exact_inverse, identity)
    np.testing.assert_array_equal(exact_inverse @ exact_A, identity)
    A = np.array([[1, 1], [1, 1 + 1e-12]], dtype=dtype)
    stored = Fraction(float(A[1, 1].real))
    machine_delta = stored - 1
    if dtype in {"f2", "f4", "c8"}:
        assert machine_delta == 0
        with pytest.raises(np.linalg.LinAlgError, match="working precision"):
            _call_preserving(A)
    else:
        assert machine_delta != 0 and machine_delta != delta
        reference = [[stored / machine_delta, -1 / machine_delta],
                     [-1 / machine_delta, 1 / machine_delta]]
        metrics = _verify_numeric(A, _call_preserving(A), reference)
        print(f"INV-11 {dtype}: kappa={metrics['kappa']:.6g}, "
              f"rho_L={metrics['rho_L']:.6g}, rho_R={metrics['rho_R']:.6g}, "
              f"relative_error={metrics['relative_error']:.6g}")


@pytest.mark.parametrize(
    "dtype", ["i1", "i2", "i4", "i8", "u1", "u2", "u4", "u8",
              "f2", "f4", "f8", "c8", "c16", ">f4", ">c16"],
)
@pytest.mark.parametrize("case", ["one", "two", "identity"])
def test_result_dtype_fraction_entries_and_owned_storage(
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
def test_large_integers_preserve_exact_inverse_beyond_float_precision(
    dtype: str,
) -> None:
    large = 2**62 if dtype == "i8" else 2**63
    A = np.array([[large, large + 1], [large + 1, large + 2]], dtype=dtype)
    assert large * (large + 2) - (large + 1)**2 == -1
    reference = [[-(large + 2), large + 1], [large + 1, -large]]
    _verify_exact(A, _call_preserving(A), reference)
    rounded = A.astype("f8")
    assert rounded[0, 0] == rounded[1, 1]
    with pytest.raises(np.linalg.LinAlgError, match="working precision"):
        _call_preserving(rounded)


def test_exact_reciprocals_at_signed_unsigned_extremes() -> None:
    A = np.array([[-(2**63)]], dtype="i8")
    _verify_exact(A, _call_preserving(A), [[Fraction(-1, 2**63)]])
    A = np.array([[2**64 - 1]], dtype="u8")
    _verify_exact(A, _call_preserving(A), [[Fraction(1, 2**64 - 1)]])


@pytest.mark.parametrize("dtype", ["i8", "f8", "c16"])
@pytest.mark.parametrize("case", ["diagonal", "upper", "lower", "four"])
def test_diagonal_triangular_and_order_four(dtype: str, case: str) -> None:
    if case == "diagonal":
        data = [[-2, 0, 0], [0, 4, 0], [0, 0, 2]]
        reference = [[Fraction(-1, 2), 0, 0],
                     [0, Fraction(1, 4), 0], [0, 0, Fraction(1, 2)]]
    elif case == "four":
        data = [[1, 2, 1, 0], [0, 1, 3, 0],
                [2, 3, 4, 0], [0, 0, 0, 2]]
        reference = [row + [0] for row in K_INVERSE]
        reference.append([0, 0, 0, Fraction(1, 2)])
    else:
        data = np.array([[-2, 1, 3], [0, 3, 2], [0, 0, 4]])
        reference = np.array(
            [[Fraction(-1, 2), Fraction(1, 6), Fraction(7, 24)],
             [0, Fraction(1, 3), Fraction(-1, 6)],
             [0, 0, Fraction(1, 4)]], dtype=object,
        )
        if case == "lower":
            data, reference = data.T.copy(), reference.T.copy()
    A = np.array(data, dtype=dtype)
    B = _call_preserving(A)
    if A.dtype.kind in "iu":
        _verify_exact(A, B, reference)
    else:
        _verify_numeric(A, B, reference)


@pytest.mark.parametrize("dtype", ["i8", "f8"])
def test_order_eight_boundary_without_shortcuts(dtype: str) -> None:
    A = np.eye(8, dtype=dtype)
    B = _call_preserving(A)
    if dtype == "i8":
        _verify_exact(A, B, np.eye(8, dtype="i8"))
    else:
        np.testing.assert_array_equal(B, np.eye(8))
        np.testing.assert_array_equal(A @ B, np.eye(8))
        np.testing.assert_array_equal(B @ A, np.eye(8))


@pytest.mark.parametrize("dtype", ["f8", "c16"])
def test_tiny_nonzero_determinant_is_used_without_tolerance(dtype: str) -> None:
    A = np.array([[1, 0], [0, 1e-200]], dtype=dtype)
    reference = [[1, 0], [0, float(1 / Fraction(float(A[1, 1].real)))]]
    B = _call_preserving(A)
    np.testing.assert_array_equal(B, np.array(reference, dtype=B.dtype))
    np.testing.assert_allclose(A @ B, np.eye(2), rtol=0, atol=2e-16)
    np.testing.assert_allclose(B @ A, np.eye(2), rtol=0, atol=2e-16)


@pytest.mark.parametrize("dtype", ["i8", "f8", "c16"])
def test_f15_numpy_are_supplemental_after_independent_reference(
    dtype: str,
) -> None:
    A = np.array(K, dtype=dtype)
    B = _call_preserving(A)
    before = _snapshot(A)
    if dtype == "i8":
        _verify_exact(A, B, K_INVERSE)
        _verify_exact(A, inverse_gauss_jordan(A), K_INVERSE)
        np.testing.assert_array_equal(B, inverse_gauss_jordan(A))
    else:
        _verify_numeric(A, B, K_INVERSE)
        _verify_numeric(A, B, inverse_gauss_jordan(A))
        _verify_numeric(A, B, np.linalg.inv(A))
    assert _snapshot(A) == before


def test_small_residual_is_insufficient_when_condition_is_extreme() -> None:
    A = np.diag([1.0, 1e-20])
    B = _call_preserving(A)
    reference = [[1.0, 0], [0, float(1 / Fraction(float(A[1, 1])))]]
    np.testing.assert_array_equal(B, reference)
    metrics = _numeric_metrics(A, B, reference)
    assert metrics["kappa"] >= 1e20
    assert metrics["forward_bound"] > 1
    assert metrics["rho_L"] <= metrics["base_bound"]
    assert metrics["rho_R"] <= metrics["base_bound"]
    print("ill-conditioned: entries checked independently; "
          f"forward bound {metrics['forward_bound']:.6g} is vacuous, "
          f"rho_L={metrics['rho_L']:.6g}, rho_R={metrics['rho_R']:.6g}")


def _observe_cofactors(
    A: np.ndarray, monkeypatch: pytest.MonkeyPatch,
) -> tuple[np.ndarray, dict]:
    """Observe real public F12 calls, stages and scalar types, not fake dets."""
    exact = A.dtype.kind in "iu"
    numeric_type = _working_dtype(A).type if not exact else None
    evidence = {"calls": [], "stages": [], "arrays": [], "typed_values": 0}
    public_det = inverse_module.determinant_laplace
    assert public_det is f12_module.determinant_laplace

    def observe_public_det(matrix: np.ndarray) -> int | np.generic:
        assert not np.shares_memory(A, matrix)
        for prior in evidence["arrays"]:
            assert not np.shares_memory(matrix, prior)
        evidence["arrays"].append(matrix)
        before = _snapshot(matrix)
        value = public_det(matrix)
        assert _snapshot(matrix) == before
        assert type(value) is (int if exact else numeric_type)
        expected_dtype = A.dtype if exact else _working_dtype(A)
        assert matrix.dtype == expected_dtype
        evidence["calls"].append((matrix.copy(), value))
        return value

    monkeypatch.setattr(inverse_module, "determinant_laplace", observe_public_det)

    def trace(frame: FrameType, event: str, arg: object) -> Callable | None:
        filename, name = frame.f_code.co_filename, frame.f_code.co_name
        if filename not in {inverse_module.__file__, f12_module.__file__}:
            return None
        local = frame.f_locals
        if filename == inverse_module.__file__:
            if name in {"_cofactor_matrix", "_adjugate"}:
                if event == "call":
                    evidence["stages"].append((name, "enter"))
                if event == "return":
                    evidence["stages"].append((name, "exit"))
                    evidence[name] = arg.copy()
                    evidence["arrays"].append(arg)
            if event == "line":
                integer_names = {"minor_det", "cofactor", "determinant",
                                 "numerator"}
                for key in integer_names & set(frame.f_locals):
                    assert type(local[key]) is (int if exact else numeric_type)
                    evidence["typed_values"] += 1
                if "value" in local and name == "_calculate_inverse":
                    expected_type = Fraction if exact else numeric_type
                    assert type(local["value"]) is expected_type
                    evidence["typed_values"] += 1
        elif name == "_laplace" and event == "line":
            scalar_names = {"a", "b", "c", "d", "product_ad", "product_bc",
                            "result", "total", "minor_det", "coefficient",
                            "term"}
            for key in scalar_names & set(frame.f_locals):
                assert type(local[key]) is (int if exact else numeric_type)
                evidence["typed_values"] += 1
        return trace

    previous = sys.gettrace()
    try:
        sys.settrace(trace)
        B = _call_preserving(A)
    finally:
        sys.settrace(previous)
    assert sys.gettrace() is previous
    for intermediate in evidence["arrays"]:
        assert not np.shares_memory(B, intermediate)
    return B, evidence


@pytest.mark.parametrize("dtype", ["i8", "u8", "f4", "c8"])
def test_inv02_nine_minors_signs_transpose_scalar_types_and_ownership(
    dtype: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    A = np.array(K, dtype=dtype)
    B, evidence = _observe_cofactors(A, monkeypatch)
    # Literal row-major list, independently checked from the oracle K.
    minors = [
        [[1, 3], [3, 4]], [[0, 3], [2, 4]], [[0, 1], [2, 3]],
        [[2, 1], [3, 4]], [[1, 1], [2, 4]], [[1, 2], [2, 3]],
        [[2, 1], [1, 3]], [[1, 1], [0, 3]], [[1, 2], [0, 1]],
    ]
    minor_dets = [-5, -6, -2, 5, 2, -1, 5, 3, 1]
    assert len(evidence["calls"]) == 10
    np.testing.assert_array_equal(evidence["calls"][0][0], A)
    assert evidence["calls"][0][1] == 5
    for (actual, det), expected, expected_det in zip(
        evidence["calls"][1:], minors, minor_dets, strict=True,
    ):
        np.testing.assert_array_equal(actual, expected)
        assert det == expected_det
    assert evidence["stages"] == [
        ("_cofactor_matrix", "enter"), ("_cofactor_matrix", "exit"),
        ("_adjugate", "enter"), ("_adjugate", "exit"),
    ]
    assert evidence["typed_values"] > 0
    np.testing.assert_array_equal(evidence["_cofactor_matrix"], K_COFACTORS)
    np.testing.assert_array_equal(evidence["_adjugate"], K_ADJUGATE)
    C, adj = evidence["_cofactor_matrix"], evidence["_adjugate"]
    if A.dtype.kind in "iu":
        assert C.dtype == adj.dtype == np.dtype(object)
        assert all(type(value) is int for value in C.flat)
        assert all(type(value) is int for value in adj.flat)
        _verify_exact(A, B, K_INVERSE)
    else:
        assert C.dtype == adj.dtype == _working_dtype(A)
        _verify_numeric(A, B, K_INVERSE)


def test_complex_cofactor_transpose_has_no_conjugation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    A = np.array([[1j, 1], [2, 1 + 1j]], dtype="c8")
    B, evidence = _observe_cofactors(A, monkeypatch)
    np.testing.assert_array_equal(evidence["_cofactor_matrix"],
                                  [[1 + 1j, -2], [-1, 1j]])
    np.testing.assert_array_equal(evidence["_adjugate"],
                                  [[1 + 1j, -1], [-2, 1j]])
    assert evidence["calls"][0][1] == -3 + 1j
    _verify_numeric(A, B, [[-0.2 - 0.4j, 0.3 + 0.1j],
                           [0.6 + 0.2j, 0.1 - 0.3j]])


@pytest.mark.parametrize("dtype", ["i8", "f2", "c8"])
def test_one_by_one_calls_f12_once_and_never_builds_empty_minor(
    dtype: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    A = np.array([[2]], dtype=dtype)

    def forbidden_minor(*args: object) -> None:
        pytest.fail("The 1x1 branch must not build a 0x0 minor.")

    monkeypatch.setattr(inverse_module, "_minor", forbidden_minor)
    B, evidence = _observe_cofactors(A, monkeypatch)
    assert len(evidence["calls"]) == 1
    assert evidence["calls"][0][1] == 2
    assert evidence["stages"] == []
    if dtype == "i8":
        _verify_exact(A, B, [[Fraction(1, 2)]])
    else:
        _verify_numeric(A, B, [[0.5]])


@pytest.mark.parametrize("dtype", ["i8", "f8", "c16"])
def test_pres06_determinant_zero_exits_before_cofactors_or_division(
    dtype: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    A = np.array([[1, 2, 3], [2, 4, 6], [1, 1, 1]], dtype=dtype)
    calls = []
    public_det = inverse_module.determinant_laplace

    def observe_det(matrix: np.ndarray) -> int | np.generic:
        value = public_det(matrix)
        calls.append(value)
        return value

    def forbidden_cofactors(*args: object) -> None:
        pytest.fail("A zero determinant must exit before cofactor construction.")

    monkeypatch.setattr(inverse_module, "determinant_laplace", observe_det)
    monkeypatch.setattr(inverse_module, "_cofactor_matrix", forbidden_cofactors)
    with np.errstate(all="raise"):
        before = np.geterr().copy()
        with pytest.raises(np.linalg.LinAlgError):
            _call_preserving(A)
        assert np.geterr() == before
    assert len(calls) == 1 and calls[0] == 0


@pytest.mark.parametrize("dtype", ["i8", "f8", "c16"])
def test_order_nine_rejected_before_public_f12(
    dtype: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    def forbidden_det(*args: object) -> None:
        pytest.fail("Order 9 must be rejected before computing any determinant.")

    monkeypatch.setattr(inverse_module, "determinant_laplace", forbidden_det)
    with pytest.raises(ValueError, match="8"):
        _call_preserving(np.eye(9, dtype=dtype))
