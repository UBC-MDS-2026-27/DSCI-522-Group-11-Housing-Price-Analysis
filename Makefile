.PHONY : all clean publish test

all : publish

# 1. downloading the data using download_data.py
# It only downloads; it does not change the file.
data/raw/AmesHousing.txt : scripts/download_data.py
	uv run python scripts/download_data.py \
        --url https://jse.amstat.org/v19n3/decock/AmesHousing.txt \
        --write-to data/raw/AmesHousing.txt

# 2. cleaning and splitting the data with clean_split_data.py
# It writes: ames_cleaned.csv, ames_train.csv, ames_test.csv
data/processed/ames_train.csv data/processed/ames_test.csv data/processed/ames_cleaned.csv: data/raw/AmesHousing.txt scripts/clean_split_data.py \
src/check_file_format.py src/iqr_outlier_share_ok.py src/clean_housing_data.py
	uv run python scripts/clean_split_data.py \
        --raw-data data/raw/AmesHousing.txt \
        --write-to data/processed \
        --seed 552

# 3. eda using eda.py
# It reads the training data only and writes:
# - eda_summary_stats.csv
# - eda_price_vs_features.png
results/tables/eda_summary_stats.csv results/figures/eda_price_vs_features.png: data/processed/ames_train.csv scripts/eda.py
	uv run python scripts/eda.py \
        --training-data data/processed/ames_train.csv \
        --results-to results \
        --seed 552

# 4. fit and evaluate the model
#  - results/tables/cv_model_comparison.csv
#  - results/tables/test_metrics.csv
#  - results/tables/coefficients.csv
#  - results/figures/test_predicted_vs_actual.png
results/tables/cv_model_comparison.csv results/tables/test_metrics.csv results/tables/coefficients.csv results/figures/test_predicted_vs_actual.png: \
data/processed/ames_train.csv data/processed/ames_test.csv scripts/fit_evaluate_model.py src/compute_regression_metrics.py
	uv run python scripts/fit_evaluate_model.py \
			--training-data data/processed/ames_train.csv \
			--test-data data/processed/ames_test.csv \
			--results-to results \
			--seed 552

# render the HTML report.
analysis/ames_analysis.html: analysis/references.bib \
    analysis/apa.csl \
    analysis/ames_analysis.qmd \
    results/tables/eda_summary_stats.csv \
    results/figures/eda_price_vs_features.png \
    results/tables/cv_model_comparison.csv \
    results/tables/test_metrics.csv \
    results/tables/coefficients.csv \
    results/figures/test_predicted_vs_actual.png
	uv run quarto render analysis/ames_analysis.qmd --to html


# publish the report on GitHub Pages, which serves the docs/ folder:
# copy the rendered report to docs/index.html
publish : docs/index.html

docs/index.html : analysis/ames_analysis.html
	mkdir -p docs
	cp analysis/ames_analysis.html docs/index.html
	touch docs/.nojekyll

# run the unit tests for the functions in src/
test :
	uv run pytest

# delete everything the pipeline made
clean :
	rm -rf data/raw data/processed
	rm -rf results
	rm -f analysis/ames_analysis.html
