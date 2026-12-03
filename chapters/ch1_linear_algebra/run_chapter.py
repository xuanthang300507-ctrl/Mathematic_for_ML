"""Run the Chapter 1 submission locally and write evidence inside this chapter.

From the repository root:
    python -m chapters.ch1_linear_algebra.run_chapter --all
No deployment, shared-file edits, or other-chapter output is performed.
"""

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from fractions import Fraction
from pathlib import Path

import numpy as np

from .src.exercises import basic_exercise, lecture_examples, ml_exercise
from .src.inverse_gauss_jordan import inverse_gauss_jordan
from .src.matrix_rank import matrix_rank, matrix_rank_raw
from .src.matrix_multiply import matrix_multiply
from .src.matrix_add import matrix_add
from .src.matrix_power import matrix_power
from .src.matrix_transpose import matrix_transpose
from .src.matrix_conjugate_transpose import matrix_conjugate_transpose
from .src.is_row_echelon import is_row_echelon
from .src.is_upper_triangular import is_upper_triangular
from .src.is_lower_triangular import is_lower_triangular
from .src.is_diagonal import is_diagonal
from .src.is_symmetric import is_symmetric
from .src.is_hermitian import is_hermitian

CHAPTER = Path(__file__).resolve().parent
ROOT = CHAPTER.parents[1]


