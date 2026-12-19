"""Apply the trained model to sites it has not seen."""
import pandas as pd

from .standardize import standardize_with


def predict_power(new: pd.DataFrame, train: pd.DataFrame,
                  b_toc: float = 1.55, b_bc: float = -1.06) -> pd.Series:
    """Predict cumulative average power density for new sites.

    The predictors are standardised with the TRAINING population's mean and
    standard deviation, not the new sites' own. The prediction is returned in
    the original units (mW per square metre) by undoing the response scaling.
    """
    toc = standardize_with(new["TOC"], train["TOC"].mean(), train["TOC"].std(ddof=1))
    bc = standardize_with(new["BC"], train["BC"].mean(), train["BC"].std(ddof=1))
    z_pred = b_toc * toc + b_bc * bc
    return z_pred * train["Pd"].std(ddof=1) + train["Pd"].mean()
