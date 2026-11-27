"""Prove Chapter 6 delegates inversion to Chapter 1, with independent oracles."""

from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import numpy as np
import pytest

from chapters.ch1_linear_algebra.src import matrix_inverse_gauss_jordan as ch1
from chapters.ch6_estimation.src.regression import inverse_gj, ols_normal, regression_map


@pytest.mark.parametrize("estimator, penalty", [(ols_normal, 0.), (regression_map, .5)])
def test_regression_calls_ch1_inverse(estimator, penalty):
    x = np.column_stack([np.ones(5), [-2., -1., 0., 1., 2.]])
    y = np.array([-2.8, -1.1, 1.2, 2.9, 5.1])
    before_x, before_y = x.copy(), y.copy()
    gram = x.T @ x + penalty*np.eye(2)
    with patch.object(ch1, "matrix_inverse_gauss_jordan",
                      wraps=ch1.matrix_inverse_gauss_jordan) as backend:
        result = estimator(x, y)
    backend.assert_called_once()
    np.testing.assert_array_equal(backend.call_args.args[0], gram)
    np.testing.assert_allclose(result, np.linalg.solve(gram, x.T @ y), atol=1e-12)
    np.testing.assert_array_equal(x, before_x)
    np.testing.assert_array_equal(y, before_y)


def test_adapter_accepts_lists_and_preserves_readonly_input():
    np.testing.assert_allclose(inverse_gj([[0, 2], [4, 1]]), [[-.125, .25], [.5, 0]])
    a = np.array([[0., 2.], [4., 1.]])
    before = a.copy()
    a.flags.writeable = False
    result = inverse_gj(a)
    np.testing.assert_allclose(a @ result, np.eye(2), atol=1e-14)
    np.testing.assert_array_equal(a, before)
    assert not np.shares_memory(a, result)


@pytest.mark.parametrize("a", [[], [[1, 2]], [[1j]], [[np.nan]], [[np.inf]],
                                  [[1., 2.], [2., 4.]], np.diag([1., 1e-20])])
def test_adapter_retains_value_error_contract(a):
    with pytest.raises(ValueError):
        inverse_gj(a)


def test_clean_process_import_and_ols():
    root = Path(__file__).resolve().parents[3]
    result = subprocess.run(
        [sys.executable, "-c",
         "from chapters.ch6_estimation.src.regression import ols_normal; "
         "import numpy as np; "
         "np.testing.assert_allclose(ols_normal([[1,0],[1,1],[1,2]], [1,3,5]), [1,2])"],
        cwd=root, capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
