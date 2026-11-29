"""One-shot check of meta-model v1 and v2 on the real bid / ask months (PREREG_2026-11-21_meta-model.md, approved deviation).
python -I meta_model_bidask_check.py <spy 1m parquet> <spy_bt dir>"""
import glob
import math
import os
import sys

import numpy as np
import pandas as pd
import xgboost as xgb

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PARQ, HERE = sys.argv[1], sys.argv[2]
NM, STRESS, COMM = 390, 2.0, 0.54

# ---------- minute OHLC: 2022-01 .. 2025-10 from the dataset, 2025-11 .. 2026-07 from SPY mids ----------
A = pd.read_parquet(PARQ, columns=["d", "m", "open", "high", "low", "close", "a2_0d_call_20m", "a3_0d_put_20m", "a4_0d_call_60m", "a5_0d_put_60m"])
A["d"] = A["d"].astype(str)
daysA = sorted(A.d.unique())
daysB = sorted(f[-14:-4] for f in glob.glob(os.path.join(HERE, "data", "spy_*.csv")))
daysB = [d for d in daysB if d > daysA[-1] and os.path.exists(os.path.join(HERE, "data", f"opt_{d}.csv.gz"))]
DAYS = np.array(daysA + daysB); D = len(DAYS); NA = len(daysA)
G = {c: np.full((D, NM), np.nan) for c in ("open", "high", "low", "close")}
di = {d: i for i, d in enumerate(DAYS)}
ri, mi = A.d.map(di).values, A.m.values - 570
for c in G:
    G[c][ri, mi] = A[c].values
for d in daysB:
    u = pd.read_csv(os.path.join(HERE, "data", f"spy_{d}.csv"), index_col=0)
    mid = ((u.bid + u.ask) / 2).reindex(range(570, 960)).ffill().bfill().values
    for c in G:
        G[c][di[d]] = mid
for c in G:
    G[c] = pd.DataFrame(G[c].T).ffill().bfill().values.T
LAB = {}
for (r, h), col in {("C", 20): "a2_0d_call_20m", ("P", 20): "a3_0d_put_20m", ("C", 60): "a4_0d_call_60m", ("P", 60): "a5_0d_put_60m"}.items():
    g = np.full((D, NM), np.nan); g[ri, mi] = A[col].values; LAB[(r, h)] = g / 10 - STRESS

v = pd.read_csv(os.path.join(HERE, "ctx", "VIX_History.csv")); v["d"] = pd.to_datetime(v.DATE).dt.strftime("%Y-%m-%d")
vix = v.set_index("d").CLOSE.shift(1)
x = pd.read_csv(os.path.join(HERE, "ctx", "DIX.csv")).set_index("date")
gex, dix = (x.gex / 1e9).shift(1), x.dix.shift(1)
VIX, GEX, DIX = (s.reindex(DAYS).ffill().values for s in (vix, gex, dix))


def bars(ends):
    starts = [0] + [e + 1 for e in ends[:-1]]
    H = np.stack([G["high"][:, s:e + 1].max(axis=1) for s, e in zip(starts, ends)], axis=1).ravel()
    L = np.stack([G["low"][:, s:e + 1].min(axis=1) for s, e in zip(starts, ends)], axis=1).ravel()
    O = G["open"][:, starts].ravel(); C = G["close"][:, ends].ravel()
    return O, H, L, C


def rsi(c, p):
    d = pd.Series(c).diff(); up = d.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * up / (up + dn)).values


