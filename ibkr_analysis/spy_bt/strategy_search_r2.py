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


# hourly bars (09:30-based) for confirmation, mapped to each signal bar via the last COMPLETED hourly bar
HE = [59, 119, 179, 239, 299, 359, 389]
hH, hL, hC, hEnd, hDay = bars(HE)
HRSI = {p: rsi(hC, p) for p in (6, 14)}
hkey = hDay * 1000 + hEnd

TF = {tf: bars(list(range(tf - 1, NM, tf))) for tf in (5, 15, 30)}
PRE = {}
for tf, (H, L, C, END, DAY) in TF.items():
    key = DAY * 1000 + END
    hpos = np.searchsorted(hkey, key, side="right") - 1
    PRE[tf] = dict(C=C, END=END, DAY=DAY, mid=new0_mid(H, L, C), hpos=hpos,
                   rsi={p: rsi(C, p) for p in (6, 14)},
                   bb={(n, k): (pd.Series(C).rolling(n, min_periods=n).mean().values,
                                pd.Series(C).rolling(n, min_periods=n).std(ddof=0).values) for n in (14, 20, 30) for k in (1.5, 2.0, 2.5)})
print(f"indicators ready {time.time() - t0:.0f}s", flush=True)

design_mask = DAYS <= DESIGN_END; valid_mask = DAYS >= VALID_START


def run_variant(tf, n, k, rp, th, new0, conf, mode, hold, trig="touch", gam="any", vix="any", rng_day="any", win=(30, 330)):
    P = PRE[tf]; C = P["C"]; ma, sd = P["bb"][(n, k)]; r = P["rsi"][rp]; hi, lo = th
    top = (C > ma + k * sd) & (r > hi); bot = (C < ma - k * sd) & (r < lo)
    if new0:
        top &= P["mid"] > 80; bot &= P["mid"] < 20
    if conf:
        hr = np.where(P["hpos"] >= 0, HRSI[rp][np.clip(P["hpos"], 0, None)], np.nan)
        top &= hr > hi; bot &= hr < lo
    if trig == "touch":
        top_on = top & ~np.r_[False, top[:-1]]; bot_on = bot & ~np.r_[False, bot[:-1]]
    else:                                                          # re-entry: close back inside after a bar outside
        top_on = np.r_[False, top[:-1]] & (C <= ma + k * sd); bot_on = np.r_[False, bot[:-1]] & (C >= ma - k * sd)
    ok = (P["END"] >= win[0]) & (P["END"] <= win[1])
    dayv = P["DAY"]
    if gam != "any":
        ok &= (GEX[dayv] > 3.5) if gam == "high" else (GEX[dayv] <= 3.5)
    if vix != "any":
        ok &= (VIX[dayv] < 20) if vix == "low" else (VIX[dayv] >= 20)
    if rng_day != "any":
        ok &= np.abs(C / OPEN0[dayv] - 1) < 0.005
    idx = np.where((top_on | bot_on) & ok)[0]
    daily = np.zeros(D); n_tr = 0; pnl_all = []
    last_day, cnt, lost, free = -1, 0, False, -1
    for i in idx:
        day, m = P["DAY"][i], P["END"][i]
        if day != last_day:
            last_day, cnt, lost, free = day, 0, False, -1
        if cnt >= 2 or lost or m <= free:
            continue
        right = ("P" if top_on[i] else "C") if mode == "fade" else ("C" if top_on[i] else "P")
        v = LAB[(hold, right)][day, m]
        if not np.isfinite(v):
            continue
        p = v / 10.0 - STRESS
        daily[day] += p; pnl_all.append((day, p)); cnt += 1; free = m + hold + 1; lost = p < 0
    return daily, pnl_all


GRID = [g + ("touch", "any", "any", "any", (30, 330)) for g in itertools.product((5, 15, 30), (14, 20, 30), (1.5, 2.0, 2.5), (6, 14),
        ((80, 25), (70, 30)), (False, True), (False, True), ("fade", "follow"), (5, 20, 60))]
R1 = len(GRID)
for tf, (n_, k_), hc, hold, trig, gam, vix, rd, win in itertools.product((15, 30), ((20, 2.0), (14, 1.5)), (False, True), (20, 60),
        ("touch", "reentry"), ("any", "high", "low"), ("any", "low", "high"), ("any", "range"), ((30, 330), (30, 150), (210, 330))):
    GRID.append((tf, n_, k_, 6, (80, 25), True, hc, "fade", hold, trig, gam, vix, rd, win))
