"""PREREG_2026-11-19_layer1-direction-batch.md: 8 direction signals on SPY alone, 2018-2023 (2024 locked). Read-only."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
s = pd.read_parquet(HERE / "spy_stock_to2023.parquet", columns=["ts", "open", "close"])
s["et"] = s.ts.dt.tz_convert("America/New_York"); s["m"] = s.et.dt.hour * 60 + s.et.dt.minute
s = s[(s.m >= 570) & (s.m < 960)].copy(); s["night"] = s.et.dt.strftime("%Y-%m-%d")
full = s.groupby("night").size(); full = set(full[full >= 380].index)
C = s.pivot_table(index="night", columns="m", values="close", aggfunc="last")
O = s[s.m == 570].set_index("night").open
last = s.sort_values("m").groupby("night").close.last()
D = pd.DataFrame({"open": O, "close": last}).sort_index(); D["prev"] = D.close.shift(1)
_dv = pd.read_csv(HERE.parent.parent / "market_data" / "hf_gemini" / "batch3" / "spy_dividends.csv")
D["prev"] = D.prev - pd.Series(dict(zip(_dv.ex_date, _dv.amount))).reindex(D.index).fillna(0.0)  # ex-dividend: compare with prev close less the dividend
D = D[D.index.isin(full) & (D.index >= "2018-01-01")].dropna()
assert D.index.max() < "2024-01-01"


def px(m):  # price at minute m = close of the bar that starts at m-1
    return C[m - 1].reindex(D.index).ffill() if (m - 1) in C else None


p935, p1000, p1200, p1355, p1530 = px(575), px(600), px(720), px(835), px(930)
p1600 = D.close
v = pd.read_parquet(HERE / "vix_daily_pre20251103.parquet", columns=["date", "open", "close"])
v["night"] = v.date.astype(str).str[:10]; v = v.set_index("night").sort_index(); v["prevc"] = v.close.shift(1)
g = pd.read_parquet(HERE / "gx" / "extra_2018_2023.parquet", columns=["night", "gx_net_open", "ev_fomc_day"]).drop_duplicates("night").set_index("night")
g = g[g.gx_net_open.notna()]

days = pd.Series(D.index, index=D.index)
mon = pd.to_datetime(days).dt.to_period("M")
rank_in_month = days.groupby(mon.values).cumcount(); size_month = days.groupby(mon.values).transform("size")
tom = (rank_in_month < 3) | (rank_in_month == size_month - 1)


def bp(a, b):
    return (b / a - 1) * 1e4


sig = {}
f30 = np.sign(p1000 / D.prev - 1)
sig["D1 first half-hour -> last half-hour"] = (f30, bp(p1530, p1600), D.index)
sig["D2 first half-hour -> rest of day"] = (f30, bp(p1000, p1600), D.index)
gi = D.index[D.index.isin(g.index)]; short = (g.gx_net_open.reindex(gi) < 0)
d3 = np.sign(p1530 / D.prev - 1).reindex(gi) * short.astype(float)
sig["D3 last half-hour momentum, short gamma"] = (d3, bp(p1530, p1600).reindex(gi), gi)
o30 = np.sign(p1000 / D.open - 1).reindex(gi); d4 = np.where(short, o30, -o30)
sig["D4 gamma-switched opening move"] = (pd.Series(d4, index=gi), bp(p1000, p1200).reindex(gi), gi)
gap = D.open / D.prev - 1
sig["D5 gap fade"] = (pd.Series(np.where(gap.abs() >= 0.003, -np.sign(gap), 0.0), index=D.index), bp(p935, p1200), D.index)
vj = (v.open / v.prevc - 1).reindex(D.index)
sig["D7 VIX jump >= 10% -> up"] = (pd.Series(np.where(vj >= 0.10, 1.0, 0.0), index=D.index), bp(p1000, p1600), D.index)
sig["D9 pre-FOMC drift"] = (g.ev_fomc_day.reindex(gi).fillna(0).astype(float), bp(p1000, p1355).reindex(gi), gi)
sig["D10 turn of month -> up"] = (pd.Series(tom.astype(float).values, index=D.index), bp(p1000, p1600), D.index)


def ols_b(df):
    X = np.column_stack([np.ones(len(df)), df.dir.to_numpy(float)]); y = df.ret.to_numpy(float)
    XtX = np.linalg.inv(X.T @ X); b = XtX @ X.T @ y; e = y - X @ b
    wk = pd.to_datetime(df.index).strftime("%G-%V"); meat = np.zeros((2, 2))
    for _, idx in pd.Series(range(len(df))).groupby(np.asarray(wk)).indices.items():
        sc = X[idx].T @ e[idx]; meat += np.outer(sc, sc)
    G = len(set(wk)); n = len(y); V = XtX @ meat @ XtX * G / (G - 1) * (n - 1) / (n - 2)
    return b[1], (b[1] / np.sqrt(V[1, 1]) if V[1, 1] > 0 else np.nan)


out = [f"SPY full sessions {len(D)} ({D.index.min()} .. {D.index.max()}); gamma days {len(gi)}"]
passed = []
for name, (dr, ret, idx) in sig.items():
    df = pd.DataFrame({"dir": pd.Series(dr, index=idx).reindex(idx).fillna(0.0), "ret": pd.Series(ret, index=idx).reindex(idx)}).dropna()
    on = df[df.dir != 0]
    b, t = ols_b(df); yr = pd.Series(df.index.str[:4].astype(int), index=df.index)
    bh1, _ = ols_b(df[yr <= 2020]); bh2, _ = ols_b(df[yr >= 2021]); brec, trec = ols_b(df[yr >= 2022])
    ys = []
    for y_ in range(2018, 2024):
        sub = df[yr == y_]
        ys.append((y_, ols_b(sub)[0] if (sub.dir != 0).sum() >= 2 else np.nan, int((sub.dir != 0).sum())))
    npos = sum(1 for _, by, _ in ys if by == by and by > 0)
    ok = b > 0 and t >= 2.8 and bh1 > 0 and bh2 > 0 and npos >= 4 and brec > 0
    if ok:
        passed.append(name)
    out += [f"{name}: signal days {len(on)} of {len(df)} (up {int((on.dir > 0).sum())}), right way {np.mean(on.dir * on.ret > 0):.0%}, "
            f"avg {np.mean(on.dir * on.ret):+.1f} bp in its direction | b {b:+.2f} bp t {t:+.2f} | halves {bh1:+.2f} / {bh2:+.2f} | 2022-23 {brec:+.2f} (t {trec:+.2f})",
            "   by year b: " + "; ".join(f"{y_} {by:+.1f} n{k}" for y_, by, k in ys),
            f"   -> {'PASS' if ok else 'FAIL'}"]
out.append(f"PASSED: {passed if passed else 'none'}")
print("\n".join(out)); (HERE / "l1_direction_batch_divfix.log").write_text("\n".join(out) + "\n")
