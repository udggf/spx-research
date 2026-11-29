"""Layer 2 - support / resistance families vs random levels (Osler, NY Fed 2000 method). DESIGN YEARS 2022-23 only.
For each level, the FIRST touch 10:00-15:30 (price reaches within 0.02% coming from one side) is followed for 60 minutes:
BOUNCE = closes back away from the level by X first; BREAK = closes through it by X first. X = half the typical 60-minute
move for the day's VIX bucket (Layer 1: 12 / 20 / 25 / 37 bp -> X 6 / 10 / 12.5 / 18.5 bp). Follow-through: after a break,
does price go a further X beyond within 30 minutes before coming back to the level?
Each family is compared with 200 random levels a day (uniform within +/-2% of the open), paired day by day.
python -I layer2_levels.py <spy 1m parquet> <spy_daily.csv>"""
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PARQ, DAILY = sys.argv[1], sys.argv[2]
NM, TOL, T0, T1, HZ = 390, 0.0002, 30, 360, 60
A = pd.read_parquet(PARQ, columns=["d", "m", "high", "low", "close", "volume", "vix_prev"]); A["d"] = A["d"].astype(str)
DAYS = np.array(sorted(A.d.unique())); di = {d: i for i, d in enumerate(DAYS)}; D = len(DAYS)
G = {}
for c in ("high", "low", "close", "volume"):
    g = np.full((D, NM), np.nan); g[A.d.map(di).values, A.m.values - 570] = A[c].values; G[c] = g
for c in ("high", "low", "close"):
    G[c] = pd.DataFrame(G[c].T).ffill().bfill().values.T
G["volume"] = np.nan_to_num(G["volume"])
VIX = A.groupby("d").vix_prev.first().loc[DAYS].values
Y = pd.read_csv(DAILY); Y = Y.sort_values("date").reset_index(drop=True)
Y["atr"] = pd.concat([Y.high - Y.low, (Y.high - Y.close.shift()).abs(), (Y.low - Y.close.shift()).abs()], axis=1).max(axis=1).ewm(alpha=1 / 14, adjust=False).mean()
for n in (20, 50, 200):
    Y[f"sma{n}"] = Y.close.rolling(n).mean()
Y["wk"] = pd.to_datetime(Y.date).dt.to_period("W-FRI"); Y["mo"] = pd.to_datetime(Y.date).dt.to_period("M")

# daily swing points (zig-zag, 1.5 x ATR, confirmation date recorded so only past swings are used)
swings = []                                                   # (confirmed_date, price)
d_, ext = 1, Y.high[0]
for i in range(len(Y)):
    thr = 1.5 * Y.atr[i]
    if d_ == 1:
        if Y.high[i] > ext:
            ext = Y.high[i]
        elif ext - Y.low[i] >= thr:
            swings.append((Y.date[i], ext)); d_, ext = -1, Y.low[i]
    else:
        if Y.low[i] < ext:
            ext = Y.low[i]
        elif Y.high[i] - ext >= thr:
            swings.append((Y.date[i], ext)); d_, ext = 1, Y.high[i]
SW = pd.DataFrame(swings, columns=["date", "px"])


def profile(day_idx_list):
    """volume at price ($0.10 bins, typical price) -> POC, VAH, VAL (70%)"""
    tp = np.concatenate([((G["high"][i] + G["low"][i] + G["close"][i]) / 3) for i in day_idx_list])
    v = np.concatenate([G["volume"][i] for i in day_idx_list])
    b = np.round(tp, 1); s = pd.Series(v).groupby(b).sum().sort_index()
    if s.sum() <= 0:
        return None
    poc = s.idxmax(); order = s.sort_values(ascending=False); cum = order.cumsum() / s.sum()
    va = order.index[: int((cum <= 0.70).sum()) + 1]
    return poc, va.max(), va.min()


def levels(i):
    d = DAYS[i]; prev = Y[Y.date < d]
    if len(prev) < 210 or i == 0:
        return None
    p = prev.iloc[-1]; H, L, C = p.high, p.low, p.close
    o = G["close"][i, 0]
    out = {}
    out["prior day H/L/C"] = [H, L, C]
    lw = prev[prev.wk == prev.wk.iloc[-1]] if prev.wk.iloc[-1] != pd.Period(d, "W-FRI") else prev[prev.wk == prev.wk.unique()[-2]]
    lw = prev[prev.wk < pd.Period(d, "W-FRI")]; lw = lw[lw.wk == lw.wk.iloc[-1]]
    lm = prev[prev.mo < pd.Period(d, "M")]; lm = lm[lm.mo == lm.mo.iloc[-1]]
    out["prior week H/L"] = [lw.high.max(), lw.low.min()]
    out["prior month H/L"] = [lm.high.max(), lm.low.min()]
    P = (H + L + C) / 3
    out["classic pivots (daily)"] = [P, 2 * P - L, 2 * P - H, P + (H - L), P - (H - L)]
    out["Camarilla pivots"] = [C + 1.1 * (H - L) / 4, C - 1.1 * (H - L) / 4, C + 1.1 * (H - L) / 2, C - 1.1 * (H - L) / 2]
    wP = (lw.high.max() + lw.low.min() + lw.close.iloc[-1]) / 3
    out["classic pivots (weekly)"] = [wP, 2 * wP - lw.low.min(), 2 * wP - lw.high.max()]
    sw = SW[(SW.date < d) & (SW.date >= prev.date.iloc[-120])].px.values
    out["daily swing points"] = list(sw[np.argsort(np.abs(sw - o))[:6]]) if len(sw) else []
    sw2 = np.sort(SW[(SW.date < d) & (SW.date >= prev.date.iloc[-250])].px.values); cl = []
    j = 0
    while j < len(sw2):
        k = j
        while k + 1 < len(sw2) and sw2[k + 1] / sw2[j] - 1 <= 0.003:
            k += 1
        if k > j:
            cl.append(sw2[j:k + 1].mean())
        j = k + 1
    out["tested swing levels (2+ touches)"] = cl
    pr = profile([i - 1]); out["volume profile, prior day (POC/VAH/VAL)"] = list(pr) if pr else []
    wk_days = [di[x] for x in lw.date if x in di]
    pw = profile(wk_days) if wk_days else None; out["volume profile, prior week"] = list(pw) if pw else []
    out["moving averages 20/50/200-day"] = [p.sma20, p.sma50, p.sma200]
    out["round numbers ($5)"] = list(np.arange(np.ceil(o * 0.98 / 5) * 5, o * 1.02, 5))
    out["opening range H/L (intraday)"] = [G["high"][i, :30].max(), G["low"][i, :30].min()]
    real = [(f, v) for f, vs in out.items() for v in vs if np.isfinite(v)]
    fam = np.array([f for f, _ in real]); val = np.array([v for _, v in real])
    conf = [v for f, v in real if np.any((np.abs(val / v - 1) <= 0.001) & (fam != f))]
    out["CONFLUENCE (2+ families within 0.1%)"] = conf
    return out


