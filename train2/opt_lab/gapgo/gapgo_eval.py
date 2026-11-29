"""Evaluation for PREREG_2026-11-20_smallcap-gap-and-go.md. One shot. python -I gapgo_eval.py"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd


def t_days(x: pd.Series) -> tuple:
    m, s, n = x.mean(), x.std(ddof=1), len(x)
    return m, s, m / (s / math.sqrt(n)) if n > 2 else float("nan"), n


def main():
    T = pd.read_csv("trades.csv")
    done = len(open("done.txt").read().split())
    print(f"tickers scanned: {done}; qualifying days: {len(T)}; triggered trades: {(T['ret'].notna()).sum()}")
    X = T[T["ret"].notna()].copy()
    X["day"] = pd.to_datetime(X["day"]); X = X[X["day"] < "2024-01-01"]
    X["net1"] = X["ret"] - 0.01; X["net2"] = X["ret"] - 0.02
    D = X.groupby("day")["net1"].mean()
    m, s, t, n = t_days(D)
    h1 = D[D.index <= "2019-12-31"]; h2 = D[D.index >= "2020-01-01"]
    print(f"PRIMARY per-day mean net (1% cost): {m * 100:+.3f}% (sd {s * 100:.2f}%, t {t:+.2f}, {n} trading days)")
    print(f"  2016-2019: {h1.mean() * 100:+.3f}% (t {t_days(h1)[2]:+.2f}, n {len(h1)}); 2020-2023: {h2.mean() * 100:+.3f}% (t {t_days(h2)[2]:+.2f}, n {len(h2)})")
    ok = t >= 2.0 and h1.mean() > 0 and h2.mean() > 0
    print(f"VERDICT (UPPER BOUND, survivorship-biased data): {'PASS (not ruled out)' if ok else 'FAIL (fails even on flattering data)'}")
    print("beside:")
    print(f"  trades {len(X)}; mean gross {X['ret'].mean() * 100:+.3f}%, net 1% {X['net1'].mean() * 100:+.3f}%, net 2% {X['net2'].mean() * 100:+.3f}%")
    w = X[X["ret"] > 0]; l = X[X["ret"] <= 0]
    print(f"  hit rate {len(w) / len(X):.3f}; avg win {w['ret'].mean() * 100:+.2f}%, avg loss {l['ret'].mean() * 100:+.2f}%")
    print("  exits:", X["how"].value_counts(normalize=True).round(3).to_dict())
    D2 = X.groupby("day")["net2"].mean(); print(f"  per-day mean net at 2% cost: {D2.mean() * 100:+.3f}% (t {t_days(D2)[2]:+.2f})")
    for lo, hi in ((2, 5), (5, 10), (10, 20.01)):
        b = X[(X["open"] >= lo) & (X["open"] < hi)]
        print(f"  price ${lo}-{int(hi)}: n {len(b)}, net 1% {b['net1'].mean() * 100:+.3f}%, hit {np.mean(b['ret'] > 0):.3f}")
    for lo, hi in ((0.10, 0.20), (0.20, 0.40), (0.40, 9.99)):
        b = X[(X["gap"] >= lo) & (X["gap"] < hi)]
        print(f"  gap {int(lo * 100)}-{int(hi * 100) if hi < 9 else 'up'}%: n {len(b)}, net 1% {b['net1'].mean() * 100:+.3f}%")
    print("  trades a year:", X.groupby(X["day"].dt.year).size().to_dict())
    # cash-account simulation: first trigger of each day, $2,000, 1% cost, no compounding
    first = X.sort_values(["day", "ehm"]).groupby("day").head(1)
    pnl = first.groupby(first["day"].dt.year)["net1"].sum() * 2000
    print("  cash-account sim ($2,000, first trigger a day, 1% cost) P&L by year:", {int(k): round(v) for k, v in pnl.items()},
          f"total {pnl.sum():+.0f}")


if __name__ == "__main__":
    main()
