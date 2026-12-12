"""Exploratory data analysis of the Ames Housing training data

This is step 3 of the analysis

It reads the training data only and writes:
  - <results-to>/tables/eda_summary_stats.csv
  - <results-to>/figures/eda_price_vs_features.png

The quality scatter plot adds a small random horizontal jitter, so the
script takes a --seed to make the figure identical on every run.

Saving Altair charts as .png needs the vl-convert-python package.

Example (from the project root):
    uv run python scripts/eda.py \
        --training-data data/processed/ames_train.csv \
        --results-to results \
        --seed 552
"""

from pathlib import Path

import altair as alt
import click
import numpy as np
import pandas as pd

FEATURES = ["living_area", "house_age", "overall_quality"]
LABELS = {
    "living_area": "Living area (sq ft)",
    "house_age": "House age in 2026 (years)",
    "overall_quality": "Overall quality (1-10)",
    "sale_price": "Sale price (US$)",
}


def summary_table(train_df):
    """Summary statistics of each column, plus its correlation with price."""
    summary = (
        train_df[FEATURES + ["sale_price"]]
        .describe()
        .T[["mean", "std", "min", "50%", "max"]]
        .rename(
            columns={
                "mean": "Mean",
                "std": "Std. dev.",
                "min": "Min",
                "50%": "Median",
                "max": "Max",
            }
        )
    )
    summary["Correlation with price"] = train_df.corr()["sale_price"]
    summary.loc["sale_price", "Correlation with price"] = None
    return summary.rename(index=LABELS).round(2)


def scatter_with_trend(train_df, column, x_title):
    """Scatter plot of sale price against one feature, with a linear trend line."""
    price_axis = alt.Axis(format="$,.0f")
    # sale prices cannot be negative, so the price axis starts at $0
    price_scale = alt.Scale(domainMin=0, nice=True)
    x_field = "jittered" if column == "overall_quality" else column
    base = alt.Chart(train_df)
    points = base.mark_circle(opacity=0.25, size=25, color="steelblue").encode(
        x=alt.X(f"{x_field}:Q", title=x_title, scale=alt.Scale(zero=False)),
        y=alt.Y(
            "sale_price:Q", title="Sale price (US$)", axis=price_axis, scale=price_scale
        ),
    )
    trend = (
        base.transform_regression(column, "sale_price")
        # clip: cut off the part of the trend line that falls below $0
        .mark_line(color="red", size=3, clip=True).encode(
            x=alt.X(f"{column}:Q", title=x_title),
            y=alt.Y(
                "sale_price:Q",
                title="Sale price (US$)",
                axis=price_axis,
                scale=price_scale,
            ),
        )
    )
    return (points + trend).properties(width=260, height=260)

@click.command()
@click.option(
    "--training-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the training data CSV, e.g. data/processed/ames_train.csv.",
)
@click.option(
    "--results-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Results folder; the table goes in its tables/ and the figure in its figures/.",
)
@click.option(
    "--seed",
    type=int,
    default=552,
    show_default=True,
    help="Random seed for the jitter on the overall quality plot.",
)
def main(training_data, results_to, seed):
    """Make the eda table and figure from training data and save them in RESULTS_TO."""
    train_df = pd.read_csv(training_data)

    tables_dir = Path(results_to) / "tables"
    figures_dir = Path(results_to) / "figures"
    tables_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    # Table 1: summary statistics
    summary_table(train_df).to_csv(
        tables_dir / "eda_summary_stats.csv", index_label="Variable"
    )

    # Figure 1: price against each feature. The jitter is made here with a
    # seeded generator (not Vega's random()) so the figure is reproducible.
    rng = np.random.default_rng(seed)
    plot_df = train_df.assign(
        jittered=train_df["overall_quality"] + (rng.random(len(train_df)) - 0.5) * 0.5
    )
    figure = (
        scatter_with_trend(plot_df, "living_area", "Living area (sq ft)")
        | scatter_with_trend(plot_df, "house_age", "House age in 2026 (years)")
        | scatter_with_trend(
            plot_df,
            "overall_quality",
            "Overall quality (1 = very poor, 10 = very excellent)",
        )
    )
    figure.save(figures_dir / "eda_price_vs_features.png", scale_factor=2)

    click.echo(f"Saved EDA table to {tables_dir}/ and figure to {figures_dir}/")


if __name__ == "__main__":
    main()
