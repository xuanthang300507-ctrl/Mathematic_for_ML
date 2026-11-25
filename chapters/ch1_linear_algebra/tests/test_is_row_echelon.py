"""Independent fixed F06 answers, exact-zero policy and domain validation.

Official IDs REC-07/REC-15/PRES-02 cover only the F06 branch. Expected
booleans come from the stated leading columns/zero rows, not from rank
or a function that first transforms the matrix to echelon form.
"""

from copy import deepcopy

import numpy as np
import pytest

from chapters.ch1_linear_algebra.src.is_row_echelon import is_row_echelon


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
        result = is_row_echelon(A)
        assert type(result) is bool
        return result
    finally:
        assert _snapshot(A) == before


@pytest.mark.parametrize(
    ("A", "expected"),
    [
        pytest.param(
            np.array([[2, 3, 1, 0], [0, 0, -4, 5], [0, 0, 0, 0]]),
            True, id="REC-01-nonunit-pivots-skip-column",
        ),
        pytest.param(
            np.array([[1, 0], [0, 0], [0, 1]]),
            False, id="REC-02-zero-row-in-middle",
        ),
        pytest.param(
            np.array([[1, 2, 0], [2, 0, 1]]),
            False, id="REC-03-same-leading-column",
        ),
        pytest.param(
            np.array([[0, 0, 0], [0, 0, 0]]),
            True, id="REC-04-zero-rectangular",
        ),
        pytest.param(
            np.array([[0, 0, 0], [0, -2, 0], [0, 0, 3]]),
            False, id="REC-07-echelon-branch-only",
        ),
        pytest.param(
            np.array([[1, 0, 0], [0, 1, 0]]),
            True, id="REC-15-echelon-branch-only",
        ),
        pytest.param(
            np.array([[2, 1], [1, 3]]),
            False, id="PRES-02-F06-only",
        ),
        pytest.param(
            np.array([[0, 1, 0], [1, 0, 0]]),
            False, id="extra-pivot-moves-left",
        ),
        pytest.param(
            np.array([[1, 0, 2], [0, 3, 4], [0, 5, 6]]),
            False, id="extra-nonzero-below-second-pivot",
        ),
        pytest.param(
            np.eye(3, dtype=np.int64), True, id="extra-square-identity",
        ),
        pytest.param(
            np.array([[1, 2], [0, -3]]),
            True, id="extra-ref-not-reduced-ref",
        ),
        pytest.param(np.array([[0]]), True, id="extra-edge-1x1-zero"),
        pytest.param(np.array([[2 + 3j]]), True, id="extra-edge-1x1-complex"),
        pytest.param(
            np.array([[0, 0, 3, 0]]), True, id="extra-edge-single-row",
        ),
        pytest.param(
            np.array([[0, 0, 0]]), True, id="extra-edge-zero-row",
        ),
        pytest.param(
            np.array([[3], [0], [0]]), True, id="extra-edge-column-valid",
        ),
        pytest.param(
            np.array([[0], [3], [0]]), False, id="extra-column-zero-first",
        ),
        pytest.param(
            np.array([[3], [2], [0]]), False, id="extra-column-two-pivots",
        ),
        pytest.param(
            np.array([[1, 0], [0, 2], [0, 0], [0, 0]]),
            True, id="extra-tall-zero-rows-last",
        ),
        pytest.param(
            np.zeros((5, 2)), True, id="extra-tall-all-zero",
        ),
        pytest.param(
            np.array([[1j, 2 + 3j, 0], [0, 0, -2j], [0, 0, 0]]),
            True, id="extra-pure-imaginary-pivots",
        ),
        pytest.param(
            np.array([[0, 1j, 1], [2j, 0, 1]]),
            False, id="extra-complex-pivot-moves-left",
        ),
    ],
)
def test_fixed_mathematical_oracles(A, expected):
    assert _call_preserving(A) is expected


@pytest.mark.parametrize(
    "dtype",
    [
        np.int8, np.int64, np.uint8, np.uint64,
        np.float16, np.float32, np.float64, np.longdouble,
        np.complex64, np.complex128, np.clongdouble,
        np.dtype(">i4"), np.dtype(">f8"), np.dtype(">c16"),
    ],
)
def test_supported_dtypes_without_conversion(dtype):
    valid = np.array([[2, 3, 1, 0], [0, 0, 4, 5], [0, 0, 0, 0]], dtype=dtype)
    invalid = np.array([[1, 2], [1, 3]], dtype=dtype)

    assert _call_preserving(valid) is True
    assert _call_preserving(invalid) is False


@pytest.mark.parametrize(
    "dtype", [np.float16, np.float32, np.float64, np.complex64, np.complex128]
)
def test_tiny_subnormal_is_nonzero_for_rows_pivots_and_below(dtype):
    real_dtype = np.empty((), dtype=dtype).real.dtype
    tiny = np.finfo(real_dtype).smallest_subnormal
    value = complex(0, float(tiny)) if np.dtype(dtype).kind == "c" else tiny
    valid = np.array([[value, 1], [0, 1]], dtype=dtype)
    below = np.array([[1, 0], [value, 1]], dtype=dtype)
    after_zero_row = np.array([[0, 0], [0, value]], dtype=dtype)
    assert valid[0, 0] != 0

    with np.errstate(over="raise", under="raise", invalid="raise"):
        before = np.geterr()
        assert _call_preserving(valid) is True
        assert _call_preserving(below) is False
        assert _call_preserving(after_zero_row) is False
        assert np.geterr() == before


