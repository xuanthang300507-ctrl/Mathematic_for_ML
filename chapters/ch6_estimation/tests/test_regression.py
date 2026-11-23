import numpy as np
import pytest

from chapters.ch6_estimation.src.regression import (
    inverse_gj, ols_line, ols_normal, polynomial_design,
    ols_gradient, regression_map,
)


@pytest.mark.parametrize("n", [1, 2, 5])
def test_inverse_oracle(n):
    a = np.random.default_rng(n).normal(size=(n, n)) + n*np.eye(n)
    before = a.copy()
    inverse = inverse_gj(a)
    np.testing.assert_allclose(inverse, np.linalg.inv(a), rtol=1e-8, atol=1e-10)
    np.testing.assert_allclose(a@inverse, np.eye(n), atol=1e-10)
    np.testing.assert_array_equal(a, before)


def test_pivot_and_scale():
    np.testing.assert_allclose(inverse_gj([[0, 1], [1, 0]]), [[0, 1], [1, 0]])
    np.testing.assert_allclose(inverse_gj(1e-20*np.eye(2)), 1e20*np.eye(2))
    with pytest.raises(ValueError):
        inverse_gj(np.diag([1., 1e-20]))


def test_ols_analytical():
    x = np.arange(4.)
    y = 1+2*x
    np.testing.assert_allclose(ols_line(x, y), [1, 2], atol=1e-12)
    np.testing.assert_allclose(ols_normal(polynomial_design(x, 1), y), [1, 2])
    np.testing.assert_allclose(ols_line(x, y)[::-1], np.polyfit(x, y, 1))


@pytest.mark.parametrize("degree", [0, 1, 3])
def test_polynomial_ols(degree):
    x = np.linspace(-1, 1, 40)
    design = polynomial_design(x, degree)
    np.testing.assert_allclose(design, np.vander(x, degree+1, increasing=True))
    y = np.sin(x)
    np.testing.assert_allclose(ols_normal(design, y),
                               np.linalg.lstsq(design, y, rcond=None)[0], atol=1e-10)


def test_multivariable_gradient_and_residual():
    rng = np.random.default_rng(44)
    design = np.column_stack([np.ones(50), rng.normal(size=(50, 3))])
    y = rng.normal(size=50)
    w = ols_normal(design, y)
    np.testing.assert_allclose(w, np.linalg.lstsq(design, y, rcond=None)[0], atol=1e-10)
    np.testing.assert_allclose(design.T@(design@w-y), 0, atol=1e-10)
    point = np.array([.3, -.2, .4, .1])
    numerical = np.empty(4)
    for i in range(4):
        d = np.eye(4)[i]*1e-5
        numerical[i] = (np.mean((design@(point+d)-y)**2)
                        - np.mean((design@(point-d)-y)**2))/(2e-5)
    np.testing.assert_allclose(ols_gradient(design, y, point), numerical,
                               rtol=1e-6, atol=1e-8)


def test_regression_map_oracle():
    x = polynomial_design([-2, -1, 0, 1, 2], 1)
    y = np.array([-2.8, -1.1, 1.2, 2.9, 5.1])
    actual = regression_map(x, y)
    np.testing.assert_allclose(actual, np.linalg.solve(x.T@x+.5*np.eye(2), x.T@y))
    # sum(y)=5.3, sum(x*y)=5.6+1.1+0+2.9+10.2=19.8; sum(x²)=10.
    np.testing.assert_allclose(ols_normal(x, y), [1.06, 1.98])
    np.testing.assert_allclose(actual, [5.3/5.5, 19.8/10.5])


@pytest.mark.parametrize("call", [lambda: inverse_gj([[1, 2]]),
    lambda: inverse_gj([[1, 2], [2, 4]]), lambda: ols_line([1, 1], [2, 3]),
    lambda: ols_line([1, 2], [1]), lambda: ols_normal([[1, 1]], [1]),
    lambda: ols_normal([[1], [2]], [1]), lambda: ols_gradient([[1]], [2], [1, 2]),
    lambda: polynomial_design([1], -1), lambda: polynomial_design([1], 1.5),
    lambda: regression_map([[1]], [2], sigma2=0),
    lambda: regression_map([[1]], [2], tau2=np.inf)])
def test_invalid_regression(call):
    with pytest.raises(ValueError):
        call()
