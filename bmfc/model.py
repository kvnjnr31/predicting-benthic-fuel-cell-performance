"""The regression models of the paper."""
import pandas as pd
import statsmodels.api as sm

from .standardize import standardize


def fit_power_model(df: pd.DataFrame):
    """Fit eqn (4): standardised power density on standardised TOC and BC.

    Published fit on the 11 San Diego Bay sites sampled in 2014:
    B_TOC = 1.55, B_BC = -1.06, R-squared 0.71 (ESI Table S.3).
    """
    X = sm.add_constant(pd.DataFrame({
        "TOC": standardize(df["TOC"]),
        "BC": standardize(df["BC"]),
    }))
    return sm.OLS(standardize(df["Pd"]), X).fit()


def fit_simple(df: pd.DataFrame, predictor: str, response: str = "Pd",
               standardized: bool = True):
    """Fit one standardised predictor against one response."""
    x = df[predictor]
    y = df[response]
    if standardized:
        x, y = standardize(x), standardize(y)
    return sm.OLS(y, sm.add_constant(x.rename(predictor))).fit()
