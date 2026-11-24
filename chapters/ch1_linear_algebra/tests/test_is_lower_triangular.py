"""Independent F08 answers, exact-zero policy, and input preservation.

Official identifiers cover only the lower-triangular branch. REC-08 uses
its supporting lower-triangular conclusion; REC-15 raises ValueError
under the separately approved F08-D01 contract.
"""

from copy import deepcopy

import numpy as np
import pytest

from chapters.ch1_linear_algebra.src.is_lower_triangular import (
    is_lower_triangular,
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
        result = is_lower_triangular(A)
        assert type(result) is bool
        return result
    finally:
        assert _snapshot(A) == before


@pytest.mark.parametrize(
    ("A", "expected"),
    [
        pytest.param(
            np.array([[0, 2, 3], [0, 0, 4], [0, 0, 0]]),
            False, id="REC-05-upper-not-lower",
        ),
        pytest.param(
            np.array([[0, 0, 0], [2, 0, 0], [3, 4, 0]]),
            True, id="REC-06-zero-diagonal",
        ),
        pytest.param(
            np.array([[0, 0, 0], [0, -2, 0], [0, 0, 3]]),
            True, id="REC-07-lower-branch",
        ),
        pytest.param(
            np.array([[1, 0, 0], [0, 2, 1], [0, 0, 3]]),
            False, id="REC-08-supporting-lower-conclusion",
        ),
        pytest.param(
            np.array([[2 + 1j]]), True, id="REC-14-lower-branch",
        ),
        pytest.param(
            np.array([[2, 1], [1, 3]]), False, id="PRES-02-F08-only",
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
            np.array([[0, 0, 0], [2, 0, 0], [0, 0, 0]]),
            True, id="lower-entry-with-zero-diagonal",
        ),
        pytest.param(
            np.array([[1j, 0], [2 - 3j, -4j]]),
            True, id="complex-lower-and-diagonal",
        ),
        pytest.param(
            np.array([[1, 1j], [0, 2]]),
            False, id="pure-imaginary-upper-entry",
        ),
        pytest.param(
            np.array([[1, -2 + 3j], [0, 2]]),
            False, id="complex-upper-entry",
        ),
        pytest.param(
            np.array([[1, 1e-12], [0, 2]]),
            False, id="small-upper-entry-not-approximately-zero",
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
    A = np.array([[0, 0], [3, 2]], dtype=dtype)
    assert _call_preserving(A) is True
    A[0, 1] = 1
    assert _call_preserving(A) is False


@pytest.mark.parametrize(
    "position", [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)],
)
def test_each_strict_upper_position_is_checked(position: tuple) -> None:
    A = np.array([[0, 0, 0, 0], [2, 0, 0, 0],
                  [3, 5, 0, 0], [4, 6, 7, 0]])
    A[position] = -1
    assert _call_preserving(A) is False


@pytest.mark.parametrize("dtype", ["f2", "f4", "f8", "c8", "c16"])
def test_tiny_and_subnormal_values_have_exact_zero_semantics(
    dtype: str,
) -> None:
    scalar_dtype = np.dtype(dtype)
    info = np.finfo(scalar_dtype)
    values = [info.tiny, info.smallest_subnormal]
    if scalar_dtype.kind == "c":
        values += [complex(0, float(value)) for value in values]

    for value in values:
        assert value != 0
        upper = np.array([[0, value], [0, 0]], dtype=scalar_dtype)
        lower = np.array([[0, 0], [value, 0]], dtype=scalar_dtype)
        diagonal = np.array([[value, 0], [0, 0]], dtype=scalar_dtype)
        assert upper[0, 1] != 0  # Confirm the test value survived storage.
        assert _call_preserving(upper) is False
        assert _call_preserving(lower) is True
        assert _call_preserving(diagonal) is True


@pytest.mark.parametrize(
    "zero", [-0.0, complex(-0.0, 0.0), complex(0.0, -0.0),
             complex(-0.0, -0.0)],
)
def test_signed_zeros_are_zero_and_preserved(zero: complex) -> None:
    A = np.array([[0, zero], [3, -0.0]])
    assert _call_preserving(A) is True


@pytest.mark.parametrize(
    "A",
    [
        pytest.param(
            np.array([[2**64 - 1, 0], [2**64 - 1, 0]], dtype="u8"),
            id="uint64-maximum",
        ),
        pytest.param(
            np.array([[complex(1e308, 1e308), 0], [1e308, -1e308j]]),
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
    ("dtype", "bad"),
    [
        pytest.param("f4", np.nan, id="float32-nan"),
        pytest.param("f8", np.inf, id="float64-positive-inf"),
        pytest.param("f8", -np.inf, id="float64-negative-inf"),
        pytest.param("c8", complex(np.nan, 0), id="complex-real-nan"),
        pytest.param("c16", complex(0, np.nan), id="complex-imaginary-nan"),
        pytest.param("c16", complex(np.inf, 0), id="complex-real-inf"),
        pytest.param("c8", complex(0, -np.inf), id="complex-imaginary-inf"),
    ],
)
@pytest.mark.parametrize(
    "region", ["upper", "diagonal", "lower", "late-invalid", "1x1"],
)
def test_nonfinite_anywhere_raises_before_recognition(
    dtype: str, bad: complex, region: str,
) -> None:
    if region == "1x1":
        A = np.array([[bad]], dtype=dtype)
    else:
        A = np.array([[1, 0, 0], [2, 4, 0], [3, 5, 6]], dtype=dtype)
        positions = {
            "upper": (0, 2), "diagonal": (1, 1), "lower": (2, 0),
            "late-invalid": (2, 2),
        }
        if region == "late-invalid":
            # A valid-domain answer would already be False at (0, 1).
            A[0, 1] = 7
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
@pytest.mark.parametrize("outcome", ["true", "false", "error"])
def test_views_layouts_and_backing_preservation(
    layout: str, read_only: bool, outcome: str,
) -> None:
    lower = np.array([[0, 0, 0], [2, -4, 0], [3, 5, 0]], dtype="f8")
    if outcome == "false":
        lower[0, 2] = 1
    elif outcome == "error":
        lower[0, 1] = 1
        lower[2, 2] = np.nan

    if layout == "fortran":
        base = np.asfortranarray(lower)
        A = base.view()
    elif layout == "strided":
        base = np.full((6, 6), 17.0)
        A = base[::2, ::2]
        A[:] = lower
    else:
        base = lower[::-1, ::-1].copy()
        A = base[::-1, ::-1]
    A.flags.writeable = not read_only
    before_base = _snapshot(base)
    if outcome == "error":
        with pytest.raises(ValueError):
            _call_preserving(A)
    else:
        assert _call_preserving(A) is (outcome == "true")
    assert _snapshot(base) == before_base
