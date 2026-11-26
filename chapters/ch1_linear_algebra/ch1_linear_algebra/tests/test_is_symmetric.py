"""Independent F10 answers and exact comparisons of stored scalar values.

Only the symmetric branch of each REC/PRES identifier is tested here.
REC-16 retains its mathematical oracle; the float32 illustration records
input rounding separately from the float64 test with a surviving gap.
"""

from copy import deepcopy

import numpy as np
import pytest

from chapters.ch1_linear_algebra.src.is_symmetric import is_symmetric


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
        result = is_symmetric(A)
        assert type(result) is bool
        return result
    finally:
        assert _snapshot(A) == before


@pytest.mark.parametrize(
    ("A", "expected"),
    [
        pytest.param(
            np.array([[1, -2, 3], [-2, 0, 4], [3, 4, 5]]),
            True, id="REC-09-real-symmetric",
        ),
        pytest.param(
            np.array([[1, 2], [3, 4]]), False, id="REC-10-asymmetric",
        ),
        pytest.param(
            np.array([[2, 1 + 2j], [1 - 2j, -3]]),
            False, id="REC-11-Hermitian-is-not-symmetric",
        ),
        pytest.param(
            np.array([[1j, 1 + 1j], [1 + 1j, 2]]),
            True, id="REC-12-symmetric-is-not-Hermitian",
        ),
        pytest.param(
            np.array([[2 + 1j]]), True, id="REC-14-symmetric-branch",
        ),
        pytest.param(
            np.array([[2, 1], [1, 3]]), True, id="PRES-02-F10-only",
        ),
    ],
)
def test_official_oracle_branches(A: np.ndarray, expected: bool) -> None:
    assert _call_preserving(A) is expected


@pytest.mark.parametrize(
    ("A", "expected"),
    [
        pytest.param(np.eye(4), True, id="identity"),
        pytest.param(np.zeros((3, 3)), True, id="edge-all-zero"),
        pytest.param(np.array([[0]]), True, id="edge-1x1-zero"),
        pytest.param(np.array([[-4.5]]), True, id="edge-1x1-negative"),
        pytest.param(
            np.array([[1j, 0, 0], [0, 0, 0], [0, 0, 2 - 3j]]),
            True, id="complex-diagonal-with-zero",
        ),
        pytest.param(
            np.array([[1, 2], [0, 3]]), False, id="upper-only",
        ),
        pytest.param(
            np.array([[1, 0], [2, 3]]), False, id="lower-only",
        ),
        pytest.param(
            np.array([[1j, 2j], [2j, -3j]]),
            True, id="pure-imaginary-pairs-no-conjugation",
        ),
        pytest.param(
            np.array([[1j, 2 + 3j], [2 + 4j, 0]]),
            False, id="equal-real-parts-unequal-imaginary-parts",
        ),
    ],
)
def test_fixed_additional_answers(A: np.ndarray, expected: bool) -> None:
    assert _call_preserving(A) is expected


@pytest.mark.parametrize(
    ("dtype", "expected"),
    [
        pytest.param("f8", False, id="REC-16-float64-gap-survives"),
        pytest.param("f4", True, id="REC-16-machine-float32-rounding"),
    ],
)
def test_rec16_after_checking_actual_storage(
    dtype: str, expected: bool,
) -> None:
    A = np.array([[1, 1], [1 + 1e-12, 2]], dtype=dtype)
    assert A[0, 1].item() == 1.0
    if dtype == "f8":
        assert A[1, 0].item() == 1.000000000001
        assert A[0, 1] != A[1, 0]
    else:
        assert A[1, 0].item() == 1.0
        assert A[0, 1] == A[1, 0]
    # Expected booleans are fixed from storage analysis, not from F10.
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
    A = np.array([[0, 2], [2, 3]], dtype=dtype)
    assert _call_preserving(A) is True
    A[0, 1] = 1
    assert _call_preserving(A) is False
    A[0, 1] = 2
    A[1, 0] = 4
    assert _call_preserving(A) is False


