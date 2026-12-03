"""Fixed hand/symbolic answers and library references for the two exercises."""

import numpy as np
import pytest
import sympy as sp

from chapters.ch1_linear_algebra.src.exercises import (
    basic_exercise, fit_normal_equations, lecture_examples,
    lecture_parameter_matrix, ml_exercise, parameter_matrix,
)
from chapters.ch1_linear_algebra.src.determinant_elimination import determinant_elimination


@pytest.mark.parametrize("m", [-3, 0, 1, 2, 7])
def test_basic_parameter_solution(m):
    result = basic_exercise(m)
    assert result["det_laplace"] == result["det_elimination"] == m - 1
    assert result["rank"] == (3 if m == 1 else 4)
    assert result["rank"] == sp.Matrix(parameter_matrix(m)).rank()
    if m == 1:
        assert result["inverse_gj"] is result["inverse_adjugate"] is None
    else:
        oracle = np.asarray(sp.Matrix(parameter_matrix(m)).inv(), dtype=float)
        for key in ["inverse_gj", "inverse_adjugate"]:
            np.testing.assert_allclose(np.asarray(result[key], dtype=float), oracle)


def test_basic_known_inverse_at_two():
    result = basic_exercise(2)
    expected = [[1, -2, 0, 0], [0, 1, 0, 0], [0, 0, 2, -1], [0, 0, -1, 1]]
    np.testing.assert_array_equal(result["inverse_gj"], expected)
    np.testing.assert_array_equal(result["inverse_adjugate"], expected)


def test_regression_against_hand_values_and_lstsq():
    result = ml_exercise()
    np.testing.assert_allclose(result["gram"], [[5, 10], [10, 30]])
    np.testing.assert_allclose(result["rhs"], [[25], [69.7]])
    np.testing.assert_allclose(result["weights"].ravel(), [1.06, 1.97], atol=1e-13)
    reference = np.linalg.lstsq(result["design"], result["y"], rcond=None)[0]
    np.testing.assert_allclose(result["weights"].ravel(), reference, atol=1e-13)
    assert result["sse"] == pytest.approx(0.091, abs=1e-13)
    np.testing.assert_allclose(result["design"].T @ result["residuals"], 0, atol=1e-12)


def test_training_inputs_preserved_and_singular_design_is_explicit():
    x = np.arange(5.0)
    y = np.array([1.1, 2.9, 5.2, 6.8, 9.0])
    before = x.copy(), y.copy()
    x.flags.writeable = y.flags.writeable = False
    fit_normal_equations(x, y)
    np.testing.assert_array_equal(x, before[0])
    np.testing.assert_array_equal(y, before[1])
    with pytest.raises(np.linalg.LinAlgError, match="rank deficient"):
        fit_normal_equations(np.ones(5), y)


@pytest.mark.parametrize("x,y", [([], []), ([0], [1]), ([0, 1], [1]),
                                  ([0, np.nan], [1, 2]), ([[0, 1]], [1, 2])])
def test_invalid_training_data(x, y):
    with pytest.raises(ValueError):
        fit_normal_equations(x, y)


def test_lecture_examples_against_independent_answers():
    result = lecture_examples()
    assert result["sample_det"] == 2
    np.testing.assert_allclose(np.asarray(result["sample_inverse"], dtype=float),
                               [[-1.5, -1.5, 2], [1, 1, -1], [-0.5, 0.5, 0]])
    assert result["rectangular_rank"] == 3
    np.testing.assert_allclose(result["equation_x"], [[1.5, 3], [-0.5, 5]])
    np.testing.assert_allclose((result["equation_x"] - result["equation_a"])
                               @ result["equation_a"].T, result["equation_b"])
    np.testing.assert_array_equal(result["diagonal_power_4"], np.diag([16, 1, 81]))


@pytest.mark.parametrize("m", [-3, -2, 0, 1, 2, 5])
def test_lecture_parameter_formula(m):
    a = lecture_parameter_matrix(m)
    assert determinant_elimination(a) == -3 * (m - 1) * (m + 2)
    assert determinant_elimination(a) == sp.Matrix(a).det()
