"""Independent F11 answers, diagonal checks, and F10/F11 distinctions.

Only the Hermitian branch of each REC/PRES identifier is claimed here.
Expected booleans are fixed from the mathematical conditions. F10 is
used in supplemental comparisons, never to generate F11 oracle answers.
"""

from copy import deepcopy

import numpy as np
import pytest

from chapters.ch1_linear_algebra.src.is_hermitian import is_hermitian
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
        result = is_hermitian(A)
        assert type(result) is bool
        return result
    finally:
        assert _snapshot(A) == before


@pytest.mark.parametrize(
    ("A", "expected"),
    [
        pytest.param(
            np.array([[1, -2, 3], [-2, 0, 4], [3, 4, 5]]),
            True, id="REC-09-real-Hermitian",
        ),
        pytest.param(
            np.array([[1, 2], [3, 4]]), False, id="REC-10-real-asymmetric",
        ),
        pytest.param(
            np.array([[2, 1 + 2j], [1 - 2j, -3]]),
            True, id="REC-11-Hermitian-not-symmetric",
        ),
        pytest.param(
            np.array([[1j, 1 + 1j], [1 + 1j, 2]]),
            False, id="REC-12-symmetric-not-Hermitian",
        ),
        pytest.param(
            np.array([[2 + 1j, 1 + 2j], [1 - 2j, 3]]),
            False, id="REC-13-nonreal-diagonal",
        ),
        pytest.param(
            np.array([[2 + 1j]]), False, id="REC-14-nonreal-1x1",
        ),
        pytest.param(
            np.array([[2, 1], [1, 3]]), True, id="PRES-02-F11-only",
        ),
    ],
)
def test_official_oracle_branches(A: np.ndarray, expected: bool) -> None:
    assert _call_preserving(A) is expected