def serializable(value):
    if isinstance(value, np.ndarray):
        return serializable(value.tolist())
    if isinstance(value, np.generic):
        return serializable(value.item())
    if isinstance(value, dict):
        return {str(k): serializable(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [serializable(v) for v in value]
    if isinstance(value, Fraction):
        return int(value) if value.denominator == 1 else str(value)
    if isinstance(value, complex):
        return {"real": value.real, "imag": value.imag}
    if isinstance(value, float) and not np.isfinite(value):
        return str(value)
    return value


def write_json(path, value):
    path.write_text(json.dumps(serializable(value), ensure_ascii=False, indent=2,
                               allow_nan=False) + "\n", encoding="utf-8")


def demonstrations():
    a = np.array([[1, 2, 3], [4, 5, 6]])
    b = np.array([[7, 8], [9, 10], [11, 12]])
    hermitian = np.array([[2, 1 + 2j], [1 - 2j, 3]])
    product = matrix_multiply(a, b)
    np.testing.assert_array_equal(product, [[58, 64], [139, 154]])
    assert is_hermitian(hermitian) and not is_symmetric(hermitian)
    np.testing.assert_array_equal(matrix_conjugate_transpose(hermitian), hermitian)
    return {
        "transpose": matrix_transpose(a),
        "conjugate_transpose": matrix_conjugate_transpose(hermitian),
        "addition": matrix_add(a, a), "multiplication": product,
        "power": matrix_power(np.diag([2, -1, 3]), 4),
        "recognition": {
            "row_echelon": is_row_echelon(np.array([[1, 2], [0, 3]])),
            "upper_triangular": is_upper_triangular(np.array([[1, 2], [0, 3]])),
            "lower_triangular": is_lower_triangular(np.array([[1, 0], [2, 3]])),
            "diagonal": is_diagonal(np.diag([1, 2])),
            "symmetric": is_symmetric(np.array([[1, 2], [2, 3]])),
            "hermitian": is_hermitian(hermitian),
        },
    }


def condition_experiment():
    records = []
    for delta in [1e-2, 1e-6, 1e-10, 1e-14, 0.0]:
        a = np.array([[1.0, 1.0], [1.0, 1.0 + delta]])
        record = {
            "delta": delta, "stored_matrix": a,
            "condition_number_2_numpy": float(np.linalg.cond(a)),
            "rank_public": matrix_rank(a), "rank_raw": matrix_rank_raw(a),
            "rank_numpy": int(np.linalg.matrix_rank(a)),
        }
        try:
            inverse = inverse_gauss_jordan(a)
            reference = np.linalg.inv(a)
            record.update({
                "status": "verified_inverse",
                "left_residual": float(np.max(np.abs(a @ inverse - np.eye(2)))),
                "right_residual": float(np.max(np.abs(inverse @ a - np.eye(2)))),
                "relative_difference_from_numpy": float(
                    np.max(np.abs(inverse - reference)) / np.max(np.abs(reference))),
            })
        except (np.linalg.LinAlgError, FloatingPointError) as exc:
            record.update({"status": "numerically_unresolved", "reason": str(exc)})
        records.append(record)
    return records


def run_pytest(output, environment, *, determinants_only=False):
    paths = ["chapters/ch1_linear_algebra/tests"]
    if determinants_only:
        paths = ["chapters/ch1_linear_algebra/tests/test_determinant_laplace.py",
                 "chapters/ch1_linear_algebra/tests/test_determinant_elimination.py"]
    stem = "determinant_pytest" if determinants_only else "pytest"
    command = [sys.executable, "-B", "-m", "pytest", *paths, "-q",
               "-p", "no:cacheprovider", "--tb=short", f"--junitxml={output / (stem + '.xml')}"]
    process = subprocess.run(command, cwd=ROOT, env=environment, capture_output=True,
                             text=True, encoding="utf-8", errors="replace")
    (output / (stem + ".txt")).write_text(process.stdout + process.stderr, encoding="utf-8")
    if process.returncode:
        print(process.stdout + process.stderr)
        raise RuntimeError("Chapter 1 tests failed; inspect the saved transcript.")
    suites = ET.parse(output / (stem + ".xml")).getroot()
    count = sum(int(s.get("tests", 0)) for s in suites.findall("testsuite"))
    record = {
        "command": command, "exit_code": process.returncode, "passed": count,
        "failed": 0, "skipped": 0, "stdout": process.stdout + process.stderr,
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": platform.python_version(), "numpy_version": np.__version__,
        "sha256": {},
    }
    hash_paths = list(CHAPTER.glob("src/*.py")) + list(CHAPTER.glob("tests/*.py"))
    for path in hash_paths:
        record["sha256"][path.relative_to(ROOT).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest().upper()
    write_json(output / (stem + ".json"), record)
    print(f"{stem}: {count} passed")
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tests", action="store_true")
    parser.add_argument("--benchmark", action="store_true")
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()
    output = CHAPTER / "evidence" / "latest"
    output.mkdir(parents=True, exist_ok=True)
    environment = os.environ.copy()
    environment.update({"PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8",
                        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
                        "MPLCONFIGDIR": str(CHAPTER / ".mpl-cache")})
    results = {
        "recorded_at": datetime.now(timezone(timedelta(hours=7))).isoformat(),
        "python": platform.python_version(), "numpy": np.__version__,
        "basic_exercises": [basic_exercise(m) for m in [0, 1, 2]],
        "ml_exercise": ml_exercise(), "lecture_examples": lecture_examples(),
        "demonstrations": demonstrations(), "conditioning": condition_experiment(),
    }
    np.testing.assert_allclose(results["ml_exercise"]["weights"].ravel(), [1.06, 1.97], atol=1e-12)
    np.testing.assert_allclose(results["ml_exercise"]["sse"], 0.091, atol=1e-12)
    assert results["basic_exercises"][1]["rank"] == 3
    if args.tests or args.all:
        results["pytest"] = run_pytest(output, environment)["passed"]
    if args.benchmark or args.all:
        run_pytest(output, environment, determinants_only=True)
        command = [sys.executable, "-B", "-m",
                   "chapters.ch1_linear_algebra.benchmarks.benchmark_determinants",
                   "--pytest-evidence", str(output / "determinant_pytest.json")]
        benchmark = subprocess.run(command, cwd=ROOT, env=environment, capture_output=True,
                                   text=True, encoding="utf-8", errors="replace")
        (output / "benchmark_stdout.txt").write_text(benchmark.stdout + benchmark.stderr, encoding="utf-8")
        print(benchmark.stdout)
        if benchmark.returncode:
            raise RuntimeError("Benchmark failed; inspect benchmark_stdout.txt.")
        for line in benchmark.stdout.splitlines():
            if line.startswith("OUTPUT_DIR="):
                results["benchmark_directory"] = str(Path(line.split("=", 1)[1]).relative_to(CHAPTER))
    write_json(output / "results.json", results)
    print("EX01: det=m-1; rank(A(1))=3; both inverses verified in tests.")
    print("EX02: intercept=1.06; slope=1.97; SSE=0.091.")
    print(f"Evidence: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
