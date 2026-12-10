#!/usr/bin/env python3
"""PREREG S1 step 1 (`s1_scorecard_step1_train2_v1.py`): six factors from different families vote +1 / -1 / 0; equal points.
Build period (to 31 Dec 2023): a factor is kept if its votes made money on average. Gate period (2024 to 19 Nov 2025): does more
agreement give a better result? SPY, allowed rows only, no 2021 price. Nothing is fitted."""
import glob, json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H

MM = os.path.expanduser("~/mm")
D = np.load(os.path.join(HERE, "ag_a12_dataset.npz"))
dt0 = D["dec_dt"].astype(np.int64); K = H.keep(dt0)
dt = dt0[K]; tm = D["dec_tm"].astype(np.int64)[K]; gk = D["dec_gk"].astype(np.int64)[K]; X = D["Xctx"].astype(np.float32)[K]
H.refuse(dt, "S1 decisions"); N = len(dt)
X1 = D["X1m"][gk].astype(np.float32)
fs = [f for f in sorted(glob.glob(MM + "/in/moomoo/1m/SPY/*.parquet")) if "2018-11" <= os.path.basename(f)[:7] <= "2025-11" and not ("2021-01" <= os.path.basename(f)[:7] <= "2021-12")]
raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]) for f in fs], ignore_index=True)
ts = pd.to_datetime(raw["time_key"].astype(str)); raw["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int64)
raw = raw[H.keep(raw["di"].to_numpy())]; H.refuse(raw["di"].to_numpy(), "S1 price bars")
rth = raw[(raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["di", "m"]).sort_values(["di", "m"]).reset_index(drop=True)
px = rth.set_index(["di", "m"])["close"]; opx = rth.set_index(["di", "m"])["open"]


def at(s, mm):
    return s.reindex(pd.MultiIndex.from_arrays([dt, mm])).to_numpy()


ent = at(px, tm + 1)
F = {h: (at(px, tm + 1 + h) / ent - 1.0) * 68000.0 for h in (15, 30, 60)}
BUILD = dt < 20240101; GATE = dt >= 20240101
seg = (dt > 20210101).astype(int)

# ---------- the votes ----------
V = {}
V["F1 hourly candle turn"] = X[:, 37].astype(int)
# F2: against a strong 15-minute move (90th percentile of the previous 60 sessions of the same stretch of data, none before 20)
mv15 = at(px, tm) / at(opx, tm - 14) - 1.0
thr = np.full(N, np.nan)
for s in (0, 1):
    days = np.unique(dt[seg == s])
    byday = {d: np.abs(mv15[(dt == d)]) for d in days}
    for i, d in enumerate(days):
        if i >= 20:
            prev = np.concatenate([byday[x] for x in days[max(0, i - 60):i]]); prev = prev[np.isfinite(prev)]
            thr[dt == d] = np.quantile(prev, 0.90)
V["F2 fade a strong 15-minute move"] = np.where(np.isfinite(thr) & np.isfinite(mv15) & (np.abs(mv15) >= thr) & (mv15 != 0), -np.sign(mv15), 0).astype(int)
# F3: solid candle through the 1-minute mid band toward the reversal, with a higher frame stretched (NB-D sign 8)
o_, h_, l_, c_, v_ = (rth[k].to_numpy(np.float64) for k in ("open", "high", "low", "close", "volume"))
ma_ = pd.Series(c_).rolling(20, min_periods=10).mean().to_numpy()
mb_ = np.maximum(pd.Series(np.abs(c_ - o_)).rolling(20, min_periods=5).median().shift(1).bfill().to_numpy(), 1e-4)
mv_ = np.maximum(pd.Series(v_).rolling(20, min_periods=5).median().shift(1).bfill().to_numpy(), 1.0)
di_ = rth["di"].to_numpy(); m_ = rth["m"].to_numpy()
ud, ustart, ucount = np.unique(di_, return_index=True, return_counts=True)
day_slice = {int(d): (int(s), int(s + n)) for d, s, n in zip(ud, ustart, ucount)}
htf_dn, htf_up = X[:, 5], X[:, 6]
rside = np.where((htf_up >= 1) & (htf_dn == 0), -1, np.where((htf_dn >= 1) & (htf_up == 0), 1, 0))
f3 = np.zeros(N, int); f6 = np.zeros(N, int)
for d, rows in pd.Series(np.arange(N)).groupby(dt).indices.items():
    s0, s1 = day_slice[int(d)]
    o, h, l, c, v, ma, mb, mv, mm = o_[s0:s1], h_[s0:s1], l_[s0:s1], c_[s0:s1], v_[s0:s1], ma_[s0:s1], mb_[s0:s1], mv_[s0:s1], m_[s0:s1]
    body = c - o; pos = np.searchsorted(mm, tm[rows])
    for r, p in zip(rows, pos):
        if p >= len(c) or mm[p] != tm[r] or p < 5: continue
        sd = rside[r]
        if sd != 0:
            for j in range(p - 2, p + 1):
                b = body[j] * sd                                         # positive when the candle goes toward the reversal
                if b > 0 and b >= 0.6 * max(h[j] - l[j], 1e-9) and b >= mb[j] and (o[j] - ma[j]) * sd < 0 and (c[j] - ma[j]) * sd > 0:
                    f3[r] = sd; break
        w = np.arange(p - 4, p + 1); j = w[np.argmax(np.abs(body[w]))]
        if body[j] != 0 and v[j] >= 2.0 * mv[j]: f6[r] = -int(np.sign(body[j]))
V["F3 solid candle through mid (reversal)"] = f3
b1, b5, bdp, d_push, gap = X1[:, 5], X1[:, 6], X[:, 4], X[:, 31], X[:, 45]
V["F4 short stretch, daily on far side"] = np.where((b1 >= 0.85) & (b5 >= 0.85) & (bdp <= -0.3), 1, np.where((b1 <= -0.85) & (b5 <= -0.85) & (bdp >= 0.3), -1, 0)).astype(int)
V["F5 shape of the day"] = np.where((gap >= 0.2) & (d_push <= -0.25), -1, np.where((gap <= -0.2) & (d_push >= 0.25), 1, 0)).astype(int)
V["F6 against a heavy-volume candle"] = f6
NAMES = list(V)


def cmean(y, d):
    ok = np.isfinite(y); y, d = y[ok], d[ok]
    if len(y) < 50 or len(np.unique(d)) < 30: return {"n": int(len(y)), "days": int(len(np.unique(d)))}
    m = y.mean(); se = np.sqrt((pd.Series(y - m).groupby(d).sum() ** 2).sum()) / len(y)
    return {"n": int(len(y)), "days": int(len(np.unique(d))), "mean_c": round(float(m), 2), "t": round(float(m / se), 2)}


def cdiff(ya, da, yb, db_):
    oka, okb = np.isfinite(ya), np.isfinite(yb); ya, da, yb, db_ = ya[oka], da[oka], yb[okb], db_[okb]
    if len(ya) < 50 or len(yb) < 50: return {"n": int(len(ya)), "base_n": int(len(yb))}
    y = np.concatenate([ya, yb]); x = np.concatenate([np.ones(len(ya)), np.zeros(len(yb))]); dd = np.concatenate([da, db_])
    beta = ya.mean() - yb.mean(); e = y - np.where(x == 1, ya.mean(), yb.mean()); xt = x - x.mean()
    se = np.sqrt((pd.Series(xt * e).groupby(dd).sum() ** 2).sum()) / (xt ** 2).sum()
    return {"n": int(len(ya)), "base_n": int(len(yb)), "days": int(len(np.unique(da))), "high_c": round(float(ya.mean()), 2), "size1_c": round(float(yb.mean()), 2), "diff_c": round(float(beta), 2), "t": round(float(beta / se), 2)}


out = {"rows": int(N), "build_rows": int(BUILD.sum()), "gate_rows": int(GATE.sum()), "gate_days": int(len(np.unique(dt[GATE])))}
print("rows %d: build %d (%d days), gate %d (%d days)" % (N, BUILD.sum(), len(np.unique(dt[BUILD])), GATE.sum(), out["gate_days"]), flush=True)
print("\nEACH FACTOR (votes x next move, cents; kept if the build-period 60-minute mean is above zero)")
kept = []; out["factors"] = {}
for nm in NAMES:
    v = V[nm]; r = {"votes_pct": round(100 * float((v != 0).mean()), 2)}
    for pn, pm in (("build", BUILD), ("gate", GATE)):
        m = pm & (v != 0)
        r[pn] = {h: cmean(v[m] * F[h][m], dt[m]) for h in (15, 30, 60)}
    r["kept"] = bool(r["build"][60].get("mean_c", -1) > 0)
    if r["kept"]: kept.append(nm)
    out["factors"][nm] = r
    g = lambda q, h: "%7s (t %5s)" % (r[q][h].get("mean_c"), r[q][h].get("t"))
    print("  %-40s votes %5.2f%% | build 15m %s 30m %s 60m %s | gate 15m %s 30m %s 60m %s | %s" % (nm, r["votes_pct"], g("build", 15), g("build", 30), g("build", 60), g("gate", 15), g("gate", 30), g("gate", 60), "KEPT" if r["kept"] else "dropped"), flush=True)
out["kept"] = kept
# how often the kept factors vote together
M = np.column_stack([V[k] for k in kept])
cc = np.corrcoef(M.T) if len(kept) > 1 else np.ones((1, 1))
out["vote_correlation"] = {kept[i][:2] + "-" + kept[j][:2]: round(float(cc[i, j]), 3) for i in range(len(kept)) for j in range(i + 1, len(kept))}
print("\nvote correlation between kept factors: %s" % out["vote_correlation"], flush=True)
score = M.sum(axis=1); side = np.sign(score); size = np.abs(score)
print("size of the score, %% of moments: %s" % {int(k): round(100 * float((size == k).mean()), 2) for k in range(0, len(kept) + 1)}, flush=True)
# the high group: decided on counts in the gate period, before any outcome
L = 1
for cand in range(len(kept), 1, -1):
    m = GATE & (size >= cand)
    if m.sum() >= 300 and len(np.unique(dt[m])) >= 60: L = cand; break
out["high_group_size"] = int(L)
print("high group: size %d or more (gate period: %d moments on %d days)" % (L, (GATE & (size >= L)).sum(), len(np.unique(dt[GATE & (size >= L)]))), flush=True)
out["groups"] = {}
for pn, pm in (("build", BUILD), ("gate", GATE)):
    print("\n%s PERIOD  mean move toward the score's side, cents" % pn.upper()); g = {}
    for k in range(1, len(kept) + 1):
        m = pm & (size == k)
        g[str(k)] = {h: cmean(side[m] * F[h][m], dt[m]) for h in (15, 30, 60)}
        print("  size %d: n %6d (%4d days) | 15m %7s (t %5s) | 30m %7s (t %5s) | 60m %7s (t %5s)" % (k, g[str(k)][60]["n"], g[str(k)][60]["days"], g[str(k)][15].get("mean_c"), g[str(k)][15].get("t"),
              g[str(k)][30].get("mean_c"), g[str(k)][30].get("t"), g[str(k)][60].get("mean_c"), g[str(k)][60].get("t")), flush=True)
    m = pm & (size >= L)
    g["high"] = {h: cmean(side[m] * F[h][m], dt[m]) for h in (15, 30, 60)}
    print("  size %d+: n %6d (%4d days) | 15m %7s (t %5s) | 30m %7s (t %5s) | 60m %7s (t %5s)" % (L, g["high"][60]["n"], g["high"][60]["days"], g["high"][15].get("mean_c"), g["high"][15].get("t"),
          g["high"][30].get("mean_c"), g["high"][30].get("t"), g["high"][60].get("mean_c"), g["high"][60].get("t")), flush=True)
    out["groups"][pn] = g
# the judged check, gate period
res = {}
for h in (15, 30, 60):
    a = GATE & (size >= L); b = GATE & (size == 1)
    res[h] = cdiff(side[a] * F[h][a], dt[a], side[b] * F[h][b], dt[b])
usable = [out["groups"]["gate"][str(k)][60]["mean_c"] for k in range(1, len(kept) + 1) if "mean_c" in out["groups"]["gate"][str(k)][60]]
mono = all(usable[i + 1] >= usable[i] for i in range(len(usable) - 1))
ok = L >= 2 and "t" in res[60] and res[60]["diff_c"] > 0 and res[60]["t"] >= 2 and mono
out["judged"] = {"diff_by_horizon": {str(h): res[h] for h in res}, "means_do_not_fall": bool(mono), "pass": bool(ok)}
print("\nJUDGED (gate): high group minus size 1 | 60m %s | 30m %s | 15m %s" % (res[60], res[30], res[15]))
print("means do not fall as size rises (60m, gate): %s  -> STEP 1 %s" % (mono, "PASS" if ok else "NO PASS"), flush=True)
json.dump(out, open(os.path.join(HERE, "s1_step1_results_v1.json"), "w"), indent=1)
print("S1_END", flush=True)
