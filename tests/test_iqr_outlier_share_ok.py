import pandas as pd
import pytest

from src.iqr_outlier_share_ok import iqr_outlier_share_ok


# ---- normal cases ---------------------------------------------------------
def test_no_outliers_is_ok():
    assert iqr_outlier_share_ok(pd.Series(range(1, 101))) is True


def test_many_outliers_is_not_ok():
    # 5 of 55 values (9%) are far from the rest, above the default 3%
    series = pd.Series([1, 2, 3, 4, 5] * 10 + [1000] * 5)
    assert iqr_outlier_share_ok(series) is False


def test_max_share_changes_the_answer():
    series = pd.Series([1, 2, 3, 4, 5] * 10 + [1000] * 5)
    assert iqr_outlier_share_ok(series, max_share=0.10) is True


# ---- edge cases -----------------------------------------------------------
def test_share_exactly_at_limit_is_ok():
    # exactly 3 of 100 values (3%) are outliers, which equals the limit
    series = pd.Series(list(range(1, 98)) + [1000] * 3)
    assert iqr_outlier_share_ok(series, max_share=0.03) is True


def test_constant_column_is_ok():
    assert iqr_outlier_share_ok(pd.Series([7] * 20)) is True


def test_missing_values_are_ignored():
    series = pd.Series(list(range(1, 101)) + [None] * 50)
    assert iqr_outlier_share_ok(series) is True


# ---- errors ---------------------------------------------------------------
def test_list_input_raises_type_error():
    with pytest.raises(TypeError):
        iqr_outlier_share_ok([1, 2, 3])


def test_text_column_raises_type_error():
    with pytest.raises(TypeError):
        iqr_outlier_share_ok(pd.Series(["a", "b", "c"]))


@pytest.mark.parametrize("bad_share", [-0.1, 1.5])
def test_max_share_outside_0_1_raises_value_error(bad_share):
    with pytest.raises(ValueError):
        iqr_outlier_share_ok(pd.Series([1, 2, 3]), max_share=bad_share)


def test_empty_series_raises_value_error():
    with pytest.raises(ValueError):
        iqr_outlier_share_ok(pd.Series([], dtype=float))
