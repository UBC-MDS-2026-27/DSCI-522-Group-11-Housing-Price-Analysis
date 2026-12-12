"""Keep and rename the Ames Housing columns the analysis uses."""

import pandas as pd

# raw column name -> clean column name
RENAME = {
    "Gr Liv Area": "living_area",
    "Overall Qual": "overall_quality",
    "SalePrice": "sale_price",
}


def clean_housing_data(raw, reference_year=2026):
    """Turn the raw Ames Housing data into the cleaned data the analysis uses.

    Keeps the target (sale price) and two features (living area, overall
    quality), renames them to snake_case, and adds house age, the reference
    year minus the year built. All other raw columns are dropped. Missing
    values are kept as they are; the raw data is validated before this step.

    Parameters
    ----------
    raw : pandas.DataFrame
        The raw Ames Housing data. Must have the columns ``"Gr Liv Area"``,
        ``"Overall Qual"``, ``"SalePrice"`` and ``"Year Built"``; any other
        columns are ignored.
    reference_year : int, default 2026
        House age is this year minus the year built. Must not be earlier than
        any year built.

    Returns
    -------
    pandas.DataFrame
        A new data frame with the columns ``living_area``,
        ``overall_quality``, ``sale_price`` and ``house_age``, in that order,
        with the same index as ``raw``. ``raw`` is not changed.

    Raises
    ------
    TypeError
        If ``raw`` is not a pandas DataFrame or ``reference_year`` is not an
        integer.
    ValueError
        If a required column is missing, or ``reference_year`` is earlier than
        a year built (which would give a negative house age).

    Examples
    --------
    >>> raw = pd.DataFrame({"Gr Liv Area": [1656], "Overall Qual": [6],
    ...                     "SalePrice": [215000], "Year Built": [1960]})
    >>> clean_housing_data(raw)
       living_area  overall_quality  sale_price  house_age
    0         1656                6      215000         66
    """
    if not isinstance(raw, pd.DataFrame):
        raise TypeError("raw must be a pandas DataFrame")
    if not isinstance(reference_year, int) or isinstance(reference_year, bool):
        raise TypeError("reference_year must be an integer")

    required = [*RENAME, "Year Built"]
    missing = [column for column in required if column not in raw.columns]
    if missing:
        raise ValueError(f"raw is missing the required columns: {missing}")
    if (raw["Year Built"] > reference_year).any():
        raise ValueError(
            f"reference_year {reference_year} is earlier than a year built, "
            "which would give a negative house age"
        )

    cleaned = raw[list(RENAME)].rename(columns=RENAME)
    cleaned["house_age"] = reference_year - raw["Year Built"]
    return cleaned
