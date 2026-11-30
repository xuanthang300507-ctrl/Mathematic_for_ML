"""Independent oracles and direct evidence of Chapter 5 optimizer reuse."""

from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import numpy as np
import pytest
from scipy import stats

from chapters.ch5_optimization.optim import descent as ch5_descent
from chapters.ch6_estimation.src.optimization import (
    gradient_ascent, gradient_descent, normal_log_likelihood, normal_score,
)
from chapters.ch6_estimation.src.regression import (
    polynomial_design, regression_gradient_descent,
)


def test_clean_process_can_import_ch6_from_repository_root():
    root = Path(__file__).resolve().parents[3]
    result = subprocess.run(
        [sys.executable, "-X", "utf8", "-c",
         "from chapters.ch6_estimation.src.optimization import gradient_ascent"],
        cwd=root, capture_output=True, text=True, encoding="utf-8", check=False,
    )
    assert result.returncode == 0, result.stderr


def test_ascent_really_calls_ch5_and_preserves_trace():
    x = np.random.default_rng(8).normal(2, 1.3, 80)
    with patch.object(ch5_descent, "gradient_descent_backtracking",
                      wraps=ch5_descent.gradient_descent_backtracking) as backend:
        result = gradient_ascent(lambda p: normal_log_likelihood(x, p),
                                  lambda p: normal_score(x, p), [0., 0.],
                                  tolerance=1e-7)
    backend.assert_called_once()
    args, kwargs = backend.call_args
    initial = np.array([0., 0.])
    assert args[0](initial) == pytest.approx(-normal_log_likelihood(x, initial))
    np.testing.assert_allclose(kwargs["grad"](initial), -normal_score(x, initial))
    assert result.converged
    assert result.descent_result.method == "gd_backtracking"
    assert result.descent_result.gnorms[-1] < 1e-7
    np.testing.assert_array_equal(result.history, -result.descent_result.fs)
    np.testing.assert_array_equal(result.parameters, result.descent_result.x)
    mu, sigma = stats.norm.fit(x)
    np.testing.assert_allclose(result.parameters, [mu, np.log(sigma**2)], atol=1e-5)


@pytest.mark.parametrize("tau2", [None, 2.])
def test_regression_mle_map_gd_oracle_gradient_and_no_mutation(tau2):
    x = polynomial_design([-2, -1, 0, 1, 2], 1)
    y = np.array([-2.8, -1.1, 1.2, 2.9, 5.1])
    initial = np.array([.3, -.1])
    before = [a.copy() for a in (x, y, initial)]
    with patch.object(ch5_descent, "gradient_descent_backtracking",
                      wraps=ch5_descent.gradient_descent_backtracking) as backend:
        result = regression_gradient_descent(x, y, tau2=tau2, initial=initial)
    backend.assert_called_once()
    f, grad = backend.call_args.args[0], backend.call_args.kwargs["grad"]
    numerical = [(f(initial+e*1e-5)-f(initial-e*1e-5))/2e-5 for e in np.eye(2)]
    np.testing.assert_allclose(grad(initial), numerical, rtol=1e-6, atol=1e-8)
    expected = (np.linalg.lstsq(x, y, rcond=None)[0] if tau2 is None else
                np.linalg.solve(x.T@x+.5*np.eye(2), x.T@y))
    assert result.converged
    np.testing.assert_allclose(result.x, expected, atol=1e-5)
    assert result.gnorms[-1] < 1e-8
    assert np.all(np.diff(result.fs) <= 1e-14)
    for actual, original in zip((x, y, initial), before):
        np.testing.assert_array_equal(actual, original)
    # Every accepted move must satisfy the Chapter 5 Armijo inequality.
    for point, next_point, value, next_value in zip(
            result.xs[:-1], result.xs[1:], result.fs[:-1], result.fs[1:]):
        g = grad(point)
        alpha = -np.dot(next_point-point, g)/np.dot(g, g)
        assert next_value <= value-1e-4*alpha*np.dot(g, g)+1e-14


@pytest.mark.parametrize("sigma2,tau2", [(4., None), (4., 3.)])
def test_regression_other_variances(sigma2, tau2):
    rng = np.random.default_rng(6)
    x, y = rng.normal(size=(30, 3)), rng.normal(size=30)
    result = regression_gradient_descent(x, y, sigma2=sigma2, tau2=tau2)
    penalty = 0 if tau2 is None else sigma2/tau2
    expected = np.linalg.solve(x.T@x+penalty*np.eye(3), x.T@y)
    assert result.converged
    np.testing.assert_allclose(result.x, expected, atol=1e-5)


@pytest.mark.parametrize("kwargs", [dict(sigma2=0), dict(sigma2=np.nan),
    dict(tau2=0), dict(tau2=np.inf), dict(initial=[0, 0, 0]),
    dict(tolerance=0), dict(max_iterations=0)])
def test_invalid_regression_gd(kwargs):
    with pytest.raises(ValueError):
        regression_gradient_descent([[1, 0], [1, 1]], [1, 2], **kwargs)


def test_optimizer_failure_initial_stop_and_overflow():
    initial = np.array([1.])
    stationary = gradient_descent(lambda p: float((p[0]-1)**2),
                                  lambda p: 2*(p-1), initial)
    assert stationary.converged and stationary.iters == 0
    impossible = gradient_ascent(lambda p: 0., lambda p: np.ones(1), initial)
    assert not impossible.converged and impossible.iterations == 0
    np.testing.assert_array_equal(impossible.parameters, initial)
    assert "Armijo" in impossible.descent_result.message

    def objective(p):
        return float(p[0]**2) if abs(p[0]) < 10 else np.inf

    result = gradient_descent(objective, lambda p: 2*p, [1.], step=100.)
    assert result.converged
    assert np.all(np.isfinite(result.fs))
    with pytest.raises(ValueError):
        gradient_descent(lambda p: [1.], lambda p: p, [1.])
    with pytest.raises(ValueError):
        gradient_descent(lambda p: 1., lambda p: np.ones(2), [1.])


@pytest.mark.parametrize("distribution", ["binomial", "exponential"])
def test_extra_mle_distributions_with_reused_ascent(distribution):
    if distribution == "binomial":
        x, trials = np.array([2, 4, 3]), 5
        success = x.mean()
        objective = lambda p: success*p[0]-trials*np.logaddexp(0., p[0])
        score = lambda p: np.array([success-trials/(1+np.exp(-p[0]))])
        expected = np.log(.6/.4)
    else:
        objective = lambda p: p[0]-2*np.exp(p[0])
        score = lambda p: np.array([1-2*np.exp(p[0])])
        expected = np.log(.5)
    result = gradient_ascent(objective, score, [0.], tolerance=1e-7)
    assert result.converged
    assert result.parameters[0] == pytest.approx(expected, abs=1e-5)
