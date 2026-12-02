"""Serve the Chapter 6 exercises: python -m chapters.ch6_estimation.web_server."""

import argparse
import json
import math
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

import numpy as np

from .src import estimators, intervals, regression, statistics

ROOT = Path(__file__).resolve().parent
FILES = {
    "/": ("main.html", "text/html"),
    "/main.html": ("main.html", "text/html"),
    "/lab.js": ("lab.js", "text/javascript"),
    "/results.json": ("evidence/review_2026_11_23/results.json", "application/json"),
    "/assets/math-view.js": ("../../assets/math-view.js", "text/javascript"),
    "/assets/lesson-formulas.js": ("../../assets/lesson-formulas.js", "text/javascript"),
    "/assets/lesson-formulas.css": ("../../assets/lesson-formulas.css", "text/css"),
}


def describe(data: dict) -> dict:
    """Calculate sample moments and the frequency series used in the chart."""
    mode, values, ddof = data["mode"], data["values"], data["ddof"]
    if mode == "vector":
        mean, covariance = statistics.vector_summary(values, ddof)
        return dict(mean=mean.tolist(), covariance=covariance.tolist(), n=len(values))
    if mode == "sample":
        summary = statistics.sample_summary(values, ddof)
        values, counts, _ = statistics.frequency_table(values)
        labels = values.tolist()
    elif mode == "frequency":
        counts = data["counts"]
        summary = statistics.frequency_summary(values, counts, ddof)
        labels = values
    elif mode == "grouped":
        counts = data["counts"]
        summary = statistics.grouped_summary(values, counts, ddof)
        labels = [f"{left:g} – {right:g}" for left, right in zip(values, values[1:])]
    else:
        raise ValueError("Dạng mẫu không hợp lệ.")
    return dict(**summary, labels=labels, counts=list(map(int, counts)))


def confidence_interval(data: dict) -> dict:
    """Return the estimate and bounds; null represents an unbounded endpoint."""
    mode = data["mode"]
    settings = dict(confidence=data["confidence"] / 100, side=data["side"])
    if mode == "wilson":
        m, n = data["successes"], data["n"]
        bounds = intervals.proportion_interval(m, n, **settings)
        estimate = m / n
    else:
        values = data["values"]
        if mode == "variance":
            bounds = intervals.variance_interval(values, **settings)
            estimate = statistics.sample_summary(values)["variance"]
        elif mode in ("student", "known"):
            sigma = data["sigma"] if mode == "known" else None
            bounds = intervals.mean_interval(values, sigma=sigma, **settings)
            estimate = statistics.sample_summary(values, ddof=0)["mean"]
        else:
            raise ValueError("Phương pháp không hợp lệ.")
    return dict(estimate=estimate, bounds=[None if math.isinf(x) else x for x in bounds])


def fit_regression(data: dict) -> dict:
    """Fit the OLS and Gaussian MAP curves on the same training observations."""
    x, y = data["x"], data["y"]
    degree = data["degree"]
    if type(degree) is not int or not 1 <= degree <= 5:
        raise ValueError("Bậc đa thức phải là số nguyên từ 1 đến 5.")
    if len(x) != len(y) or len(set(x)) < degree + 1:
        raise ValueError("Hai dãy phải dài bằng nhau và có ít nhất bậc + 1 giá trị x phân biệt.")
    design = regression.polynomial_design(x, degree)
    ols = regression.ols_normal(design, y)
    ridge = regression.regression_map(design, y, data["sigma2"], data["tau2"])
    grid = np.linspace(min(x), max(x), 121)
    grid_design = regression.polynomial_design(grid, degree)
    return dict(x=x, y=y, grid=grid.tolist(), ols=ols.tolist(), ridge=ridge.tolist(),
                ols_curve=(grid_design @ ols).tolist(), map_curve=(grid_design @ ridge).tolist(),
                ols_mse=float(np.mean((design @ ols - y)**2)),
                map_mse=float(np.mean((design @ ridge - y)**2)))


def mle(data: dict) -> dict:
    """Calculate the closed-form estimate for the selected distribution."""
    mode, x = data["mode"], data["values"]
    if mode == "normal":
        mean, variance = estimators.normal_mle(x)
        return dict(mean=mean, variance=variance)
    if mode == "poisson":
        return dict(rate=estimators.poisson_mle(x))
    if mode == "exponential":
        return dict(rate=estimators.exponential_mle(x))
    if mode == "binomial":
        return dict(p=estimators.binomial_mle(x, data["trials"]))
    if mode == "categorical":
        if type(data["categories"]) is not int or not 1 <= data["categories"] <= 100:
            raise ValueError("Chọn từ 1 đến 100 nhóm.")
        return dict(probabilities=estimators.categorical_mle(x, data["categories"]).tolist())
    if mode == "multivariate":
        mean, covariance = estimators.multivariate_normal_mle(x)
        return dict(mean=mean.tolist(), covariance=covariance.tolist(),
                    singular=bool(np.linalg.matrix_rank(covariance) < len(mean)))
    raise ValueError("Phân phối không hợp lệ.")


def posterior(data: dict) -> dict:
    """Distinguish a uniform posterior from one with two boundary modes."""
    m, n = data["successes"], data["n"]
    a, b = data["alpha"], data["beta"]
    modes = estimators.beta_bernoulli_map(m, n, a, b)
    a, b = a + m, b + n - m
    return dict(a=a, b=b, modes=modes, uniform=a == b == 1, mle=m / n if n else None)


CALCULATIONS = {"/api/statistics": describe, "/api/intervals": confidence_interval,
                "/api/regression": fit_regression, "/api/mle": mle, "/api/map": posterior}


class ChapterHandler(BaseHTTPRequestHandler):
    def reply(self, status: int, media_type: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", media_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        resource = FILES.get(urlsplit(self.path).path)
        if resource is None:
            self.send_error(404)
            return
        filename, media_type = resource
        try:
            body = (ROOT / filename).read_bytes()
        except FileNotFoundError:
            self.send_error(404)
            return
        self.reply(200, media_type, body)

    def do_POST(self) -> None:
        calculate = CALCULATIONS.get(self.path)
        if calculate is None:
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 65536:
                raise ValueError("Dữ liệu phải có nội dung và tối đa 64 KiB.")
            data = json.loads(self.rfile.read(size))
            with np.errstate(over="raise", invalid="raise"):
                result = calculate(data)
            body = json.dumps(result, allow_nan=False).encode()
        except (ValueError, KeyError, TypeError, ArithmeticError, np.linalg.LinAlgError) as exc:
            self.reply(400, "application/json", json.dumps({"error": str(exc)}).encode())
            return
        self.reply(200, "application/json", body)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8001)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), ChapterHandler) as server:
        print(f"http://127.0.0.1:{server.server_port}/main.html", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
