"""Reproducible Chapter 6 exercises. Run as a module from repository root."""

import json
import argparse
import os
from pathlib import Path

# Keep Matplotlib's writable font cache inside the project sandbox.
os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parent / ".mpl-cache"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .src.estimators import beta_bernoulli_map, normal_mle
from .src.intervals import mean_interval, proportion_interval, variance_interval
from .src.optimization import gradient_ascent, normal_log_likelihood, normal_score
from .src.regression import ols_normal, polynomial_design, regression_map
from .src.regression import regression_gradient_descent
from .src.statistics import grouped_summary, sample_summary
from chapters.ch5_optimization.optim.logger import log_experiment
from chapters.ch5_optimization.optim.result import OptResult

EVIDENCE = Path(__file__).resolve().parent / "evidence"


def _optimizer_record(result: OptResult, expected: np.ndarray) -> dict:
    return dict(
        backend="chapters.ch5_optimization.optim.descent.gradient_descent_backtracking",
        method=result.method, converged=result.converged, iterations=result.iters,
        parameters=result.x.tolist(), closed_form=expected.tolist(),
        max_parameter_error=float(np.max(np.abs(result.x-expected))),
        gradient_norm=float(result.gnorms[-1]), message=result.message,
        trajectory=result.xs.tolist(), objective_history=result.fs.tolist(),
        gradient_norms=result.gnorms.tolist(),
    )


def coverage_experiment(repetitions: int = 10000, seed: int = 2026) -> dict:
    """Measure coverage of all four CI types and all sides, R>=10000.

    IID N(10,4), n=25; Bernoulli(.4), n=100. Use actual public CI
    implementations, not a second simulated formula. O(R*n), storage O(R*n).
    Invalid repetitions raise ValueError. Return coverage/count/MC error.
    """
    if not isinstance(repetitions, int) or repetitions < 10000:
        raise ValueError("At least 10000 replications required")
    rng = np.random.default_rng(seed)
    samples = rng.normal(10, 2, size=(repetitions, 25))
    successes = rng.binomial(100, .4, repetitions)
    results = {}
    for side in ("two-sided", "lower", "upper"):
        print(f"Coverage: {side}, R={repetitions}", flush=True)
        for name, truth, intervals in (
            ("mean_known", 10, (mean_interval(x, side=side, sigma=2) for x in samples)),
            ("mean_student", 10, (mean_interval(x, side=side) for x in samples)),
            ("variance", 4, (variance_interval(x, side=side) for x in samples)),
            ("proportion_wilson", .4, (proportion_interval(int(m), 100, side=side)
                                      for m in successes)),
        ):
            contained = sum(lo <= truth <= hi for lo, hi in intervals)
            coverage = contained/repetitions
            results[f"{name}/{side}"] = dict(
                contained=contained, repetitions=repetitions, coverage=coverage,
                target=.95, error=coverage-.95,
                monte_carlo_se=float(np.sqrt(coverage*(1-coverage)/repetitions)),
            )
    var0 = np.array([sample_summary(x, 0)["variance"] for x in samples])
    var1 = np.array([sample_summary(x, 1)["variance"] for x in samples])
    return dict(seed=seed, coverage=results,
                bias=dict(var0_mean=float(var0.mean()), var0_expected=3.84,
                          var1_mean=float(var1.mean()), var1_expected=4.0))


def exercises() -> dict:
    """Solve grouped-income and separate train/test Gaussian regression tasks.

    See spec E2/E3. Returns JSON-serializable values, O(np²+p³) for OLS.
    No test labels are used to fit OLS/MAP. Input data are fixed locally.
    """
    edges = np.array([0, 5, 10, 15, 20, 25])
    counts = np.array([25, 80, 140, 90, 30])
    income = grouped_summary(edges, counts)
    # Repeated midpoints are only the grouped-data approximation.
    income_ci = mean_interval(np.repeat((edges[:-1]+edges[1:])/2, counts))
    train_x = np.array([-2, -1, 0, 1, 2.])
    train_y = np.array([-2.8, -1.1, 1.2, 2.9, 5.1])
    design = polynomial_design(train_x, 1)
    ols = ols_normal(design, train_y)
    ridge = regression_map(design, train_y)
    ols_gd = regression_gradient_descent(design, train_y)
    ridge_gd = regression_gradient_descent(design, train_y, tau2=2.)
    test_design = polynomial_design([-1.5, .5, 2.5], 1)
    test_y = np.array([-2, 2, 6.])
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.scatter(train_x, train_y, label="Training data")
    grid = np.linspace(-2.5, 3, 100)
    ax.plot(grid, polynomial_design(grid, 1)@ols, label="MLE / OLS")
    ax.plot(grid, polynomial_design(grid, 1)@ridge, label="Gaussian MAP")
    ax.scatter([-1.5, .5, 2.5], test_y, marker="x", label="Test data")
    ax.set(xlabel="x", ylabel="y", title="Separate training and test regression")
    ax.legend()
    fig.tight_layout()
    fig.savefig(EVIDENCE / "regression.png", dpi=150)
    plt.close(fig)
    return dict(income=dict(**income, mean_ci=list(income_ci)),
                regression=dict(ols=ols.tolist(), map=ridge.tolist(),
                    ols_predictions=(test_design@ols).tolist(),
                    map_predictions=(test_design@ridge).tolist(),
                    ols_test_mse=float(np.mean((test_design@ols-test_y)**2)),
                    map_test_mse=float(np.mean((test_design@ridge-test_y)**2)),
                    mle_gd=_optimizer_record(ols_gd, ols),
                    map_gd=_optimizer_record(ridge_gd, ridge)))


