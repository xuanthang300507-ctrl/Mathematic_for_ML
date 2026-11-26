"""CH1-BM01: the approved six-data-set float64 determinant experiment.

Run from the repository root with python -B -m
chapters.ch1_linear_algebra.benchmarks.benchmark_determinants
--pytest-evidence <actual F12/F13 test-evidence JSON>.

This script verifies supplied evidence against current source/test hashes;
it does not claim to run pytest itself. Use a fresh, actual successful
F12/F13 pytest record before each experiment. No sizes, input families,
dtype, repetition counts, batching or numerical tolerances are CLI options.
All NumPy matrix/determinant/condition operations here are independent
untimed verification, never replacements inside the two manual algorithms.
"""

import argparse
import csv
import hashlib
import json
import math
import os
import platform
import re
import statistics
import sys
import time
import traceback
import uuid
import warnings
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable

import numpy as np

from chapters.ch1_linear_algebra.src.determinant_elimination import (
    determinant_elimination,
)
from chapters.ch1_linear_algebra.src.determinant_laplace import (
    determinant_laplace,
)


ROOT = Path(__file__).resolve().parents[3]
CHAPTER = ROOT / "chapters/ch1_linear_algebra"
ORACLE = CHAPTER / "oracle_test_cases.md"
BANGKOK = timezone(timedelta(hours=7), "Asia/Bangkok")
REFERENCES = (2, 6, 24, 120, 720, 5040)
METHODS = {
    "laplace": determinant_laplace,
    "elimination": determinant_elimination,
}
A7 = (
    (1, 2, 3, 1, 2, 3, 1),
    (2, 6, 10, 8, 6, 10, 8),
    (3, 10, 20, 21, 19, 20, 21),
    (1, 8, 21, 35, 34, 33, 35),
    (2, 6, 19, 34, 54, 53, 49),
    (3, 10, 20, 33, 53, 82, 75),
    (1, 8, 21, 35, 49, 75, 111),
)
L7 = (
    (1, 0, 0, 0, 0, 0, 0),
    (2, 1, 0, 0, 0, 0, 0),
    (3, 2, 1, 0, 0, 0, 0),
    (1, 3, 2, 1, 0, 0, 0),
    (2, 1, 3, 2, 1, 0, 0),
    (3, 2, 1, 3, 2, 1, 0),
    (1, 3, 2, 1, 3, 2, 1),
)
PROTECTED = tuple(
    f"chapters/ch1_linear_algebra/{directory}/{filename}"
    for directory, filename in [
        ("src", "determinant_laplace.py"),
        ("src", "determinant_elimination.py"),
        ("tests", "test_determinant_laplace.py"),
        ("tests", "test_determinant_elimination.py"),
    ]
)
RAW_FIELDS = (
    "oracle_id", "n", "dtype", "phase", "round", "order_in_round",
    "method", "duration_s", "reference", "result", "result_repr",
    "absolute_error", "relative_error", "input_preserved",
    "scalar_type_ok", "result_finite", "result_ok", "warnings",
    "exception", "resolution_sufficient", "valid",
)
SUMMARY_FIELDS = (
    "oracle_id", "n", "method", "sample_count", "median_s", "min_s",
    "max_s", "range_over_median_percent", "max_absolute_error",
    "max_relative_error", "resolution_sufficient", "complete",
    "median_ratio_laplace_over_elimination",
)


class BenchmarkStopped(RuntimeError):
    """Stop without replacing, dropping or re-running an observed sample."""


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def _now() -> str:
    return datetime.now(BANGKOK).isoformat()


def _dump_json(path: Path, value: object) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)
        + "\n", encoding="utf-8",
    )


def _load_prerequisite(path: Path) -> dict:
    record = json.loads(path.read_text(encoding="utf-8"))
    if record.get("exit_code") != 0 or record.get("failed") != 0:
        raise BenchmarkStopped("F12/F13 pytest evidence is not successful.")
    if record.get("python_version") != platform.python_version():
        raise BenchmarkStopped("Python differs from prerequisite evidence.")
    if record.get("numpy_version") != np.__version__:
        raise BenchmarkStopped("NumPy differs from prerequisite evidence.")
    for relative in PROTECTED:
        if record.get("sha256", {}).get(relative) != _sha256(ROOT / relative):
            raise BenchmarkStopped(f"Prerequisite hash mismatch: {relative}")
    tests = {p for p in record.get("command", []) if p.endswith(".py")}
    if tests != set(PROTECTED[2:]):
        raise BenchmarkStopped("Evidence must name both F12/F13 test suites.")
    if not record.get("stdout") or not record.get("passed"):
        raise BenchmarkStopped("Missing actual pytest output/pass evidence.")
    return record


