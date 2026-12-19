"""Diagnostics reported in the paper."""


def variance_inflation(r_squared: float) -> float:
    """Variance inflation factor as the paper defines it: 1 / (1 - R-squared).

    Computed from the regression of TOC on BC. The paper reports 3.8 and
    concludes there is no multicollinearity problem for eqn (4).
    """
    return 1.0 / (1.0 - r_squared)