def test_signed_real_and_complex_zeros_are_zero():
    real = np.array([[0.0, -0.0], [-0.0, 0.0]])
    complex_matrix = np.empty((2, 2), dtype=np.complex128)
    complex_matrix.real = real
    complex_matrix.imag = [[-0.0, 0.0], [0.0, -0.0]]

    assert _call_preserving(real) is True
    assert _call_preserving(complex_matrix) is True


def test_large_unsigned_values_do_not_require_float_conversion():
    valid = np.array([[2**64 - 1, 2**63 + 1], [0, 1]], dtype=np.uint64)
    invalid = np.array([[0, 0], [2**64 - 1, 0]], dtype=np.uint64)

    assert _call_preserving(valid) is True
    assert _call_preserving(invalid) is False


def test_large_finite_complex_does_not_need_an_overflowing_magnitude():
    maximum = np.finfo(np.float64).max
    A = np.array([[complex(maximum, maximum), 1], [0, 1]])

    with np.errstate(over="raise", invalid="raise", under="raise"):
        assert _call_preserving(A) is True


@pytest.mark.parametrize(
    "bad_value",
    [
        np.nan, np.inf, -np.inf,
        complex(np.nan, 2), complex(3, np.nan),
        complex(np.inf, 4), complex(5, -np.inf),
    ],
)
@pytest.mark.parametrize(
    "layout", ["after-first-pivot", "after-zero-row", "after-earlier-failure"]
)
def test_nonfinite_anywhere_raises_before_boolean_conclusion(
    bad_value, layout
):
    dtype = np.complex128 if isinstance(bad_value, complex) else np.float64
    if layout == "after-first-pivot":
        A = np.eye(3, dtype=dtype)
        A[0, 2] = bad_value
    elif layout == "after-zero-row":
        A = np.zeros((3, 3), dtype=dtype)
        A[0, 0] = 1
        A[2, 2] = bad_value
    else:
        A = np.array([[1, 0, 0], [1, 0, 0], [0, 0, 0]], dtype=dtype)
        A[2, 2] = bad_value

    with pytest.raises(ValueError):
        _call_preserving(A)


@pytest.mark.parametrize(
    "scales", [[2, -1, 3], [1j, -2j, 1 + 1j], [-1, 4, -2]]
)
def test_nonzero_row_scaling_keeps_known_classification(scales):
    """Small nonzero scales preserve exact leading positions and zero rows."""
    valid = np.array([[2, 3, 1, 0], [0, 0, -4, 5], [0, 0, 0, 0]])
    invalid = np.array([[1, 2, 0], [2, 0, 1]])
    scaled_valid = np.multiply(valid, np.array(scales)[:, None])
    scaled_invalid = np.multiply(invalid, np.array(scales[:2])[:, None])

    assert _call_preserving(scaled_valid) is True
    assert _call_preserving(scaled_invalid) is False


@pytest.mark.parametrize(
    ("A", "error"),
    [
        pytest.param([[1, 2], [3, 4]], TypeError, id="list"),
        pytest.param(((1, 2), (3, 4)), TypeError, id="tuple"),
        pytest.param([[1, 2], [3]], TypeError, id="ragged-list"),
        pytest.param(None, TypeError, id="none"),
        pytest.param(3, TypeError, id="scalar"),
        pytest.param(np.array(3), ValueError, id="0-D"),
        pytest.param(np.array([1, 2]), ValueError, id="1-D"),
        pytest.param(np.ones((1, 2, 2)), ValueError, id="3-D"),
        pytest.param(np.empty((0, 0)), ValueError, id="empty-both"),
        pytest.param(np.empty((0, 2)), ValueError, id="empty-rows"),
        pytest.param(np.empty((2, 0)), ValueError, id="empty-columns"),
        pytest.param(np.zeros((2, 2), dtype=bool), TypeError, id="bool"),
        pytest.param(np.full((2, 2), "0"), TypeError, id="string"),
        pytest.param(np.full((2, 2), b"0"), TypeError, id="bytes"),
        pytest.param(np.zeros((2, 2), dtype=object), TypeError, id="object"),
        pytest.param(
            np.full((2, 2), "2026-11-24", dtype="datetime64[D]"),
            TypeError, id="datetime",
        ),
        pytest.param(
            np.zeros((2, 2), dtype="timedelta64[D]"), TypeError, id="timedelta"
        ),
    ],
)
def test_invalid_representation_dtype_and_dimensions(A, error):
    with pytest.raises(error):
        _call_preserving(A)


@pytest.mark.parametrize("layout", ["reversed-real", "reversed-complex", "F"])
def test_read_only_views_and_backing_array(layout):
    if layout == "reversed-real":
        desired = np.array([[2, 3, 1, 0], [0, 0, -4, 5], [0, 0, 0, 0]])
        base = desired[::-1, ::-1].copy()
        A = base[::-1, ::-1]
        expected = True
    elif layout == "reversed-complex":
        desired = np.array([[1j, 2, 0], [0, 0, 3j], [0, 0, 0]])
        base = desired[::-1, ::-1].copy()
        A = base[::-1, ::-1]
        expected = True
    else:
        base = np.asfortranarray([[2.0, 1.0], [1.0, 3.0]])
        A = base.view()
        expected = False
    A.setflags(write=False)
    before = _snapshot(base)

    assert _call_preserving(A) is expected
    assert _snapshot(base) == before