def tf_feats(tf, candles):
    ends = list(range(tf - 1, NM, tf)) if tf < 240 else ([239, 389] if tf == 240 else [389])
    O, H, L, C = bars(ends)
    s = pd.Series(C); ma = s.rolling(20, min_periods=20).mean(); sd = s.rolling(20, min_periods=20).std(ddof=0)
    up, lo = ma + 2 * sd, ma - 2 * sd
    f = {"pb": ((C - lo) / (up - lo)).values, "bw": ((up - lo) / ma).values, "r6": rsi(C, 6), "r12": rsi(C, 12), "r24": rsi(C, 24), "dma": (C / ma - 1).values}

    def rsv(n):
        hh = pd.Series(H).rolling(n, min_periods=n).max().values; ll = pd.Series(L).rolling(n, min_periods=n).min().values
        rg = hh - ll; return np.where(rg > 0, (C - ll) / np.where(rg > 0, rg, 1) * 100, 50.0)
    f["n0s"] = pd.Series(pd.Series(rsv(8)).ewm(alpha=1/3, adjust=False).mean()).ewm(alpha=1/3, adjust=False).mean().values
    f["n0m"] = pd.Series(rsv(21)).ewm(alpha=1/5, adjust=False).mean().values
    f["n0l"] = pd.Series(rsv(55)).ewm(alpha=1/5, adjust=False).mean().values
    if candles and tf >= 5:
        rg = np.maximum(H - L, 1e-9); body = C - O; ab = np.abs(body)
        br, ur, lr = ab / rg, (H - np.maximum(O, C)) / rg, (np.minimum(O, C) - L) / rg
        tr3 = C / np.r_[np.full(3, np.nan), C[:-3]] - 1
        pb_, po, pc = np.r_[np.nan, body[:-1]], np.r_[np.nan, O[:-1]], np.r_[np.nan, C[:-1]]
        p2b, p2o, p2c, p2br = np.r_[np.full(2, np.nan), body[:-2]], np.r_[np.full(2, np.nan), O[:-2]], np.r_[np.full(2, np.nan), C[:-2]], np.r_[np.full(2, np.nan), br[:-2]]
        pbr = np.r_[np.nan, br[:-1]]
        f.update({"cb_body": br, "cb_up": ur, "cb_lo": lr, "cb_clv": (C - L) / rg,
                  "cp_doji": (ab <= 0.1 * rg).astype(float), "cp_hammer": ((lr >= 0.6) & (ur <= 0.15) & (br <= 0.35) & (tr3 < 0)).astype(float),
                  "cp_star": ((ur >= 0.6) & (lr <= 0.15) & (br <= 0.35) & (tr3 > 0)).astype(float),
                  "cp_bull_eng": ((pb_ < 0) & (body > 0) & (O <= pc) & (C >= po)).astype(float),
                  "cp_bear_eng": ((pb_ > 0) & (body < 0) & (O >= pc) & (C <= po)).astype(float),
                  "cp_morning": ((p2b < 0) & (p2br >= 0.5) & (pbr <= 0.3) & (body > 0) & (C > (p2o + p2c) / 2)).astype(float),
                  "cp_evening": ((p2b > 0) & (p2br >= 0.5) & (pbr <= 0.3) & (body < 0) & (C < (p2o + p2c) / 2)).astype(float)})
    return np.array(ends), f


DEC = np.arange(30, 331, 5)
dd, mm = np.repeat(np.arange(D), len(DEC)), np.tile(DEC, D)


def features(version):
    X = {}
    tfs = (1, 5, 15, 60, 240) if version == 1 else (1, 5, 15, 60, 240, 390)
    for tf in tfs:
        ends, f = tf_feats(tf, candles=(version == 2)); nb = len(ends)
        idx = dd * nb + (np.searchsorted(ends, mm, side="right") - 1)
        for name, arr in f.items():
            X[f"{name}_{tf}"] = np.where(idx >= 0, arr[np.clip(idx, 0, None)], np.nan)
    close, open0 = G["close"], G["open"][:, 0]; prev_close = np.r_[np.nan, close[:-1, -1]]
    X["mins"] = mm; X["ret_open"] = close[dd, mm] / open0[dd] - 1; X["gap"] = (open0 / prev_close - 1)[dd]
    X["prev_ret"] = np.r_[np.nan, np.nan, close[1:-1, -1] / close[:-2, -1] - 1][dd]   # FIXED 21 Nov (was today, look-ahead)
    X["vix"] = VIX[dd]; X["gex"] = GEX[dd]; X["dix"] = DIX[dd]
    return pd.DataFrame(X)


# ---------- real bid / ask outcome ----------
BOOK = {}


def book(day):
    if day not in BOOK:
        q = pd.read_csv(os.path.join(HERE, "data", f"opt_{day}.csv.gz")); BOOK[day] = {}
        for r, g in q.groupby("right"):
            ks = np.sort(g.strike.unique()); bid = np.full((392, len(ks)), np.nan); ask = bid.copy()
            ki = np.searchsorted(ks, g.strike.values); mi_ = g.minute.values - 570
            bid[mi_, ki] = g.bid.values; ask[mi_, ki] = g.ask.values
            BOOK[day][r] = (ks, pd.DataFrame(bid).ffill().values, pd.DataFrame(ask).ffill().values)
    return BOOK[day]


