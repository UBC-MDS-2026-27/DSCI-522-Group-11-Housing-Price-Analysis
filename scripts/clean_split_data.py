"""Clean and split the raw Ames Housing data

This is step 2 of the analysis
It:
  1. keeps the target (sale price) and the three features (living area,
     overall quality, year built), renames them, and turns year built into
     house age (reference year minus year built)
  2. splits the data into training and test sets with a fixed seed.

It writes three files to:
  ames_cleaned.csv, ames_train.csv, ames_test.csv

Example (from the project root):
    uv run python scripts/clean_split_data.py \
        --raw-data data/raw/AmesHousing.txt \
        --write-to data/processed \
        --seed 552
"""

from pathlib import Path

import click
import pandas as pd
from sklearn.model_selection import train_test_split


@click.command()
@click.option(
    "--raw-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the raw data file (tab-delimited .txt or comma-delimited .csv).",
)
@click.option(
    "--write-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save ames_cleaned.csv, ames_train.csv and ames_test.csv in.",
)
@click.option(
    "--reference-year",
    type=int,
    default=2026,
    show_default=True,
    help="House age is calculated as this year minus the year built.",
)
@click.option(
    "--test-size",
    type=float,
    default=0.2,
    show_default=True,
    help="Share of the data held out as the test set.",
)
@click.option(
    "--seed",
    type=int,
    default=552,
    show_default=True,
    help="Random seed for the train/test split, so the split is the same every run.",
)
def main(raw_data, write_to, reference_year, test_size, seed):
    """Clean, validate and split RAW_DATA, saving the results in WRITE_TO."""
    raw_data = Path(raw_data)
    separator = "\t" if raw_data.suffix == ".txt" else ","
    raw = pd.read_csv(raw_data, sep=separator)
    click.echo(f"Raw data: {raw.shape[0]} rows, {raw.shape[1]} columns")

    #cleaned data: keep the columns we need, rename them, and compute house age
    cleaned = raw[["Gr Liv Area", "Overall Qual", "SalePrice"]].copy()
    cleaned.columns = ["living_area", "overall_quality", "sale_price"]
    cleaned["house_age"] = reference_year - raw["Year Built"]


    #spliting data before eda, so the test set never influences decisions
    train_df, test_df = train_test_split(
        cleaned, test_size=test_size, random_state=seed
    )

    write_to = Path(write_to)
    write_to.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(write_to / "ames_cleaned.csv", index=False)
    train_df.to_csv(write_to / "ames_train.csv", index=False)
    test_df.to_csv(write_to / "ames_test.csv", index=False)

    click.echo(f"Training rows: {len(train_df)}   Test rows: {len(test_df)}")
    click.echo(f"Saved cleaned, training and test data to {write_to}/")


if __name__ == "__main__":
    main()