@pytest.mark.parametrize(
    ("A", "expected"),
    [
        pytest.param(np.eye(4), True, id="identity"),
        pytest.param(np.zeros((3, 3), dtype="c16"), True,
                     id="edge-all-zero-complex"),
        pytest.param(np.array([[0]]), True, id="edge-1x1-zero"),
        pytest.param(np.array([[-4.5]]), True, id="edge-1x1-real"),
        pytest.param(np.array([[3 + 0j]]), True, id="edge-1x1-complex-real"),
        pytest.param(np.array([[1j]]), False, id="edge-1x1-imaginary"),
        pytest.param(np.array([[0, 0], [0, -2]], dtype="c8"), True,
                     id="complex-storage-real-diagonal"),
        pytest.param(np.array([[0, 0], [0, -2j]]), False,
                     id="complex-diagonal-not-Hermitian"),
        pytest.param(np.array([[0, 2j], [-2j, 0]]), True,
                     id="pure-imaginary-conjugate-pair"),
        pytest.param(np.array([[0, 2j], [2j, 0]]), False,
                     id="equal-imaginary-pair-not-conjugates"),
        pytest.param(np.array([[1, 2 + 3j], [4 - 3j, 2]]), False,
                     id="opposite-imaginary-but-unequal-real-parts"),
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
def test_each_conjugate_pair_is_checked(pair: tuple, side: str) -> None:
    A = np.array([[0, 1 + 2j, 3, 4j], [1 - 2j, 2, -5j, 6],
                  [3, 5j, -3, 7 + 1j], [-4j, 6, 7 - 1j, 0]])
    row, column = pair if side == "upper" else pair[::-1]
    A[row, column] = 8 + 9j
    assert _call_preserving(A) is False


@pytest.mark.parametrize("index", [0, 1, 2, 3])
def test_each_diagonal_position_must_be_real(index: int) -> None:
    A = np.eye(4, dtype="c16")
    A[index, index] = 2 + 1j
    assert _call_preserving(A) is False


@pytest.mark.parametrize("dtype", ["c8", "c16"])
def test_tiny_and_subnormal_diagonal_and_conjugate_pairs(dtype: str) -> None:
    info = np.finfo(dtype)
    for value in [info.tiny, info.smallest_subnormal]:
        tiny = float(value)
        assert tiny != 0
        for size in [1, 3]:
            for index in range(size):
                A = np.zeros((size, size), dtype=dtype)
                A[index, index] = complex(0, tiny)
                assert A[index, index].imag != 0
                assert _call_preserving(A) is False

        A = np.array([[tiny, complex(0, tiny)],
                      [complex(0, -tiny), 0]], dtype=dtype)
        assert A[0, 1].imag != 0 and A[1, 0].imag != 0
        assert _call_preserving(A) is True
        A[1, 0] = complex(0, tiny)
        assert _call_preserving(A) is False

    # A stored one-ULP mismatch must not be hidden by a tolerance.
    near = np.array([[0, 1 + 1j],
                     [complex(1, -(1 + float(info.eps))), 0]], dtype=dtype)
    assert near[0, 1].imag != -near[1, 0].imag
    assert _call_preserving(near) is False


@pytest.mark.parametrize(
    "zero", [-0.0, complex(-0.0, 0.0), complex(0.0, -0.0),
             complex(-0.0, -0.0)],
)
def test_signed_zeros_and_scalar_conjugation_preserve_input(
    zero: complex,
) -> None:
    A = np.array([[zero, zero], [0.0, complex(3, -0.0)]])
    assert _call_preserving(A) is True


@pytest.mark.parametrize(
    ("A", "expected"),
    [
        pytest.param(
            np.array([[0, -(2**63)], [-(2**63), 0]], dtype="i8"),
            True, id="int64-minimum-conjugation-is-identity",
        ),
        pytest.param(
            np.array([[0, 2**64 - 1], [2**64 - 1, 0]], dtype="u8"),
            True, id="uint64-maximum-conjugation-is-identity",
        ),
        pytest.param(
            np.array([[0, 1e308], [-1e308, 0]]),
            False, id="float-pair-no-subtraction-overflow",
        ),
        pytest.param(
            np.array([[2, complex(1e308, 1e308)],
                      [complex(1e308, -1e308), -1e308]]),
            True, id="large-complex-conjugates-no-magnitude-overflow",
        ),
    ],
)
def test_extreme_values_need_no_subtraction_or_magnitude(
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
            A[0, 1] = 7  # A bad pair must not hide later nonfinite data.
        A[positions[region]] = bad
    with pytest.raises(ValueError):
        _call_preserving(A)


@pytest.mark.parametrize("bad", [np.nan, complex(0, np.inf)])
def test_bad_diagonal_does_not_hide_later_nonfinite_data(
    bad: complex,
) -> None:
    A = np.array([[1j, 0], [0, bad]], dtype="c16")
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
    hermitian = np.array([[0, 1j, 2], [-1j, -4, 3j], [2, -3j, 0]])
    if outcome == "false":
        hermitian[2, 2] = 1j
    elif outcome == "error":
        hermitian[0, 0] = 1j
        hermitian[2, 2] = np.nan

    if layout == "fortran":
        base = np.asfortranarray(hermitian)
        A = base.view()
    elif layout == "strided":
        base = np.full((6, 6), 17 + 2j)
        A = base[::2, ::2]
        A[:] = hermitian
    else:
        base = hermitian[::-1, ::-1].copy()
        A = base[::-1, ::-1]
    A.flags.writeable = not read_only
    before_base = _snapshot(base)
    if outcome == "error":
        with pytest.raises(ValueError):
            _call_preserving(A)
    else:
        assert _call_preserving(A) is (outcome == "true")
    assert _snapshot(base) == before_base


@pytest.mark.parametrize("dtype", ["i1", "i8", "u8", "f2", "f4", "f8",
                                   ">f8"])
@pytest.mark.parametrize("pattern", ["symmetric", "upper", "lower", "zero"])
def test_real_consistency_with_f10_has_independent_expected(
    dtype: str, pattern: str,
) -> None:
    if pattern == "zero":
        A = np.zeros((3, 3), dtype=dtype)
    else:
        A = np.array([[0, 2, 3], [2, 4, 5], [3, 5, 0]], dtype=dtype)
        if pattern == "upper":
            A[0, 2] = 7
        elif pattern == "lower":
            A[2, 0] = 7
    expected = pattern in ("symmetric", "zero")
    hermitian = _call_preserving(A)
    assert hermitian is expected
    before = _snapshot(A)
    try:
        symmetric = is_symmetric(A)
        assert type(symmetric) is bool
        assert symmetric is expected
        assert hermitian is symmetric
    finally:
        assert _snapshot(A) == before


@pytest.mark.parametrize(
    ("A", "expected_symmetric", "expected_hermitian"),
    [
        pytest.param(np.array([[2, 1 + 2j], [1 - 2j, -3]]), False, True,
                     id="REC-11-independent-pair"),
        pytest.param(np.array([[1j, 1 + 1j], [1 + 1j, 2]]), True, False,
                     id="REC-12-independent-pair"),
        pytest.param(np.array([[2 + 1j]]), True, False,
                     id="REC-14-independent-pair"),
        pytest.param(np.array([[1j, 0], [0, 2]]), True, False,
                     id="complex-diagonal-independent-pair"),
    ],
)
def test_complex_distinction_from_f10_with_fixed_answers(
    A: np.ndarray, expected_symmetric: bool, expected_hermitian: bool,
) -> None:
    assert _call_preserving(A) is expected_hermitian
    before = _snapshot(A)
    try:
        symmetric = is_symmetric(A)
        assert type(symmetric) is bool
        assert symmetric is expected_symmetric
    finally:
        assert _snapshot(A) == before
