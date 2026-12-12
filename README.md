# Housing Price Analysis in Ames, Iowa

**DSCI 522 – Data Science Workflows | Group 11 | UBC Master of Data Science (2026–2027)**

## Authors

- Atinuke Wole-Ilori
- Nikita Wadnikop
- Paromita Sengupta
- Xiangtian Ji

## Summary

Buying a house is the largest financial decision most households make, so knowing which features drive a house's price helps buyers avoid overpaying, helps sellers set realistic asking prices, and helps local governments assess property values fairly for tax purposes. This project investigates how living area, house age, and overall quality are associated with residential sale prices in Ames, Iowa, and how well these three characteristics can predict sale prices. We used the Ames Housing dataset (De Cock, 2011), which contains 2,930 residential property sales from 2006 to 2010. We split the data into a training set and a test set, explored the training data, and fitted a multiple linear regression model, which we compared with a baseline model that always predicts the average sale price.

Our findings suggest that larger living areas and higher overall quality ratings are associated with higher sale prices, while older houses tend to have lower prices. Overall quality showed the strongest relationship with sale price, followed by living area and then house age. When the other features were held fixed, each additional quality point was associated with about US$26,400 more in predicted price, each additional square foot of living area with about US$62 more, and each additional year of age with about US$485 less. On the test set, the regression model explained approximately 76% of the variation in sale prices, with an RMSE of approximately US$38,600. This is about half the error of the baseline model, which had an RMSE of approximately US$78,900.

These findings highlight the importance of property characteristics in understanding housing prices. However, a typical prediction error of almost US$40,000 is still large compared with a typical sale price of about US$160,000, so the model is not precise enough to value individual houses. It also does not account for other potentially important factors, such as neighborhood and location, and it assumes that each feature has a straight-line relationship with price. For these reasons, the model should not be used as a substitute for professional property valuation.

## Report
 
The analysis report is available in HTML format and is hosted on GitHub Pages:
 
[View the rendered analysis report](https://ubc-mds-2026-27.github.io/DSCI-522-Group-11-Housing-Price-Analysis/)

## Usage
 
The analysis runs in a Docker container so that everyone uses the same software and package versions.
 
### Setup
 
Install [Git](https://git-scm.com/downloads) and [Docker Desktop](https://www.docker.com/products/docker-desktop/), then start Docker Desktop. On Windows, run the commands below in Git Bash. Clone this repository and enter its folder. Run all later commands from the root of the repository.
 
```bash
git clone https://github.com/UBC-MDS-2026-27/DSCI-522-Group-11-Housing-Price-Analysis.git
cd DSCI-522-Group-11-Housing-Price-Analysis
```

The container also reads your Git settings. If `git config --global user.email` prints nothing, set your name and email before continuing.
 
```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```
### 1. Make an SSH key
 
If `~/.ssh/id_ed25519.pub` does not exist, create a key and press Enter at each question. Do not overwrite an existing key.
 
```bash
ssh-keygen -t ed25519
```
 
The container uses this key for SSH login. Without it, Docker creates a folder named `~/.ssh/id_ed25519.pub`, and SSH login fails until you delete that folder and create the key.

### 2. Download the image

Make sure Docker Desktop is running, then download the project's image. The exact image version is set in [docker-compose.yml](docker-compose.yml), so everyone uses the same software.

```bash
docker compose pull
```

If you already cloned the repository earlier, run `git pull` before `docker compose pull`, so that you get the newest image version.

### 3. Run the analysis

Run the complete analysis from the repository root with GNU Make:

```bash
docker compose run --rm analysis-env make all
```

The [Makefile](Makefile) runs the download, validation, cleaning, exploratory
analysis and modelling steps, renders the Quarto report, and copies it to
`docs/index.html`. It reruns a step when its output files are missing or its
dependencies are newer. If the data download fails, the download script can
keep the raw-data copy already saved in the repository.

Each command starts a temporary container and removes it when the command
finishes because of the `--rm` option. The project folder is shared with the
container, so the generated files remain on your computer.

Open `analysis/ames_analysis.html` in your browser to read the new report.
The `make all` command also updates the local GitHub Pages copy at
`docs/index.html`. The public report updates after those `docs/` changes are
committed and merged through the team's contribution workflow.

### 4. Rebuild from scratch

Remove the files generated by the pipeline, then run it again:

```bash
docker compose run --rm analysis-env make clean
docker compose run --rm analysis-env make all
```

The `clean` target removes downloaded raw data, processed data, results and
the local rendered report. It keeps `docs/` and the Docker image. Rebuilding
after cleaning requires internet access to download the raw data again.

### 5. Run the tests

Run the unit tests inside the container from the repository root:

```bash
docker compose run --rm analysis-env uv run --locked python -m pytest
```

The tests check the reusable functions in `src/`. A successful run reports
that all tests passed, without failures or collection errors.

## Dependencies

The analysis runs in a Docker image that is built from the [Dockerfile](Dockerfile) and published to Docker Hub by a GitHub Actions workflow. The image contains Python 3.14, uv for managing the Python environment, and Quarto for rendering the report. The Python packages are pandas and NumPy for data handling, pandera for data validation, click for the scripts' command line arguments, scikit-learn for modelling, Altair and vl-convert-python for making and saving figures, and Jupyter for running the code in the report. Every package is pinned to an exact version in [pyproject.toml](pyproject.toml), and the full set of resolved versions is recorded in [uv.lock](uv.lock).

The image also includes GNU Make for running the pipeline, and the development dependencies include pytest for the tests.

## Licenses

This project uses two licenses:

The software code in this project is licensed under the MIT License, and the analysis report is licensed under the Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0) license. See [LICENSE.md](LICENSE.md) for more information.

## Generative AI Use

Generative AI tools, including ChatGPT and Claude, were used to support brainstorming, understanding regression analysis concepts, reviewing project work, and proofreading documentation.

Examples of prompts used include:

- "What are some interesting questions we could explore using housing price data?"
- "What assumptions should we consider when using linear regression?"
- "Review the regression analysis approach and suggest possible improvements."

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
