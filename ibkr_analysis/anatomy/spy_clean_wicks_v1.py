"""Clamp bad-print wicks in SPY 1-minute bars (rule in wick_flag_v1.py: wick beyond the body > 0.4% of price and > 8x the day's median
1-minute range, with neither neighbouring minute reaching a quarter of the way into it). The flagged high becomes max(body top, neighbour
highs); the flagged low becomes min(body bottom, neighbour lows). Input / output: DataFrame with date, m, o, h, l, c (regular hours)."""
import pandas as pd


def clean(X):
    X = X.sort_values(["date", "m"]).reset_index(drop=True).copy()
    med = X.groupby("date").apply(lambda g: ((g.h - g.l) / g.c).median(), include_groups=False).reindex(X.date).values
    top, bot = X[["o", "c"]].max(axis=1), X[["o", "c"]].min(axis=1)
    g = X.groupby("date"); ph, nh, pl, nl = g.h.shift(1), g.h.shift(-1), g.l.shift(1), g.l.shift(-1)
    eu, ed = X.h - top, bot - X.l
    fu = (eu / X.c > 0.004) & (eu / X.c > 8 * med) & (ph.fillna(0) < top + 0.25 * eu) & (nh.fillna(0) < top + 0.25 * eu)
    fd = (ed / X.c > 0.004) & (ed / X.c > 8 * med) & (pl.fillna(1e9) > bot - 0.25 * ed) & (nl.fillna(1e9) > bot - 0.25 * ed)
    X.loc[fu, "h"] = pd.concat([top, ph.fillna(0), nh.fillna(0)], axis=1).max(axis=1)[fu]
    X.loc[fd, "l"] = pd.concat([bot, pl.fillna(1e9), nl.fillna(1e9)], axis=1).min(axis=1)[fd]
    X.attrs["n_clamped"] = int(fu.sum() + fd.sum())
    return X
