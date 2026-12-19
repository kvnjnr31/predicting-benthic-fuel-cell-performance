"""Check the code against the values published in the paper.

Every target here is a number printed in Joiner et al. (2020), RSC Advances
10, 26220-26228, or in its Electronic Supplementary Information. If a change
to the code stops reproducing the paper, these tests fail.
"""
import pandas as pd
import pytest

from bmfc import fit_power_model, fit_simple, variance_inflation, predict_power


@pytest.fixture(scope="module")
def sd2014():
    return pd.read_csv("data/raw/sandiego_2014.csv")


@pytest.fixture(scope="module")
def repeat():
    return pd.read_csv("data/raw/sandiego_repeat.csv")


@pytest.fixture(scope="module")
def italy_hawaii():
    return pd.read_csv("data/raw/italy_hawaii.csv")


def _r2(obs, pred):
    """R-squared of prediction: 1 - SSE/SST about the observed mean."""
    return 1 - ((obs - pred) ** 2).sum() / ((obs - obs.mean()) ** 2).sum()


# --- population statistics, section 3.1 ---------------------------------

def test_population_means(sd2014):
    assert sd2014["TOC"].mean() == pytest.approx(0.97, abs=0.005)
    assert sd2014["BC"].mean() == pytest.approx(0.18, abs=0.005)
    assert sd2014["Pd"].mean() == pytest.approx(6.92, abs=0.005)


def test_population_sds(sd2014):
    assert sd2014["TOC"].std(ddof=1) == pytest.approx(0.60, abs=0.005)
    assert sd2014["BC"].std(ddof=1) == pytest.approx(0.05, abs=0.005)
    assert sd2014["Pd"].std(ddof=1) == pytest.approx(4.99, abs=0.005)


def test_ranges(sd2014):
    assert (sd2014["TOC"].min(), sd2014["TOC"].max()) == (0.15, 1.96)
    assert (sd2014["BC"].min(), sd2014["BC"].max()) == (0.10, 0.25)
    assert (sd2014["Pd"].min(), sd2014["Pd"].max()) == (0.38, 14.0)


# --- eqn (4) and ESI Table S.3 ------------------------------------------

def test_fitted_coefficients(sd2014):
    m = fit_power_model(sd2014)
    assert m.params["TOC"] == pytest.approx(1.55, abs=0.01)
    assert m.params["BC"] == pytest.approx(-1.06, abs=0.01)


def test_model_r_squared(sd2014):
    assert fit_power_model(sd2014).rsquared == pytest.approx(0.71, abs=0.005)


def test_model_f_and_df(sd2014):
    m = fit_power_model(sd2014)
    assert m.fvalue == pytest.approx(9.77, abs=0.05)
    assert int(m.df_resid) == 8


def test_standard_errors_and_t(sd2014):
    m = fit_power_model(sd2014)
    assert m.bse["TOC"] == pytest.approx(0.37, abs=0.005)
    assert m.bse["BC"] == pytest.approx(0.37, abs=0.005)
    assert m.tvalues["TOC"] == pytest.approx(4.18, abs=0.01)
    assert m.tvalues["BC"] == pytest.approx(-2.85, abs=0.01)


def test_both_predictors_significant(sd2014):
    m = fit_power_model(sd2014)
    assert m.pvalues["TOC"] < 0.05
    assert m.pvalues["BC"] < 0.05


def test_toc_positive_bc_negative(sd2014):
    """The paper's central claim about the direction of each effect."""
    m = fit_power_model(sd2014)
    assert m.params["TOC"] > 0
    assert m.params["BC"] < 0


# --- single-predictor comparison, section 3.1 ---------------------------

def test_single_predictor_r_squared(sd2014):
    assert fit_simple(sd2014, "TOC").rsquared == pytest.approx(0.42, abs=0.005)
    assert fit_simple(sd2014, "BC").rsquared == pytest.approx(0.08, abs=0.005)


# --- eqn (5) collinearity, ESI Table S.5 --------------------------------

def test_toc_on_bc(sd2014):
    """ESI Table S.5: lambda_BC = 0.86, R-squared 0.74, F 25.2, t 5.02."""
    m = fit_simple(sd2014, "BC", response="TOC")
    assert m.params["BC"] == pytest.approx(0.86, abs=0.01)
    assert m.rsquared == pytest.approx(0.74, abs=0.005)
    assert m.fvalue == pytest.approx(25.2, abs=0.1)
    assert m.tvalues["BC"] == pytest.approx(5.02, abs=0.01)


def test_variance_inflation(sd2014):
    """Section 3.1: VIF of 3.8, so no multicollinearity problem."""
    r2 = fit_simple(sd2014, "BC", response="TOC").rsquared
    assert variance_inflation(r2) == pytest.approx(3.8, abs=0.05)
    assert variance_inflation(r2) < 5


# --- prediction on unseen sites, section 3.2 ----------------------------

def test_repeat_site_means(repeat):
    assert repeat["TOC"].mean() == pytest.approx(0.98, abs=0.005)
    assert repeat["BC"].mean() == pytest.approx(0.20, abs=0.005)


def test_prediction_accuracy(sd2014, repeat):
    """Forecasting the four resampled sites gives R-squared 0.884.

    Section 3.2 of the paper reports 0.90. The gap is small but it is real;
    see test_published_prediction_r_squared_is_not_reachable below.
    """
    pred = predict_power(repeat, sd2014)
    assert _r2(repeat["Pd"], pred) == pytest.approx(0.884, abs=0.002)


def test_published_prediction_r_squared_is_not_reachable(sd2014, repeat):
    """0.90 does not come out of the published data by any obvious route.

    Four routes were tried. None lands on 0.90:

      hold-out on the four resampled sites   0.884 with the printed
                                             coefficients, 0.886 refitted
      leave-one-out on the eleven training   0.658 holding the coefficients,
                                             0.403 refitting each fold
      the three 2016 sites, dropping 2019    0.979
      all fifteen observations together      0.749

    Rounding does not explain it either. Perturbing every published power
    density within its printed precision moves the hold-out R-squared only
    between about 0.883 and 0.890, an interval that excludes 0.90.

    This test pins the two nearest routes so that a future change to the code
    cannot quietly start agreeing with the paper.
    """
    hold_out = _r2(repeat["Pd"], predict_power(repeat, sd2014))
    assert abs(hold_out - 0.90) > 0.01

    loo = []
    for i in range(len(sd2014)):
        rest = sd2014.drop(sd2014.index[i])
        loo.append(float(predict_power(sd2014.iloc[[i]], rest).iloc[0]))
    assert _r2(sd2014["Pd"], pd.Series(loo)) < 0.75


def test_prediction_tracks_observation(sd2014, repeat):
    """Predicted and observed power densities are strongly correlated."""
    pred = predict_power(repeat, sd2014)
    assert repeat["Pd"].corr(pred) ** 2 > 0.95


def test_prediction_uses_training_moments(sd2014, repeat):
    """Standardising new sites with their own moments is the classic error."""
    assert not predict_power(repeat, sd2014).equals(predict_power(repeat, repeat))


# --- La Spezia and Honolulu, ESI Table S.7 ------------------------------

def test_italy_hawaii_data_loads(italy_hawaii):
    assert len(italy_hawaii) == 4
    assert set(italy_hawaii["site"]) == {"IT 1", "IT 2", "HI 1", "HI 2"}
