"""Independent inverse oracles, pivoting, validation and input preservation."""

import numpy as np
import pytest

from chapters.ch1_linear_algebra.src.matrix_inverse_gauss_jordan import (
    matrix_inverse_gauss_jordan,
)


@pytest.mark.parametrize("a, expected", [
    ([[4, 7], [2, 6]], [[.6, -.7], [-.2, .4]]),
    ([[0, 1], [1, 0]], [[0, 1], [1, 0]]),
    ([[4]], [[.25]]),
    ([[1j]], [[-1j]]),
])
def test_analytical_inverse(a, expected):
    matrix = np.array(a)
    before = matrix.copy()
    result = matrix_inverse_gauss_jordan(matrix)
    np.testing.assert_allclose(result, expected, atol=1e-14)
    np.testing.assert_array_equal(matrix, before)
    assert not np.shares_memory(result, matrix)


@pytest.mark.parametrize("dtype", [np.int64, np.float32, np.float64, np.complex128])
@pytest.mark.parametrize("n", [1, 3, 6])
def test_numpy_oracle_and_both_residuals(dtype, n):
    rng = np.random.default_rng(n)
    a = rng.integers(-3, 4, size=(n, n)).astype(dtype) + 10*n*np.eye(n, dtype=dtype)
    if np.issubdtype(dtype, np.complexfloating):
        a += 1j*rng.normal(size=(n, n))
    before = a.copy()
    a.flags.writeable = False
    result = matrix_inverse_gauss_jordan(a)
    np.testing.assert_allclose(result, np.linalg.inv(a.astype(result.dtype)),
                               rtol=1e-12, atol=1e-14)
    np.testing.assert_allclose(a @ result, np.eye(n), atol=1e-12)
    np.testing.assert_allclose(result @ a, np.eye(n), atol=1e-12)
    np.testing.assert_array_equal(a, before)
    assert result.dtype == (np.complex128 if np.iscomplexobj(a) else np.float64)


@pytest.mark.parametrize("scale", [1e-20, 1., 1e20])
def test_scale_and_noncontiguous_input(scale):
    base = scale*np.array([[0., 2.], [4., 1.]])
    before = base.copy()
    a = base.T
    result = matrix_inverse_gauss_jordan(a)
    np.testing.assert_allclose(result, np.linalg.inv(a), rtol=1e-12, atol=0)
    np.testing.assert_array_equal(base, before)


@pytest.mark.parametrize("a", [
    np.zeros((2, 2)), np.array([[1., 2.], [2., 4.]]),
    np.diag([1., 1e-20]), np.array([[np.nan]]), np.array([[np.inf]]),
    np.empty((0, 0)), np.ones((2, 3)), np.ones(2), np.array(1.),
])
def test_invalid_or_singular_preserves_input(a):
    before = a.copy()
    with pytest.raises(ValueError):
        matrix_inverse_gauss_jordan(a)
    np.testing.assert_array_equal(a, before)


@pytest.mark.parametrize("a", [
    [[1.]], np.array([[True]]), np.array([["1"]]), np.array([[1]], dtype=object),
])
def test_unsupported_representation(a):
    with pytest.raises(TypeError):
        matrix_inverse_gauss_jordan(a)


def test_overflow_preserves_input():
    a = np.array([[np.nextafter(0., 1.)]])
    before = a.copy()
    with pytest.raises(ValueError, match="floating-point range"):
        matrix_inverse_gauss_jordan(a)
    np.testing.assert_array_equal(a, before)
