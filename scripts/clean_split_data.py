"""Validate, clean and split the raw Ames Housing data

This is step 2 of the analysis
It:
  1. validates the raw data with pandera (checklist items 1-9); any failure
     stops the script with an error, except the outlier checks, which warn;
  2. keeps the target (sale price) and the three features (living area,
     overall quality, year built), renames them, and turns year built into
     house age (reference year minus year built);
  3. splits the data into training and test sets with a fixed seed;
  4. validates the TRAINING data only for the two correlation checks
     (checklist items 10-11), so the test set never influences a decision.

It writes: ames_cleaned.csv, ames_train.csv, ames_test.csv

Example (from the project root):
    uv run python scripts/clean_split_data.py \
        --raw-data data/raw/AmesHousing.txt \
        --write-to data/processed \
        --seed 552
"""

import sys
import warnings
from pathlib import Path
import click
import pandas as pd
import pandera.pandas as pa
from sklearn.model_selection import train_test_split

# let the script find the helper functions in src folder
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.check_file_format import check_file_format  # noqa: E402
from src.iqr_outlier_share_ok import iqr_outlier_share_ok  # noqa: E402
from src.clean_housing_data import clean_housing_data  # noqa: E402

# raw columns the analysis uses
USED_RAW = ["Gr Liv Area", "Overall Qual", "SalePrice", "Year Built"]
MAX_MISSING_SHARE = 0.05  # expected threshold: <= 5% missing per used column


# ---------------------------------------------------------------- raw data
# Stage 1 (structure): names, empty rows, missingness, duplicates -> must pass
def build_raw_structure_schema():
    """Build the schema for the structure of the raw data (checklist items 2, 3, 4, 6).

    These checks must pass: a failure stops the script.

    Returns
    -------
    pandera.DataFrameSchema
        Checks required column names, empty rows, missingness and duplicates.
    """
    return pa.DataFrameSchema(
        columns={c: pa.Column(required=True) for c in USED_RAW},  # 2. column names
        checks=[
            # 3. no empty observations: no row where every value is missing
            pa.Check(lambda df: ~df.isna().all(axis=1), error="empty rows found"),
            # 4. missingness within the expected threshold, for every used column
            pa.Check(
                lambda df: df[USED_RAW].isna().mean().max() <= MAX_MISSING_SHARE,
                error=f"a used column has more than {MAX_MISSING_SHARE:.0%} missing",
            ),
            # 6. no duplicate observations (whole raw rows; PID is unique per house)
            pa.Check(lambda df: ~df.duplicated(), error="duplicate rows found"),
        ],
        strict=False,  # the raw file has 82 columns; we only require the ones we use
    )


# Stage 2 (content): types, ranges, categories, target -> errors, plus warnings
def build_raw_content_schema():
    """Build the schema for the content of the raw data (checklist items 5, 7, 8, 9).

    Impossible values stop the script; outliers and pre-construction sales
    only raise a warning.

    Returns
    -------
    pandera.DataFrameSchema
        Checks data types, value ranges, category levels and the target.
    """
    return pa.DataFrameSchema(
        columns={
            # 5. data types, 7. value ranges (hard limits = impossible values)
            "Gr Liv Area": pa.Column(
                "int64",
                [
                    pa.Check.in_range(300, 10_000, error="living area impossible"),
                    # 7. soft check: warn only (real but unusual large houses exist)
                    pa.Check(iqr_outlier_share_ok, raise_warning=True,
                             error="many living-area outliers"),
                ],
            ),
            "Overall Qual": pa.Column(
                "int64",
                [
                    # 8. category levels: ratings 1-10 and more than a single value
                    pa.Check.isin(range(1, 11), error="quality outside 1-10"),
                    pa.Check(lambda s: s.nunique() > 1, error="quality has one level"),
                ],
            ),
            "SalePrice": pa.Column(
                "int64",
                [
                    pa.Check.in_range(1, 1_000_000, error="sale price impossible"),
                    pa.Check(iqr_outlier_share_ok, raise_warning=True,
                             error="many sale-price outliers"),
                    # 9. target distribution: right-skewed and in a plausible range
                    pa.Check(lambda s: 0 < s.skew() < 3, error="price skew unexpected"),
                    pa.Check(lambda s: 50_000 < s.median() < 400_000,
                             error="median price unexpected"),
                ],
            ),
            "Year Built": pa.Column(
                "int64", pa.Check.in_range(1800, 2010, error="year built impossible")
            ),
        },
        checks=[
            # a house cannot be sold before it was built (Yr Sold is in the raw file)
            pa.Check(lambda df: df["Yr Sold"] >= df["Year Built"],
                     raise_warning=True,  # real quirk: pre-construction sales, so warn only
                     error="house sold before it was built (pre-construction sale?)"),
        ],
        strict=False,
    )