def _oracle_matrix(text: str, name: str) -> np.ndarray:
    pattern = re.escape(name) + r"=\\begin\{bmatrix\}(.*?)\\end\{bmatrix\}"
    match = re.search(pattern, text, re.DOTALL)
    if match is None:
        raise BenchmarkStopped(f"Cannot read Oracle matrix {name}.")
    rows = [row.strip() for row in match[1].strip().split(r"\\")]
    return np.array([[int(x.strip()) for x in row.split("&")]
                     for row in rows if row], dtype="i8")


def _datasets() -> tuple[list[np.ndarray], list[dict]]:
    """Check literal Oracle data, n! references and factorization."""
    text = ORACLE.read_text(encoding="utf-8")
    a7 = _oracle_matrix(text, "A_7")
    l7 = _oracle_matrix(text, "L_7")
    if not np.array_equal(a7, A7) or not np.array_equal(l7, L7):
        raise BenchmarkStopped("Oracle A7/L7 differs from approved data.")
    diagonal = np.diag(np.arange(1, 8, dtype="i8"))
    if not np.array_equal(l7 @ diagonal @ l7.T, a7):
        raise BenchmarkStopped("Independent integer LDL^T data check failed.")
    if not np.array_equal(l7, np.tril(l7)) or not np.all(l7.diagonal() == 1):
        raise BenchmarkStopped("L7 is not unit lower triangular.")
    matrices, checks = [], []
    for index, reference in enumerate(REFERENCES):
        size, oracle_id = index + 2, f"BM-{index + 1:02d}"
        section = text.split(f"### {oracle_id} —", 1)[1].split("### ", 1)[0]
        expected = re.search(rf"{size}!\s*=\s*(\d+)", section)
        if (expected is None or int(expected[1]) != reference
                or math.factorial(size) != reference):
            raise BenchmarkStopped(f"Reference mismatch for {oracle_id}.")
        matrix = np.array(a7[:size, :size], dtype="f8", order="C", copy=True)
        if not matrix.flags.c_contiguous or matrix.dtype != np.dtype("f8"):
            raise BenchmarkStopped("Input must be C-contiguous float64.")
        if not np.array_equal(matrix, a7[:size, :size]):
            raise BenchmarkStopped("Data conversion changed an Oracle entry.")
        condition = float(np.linalg.cond(matrix, p=np.inf))
        numpy_det = float(np.linalg.det(matrix))
        if not math.isfinite(condition) or not math.isfinite(numpy_det):
            raise BenchmarkStopped("Nonfinite supplementary data checks.")
        matrix.flags.writeable = False
        matrices.append(matrix)
        checks.append({
            "oracle_id": oracle_id, "n": size, "matrix": matrix.tolist(),
            "matrix_bytes_sha256": hashlib.sha256(
                matrix.tobytes()
            ).hexdigest(),
            "reference": reference, "condition_inf_numpy": condition,
            "numpy_det_supplemental": numpy_det,
            "numpy_det_absolute_error": abs(numpy_det - reference),
            "literal_oracle_and_factorization_verified": True,
        })
    return matrices, checks


def _snapshot(A: np.ndarray) -> tuple:
    return (A.shape, A.dtype.str, A.strides, A.flags.writeable, A.tobytes())


def _invoke(
    function: Callable, standard: np.ndarray, method: str,
    phase: str, round_number: int, order: int, resolution: float,
) -> dict:
    """Only the public function call lies between the two timer reads."""
    A = standard.copy(order="C")
    snapshot = _snapshot(A)
    result, duration, exception = None, None, ""
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            if phase == "timed":
                start = time.perf_counter()
                result = function(A)
                end = time.perf_counter()
                duration = end - start
            else:
                result = function(A)
        except BaseException:
            if phase == "timed":
                end = time.perf_counter()
                duration = end - start
            exception = traceback.format_exc()
    messages = [f"{w.category.__name__}: {w.message}" for w in caught]
    arithmetic_warning = any(issubclass(w.category, RuntimeWarning)
                             for w in caught)
    scalar_ok = type(result) is np.float64
    finite = scalar_ok and bool(np.isfinite(result))
    value = float(result) if finite else None
    size = standard.shape[0]
    reference = REFERENCES[size - 2]
    absolute = abs(value - reference) if finite else None
    relative = absolute / abs(reference) if finite else None
    correct = finite and absolute <= 1e-12 + 1e-10 * abs(reference)
    preserved = _snapshot(A) == snapshot
    sufficient = (None if phase != "timed" else
                  math.isfinite(duration) and duration > 0
                  and duration >= 100 * resolution)
    return {
        "oracle_id": f"BM-{size - 1:02d}", "n": size, "dtype": "float64",
        "phase": phase, "round": round_number, "order_in_round": order,
        "method": method, "duration_s": duration, "reference": reference,
        "result": value, "result_repr": repr(result),
        "absolute_error": absolute, "relative_error": relative,
        "input_preserved": preserved, "scalar_type_ok": scalar_ok,
        "result_finite": finite, "result_ok": bool(correct),
        "warnings": json.dumps(messages, ensure_ascii=False),
        "exception": exception, "resolution_sufficient": sufficient,
        "valid": bool(correct and preserved and not exception
                      and not arithmetic_warning),
    }


