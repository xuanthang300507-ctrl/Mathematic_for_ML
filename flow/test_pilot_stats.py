import numpy as np
import pytest

from flow.pilot_stats import mean, variance


def test_mean_matches_known_value_and_numpy_oracle():
    values = np.array([1.0, 2.0, 3.0, 4.0])

    assert mean(values) == 2.5
    assert np.isclose(mean(values), np.mean(values))


@pytest.mark.parametrize(("ddof", "expected"), [(0, 1.25), (1, 5.0 / 3.0)])
def test_variance_matches_numpy_oracle(ddof, expected):
    values = np.array([1.0, 2.0, 3.0, 4.0])

    assert np.isclose(variance(values, ddof=ddof), expected)
    assert np.isclose(variance(values, ddof=ddof), np.var(values, ddof=ddof))


def test_statistics_do_not_modify_input():
    values = np.array([1.0, 2.0, 3.0, 4.0])
    original = values.copy()

    mean(values)
    variance(values, ddof=1)

    assert np.array_equal(values, original)


@pytest.mark.parametrize(
    "values",
    [
        np.array([], dtype=float),
        np.array([[1.0, 2.0]]),
        np.array([1.0, np.nan]),
        np.array([1.0 + 2.0j]),
    ],
)
def test_statistics_reject_invalid_samples(values):
    with pytest.raises(ValueError):
        mean(values)
    with pytest.raises(ValueError):
        variance(values)


@pytest.mark.parametrize("ddof", [-1, 3, 1.0, True])
def test_variance_rejects_invalid_ddof(ddof):
    with pytest.raises(ValueError):
        variance(np.array([1.0, 2.0, 3.0]), ddof=ddof)