# ----------------------------------------------------------- training data
# 10-11 correlation checks: TRAINING data only, after the split
def build_train_schema():
    """Build the schema for the training data (checklist items 10, 11).

    Used on the training data only, after the split, so the test set never
    influences a decision.

    Returns
    -------
    pandera.DataFrameSchema
        Checks feature-target and feature-feature correlations.
    """
    return pa.DataFrameSchema(
        columns={
            "living_area": pa.Column("int64"),
            "overall_quality": pa.Column("int64"),
            "sale_price": pa.Column("int64"),
            "house_age": pa.Column("int64"),
        },
        checks=[
            # 10. feature-target: expected sign and strength, not suspiciously ~1
            pa.Check(lambda df: 0.4 < df["living_area"].corr(df["sale_price"]) < 0.95,
                     error="living_area vs price correlation anomalous"),
            pa.Check(lambda df: 0.4 < df["overall_quality"].corr(df["sale_price"]) < 0.95,
                     error="overall_quality vs price correlation anomalous"),
            pa.Check(lambda df: -0.95 < df["house_age"].corr(df["sale_price"]) < -0.2,
                     error="house_age vs price correlation anomalous"),
            # 11. feature-feature: no near-duplicate (collinear) features
            pa.Check(
                lambda df: (
                    df[["living_area", "overall_quality", "house_age"]]
                    .corr().abs().where(lambda c: c < 1).max().max() < 0.8
                ),
                error="features are highly correlated with each other",
            ),
        ],
    )


def run_validation(schema, df, label):
    """Run all checks; stop with an error if any error-level check fails."""
    try:
        schema.validate(df, lazy=True)  # lazy: report every failure at once
    except pa.errors.SchemaErrors as err:
        cases = err.failure_cases[["column", "check", "index"]]
        summary = cases.groupby("check").agg(
            n=("index", "size"), example_rows=("index", lambda i: list(i.unique()[:5]))
        )
        raise click.ClickException(f"{label} validation failed:\n{summary.to_string()}")
    click.echo(f"{label}: all checks passed")


@click.command()
@click.option("--raw-data", type=click.Path(exists=True, dir_okay=False),
              required=True, help="Path to the raw data file (.txt tab or .csv).")
@click.option("--write-to", type=click.Path(file_okay=False), required=True,
              help="Folder to save ames_cleaned.csv, ames_train.csv, ames_test.csv.")
@click.option("--reference-year", type=int, default=2026, show_default=True,
              help="House age is this year minus the year built.")
@click.option("--test-size", type=float, default=0.2, show_default=True,
              help="Share of the data held out as the test set.")
@click.option("--seed", type=int, default=552, show_default=True,
              help="Random seed for the train/test split.")
def main(raw_data, write_to, reference_year, test_size, seed):
    """Validate, clean and split RAW_DATA, saving the results in WRITE_TO."""
    raw_data = Path(raw_data)
    separator = check_file_format(raw_data)                       # item 1
    raw = pd.read_csv(raw_data, sep=separator)
    click.echo(f"Raw data: {raw.shape[0]} rows, {raw.shape[1]} columns")

    run_validation(build_raw_structure_schema(), raw, "Raw data (structure)")  # 2,3,4,6
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        run_validation(build_raw_content_schema(), raw, "Raw data (content)")  # 5,7,8,9
    for w in caught:  # warn-and-continue checks
        click.echo(f"WARNING: {str(w.message).split('failure cases')[0].strip()}", err=True)

    cleaned = clean_housing_data(raw, reference_year=reference_year)

    # split BEFORE any relationship checks or eda
    train_df, test_df = train_test_split(cleaned, test_size=test_size, random_state=seed)

    run_validation(build_train_schema(), train_df, "Training data (correlations)")  # 10, 11

    write_to = Path(write_to)
    write_to.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(write_to / "ames_cleaned.csv", index=False)
    train_df.to_csv(write_to / "ames_train.csv", index=False)
    test_df.to_csv(write_to / "ames_test.csv", index=False)
    click.echo(f"Training rows: {len(train_df)}   Test rows: {len(test_df)}")
    click.echo(f"Saved cleaned, training and test data to {write_to}/")


if __name__ == "__main__":
    main()