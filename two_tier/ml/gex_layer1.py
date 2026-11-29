"""PREREG_2026-11-19_gex-layer1-volatility.md: does pre-open dealer gamma predict SPY's day size beyond VIX and recent
movement? SPY alone, 2018-2023 (2024 locked). Read-only. Run with polymarket-weather-bot/.venv python -I."""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
g = pd.read_parquet(HERE / "gx" / "extra_2018_2023.parquet", columns=["night", "gx_net_open", "gx_net_norm", "sq_gex"]).drop_duplicates("night")
g = g[g.gx_net_open.notna()]
assert g.night.max() < "2024-01-01"

s = pd.read_parquet(HERE / "spy_stock_to2023.parquet", columns=["ts", "open", "close"])
s["et"] = s.ts.dt.tz_convert("America/New_York"); m = s.et.dt.hour * 60 + s.et.dt.minute
s = s[(m >= 570) & (m < 960)].copy(); s["night"] = s.et.dt.strftime("%Y-%m-%d")
assert s.night.max() < "2024-01-01"
day = []
for d, b in s.groupby("night"):
    if len(b) < 380:
        continue
    c = np.log(b.close.to_numpy(float)); r = np.diff(np.concatenate([[np.log(float(b.open.iloc[0]))], c]))
    day.append(dict(night=d, rv=float(np.sqrt((r * r).sum()) * np.sqrt(252)), oc=abs(float(b.close.iloc[-1]) / float(b.open.iloc[0]) - 1)))
D = pd.DataFrame(day).sort_values("night")
D["rv5"] = D.rv.shift(1).rolling(5).mean()

v = pd.read_parquet(HERE / "vix_daily_pre20251103.parquet", columns=["date", "close"])
v["night"] = v.date.astype(str).str[:10]; v = v.sort_values("night"); v["vixprev"] = v.close.shift(1) / 100
D = D.merge(v[["night", "vixprev"]], on="night").merge(g, on="night")
D = D.dropna(subset=["rv5", "vixprev"])
D["y"] = np.log(D.rv / D.vixprev); D["c"] = np.log(D.rv5 / D.vixprev); D["SHORT"] = (D.gx_net_open < 0).astype(float)
D["y_oc"] = np.log(D.oc.clip(lower=1e-5) / (D.vixprev / np.sqrt(252)))
D["year"] = D.night.str[:4].astype(int); D["week"] = pd.to_datetime(D.night).dt.strftime("%G-%V")


def ols(df, ycol, xcols):
    X = np.column_stack([np.ones(len(df))] + [df[x].to_numpy(float) for x in xcols]); y = df[ycol].to_numpy(float)
    XtX = np.linalg.inv(X.T @ X); b = XtX @ X.T @ y; e = y - X @ b
    meat = np.zeros((X.shape[1], X.shape[1]))
    for _, idx in df.reset_index(drop=True).groupby(df.week.to_numpy()).indices.items():
        sc = X[idx].T @ e[idx]; meat += np.outer(sc, sc)
    G = len(set(df.week)); k = X.shape[1]; n = len(y)
    V = XtX @ meat @ XtX * G / (G - 1) * (n - 1) / (n - k)
    return b[1], b[1] / np.sqrt(V[1, 1])


def spearman(a, b):
    return float(pd.Series(a).rank().corr(pd.Series(b).rank()))


out = [f"days {len(D)} ({D.night.min()} .. {D.night.max()}), short-gamma days {int(D.SHORT.sum())}",
       f"mean y (ln realised/VIX-implied): short-gamma {D.y[D.SHORT == 1].mean():+.3f}, long-gamma {D.y[D.SHORT == 0].mean():+.3f}"]
b, t = ols(D, "y", ["SHORT", "c"]); out.append(f"PRIMARY  y = a + b*SHORT + g*c: b {b:+.3f} (x{np.exp(b):.2f} realised), t {t:+.2f}")
h1 = D[D.year <= 2020]; h2 = D[D.year >= 2021]
bh1, th1 = ols(h1, "y", ["SHORT", "c"]); bh2, th2 = ols(h2, "y", ["SHORT", "c"])
out.append(f"halves: 2018-2020 b {bh1:+.3f} t {th1:+.2f} (n {len(h1)}); 2021-2023 b {bh2:+.3f} t {th2:+.2f} (n {len(h2)})")
yrs = []
for y_, gdf in D.groupby("year"):
    by, ty = ols(gdf, "y", ["SHORT", "c"]); yrs.append((y_, by, ty, len(gdf), int(gdf.SHORT.sum())))
out.append("by year: " + "; ".join(f"{y_} b {by:+.3f} t {ty:+.1f} n{n} short{k}" for y_, by, ty, n, k in yrs))
pos_years = sum(by > 0 for _, by, _, _, _ in yrs)
ok = (b > 0 and t >= 2) and (bh1 > 0 and bh2 > 0) and pos_years >= 4
out.append(f"VERDICT: {'PASS' if ok else 'FAIL'} (t>=2: {b > 0 and t >= 2}; both halves: {bh1 > 0 and bh2 > 0}; years positive {pos_years}/6)")
out.append("--- beside, not second chances ---")
b0, t0 = ols(D, "y", ["SHORT"]); out.append(f"raw, no control: b {b0:+.3f} t {t0:+.2f}")
bo, to = ols(D, "y_oc", ["SHORT", "c"]); out.append(f"open-to-close move instead of RV: b {bo:+.3f} t {to:+.2f}")
out.append(f"rank corr gx_net_norm vs y: {spearman(D.gx_net_norm, D.y):+.3f}; vs y after control (resid): "
           f"{spearman(D.gx_net_norm, D.y - np.polyval(np.polyfit(D.c, D.y, 1), D.c)):+.3f}")
D["SQLOW"] = (D.sq_gex < D.sq_gex.median()).astype(float); Dq = D.dropna(subset=["sq_gex"])
bq, tq = ols(Dq, "y", ["SQLOW", "c"]); out.append(f"SqueezeMetrics GEX below median (yesterday's): b {bq:+.3f} t {tq:+.2f} (n {len(Dq)})")
out.append(f"control alone: realised/implied follows recent movement, g from primary fit shown via raw-vs-controlled b ({b0:+.3f} -> {b:+.3f})")
print("\n".join(out))
(HERE / "gex_layer1.log").write_text("\n".join(out) + "\n")
