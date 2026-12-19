"""Cumulative average power density from raw logger series.

The published power densities begin as voltage logger output: one CSV per
location, a `Days` column at roughly five-minute spacing, and one column per
replicate reactor. This module turns those series into the single number per
site that the regression uses.

The paper describes the reduction in section 2.3.1: power density Pd(t) is
sampled at roughly weekly intervals, averaged over the K replicates to give
Pd_bar(t), and those weekly values are averaged over W weeks, with W * dt = 90
days.

Four readings of that description were tested against the published values.
Taking each replicate's mean over the 90 days and then averaging across
replicates reproduces them most closely, and is what `cumulative_average_power`
does.

The raw CSVs are unpublished laboratory data and are NOT included in this
repository. Point `path` at your own copy.
"""
import numpy as np
import pandas as pd


def cumulative_average_power(path, replicates, days=90):
    """Cumulative average power density, mW per square metre.

    Parameters
    ----------
    path : str
        CSV with a `Days` column and one column per replicate reactor.
    replicates : list of str
        Replicate column names.
    days : int
        Window length. The paper uses 90 days (13 weekly samples).
    """
    df = pd.read_csv(path).dropna(subset=["Days"])
    window = df[df["Days"] <= days]
    # zeros are logger dropouts, not measurements of no power
    per_replicate = window[replicates].replace(0, np.nan).mean()
    return float(per_replicate.mean())


def weekly_profile(path, replicates, days=90, dt=7):
    """Pd_bar(t) at weekly sample times, as plotted in the paper's Fig. 4."""
    df = pd.read_csv(path).dropna(subset=["Days"])
    out = {}
    for t in np.arange(dt, days + 1e-9, dt):
        row = df.iloc[(df["Days"] - t).abs().argmin()]
        vals = [row[c] for c in replicates if pd.notna(row[c]) and row[c] != 0]
        if vals:
            out[float(t)] = float(np.mean(vals))
    return pd.Series(out, name="Pd_bar")