def _check_call(row: dict) -> None:
    if not row["valid"]:
        raise BenchmarkStopped(
            f"{row['oracle_id']} {row['method']} {row['phase']} "
            f"round {row['round']}: result/input/warning/exception failed"
        )


def _summarize(samples: list[dict]) -> list[dict]:
    summary = []
    for size in range(2, 8):
        pair = []
        for method in METHODS:
            rows = [r for r in samples if r["n"] == size
                    and r["method"] == method]
            times = [r["duration_s"] for r in rows]
            usable = times and all(math.isfinite(t) for t in times)
            median = statistics.median(times) if usable else None
            minimum, maximum = ((min(times), max(times)) if usable
                                else (None, None))
            absolute = [r["absolute_error"] for r in rows
                        if r["absolute_error"] is not None]
            relative = [r["relative_error"] for r in rows
                        if r["relative_error"] is not None]
            pair.append({
                "oracle_id": f"BM-{size - 1:02d}", "n": size,
                "method": method, "sample_count": len(rows),
                "median_s": median, "min_s": minimum, "max_s": maximum,
                "range_over_median_percent": (
                    100 * (maximum - minimum) / median
                    if median is not None and median > 0 else None
                ),
                "max_absolute_error": max(absolute) if absolute else None,
                "max_relative_error": max(relative) if relative else None,
                "resolution_sufficient": bool(rows) and all(
                    r["resolution_sufficient"] for r in rows
                ),
                "complete": len(rows) == 5 and all(r["valid"] for r in rows),
                "median_ratio_laplace_over_elimination": None,
            })
        if all(r["complete"] and r["resolution_sufficient"] for r in pair):
            ratio = pair[0]["median_s"] / pair[1]["median_s"]
            for row in pair:
                row["median_ratio_laplace_over_elimination"] = ratio
        summary.extend(pair)
    return summary


