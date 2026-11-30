import numpy as np
import pytest
from scipy import optimize, stats

from chapters.ch6_estimation.src.estimators import (
    normal_mle, multivariate_normal_mle, categorical_mle, poisson_mle,
    exponential_mle, binomial_mle, beta_bernoulli_map,
)
from chapters.ch6_estimation.src.optimization import (
    gradient_ascent, normal_log_likelihood, normal_score,
)


def test_normal_mle_oracle_and_numerical():
    x = np.random.default_rng(9).normal(2, 1.5, 200)
    mu, variance = normal_mle(x)
    fit_mu, fit_sigma = stats.norm.fit(x)
    np.testing.assert_allclose([mu, variance], [fit_mu, fit_sigma**2])
    result = gradient_ascent(lambda p: normal_log_likelihood(x, p),
                             lambda p: normal_score(x, p), [0, 0], tolerance=1e-7)
    assert result.converged
    np.testing.assert_allclose(result.parameters, [mu, np.log(variance)], atol=1e-5)
    assert np.min(np.diff(result.history)) >= -1e-14
    scipy_result = optimize.minimize(lambda p: -normal_log_likelihood(x, p), [0, 0])
    np.testing.assert_allclose(result.parameters, scipy_result.x, atol=1e-5)


def test_normal_score_finite_difference():
    x, p = np.array([1, 2, 5, 6]), np.array([.5, .7])
    numerical = [(normal_log_likelihood(x, p+1e-5*e)
                  - normal_log_likelihood(x, p-1e-5*e))/2e-5 for e in np.eye(2)]
    np.testing.assert_allclose(normal_score(x, p), numerical, rtol=1e-6)


def test_multivariate_mle_numerical_oracle():
    rng = np.random.default_rng(25)
    x = rng.multivariate_normal([1, -1], [[2, .3], [.3, 1]], size=100)
    mean, cov = multivariate_normal_mle(x)
    np.testing.assert_allclose(mean, x.mean(axis=0))
    np.testing.assert_allclose(cov, np.cov(x, rowvar=False, ddof=0))

    # Independent numerical likelihood maximization with a Cholesky factor.
    def objective(p):
        factor = np.array([[np.exp(p[2]), 0], [p[3], np.exp(p[4])]])
        return -stats.multivariate_normal.logpdf(x, mean=p[:2], cov=factor@factor.T).mean()

    result = optimize.minimize(objective, [0, 0, 0, 0, 0], method="BFGS")
    assert result.success
    p = result.x
    factor = np.array([[np.exp(p[2]), 0], [p[3], np.exp(p[4])]])
    np.testing.assert_allclose(p[:2], mean, atol=1e-4)
    np.testing.assert_allclose(factor@factor.T, cov, atol=1e-4)

    # Cực đại cùng likelihood bằng chính backend GD Chương 5 (score sai phân).
    def score(p):
        delta = 1e-5
        return np.array([-(objective(p+delta*e)-objective(p-delta*e))/(2*delta)
                         for e in np.eye(5)])

    gd = gradient_ascent(lambda p: -objective(p), score, [0., 0., 0., 0., 0.],
                         tolerance=1e-6)
    assert gd.converged
    p = gd.parameters
    factor = np.array([[np.exp(p[2]), 0], [p[3], np.exp(p[4])]])
    np.testing.assert_allclose(p[:2], mean, atol=1e-4)
    np.testing.assert_allclose(factor@factor.T, cov, atol=1e-4)


def test_categorical_mle_and_ascent():
    labels = [0, 0, 1, 1, 1, 2, 2, 2, 2, 2]
    probability = categorical_mle(labels, 3)
    np.testing.assert_allclose(probability, [.2, .3, .5])

    def softmax(p):
        e = np.exp(p-np.max(p))
        return e/e.sum()

    result = gradient_ascent(lambda p: np.sum(probability*np.log(softmax(p))),
                             lambda p: probability-softmax(p), [0, 0, 0])
    assert result.converged
    np.testing.assert_allclose(softmax(result.parameters), probability, atol=1e-7)
    np.testing.assert_allclose(categorical_mle([1, 1], 3), [0, 1, 0])


