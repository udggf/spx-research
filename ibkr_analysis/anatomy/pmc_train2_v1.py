#!/usr/bin/env python3
"""PREREG_2026-12-06_premarket-candle-bias_v1.md: pre-market 1-hour candle colour vs the 09:30-11:00 direction, SPY 2019-2025."""
import os, sys, glob, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
H = os.path.expanduser("~")
EARLY = {20191129, 20191224, 20201127, 20221125, 20230703, 20231124, 20240703, 20241129, 20241224, 20250703}
m = pd.concat([pd.read_parquet(x, columns=["time_key", "open", "high", "low", "close"]) for x in sorted(glob.glob(os.path.join(H, "mm", "in", "moomoo", "1m", "SPY", "*.parquet")))])
t = pd.to_datetime(m.time_key); m["di"] = (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day).astype(np.int64); m["mm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
m = m[(m.di >= 20190102) & (m.di <= 20251119) & HO.keep(m.di.to_numpy()) & ~m.di.isin(EARLY)].drop_duplicates(["di", "mm"]).set_index(["di", "mm"]).sort_index()
D = sorted(m.index.get_level_values(0).unique()); rows = []
daily = m[(m.index.get_level_values(1) >= 571) & (m.index.get_level_values(1) <= 960)].groupby(level=0).agg(h=("high", "max"), l=("low", "min"), c=("close", "last"))
cp = daily.c.shift(1); tr = np.maximum(daily.h - daily.l, np.maximum((daily.h - cp).abs(), (daily.l - cp).abs())); atr = tr.rolling(20).mean().shift(1)
for d in D:
    g = m.loc[d]
    need = [481, 540, 541, 570, 571, 600, 660]
    if any(k not in g.index for k in need) or not np.isfinite(atr.get(d, np.nan)): continue
    o_ = lambda k: float(g.loc[k, "open"]); c_ = lambda k: float(g.loc[k, "close"])          # noqa: E731
    b1 = np.sign(c_(540) - o_(481)); b2 = np.sign(c_(570) - o_(541)); b3 = np.sign(c_(600) - o_(541))
    p0 = o_(571); w = g.loc[571:660]; mv = (c_(660) / p0 - 1) * 1e4; X = 0.25 * atr[d]
    up = np.where(w.high.values >= p0 + X)[0]; dn = np.where(w.low.values <= p0 - X)[0]; fu, fd = (up[0] if len(up) else 999), (dn[0] if len(dn) else 999)
    ev = 0 if fu == fd else (1 if fu < fd else -1)
    p3 = c_(600); w3 = g.loc[601:660]; mv3 = (c_(660) / p3 - 1) * 1e4
    rows.append(dict(d=d, y=d // 10000, b1=b1, b2=b2, b3=b3, mv=mv, ev=ev, mv3=mv3))
T = pd.DataFrame(rows); out = {"days": int(len(T))}
def rate(b, y):
    k = (b != 0) & (y != 0); return float(((b == np.sign(y)) & k).sum() / max(k.sum(), 1)), int(k.sum())
for nm, b, y, mvcol in (("B1_0800_0900_vs_0930_1100", "b1", "mv", "mv"), ("B2_0900_0930_vs_0930_1100", "b2", "mv", "mv"), ("B3_0900_1000_vs_1000_1100", "b3", "mv3", "mv3")):
    r, n = rate(T[b], T[y]); signed = float((T[b] * T[mvcol]).mean())
    yrs = {str(yy): round(rate(g[b], g[y])[0] * 100, 1) for yy, g in T.groupby("y")}
    ev = rate(T[b], T["ev"]) if b != "b3" else (None, 0)
    good = sum(1 for v in yrs.values() if v >= 53)
    out[nm] = dict(direction_right_pct=round(r * 100, 1), n=n, signed_move_bp=round(signed, 2), by_year=yrs, event_right_pct=None if ev[0] is None else round(ev[0] * 100, 1),
                   event_n=ev[1], HOLDS=bool(r >= 0.55 and good >= 5 and signed >= 10))
h = m[(m.index.get_level_values(1) >= 571) & (m.index.get_level_values(1) <= 960)].reset_index()
h["hb"] = (h.mm - 571) // 60; hb = h.groupby(["di", "hb"]).agg(o=("open", "first"), c=("close", "last")).reset_index(); hb = hb[hb.hb <= 5]
hb["col"] = np.sign(hb.c - hb.o); hb["nxt"] = hb.groupby("di").col.shift(-1); k = (hb.col != 0) & hb.nxt.notna() & (hb.nxt != 0)
out["hourly_same_colour_next_hour_pct"] = round(float((hb.col[k] == hb.nxt[k]).mean() * 100), 1); out["hourly_pairs"] = int(k.sum())
json.dump(out, open(os.path.join(HERE, "pmc_result_v1.json"), "w"), indent=1); print(json.dumps(out, indent=1))
