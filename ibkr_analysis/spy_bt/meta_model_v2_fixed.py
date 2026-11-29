"""PREREG_2026-11-21_strategy-search.md. python -I strategy_search.py <spy 1m parquet>"""
import itertools
import math
import os
import sys
import time

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PARQ = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
M0, NM = 570, 390
STRESS = 2.0
DESIGN_END, VALID_START = "2023-12-29", "2024-01-02"
t0 = time.time()

cols = ["d", "m", "gex_prev", "vix_prev", "open", "high", "low", "close", "a0_0d_call_5m", "a1_0d_put_5m", "a2_0d_call_20m", "a3_0d_put_20m",
        "a4_0d_call_60m", "a5_0d_put_60m"]
A = pd.read_parquet(PARQ, columns=cols); A["d"] = A["d"].astype(str)
DAYS = np.array(sorted(A.d.unique())); D = len(DAYS); di = {d: i for i, d in enumerate(DAYS)}
ri, mi = A.d.map(di).values, (A.m.values - M0)
G = {}
GEX = A.groupby("d").gex_prev.first().reindex(None).values if False else None
for c in cols[4:]:
    g = np.full((D, NM), np.nan); g[ri, mi] = A[c].values; G[c] = g
for c in ("open", "high", "low", "close"):
    G[c] = pd.DataFrame(G[c].T).ffill().bfill().values.T          # fill gaps inside each day
LAB = {(5, "C"): G["a0_0d_call_5m"], (5, "P"): G["a1_0d_put_5m"], (20, "C"): G["a2_0d_call_20m"], (20, "P"): G["a3_0d_put_20m"],
       (60, "C"): G["a4_0d_call_60m"], (60, "P"): G["a5_0d_put_60m"]}
GEX = A.groupby("d").gex_prev.first().loc[DAYS].values; VIX = A.groupby("d").vix_prev.first().loc[DAYS].values
OPEN0 = G["open"][:, 0]
print(f"loaded {D} days in {time.time() - t0:.0f}s", flush=True)


def bars(ends):
    """Continuous bar series across days for bar-end minutes `ends` (offsets 0..389)."""
    starts = [0] + [e + 1 for e in ends[:-1]]
    H = np.stack([G["high"][:, s:e + 1].max(axis=1) for s, e in zip(starts, ends)], axis=1)
    L = np.stack([G["low"][:, s:e + 1].min(axis=1) for s, e in zip(starts, ends)], axis=1)
    C = G["close"][:, ends]
    return H.ravel(), L.ravel(), C.ravel(), np.tile(np.array(ends), D), np.repeat(np.arange(D), len(ends))


def rsi(c, p):
    s = pd.Series(c); d = s.diff()
    up = d.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * up / (up + dn)).values


def new0_mid(h, l, c):
    hh = pd.Series(h).rolling(21, min_periods=21).max().values; ll = pd.Series(l).rolling(21, min_periods=21).min().values
    rng = hh - ll; rsv = np.where(rng > 0, (c - ll) / np.where(rng > 0, rng, 1) * 100, 50.0)
    return pd.Series(rsv).ewm(alpha=1 / 5, adjust=False).mean().values



import xgboost as xgb
DX = pd.read_parquet(PARQ, columns=["d", "dix_prev"]).assign(d=lambda x: x.d.astype(str)).groupby("d").dix_prev.first().loc[DAYS].values