def test_poisson_ascent_and_other_rates():
    x = np.array([0, 1, 3, 2, 4])
    rate = poisson_mle(x)
    assert rate == 2
    result = gradient_ascent(lambda p: rate*p[0]-np.exp(p[0]),
                             lambda p: np.array([rate-np.exp(p[0])]), [0.])
    assert result.converged
    assert np.exp(result.parameters[0]) == pytest.approx(rate, abs=1e-6)
    numerical = optimize.minimize_scalar(lambda r: -stats.poisson.logpmf(x, r).sum(),
                                         bounds=(.01, 10), method="bounded")
    assert numerical.x == pytest.approx(rate, abs=1e-5)
    assert binomial_mle([2, 4, 3], 5) == .6
    binomial_fit = optimize.minimize_scalar(
        lambda p: -stats.binom.logpmf([2, 4, 3], 5, p).sum(),
        bounds=(.001, .999), method="bounded")
    assert binomial_fit.x == pytest.approx(.6, abs=1e-5)
    assert exponential_mle([1, 2, 3]) == .5
    _, scale = stats.expon.fit([1, 2, 3], floc=0)
    assert exponential_mle([1, 2, 3]) == pytest.approx(1/scale)
    assert poisson_mle([0, 0]) == 0
    assert normal_mle([2, 2]) == (2, 0)
    np.testing.assert_allclose(multivariate_normal_mle([[1, 2]])[1], np.zeros((2, 2)))


@pytest.mark.parametrize("m,n,a,b,expected", [
    (3, 5, 2, 2, (4/7,)), (3, 5, 1, 1, (.6,)),
    (0, 4, 1, 1, (0.,)), (4, 4, 1, 1, (1.,)),
    (0, 0, .5, .5, (0., 1.)), (0, 0, 1, 1, (0., 1.)),
    (0, 0, .5, 2, (0.,)), (0, 0, 2, .5, (1.,)),
    (0, 0, 1, .5, (1.,)), (0, 0, .5, 1, (0.,)),
])
def test_beta_modes(m, n, a, b, expected):
    assert beta_bernoulli_map(m, n, a, b) == pytest.approx(expected)


def test_beta_grid_oracle_and_prior_vanishing():
    grid = np.linspace(.0001, .9999, 10000)
    mode = beta_bernoulli_map(3, 5, 2, 2)[0]
    assert grid[np.argmax(stats.beta.logpdf(grid, 5, 4))] == pytest.approx(mode, abs=1e-4)
    assert abs(beta_bernoulli_map(600, 1000, 4, 4)[0]-.6) < abs(
        beta_bernoulli_map(3, 5, 4, 4)[0]-.6)


@pytest.mark.parametrize("call", [lambda: normal_mle([]),
    lambda: multivariate_normal_mle([1, 2]), lambda: categorical_mle([0.5], 2),
    lambda: categorical_mle([2], 2), lambda: categorical_mle([0], 0),
    lambda: poisson_mle([-1]), lambda: poisson_mle([1.1]),
    lambda: binomial_mle([6], 5), lambda: binomial_mle([1], 0),
    lambda: exponential_mle([0, 0]), lambda: exponential_mle([-1, 2]),
    lambda: beta_bernoulli_map(2, 1), lambda: beta_bernoulli_map(0, 0, 0, 1),
    lambda: beta_bernoulli_map(0, 0, np.inf, 1),
    lambda: normal_log_likelihood([1], [0]), lambda: normal_score([1], [0])])
def test_invalid_estimators(call):
    with pytest.raises(ValueError):
        call()


def test_optimizer_convergence_and_limits():
    initial = np.array([5.])
    result = gradient_ascent(lambda p: -(p[0]-2)**2, lambda p: -2*(p-2), initial)
    assert result.converged
    np.testing.assert_allclose(result.parameters, [2])
    np.testing.assert_array_equal(initial, [5])
    result = gradient_ascent(lambda p: -p[0]**2, lambda p: -2*p,
                             [5.], step=.01, max_iterations=1)
    assert not result.converged and result.iterations == 1
    result = gradient_ascent(lambda p: 0., lambda p: np.ones(1), [0.])
    assert not result.converged  # inconsistent gradient, line search cannot accept


@pytest.mark.parametrize("kwargs", [dict(step=0), dict(tolerance=0),
    dict(max_iterations=0), dict(max_iterations=1.5)])
def test_invalid_optimizer_settings(kwargs):
    with pytest.raises(ValueError):
        gradient_ascent(lambda p: -p[0]**2, lambda p: -2*p, [1.], **kwargs)


def test_invalid_optimizer_callbacks():
    with pytest.raises(ValueError):
        gradient_ascent(lambda p: np.nan, lambda p: p, [1.])
    with pytest.raises(ValueError):
        gradient_ascent(lambda p: 1., lambda p: np.ones(2), [1.])
