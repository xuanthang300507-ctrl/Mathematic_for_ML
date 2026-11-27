"""Chapter 3 reuse and independent checks of SSE/MSE/Gaussian scaling."""

from unittest.mock import patch

import numpy as np
import pytest

from chapters.ch3_matrix_calculus.src import chapter3_matrix_calculus as ch3
from chapters.ch5_optimization.optim import descent as ch5
from chapters.ch6_estimation.src.regression import ols_gradient, regression_gradient_descent


def central_gradient(f, w):
    step = 1e-5
    return np.array([(f(w+step*e)-f(w-step*e))/(2*step) for e in np.eye(w.size)])


@pytest.mark.parametrize("n", [1, 5, 13])
def test_calls_ch3_and_converts_sse_to_mse(n):
    rng = np.random.default_rng(n)
    x, y, w = rng.normal(size=(n, 3)), rng.normal(size=n), np.array([.3, -.4, .7])
    originals = [a.copy() for a in (x, y, w)]
    for a in (x, y, w):
        a.flags.writeable = False
    with patch.object(ch3, "linear_regression_gradient",
                      wraps=ch3.linear_regression_gradient) as backend:
        actual = ols_gradient(x, y, w)
    backend.assert_called_once()
    for argument, expected in zip(backend.call_args.args, (x, y, w)):
        np.testing.assert_array_equal(argument, expected)
    sse = lambda v: float(np.sum((x @ v-y)**2))
    np.testing.assert_allclose(n*actual, central_gradient(sse, w), rtol=1e-6, atol=1e-8)
    np.testing.assert_allclose(actual, central_gradient(lambda v: sse(v)/n, w),
                               rtol=1e-6, atol=1e-8)
    for a, before in zip((x, y, w), originals):
        np.testing.assert_array_equal(a, before)


def test_repeating_samples_keeps_mse_gradient():
    x, y, w = [[1, -1], [1, 2]], [2, -3], [.4, -.2]
    expected = ols_gradient(x, y, w)
    np.testing.assert_allclose(ols_gradient(np.tile(x, (4, 1)), np.tile(y, 4), w), expected)


@pytest.mark.parametrize("sigma2,tau2", [(1., None), (4., None), (1., 2.), (4., 3.)])
def test_gd_reuses_ch3_and_matches_gaussian_objective(sigma2, tau2):
    x = np.column_stack([np.ones(5), [-2., -1., 0., 1., 2.]])
    y, initial = np.array([-2.8, -1.1, 1.2, 2.9, 5.1]), np.array([.3, -.1])
    with patch.object(ch3, "linear_regression_gradient",
                      wraps=ch3.linear_regression_gradient) as backend, \
         patch.object(ch5, "gradient_descent_backtracking",
                      wraps=ch5.gradient_descent_backtracking) as optimizer:
        result = regression_gradient_descent(x, y, sigma2=sigma2, tau2=tau2, initial=initial)
    assert backend.call_count > 0
    optimizer.assert_called_once()
    objective, gradient = optimizer.call_args.args[0], optimizer.call_args.kwargs["grad"]
    penalty = 0 if tau2 is None else 1/tau2
    expected_value = (np.sum((x @ initial-y)**2)/sigma2 + penalty*np.sum(initial**2))/(2*len(y))
    assert objective(initial) == pytest.approx(expected_value)
    np.testing.assert_allclose(gradient(initial), central_gradient(objective, initial),
                               rtol=1e-6, atol=1e-8)
    expected = np.linalg.solve(x.T @ x + sigma2*penalty*np.eye(2), x.T @ y)
    assert result.converged
    np.testing.assert_allclose(result.x, expected, atol=1e-5)


@pytest.mark.parametrize("x,y,w", [([], [], []), ([[1]], [1, 2], [1]),
    ([[1]], [1], [1, 2]), ([[1j]], [1], [1]), ([[1]], [np.nan], [1]),
    ([[1]], [1], [[1]])])
def test_invalid_data_rejected_before_ch3(x, y, w):
    with patch.object(ch3, "linear_regression_gradient") as backend:
        with pytest.raises(ValueError):
            ols_gradient(x, y, w)
    backend.assert_not_called()
