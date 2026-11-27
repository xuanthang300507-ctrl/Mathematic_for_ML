"""Independent artifact/oracle checks, intentionally separate from estimators."""

import json
import argparse
from pathlib import Path

import numpy as np

from .src.regression import inverse_gj, ols_gradient, ols_normal
from .src.statistics import vector_summary


def main() -> None:
    """Validate experiment evidence and measure algebra errors against NumPy.

    Run after experiments. Raises AssertionError on a failed contract;
    writes measured numerical errors to evidence/oracle_metrics.json.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence-dir", type=Path,
                        default=Path(__file__).resolve().parent / "evidence")
    evidence = parser.parse_args().evidence_dir
    results = json.loads((evidence / "results.json").read_text(encoding="utf-8"))
    rng = np.random.default_rng(16)
    a = rng.normal(size=(5, 5)) + 5*np.eye(5)
    x = rng.normal(size=(40, 3))
    y = rng.normal(size=40)
    w = np.array([.3, .4, -.2])
    delta = 1e-5
    numerical = np.array([(np.mean((x@(w+delta*d)-y)**2)
                           - np.mean((x@(w-delta*d)-y)**2))/(2*delta)
                          for d in np.eye(3)])
    metrics = dict(
        inverse_max_abs=float(np.max(np.abs(inverse_gj(a)-np.linalg.inv(a)))),
        inverse_residual_max_abs=float(np.max(np.abs(a@inverse_gj(a)-np.eye(5)))),
        ols_max_abs=float(np.max(np.abs(ols_normal(x, y)
                                         - np.linalg.lstsq(x, y, rcond=None)[0]))),
        covariance_max_abs=float(np.max(np.abs(vector_summary(x)[1]
                                                - np.cov(x, rowvar=False)))),
        gradient_max_abs=float(np.max(np.abs(ols_gradient(x, y, w)-numerical))),
    )
    for key, value in metrics.items():
        assert value < (1e-6 if "gradient" in key else 1e-10), (key, value)
    for key, result in results["coverage_experiment"]["coverage"].items():
        assert result["repetitions"] >= 10000
        assert abs(result["error"]) < (.03 if "wilson" in key else .015)
    income = results["exercises"]["income"]
    represented = np.repeat([2.5, 7.5, 12.5, 17.5, 22.5], [25, 80, 140, 90, 30])
    assert income["n"] == 365
    np.testing.assert_allclose([income["mean"], income["variance"]],
                               [represented.mean(), represented.var(ddof=1)])
    regression = results["exercises"]["regression"]
    np.testing.assert_allclose(regression["ols_predictions"], [-1.91, 2.05, 6.01])
    assert abs(regression["ols_test_mse"]-.00356666666666667) < 1e-12
    for name in ("mle_gd", "map_gd"):
        gd = regression[name]
        assert gd["converged"] and gd["method"] == "gd_backtracking"
        assert "ch5_optimization" in gd["backend"]
        assert gd["max_parameter_error"] < 1e-5 and gd["gradient_norm"] < 1e-8
        assert len(gd["trajectory"]) == gd["iterations"]+1
        assert np.all(np.diff(gd["objective_history"]) <= 1e-14)
        metrics[f"{name}_max_abs"] = gd["max_parameter_error"]
    # Compare the new numeric estimators to independent reference solvers.
    train = np.column_stack([np.ones(5), [-2., -1., 0., 1., 2.]])
    target = np.array([-2.8, -1.1, 1.2, 2.9, 5.1])
    np.testing.assert_allclose(regression["mle_gd"]["parameters"],
                               np.linalg.lstsq(train, target, rcond=None)[0], atol=1e-5)
    np.testing.assert_allclose(regression["map_gd"]["parameters"],
                               np.linalg.solve(train.T@train+.5*np.eye(2), train.T@target),
                               atol=1e-5)
    rmse = results["estimation"]["mean_rmse"]
    np.testing.assert_allclose(rmse["rmse"], rmse["theory"], rtol=.04)
    prior = results["estimation"]["prior"]
    assert np.all(np.diff(np.abs(np.array(prior["map"])-prior["mle"])) < 0)
    ascent = results["estimation"]["ascent"]
    assert ascent["converged"] and ascent["max_parameter_error"] < 1e-5
    assert "ch5_optimization" in ascent["backend"]
    assert ascent["gradient_norm"] < 1e-7
    np.testing.assert_allclose(ascent["log_likelihood_history"],
                               -np.array(ascent["objective_history"]))
    metrics["normal_mle_ch5_max_abs"] = ascent["max_parameter_error"]
    (evidence / "oracle_metrics.json").write_text(json.dumps(metrics, indent=2),
                                                  encoding="utf-8")
    print(json.dumps(metrics, indent=2))
    print("PASS: experiment artifacts, 12 coverage scenarios, bias, income, regression, RMSE, prior, ascent")


if __name__ == "__main__":
    main()
