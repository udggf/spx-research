"""Pre-registered test: two_tier/PREREG_2026-11-20_spy-sector-1h-ridge.md. One shot.
python -I spy_sector_1h_test.py --raw ~/opt_lab/sectors/raw"""
from __future__ import annotations

import argparse
import math

import numpy as np
import pandas as pd

ETFS = ["SPY", "SMH", "XLK", "XLF", "XLV", "XLY", "XLI", "XLP", "XLE", "XLU", "XLB", "XLRE"]
BOUNDS = [959, 1059, 1159, 1259, 1359, 1459, 1559]   # price at the close of these bars = price at hh:00 (16:00 for 1559)
PENS = [0.1, 1.0, 10.0, 100.0, 1000.0]


def hourly_prices(path: str) -> pd.DataFrame:
    d = pd.read_parquet(path, columns=["ts", "close"])
    d = d[d["ts"] < pd.Timestamp("2024-01-01", tz="UTC")]                     # lock hygiene: drop 2024+ at once
    et = d["ts"].dt.tz_convert("America/New_York")
    d = d.assign(day=pd.to_datetime(et.dt.date), hm=et.dt.hour * 100 + et.dt.minute)
    d = d[(d["hm"] >= 930) & (d["hm"] <= 1559)]
    out = {}
    for b in BOUNDS:
        w = d[(d["hm"] <= b) & (d["hm"] >= b - 4)].sort_values("hm").groupby("day")["close"].last()
        out[b] = w
    return pd.DataFrame(out)


def ridge(X, y, lam):
    p = X.shape[1]; Xm = X.mean(0); ym = y.mean()
    A = (X - Xm).T @ (X - Xm) + lam * np.eye(p)
    b = np.linalg.solve(A, (X - Xm).T @ (y - ym))
    return b, ym - Xm @ b


def tline(name, x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    if len(x) < 3:
        return f"  {name:44s} n={len(x)}"
    t = x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))
    return f"  {name:44s} n={len(x):5d} mean={x.mean() * 1e4:+6.2f} bp sd={x.std(ddof=1) * 1e4:5.1f} bp t={t:+5.2f} hit={np.mean(x > 0):.3f}"


def main(raw: str) -> None:
    P = {s: hourly_prices(f"{raw}/{s}.parquet") for s in ETFS}
    days = sorted(set.intersection(*[set(P[s].dropna().index) for s in ETFS]))
    print(f"days with all 12 ETFs complete: {len(days)} ({days[0]:%Y-%m-%d} .. {days[-1]:%Y-%m-%d})")
    R = {}
    for s in ETFS:
        p = P[s].loc[days]
        R[s] = np.log(p[BOUNDS[1:]].values / p[BOUNDS[:-1]].values)              # days x 6
    rows = []
    for i, d in enumerate(days):
        for k in range(6):
            rows.append(dict(day=d, k=k, **{s: R[s][i, k] for s in ETFS}))
    H = pd.DataFrame(rows)
    # causal scaling: trailing 20-day sd of each ETF's hourly returns (previous days only)
    dsd = {s: pd.Series(R[s].std(axis=1, ddof=1) ** 2, index=days) for s in ETFS}   # daily variance of hourly returns
    for s in ETFS:
        sd = np.sqrt(dsd[s].rolling(20).mean().shift(1))
        H[f"z_{s}"] = H[s] / H["day"].map(sd).values
    H["y"] = H.groupby("day")["SPY"].shift(-1)                                 # next bar, same day
    H["ym"] = H["day"].dt.to_period("M")
    feats = [f"z_{s}" for s in ETFS]
    # gate (a): realised variance
    rv = pd.Series((R["SPY"] ** 2).sum(axis=1), index=days)
    rv5 = rv.rolling(5).mean().shift(1); med60 = rv5.rolling(60).median().shift(1)
    H["gate_rv"] = H["day"].map((rv5 > med60)).fillna(False).astype(bool)
    H["pred"] = np.nan; chosen = []
    months = sorted(H["ym"].unique())
    for m in months:
        if m < pd.Period("2017-01", "M"):
            continue
        tr = H[(H["ym"] >= m - 12) & (H["ym"] <= m - 1)].dropna(subset=feats + ["y"])
        fit_part = tr[tr["ym"] <= m - 4]; val = tr[tr["ym"] >= m - 3]
        if len(fit_part) < 200 or len(val) < 50:
            continue
        best = min(PENS, key=lambda lam: np.mean((val["y"].values - (val[feats].values @ ridge(fit_part[feats].values, fit_part["y"].values, lam)[0]
                                                                     + ridge(fit_part[feats].values, fit_part["y"].values, lam)[1])) ** 2))
        b, a = ridge(tr[feats].values, tr["y"].values, best); chosen.append(best)
        te = (H["ym"] == m) & H[feats].notna().all(axis=1)
        H.loc[te, "pred"] = H.loc[te, feats].values @ b + a
    # gate (b): |pred| above the 80th percentile of the previous 60 trading days' |pred|
    ap = H.groupby("day")["pred"].apply(lambda x: np.abs(x).values)
    thr = {}
    dl = list(ap.index)
    for j, d in enumerate(dl):
        prev = [v for v in ap.iloc[max(0, j - 60):j] if len(v)]
        allp = np.concatenate(prev) if prev else np.array([])
        allp = allp[~np.isnan(allp)]
        thr[d] = np.quantile(allp, 0.8) if len(allp) >= 100 else np.nan
    H["thr"] = H["day"].map(thr)
    H["gate_p"] = (np.abs(H["pred"]) > H["thr"]).fillna(False)
    E = H[(H["day"] >= "2017-01-01") & H["pred"].notna() & H["y"].notna()].copy()
    E["ret"] = np.sign(E["pred"]) * E["y"]
    G = E[E["gate_rv"] & E["gate_p"]]
    h1 = G[G["day"] <= "2020-12-31"]; h2 = G[G["day"] >= "2021-01-01"]
    x = G["ret"].values; t = x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))
    print(tline("PRIMARY gated trades 2017-2023 (gross)", G["ret"]))
    print(tline("  half 1 2017-2020", h1["ret"]))
    print(tline("  half 2 2021-2023", h2["ret"]))
    net = x.mean() - 2e-4
    ok = t >= 2.0 and net > 0 and h1["ret"].mean() > 0 and h2["ret"].mean() > 0
    print(f"  net of 2 bp a round trip: {net * 1e4:+.2f} bp")
    print(f"VERDICT: {'PASS' if ok else 'FAIL'} (t {t:+.2f}; bar: t >= 2.0, net > 0, both halves > 0)")
    print("beside:")
    print(tline("  ungated, all bars", E["ret"]))
    print(tline("  gate (a) realised variance only", E[E["gate_rv"]]["ret"]))
    print(tline("  gate (b) |prediction| only", E[E["gate_p"]]["ret"]))
    print(tline("  always long on the gated bars", G["y"]))
    ic = np.corrcoef(E["pred"], E["y"])[0, 1]
    print(f"  IC (pred vs next-bar SPY, all bars): {ic:+.4f}; gated trades a year: {len(G) / 7:.0f}")
    for k in range(5):
        print(tline(f"  gated, predicting bar {k + 2}", G[G["k"] == k]["ret"]))
    print("  penalties chosen:", pd.Series(chosen).value_counts().to_dict())


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--raw", required=True)
    main(ap.parse_args().raw)
