"""Independent F07 answers, exact-zero decisions, and domain validation.

Official REC/PRES identifiers cover only their upper-triangular branch.
REC-08 supplies its supporting upper-triangular conclusion; REC-15 is
resolved as ValueError by the separately approved F07-D01 contract.
"""

from copy import deepcopy

import numpy as np
import pytest

from chapters.ch1_linear_algebra.src.is_upper_triangular import (
    is_upper_triangular,
)


def _snapshot(value: object) -> tuple:
    if isinstance(value, np.ndarray):
        return (
            "array", value.shape, value.dtype, value.strides,
            value.flags.writeable, value.tobytes(),
        )
    return ("object", deepcopy(value))


def _call_preserving(A: object) -> bool:
    before = _snapshot(A)
    try:
        result = is_upper_triangular(A)
        assert type(result) is bool
        return result
    finally:
        assert _snapshot(A) == before


@pytest.mark.parametrize(
    ("A", "expected"),
    [
        pytest.param(
            np.array([[0, 2, 3], [0, 0, 4], [0, 0, 0]]),
            True, id="REC-05-zero-diagonal",
        ),
        pytest.param(
            np.array([[0, 0, 0], [2, 0, 0], [3, 4, 0]]),
            False, id="REC-06-lower-not-upper",
        ),
        pytest.param(
            np.array([[0, 0, 0], [0, -2, 0], [0, 0, 3]]),
            True, id="REC-07-upper-branch",
        ),
        pytest.param(
            np.array([[1, 0, 0], [0, 2, 1], [0, 0, 3]]),
            True, id="REC-08-supporting-upper-conclusion",
        ),
        pytest.param(
            np.array([[2 + 1j]]), True, id="REC-14-upper-branch",
        ),
        pytest.param(
            np.array([[2, 1], [1, 3]]), False, id="PRES-02-F07-only",
        ),
    ],
)
def test_official_oracle_branches(A: np.ndarray, expected: bool) -> None:
    assert _call_preserving(A) is expected


@pytest.mark.parametrize(
    ("A", "expected"),
    [
        pytest.param(np.eye(4), True, id="identity"),
        pytest.param(np.diag([0, -4, 0, 2]), True, id="diagonal-zeros"),
        pytest.param(np.zeros((3, 3)), True, id="edge-all-zero"),
        pytest.param(np.array([[0]]), True, id="edge-1x1-zero"),
        pytest.param(np.array([[-4.5]]), True, id="edge-1x1-negative"),
        pytest.param(
            np.array([[0, 0, 0], [0, 2, 7], [0, 0, 0]]),
            True, id="zero-first-row-is-allowed",
        ),
        pytest.param(
            np.array([[1j, 2 - 3j], [0, -4j]]),
            True, id="complex-upper-and-diagonal",
        ),
        pytest.param(
            np.array([[1, 0], [1j, 2]]),
            False, id="pure-imaginary-lower-entry",
        ),
        pytest.param(
            np.array([[1, 0], [-2 + 3j, 2]]),
            False, id="complex-lower-entry",
        ),
    ],
)
def test_fixed_additional_answers(A: np.ndarray, expected: bool) -> None:
    assert _call_preserving(A) is expected


@pytest.mark.parametrize(
    "dtype",
    [
        "int8", "int16", "int32", "int64",
        "uint8", "uint16", "uint32", "uint64",
        "float16", "float32", "float64", "complex64", "complex128",
        ">i4", ">f8", ">c16",
    ],
)
def test_supported_dtypes_without_conversion(dtype: str) -> None:
    A = np.array([[0, 3], [0, 2]], dtype=dtype)
    assert _call_preserving(A) is True
    A[1, 0] = 1
    assert _call_preserving(A) is False


@pytest.mark.parametrize("position", [(1, 0), (2, 0), (2, 1),
                                      (3, 0), (3, 1), (3, 2)])
def test_each_strict_lower_position_is_checked(position: tuple) -> None:
    A = np.array([[0, 2, 3, 4], [0, 0, 5, 6],
                  [0, 0, 0, 7], [0, 0, 0, 0]])
    A[position] = -1
    assert _call_preserving(A) is False


