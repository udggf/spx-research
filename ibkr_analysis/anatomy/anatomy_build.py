"""Build the trade-anatomy dataset (SPEC_2026-11-21_trade-anatomy-v1.md). python -I anatomy_build.py <spy 1m parquet> <out.parquet>"""
import sys
import time

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PARQ, OUT = sys.argv[1], sys.argv[2]
NM = 390; t0 = time.time()
cols = ["d", "m", "open", "high", "low", "close", "volume", "vix_prev", "a0_0d_call_5m", "a1_0d_put_5m", "a2_0d_call_20m", "a3_0d_put_20m",
        "a4_0d_call_60m", "a5_0d_put_60m"]
A = pd.read_parquet(PARQ, columns=cols); A["d"] = A["d"].astype(str)
DAYS = np.array(sorted(A.d.unique())); D = len(DAYS); di = {d: i for i, d in enumerate(DAYS)}
ri, mi = A.d.map(di).values, A.m.values - 570
G = {}
for c in ("open", "high", "low", "close", "volume", "a0_0d_call_5m", "a1_0d_put_5m", "a2_0d_call_20m", "a3_0d_put_20m", "a4_0d_call_60m", "a5_0d_put_60m"):
    g = np.full((D, NM), np.nan); g[ri, mi] = A[c].values; G[c] = g
for c in ("open", "high", "low", "close"):
    G[c] = pd.DataFrame(G[c].T).ffill().bfill().values.T
G["volume"] = np.nan_to_num(G["volume"])
VIX = A.groupby("d").vix_prev.first().loc[DAYS].values


def bars(tf):
    ends = list(range(tf - 1, NM, tf)) if tf < 390 else [389]
    starts = [0] + [e + 1 for e in ends[:-1]]
    H = np.stack([G["high"][:, s:e + 1].max(axis=1) for s, e in zip(starts, ends)], axis=1).ravel()
    L = np.stack([G["low"][:, s:e + 1].min(axis=1) for s, e in zip(starts, ends)], axis=1).ravel()
    O = G["open"][:, starts].ravel(); C = G["close"][:, ends].ravel()
    return np.array(ends), O, H, L, C


def ewm(x, a):
    return pd.Series(x).ewm(alpha=a, adjust=False).mean().values


def atr(H, L, C, n=14):
    pc = np.r_[C[0], C[:-1]]; tr = np.maximum(H - L, np.maximum(np.abs(H - pc), np.abs(L - pc)))
    return ewm(tr, 1 / n)


def rsi(C, p):
    d = np.diff(C, prepend=C[0]); return 100 * ewm(np.clip(d, 0, None), 1 / p) / (ewm(np.clip(d, 0, None), 1 / p) + ewm(np.clip(-d, 0, None), 1 / p) + 1e-12)


def adx(H, L, C, n=14):
    up, dn = np.diff(H, prepend=H[0]), -np.diff(L, prepend=L[0])
    pdm = np.where((up > dn) & (up > 0), up, 0.0); mdm = np.where((dn > up) & (dn > 0), dn, 0.0)
    a = atr(H, L, C, n) + 1e-12; pdi, mdi = 100 * ewm(pdm, 1 / n) / a, 100 * ewm(mdm, 1 / n) / a
    return ewm(100 * np.abs(pdi - mdi) / (pdi + mdi + 1e-12), 1 / n)


def zigzag(H, L, A_, k=1.5):
    """causal swings: returns regime (+1 HH&HL, -1 LH&LL, 0), last swing high, last swing low, high/low just confirmed"""
    n = len(H); reg = np.zeros(n); lsh = np.full(n, np.nan); lsl = np.full(n, np.nan); hs, ls = [], []
    d, ext = 1, H[0]
    newh = np.zeros(n); newl = np.zeros(n)
    for i in range(n):
        thr = k * A_[i]
        if d == 1:
            if H[i] > ext:
                ext = H[i]
            elif ext - L[i] >= thr:
                hs.append(ext); d, ext = -1, L[i]; newh[i] = 1
        else:
            if L[i] < ext:
                ext = L[i]
            elif H[i] - ext >= thr:
                ls.append(ext); d, ext = 1, H[i]; newl[i] = 1
        if len(hs) >= 2 and len(ls) >= 2:
            reg[i] = 1 if (hs[-1] > hs[-2] and ls[-1] > ls[-2]) else (-1 if (hs[-1] < hs[-2] and ls[-1] < ls[-2]) else 0)
        lsh[i] = hs[-1] if hs else np.nan; lsl[i] = ls[-1] if ls else np.nan
        if len(hs) >= 2:
            newh[i] = newh[i] * (2 if abs(hs[-1] / hs[-2] - 1) <= 0.0015 else 1)     # 2 = double top just confirmed
        if len(ls) >= 2:
            newl[i] = newl[i] * (2 if abs(ls[-1] / ls[-2] - 1) <= 0.0015 else 1)
    return reg, lsh, lsl, newh, newl