def tf_feats(tf):
    ends = list(range(tf - 1, NM, tf)) if tf < 240 else ([239, 389] if tf == 240 else [389])
    starts = [0] + [e + 1 for e in ends[:-1]]
    H, L, C, END, DAY = bars(ends)
    O = G["open"][:, starts].ravel()
    s = pd.Series(C); ma = s.rolling(20, min_periods=20).mean(); sd = s.rolling(20, min_periods=20).std(ddof=0)
    up, lo = ma + 2 * sd, ma - 2 * sd
    f = {"pb": ((C - lo) / (up - lo)).values, "bw": ((up - lo) / ma).values, "r6": rsi(C, 6), "r12": rsi(C, 12), "r24": rsi(C, 24),
         "dma": (C / ma - 1).values}
    def rsv(n):
        hh = pd.Series(H).rolling(n, min_periods=n).max().values; ll = pd.Series(L).rolling(n, min_periods=n).min().values
        rg = hh - ll; return np.where(rg > 0, (C - ll) / np.where(rg > 0, rg, 1) * 100, 50.0)
    f["n0s"] = pd.Series(pd.Series(rsv(8)).ewm(alpha=1/3, adjust=False).mean()).ewm(alpha=1/3, adjust=False).mean().values
    f["n0m"] = pd.Series(rsv(21)).ewm(alpha=1/5, adjust=False).mean().values
    f["n0l"] = pd.Series(rsv(55)).ewm(alpha=1/5, adjust=False).mean().values
    if tf >= 5:                                                   # candlesticks
        rg = np.maximum(H - L, 1e-9); body = C - O; ab = np.abs(body)
        br, ur, lr = ab / rg, (H - np.maximum(O, C)) / rg, (np.minimum(O, C) - L) / rg
        tr3 = C / np.r_[np.full(3, np.nan), C[:-3]] - 1
        pb_, po, pc = np.r_[np.nan, body[:-1]], np.r_[np.nan, O[:-1]], np.r_[np.nan, C[:-1]]
        p2b, p2o, p2c, p2br = np.r_[np.full(2, np.nan), body[:-2]], np.r_[np.full(2, np.nan), O[:-2]], np.r_[np.full(2, np.nan), C[:-2]], np.r_[np.full(2, np.nan), br[:-2]]
        pbr = np.r_[np.nan, br[:-1]]
        f.update({"cb_body": br, "cb_up": ur, "cb_lo": lr, "cb_clv": (C - L) / rg,
                  "cp_doji": (ab <= 0.1 * rg).astype(float),
                  "cp_hammer": ((lr >= 0.6) & (ur <= 0.15) & (br <= 0.35) & (tr3 < 0)).astype(float),
                  "cp_star": ((ur >= 0.6) & (lr <= 0.15) & (br <= 0.35) & (tr3 > 0)).astype(float),
                  "cp_bull_eng": ((pb_ < 0) & (body > 0) & (O <= pc) & (C >= po)).astype(float),
                  "cp_bear_eng": ((pb_ > 0) & (body < 0) & (O >= pc) & (C <= po)).astype(float),
                  "cp_morning": ((p2b < 0) & (p2br >= 0.5) & (pbr <= 0.3) & (body > 0) & (C > (p2o + p2c) / 2)).astype(float),
                  "cp_evening": ((p2b > 0) & (p2br >= 0.5) & (pbr <= 0.3) & (body < 0) & (C < (p2o + p2c) / 2)).astype(float)})
    return np.array(ends), f

DEC = np.arange(30, 331, 5)                                     # 10:00 .. 15:00
dd, mm = np.repeat(np.arange(D), len(DEC)), np.tile(DEC, D)
X = {}
for tf in (1, 5, 15, 60, 240, 390):
    ends, f = tf_feats(tf); nb = len(ends)
    k = np.searchsorted(ends, mm, side="right") - 1              # last completed bar at or before the decision minute
    idx = dd * nb + k                                            # k = -1 -> previous day's last bar
    ok = idx >= 0
    for name, arr in f.items():
        X[f"{name}_{tf}"] = np.where(ok, arr[np.clip(idx, 0, None)], np.nan)
close, open0 = G["close"], G["open"][:, 0]
prev_close = np.r_[np.nan, close[:-1, -1]]
X["mins"] = mm; X["ret_open"] = close[dd, mm] / open0[dd] - 1; X["gap"] = (open0 / prev_close - 1)[dd]
X["prev_ret"] = np.r_[np.nan, np.nan, close[1:-1, -1] / close[:-2, -1] - 1][dd]   # FIXED 21 Nov: yesterday close / day-before close (was today, look-ahead)
X["vix"] = VIX[dd]; X["gex"] = GEX[dd]; X["dix"] = DX[dd]
X = pd.DataFrame(X)
TGT = {("C", 20): LAB[(20, "C")][dd, mm] / 10 - STRESS, ("P", 20): LAB[(20, "P")][dd, mm] / 10 - STRESS,
       ("C", 60): LAB[(60, "C")][dd, mm] / 10 - STRESS, ("P", 60): LAB[(60, "P")][dd, mm] / 10 - STRESS}
