# Housing Price Analysis in Ames, Iowa

**DSCI 522 – Data Science Workflows | Group 11 | UBC Master of Data Science (2026–2027)**

## Authors

- Atinuke Wole-Ilori
- Nikita Wadnikop
- Paromita Sengupta
- Xiangtian Ji

## Summary

We investigate how well living area, house age, and overall quality predict residential sale prices in Ames, Iowa. Using the Ames Housing dataset (De Cock, 2011), which contains 2,930 sales from 2006 to 2010, we compared a multiple linear regression with a baseline that predicts the mean sale price. Larger living areas and higher quality were associated with higher prices, while older houses tended to sell for less. On the test set, the regression explained approximately 76% of price variation and achieved an RMSE of approximately US$38,600, compared with US$78,900 for the baseline. These findings show that a few property characteristics provide useful price information, but substantial prediction errors and omitted factors such as location mean the model should not replace professional property valuation.

## Report

The analysis report is available in HTML format and is hosted on GitHub Pages:

[View the rendered analysis report](https://ubc-mds-2026-27.github.io/DSCI-522-Group-11-Housing-Price-Analysis/)

## Usage

The analysis runs in a Docker container using the image version pinned in
[docker-compose.yml](docker-compose.yml). You do not need to install Python,
R, Quarto, GNU Make or the Python packages on your own computer.

Each `docker compose run --rm ...` command starts a temporary container,
runs the requested command, and removes the container when that command
finishes. Files in the mounted project folder and the cached Docker image
remain on your computer.

### 1. Set up a fresh clone

Install [Git](https://git-scm.com/downloads) and
[Docker Desktop](https://www.docker.com/products/docker-desktop/). Start Docker
Desktop and make sure it is using Linux containers. Clone the repository and
run all subsequent commands from its root directory.

```bash
git clone https://github.com/UBC-MDS-2026-27/DSCI-522-Group-11-Housing-Price-Analysis.git
cd DSCI-522-Group-11-Housing-Price-Analysis
```

On Windows, use Git Bash for the SSH-key setup below. The single-line Docker
commands also work in PowerShell. On macOS, use Terminal.

The Compose configuration mounts your Git settings and SSH public key into
the container. Check your Git identity with `git config --global user.name`
and `git config --global user.email`. If either is missing, configure it
using your own name and email:

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

If `~/.ssh/id_ed25519.pub` does not already exist, create the SSH key below.
Keep an existing key rather than generating another one.

```bash
mkdir -p ~/.ssh
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519
```

The public-key file must exist before starting the container because
[docker-compose.yml](docker-compose.yml) mounts it for SSH access.

### 2. Download the project environment

Pull the image specified by the Compose configuration:

```bash
docker compose pull
```

Docker caches downloaded image layers and reuses them on subsequent runs.
Starting another temporary container does not require downloading the same
image again. A different image version may require additional layers.
If you are updating an existing clone, pull the latest repository changes
before pulling the image.

### 3. Run the complete analysis

Run the whole pipeline, including report rendering and the local publication
copy, with one command:

```bash
docker compose run --rm analysis-env make all
```

The [Makefile](Makefile) downloads the raw data, validates and splits it,
generates exploratory results, fits and evaluates the models, renders the
Quarto report, and copies the report into `docs/index.html`. Each file
target records its inputs, so Make reruns a step when its required files are
missing or its dependencies are newer.

The project directory is mounted at `/workspace` in the container. Outputs
therefore remain on your computer after the temporary container is removed:

| Output | Contents |
| --- | --- |
| `data/raw/AmesHousing.txt` | Unmodified Ames Housing data |
| `data/processed/` | Cleaned data and the training/test splits |
| `results/tables/` | Exploratory summaries, model comparisons, test metrics and coefficients |
| `results/figures/` | Exploratory and prediction figures |
| `analysis/ames_analysis.html` | Rendered analysis report |
| `docs/index.html` | Copy of the report served by GitHub Pages |

Open `analysis/ames_analysis.html` in your browser to read the local report.
The published version is linked in the [Report](#report) section.

Running `make all` updates the local files only. To update the public report,
commit and push the generated `docs/` changes through the team's pull-request
workflow. The GitHub Pages deployment then serves the version on the
configured publishing branch.

### 4. Rebuild from scratch

Remove the pipeline's generated data, results and local rendered HTML:

```bash
docker compose run --rm analysis-env make clean
```

Then regenerate everything:

```bash
docker compose run --rm analysis-env make all
```

The `clean` target keeps `docs/`, which is replaced when the report is
rebuilt. It does not remove the Docker image. A clean rebuild needs internet
access to download the raw data again.

If the data source is temporarily unavailable, the download script can keep
the raw-data copy already saved in the repository. That fallback is no longer
available after `make clean` removes the raw data.

To refresh just the publication copy after rendering the report, use:

```bash
docker compose run --rm analysis-env make publish
```

### 5. Run the tests

Run all unit tests inside the same project environment:

```bash
docker compose run --rm analysis-env uv run --locked python -m pytest
```

The tests exercise the helper functions in `src/` using normal inputs,
edge cases and invalid inputs. A successful run ends with all tests passing
and no failures or collection errors. The `--locked` option checks that
the dependency lockfile matches the project configuration.

The Makefile also provides the equivalent test target:

```bash
docker compose run --rm analysis-env make test
```

## Project organization

| Path | Purpose |
| --- | --- |
| `scripts/` | Command-line steps for download, cleaning, exploratory analysis and modelling |
| `src/` | Reusable functions imported by the analysis scripts |
| `tests/` | Unit tests for the reusable functions |
| `analysis/` | Quarto source, bibliography, citation style and rendered report |
| `data/` | Raw and processed data |
| `results/` | Tables and figures produced by the scripts |
| `docs/` | Report files published on GitHub Pages |
| `Makefile` | Pipeline targets and their file dependencies |
| `CHANGELOG.md` | Changes made in response to earlier feedback |

## Dependencies

The Docker image is built from the [Dockerfile](Dockerfile) and published
to Docker Hub by a GitHub Actions workflow. It contains Python 3.14, uv,
Quarto and GNU Make. Python dependencies include pandas and NumPy for data
handling, pandera for validation, click for command-line arguments,
scikit-learn for modelling, Altair and vl-convert-python for figures, and
Jupyter for executing the Quarto document. The development dependencies
include pytest for testing.

Direct Python dependencies are pinned in [pyproject.toml](pyproject.toml);
the complete resolved environment is recorded in [uv.lock](uv.lock).
The container uses `/opt/venv` for this environment. The Makefile invokes
Python and Quarto through `uv run` so that both use the project environment.

## Licenses

This project uses two licenses:

The software code in this project is licensed under the MIT License, and the analysis report is licensed under the Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0) license. See [LICENSE.md](LICENSE.md) for more information.

## Generative AI Use

Generative AI tools, including ChatGPT and Claude, were used to support brainstorming, understanding regression analysis concepts, reviewing project work, and proofreading documentation.

Examples of prompts used include:

- "What are some interesting questions we could explore using housing price data?"
- "What assumptions should we consider when using linear regression?"
- "Review the regression analysis approach and suggest possible improvements."

Generative AI also supported helper-function implementation, unit-test drafting, and updates to the workflow documentation. Team members reviewed the suggested changes and ran the tests in Docker.

AI-generated suggestions were reviewed and evaluated by team members. Final decisions regarding the analysis, interpretation, and documentation were made by the team.


## Contributing

Please refer to [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for community expectations.

## References

- De Cock, D. (2011). Ames, Iowa: Alternative to the Boston Housing Data as an End of Semester Regression Project. *Journal of Statistics Education, 19*(3), 1–15. <https://doi.org/10.1080/10691898.2011.11889627>
- Harrison, D., & Rubinfeld, D. L. (1978). Hedonic housing prices and the demand for clean air. *Journal of Environmental Economics and Management, 5*(1), 81–102. <https://doi.org/10.1016/0095-0696(78)90006-2>
- Hastie, T., Tibshirani, R., & Friedman, J. (2009). *The Elements of Statistical Learning: Data Mining, Inference, and Prediction* (2nd ed.). Springer.
- Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., … Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.
- Rosen, S. (1974). Hedonic prices and implicit markets: Product differentiation in pure competition. *Journal of Political Economy, 82*(1), 34–55. <https://doi.org/10.1086/260169>
- Sirmans, G. S., Macpherson, D. A., & Zietz, E. N. (2005). The composition of hedonic pricing models. *Journal of Real Estate Literature, 13*(1), 3–43.
- VanderPlas, J., Granger, B., Heer, J., Moritz, D., Wongsuphasawat, K., Satyanarayan, A., … Sievert, S. (2018). Altair: Interactive statistical visualizations for Python. *Journal of Open Source Software, 3*(32), 1057. <https://doi.org/10.21105/joss.01057>

## Attribution

The structure of this README was adapted from the course's [Breast Cancer Predictor example README](https://github.com/UBC-MDS/DSCI_522_project-template-breast-cancer-predictor/blob/1.0.0/README.md).
