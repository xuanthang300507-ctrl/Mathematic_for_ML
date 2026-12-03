from copy import deepcopy
from fractions import Fraction

import numpy as np
import pytest

from chapters.ch1_linear_algebra import view_api


def entries(result, section):
    return {item["label"]: item["value"] for item in result.get(section, [])}


@pytest.mark.parametrize("scale", [1e-200, 1.0, 1e200])
def test_decimal_dependent_rows_do_not_report_an_inverse(scale):
    matrix = (scale * np.array([[0.5, 0.5], [24.5, 24.5]])).tolist()
    before = deepcopy(matrix)
    result = view_api.calculate({"operation": "inverse", "a": matrix})

    assert "Tính được ma trận nghịch đảo" not in result["answer"]
    assert entries(result, "checks")["Hạng số của A"] == 1
    assert not entries(result, "checks")["Hạng bằng số cột"]
    assert "A⁻¹" not in entries(result, "results")
    assert matrix == before


@pytest.mark.parametrize("matrix", [
    [[0.0, 0.0], [0.0, 0.0]],
    [[1.5, 3.0, 4.5], [0.5, 1.0, 1.5], [1.0, 2.0, 3.0]],
])
def test_rank_deficient_float_inputs_are_rejected(matrix):
    result = view_api.calculate({"operation": "inverse", "a": matrix})

    assert "A⁻¹" not in entries(result, "results")
    assert not entries(result, "checks")["Hạng bằng số cột"]


def test_numerically_small_pivot_is_not_called_exact_singularity():
    result = view_api.calculate({"operation": "inverse", "a": [[1.0, 0.0], [0.0, 1e-20]]})

    assert "A⁻¹" not in entries(result, "results")
    assert "độ chính xác" in result["answer"]
    assert "không khả nghịch" not in result["answer"]


@pytest.mark.parametrize("scale", [1e-200, 1.0, 1e200])
def test_well_conditioned_float_inverse_is_scale_independent(scale):
    matrix = scale * np.array([[0.0, 2.0], [4.0, 1.0]])
    before = matrix.copy()
    result = view_api.calculate({"operation": "inverse", "a": matrix.tolist()})
    values = entries(result, "results")
    inverse = np.asarray(values["A⁻¹"], dtype=float)

    np.testing.assert_allclose(inverse, np.linalg.inv(matrix), rtol=1e-12, atol=0)
    np.testing.assert_allclose(matrix @ inverse, np.eye(2), rtol=0, atol=1e-12)
    np.testing.assert_allclose(inverse @ matrix, np.eye(2), rtol=0, atol=1e-12)
    assert values["Sai lệch lớn nhất của AA⁻¹ so với I"] <= 1e-12
    assert values["Sai lệch lớn nhất của A⁻¹A so với I"] <= 1e-12
    np.testing.assert_array_equal(matrix, before)


def test_integer_inverse_keeps_exact_fraction_output():
    result = view_api.calculate({"operation": "inverse", "a": [[2, 1], [1, 2]]})

    assert entries(result, "checks")["Hạng của A"] == 2
    assert entries(result, "results")["A⁻¹"] == [["2/3", "-1/3"], ["-1/3", "2/3"]]


def test_integer_singular_matrix_is_rejected():
    result = view_api.calculate({"operation": "inverse", "a": [[1, 2], [2, 4]]})

    assert entries(result, "checks")["Hạng của A"] == 1
    assert "A⁻¹" not in entries(result, "results")


def test_right_residual_can_reject_an_inverse_when_left_residual_is_small(monkeypatch):
    matrix = np.array([[1.0, 1e5], [0.0, 1.0]])
    incorrect = np.array([[1.0 + np.finfo(float).eps, -1e5], [0.0, 1.0]])
    assert np.max(np.abs(matrix @ incorrect - np.eye(2))) < 1e-14
    assert np.max(np.abs(incorrect @ matrix - np.eye(2))) > 1e-12
    monkeypatch.setattr(view_api, "inverse_gauss_jordan", lambda a: incorrect.copy())

    result = view_api.calculate({"operation": "inverse", "a": matrix.tolist()})

    assert "Tính được ma trận nghịch đảo" not in result["answer"]
    assert "A⁻¹" not in entries(result, "results")
    assert "sai lệch" in result["answer"]


@pytest.mark.parametrize("invalid", [np.full((2, 2), np.nan), np.full((2, 2), np.inf)])
def test_nonfinite_inverse_is_not_reported_as_success(monkeypatch, invalid):
    monkeypatch.setattr(view_api, "inverse_gauss_jordan", lambda a: invalid.copy())

    result = view_api.calculate({"operation": "inverse", "a": [[2.0, 0.0], [0.0, 3.0]]})

    assert "A⁻¹" not in entries(result, "results")
    assert "Tính được ma trận nghịch đảo" not in result["answer"]


def test_exact_integer_inverse_does_not_bypass_residual_validation(monkeypatch):
    incorrect = np.array([[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]], dtype=object)
    monkeypatch.setattr(view_api, "inverse_gauss_jordan", lambda a: incorrect.copy())

    result = view_api.calculate({"operation": "inverse", "a": [[2, 1], [1, 2]]})

    assert "A⁻¹" not in entries(result, "results")
    assert "Tính được ma trận nghịch đảo" not in result["answer"]


def test_ill_conditioned_but_verified_inverse_has_a_warning():
    result = view_api.calculate({"operation": "inverse", "a": [[1.0, 0.0], [0.0, 1e-10]]})

    assert "A⁻¹" in entries(result, "results")
    assert any("kém điều kiện" in note for note in result["notes"])
