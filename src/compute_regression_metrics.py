"""Calculate the three regression metrics used in the housing analysis."""

import numpy as np
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error


def compute_regression_metrics(y_true, y_pred):
    """Return RMSE, MAE and R-squared for paired regression observations.

    Parameters
    ----------
    y_true : array-like of shape (n_samples,)
        Finite numeric observed values, with at least two observations.
    y_pred : array-like of shape (n_samples,)
        Finite numeric predictions in the same order as ``y_true``.
        Negative predictions are allowed.

    Returns
    -------
    dict of str to float
        Unrounded scores with keys ``rmse``, ``mae`` and ``r2``. RMSE and
        MAE have the same units as the input; R-squared can be negative.
        For constant observations, scikit-learn's default convention gives
        R-squared 1.0 for perfect predictions and 0.0 otherwise.

    Raises
    ------
    ValueError
        If either input is not one-dimensional numeric data, the lengths
        differ, there are fewer than two observations, or a value is not
        finite.

    Examples
    --------
    >>> compute_regression_metrics([1, 2, 3], [1, 2, 3])
    {'rmse': 0.0, 'mae': 0.0, 'r2': 1.0}
    """
    try:
        observed = np.asarray(y_true, dtype=float)
        predicted = np.asarray(y_pred, dtype=float)
    except (TypeError, ValueError) as error:
        raise ValueError("y_true and y_pred must contain numeric values") from error

    if observed.ndim != 1 or predicted.ndim != 1:
        raise ValueError("y_true and y_pred must be one-dimensional")
    if observed.size != predicted.size:
        raise ValueError("y_true and y_pred must have the same length")
    if observed.size < 2:
        raise ValueError("at least two observations are required for R-squared")
    if not (np.isfinite(observed).all() and np.isfinite(predicted).all()):
        raise ValueError("y_true and y_pred must contain only finite values")

    return {
        "rmse": float(root_mean_squared_error(observed, predicted)),
        "mae": float(mean_absolute_error(observed, predicted)),
        "r2": float(r2_score(observed, predicted)),
    }
