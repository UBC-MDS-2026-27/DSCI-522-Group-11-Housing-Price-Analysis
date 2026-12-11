"""Tests for the shared housing regression scoring function."""

import math

import numpy as np
import pandas as pd
import pytest

from src.compute_regression_metrics import compute_regression_metrics


# Normal cases: expected values are calculated independently of scikit-learn.
def test_perfect_predictions():
    result = compute_regression_metrics([1, 2, 3], [1, 2, 3])

    assert result == {"rmse": 0.0, "mae": 0.0, "r2": 1.0}
    assert all(isinstance(value, float) for value in result.values())


def test_mean_predictions_preserve_precision_and_accept_array_like_inputs():
    result = compute_regression_metrics(pd.Series([1, 2, 3]), np.array([2, 2, 2]))

    assert result == pytest.approx(
        {"rmse": math.sqrt(2 / 3), "mae": 2 / 3, "r2": 0.0}
    )


# Edge cases: negative predictions and constant observations are valid.
def test_negative_predictions_and_negative_r_squared_are_allowed():
    result = compute_regression_metrics([1, 2], [-1, 2])

    assert result == pytest.approx({"rmse": math.sqrt(2), "mae": 1.0, "r2": -7.0})


@pytest.mark.parametrize("predictions, expected_r2", [([3, 3], 1.0), ([2, 2], 0.0)])
def test_constant_observations_follow_finite_r_squared_convention(
    predictions, expected_r2
):
    result = compute_regression_metrics([3, 3], predictions)

    assert result["r2"] == expected_r2


# Error cases: fail before computing scores on invalid pairs.
def test_mismatched_lengths_raise_value_error():
    with pytest.raises(ValueError, match="same length"):
        compute_regression_metrics([1, 2, 3], [1, 2])


@pytest.mark.parametrize("values", [[], [1]])
def test_fewer_than_two_observations_raise_value_error(values):
    with pytest.raises(ValueError, match="at least two"):
        compute_regression_metrics(values, values)


@pytest.mark.parametrize(
    "observed, predicted",
    [([[1], [2]], [1, 2]), ([1, 2], [[1], [2]])],
)
def test_non_vector_inputs_raise_value_error(observed, predicted):
    with pytest.raises(ValueError, match="one-dimensional"):
        compute_regression_metrics(observed, predicted)


@pytest.mark.parametrize(
    "observed, predicted",
    [([1, np.nan], [1, 2]), ([1, 2], [1, np.inf])],
)
def test_non_finite_values_raise_value_error(observed, predicted):
    with pytest.raises(ValueError, match="finite"):
        compute_regression_metrics(observed, predicted)


def test_non_numeric_values_raise_value_error():
    with pytest.raises(ValueError):
        compute_regression_metrics([1, "not a number"], [1, 2])