day_str = DAYS[dd]
print(f"decision rows {len(X):,}, features {X.shape[1]} ({time.time() - t0:.0f}s)", flush=True)

quarters = []
for y in (2023, 2024, 2025):
    for q, (a, b) in enumerate((("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31")), 1):
        if f"{y}-{a}" <= "2025-10-31":
            quarters.append((f"{y}Q{q}", f"{y}-{a}", f"{y}-{b}"))
trades = []
for qn, qs, qe in quarters:
    tr_end = (pd.Timestamp(qs) - pd.Timedelta(days=5)).strftime("%Y-%m-%d")
    va_start = (pd.Timestamp(tr_end) - pd.DateOffset(months=3)).strftime("%Y-%m-%d")
    trm, vam, tem = day_str < va_start, (day_str >= va_start) & (day_str <= tr_end), (day_str >= qs) & (day_str <= qe)
    preds_tr, preds_te = {}, {}
    for key, y in TGT.items():
        okr = np.isfinite(y)
        m = xgb.XGBRegressor(n_estimators=400, max_depth=4, learning_rate=0.03, subsample=0.7, colsample_bytree=0.6,
                             min_child_weight=50, reg_lambda=10.0, objective="reg:pseudohubererror", tree_method="hist",
                             early_stopping_rounds=40, random_state=7, n_jobs=4)
        m.fit(X[trm & okr], y[trm & okr], eval_set=[(X[vam & okr], y[vam & okr])], verbose=False)
        preds_tr[key] = m.predict(X[trm | vam]); preds_te[key] = m.predict(X[tem])
    keys = list(TGT)
    PT = np.column_stack([preds_tr[k] for k in keys]); PE = np.column_stack([preds_te[k] for k in keys])
    tau = np.nanpercentile(PT.max(axis=1), 95)
    best = PE.argmax(axis=1); bval = PE.max(axis=1)
    idx = np.where(tem)[0]
    last, cnt, lost, free = -1, 0, False, -1
    n_q = 0
    for j, i in enumerate(idx):
        if bval[j] <= tau:
            continue
        day, m_ = dd[i], mm[i]
        if day != last:
            last, cnt, lost, free = day, 0, False, -1
        if cnt >= 2 or lost or m_ <= free:
            continue
        right, hold = keys[best[j]]
        p = TGT[(right, hold)][i]
        if not np.isfinite(p):
            continue
        trades.append((qn, DAYS[day], m_, right, hold, bval[j], p)); cnt += 1; free = m_ + hold + 1; lost = p < 0; n_q += 1
    print(f"  {qn}: trades {n_q:3d} | threshold {tau:+.2f} | {time.time() - t0:.0f}s", flush=True)
T = pd.DataFrame(trades, columns=["qtr", "day", "m", "right", "hold", "pred", "pnl"])
T.to_csv(os.path.join(HERE, "meta_model_v2_fixed_trades.csv"), index=False)
oos_days = DAYS[(DAYS >= "2023-01-01")]
daily = T.groupby("day").pnl.sum().reindex(oos_days, fill_value=0.0)
t_day = daily.mean() / daily.std(ddof=1) * math.sqrt(len(daily))
a = T[T.day < "2025-01-01"]; b = T[T.day >= "2025-01-01"]
print(f"\nOUT OF SAMPLE 2023-01 .. 2025-10: trades {len(T)} | total ${T.pnl.sum():,.0f} | per trade ${T.pnl.mean():.2f} | win {100 * (T.pnl > 0).mean():.0f}% | day t {t_day:+.2f}")
print(f"  2023-24: {len(a)} trades, ${a.pnl.sum():,.0f} | 2025: {len(b)} trades, ${b.pnl.sum():,.0f}")
print("  by quarter:", ", ".join(f"{q} {v:+,.0f}" for q, v in T.groupby("qtr").pnl.sum().items()))
print("  actions:", T.groupby(["right", "hold"]).pnl.agg(["size", "mean"]).round(2).to_dict("index"))
ok = T.pnl.sum() > 0 and t_day >= 2.5 and a.pnl.sum() > 0 and b.pnl.sum() > 0 and len(T) >= 100
print("VERDICT:", "PASS" if ok else "FAIL")
