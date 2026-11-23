import numpy as np
import pytest

from chapters.ch6_estimation.experiments import coverage_experiment


@pytest.fixture(scope="module")
def simulation():
    return coverage_experiment()


def test_coverage_all_families_and_sides(simulation):
    assert len(simulation["coverage"]) == 12
    for name, result in simulation["coverage"].items():
        assert result["repetitions"] == 10000
        tolerance = .03 if "wilson" in name else .015
        assert abs(result["coverage"]-.95) < tolerance
        assert result["contained"] == round(result["coverage"]*10000)
        assert result["monte_carlo_se"] < .003


def test_variance_bias_simulation(simulation):
    bias = simulation["bias"]
    assert abs(bias["var0_mean"]-3.84) < .06
    assert abs(bias["var1_mean"]-4.0) < .06
    assert bias["var0_mean"] < bias["var1_mean"]


def test_simulation_size_validation():
    with pytest.raises(ValueError):
        coverage_experiment(9999)