@pytest.mark.parametrize("dtype", ["f2", "f4", "f8", "c8", "c16"])
def test_subnormals_are_nonzero_without_tolerance(dtype: str) -> None:
    scalar_dtype = np.dtype(dtype)
    tiny = np.finfo(scalar_dtype).smallest_subnormal
    assert tiny != 0
    values = [tiny]
    if scalar_dtype.kind == "c":
        values.append(complex(0, float(tiny)))

    for value in values:
        lower = np.array([[0, 0], [value, 0]], dtype=scalar_dtype)
        upper = np.array([[0, value], [0, 0]], dtype=scalar_dtype)
        diagonal = np.array([[value, 0], [0, 0]], dtype=scalar_dtype)
        assert _call_preserving(lower) is False
        assert _call_preserving(upper) is True
        assert _call_preserving(diagonal) is True


@pytest.mark.parametrize(
    "zero", [-0.0, complex(-0.0, 0.0), complex(0.0, -0.0),
             complex(-0.0, -0.0)],
)
def test_signed_zeros_are_zero_and_preserved(zero: complex) -> None:
    A = np.array([[0, 3], [zero, -0.0]])
    assert _call_preserving(A) is True


@pytest.mark.parametrize(
    "A",
    [
        pytest.param(
            np.array([[2**64 - 1, 0], [0, 2**64 - 1]], dtype="u8"),
            id="uint64-maximum",
        ),
        pytest.param(
            np.array([[complex(1e308, 1e308), 1e308], [0, -1e308j]]),
            id="large-finite-complex-no-magnitude-overflow",
        ),
    ],
)
def test_large_finite_values_require_no_arithmetic(A: np.ndarray) -> None:
    before_policy = np.geterr().copy()
    with np.errstate(all="raise"):
        assert _call_preserving(A) is True
    assert np.geterr() == before_policy


@pytest.mark.parametrize(
    "bad",
    [
        pytest.param(np.nan, id="nan"),
        pytest.param(np.inf, id="positive-inf"),
        pytest.param(-np.inf, id="negative-inf"),
        pytest.param(complex(np.nan, 0), id="real-component-nan"),
        pytest.param(complex(0, np.nan), id="imaginary-component-nan"),
        pytest.param(complex(np.inf, 0), id="real-component-inf"),
        pytest.param(complex(0, -np.inf), id="imaginary-component-inf"),
    ],
)
@pytest.mark.parametrize(
    "region", ["upper", "diagonal", "lower", "late-invalid", "1x1"],
)
def test_nonfinite_anywhere_raises_before_recognition(
    bad: complex, region: str,
) -> None:
    if region == "1x1":
        A = np.array([[bad]], dtype="c16")
    else:
        A = np.array([[1, 2, 3], [0, 4, 5], [0, 0, 6]], dtype="c16")
        positions = {
            "upper": (0, 2), "diagonal": (1, 1), "lower": (2, 0),
            "late-invalid": (2, 2),
        }
        if region == "late-invalid":
            # A valid-domain answer would already be False at (1, 0).
            A[1, 0] = 7
        A[positions[region]] = bad
    with pytest.raises(ValueError):
        _call_preserving(A)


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
        pytest.param(
            np.array([[1, 0, 0], [0, 1, 0]]), ValueError,
            id="REC-15-rectangular-is-outside-domain",
        ),
        pytest.param(np.zeros((3, 2)), ValueError, id="tall-rectangle"),
        pytest.param(np.ones((1, 3)), ValueError, id="single-row"),
        pytest.param(np.ones((3, 1)), ValueError, id="single-column"),
        pytest.param(np.eye(2, dtype=bool), TypeError, id="boolean-dtype"),
        pytest.param(np.array([["1"]]), TypeError, id="unicode-dtype"),
        pytest.param(np.array([[b"1"]]), TypeError, id="bytes-dtype"),
        pytest.param(np.array([[1]], dtype=object), TypeError,
                     id="object-dtype"),
        pytest.param(np.array([["2026-11-24"]], dtype="datetime64[D]"),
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
def test_views_layouts_and_backing_preservation(
    layout: str, read_only: bool,
) -> None:
    upper = np.array([[0, 2, 3], [0, -4, 5], [0, 0, 0]])
    if layout == "fortran":
        base = np.asfortranarray(upper)
        A = base.view()
    elif layout == "strided":
        base = np.full((6, 6), 17)
        A = base[::2, ::2]
        A[:] = upper
    else:
        base = upper[::-1, ::-1].copy()
        A = base[::-1, ::-1]
    A.flags.writeable = not read_only
    before_base = _snapshot(base)
    assert _call_preserving(A) is True
    assert _snapshot(base) == before_base
