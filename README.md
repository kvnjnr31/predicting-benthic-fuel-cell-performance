# predicting-benthic-fuel-cell-performance

Reproduces the regression and prediction analysis from:

> Joiner, K. L., Tukeman, G. L., Obraztsova, A. Y. and Arias-Thode, Y. M.
> **Impact of sediment parameters in the prediction of benthic microbial fuel cell
> performance.** *RSC Advances*, 2020, **10**, 26220-26228.
> [doi:10.1039/d0ra03459b](https://doi.org/10.1039/d0ra03459b) (open access, CC BY 3.0)

Total organic carbon and black carbon in marine sediment predict how much power a
benthic microbial fuel cell produces. A model trained on eleven San Diego Bay sites
sampled in 2014 forecasts performance at sites resampled in 2016 and 2019.

Knowing a site's power output before deploying hardware there saves a survey.

## The model

Power density, total organic carbon and black carbon are standardised, then

```
Pd* = 1.55 * TOC* - 1.06 * BC*
```

Organic carbon raises power output. Black carbon lowers it. Together the two explain
71% of the variation in power density across the eleven sites.

## Running the tests is the point

Every target in `tests/test_reproduces_paper.py` is a number printed in the paper or
its supplementary information. The suite checks the code against them.

```bash
pip install -r requirements.txt
python -m pytest -v
```

Eighteen checks, all passing: the fitted coefficients and their standard errors, t
and F statistics, residual degrees of freedom, the R-squared of the full model and of
each predictor alone, the collinearity of organic carbon with black carbon, the
variance inflation factor, the population statistics of all three measured
quantities, and the forecast of the resampled sites.

| Quantity | Published | Here |
|---|---|---|
| B_TOC | 1.55 | 1.5533 |
| B_BC | -1.06 | -1.0586 |
| R-squared | 0.71 | 0.7099 |
| F | 9.77 | 9.789 |
| t | 4.18, -2.85 | 4.182, -2.850 |
| TOC alone, R-squared | 0.42 | 0.4153 |
| BC alone, R-squared | 0.08 | 0.0756 |
| Variance inflation | 3.8 | 3.804 |

## One number does not reproduce

Section 3.2 reports R-squared 0.90 forecasting the resampled sites. This code gets
**0.884**. The gap is small, but it is not rounding and it is not a choice of method.

| Route | R-squared |
|---|---|
| hold-out on the four resampled sites | 0.884 printed coefficients, 0.886 refitted |
| leave-one-out on the eleven training sites | 0.658 holding coefficients, 0.403 refitting |
| the three 2016 sites, dropping the 2019 site | 0.979 |
| all fifteen observations together | 0.749 |

Perturbing every published power density within its printed precision moves the
hold-out R-squared only between about 0.883 and 0.890. That interval excludes 0.90.

`test_published_prediction_r_squared_is_not_reachable` pins this down so a later
change cannot quietly start agreeing with the paper. If you can get 0.90 out of the
published numbers, please open an issue.

Two further values in the supplementary information, ESI Tables S.4 and S.6, also
fail to reproduce from the published tables. Both are marked `xfail` with the
evidence in the marker. Neither is reachable from the public record.

## What is here

```
bmfc/power.py          raw logger series to cumulative average power density
bmfc/standardize.py    the paper's standardisation, and the form used for new sites
bmfc/model.py          eqn (4) and the single-predictor comparisons
bmfc/diagnostics.py    variance inflation as the paper defines it
bmfc/predict.py        applying the trained model to unseen sites
data/raw/              the published data, with provenance in data/README.md
tests/                 the checks against the paper
```

## Two things that are easy to get wrong

**Standardisation.** The paper scales to zero mean and unit vector length, not unit
variance. The fitted coefficients come out the same either way because the common
factor cancels, but the distinction matters if you change the model.

**Predicting new sites.** The new sites are standardised with the *training*
population's mean and standard deviation, not their own. Using the new sites' own
moments is the usual mistake, and `test_prediction_uses_training_moments` checks
that the two routes give different answers.

## Data

All data is from the paper's open-access supplementary information, reused under
CC BY 3.0 with attribution. No unpublished laboratory data is included. See
`data/README.md` for the provenance of each column and `LICENSE-DATA` for the notice.

## Scope

Only the published data is here. The regression, the diagnostics and the forecast are
all driven from `data/raw/`, which comes entirely from the open-access supplementary
information.

The study-area map of Figure 1 is not regenerated here. That figure was built by
exporting a raster from QGIS and adding the site markers by hand, so the sampling site
coordinates were never recorded in a form this code could read.

## Still to do

- Regenerate Figures 5A-C from this code.
- Add the La Spezia and Honolulu regression. ESI Table S.6 reports one residual
  degree of freedom, which implies four observations rather than the four stations of
  Table S.7, so this needs replicate-level power data that the supplement does not
  print.