def estimation_experiment(seed: int = 606) -> dict:
    """Show 1/sqrt(n) MLE mean error, prior decay and ascent; O(R*nmax).

    Normal N(2,9), R=10000 per n, fixed prior Beta(4,4), Bernoulli MLE=.6.
    Report RMSE rather than claiming each random estimate improves.
    """
    rng = np.random.default_rng(seed)
    sizes = np.array([5, 20, 80, 320])
    rmse = []
    for n in sizes:
        means = rng.normal(2, 3, size=(10000, int(n))).mean(axis=1)
        rmse.append(float(np.sqrt(np.mean((means-2)**2))))
    map_sizes = np.array([5, 10, 50, 100, 1000])
    modes = [beta_bernoulli_map(int(.6*n), int(n), 4, 4)[0] for n in map_sizes]
    x = rng.normal(2, 1.5, 200)
    mu, variance = normal_mle(x)
    ascent = gradient_ascent(lambda p: normal_log_likelihood(x, p),
                              lambda p: normal_score(x, p), [0, 0], tolerance=1e-7)
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.5))
    axes[0].loglog(sizes, rmse, "o-", label="Empirical RMSE")
    axes[0].loglog(sizes, 3/np.sqrt(sizes), "--", label="3/sqrt(n)")
    axes[0].set(xlabel="n", ylabel="Normal mean RMSE")
    axes[1].semilogx(map_sizes, modes, "o-", label="MAP Beta(4,4)")
    axes[1].axhline(.6, linestyle="--", label="MLE")
    axes[1].set(xlabel="n", ylabel="Bernoulli estimate")
    axes[2].plot(ascent.history, label="Mean log likelihood")
    axes[2].set(xlabel="Iteration", ylabel="Objective")
    for ax in axes:
        ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(EVIDENCE / "estimation.png", dpi=150)
    plt.close(fig)
    return dict(mean_rmse=dict(n=sizes.tolist(), rmse=rmse,
                               theory=(3/np.sqrt(sizes)).tolist()),
                prior=dict(n=map_sizes.tolist(), mle=.6, map=modes),
                ascent=dict(
                    **_optimizer_record(ascent.descent_result,
                                        np.array([mu, np.log(variance)])),
                    log_likelihood_history=ascent.history.tolist()))


def main() -> None:
    """Write reproducible results and figures next to the chapter; CLI entry."""
    global EVIDENCE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=EVIDENCE)
    EVIDENCE = parser.parse_args().output_dir
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    results = dict(coverage_experiment=coverage_experiment(), exercises=exercises(),
                   estimation=estimation_experiment())
    for name, record in results.items():
        log_experiment(f"ch6_{name}", {"output_dir": str(EVIDENCE)}, record)
    (EVIDENCE / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    coverage = results["coverage_experiment"]["coverage"]
    fig, ax = plt.subplots(figsize=(10, 5))
    labels = list(coverage)
    rates = [coverage[k]["coverage"] for k in labels]
    errors = [2*coverage[k]["monte_carlo_se"] for k in labels]
    ax.errorbar(rates, np.arange(len(labels)), xerr=errors, fmt="o", capsize=3)
    ax.set_yticks(np.arange(len(labels)), labels)
    ax.axvline(.95, linestyle="--", color="black", label="Nominal .95")
    ax.set(xlabel="Empirical coverage (bars: +/-2 Monte Carlo SE)",
           title="10,000 replications for every interval and side")
    ax.legend()
    fig.tight_layout()
    fig.savefig(EVIDENCE / "coverage.png", dpi=150)
    plt.close(fig)
    print(json.dumps(results, indent=2), flush=True)


if __name__ == "__main__":
    main()
