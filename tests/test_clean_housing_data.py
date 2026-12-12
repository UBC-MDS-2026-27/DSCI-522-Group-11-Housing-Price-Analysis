"""testing for clean_housing_data function"""

import pandas as pd
import pytest

from src.clean_housing_data import clean_housing_data


@pytest.fixture
def raw():
    """A small raw data frame shaped like AmesHousing.txt, with extra columns."""
    return pd.DataFrame(
        {
            "PID": [526301100, 526350040, 526351010],
            "Gr Liv Area": [1656, 896, 1329],
            "Overall Qual": [6, 5, 6],
            "SalePrice": [215000, 105000, 172000],
            "Year Built": [1960, 1961, 1958],
            "Yr Sold": [2010, 2010, 2010],
        }
    )


# Normal cases


def test_keeps_renames_and_adds_house_age(raw):
    expected = pd.DataFrame(
        {
            "living_area": [1656, 896, 1329],
            "overall_quality": [6, 5, 6],
            "sale_price": [215000, 105000, 172000],
            "house_age": [66, 65, 68],
        }
    )

    pd.testing.assert_frame_equal(clean_housing_data(raw), expected)


def test_reference_year_changes_house_age(raw):
    result = clean_housing_data(raw, reference_year=2010)

    assert result["house_age"].tolist() == [50, 49, 52]


def test_raw_data_is_not_changed(raw):
    original = raw.copy()
    clean_housing_data(raw)

    pd.testing.assert_frame_equal(raw, original)


# Edge cases


def test_reference_year_equal_to_year_built_gives_age_zero(raw):
    result = clean_housing_data(raw, reference_year=1961)

    assert result["house_age"].min() == 0


def test_empty_data_frame_returns_empty_with_clean_columns():
    raw = pd.DataFrame(
        columns=["Gr Liv Area", "Overall Qual", "SalePrice", "Year Built"]
    )
    result = clean_housing_data(raw)

    assert result.empty
    assert list(result.columns) == [
        "living_area",
        "overall_quality",
        "sale_price",
        "house_age",
    ]


def test_missing_values_are_kept(raw):
    raw.loc[1, "SalePrice"] = None
    result = clean_housing_data(raw)

    assert len(result) == 3
    assert result["sale_price"].isna().sum() == 1


# Errors


def test_not_a_data_frame_raises_type_error():
    with pytest.raises(TypeError, match="DataFrame"):
        clean_housing_data([[1656, 6, 215000, 1960]])


@pytest.mark.parametrize("bad_year", [2026.0, "2026", True])
def test_reference_year_not_integer_raises_type_error(raw, bad_year):
    with pytest.raises(TypeError, match="integer"):
        clean_housing_data(raw, reference_year=bad_year)


def test_missing_column_raises_value_error(raw):
    with pytest.raises(ValueError, match="Year Built"):
        clean_housing_data(raw.drop(columns="Year Built"))


def test_reference_year_before_year_built_raises_value_error(raw):
    with pytest.raises(ValueError, match="negative house age"):
        clean_housing_data(raw, reference_year=1950)