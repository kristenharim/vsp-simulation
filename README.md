# Time-Varying Specific Variance and PCA Error

This exercise looks at how changing stock-specific variance affects PCA error and the eigenvalue-ratio diagnostic. First establish a reproducible constant-variance baseline. Then vary the variance regime while measuring error the same way.

The current starter includes an environment check and a variance-formula explorer. The explorer produces an illustration. PCA experiment runners are planned.

## Quick start

From the repository root on macOS or Linux, with Python 3.13 installed:

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
.venv/bin/python code/check_environment.py
.venv/bin/python code/explore_variance.py --gamma 0.5 --rho 0.5 --seed 7
```

The environment check writes a receipt under `raw-results/environment/`. The explorer prints the paths to its numerical outputs and plot.

## Repository structure

| Path | Purpose |
| --- | --- |
| [code/check_environment.py](code/check_environment.py) | Checks dependencies, baseline-config parsing, and NumPy linear algebra. |
| [code/explore_variance.py](code/explore_variance.py) | Draws variance multipliers and plots them using command-line settings. |
| [configs/baseline.toml](configs/baseline.toml) | Records the simulation design and planned settings. |
| [requirements.txt](requirements.txt) and [requirements-lock.txt](requirements-lock.txt) | Direct dependencies and the pinned environment used for setup. |
| `raw-results/` and `figures/` | Local generated outputs, ignored by Git. |

## Configuration

The explorer uses its command-line arguments. Run it with `--help` to list them. The environment check reads `configs/baseline.toml`, which documents the planned experiment:

| Key or section | Meaning |
| --- | --- |
| `design` | Counts of factors, assets, trading dates, and simulated paths. `trading_days_per_year` supplies the annualization convention. |
| `loadings.column_means`, `loadings.column_variances` | Means and variances of the dimensionless factor loadings. |
| `returns.factor_annual_volatilities`, `returns.specific_annual_volatility` | Annualized standard deviations in decimal units. For example, `0.16` is 16% annualized volatility. |
| `returns.factor_df`, `returns.specific_df` | Degrees of freedom for the Student t draws. |
| `randomness` | Seeds and the planned random-stream convention. |
| `extension.gamma_grid`, `extension.gamma_stress`, `extension.rho_grid` | Dimensionless settings for the strength of variance fluctuations and the share of the underlying shock shared across stocks. |

## Run records

Each explorer run writes `raw-results/variance-exploration/<run-id>/manifest.json` and `draws.npz`, plus `figures/variance-exploration/<run-id>.png`. The manifest links both artifacts and records the effective settings, seed, software versions, Git revision when available, and the exact script fingerprint.

## Contributing and questions

Use GitHub Issues for bugs and reproducibility questions. See the [contributor guide](CONTRIBUTING.md) for changes and experiment reports.

## Citation and license

See [CITATION.cff](CITATION.cff) for software citation metadata. The repository's code is available under the [MIT License](LICENSE).
