#!/usr/bin/env python3
"""PREREG S2 (`s2_scorecard_train2_v1.py`): the additive scorecard with up to eight votes from six families; equal points.
Build (to 31 Dec 2023): a vote is kept if its own 60-minute mean is above zero. Threshold fixed on the build period. Gate: 2024 to
19 Nov 2025. SPY, allowed rows only; margin days serve only as lookback for the daily range. Nothing is fitted."""
import glob, json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H

MM = os.path.expanduser("~/mm"); COST = 9.0
FOMC = set(int(x.replace("-", "")) for x in """2018-12-19
2019-01-30 2019-03-20 2019-05-01 2019-06-19 2019-07-31 2019-09-18 2019-10-30 2019-12-11
2020-01-29 2020-04-29 2020-06-10 2020-07-29 2020-09-16 2020-11-05 2020-12-16
2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14
2023-02-01 2023-03-22 2023-05-03 2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13
2024-01-31 2024-03-20 2024-05-01 2024-06-12 2024-07-31 2024-09-18 2024-11-07 2024-12-18
2025-01-29 2025-03-19 2025-05-07 2025-06-18 2025-07-30 2025-09-17 2025-10-29""".split())
D = np.load(os.path.join(HERE, "ag_a12_dataset.npz"))
dt0 = D["dec_dt"].astype(np.int64); K = H.keep(dt0)
dt = dt0[K]; tm = D["dec_tm"].astype(np.int64)[K]; gk = D["dec_gk"].astype(np.int64)[K]; X = D["Xctx"].astype(np.float32)[K]
H.refuse(dt, "S2 decisions"); N = len(dt)
X1 = D["X1m"][gk].astype(np.float32)
fs = [f for f in sorted(glob.glob(MM + "/in/moomoo/1m/SPY/*.parquet")) if "2018-11" <= os.path.basename(f)[:7] <= "2025-11" and not ("2021-01" <= os.path.basename(f)[:7] <= "2021-12")]
raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]) for f in fs], ignore_index=True)
ts = pd.to_datetime(raw["time_key"].astype(str)); raw["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int64)
raw = raw[(~H.in_holdout(raw["di"].to_numpy())) & (raw["di"] < H.Y2_PURGE_FIRST)]; H.refuse(raw["di"].to_numpy(), "S2 price bars")
rth = raw[(raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["di", "m"]).sort_values(["di", "m"]).reset_index(drop=True)
rth["seg"] = (rth["di"] > 20210101).astype(int)
px = rth.set_index(["di", "m"])["close"]


def at(s, mm):
    return s.reindex(pd.MultiIndex.from_arrays([dt, mm])).to_numpy()


ent = at(px, tm + 1)
F = {h: (at(px, tm + 1 + h) / ent - 1.0) * 68000.0 for h in (15, 30, 60)}
BUILD = dt < 20240101; GATE = dt >= 20240101

o_, h_, l_, c_, v_ = (rth[k].to_numpy(np.float64) for k in ("open", "high", "low", "close", "volume"))
a1_ = np.maximum(pd.Series(h_ - l_).rolling(20, min_periods=5).mean().to_numpy(), 1e-4)
ma_ = pd.Series(c_).rolling(20, min_periods=10).mean().to_numpy()
mb_ = np.maximum(pd.Series(np.abs(c_ - o_)).rolling(20, min_periods=5).median().shift(1).bfill().to_numpy(), 1e-4)
mv_ = np.maximum(pd.Series(v_).rolling(20, min_periods=5).median().shift(1).bfill().to_numpy(), 1.0)
di_ = rth["di"].to_numpy(); m_ = rth["m"].to_numpy()
ud, ustart, ucount = np.unique(di_, return_index=True, return_counts=True)
day_slice = {int(d): (int(s), int(s + n)) for d, s, n in zip(ud, ustart, ucount)}
nxt = {int(a): int(b) for a, b in zip(ud[:-1], ud[1:])}

# daily contraction flag (Crabel CR1), per stretch of data so nothing reaches across the reserved year
dd = rth.groupby("di", sort=True).agg(h=("high", "max"), l=("low", "min"), seg=("seg", "first")).reset_index()
contr = {}
for s_, g in dd.groupby("seg", sort=False):
    Hh, Ll, days = g["h"].to_numpy(), g["l"].to_numpy(), g["di"].to_numpy(); rg = Hh - Ll
    r2 = np.full(len(g), np.nan); r3 = np.full(len(g), np.nan)
    for i in range(2, len(g)):
        r2[i] = max(Hh[i - 1:i + 1]) - min(Ll[i - 1:i + 1]); r3[i] = max(Hh[i - 2:i + 1]) - min(Ll[i - 2:i + 1])
    for i in range(24, len(g)):
        pv = i - 1
        nr4 = rg[pv] < rg[pv - 3:pv].min(); nr7 = rg[pv] < rg[pv - 6:pv].min()
        c2 = r2[pv] < np.nanmin(r2[pv - 20:pv]); c3 = r3[pv] < np.nanmin(r3[pv - 20:pv])
        contr[int(days[i])] = bool(nr4 or nr7 or c2 or c3)

htf_dn, htf_up = X[:, 5], X[:, 6]
rside = np.where((htf_up >= 1) & (htf_dn == 0), -1, np.where((htf_dn >= 1) & (htf_up == 0), 1, 0))
f3 = np.zeros(N, int); g1 = np.zeros(N, int); g2 = np.zeros(N, int); g3 = np.zeros(N, int); g4 = np.zeros(N, int); g5 = np.zeros(N, int)
for d, rows in pd.Series(np.arange(N)).groupby(dt).indices.items():
    d = int(d); s0, s1 = day_slice[d]
    o, h, l, c, v, ma, mb, mv, a1, mm = o_[s0:s1], h_[s0:s1], l_[s0:s1], c_[s0:s1], v_[s0:s1], ma_[s0:s1], mb_[s0:s1], mv_[s0:s1], a1_[s0:s1], m_[s0:s1]
    n = len(c); body = c - o; rng = h - l
    # G1: session VWAP and the first reclaim between 10:00 and 11:30 (bars 30..120), active until price closes back across VWAP
    cv = np.cumsum(v); vw = np.where(cv > 0, np.cumsum((h + l + c) / 3.0 * v) / np.maximum(cv, 1.0), c)
    g1bar = np.zeros(n, int)
    if n > 121 and mm[0] == 571:
        below = bool((c[:30] < vw[:30]).any()); above = bool((c[:30] > vw[:30]).any()); jc = -1; sd = 0
        for j in range(30, 121):
            if below and c[j - 1] < vw[j - 1] and c[j] > vw[j]: jc, sd = j, 1; break
            if above and c[j - 1] > vw[j - 1] and c[j] < vw[j]: jc, sd = j, -1; break
            below |= c[j] < vw[j]; above |= c[j] > vw[j]
        if sd != 0:
            back = np.nonzero((c[jc + 1:] - vw[jc + 1:]) * sd < 0)[0]; end = jc + 1 + int(back[0]) if len(back) else n
            g1bar[jc:end] = sd
    # G2: after a contraction day, the first move of 0.3% from the open, active until the opposite level is touched
    g2bar = np.zeros(n, int)
    if contr.get(d, False):
        up, dn = o[0] * 1.003, o[0] * 0.997
        ju = np.nonzero(h >= up)[0]; jd = np.nonzero(l <= dn)[0]
        ju = int(ju[0]) if len(ju) else 10 ** 9; jd = int(jd[0]) if len(jd) else 10 ** 9
        if ju != jd and min(ju, jd) < n:
            sd = 1 if ju < jd else -1; j0 = min(ju, jd)
            opp = np.nonzero((l[j0 + 1:] <= dn) if sd == 1 else (h[j0 + 1:] >= up))[0]; end = j0 + 1 + int(opp[0]) if len(opp) else n
            g2bar[j0:end] = sd
    pre = d in FOMC; eve = nxt.get(d, 0) in FOMC
    pos = np.searchsorted(mm, tm[rows])
    for r, p in zip(rows, pos):
        if p >= n or mm[p] != tm[r] or p < 5: continue
        sdr = rside[r]
        if sdr != 0:
            for j in range(p - 2, p + 1):
                b = body[j] * sdr
                if b > 0 and b >= 0.6 * max(rng[j], 1e-9) and b >= mb[j] and (o[j] - ma[j]) * sdr < 0 and (c[j] - ma[j]) * sdr > 0:
                    f3[r] = sdr; break
        g1[r] = g1bar[p]; g2[r] = g2bar[p]
        w = np.arange(p - 4, p + 1); j = w[np.argmax(np.abs(body[w]))]
        if body[j] != 0 and v[j] >= 2.0 * mv[j]: g3[r] = int(np.sign(body[j]))
        if rng[p] >= 1.5 * a1[p] and body[p] != 0 and v[p] <= 0.7 * mv[p]: g4[r] = -int(np.sign(body[p]))
        if (pre and tm[r] < 825) or (eve and tm[r] >= 825): g5[r] = 1
b1, b5, bdp = X1[:, 5], X1[:, 6], X[:, 4]
V = {"F1 hourly candle turn": X[:, 37].astype(int), "F3 solid candle through mid": f3,
     "F4 short stretch, daily far side": np.where((b1 >= 0.85) & (b5 >= 0.85) & (bdp <= -0.3), 1, np.where((b1 <= -0.85) & (b5 <= -0.85) & (bdp >= 0.3), -1, 0)).astype(int),
     "G1 VWAP reclaim": g1, "G2 contraction-day breakout": g2, "G3 with a heavy-volume candle": g3, "G4 against a quiet wide bar": g4, "G5 pre-FOMC": g5}
NAMES = list(V)


def cmean(y, d):
    ok = np.isfinite(y); y, d = y[ok], d[ok]
    if len(y) < 50 or len(np.unique(d)) < 30: return {"n": int(len(y)), "days": int(len(np.unique(d)))}
    m = y.mean(); se = np.sqrt((pd.Series(y - m).groupby(d).sum() ** 2).sum()) / len(y)
    return {"n": int(len(y)), "days": int(len(np.unique(d))), "mean_c": round(float(m), 2), "t": round(float(m / se), 2), "se": round(float(se), 2)}


def cdiff(ya, da, yb, db_):
    oka, okb = np.isfinite(ya), np.isfinite(yb); ya, da, yb, db_ = ya[oka], da[oka], yb[okb], db_[okb]
    if len(ya) < 50 or len(yb) < 50: return {"n": int(len(ya)), "base_n": int(len(yb))}
    y = np.concatenate([ya, yb]); x = np.concatenate([np.ones(len(ya)), np.zeros(len(yb))]); ddd = np.concatenate([da, db_])
    beta = ya.mean() - yb.mean(); e = y - np.where(x == 1, ya.mean(), yb.mean()); xt = x - x.mean()
    se = np.sqrt((pd.Series(xt * e).groupby(ddd).sum() ** 2).sum()) / (xt ** 2).sum()
    return {"n": int(len(ya)), "base_n": int(len(yb)), "days": int(len(np.unique(da))), "high_c": round(float(ya.mean()), 2), "size1_c": round(float(yb.mean()), 2), "diff_c": round(float(beta), 2), "t": round(float(beta / se), 2)}


out = {"rows": int(N), "build_rows": int(BUILD.sum()), "gate_rows": int(GATE.sum()), "gate_days": int(len(np.unique(dt[GATE])))}
print("rows %d: build %d (%d days), gate %d (%d days)" % (N, BUILD.sum(), len(np.unique(dt[BUILD])), GATE.sum(), out["gate_days"]), flush=True)
print("\nEACH VOTE (vote x next 60-minute move, cents; kept if the build mean is above zero)")
kept = []; out["votes"] = {}
for nm in NAMES:
    v = V[nm]; r = {"votes_pct": round(100 * float((v != 0).mean()), 2)}
    for pn, pm in (("build", BUILD), ("gate", GATE)):
        m = pm & (v != 0); r[pn] = cmean(v[m] * F[60][m], dt[m])
    r["kept"] = bool(r["build"].get("mean_c", -1) > 0)
    if r["kept"]: kept.append(nm)
    out["votes"][nm] = r
    print("  %-34s votes %5.2f%% | build %7s (t %5s, n %6s) | gate %7s (t %5s, n %6s) | %s" % (nm, r["votes_pct"], r["build"].get("mean_c"), r["build"].get("t"), r["build"]["n"], r["gate"].get("mean_c"), r["gate"].get("t"), r["gate"]["n"], "KEPT" if r["kept"] else "dropped"), flush=True)
out["kept"] = kept
M = np.column_stack([V[k] for k in kept]); cc = np.corrcoef(M.T)
out["vote_correlation_max"] = round(float(np.max(np.abs(cc - np.eye(len(kept))))), 3)
pairs = sorted(((abs(cc[i, j]), kept[i][:2] + "-" + kept[j][:2], round(float(cc[i, j]), 2)) for i in range(len(kept)) for j in range(i + 1, len(kept))), reverse=True)[:4]
print("\nlargest vote correlations: %s" % [(p[1], p[2]) for p in pairs], flush=True)
score = M.sum(axis=1); side = np.sign(score); size = np.abs(score); KMAX = int(size.max())
print("size of the score, %% of moments: %s" % {int(k): round(100 * float((size == k).mean()), 2) for k in range(0, KMAX + 1)}, flush=True)
out["groups"] = {}
for pn, pm in (("build", BUILD), ("gate", GATE)):
    print("\n%s PERIOD  mean move toward the score's side, cents (60 min; 30 min in brackets)" % pn.upper()); g = {}
    for k in range(1, KMAX + 1):
        m = pm & (size == k); g[str(k)] = cmean(side[m] * F[60][m], dt[m]); g30 = cmean(side[m] * F[30][m], dt[m])
        print("  size %d: n %6d (%4d days) | %7s (t %5s) [%s]" % (k, g[str(k)]["n"], g[str(k)]["days"], g[str(k)].get("mean_c"), g[str(k)].get("t"), g30.get("mean_c")), flush=True)
    for k in range(2, KMAX + 1):
        m = pm & (size >= k); g[">=%d" % k] = cmean(side[m] * F[60][m], dt[m])
        print("  size %d+: n %6d (%4d days) | %7s (t %5s)" % (k, g[">=%d" % k]["n"], g[">=%d" % k]["days"], g[">=%d" % k].get("mean_c"), g[">=%d" % k].get("t")), flush=True)
    out["groups"][pn] = g
# threshold, fixed on the build period
T = None
for k in range(1, KMAX + 1):
    gb = out["groups"]["build"].get(">=%d" % k) if k >= 2 else cmean(side[BUILD & (size >= 1)] * F[60][BUILD & (size >= 1)], dt[BUILD & (size >= 1)])
    if gb and gb.get("mean_c") is not None and gb["n"] >= 300 and gb["mean_c"] >= 2 * COST: T = k; break
out["threshold"] = T
print("\nthreshold fixed on the build period (smallest size with a build mean of 18 cents or more on 300+ moments): %s" % T, flush=True)
if T is not None:
    m = GATE & (size >= T); gg = cmean(side[m] * F[60][m], dt[m]); trades = []
    for d in np.unique(dt[GATE]):
        idx = np.where((dt == d) & (size >= T))[0]; idx = idx[np.argsort(tm[idx])]; last = -10 ** 9
        for i in idx:
            if tm[i] >= last + 60 and np.isfinite(F[60][i]): trades.append((int(d), float(side[i] * F[60][i]))); last = tm[i]
    tv = np.array([x[1] for x in trades]); td = np.array([x[0] for x in trades]); st = cmean(tv, td) if len(tv) else {"n": 0}
    out["at_threshold_gate"] = {"moments": gg, "trades_one_at_a_time": st, "trades_a_day": round(len(tv) / out["gate_days"], 2),
                                "t_against_cost": (round((st["mean_c"] - COST) / st["se"], 2) if "se" in st else None)}
    print("at the threshold on the gate: moments %s | one position at a time: %s, %.2f trades a day, t against the 9-cent cost %s" % (gg, st, len(tv) / out["gate_days"], out["at_threshold_gate"]["t_against_cost"]), flush=True)
# the judged check
L = 1
for cand in range(KMAX, 1, -1):
    m = GATE & (size >= cand)
    if m.sum() >= 300 and len(np.unique(dt[m])) >= 60: L = cand; break
a = GATE & (size >= L); b = GATE & (size == 1)
res = {h: cdiff(side[a] * F[h][a], dt[a], side[b] * F[h][b], dt[b]) for h in (15, 30, 60)}
usable = [out["groups"]["gate"][str(k)]["mean_c"] for k in range(1, KMAX + 1) if "mean_c" in out["groups"]["gate"][str(k)]]
mono = all(usable[i + 1] >= usable[i] for i in range(len(usable) - 1))
ok = L >= 2 and "t" in res[60] and res[60]["diff_c"] > 0 and res[60]["t"] >= 2 and mono
out["judged"] = {"high_group_size": int(L), "diff_by_horizon": {str(h): res[h] for h in res}, "means_do_not_fall": bool(mono), "pass": bool(ok)}
print("\nJUDGED (gate): size %d+ minus size 1 | 60m %s | 30m %s" % (L, res[60], res[30]))
print("means do not fall as size rises (60m, gate; usable groups %s): %s  -> S2 STEP 1 %s" % (usable, mono, "PASS" if ok else "NO PASS"), flush=True)
json.dump(out, open(os.path.join(HERE, "s2_results_v1.json"), "w"), indent=1)
print("S2_END", flush=True)
