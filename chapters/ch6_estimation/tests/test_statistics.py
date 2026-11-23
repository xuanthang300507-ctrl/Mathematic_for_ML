import numpy as np
import pytest

from chapters.ch6_estimation.src.statistics import (
    sample_summary, frequency_summary, frequency_table, grouped_summary,
    vector_summary,
)


@pytest.mark.parametrize("ddof", [0, 1])
def test_moments_analytical_and_oracle(ddof):
    x = np.array([1., 2., 3., 4.])
    before = x.copy()
    s = sample_summary(x, ddof)
    assert s["mean"] == 2.5
    assert s["variance"] == pytest.approx(5/(4-ddof))
    assert s["variance"] == pytest.approx(np.var(x, ddof=ddof))
    assert s["std"] == pytest.approx(np.std(x, ddof=ddof))
    np.testing.assert_array_equal(x, before)


def test_frequency_and_grouped():
    x = np.array([1, 1, 3, 3, 3, 5])
    values, counts, relative = frequency_table(x)
    np.testing.assert_array_equal(values, [1, 3, 5])
    np.testing.assert_array_equal(counts, [2, 3, 1])
    np.testing.assert_allclose(relative, [1/3, 1/2, 1/6])
    for ddof in (0, 1):
        for result in (frequency_summary(values, counts, ddof),
                       grouped_summary([0, 2, 4, 6], counts, ddof)):
            assert result["mean"] == pytest.approx(np.mean(x))
            assert result["variance"] == pytest.approx(np.var(x, ddof=ddof))
    assert frequency_summary([1, 999], [2, 0])["variance"] == 0


@pytest.mark.parametrize("ddof", [0, 1])
def test_vector_covariance(ddof):
    x = np.random.default_rng(7).normal(size=(50, 3))
    mean, cov = vector_summary(x, ddof)
    np.testing.assert_allclose(mean, np.mean(x, axis=0))
    np.testing.assert_allclose(cov, np.cov(x, rowvar=False, ddof=ddof))
    assert np.linalg.eigvalsh(cov).min() >= -1e-12
    np.testing.assert_allclose(cov, cov.T)


def test_degenerate_and_large_offset():
    assert sample_summary([4], 0)["variance"] == 0
    assert sample_summary([4, 4])["variance"] == 0
    assert sample_summary(1e12+np.arange(4.))["variance"] == pytest.approx(5/3)
    np.testing.assert_allclose(vector_summary([[1, 2]], 0)[1], np.zeros((2, 2)))


@pytest.mark.parametrize("x,ddof", [([], 1), ([1], 1), ([1, 2], 2),
                                   ([np.nan], 0), ([np.inf], 0),
                                   ([[1, 2]], 0), ([1j], 0)])
def test_invalid_sample(x, ddof):
    with pytest.raises(ValueError):
        sample_summary(x, ddof)


@pytest.mark.parametrize("values,counts", [([1], [-1]), ([1], [0]),
    ([1], [1.5]), ([1, 2], [3]), ([1], [np.inf])])
def test_invalid_counts(values, counts):
    with pytest.raises(ValueError):
        frequency_summary(values, counts)


@pytest.mark.parametrize("edges,counts", [([0, 0, 1], [2, 2]),
                                         ([0, 1], [2, 3])])
def test_invalid_groups(edges, counts):
    with pytest.raises(ValueError):
        grouped_summary(edges, counts)


def test_invalid_vectors_and_frequency():
    with pytest.raises(ValueError):
        vector_summary([[1, 2]])
    with pytest.raises(ValueError):
        frequency_table([])