@pytest.mark.parametrize(
    "pair", [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)],
)
@pytest.mark.parametrize("side", ["upper", "lower"])
def test_each_opposing_pair_is_checked(pair: tuple, side: str) -> None:
    A = np.array([[0, 2, 3, 4], [2, 5, 6, 7],
                  [3, 6, 8, 9], [4, 7, 9, 0]])
    row, column = pair if side == "upper" else pair[::-1]
    A[row, column] = -1
    assert _call_preserving(A) is False


@pytest.mark.parametrize("dtype", ["f2", "f4", "f8", "c8", "c16"])
def test_small_stored_differences_are_not_tolerated(dtype: str) -> None:
    scalar_dtype = np.dtype(dtype)
    info = np.finfo(scalar_dtype)
    values = [info.tiny, info.smallest_subnormal]
    if scalar_dtype.kind == "c":
        values += [complex(0, float(value)) for value in values]
    for value in values:
        A = np.array([[0, value], [0, 0]], dtype=scalar_dtype)
        assert A[0, 1] != 0  # Confirm the gap survived dtype storage.
        assert _call_preserving(A) is False
        A[1, 0] = A[0, 1]
        assert _call_preserving(A) is True

    near_one = np.array([[0, 1], [1 + float(info.eps), 0]],
                        dtype=scalar_dtype)
    assert near_one[0, 1] != near_one[1, 0]
    assert _call_preserving(near_one) is False
    if scalar_dtype.kind == "c":
        imaginary_gap = np.array(
            [[0, 1 + 1j], [complex(1, 1 + float(info.eps)), 0]],
            dtype=scalar_dtype,
        )
        assert imaginary_gap[0, 1].real == imaginary_gap[1, 0].real
        assert imaginary_gap[0, 1].imag != imaginary_gap[1, 0].imag
        assert _call_preserving(imaginary_gap) is False


@pytest.mark.parametrize(
    "zero", [-0.0, complex(-0.0, 0.0), complex(0.0, -0.0),
             complex(-0.0, -0.0)],
)
def test_signed_zeros_compare_equal_and_are_preserved(zero: complex) -> None:
    A = np.array([[-0.0, zero], [0.0, 3]])
    assert _call_preserving(A) is True


@pytest.mark.parametrize(
    ("A", "expected"),
    [
        pytest.param(
            np.array([[0, -(2**63)], [2**63 - 1, 0]], dtype="i8"),
            False, id="int64-opposite-extremes",
        ),
        pytest.param(
            np.array([[0, 2**64 - 1], [2**64 - 1, 0]], dtype="u8"),
            True, id="uint64-maximum-pair",
        ),
        pytest.param(
            np.array([[0, 1e308], [-1e308, 0]]),
            False, id="float-pair-no-subtraction-overflow",
        ),
        pytest.param(
            np.array([[1j, complex(1e308, 1e308)],
                      [complex(1e308, 1e308), -1e308j]]),
            True, id="large-complex-pair-no-magnitude-overflow",
        ),
    ],
)
def test_extreme_values_need_no_arithmetic(
    A: np.ndarray, expected: bool,
) -> None:
    before_policy = np.geterr().copy()
    with np.errstate(all="raise"):
        assert _call_preserving(A) is expected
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
        A = np.array([[1, 2, 3], [2, 4, 5], [3, 5, 6]], dtype=dtype)
        positions = {
            "upper": (0, 2), "diagonal": (1, 1), "lower": (2, 0),
            "late-invalid": (2, 2),
        }
        if region == "late-invalid":
            A[0, 1] = 7  # A mismatch must not hide the later invalid data.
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
    symmetric = np.array([[0, 2, 3], [2, -4, 5], [3, 5, 0]], dtype="f8")
    if outcome == "false":
        symmetric[2, 0] = 1
    elif outcome == "error":
        symmetric[0, 1] = 1
        symmetric[2, 2] = np.nan

    if layout == "fortran":
        base = np.asfortranarray(symmetric)
        A = base.view()
    elif layout == "strided":
        base = np.full((6, 6), 17.0)
        A = base[::2, ::2]
        A[:] = symmetric
    else:
        base = symmetric[::-1, ::-1].copy()
        A = base[::-1, ::-1]
    A.flags.writeable = not read_only
    before_base = _snapshot(base)
    if outcome == "error":
        with pytest.raises(ValueError):
            _call_preserving(A)
    else:
        assert _call_preserving(A) is (outcome == "true")
    assert _snapshot(base) == before_base
