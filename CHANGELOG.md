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

### README and reproducibility instructions

- **Peer review by @maryamh0sseini:** the README had two Summary sections,
  including a heading attached to the previous sentence. Retained the
  original complete summary without rewriting its discussion; removed
  the duplicate shorter version and malformed heading.
  ([Feedback](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/6#issuecomment-7503094016);
  [updated summary](README.md#summary))
- **Milestone 4, README task ([#89](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-11-Housing-Price-Analysis/issues/89)):**
  replaced the script-by-script and manual rendering commands with
  container commands for `make all`, `make clean` and the test suite.
  Preserved the existing setup, dependency descriptions, AI statement and
  references; added the Make/pytest dependency note and explained the
  generated report, publication copy and temporary-container removal.
  ([Usage instructions](README.md#usage))
- Moved the IQR helper import below the project-path setup in
  [clean_split_data.py](scripts/clean_split_data.py), so the cleaning step
  can start when invoked directly by Make. The cleaning and validation
  rules are unchanged.
