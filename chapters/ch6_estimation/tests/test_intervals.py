import numpy as np
import pytest
from scipy import stats

from chapters.ch6_estimation.src.intervals import (
    mean_interval, proportion_interval, variance_interval,
)


@pytest.mark.parametrize("side", ["two-sided", "lower", "upper"])
@pytest.mark.parametrize("sigma", [None, 2.0])
def test_mean_interval_oracle(side, sigma):
    x = np.array([7, 9, 10, 11, 13.])
    p = .975 if side == "two-sided" else .95
    se = (np.std(x, ddof=1) if sigma is None else sigma)/np.sqrt(len(x))
    q = stats.t.ppf(p, len(x)-1) if sigma is None else stats.norm.ppf(p)
    expected = [np.mean(x)-q*se, np.mean(x)+q*se]
    if side == "lower":
        expected[1] = np.inf
    if side == "upper":
        expected[0] = -np.inf
    np.testing.assert_allclose(mean_interval(x, side=side, sigma=sigma), expected)


def test_student_library_interval():
    x = [1, 2, 4, 7, 9]
    np.testing.assert_allclose(mean_interval(x), stats.t.interval(
        .95, df=4, loc=np.mean(x), scale=stats.sem(x)))


@pytest.mark.parametrize("side", ["two-sided", "lower", "upper"])
def test_variance_oracle(side):
    x = np.array([1, 2, 4, 7, 9])
    p = .975 if side == "two-sided" else .95
    expected = [4*np.var(x, ddof=1)/stats.chi2.ppf(p, 4),
                4*np.var(x, ddof=1)/stats.chi2.ppf(1-p, 4)]
    if side == "lower":
        expected[1] = np.inf
    if side == "upper":
        expected[0] = 0
    np.testing.assert_allclose(variance_interval(x, side=side), expected)


@pytest.mark.parametrize("m", [0, 40, 100])
@pytest.mark.parametrize("side", ["two-sided", "lower", "upper"])
def test_wilson_score_oracle(m, side):
    lower, upper = proportion_interval(m, 100, side=side)
    z = stats.norm.ppf(.975 if side == "two-sided" else .95)
    for endpoint in ([lower] if side == "lower" else
                     [upper] if side == "upper" else [lower, upper]):
        assert (m/100-endpoint)**2 == pytest.approx(z*z*endpoint*(1-endpoint)/100,
                                                  abs=1e-12)
    assert 0 <= lower <= upper <= 1
    if m == 0:
        assert upper > 0
    if m == 100:
        assert lower < 1


@pytest.mark.parametrize("confidence,side", [(0, "two-sided"), (1, "lower"),
    (np.nan, "upper"), (.95, "bad")])
def test_invalid_settings(confidence, side):
    for call in [lambda: mean_interval([1, 2], confidence, side),
                 lambda: variance_interval([1, 2], confidence, side),
                 lambda: proportion_interval(1, 2, confidence, side)]:
        with pytest.raises(ValueError):
            call()


@pytest.mark.parametrize("m,n", [(-1, 10), (11, 10), (0, 0), (1.1, 10), (1, 2.5)])
def test_invalid_proportion(m, n):
    with pytest.raises(ValueError):
        proportion_interval(m, n)


def test_interval_edge_cases():
    assert mean_interval([2, 2]) == (2, 2)
    assert mean_interval([2], sigma=1)[0] < 2
    for call in [lambda: mean_interval([2]), lambda: mean_interval([1], sigma=0),
                 lambda: mean_interval([1], sigma=np.nan),
                 lambda: variance_interval([1])]:
        with pytest.raises(ValueError):
            call()
