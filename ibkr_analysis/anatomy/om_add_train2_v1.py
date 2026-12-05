#!/usr/bin/env python3
"""PREREG_2026-12-05_option-money-tree_v1.md, Amendments 4 - 6: adds what a trader reads on each timeframe to om_v1 -> om_v2. Prints counts only, never a result.
Every value uses candles finished at or before the decision minute m (SPY minute labels are the END of the minute).
Windows: 1m and 5m = today so far; 1h = 2 sessions before + today; 4h = 3 sessions before + today; daily = 5 sessions before. In each window:
  place = price against the window's earlier high and low: -1 = at support, +1 = at resistance, beyond = a break (the last 5 minutes are left out of the range)
  trend = net move over the sum of all candle moves (-1 .. +1)
  rej   = lower wicks of candles in the lowest fifth of the range minus upper wicks of candles in the highest fifth, in average candle ranges
EMAs (5-minute candles, continuous across sessions): ema20 = price against the 20 EMA; ema_run = how many candles in a row stayed wholly on one side of it, up to the candle before the last;
  ema_rib = 8 EMA minus 250 EMA; ema_rej = the last candle's wick through the 20 EMA when it closed back; ema_h1 = price against the 1-hour 20 EMA; vwap = price against today's VWAP.
OM_TRUNC=1: look-ahead test (every 40th day has its prices after a random minute spoiled; rows up to that minute must not change)."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
O = os.path.join(HERE, "om_out"); R = pd.read_parquet(os.path.join(O, "om_v1.parquet")); n0 = len(R); R = R.sort_values(["di", "m"]).reset_index(drop=True); r = LC.data("SPY").sort_values(["di", "m"]).reset_index(drop=True)
TR = os.environ.get("OM_TRUNC") == "1"
if TR:
    dd = np.sort(R["di"].unique()); g_ = np.random.default_rng(3); cut = {int(d): int(g_.integers(600, 900)) for d in dd[5::40]}; bad = r["m"].to_numpy() > r["di"].map(cut).to_numpy(float)
    for c_ in ("open", "high", "low", "close", "volume"): r[c_] = np.where(bad, r[c_].to_numpy(float) * 1.37, r[c_].to_numpy(float))
    R = R[R["m"] <= R["di"].map(cut)].reset_index(drop=True); n0 = len(R)
D = {d: g[["m", "open", "high", "low", "close", "era", "volume"]].to_numpy(float) for d, g in r.groupby("di")}; days = np.array(sorted(D)); ix = {d: i for i, d in enumerate(days)}


def candles(a, k):                                                                              # k-minute candles of one session: end minute, open, high, low, close
    a = a[np.isfinite(a[:, 4])]; b = ((a[:, 0] - 571) // k).astype(int); u, f = np.unique(b, return_index=True); l = np.append(f[1:], len(a)) - 1
    return np.column_stack([np.minimum(570 + (u + 1) * k, 960), a[f, 1], np.maximum.reduceat(a[:, 2], f), np.minimum.reduceat(a[:, 3], f), a[l, 4]]) if len(a) else np.zeros((0, 5))


VC = {}                                                                                          # volume: cumulative by minute (index m - 571) and of the 5 minutes ending at each minute
for d, a in D.items(): v = np.zeros(390); jj = (a[:, 0] - 571).astype(int); ok = (jj >= 0) & (jj < 390); v[jj[ok]] = np.nan_to_num(a[ok, 6]); c = np.cumsum(v); VC[d] = (c, c - np.concatenate([np.zeros(5), c])[:390])
C = {k: {d: candles(a, k) for d, a in D.items()} for k in (1, 5, 60, 240, 390)}
EM, H1 = {}, {}                                                                                  # EMAs on the continuous 5-minute and 1-hour series of each era
for e in sorted({a[0, 5] for a in D.values()}):
    ds = [d for d in days if D[d][0, 5] == e]; cc = np.concatenate([C[5][d] for d in ds]); E_ = np.column_stack([pd.Series(cc[:, 4]).ewm(span=k, adjust=False).mean().to_numpy() for k in (8, 20, 60, 120, 250)])
    sd = np.where(cc[:, 3] > E_[:, 1], 1, np.where(cc[:, 2] < E_[:, 1], -1, 0)); rn = np.zeros(len(cc))
    for i in range(len(cc)): rn[i] = sd[i] * (abs(rn[i - 1]) + 1) if i and sd[i] != 0 and np.sign(rn[i - 1]) == sd[i] else sd[i]
    hh = np.concatenate([C[60][d] for d in ds]); eh = pd.Series(hh[:, 4]).ewm(span=20, adjust=False).mean().to_numpy(); p = q = 0
    for d in ds: EM[d] = (E_, rn, p); p += len(C[5][d]); H1[d] = (eh, q); q += len(C[60][d])


def trend(c, s0): z = np.append(c, s0); s = np.abs(np.diff(z)).sum(); return (z[-1] - z[0]) / s if s > 0 else 0.0


def rej(q, hi, lo):                                                                              # q: candles (end, o, h, l, c)
    rg = hi - lo; mr = (q[:, 2] - q[:, 3]).mean() if len(q) else 0
    if not (rg > 0 and mr > 0): return np.nan
    lw, uw = np.minimum(q[:, 1], q[:, 4]) - q[:, 3], q[:, 2] - np.maximum(q[:, 1], q[:, 4]); return float((lw[q[:, 3] <= lo + 0.2 * rg].sum() - uw[q[:, 2] >= hi - 0.2 * rg].sum()) / mr)


def place(s0, hi, lo): return float(np.clip((s0 - (hi + lo) / 2) / ((hi - lo) / 2), -4, 4)) if hi > lo else np.nan


NEW = ["pl_d", "tr_d", "rj_1", "rj_5", "pl_h1", "tr_h1", "rj_h1", "pl_h4", "tr_h4", "rj_h4", "pl_w", "tr_w", "rj_w", "wick1", "body", "body0", "ema20", "ema_run", "ema_rib", "ema_rej", "ema_h1", "vwap", "vol5", "vol_day"]; V = np.full((n0, len(NEW)), np.nan)
for d, g in R.groupby("di"):
    k = ix[d]; e = D[d][0, 5]; pv = []
    for q in range(k - 1, k - 6, -1):
        if q < 0 or D[days[q]][0, 5] != e: break
        pv.append(days[q])
    a = D[d]; m1, m5, mh, m4 = (C[x][d] for x in (1, 5, 60, 240)); vv = np.nan_to_num(a[:, 6]); cv, cpv = np.cumsum(vv), np.cumsum(np.nan_to_num(a[:, 2:5].mean(1)) * vv); E_, rn, p5 = EM[d]; eh, q6 = H1[d]
    P1, P4 = ([np.concatenate([C[x][p] for p in pv[:n][::-1]]) if len(pv) >= n else None for x, n in ((60, 2), (240, 3))]); PW = np.concatenate([C[390][p] for p in pv[::-1]]) if len(pv) >= 5 else None
    p20 = days[k - 20:k] if k >= 20 and D[days[k - 20]][0, 5] == e else None; MD, M5 = (np.median([VC[p][0] for p in p20], 0), np.median([VC[p][1] for p in p20], 0)) if p20 is not None else (None, None)
    for i, m, u in zip(g.index, g["m"], g["u"]):
        j = int((a[:, 0] <= m).sum()) - 1; b = a[a[:, 0] <= m - 5]
        if j < 1 or a[j, 0] != m or not np.isfinite(a[j, 4]) or not len(b): continue
        s0 = a[j, 4]; hi, lo = np.nanmax(b[:, 2]), np.nanmin(b[:, 3]); q1, q5 = m1[m1[:, 0] <= m], m5[m5[:, 0] <= m]; x = {"pl_d": place(s0, hi, lo), "tr_d": trend(q5[:, 4], s0), "rj_1": rej(q1, hi, lo), "rj_5": rej(q5, hi, lo)}
        for nm, P, c in (("h1", P1, mh), ("h4", P4, m4)):
            if P is None: continue
            h2, l2 = max(hi, np.nanmax(P[:, 2])), min(lo, np.nanmin(P[:, 3])); q = np.concatenate([P, c[c[:, 0] <= m]]); x["pl_" + nm], x["tr_" + nm], x["rj_" + nm] = place(s0, h2, l2), trend(q[:, 4], s0), rej(q, h2, l2)
        if PW is not None: h2, l2 = np.nanmax(PW[:, 2]), np.nanmin(PW[:, 3]); x["pl_w"], x["tr_w"], x["rj_w"] = place(s0, h2, l2), trend(PW[:, 4], s0), rej(PW, h2, l2)
        z = q1[-1]; x["wick1"] = ((min(z[1], z[4]) - z[3]) - (z[2] - max(z[1], z[4]))) / u
        if len(q5): x["body"] = (q5[-1, 4] - q5[-1, 1]) / u
        if len(q5) > 1: x["body0"] = (q5[-2, 4] - q5[-2, 1]) / u
        gi = p5 + len(q5) - 1
        if len(q5) and gi >= 1:
            ev = E_[gi]; z5 = q5[-1]; rg = z5[2] - z5[3]; x["ema20"], x["ema_run"], x["ema_rib"] = (s0 - ev[1]) / u, float(np.clip(rn[gi - 1], -40, 40)), (ev[0] - ev[4]) / u
            x["ema_rej"] = 0.0 if rg <= 0 else (ev[1] - z5[3]) / rg if z5[3] < ev[1] < z5[4] else -(z5[2] - ev[1]) / rg if z5[2] > ev[1] > z5[4] else 0.0
        gh = q6 + int((mh[:, 0] <= m).sum()) - 1
        if gh >= 0: x["ema_h1"] = (s0 - eh[gh]) / u
        if cv[j] > 0: x["vwap"] = (s0 - cpv[j] / cv[j]) / u
        jm = int(m) - 571; j5 = 570 + ((int(m) - 570) // 5) * 5 - 571                               # volume against the same clock time of the last 20 sessions (log)
        if MD is not None and MD[jm] > 0 and M5[j5] > 0: x["vol_day"], x["vol5"] = float(np.log(max(VC[d][0][jm] / MD[jm], 0.05))), float(np.log(max(VC[d][1][j5] / M5[j5], 0.05)))
        V[i] = [x.get(c, np.nan) for c in NEW]
R[NEW] = V; assert len(R) == n0
if TR:
    B = pd.read_parquet(os.path.join(O, "om_v2.parquet")).merge(R[["di", "m"]], on=["di", "m"]).sort_values(["di", "m"]).reset_index(drop=True); a_, b_ = B[NEW].to_numpy(float), R[NEW].to_numpy(float); assert len(B) == len(R)
    print("look-ahead test: rows", len(R), "days", R["di"].nunique(), "| largest difference %.2e" % np.nanmax(np.abs(a_ - b_)), "| missing-value mismatches", int((np.isnan(a_) != np.isnan(b_)).sum())); sys.exit()
R.to_parquet(os.path.join(O, "om_v2.parquet"), index=False); print("rows", n0); print(R[NEW].describe().T[["mean", "std", "min", "max"]].round(3).to_string()); print("missing", R[NEW].isna().mean().round(3).to_dict()); print("OM_ADD_END")
