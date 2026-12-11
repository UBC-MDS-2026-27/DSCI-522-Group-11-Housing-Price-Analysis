# Changelog

## Unreleased

### Regression scoring and tests

- In response to [@Xilillusion's feedback about the long model-script main
  function](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/6#issuecomment-7497431661),
  extracted the repeated held-out RMSE, MAE and R-squared calculations into
  [compute_regression_metrics](src/compute_regression_metrics.py). Both the
  baseline and linear model now use this documented helper in
  [fit_evaluate_model.py](scripts/fit_evaluate_model.py). Model fitting,
  cross-validation and output-table rounding remain unchanged.
- Added [unit tests](tests/test_compute_regression_metrics.py) with known
  numerical answers, edge cases and invalid inputs. Scores retain full
  precision until the calling script rounds the output table.
- Added [pytest configuration](pytest.ini) that includes the project root
  in the test import path, so direct `pytest` and `python -m pytest` both
  find the shared `src` modules.
- Added the scoring helper to the model-output dependencies in the
  [Makefile](Makefile), so changing the function regenerates those outputs.
- Corrected the report target's dependency continuation in the Makefile.
  The bibliography, citation style, QMD and result files are prerequisites
  rather than a shell command that attempts to execute the bibliography.
- Using @Xilillusion's feedback about the having the .csv and the .txt files (https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/6#issuecomment-7497431661), remove the .csv in pull request #91 [Created the makefile- #91]