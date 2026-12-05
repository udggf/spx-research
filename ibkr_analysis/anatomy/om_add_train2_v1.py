#!/usr/bin/env python3
"""PREREG_2026-12-05_option-money-tree_v1.md, Amendments 4 and 5: adds what a trader reads on each timeframe to om_v1 -> om_v2. Prints counts only, never a result.
Every value uses candles finished at or before the decision minute m (SPY minute labels are the END of the minute).
Windows: 1m and 5m = today so far; 1h = 2 sessions before + today; 4h = 3 sessions before + today; daily = 5 sessions before. In each window:
  place = price against the window's earlier high and low: -1 = at support, +1 = at resistance, beyond = a break (the last 5 minutes are left out of the range)
  trend = net move over the sum of all candle moves (-1 .. +1)
  rej   = lower wicks of candles in the lowest fifth of the range minus upper wicks of candles in the highest fifth, in average candle ranges"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
O = os.path.join(HERE, "om_out"); R = pd.read_parquet(os.path.join(O, "om_v1.parquet")); n0 = len(R); R = R.sort_values(["di", "m"]).reset_index(drop=True); r = LC.data("SPY").sort_values(["di", "m"])
TR = os.environ.get("OM_TRUNC") == "1"                                                          # look-ahead test: every 7th day has its prices after a random minute spoiled; rows up to that minute must not change
if TR:
    dd = np.sort(R["di"].unique()); g_ = np.random.default_rng(3); cut = {int(d): int(g_.integers(600, 900)) for d in dd[3::7]}; bad = r["m"].to_numpy() > r["di"].map(cut).to_numpy(float); r.loc[bad, ["open", "high", "low", "close"]] *= 1.37
    R = R[R["m"] <= R["di"].map(cut)].reset_index(drop=True); n0 = len(R)
D = {d: g[["m", "open", "high", "low", "close", "era"]].to_numpy(float) for d, g in r.groupby("di")}; days = np.array(sorted(D)); ix = {d: i for i, d in enumerate(days)}


def candles(a, k):                                                                              # k-minute candles of one session: end minute, open, high, low, close
    a = a[np.isfinite(a[:, 4])]; b = ((a[:, 0] - 571) // k).astype(int); u, f = np.unique(b, return_index=True); l = np.append(f[1:], len(a)) - 1
    return np.column_stack([np.minimum(570 + (u + 1) * k, 960), a[f, 1], np.maximum.reduceat(a[:, 2], f), np.minimum.reduceat(a[:, 3], f), a[l, 4]]) if len(a) else np.zeros((0, 5))


C = {k: {d: candles(a, k) for d, a in D.items()} for k in (1, 5, 60, 240, 390)}


def trend(c, s0): z = np.append(c, s0); s = np.abs(np.diff(z)).sum(); return (z[-1] - z[0]) / s if s > 0 else 0.0


def rej(q, hi, lo):                                                                              # q: candles (end, o, h, l, c)
    rg = hi - lo; mr = (q[:, 2] - q[:, 3]).mean() if len(q) else 0
    if not (rg > 0 and mr > 0): return np.nan
    lw, uw = np.minimum(q[:, 1], q[:, 4]) - q[:, 3], q[:, 2] - np.maximum(q[:, 1], q[:, 4]); return float((lw[q[:, 3] <= lo + 0.2 * rg].sum() - uw[q[:, 2] >= hi - 0.2 * rg].sum()) / mr)


def place(s0, hi, lo): return float(np.clip((s0 - (hi + lo) / 2) / ((hi - lo) / 2), -4, 4)) if hi > lo else np.nan


NEW = ["pl_d", "tr_d", "rj_1", "rj_5", "pl_h1", "tr_h1", "rj_h1", "pl_h4", "tr_h4", "rj_h4", "pl_w", "tr_w", "rj_w", "wick1", "body", "body0"]; V = np.full((n0, len(NEW)), np.nan)
for d, g in R.groupby("di"):
    k = ix[d]; e = D[d][0, 5]; pv = []
    for q in range(k - 1, k - 6, -1):
        if q < 0 or D[days[q]][0, 5] != e: break
        pv.append(days[q])
    a = D[d]; m1, m5, mh, m4 = (C[x][d] for x in (1, 5, 60, 240))
    P1, P4 = ([np.concatenate([C[x][p] for p in pv[:n][::-1]]) if len(pv) >= n else None for x, n in ((60, 2), (240, 3))]); PW = np.concatenate([C[390][p] for p in pv[::-1]]) if len(pv) >= 5 else None
    for i, m, u in zip(g.index, g["m"], g["u"]):
        w = a[:, 0] <= m; j = int(w.sum()) - 1
        if j < 1 or a[j, 0] != m or not np.isfinite(a[j, 4]): continue
        s0 = a[j, 4]; b = a[a[:, 0] <= m - 5]; hi, lo = np.nanmax(b[:, 2]), np.nanmin(b[:, 3]); q1, q5 = m1[m1[:, 0] <= m], m5[m5[:, 0] <= m]; x = {"pl_d": place(s0, hi, lo), "tr_d": trend(q5[:, 4], s0), "rj_1": rej(q1, hi, lo), "rj_5": rej(q5, hi, lo)}
        for nm, P, c in (("h1", P1, mh), ("h4", P4, m4)):
            if P is None: continue
            h2, l2 = max(hi, P[:, 2].max()), min(lo, P[:, 3].min()); q = np.concatenate([P, c[c[:, 0] <= m]]); x["pl_" + nm], x["tr_" + nm], x["rj_" + nm] = place(s0, h2, l2), trend(q[:, 4], s0), rej(q, h2, l2)
        if PW is not None: h2, l2 = PW[:, 2].max(), PW[:, 3].min(); x["pl_w"], x["tr_w"], x["rj_w"] = place(s0, h2, l2), trend(PW[:, 4], s0), rej(PW, h2, l2)
        z = q1[-1]; x["wick1"] = ((min(z[1], z[4]) - z[3]) - (z[2] - max(z[1], z[4]))) / u
        if len(q5): x["body"] = (q5[-1, 4] - q5[-1, 1]) / u
        if len(q5) > 1: x["body0"] = (q5[-2, 4] - q5[-2, 1]) / u
        V[i] = [x.get(c, np.nan) for c in NEW]
R[NEW] = V; assert len(R) == n0
if TR:
    B = pd.read_parquet(os.path.join(O, "om_v2.parquet")).merge(R[["di", "m"]], on=["di", "m"]).sort_values(["di", "m"]).reset_index(drop=True); a_, b_ = B[NEW].to_numpy(float), R[NEW].to_numpy(float); assert len(B) == len(R)
    print("look-ahead test: rows", len(R), "days", R["di"].nunique(), "| largest difference %.2e" % np.nanmax(np.abs(a_ - b_)), "| missing-value mismatches", int((np.isnan(a_) != np.isnan(b_)).sum())); sys.exit()
R.to_parquet(os.path.join(O, "om_v2.parquet"), index=False); print("rows", n0); print(R[NEW].describe().T[["mean", "std", "min", "max"]].round(3).to_string()); print("missing", R[NEW].isna().mean().round(3).to_dict()); print("OM_ADD_END")