DEC = np.arange(30, 331, 5)
dd, mm = np.repeat(np.arange(D), len(DEC)), np.tile(DEC, D)
R = {"day": DAYS[dd], "m": mm}


def at(tf, ends, arr, lag=0):
    nb = len(ends); idx = dd * nb + (np.searchsorted(ends, mm, side="right") - 1) - lag
    return np.where(idx >= 0, arr[np.clip(idx, 0, None)], np.nan)


# ---- Layer 1: regime on 1-hour and daily ----
for tf, tag in ((60, "1h"), (390, "d")):
    ends, O, H, L, C = bars(tf); a = atr(H, L, C)
    reg, lsh, lsl, _, _ = zigzag(H, L, a)
    ma20, ma50 = pd.Series(C).rolling(20).mean().values, pd.Series(C).rolling(50).mean().values
    align = np.where((C > ma20) & (ma20 > ma50), 1, np.where((C < ma20) & (ma20 < ma50), -1, 0))
    slope = (ma20 - np.r_[np.full(5, np.nan), ma20[:-5]]) / a
    volp = pd.Series(a / C).rolling(100, min_periods=30).rank(pct=True).values
    for name, arr in (("reg", reg), ("align", align), ("slope", slope), ("adx", adx(H, L, C)), ("volpct", volp), ("swing_hi", lsh), ("swing_lo", lsl)):
        R[f"{name}_{tag}"] = at(tf, ends, arr)
R["vix"] = VIX[dd]

# ---- Layer 2: momentum on 15-min and 5-min; Layer 4 setups on 15-min ----
for tf in (15, 5):
    ends, O, H, L, C = bars(tf); a = atr(H, L, C); r14 = rsi(C, 14)
    roc = (C - np.r_[np.full(3, np.nan), C[:-3]]) / a
    macd = ewm(C, 2 / 13) - ewm(C, 2 / 27); hist = macd - ewm(macd, 2 / 10)
    sgn = np.sign(np.diff(C, prepend=C[0])); cons = np.zeros(len(C))
    for i in range(1, len(C)):
        cons[i] = cons[i - 1] + sgn[i] if sgn[i] != 0 and np.sign(cons[i - 1]) in (0, sgn[i]) else sgn[i]
    hh20 = pd.Series(H).rolling(20).max().shift(1).values; ll20 = pd.Series(L).rolling(20).min().shift(1).values
    rmax = pd.Series(r14).rolling(20).max().shift(1).values; rmin = pd.Series(r14).rolling(20).min().shift(1).values
    div = np.where((H > hh20) & (r14 < rmax - 5), -1, np.where((L < ll20) & (r14 > rmin + 5), 1, 0))
    state = np.where((roc > 1) & (hist > 0) & (np.diff(hist, prepend=hist[0]) > 0), 2, np.where(roc > 0.5, 1,
             np.where((roc < -1) & (hist < 0) & (np.diff(hist, prepend=hist[0]) < 0), -2, np.where(roc < -0.5, -1, 0))))
    for name, arr in (("roc3", roc), ("rsi14", r14), ("rsi14_slope", r14 - np.r_[np.full(5, np.nan), r14[:-5]]), ("macdh", hist / a),
                      ("macdh_chg", np.diff(hist, prepend=hist[0]) / a), ("consec", cons), ("div", div), ("mom", state), ("atr", a)):
        R[f"{name}_{tf}"] = at(tf, ends, arr)
    if tf == 15:
        e_last = at(tf, ends, np.tile(np.array(ends), D)); fresh = (mm - e_last) < 5         # 15-min bar closed in the last 5 min
        ma = pd.Series(C).rolling(20).mean().values; sd = pd.Series(C).rolling(20).std(ddof=0).values; r6 = rsi(C, 6)
        hh21 = pd.Series(H).rolling(21).max().values; ll21 = pd.Series(L).rolling(21).min().values
        mid = ewm(np.where(hh21 - ll21 > 0, (C - ll21) / np.where(hh21 - ll21 > 0, hh21 - ll21, 1) * 100, 50), 1 / 5)
        top = (C > ma + 2 * sd) & (r6 > 80) & (mid > 80); bot = (C < ma - 2 * sd) & (r6 < 25) & (mid < 20)
        rev = np.where(top & ~np.r_[False, top[:-1]], -1, np.where(bot & ~np.r_[False, bot[:-1]], 1, 0))
        _, _, _, newh, newl = zigzag(H, L, a)
        dbl = np.where(newh == 2, -1, np.where(newl == 2, 1, 0))
        R["pb_15"] = at(tf, ends, (C - (ma - 2 * sd)) / (4 * sd + 1e-12))
        R["set_rev_bb"] = np.where(fresh, at(tf, ends, rev), 0)
        R["set_double"] = np.where(fresh, at(tf, ends, dbl), 0)
        R["set_div"] = np.where(fresh, at(tf, ends, np.where(div != np.r_[0, div[:-1]], div, 0)), 0)
        r14min3 = pd.Series(r14).rolling(3).min().values; r14max3 = pd.Series(r14).rolling(3).max().values
        upbar = np.diff(C, prepend=C[0]) > 0
        R["_pull_long"] = at(tf, ends, ((r14min3 <= 40) & upbar).astype(float)); R["_pull_short"] = at(tf, ends, ((r14max3 >= 60) & ~upbar).astype(float))
        R["_fresh15"] = fresh; R["_close15"] = at(tf, ends, C); R["_roc15"] = at(tf, ends, roc)