def touch_outcomes(i, lv, X):
    """returns list of (bounce, break, followthrough_or_nan) for first touches of the given levels"""
    H, Lw, C = G["high"][i], G["low"][i], G["close"][i]
    lv = np.asarray(lv, float)
    if len(lv) == 0:
        return []
    band = lv[:, None] * TOL
    hit = (Lw[None, T0:T1 + 1] <= lv[:, None] + band) & (H[None, T0:T1 + 1] >= lv[:, None] - band)
    res = []
    for k in np.where(hit.any(axis=1))[0]:
        t = T0 + int(hit[k].argmax()); L = lv[k]
        side = np.sign(C[t - 1] - L)
        if side == 0 or abs(C[t - 1] / L - 1) <= TOL:
            continue
        path = side * (C[t + 1:min(t + 1 + HZ, NM)] / L - 1) * 1e4          # + = back on the approach side
        up = np.where(path >= X)[0]; dn = np.where(path <= -X)[0]
        fb, fk = (up[0] if len(up) else 10 ** 6), (dn[0] if len(dn) else 10 ** 6)
        bounce, brk = fb < fk, fk < fb
        ft = np.nan
        if brk:
            tb = t + 1 + fk; after = side * (C[tb + 1:min(tb + 31, NM)] / L - 1) * 1e4
            f2, back = np.where(after <= -2 * X)[0], np.where(after >= 0)[0]
            ft = float((f2[0] if len(f2) else 10 ** 6) < (back[0] if len(back) else 10 ** 6))
        res.append((float(bounce), float(brk), ft))
    return res


rng = np.random.default_rng(11)
rows = []
for i in range(D):
    if DAYS[i] > "2023-12-29":
        break
    lv = levels(i)
    if lv is None:
        continue
    v = VIX[i]; X = 0.5 * (12 if v < 15 else 20 if v < 20 else 25 if v < 25 else 37)
    o = G["close"][i, 0]
    for r in touch_outcomes(i, o * (1 + rng.uniform(-0.02, 0.02, 200)), X):
        rows.append((DAYS[i], "RANDOM levels (placebo)", *r))
    for fam, vals in lv.items():
        for r in touch_outcomes(i, vals, X):
            rows.append((DAYS[i], fam, *r))
T = pd.DataFrame(rows, columns=["day", "family", "bounce", "brk", "follow"])
T["year"] = T.day.str[:4]
P = T[T.family.str.startswith("RANDOM")].groupby("day")[["bounce", "brk", "follow"]].mean()
out = []
for fam, g in T[~T.family.str.startswith("RANDOM")].groupby("family"):
    line = {"family": fam, "touches": len(g), "bounce %": 100 * g.bounce.mean(), "break %": 100 * g.brk.mean(),
            "follow-through after break %": 100 * g.follow.mean()}
    for y in ("2022", "2023"):
        gd = g[g.year == y].groupby("day")[["bounce", "follow"]].mean().join(P, rsuffix="_rnd", how="inner")
        dif = gd.bounce - gd.bounce_rnd
        line[f"{y} bounce vs random"] = f"{100 * dif.mean():+.1f} pts (t {dif.mean() / (dif.std() + 1e-12) * np.sqrt(len(dif)):+.1f}, {len(dif)} d)"
        f = (gd.follow - gd.follow_rnd).dropna()
        line[f"{y} follow-through vs random"] = f"{100 * f.mean():+.1f} pts (t {f.mean() / (f.std() + 1e-12) * np.sqrt(len(f)):+.1f})" if len(f) > 5 else "n/a"
    out.append(line)
R = pd.DataFrame(out).sort_values("bounce %", ascending=False)
rnd = T[T.family.str.startswith("RANDOM")]
pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 44)
print(f"LAYER 2 - LEVELS, design years 2022-23 | random levels: {len(rnd):,} touches, bounce {100 * rnd.bounce.mean():.1f}%, "
      f"break {100 * rnd.brk.mean():.1f}%, follow-through after break {100 * rnd.follow.mean():.1f}%")
print(R.round(1).to_string(index=False))
T.to_parquet("layer2_touches.parquet", index=False)
