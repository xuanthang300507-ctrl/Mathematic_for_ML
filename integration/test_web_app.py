"""Regression tests for the shared dashboard's public page and API routing."""

import json
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import numpy as np
import pytest
from werkzeug.serving import make_server

from app import app
from web_app import DashboardHandler


@pytest.fixture(scope="module", params=("local", "flask"))
def dashboard(request):
    if request.param == "local":
        server = ThreadingHTTPServer(("127.0.0.1", 0), DashboardHandler)
    else:
        server = make_server("127.0.0.1", 0, app)
    with server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join()


def post(dashboard: str, chapter: str, endpoint: str, payload: dict) -> dict:
    request = Request(
        f"{dashboard}/chapters/{chapter}/api/{endpoint}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=15) as response:
        return json.load(response)


@pytest.mark.parametrize(("chapter", "title"), [
    ("ch1_linear_algebra", "Ma trận"),
    ("ch2_vector_spaces", "Không gian vector"),
    ("ch3_matrix_calculus", "Giải tích ma trận"),
    ("ch5_optimization", "Các bài toán tối ưu"),
    ("ch6_estimation", "Đặc trưng mẫu"),
])
def test_chapter_page(dashboard: str, chapter: str, title: str) -> None:
    with urlopen(f"{dashboard}/chapters/{chapter}/main.html", timeout=5) as response:
        assert title in response.read().decode("utf-8")


def test_public_dashboard_and_assets(dashboard: str) -> None:
    for path in ("/", "/assets/portal.js", "/assets/learning.css", "/assets/math-view.js",
                 "/assets/lesson-formulas.js", "/assets/lesson-formulas.css",
                 "/chapters/ch6_estimation/lab.js", "/chapters/ch6_estimation/results.json",
                 "/chapters/ch5_optimization/report/results.json",
                 "/chapters/ch1_linear_algebra/view.js"):
        with urlopen(dashboard + path, timeout=5) as response:
            assert response.read()
    with pytest.raises(HTTPError) as error:
        urlopen(f"{dashboard}/chapters/ch6_estimation/README.md", timeout=5)
    assert error.value.code == 404


def test_chapter_calculations(dashboard: str) -> None:
    multiplication = post(dashboard, "ch1_linear_algebra", "calculate", {
        "operation": "multiply", "a": [[1, 2], [3, 4]], "b": [[2], [5]],
    })
    assert multiplication["results"][0]["value"] == [[12], [26]]

    cholesky = post(dashboard, "ch2_vector_spaces", "calculate", {
        "operation": "cholesky", "a": [[4, 2], [2, 3]],
    })
    lower = np.array(cholesky["results"][0]["value"])
    np.testing.assert_allclose(lower @ lower.T, [[4, 2], [2, 3]])

    calculus = post(dashboard, "ch3_matrix_calculus", "calculate", {
        "operation": "gradient", "point": [2, 1], "step": 0.01,
    })
    assert calculus["results"]
    assert calculus["checks"]

    sample = post(dashboard, "ch6_estimation", "statistics", {
        "mode": "sample", "values": [1, 2, 3, 4], "ddof": 1,
    })
    assert sample["mean"] == 2.5
    assert sample["variance"] == pytest.approx(5 / 3)


def test_boat_convexity_answer(dashboard: str) -> None:
    boat = post(dashboard, "ch5_optimization", "boat_island", {"mac_dinh": True})
    assert boat["doi_chieu_loi"]["hessian"] == [[1, 0], [0, 1]]
    assert boat["doi_chieu_loi"]["so_dinh"] == 4
    np.testing.assert_allclose(boat["x_cap_bo"], [4, 3], atol=1e-6, rtol=0)


def test_nonconvex_input_error(dashboard: str) -> None:
    with pytest.raises(HTTPError) as error:
        post(dashboard, "ch5_optimization", "boat_island", {
            "mac_dinh": False,
            "vi_tri_thuyen": [6, 4],
            "dinh_dao": [[0, 0], [2, 0], [1, 1], [2, 2], [0, 2]],
        })
    assert error.value.code == 400
    assert "đa giác lồi" in json.load(error.value)["error"]
