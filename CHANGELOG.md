# Changelog

## Unreleased

### TA feedback: Milestone 1

- **TA feedback, Milestone 1:** "abstract missing a quick sentence to
  motivate why this problem is important to explore or solve" (-0.25).
  Added an opening sentence to the [report](analysis/ames_analysis.qmd)
  Summary explaining that buying a house is most households' largest
  financial decision, so knowing what drives price helps buyers, sellers
  and local tax assessment. Also added an Introduction paragraph on why
  buyers, sellers, lenders and governments need to understand house values.
  ([commit 6de8d4b](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-11-Housing-Price-Analysis/commit/6de8d4bd4c14c95920b8030f8d50a4bf91130bfd))
- **TA feedback, Milestone 1:** "Does not discuss importance or limitations
  of findings." Expanded the [README summary](README.md#summary) to explain
  why the findings matter (buyers, sellers, tax assessment) and their
  limitations: a typical error of almost US$40,000 compared with a typical
  price of about US$160,000, no location or neighborhood features, and the
  straight-line assumption, so the model should not replace professional
  valuation. The report's Discussion covers these in its Impact and
  Assumptions and limitations sections.
  ([commit 29faff6](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-11-Housing-Price-Analysis/commit/29faff6499a29b009cdd3c63f5c6b6a5c54c8697))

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

### Data validation code structure

- **Peer review by @Xilillusion:** the schemas in `clean_split_data.py` were
  declared at the global level between functions, which interrupted the
  reading flow. Wrapped them in documented builder functions
  (`build_raw_structure_schema()`, `build_raw_content_schema()`,
  `build_train_schema()`) that `main()` calls. The checks and output data
  are unchanged.
  ([Feedback](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/6#issuecomment-7497431661);
  [clean_split_data.py](scripts/clean_split_data.py))
- Restored the `clean_housing_data` import in
  [clean_split_data.py](scripts/clean_split_data.py), which was lost in a
  merge and made the cleaning step fail.

### Figure axes

- **Peer review by @maryamh0sseini:** the figure axes extended into negative
  prices, although sale prices cannot be negative. Figure 1
  ([eda.py](scripts/eda.py)) now starts the sale-price axis at $0 and cuts
  the trend lines off at $0. Figure 2
  ([fit_evaluate_model.py](scripts/fit_evaluate_model.py)) now uses separate
  axis ranges: the actual-price axis starts at $0, and the predicted-price
  axis extends below a grey $0 line only to show the two negative
  predictions. The y = x reference line is kept, and the
  [report](analysis/ames_analysis.qmd) caption for Figure 2 explains the axes.
  ([Feedback](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/6#issuecomment-7503094016))


### Script documentation

- **Peer review by @eyong0:** individual functions within the scripts were
  missing docstrings that document their functionality. Started on this by
  adding a full docstring to `main()` in
  [download_data.py](scripts/download_data.py), describing what it does,
  its parameters, what it returns and the error it raises when the download
  fails with no saved copy. The command line help text is unchanged. The
  functions in the other scripts still have one-line docstrings.
  ([Feedback](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/6#issuecomment-7498645062))

### Raw-data duplication and report wording

- **Peer review by @Xilillusion and @eyong0:** the raw-data directory
  contained both TXT and CSV copies of the same dataset. Removed
  `data/raw/AmesHousing.csv`; the pipeline downloads and reads the original
  tab-separated `data/raw/AmesHousing.txt`.
  ([Feedback from @Xilillusion](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/6#issuecomment-7497431661);
  [feedback from @eyong0](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/6#issuecomment-7498645062);
  [removal in commit 2e906fe](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-11-Housing-Price-Analysis/commit/2e906fe2885c64976e82e38326661e9f88f4edec))
- **Peer review by @eyong0:** the report's Data acquisition section said
  "The code below downloads the data", although that code was no longer
  shown in the report. Removed the outdated section; the Methods overview
  describes the script-based workflow, and the README provides the commands
  to run it.
  ([Feedback](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/6#issuecomment-7498645062);
  [removal in commit cc04c90](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-11-Housing-Price-Analysis/commit/cc04c904467db2bbc75c5fd422c5360a69cc73f1))
