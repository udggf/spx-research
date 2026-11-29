"""Shared scoring for layer-2 (option trade) tests: week-clustered t, deflated Sharpe, windows, risk lines."""
from math import e as E_

import numpy as np
import pandas as pd
from scipy.stats import norm


def week_t(df, col="usd"):
    w = pd.to_datetime(df.night).dt.strftime("%G-%V"); x = df[col].to_numpy(float); m = x.mean()
    s = pd.Series(x - m).groupby(w.to_numpy()).sum().to_numpy(); G = len(s)
    se = np.sqrt((s * s).sum() * G / (G - 1)) / len(x)
    return m, (m / se if se > 0 else np.nan)


def deflated_sharpe(x, n_trials):
    x = np.asarray(x, float); T = len(x); sr = x.mean() / x.std(ddof=1)
    sk = float(pd.Series(x).skew()); ku = float(pd.Series(x).kurt()) + 3
    g = 0.5772156649
    sr0 = 0.0 if n_trials <= 1 else np.sqrt(1 / (T - 1)) * ((1 - g) * norm.ppf(1 - 1 / n_trials) + g * norm.ppf(1 - 1 / (n_trials * E_)))
    z = (sr - sr0) * np.sqrt(T - 1) / np.sqrt(max(1e-12, 1 - sk * sr + (ku - 1) / 4 * sr * sr))
    return float(norm.cdf(z)), float(sr)


def windows(df, k=5, col="usd"):
    d = df.sort_values("night"); parts = np.array_split(d[col].to_numpy(float), k)
    return [float(p.mean()) for p in parts]


def risk_lines(df, col="usd"):
    d = df.sort_values("night"); x = d[col].to_numpy(float); cum = np.cumsum(x)
    dd = float((cum - np.maximum.accumulate(np.concatenate([[0], cum]))[1:]).min())
    run = worst = 0.0
    for v in x:
        run = min(0.0, run + v); worst = min(worst, run)
    return f"worst day ${x.min():.0f}, best ${x.max():.0f}, largest drawdown ${dd:.0f}, worst losing stretch ${worst:.0f}, win {np.mean(x > 0):.0%}"


def score(df, name, n_trials, col="usd"):
    m, t = week_t(df, col); dsr, sr = deflated_sharpe(df[col], n_trials); w = windows(df, 5, col)
    yr = df.night.str[:4].astype(int)
    h1 = float(df[col][yr <= 2020].mean()); h2 = float(df[col][yr >= 2021].mean()); rec = float(df[col][yr >= 2022].mean())
    checks = [m > 0 and t >= 2, dsr >= 0.95, sum(v > 0 for v in w) >= 4, h1 > 0 and h2 > 0, rec > 0]
    by = df.groupby(yr)[col].agg(["mean", "size"])
    lines = [f"{name}: n {len(df)}, mean ${m:+.2f} a trade (t {t:+.2f}), deflated Sharpe {dsr:.2f} (per-trade SR {sr:+.3f}), "
             f"windows {' '.join(f'{v:+.1f}' for v in w)}, halves {h1:+.2f} / {h2:+.2f}, 2022-2023 {rec:+.2f}",
             "  by year: " + "; ".join(f"{y} {r['mean']:+.1f} n{int(r['size'])}" for y, r in by.iterrows()),
             "  " + risk_lines(df, col),
             f"  -> {'PASS' if all(checks) else 'FAIL'} (checks: t {checks[0]}, DSR {checks[1]}, windows {checks[2]}, halves {checks[3]}, 2022-23 {checks[4]})"]
    return all(checks), lines
