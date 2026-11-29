"""Layer 1b - does dealer gamma (prior-day SqueezeMetrics GEX) switch SPY between intraday momentum and mean reversion?
Written before running (spec section "Layer 1b"). Day-level. Periods reported separately: 2022-23 and 2024-25.
python -I layer1b_gamma.py <spy 1m parquet> <layer2_touches.parquet>"""
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
A = pd.read_parquet(sys.argv[1], columns=["d", "m", "close", "gex_prev"]); A["d"] = A["d"].astype(str)
C = A.pivot(index="d", columns="m", values="close").ffill(axis=1).bfill(axis=1)
gex = A.groupby("d").gex_prev.first()
days = C.index.values
prev_close = C[959].shift(1)
D = pd.DataFrame({"gex": gex.loc[days].values, "r_rod": (C[929] / prev_close - 1).values * 1e4,
                  "r_lh": (C[959] / C[929] - 1).values * 1e4}, index=days).dropna()
q = D.loc[D.index <= "2023-12-29", "gex"]
cut = [q[q > 0].quantile(1 / 2)]                                        # split positive days at their design-years median
D["grp"] = np.where(D.gex < 0, "NEGATIVE gamma", np.where(D.gex <= cut[0], "low positive", "high positive"))
print(f"GEX (prior day, $bn per 1% move): negative on {100 * (D.gex < 0).mean():.0f}% of days; positive split at {cut[0]:.2f}")


def ols(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); X = np.c_[np.ones(len(x)), x]
    b = np.linalg.lstsq(X, y, rcond=None)[0]; e = y - X @ b
    V = np.linalg.inv(X.T @ X) @ (X.T * e ** 2) @ X @ np.linalg.inv(X.T @ X)   # White robust
    return b[1], b[1] / np.sqrt(V[1, 1])


print("\nA) LATE-DAY MOMENTUM (Baltussen et al.): last-half-hour return on rest-of-day return (prior close -> 15:30)")
for per, lo, hi in (("2022-23", "2022", "2023-12-31"), ("2024-25", "2024", "2025-12-31")):
    P = D[(D.index >= lo) & (D.index <= hi)]
    for g in ("NEGATIVE gamma", "low positive", "high positive"):
        s = P[P.grp == g]
        if len(s) < 15:
            print(f"  {per} {g:15s}: {len(s)} days (too few)"); continue
        b, t = ols(s.r_rod, s.r_lh)
        hit = (np.sign(s.r_rod) == np.sign(s.r_lh)).mean()
        print(f"  {per} {g:15s}: {len(s):3d} days | slope x100 {100 * b:+6.2f} (t {t:+.2f}) | same direction {100 * hit:3.0f}% | "
              f"avg |last half hour| {s.r_lh.abs().mean():.1f} bp")

print("\nB) 30-MINUTE AUTOCORRELATION within the day (10:00-16:00), by gamma group (+ = momentum, - = mean reversion)")
r30 = pd.DataFrame({k: (C[k + 29] / C[k - 1] - 1) * 1e4 for k in range(600, 960, 30)})
for per, lo, hi in (("2022-23", "2022", "2023-12-31"), ("2024-25", "2024", "2025-12-31")):
    for g in ("NEGATIVE gamma", "low positive", "high positive"):
        idx = D[(D.index >= lo) & (D.index <= hi) & (D.grp == g)].index
        R = r30.loc[idx].values
        if len(R) < 15:
            continue
        x, y = R[:, :-1].ravel(), R[:, 1:].ravel()
        per_day = [np.corrcoef(a[:-1], a[1:])[0, 1] for a in R if np.std(a[:-1]) > 0 and np.std(a[1:]) > 0]
        pdm = np.nanmean(per_day); t = pdm / (np.nanstd(per_day) + 1e-12) * np.sqrt(len(per_day))
        print(f"  {per} {g:15s}: {len(idx):3d} days | pooled autocorr {np.corrcoef(x, y)[0, 1]:+.3f} | mean per-day {pdm:+.3f} (t {t:+.2f})")

print("\nC) LAYER 2 link: opening-range breaks - follow-through vs random levels, by gamma group (design years only)")
T = pd.read_parquet(sys.argv[2]); T = T[T.day.isin(D.index)]
T["grp"] = T.day.map(D.grp)
for g in ("NEGATIVE gamma", "low positive", "high positive"):
    a = T[(T.family == "opening range H/L (intraday)") & (T.grp == g)]; r = T[T.family.str.startswith("RANDOM") & (T.grp == g)]
    print(f"  {g:15s}: OR touches {len(a):3d} | bounce {100 * a.bounce.mean():4.1f}% vs random {100 * r.bounce.mean():4.1f}% | "
          f"follow-through after break {100 * a.follow.mean():4.1f}% vs random {100 * r.follow.mean():4.1f}%")