rows, DES = [], np.zeros((len(GRID), design_mask.sum()))
VAL = {}
for j, g in enumerate(GRID):
    daily, tr = run_variant(*g)
    tr = np.array(tr) if tr else np.zeros((0, 2))
    dd = daily[design_mask]; DES[j] = dd
    trd = tr[design_mask[tr[:, 0].astype(int)]] if len(tr) else tr
    n_d = len(trd); mean_d = trd[:, 1].mean() if n_d else np.nan
    t_d = dd.mean() / (dd.std(ddof=1) + 1e-12) * math.sqrt(len(dd))
    rows.append(dict(j=j, tf=g[0], bb_n=g[1], bb_k=g[2], rsi_p=g[3], th=f"{g[4][0]}/{g[4][1]}", new0=g[5], hourly=g[6],
                     mode=g[7], hold=g[8], trig=g[9], gamma=g[10], vix=g[11], range_day=g[12], window=f"{g[13][0]}-{g[13][1]}",
                     round=1 if j < R1 else 2, n_design=n_d, mean_design=mean_d, day_t_design=t_d,
                     sr_design=dd.mean() / (dd.std(ddof=1) + 1e-12) * math.sqrt(252)))
    VAL[j] = (daily, tr)
    if j % 400 == 0:
        print(f"  {j}/{len(GRID)} {time.time() - t0:.0f}s", flush=True)
R = pd.DataFrame(rows)

# reality check over all versions (design years)
X = DES; T_ = X.shape[1]; mu = X.mean(axis=1); Xc = X - mu[:, None]; rng = np.random.default_rng(7)
mx = np.array([Xc[:, rng.integers(0, T_, T_)].mean(axis=1).max() for _ in range(2000)])
R["rc_p"] = [(mx >= m).mean() for m in mu]
# deflated Sharpe (reported only)
from statistics import NormalDist
srs = R.sr_design.values; v = np.nanvar(srs); g_ = 0.5772156649; Nn = NormalDist(); N = len(GRID)
sr0 = math.sqrt(v) * ((1 - g_) * Nn.inv_cdf(1 - 1 / N) + g_ * Nn.inv_cdf(1 - 1 / (N * math.e))) / math.sqrt(252)
R.to_csv(os.path.join(HERE, "search_registry_r2.csv"), index=False)

print(f"\nDESIGN 2022-2023: {N} versions; {int((R.n_design >= 60).sum())} with >= 60 trades; "
      f"{int(((R.n_design >= 60) & (R.mean_design > 0)).sum())} of those positive after the $2 spread charge")
show = ["j", "round", "tf", "bb_n", "bb_k", "hourly", "mode", "hold", "trig", "gamma", "vix", "range_day", "window", "n_design", "mean_design", "day_t_design", "rc_p"]
top = R[(R.n_design >= 60)].sort_values("day_t_design", ascending=False).head(15)
print(top[show]
      .round(3).to_string(index=False))
print(f"expected best null daily Sharpe (deflated-Sharpe benchmark) {sr0:.3f}; best design daily Sharpe "
      f"{(R.sr_design / math.sqrt(252)).max():.3f}")
surv = R[(R.n_design >= 60) & (R.mean_design > 0) & (R.rc_p <= 0.10)].sort_values("day_t_design", ascending=False).head(10)
if surv.empty:
    print("\nGATE 1 STOP: no version passes the reality check (p <= 0.10). Validation years NOT opened.")
    sys.exit(0)
print(f"\nGATE 1: {len(surv)} survivors -> validation 2024-01-02 .. 2025-10-31 (opened once)")
pv = []
for _, s in surv.iterrows():
    daily, tr = VAL[s.j]
    dv = daily[valid_mask]; trv = tr[valid_mask[tr[:, 0].astype(int)]] if len(tr) else tr
    t_v = dv.mean() / (dv.std(ddof=1) + 1e-12) * math.sqrt(len(dv))
    p = 1 - NormalDist().cdf(t_v)
    pv.append((s.j, len(trv), trv[:, 1].mean() if len(trv) else np.nan, t_v, p))
pv = pd.DataFrame(pv, columns=["j", "n_valid", "mean_valid", "t_valid", "p_one_sided"]).sort_values("p_one_sided")
m_ = len(pv); pv["bh_ok"] = [p <= 0.10 * (i + 1) / m_ for i, p in enumerate(pv.p_one_sided)]
k_max = max([i + 1 for i, ok in enumerate(pv.bh_ok) if ok], default=0)
pv["PASS"] = [(i < k_max) and (mv > 0) for i, mv in enumerate(pv.mean_valid)]
print(pv.merge(R[show[:13]], on="j").round(3).to_string(index=False))
pv.to_csv(os.path.join(HERE, "search_validation_r2.csv"), index=False)
