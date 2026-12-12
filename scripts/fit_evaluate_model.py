"""Fit and evaluate the house price model

This is step 4 of the analysis

It:
  1. compares a mean-price baseline with a multiple linear regression using
     5-fold cross-validation on the training data;
  2. fits both on the full training data and evaluates them once on the test data;
  3. saves the result tables and figure.

It writes:
  - <results-to>/tables/cv_model_comparison.csv
  - <results-to>/tables/test_metrics.csv
  - <results-to>/tables/coefficients.csv
  - <results-to>/figures/test_predicted_vs_actual.png

Example (from the project root):
    uv run python scripts/fit_evaluate_model.py \
        --training-data data/processed/ames_train.csv \
        --test-data data/processed/ames_test.csv \
        --results-to results \
        --seed 552
"""

import sys
from pathlib import Path

import altair as alt
import click
import pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_validate
from sklearn.pipeline import Pipeline

# Allow direct execution from any working directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.compute_regression_metrics import compute_regression_metrics  # noqa: E402


@click.command()
@click.option(
    "--training-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the training data CSV, e.g. data/processed/ames_train.csv.",
)
@click.option(
    "--test-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the test data CSV, e.g. data/processed/ames_test.csv.",
)
@click.option(
    "--results-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Results folder; tables go in its tables/ and the figure in its figures/.",
)
@click.option(
    "--seed",
    type=int,
    default=552,
    show_default=True,
    help="Random seed for shuffling the cross-validation folds.",
)
def main(training_data, test_data, results_to, seed):
    """Fit, cross-validate and test the models, and save the results."""
    train_df = pd.read_csv(training_data)
    test_df = pd.read_csv(test_data)

    tables_dir = Path(results_to) / "tables"
    figures_dir = Path(results_to) / "figures"
    tables_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    # preprocessing pipeline and baseline
    numeric_features = ["living_area", "house_age", "overall_quality"]

    X_train = train_df[numeric_features]
    y_train = train_df["sale_price"]
    X_test = test_df[numeric_features]
    y_test = test_df["sale_price"]

    preprocessor = ColumnTransformer(
        transformers=[("numeric", SimpleImputer(strategy="median"), numeric_features)],
        remainder="drop",
    )

    dummy_pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("regressor", DummyRegressor(strategy="mean")),
        ]
    )

    cv = KFold(n_splits=5, shuffle=True, random_state=seed)
    scoring = {"rmse": "neg_root_mean_squared_error", "r2": "r2"}

    dummy_cv = cross_validate(
        dummy_pipeline, X_train, y_train, cv=cv, scoring=scoring, error_score="raise"
    )

    # scikit-learn reports errors as negative numbers; convert RMSE back to positive dollars
    fold_scores = pd.DataFrame(
        {"RMSE (US$)": -dummy_cv["test_rmse"], "R-squared": dummy_cv["test_r2"]}
    )

    # main model: multiple linear regression, same folds as the baseline
    linear_pipeline = clone(dummy_pipeline).set_params(regressor=LinearRegression())

    linear_cv = cross_validate(
        linear_pipeline, X_train, y_train, cv=cv, scoring=scoring, error_score="raise"
    )

    linear_fold_scores = pd.DataFrame(
        {"RMSE (US$)": -linear_cv["test_rmse"], "R-squared": linear_cv["test_r2"]}
    )

    # Table 2: model comparison across the cross-validation folds
    model_cv_summary = pd.DataFrame(
        {
            model_name: {
                "RMSE, mean (US$)": scores["RMSE (US$)"].mean(),
                "RMSE, std. dev. (US$)": scores["RMSE (US$)"].std(),
                "R², mean": scores["R-squared"].mean(),
                "R², std. dev.": scores["R-squared"].std(),
            }
            for model_name, scores in {
                "Baseline (always predict the mean price)": fold_scores,
                "Multiple linear regression": linear_fold_scores,
            }.items()
        }
    ).T

    model_cv_summary = model_cv_summary.round(
        {
            "RMSE, mean (US$)": 0,
            "RMSE, std. dev. (US$)": 0,
            "R², mean": 3,
            "R², std. dev.": 3,
        }
    )
    model_cv_summary.to_csv(tables_dir / "cv_model_comparison.csv", index_label="Model")

    # final fit on the full training set, evaluated once on the test set
    linear_pipeline.fit(X_train, y_train)
    linear_test_predictions = linear_pipeline.predict(X_test)

    dummy_final = clone(dummy_pipeline).fit(X_train, y_train)
    dummy_test_predictions = dummy_final.predict(X_test)

    # Table 3: performance on the held-out test set
    test_metrics = pd.DataFrame.from_dict(
        {
            "Baseline (always predict the mean price)": compute_regression_metrics(
                y_test, dummy_test_predictions
            ),
            "Multiple linear regression": compute_regression_metrics(
                y_test, linear_test_predictions
            ),
        },
        orient="index",
    ).rename(
        columns={
            "rmse": "Test RMSE (US$)",
            "mae": "Test MAE (US$)",
            "r2": "Test R²",
        }
    )

    test_metrics = test_metrics.round(
        {"Test RMSE (US$)": 0, "Test MAE (US$)": 0, "Test R²": 3}
    )
    test_metrics.to_csv(tables_dir / "test_metrics.csv", index_label="Model")

    # Figure 2: predicted against actual sale price on the test set
    pred_df = pd.DataFrame(
        {"actual": y_test.to_numpy(), "predicted": linear_test_predictions}
    )
    # Separate axis ranges: actual prices cannot be negative, so the actual
    # axis starts at $0; the predicted axis goes below $0 only as far as
    # needed to show the negative predictions.
    axis_max = float(max(pred_df.max()))
    actual_scale = alt.Scale(domain=[0, axis_max])
    predicted_scale = alt.Scale(
        domain=[min(0.0, float(pred_df["predicted"].min())), axis_max]
    )
    points = (
        alt.Chart(pred_df)
        .mark_circle(opacity=0.35, size=40, color="steelblue")
        .encode(
            x=alt.X(
                "actual:Q",
                title="Actual sale price (US$)",
                scale=actual_scale,
                axis=alt.Axis(format="$,.0f"),
            ),
            y=alt.Y(
                "predicted:Q",
                title="Predicted sale price (US$)",
                scale=predicted_scale,
                axis=alt.Axis(format="$,.0f"),
            ),
        )
    )
    identity = (
        alt.Chart(pd.DataFrame({"x": [0, axis_max], "y": [0, axis_max]}))
        .mark_line(color="red", strokeDash=[6, 4], size=2)
        .encode(x="x:Q", y="y:Q")
    )
    # grey line at $0 so the negative predictions stand out
    zero_line = (
        alt.Chart(pd.DataFrame({"y": [0]}))
        .mark_rule(color="grey", size=1)
        .encode(y="y:Q")
    )
    (points + identity + zero_line).properties(width=450, height=450).save(
        figures_dir / "test_predicted_vs_actual.png", scale_factor=2
    )

    # Table 4: coefficients of the final model
    fitted = linear_pipeline.named_steps["regressor"]
    coef_table = pd.DataFrame(
        {
            "Change in predicted price (US$)": list(fitted.coef_) + [fitted.intercept_],
            "Per": [
                "1 additional square foot",
                "1 additional year of age",
                "1 additional quality point",
                "(intercept)",
            ],
        },
        index=["Living area", "House age", "Overall quality", "Intercept"],
    )
    coef_table["Change in predicted price (US$)"] = coef_table[
        "Change in predicted price (US$)"
    ].round(0)
    coef_table.to_csv(tables_dir / "coefficients.csv", index_label="Term")

    click.echo(f"Saved tables to {tables_dir}/ and figures to {figures_dir}/")


if __name__ == "__main__":
    main()