def _write_csv(path: Path, fields: tuple, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def _plot(path: Path, summary: list[dict], complete: bool) -> None:
    # Import/cache/font setup happens after every timed call has finished.
    os.environ["MPLCONFIGDIR"] = str(path.parent / "matplotlib_cache")
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    figure, axis = plt.subplots(figsize=(9, 5.5), layout="constrained")
    labels = {"laplace": "Laplace (F12)",
              "elimination": "Gaussian elimination (F13)"}
    for method in METHODS:
        rows = [r for r in summary if r["method"] == method
                and r["median_s"] is not None and r["min_s"] > 0]
        if rows:
            sizes = [r["n"] for r in rows]
            medians = np.array([r["median_s"] for r in rows]) * 1000
            minima = np.array([r["min_s"] for r in rows]) * 1000
            maxima = np.array([r["max_s"] for r in rows]) * 1000
            axis.errorbar(
                sizes, medians, yerr=[medians - minima, maxima - medians],
                marker="o", capsize=4, linewidth=1.8, label=labels[method],
            )
    axis.set_yscale("log")
    axis.set_xticks(range(2, 8))
    axis.set_xlabel("Matrix order n (Oracle BM-01 to BM-06)")
    axis.set_ylabel("Public-call elapsed time (ms, logarithmic scale)")
    title = "BM01: median and min-max"
    detail = ("5 measured calls per point" if complete
              else "INCOMPLETE RUN: partial sample counts")
    axis.set_title(title + "\n" + detail)
    axis.grid(True, which="both", alpha=0.25)
    if axis.lines:
        axis.legend()
    figure.savefig(path, dpi=160)
    plt.close(figure)


def _cell(row: dict) -> str:
    if row["median_s"] is None:
        return "N/A"
    return (f"{row['median_s'] * 1000:.6g} "
            f"[{row['min_s'] * 1000:.6g}; {row['max_s'] * 1000:.6g}]")


def _report(metadata: dict, samples: list[dict], summary: list[dict]) -> str:
    checks = metadata["preflight_calls"] + metadata["warmup_calls"] + samples
    numeric_warnings = sum(
        len(json.loads(row["warnings"])) for row in checks
    )
    errors = [row["absolute_error"] for row in checks
              if row["absolute_error"] is not None]
    relatives = [row["relative_error"] for row in checks
                 if row["relative_error"] is not None]
    lines = [
        "# CH1-BM01 — Laplace và khử Gauss",
        "", f"Trạng thái thực thi: **{metadata['status']}**.",
        f"Run ID: `{metadata['run_id']}`; bắt đầu: {metadata['started_at']}.",
        "", "## Mục tiêu và dữ liệu", "",
        "So sánh hai hàm công khai F12/F13 hiện tại, giữ nguyên source. "
        "Chỉ BM-01–BM-06: khối đầu A_n của đúng A7 trong Oracle §11.1, "
        "n=2..7, float64 C-contiguous. Seed=null, không random hoặc họ "
        "integer/Fraction/complex bổ sung. Reference độc lập n!: "
        "2,6,24,120,720,5040; kiểm tra literal Oracle và L D L^T "
        "trước đo. Dữ liệu đầy đủ và số điều kiện ở metadata.json.",
        f"Đã hoàn tất xác minh dữ liệu: {len(metadata['datasets'])}/6 bộ.",
        "", "## Giao thức và kiểm chứng", "",
        "Mỗi cấp: warm-up riêng F12 và F13, rồi 5 vòng đo riêng lẻ. "
        "Vòng 1/3/5 F12 trước; vòng 2/4 F13 trước. Chạy tuần tự. "
        "Không bỏ outlier, không batch, không trừ overhead hoặc tự đo lại.",
        "", "Trước mỗi call, chuẩn bị copy/snapshot ngoài timer. "
        "Chỉ result=f(A) nằm giữa hai lần perf_counter. Validation, "
        "allocate/copy nội bộ của hàm được tính; kiểm chứng, ghi file, "
        "cond/NumPy reference và biểu đồ không được tính.",
        "", "Mỗi kết quả phải là scalar numpy.float64 hữu hạn; "
        "abs(result-reference)<=1e-12+1e-10*abs(reference). Input bytes, "
        "dtype, shape, strides, writeable flag phải giữ nguyên. Mỗi hàm "
        "được so riêng với reference, không chỉ so hai hàm với nhau.",
        "", "Prerequisite pytest: "
        f"{metadata['prerequisite_pytest']['passed']} "
        "passed, exit0; đây là bằng chứng chạy trước benchmark, script "
        "kiểm runtime/hash và không tuyên bố tự chạy pytest thêm lần nữa.",
        f"Preflight calls: {len(metadata['preflight_calls'])}; "
        f"warm-up calls: {len(metadata['warmup_calls'])}; "
        f"timed samples: **{len(samples)}/60**.",
        f"Warnings trong các call benchmark/preflight/warm-up: "
        f"**{numeric_warnings}**. Max absolute error: "
        f"{max(errors) if errors else 'N/A'}; max relative error: "
        f"{max(relatives) if relatives else 'N/A'}.",
        "", "Clock resolution: "
        f"{metadata['timer']['resolution_s']:.9g} s. "
        "Một sample <=0 hoặc <100*resolution khiến cặp cấp đó không đủ "
        "độ phân giải để dùng ratio kết luận. Resolution không bảo đảm "
        "không có nhiễu scheduling/CPU/cache.",
        "", "## Kết quả thực tế", "",
        "Thời gian tính bằng ms: median [min; max]. Ratio=L/G, "
        ">1 nghĩa median Laplace lớn hơn. Min–max là độ trải quan sát, "
        "không phải khoảng tin cậy.", "",
        "| Oracle | n | Reference | kappa_inf (NumPy) | "
        "Laplace ms | Gauss ms | L/G |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    ratios = []
    for size in range(2, 8):
        left, right = [r for r in summary if r["n"] == size]
        data = next((r for r in metadata["datasets"] if r["n"] == size), None)
        condition = f"{data['condition_inf_numpy']:.6g}" if data else "N/A"
        ratio = left["median_ratio_laplace_over_elimination"]
        ratio_text = f"{ratio:.6g}" if ratio is not None else "N/A"
        if ratio is not None:
            ratios.append((size, ratio))
        lines.append(
            f"| BM-{size - 1:02d} | {size} | {REFERENCES[size - 2]} | "
            f"{condition} | {_cell(left)} | {_cell(right)} | {ratio_text} |"
        )
    lines += [
        "", "![Median và min–max của thời gian thực tế](comparison.png)",
        "", "## Phân tích và giới hạn", "",
        "Lý thuyết: Laplace đầy đủ có T(n)=n*T(n-1)+O(n^3), nên "
        "O(n!); khử Gauss có tổng cập nhật O(n^3), giả định scalar-cost "
        "hằng số. Việc reference det(A_n)=n! là giá trị định thức, "
        "không phải bằng chứng độ phức tạp.",
    ]
    if metadata["status"] == "COMPLETED" and ratios:
        faster_gauss = [str(n) for n, r in ratios if r > 1]
        faster_laplace = [str(n) for n, r in ratios if r < 1]
        lines += [
            "", "Chỉ trong đợt đo này, median Gauss nhỏ hơn ở n="
            + (", ".join(faster_gauss) or "không có")
            + "; median Laplace nhỏ hơn ở n="
            + (", ".join(faster_laplace) or "không có") + ".",
            "Tỷ số và khoảng min–max chỉ mô tả 5 mẫu, không là kiểm định "
            "ý nghĩa thống kê hoặc cam kết tốc độ cho lần chạy khác.",
        ]
    else:
        lines += ["", "Không đưa kết luận thực nghiệm cho toàn bộ benchmark: "
                  "đợt đo chưa hoàn tất hoặc thiếu độ phân giải."]
    lines += [
        "", "Chỉ một matrix/cấp, 5 samples/phương pháp, n=2..7 và một "
        "môi trường. Hai source có chi phí validation, cấp phát, finite "
        "guards và xử lý nội bộ khác nhau. Không suy độ phức tạp từ sáu "
        "điểm; không ngoại suy n8 hoặc mọi ma trận. Variation chi tiết "
        "range/median có trong summary.csv. Benchmark không đổi source "
        "hoặc chính sách cảnh báo để cải thiện kết quả.",
        "", "## Môi trường và bàn giao", "",
        f"Python {metadata['python_version']}; "
        f"NumPy {metadata['numpy_version']}; "
        f"OS: {metadata['os']}; CPU: {metadata['cpu'] or 'unavailable'}.",
        "", "Source SHA-256:", "",
    ]
    for name, digest in metadata["sha256_before"].items():
        lines.append(f"- `{name}`: `{digest}`")
    if metadata.get("failure"):
        lines += ["", "## Bằng chứng dừng", "", "```text",
                  metadata["failure"], "```"]
    if metadata.get("artifact_error"):
        lines += ["", "## Lỗi xuất artifact", "", "```text",
                  metadata["artifact_error"], "```"]
    lines += [
        "", "Bước 5/Understanding Gate PENDING; chưa REVIEWED/ACCEPTED. "
        "Sinh viên tự kiểm tra ranh giới timer, thứ tự 5 vòng, dữ liệu "
        "Oracle, raw samples, bảo toàn input, sai số và giới hạn kết luận.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pytest-evidence", type=Path, required=True)
    args = parser.parse_args()
    try:
        prerequisite = _load_prerequisite(args.pytest_evidence.resolve())
    except Exception as error:
        print(f"BM01 NOT STARTED: {error}", file=sys.stderr)
        return 1

    run_id = (datetime.now(BANGKOK).strftime("%Y%m%dT%H%M%S%f+0700")
              + "_" + uuid.uuid4().hex[:8])
    output = CHAPTER / "benchmarks/results" / run_id
    output.mkdir(parents=True, exist_ok=False)
    clock = time.get_clock_info("perf_counter")
    hash_paths = PROTECTED + (
        "chapters/ch1_linear_algebra/oracle_test_cases.md",
        "chapters/ch1_linear_algebra/benchmarks/benchmark_determinants.py",
    )
    hashes = {p: _sha256(ROOT / p) for p in hash_paths}
    metadata = {
        "task": "CH1-BM01", "run_id": run_id, "status": "STARTED",
        "started_at": _now(), "timezone": "Asia/Bangkok",
        "python_version": platform.python_version(),
        "python_executable": sys.executable, "numpy_version": np.__version__,
        "os": platform.platform(), "cpu": platform.processor(),
        "command_argv": sys.argv, "cwd": str(Path.cwd()),
        "dtype": "float64", "layout": "C-contiguous", "seed": None,
        "protocol": {
            "decisions": "BM01-D01..D08 approved 2026-11-26",
            "sizes": list(range(2, 8)), "warmups_per_pair": 1,
            "samples_per_pair": 5, "batching": False,
            "odd_round_order": ["laplace", "elimination"],
            "even_round_order": ["elimination", "laplace"],
            "atol": 1e-12, "rtol": 1e-10,
            "min_resolution_multiplier": 100, "outlier_removal": False,
            "boundary": "public function call only; includes internal "
            "validation/allocation; excludes preparation/checks/IO/plot/cond",
        },
        "timer": {"name": "time.perf_counter",
                  "implementation": clock.implementation,
                  "resolution_s": clock.resolution,
                  "monotonic": clock.monotonic,
                  "adjustable": clock.adjustable},
        "prerequisite_evidence_file": str(args.pytest_evidence.resolve()),
        "prerequisite_pytest": prerequisite, "sha256_before": hashes,
        "datasets": [], "preflight_calls": [], "warmup_calls": [],
        "student_understanding_gate": "PENDING", "acceptance": "PENDING",
    }
    _dump_json(output / "metadata.json", metadata)
    samples = []
    try:
        with warnings.catch_warnings(record=True) as data_warnings:
            warnings.simplefilter("always")
            standards, data_checks = _datasets()
        metadata["data_check_warnings"] = [
            str(w.message) for w in data_warnings
        ]
        if any(issubclass(w.category, RuntimeWarning) for w in data_warnings):
            raise BenchmarkStopped("Arithmetic warning in data checks.")
        metadata["datasets"] = data_checks
        for standard in standards:
            for order, (name, function) in enumerate(METHODS.items(), 1):
                row = _invoke(function, standard, name, "preflight", 0,
                              order, clock.resolution)
                metadata["preflight_calls"].append(row)
                _check_call(row)
        for standard in standards:
            for order, (name, function) in enumerate(METHODS.items(), 1):
                row = _invoke(function, standard, name, "warmup", 0,
                              order, clock.resolution)
                metadata["warmup_calls"].append(row)
                _check_call(row)
            for round_number in range(1, 6):
                order_names = (list(METHODS) if round_number % 2
                               else list(reversed(METHODS)))
                for order, name in enumerate(order_names, 1):
                    row = _invoke(METHODS[name], standard, name, "timed",
                                  round_number, order, clock.resolution)
                    samples.append(row)
                    _check_call(row)
        after = {p: _sha256(ROOT / p) for p in hash_paths}
        metadata["sha256_after"] = after
        if hashes != after:
            raise BenchmarkStopped("Source/test/Oracle/script changed in run.")
        metadata["status"] = "COMPLETED"
    except BaseException:
        metadata["status"] = "INCOMPLETE"
        metadata["failure"] = traceback.format_exc()
    finally:
        metadata["finished_measurement_at"] = _now()
        metadata["timed_sample_count"] = len(samples)
        summary = _summarize(samples)
        _write_csv(output / "raw.csv", RAW_FIELDS, samples)
        _write_csv(output / "summary.csv", SUMMARY_FIELDS, summary)
        try:
            _plot(output / "comparison.png", summary,
                  metadata["status"] == "COMPLETED")
        except Exception:
            metadata["status"] = "INCOMPLETE_ARTIFACT_ERROR"
            metadata["artifact_error"] = traceback.format_exc()
        _dump_json(output / "metadata.json", metadata)
        (output / "report.md").write_text(
            _report(metadata, samples, summary), encoding="utf-8",
        )
    print(f"OUTPUT_DIR={output}")
    print(f"BM01 {metadata['status']}: {len(samples)} timed samples; "
          f"{len(metadata['preflight_calls'])} preflight; "
          f"{len(metadata['warmup_calls'])} warmup")
    for size in range(2, 8):
        laplace, gauss = [r for r in summary if r["n"] == size]
        ratio = laplace["median_ratio_laplace_over_elimination"]
        print(f"n={size}: Laplace {_cell(laplace)} ms; "
              f"Gauss {_cell(gauss)} ms; ratio={ratio}")
    if metadata.get("failure"):
        print(metadata["failure"], file=sys.stderr)
    if metadata.get("artifact_error"):
        print(metadata["artifact_error"], file=sys.stderr)
    return 0 if metadata["status"] == "COMPLETED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
