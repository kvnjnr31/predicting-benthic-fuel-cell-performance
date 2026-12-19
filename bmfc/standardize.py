"""Standardisation used by the paper.

The paper puts the response and predictors in "standardized form, having zero
mean and vector length one" (section 2.3.2). The correlation transformation

    x* = (x - mean(x)) / (sd(x) * sqrt(n - 1))

gives vectors of unit length. The sqrt(n - 1) is common to both sides of the
regression and cancels, so the fitted coefficients are identical to those from
a plain z-score. This module uses the z-score form, which is what reproduces
the published 1.55 and -1.06.

Sample standard deviation (ddof=1) is used throughout, matching MATLAB's std.
"""
import pandas as pd


def standardize(x: pd.Series) -> pd.Series:
    """Centre and scale by the sample standard deviation."""
    return (x - x.mean()) / x.std(ddof=1)


def standardize_with(x: pd.Series, mean: float, sd: float) -> pd.Series:
    """Standardise using a mean and sd supplied from elsewhere.

    Used when applying a trained model to new sites: the paper standardises
    the new TOC and BC "using the population means and standard deviations
    from the 2014 data" (section 3.2), not the new sites' own moments.
    """
    return (x - mean) / sd