def real_trade(day_i, m, right, hold):
    day = DAYS[day_i]; ks, bid, ask = book(day)[right]
    e = m + 2
    spot = G["close"][day_i, m]; ok = np.isfinite(ask[e]) & (ask[e] > 0)
    if not ok.any() or e + hold > 385:
        return None
    j = np.where(ok)[0][np.argmin(np.abs(ks[ok] - spot))]
    pin = ask[e, j]; tp, sl = (1.25, 0.80) if hold == 20 else (1.50, 0.75)
    x = e + hold
    for t in range(e + 1, e + hold + 1):
        b = bid[t, j]
        if np.isfinite(b) and (b >= tp * pin or b <= sl * pin):
            x = t; break
    b = bid[x, j]
    return ((b if np.isfinite(b) else 0.0) - pin) * 100 - 2 * COMM


dstr = DAYS[dd]
for version in (1, 2):
    X = features(version)
    tr = dstr <= daysA[-1]; va = (dstr >= "2025-08-01") & tr; fit = tr & ~va
    keys = [("C", 20), ("P", 20), ("C", 60), ("P", 60)]
    PT, PB = [], []
    test = dstr >= daysB[0]
    for k in keys:
        y = LAB[k][dd, mm]; ok = np.isfinite(y)
        m = xgb.XGBRegressor(n_estimators=400, max_depth=4, learning_rate=0.03, subsample=0.7, colsample_bytree=0.6, min_child_weight=50,
                             reg_lambda=10.0, objective="reg:pseudohubererror", tree_method="hist", early_stopping_rounds=40, random_state=7, n_jobs=4)
        m.fit(X[fit & ok], y[fit & ok], eval_set=[(X[va & ok], y[va & ok])], verbose=False)
        PT.append(m.predict(X[tr])); PB.append(m.predict(X[test]))
    PT, PB = np.column_stack(PT), np.column_stack(PB)
    tau = np.nanpercentile(PT.max(axis=1), 95)
    idx = np.where(test)[0]; best = PB.argmax(axis=1); bval = PB.max(axis=1)
    rows = []; last, cnt, lost, free = -1, 0, False, -1
    for j, i in enumerate(idx):
        if bval[j] <= tau:
            continue
        day_i, m_ = dd[i], mm[i]
        if day_i != last:
            last, cnt, lost, free = day_i, 0, False, -1
        if cnt >= 2 or lost or m_ <= free:
            continue
        right, hold = keys[best[j]]
        p = real_trade(day_i, m_, right, hold)
        if p is None:
            continue
        rows.append((DAYS[day_i], m_, right, hold, p)); cnt += 1; free = m_ + hold + 2; lost = p < 0
    T = pd.DataFrame(rows, columns=["day", "m", "right", "hold", "pnl"])
    T.to_csv(os.path.join(HERE, f"meta_model_v{version}_fixed_bidask_trades.csv"), index=False)
    daily = T.groupby("day").pnl.sum().reindex(daysB, fill_value=0.0)
    t = daily.mean() / (daily.std(ddof=1) + 1e-12) * math.sqrt(len(daily))
    verdict = "STOP (t <= -1)" if t <= -1 else ("survives real fills (not proof)" if len(T) and T.pnl.mean() > 0 else "does not survive real fills")
    print(f"VERSION {version}: threshold {tau:+.2f} | trades {len(T)} | total ${T.pnl.sum():,.0f} | per trade ${T.pnl.mean() if len(T) else float('nan'):.2f} | "
          f"win {100 * (T.pnl > 0).mean() if len(T) else 0:.0f}% | day t {t:+.2f} -> {verdict}")
    if len(T):
        print("   by month:", ", ".join(f"{k} {v:+,.0f}" for k, v in T.groupby(T.day.str[:7]).pnl.sum().items()))
        print("   actions:", T.groupby(["right", "hold"]).pnl.agg(["size", "mean"]).round(2).to_dict("index"))
