"""Independent checks of the corrected public APIs, separate from raw-process tests."""

import numpy as np
import pytest

from chapters.ch1_linear_algebra.src.matrix_rank import matrix_rank, matrix_rank_raw
from chapters.ch1_linear_algebra.src.inverse_gauss_jordan import (
    inverse_gauss_jordan, inverse_gauss_jordan_raw,
)
from chapters.ch1_linear_algebra.src.inverse_adjugate import inverse_adjugate


@pytest.mark.parametrize("scale", [1e-150, 1.0, 1e150])
@pytest.mark.parametrize("phase", [1.0, 1j, 1 + 2j])
def test_false_pivot_regression_in_public_core(scale, phase):
    a = scale * phase * np.array([[0.5, 0.5], [24.5, 24.5]])
    before = a.copy()
    assert matrix_rank(a) == np.linalg.matrix_rank(a) == 1
    with pytest.raises(np.linalg.LinAlgError, match="working precision"):
        inverse_gauss_jordan(a)
    np.testing.assert_array_equal(a, before)


@pytest.mark.parametrize("n", [1, 2, 4, 6])
@pytest.mark.parametrize("seed", [3, 17, 41])
@pytest.mark.parametrize("complex_data", [False, True])
@pytest.mark.parametrize("scale", [1e-150, 1.0, 1e150])
def test_public_inverse_against_independent_library(n, seed, complex_data, scale):
    rng = np.random.default_rng(seed)
    a = rng.normal(size=(n, n)) + (n + 2) * np.eye(n)
    if complex_data:
        a = a + 1j * rng.normal(size=(n, n))
    a *= scale
    a.flags.writeable = False
    before = a.copy()
    old_policy = np.geterr().copy()
    result = inverse_gauss_jordan(a)
    assert matrix_rank(a) == n
    np.testing.assert_allclose(result, np.linalg.inv(a), rtol=1e-11, atol=0)
    np.testing.assert_allclose(a @ result, np.eye(n), rtol=0, atol=1e-12)
    np.testing.assert_allclose(result @ a, np.eye(n), rtol=0, atol=1e-12)
    assert not np.shares_memory(a, result)
    np.testing.assert_array_equal(a, before)
    assert np.geterr() == old_policy


@pytest.mark.parametrize("shape", [(3, 5), (5, 3), (7, 6)])
@pytest.mark.parametrize("seed", [2, 7, 13])
def test_rectangular_rank_with_known_factorization(shape, seed):
    rng = np.random.default_rng(seed)
    left = rng.integers(-5, 6, size=(shape[0], 2))
    right = rng.integers(-5, 6, size=(2, shape[1]))
    a = (left @ right).astype(float)
    assert np.linalg.matrix_rank(a) == 2
    assert matrix_rank(a) == 2
    assert matrix_rank(a.T) == 2


def test_numerical_rank_and_exact_integer_rank_are_distinguished():
    assert matrix_rank(np.diag([1.0, 1e-20])) == 1
    with pytest.raises(np.linalg.LinAlgError):
        inverse_gauss_jordan(np.diag([1.0, 1e-20]))
    a = np.array([[2**60, 1], [2**60, 2]], dtype=np.int64)
    assert matrix_rank(a) == 2
    result = inverse_gauss_jordan(a)
    np.testing.assert_array_equal(a.astype(object) @ result, np.eye(2, dtype=object))


def test_zero_and_nonzero_scalar_have_expected_rank():
    assert matrix_rank(np.zeros((3, 5))) == 0
    assert matrix_rank(np.array([[1e-300]])) == 1
    np.testing.assert_allclose(inverse_gauss_jordan(np.array([[1e-300]])), [[1e300]])


def test_historical_rounding_demo_remains_explicitly_accessible():
    a = np.array([[0.5, 0.5], [24.5, 24.5]])
    assert matrix_rank_raw(a) == 2
    assert np.max(np.abs(a @ inverse_gauss_jordan_raw(a) - np.eye(2))) > 1
    assert matrix_rank(a) == 1


@pytest.mark.parametrize("value, error", [
    ([[1]], TypeError), (np.array([1]), ValueError),
    (np.empty((0, 0)), ValueError), (np.array([[True]]), TypeError),
    (np.array([[np.nan]]), ValueError), (np.array([[np.inf]]), ValueError),
])
def test_public_validation_and_error_policy(value, error):
    before = np.geterr().copy()
    with pytest.raises(error):
        matrix_rank(value)
    with pytest.raises(error):
        inverse_gauss_jordan(value)
    assert np.geterr() == before


def test_rectangular_inverse_does_not_modify_input():
    a = np.ones((3, 5))
    before = a.copy()
    with pytest.raises(ValueError, match="square"):
        inverse_gauss_jordan(a)
    np.testing.assert_array_equal(a, before)


@pytest.mark.parametrize("n", [1, 2, 3, 4])
@pytest.mark.parametrize("scale", [1e-150, 1.0, 1e150])
@pytest.mark.parametrize("complex_data", [False, True])
def test_public_adjugate_against_numpy_and_gauss_jordan(n, scale, complex_data):
    rng = np.random.default_rng(n)
    a = rng.normal(size=(n, n)) + (n + 2) * np.eye(n)
    if complex_data:
        a = a + 1j * rng.normal(size=(n, n))
    a *= scale
    before = a.copy()
    result = inverse_adjugate(a)
    np.testing.assert_allclose(result, np.linalg.inv(a), rtol=1e-11, atol=0)
    np.testing.assert_allclose(a @ result, np.eye(n), rtol=0, atol=1e-12)
    np.testing.assert_allclose(result @ a, np.eye(n), rtol=0, atol=1e-12)
    np.testing.assert_array_equal(a, before)


def test_public_adjugate_rejects_spurious_float_invertibility():
    with pytest.raises(np.linalg.LinAlgError):
        inverse_adjugate(np.array([[0.5, 0.5], [24.5, 24.5]]))
    with pytest.raises(ValueError):
        inverse_adjugate(np.eye(9))


def test_exact_residual_check_does_not_accept_cancellation_in_a_float_product():
    from chapters.ch1_linear_algebra.src.numerical import verify_inverse

    a = np.array([[1.0, 1.0], [1.0, 1.000001]])
    scale = np.max(np.abs(a))
    candidate = inverse_gauss_jordan_raw(a / scale) / scale
    with pytest.raises(np.linalg.LinAlgError, match="residual"):
        verify_inverse(a, candidate)