# ---- Layer 3: location ----
close, high, low = G["close"], G["high"], G["low"]
px = close[dd, mm]
pdh, pdl, pdc = np.r_[np.nan, high[:-1].max(axis=1)][dd], np.r_[np.nan, low[:-1].min(axis=1)][dd], np.r_[np.nan, close[:-1, -1]][dd]
orh, orl = high[:, :30].max(axis=1)[dd], low[:, :30].min(axis=1)[dd]
tp = (G["high"] + G["low"] + G["close"]) / 3; vw = np.cumsum(tp * G["volume"], axis=1) / np.maximum(np.cumsum(G["volume"], axis=1), 1)
vwap = vw[dd, mm]
for name, lvl in (("pdh", pdh), ("pdl", pdl), ("pdc", pdc), ("orh", orh), ("orl", orl), ("vwap", vwap), ("sw_hi1h", R["swing_hi_1h"]), ("sw_lo1h", R["swing_lo_1h"])):
    R[f"dist_{name}"] = (px / lvl - 1) * 1e4

# ---- Layer 4 continuation setups (need regime) ----
R["set_pullback"] = np.where(R["_fresh15"] & (R["reg_1h"] == 1) & (R["_pull_long"] == 1), 1,
                             np.where(R["_fresh15"] & (R["reg_1h"] == -1) & (R["_pull_short"] == 1), -1, 0))
brk = np.zeros(len(dd))
up_lvl, dn_lvl = np.fmax(orh, pdh), np.fmin(orl, pdl)
seen_up, seen_dn = set(), set()
for i in np.argsort(dd * 1000 + mm, kind="stable"):
    if not R["_fresh15"][i]:
        continue
    d_ = dd[i]
    if d_ not in seen_up and R["_close15"][i] > up_lvl[i] and R["_roc15"][i] > 0:
        brk[i] = 1; seen_up.add(d_)
    elif d_ not in seen_dn and R["_close15"][i] < dn_lvl[i] and R["_roc15"][i] < 0:
        brk[i] = -1; seen_dn.add(d_)
R["set_breakout"] = brk

# ---- outcomes: SPY moves from the entry (close of minute m+1), excursions, option results ----
e = mm + 1
ent = close[dd, e]
for h in (15, 30, 60):
    R[f"fwd_{h}"] = (close[dd, np.minimum(e + h, 389)] / ent - 1) * 1e4
R["fwd_close"] = (close[dd, 385] / ent - 1) * 1e4
mfe = np.full(len(dd), np.nan); mae = np.full(len(dd), np.nan)
for i in range(len(dd)):
    s, t_ = e[i] + 1, min(e[i] + 60, 389)
    mfe[i] = (high[dd[i], s:t_ + 1].max() / ent[i] - 1) * 1e4; mae[i] = (low[dd[i], s:t_ + 1].min() / ent[i] - 1) * 1e4
R["up_max_60"], R["down_max_60"] = mfe, mae
for k, c in (("c5", "a0_0d_call_5m"), ("p5", "a1_0d_put_5m"), ("c20", "a2_0d_call_20m"), ("p20", "a3_0d_put_20m"), ("c60", "a4_0d_call_60m"), ("p60", "a5_0d_put_60m")):
    R[f"opt_{k}"] = G[c][dd, mm] / 10 - 2.0                        # per contract, after a $2 spread charge
df = pd.DataFrame({k: v for k, v in R.items() if not k.startswith("_")})
df.to_parquet(OUT, index=False)
print(f"anatomy rows {len(df):,}, columns {df.shape[1]} in {time.time() - t0:.0f}s -> {OUT}")
for s in ("set_rev_bb", "set_double", "set_div", "set_pullback", "set_breakout"):
    print(f"  {s}: {int((df[s] != 0).sum())} signals ({int((df[s] == 1).sum())} up / {int((df[s] == -1).sum())} down)")
print("  1-hour regime share:", df.reg_1h.value_counts(normalize=True).round(3).to_dict(), "| daily:", df.reg_d.value_counts(normalize=True).round(3).to_dict())
