"""Check whether a numeric column has too many outliers."""

import pandas as pd


def iqr_outlier_share_ok(series, max_share=0.03):
    """Check that few values lie far outside the typical range of a column.

    A value counts as an outlier if it is more than 3 interquartile ranges
    (IQRs) below the first quartile or above the third quartile. Missing
    values are ignored.

    Parameters
    ----------
    series : pandas.Series
        Numeric values to check. Must contain at least one non-missing value.
    max_share : float, default 0.03
        Largest share of outliers that is still acceptable, between 0 and 1.

    Returns
    -------
    bool
        True if the share of outliers is at most ``max_share``, else False.

    Raises
    ------
    TypeError
        If ``series`` is not a numeric pandas Series.
    ValueError
        If ``max_share`` is not between 0 and 1, or ``series`` has no
        non-missing values.

    Examples
    --------
    >>> iqr_outlier_share_ok(pd.Series(range(1, 101)))
    True
    >>> iqr_outlier_share_ok(pd.Series([1, 2, 3, 4, 5] * 10 + [1000] * 5))
    False
    """
    if not isinstance(series, pd.Series):
        raise TypeError("series must be a pandas Series")
    if not pd.api.types.is_numeric_dtype(series) or pd.api.types.is_bool_dtype(series):
        raise TypeError("series must contain numbers")
    if not 0 <= max_share <= 1:
        raise ValueError("max_share must be between 0 and 1")
    values = series.dropna()
    if values.empty:
        raise ValueError("series has no non-missing values")

    q1, q3 = values.quantile([0.25, 0.75])
    iqr = q3 - q1
    outside = (values < q1 - 3 * iqr) | (values > q3 + 3 * iqr)
    return bool(outside.mean() <= max_share)
