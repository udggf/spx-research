#!/usr/bin/env python3
"""PREREG NB-D (`nbd_signs_points_train2_v1.py`): the owner's ten reversal signs, one point each, counted in his context.
D1: 4+ points against 0-1 (and the four groups must not fall). D2: signs 1-4 together against the rest. Each sign alone is shown.
SPY, allowed rows only, no 2021 price. Nothing is fitted."""
import glob, json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H

MM = os.path.expanduser("~/mm")
D = np.load(os.path.join(HERE, "ag_a12_dataset.npz"))
dt0 = D["dec_dt"].astype(np.int64); K = H.keep(dt0)
dt = dt0[K]; tm = D["dec_tm"].astype(np.int64)[K]; X = D["Xctx"].astype(np.float32)[K]
H.refuse(dt, "NB-D decisions"); N = len(dt)
fs = [f for f in sorted(glob.glob(MM + "/in/moomoo/1m/SPY/*.parquet")) if "2018-11" <= os.path.basename(f)[:7] <= "2025-11" and not ("2021-01" <= os.path.basename(f)[:7] <= "2021-12")]
raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]) for f in fs], ignore_index=True)
ts = pd.to_datetime(raw["time_key"].astype(str)); raw["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int64)
raw = raw[H.keep(raw["di"].to_numpy())]; H.refuse(raw["di"].to_numpy(), "NB-D price bars")
rth = raw[(raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["di", "m"]).sort_values(["di", "m"]).reset_index(drop=True)
px = rth.set_index(["di", "m"])["close"]


def at(s, mm):
    return s.reindex(pd.MultiIndex.from_arrays([dt, mm])).to_numpy()


ent = at(px, tm + 1)
R = pd.DataFrame({"dt": dt, "tm": tm})
for Hh in (30, 60):
    R["f%d" % Hh] = (at(px, tm + 1 + Hh) / ent - 1.0) * 68000.0
R["fc"] = np.where(tm + 1 < 955, (at(px, np.full(N, 955)) / ent - 1.0) * 68000.0, np.nan)
OUTS = (("30m", "f30"), ("60m", "f60"), ("to_close", "fc"))
PERIODS = (("all", np.ones(N, bool)), ("2019_2020", dt < 20210101), ("2022_Nov2025", dt >= 20220101))

o_, h_, l_, c_, v_ = (rth[k].to_numpy(np.float64) for k in ("open", "high", "low", "close", "volume"))
a1_ = np.maximum(pd.Series(h_ - l_).rolling(20, min_periods=5).mean().to_numpy(), 1e-4)
ma_ = pd.Series(c_).rolling(20, min_periods=10).mean().to_numpy()
mb_ = np.maximum(pd.Series(np.abs(c_ - o_)).rolling(20, min_periods=5).median().shift(1).bfill().to_numpy(), 1e-4)
mv_ = np.maximum(pd.Series(v_).rolling(20, min_periods=5).median().shift(1).bfill().to_numpy(), 1.0)
di_ = rth["di"].to_numpy(); m_ = rth["m"].to_numpy()
ud, ustart, ucount = np.unique(di_, return_index=True, return_counts=True)
day_slice = {int(d): (int(s), int(s + n)) for d, s, n in zip(ud, ustart, ucount)}
NAMES = ["1 big engulfing", "2 candles accumulating", "3 breaks the mid band", "4 no claim back", "5 volume on the move", "6 failed pushes",
         "7 first close back off the extreme", "8 solid candle through mid", "9 sudden snap", "10 no more new extremes"]


def signs_bear(o, h, l, c, v, ma, a1, mb, mv, p):
    """The ten signs in their bearish form at bar p (bars up to p only). For the bullish form the caller passes mirrored prices."""
    s = np.zeros(10, int); body = c - o; a = a1[p]; d = c - ma
    for j in range(p, max(1, p - 4) - 1, -1):
        if body[j] < 0 and max(o[j], c[j]) >= max(o[j - 1], c[j - 1]) and min(o[j], c[j]) <= min(o[j - 1], c[j - 1]) and -body[j] >= 2.0 * mb[j]:
            s[0] = 1; break
    s[1] = int((body[p - 3:p + 1] < 0).sum() >= 3)
    s[2] = int(any(d[j - 1] > 0 and d[j] < 0 for j in range(max(1, p - 4), p + 1)))
    for j in range(p - 3, max(1, p - 15) - 1, -1):
        if np.isfinite(d[j - 1]) and d[j - 1] * d[j] < 0:
            s[3] = int(d[j] < 0 and bool((d[j + 1:p + 1] < 0).all())); break
    w = np.arange(p - 4, p + 1); dn = w[body[w] < 0]
    if len(dn):
        j = dn[np.argmin(body[dn])]; s[4] = int(v[j] >= 2.0 * mv[j])
    hw = h[p - 14:p + 1]; Hm = hw.max(); zt = hw >= Hm - 0.5 * a
    nt = int(zt[0]) + int((zt[1:] & ~zt[:-1]).sum()); last = 14 - int(np.nonzero(zt)[0][-1])
    s[5] = int(nt >= 2 and last <= 5 and c[p] <= Hm - a)
    s[6] = int((14 - int(np.argmax(hw))) <= 4 and any(c[j] < l[j - 1] for j in range(p - 2, p + 1)))
    s[7] = int(any(body[j] < 0 and -body[j] >= 0.6 * max(h[j] - l[j], 1e-9) and -body[j] >= mb[j] and o[j] > ma[j] and c[j] < ma[j] for j in range(p - 2, p + 1)))
    s[8] = int(any(body[j] < 0 and (h[j] - l[j]) >= 2.5 * a1[j] and h[j] >= Hm - a for j in range(p - 1, p + 1)))
    s[9] = int(h[p - 4:p + 1].max() < h[max(0, p - 19):p - 4].max())
    return s


htf_dn, htf_up = X[:, 5], X[:, 6]
side = np.where((htf_up >= 1) & (htf_dn == 0), -1, np.where((htf_dn >= 1) & (htf_up == 0), 1, 0))        # the reversal side
SG = np.zeros((N, 10), int); okrow = np.zeros(N, bool)
for d, rows in pd.Series(np.arange(N)).groupby(dt).indices.items():
    s0, s1 = day_slice[int(d)]
    o, h, l, c, v, ma, a1, mb, mv, mm = o_[s0:s1], h_[s0:s1], l_[s0:s1], c_[s0:s1], v_[s0:s1], ma_[s0:s1], a1_[s0:s1], mb_[s0:s1], mv_[s0:s1], m_[s0:s1]
    pos = np.searchsorted(mm, tm[rows])
    for r, p in zip(rows, pos):
        if side[r] == 0 or p >= len(c) or mm[p] != tm[r] or p < 14: continue
        SG[r] = signs_bear(o, h, l, c, v, ma, a1, mb, mv, p) if side[r] == -1 else signs_bear(-o, -l, -h, -c, v, -ma, a1, mb, mv, p)
        okrow[r] = True
pts = SG.sum(axis=1)


def cdiff(ya, da, yb, db_):
    oka, okb = np.isfinite(ya), np.isfinite(yb); ya, da, yb, db_ = ya[oka], da[oka], yb[okb], db_[okb]
    if len(ya) < 50 or len(yb) < 50 or len(np.unique(da)) < 30: return {"n": int(len(ya)), "base_n": int(len(yb)), "days": int(len(np.unique(da)))}
    y = np.concatenate([ya, yb]); x = np.concatenate([np.ones(len(ya)), np.zeros(len(yb))]); dd = np.concatenate([da, db_])
    beta = ya.mean() - yb.mean(); e = y - np.where(x == 1, ya.mean(), yb.mean()); xt = x - x.mean()
    se = np.sqrt((pd.Series(xt * e).groupby(dd).sum() ** 2).sum()) / (xt ** 2).sum()
    return {"n": int(len(ya)), "base_n": int(len(yb)), "days": int(len(np.unique(da))), "read_c": round(float(ya.mean()), 2), "base_c": round(float(yb.mean()), 2), "diff_c": round(float(beta), 2), "t": round(float(beta / se), 2)}


def check(name, a_mask, b_mask):
    o = {}
    for nm, col in OUTS:
        f = side * R[col].to_numpy(float); r = {}
        for pn, pm in PERIODS:
            r[pn] = cdiff(f[a_mask & pm], dt[a_mask & pm], f[b_mask & pm], dt[b_mask & pm])
        o[nm] = r
    v = o["60m"]
    if "t" not in v["all"]: o["reading"] = "TOO FEW"
    else:
        firm = all("t" in v[k] for k in ("2019_2020", "2022_Nov2025")) and abs(v["all"]["t"]) >= 2 and np.sign(v["2019_2020"]["diff_c"]) == np.sign(v["2022_Nov2025"]["diff_c"])
        o["reading"] = ("VALID" if v["all"]["diff_c"] > 0 else "OPPOSITE") if firm else "NOT SHOWN"
    print("%-36s n %6s / %6s (%4s days) | 60m read %7s base %7s diff %7s (t %5s) | periods %7s / %7s | 30m diff %7s (t %5s) | close diff %7s (t %5s) | %s" % (
        name, v["all"].get("n"), v["all"].get("base_n"), v["all"].get("days"), v["all"].get("read_c"), v["all"].get("base_c"), v["all"].get("diff_c"), v["all"].get("t"),
        v["2019_2020"].get("diff_c"), v["2022_Nov2025"].get("diff_c"), o["30m"]["all"].get("diff_c"), o["30m"]["all"].get("t"), o["to_close"]["all"].get("diff_c"), o["to_close"]["all"].get("t"), o["reading"]), flush=True)
    return o


out = {"rows": int(N), "in_context": int(okrow.sum()), "context_days": int(len(np.unique(dt[okrow]))), "share_bearish_side_pct": round(100 * float((side[okrow] == -1).mean()), 1)}
print("rows %d, in context %d (%.1f%%) on %d days; reversal side down in %.1f%% of them" % (N, okrow.sum(), 100 * okrow.mean(), out["context_days"], out["share_bearish_side_pct"]), flush=True)
out["points_distribution_pct"] = {str(k): round(100 * float((pts[okrow] == k).mean()), 2) for k in range(11)}
print("points distribution %%: %s" % out["points_distribution_pct"], flush=True)
print("share of context moments with each sign %%: %s" % {NAMES[i]: round(100 * float(SG[okrow, i].mean()), 1) for i in range(10)}, flush=True)
# groups
f60 = side * R["f60"].to_numpy(float); f30 = side * R["f30"].to_numpy(float); grp = {}
print("\nGROUPS (reversal-side move, cents)")
for nm, lo, hi in (("0-1", 0, 1), ("2-3", 2, 3), ("4-5", 4, 5), ("6+", 6, 10)):
    m = okrow & (pts >= lo) & (pts <= hi); ok = m & np.isfinite(f60)
    grp[nm] = {"n": int(ok.sum()), "days": int(len(np.unique(dt[ok]))), "mean60_c": round(float(f60[ok].mean()), 2) if ok.sum() else None, "mean30_c": round(float(np.nanmean(f30[m])), 2) if m.sum() else None,
               "by_period_60": [round(float(f60[ok & pm].mean()), 2) if (ok & pm).sum() else None for _, pm in PERIODS[1:]]}
    print("  points %-4s n %6d (%4d days) | 60m %7s | 30m %7s | periods %s" % (nm, grp[nm]["n"], grp[nm]["days"], grp[nm]["mean60_c"], grp[nm]["mean30_c"], grp[nm]["by_period_60"]), flush=True)
out["groups"] = grp
usable = [g["mean60_c"] for g in grp.values() if g["n"] >= 50 and g["days"] >= 30]
mono = all(usable[i + 1] >= usable[i] for i in range(len(usable) - 1)); out["groups_do_not_fall"] = bool(mono)
print("  groups do not fall as points rise: %s" % mono)
print("\nJUDGED")
d1 = check("D1 4+ points vs 0-1", okrow & (pts >= 4), okrow & (pts <= 1))
if d1["reading"] == "VALID" and not mono: d1["reading"] = "NOT SHOWN (t passes, groups fall)"
d2m = okrow & (SG[:, :4].sum(axis=1) == 4)
d2 = check("D2 signs 1-4 together vs the rest", d2m, okrow & ~d2m)
out["D1"], out["D2"] = d1, d2
print("  D1: %s   D2: %s" % (d1["reading"], d2["reading"]))
print("\nEACH SIGN ALONE, present vs absent in the context (shown, not judged)")
out["signs_alone"] = {}
for i in range(10):
    out["signs_alone"][NAMES[i]] = check(NAMES[i], okrow & (SG[:, i] == 1), okrow & (SG[:, i] == 0))
json.dump(out, open(os.path.join(HERE, "nbd_results_v1.json"), "w"), indent=1)
print("NBD_END", flush=True)
