"""Serve the project dashboard and chapter exercises on a local HTTP server."""

import argparse
import json
import logging
import mimetypes
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib import import_module
from pathlib import Path
from urllib.parse import urlsplit

import numpy as np

ROOT = Path(__file__).resolve().parent
CALCULATION_CHAPTERS = {
    "ch1_linear_algebra", "ch2_vector_spaces", "ch3_matrix_calculus",
}
OPTIMIZATION = "ch5_optimization"
ESTIMATION = "ch6_estimation"
CHAPTERS = CALCULATION_CHAPTERS | {OPTIMIZATION, ESTIMATION}

PUBLIC_FILES = {
    "/": ROOT / "index.html",
    "/index.html": ROOT / "index.html",
    **{f"/assets/{name}": ROOT / "assets" / name for name in (
        "portal.css", "portal.js", "learning.css", "math-view.js",
        "lesson-formulas.js", "lesson-formulas.css",
    )},
}
for chapter in CHAPTERS:
    directory = ROOT / "chapters" / chapter
    prefix = f"/chapters/{chapter}"
    PUBLIC_FILES[f"{prefix}/"] = directory / "main.html"
    PUBLIC_FILES[f"{prefix}/main.html"] = directory / "main.html"
    if chapter in CALCULATION_CHAPTERS:
        PUBLIC_FILES[f"{prefix}/view.js"] = directory / "view.js"

PUBLIC_FILES.update({
    f"/chapters/{OPTIMIZATION}/report/results.json":
        ROOT / "chapters" / OPTIMIZATION / "report/results.json",
    f"/chapters/{ESTIMATION}/lab.js":
        ROOT / "chapters" / ESTIMATION / "lab.js",
    f"/chapters/{ESTIMATION}/results.json":
        ROOT / "chapters" / ESTIMATION / "evidence/review_2026_11_23/results.json",
})
LOGGER = logging.getLogger(__name__)


def calculation_for(chapter: str, endpoint: str) -> Callable[[dict], dict] | None:
    """Resolve a public API route to the corresponding chapter calculation."""
    if chapter in CALCULATION_CHAPTERS and endpoint == "/api/calculate":
        return import_module(f"chapters.{chapter}.view_api").calculate
    if chapter == ESTIMATION:
        return import_module(f"chapters.{chapter}.web_server").CALCULATIONS.get(endpoint)
    if chapter == OPTIMIZATION:
        module = import_module(f"chapters.{chapter}.scripts.web_server")
        return lambda data: module.handle_calculation(endpoint, data)
    return None


class DashboardHandler(BaseHTTPRequestHandler):
    def reply(self, status: int, media_type: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", media_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def reply_json(self, status: int, data: dict) -> None:
        self.reply(
            status, "application/json; charset=utf-8",
            json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf-8"),
        )

    def do_GET(self) -> None:
        path = urlsplit(self.path).path
        resource = PUBLIC_FILES.get(path)
        if resource is None:
            self.send_error(404)
            return
        try:
            body = resource.read_bytes()
        except FileNotFoundError:
            self.send_error(404)
            return
        media_type, _ = mimetypes.guess_type(resource.name)
        if resource.suffix == ".js":
            media_type = "text/javascript"
        self.reply(200, (media_type or "application/octet-stream") + "; charset=utf-8", body)

    do_HEAD = do_GET

    def do_POST(self) -> None:
        parts = urlsplit(self.path).path.split("/", 3)
        if len(parts) != 4 or parts[1] != "chapters" or not parts[3].startswith("api/"):
            self.reply_json(404, {"error": "Phép tính này không tồn tại."})
            return
        chapter, endpoint = parts[2], "/" + parts[3]
        try:
            calculate = calculation_for(chapter, endpoint)
            if calculate is None:
                self.reply_json(404, {"error": "Phép tính này không tồn tại."})
                return
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 65536:
                raise ValueError("Dữ liệu phải có nội dung và tối đa 64 KiB.")
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise ValueError("Dữ liệu phép tính phải là một tập các trường.")
            with np.errstate(over="raise", invalid="raise"):
                result = calculate(data)
            self.reply_json(200, result)
        except NotImplementedError:
            self.reply_json(404, {"error": "Phép tính này không tồn tại."})
        except (ValueError, KeyError, TypeError, ArithmeticError, np.linalg.LinAlgError) as exc:
            self.reply_json(400, {"error": str(exc)})
        except Exception:
            LOGGER.exception("Lỗi API khi tính %s%s", chapter, endpoint)
            self.reply_json(500, {"error": "Máy chủ gặp lỗi khi thực hiện phép tính."})


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), DashboardHandler) as server:
        print(f"Giao diện học tập tại http://127.0.0.1:{server.server_port}/", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
