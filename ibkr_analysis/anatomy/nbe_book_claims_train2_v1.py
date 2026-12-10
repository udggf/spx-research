#!/usr/bin/env python3
"""PREREG NB-E (`nbe_book_claims_train2_v1.py`): five claims from the owner's four books, each against a matched base.
E1 spring / upthrust with vs against the hourly trend; E2 low- vs high-volume retest of a broken session level; E3 the no-supply /
no-demand test bar; E4 hammer / shooting star at the range edge with vs without high volume; E5 quiet vs loud wide bar.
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
H.refuse(dt, "NB-E decisions"); N = len(dt)
fs = [f for f in sorted(glob.glob(MM + "/in/moomoo/1m/SPY/*.parquet")) if "2018-11" <= os.path.basename(f)[:7] <= "2025-11" and not ("2021-01" <= os.path.basename(f)[:7] <= "2021-12")]
raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]) for f in fs], ignore_index=True)
ts = pd.to_datetime(raw["time_key"].astype(str)); raw["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int64)
raw = raw[H.keep(raw["di"].to_numpy())]; H.refuse(raw["di"].to_numpy(), "NB-E price bars")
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
mv_ = np.maximum(pd.Series(v_).rolling(20, min_periods=5).median().shift(1).bfill().to_numpy(), 1.0)
di_ = rth["di"].to_numpy(); m_ = rth["m"].to_numpy()
ud, ustart, ucount = np.unique(di_, return_index=True, return_counts=True)
day_slice = {int(d): (int(s), int(s + n)) for d, s, n in zip(ud, ustart, ucount)}
slp5 = X[:, 8]; h1_slp = X[:, 29]
trend = np.where(h1_slp > 0.5, 1, np.where(h1_slp < -0.5, -1, 0))
KEYS = ("e1", "e2", "e3", "e4", "e5")
S = {k: np.zeros(N, int) for k in KEYS}; Kd = {k: np.zeros(N, int) for k in KEYS}        # side; 1 = read, 2 = base


def retest(o, h, l, c, v, a, mvp, p, up):
    """E2 for one direction (up=True: break above the session high). Mirrored prices are passed for the down case. Returns 0 / 1 / 2."""
    rm = np.maximum.accumulate(h[:p + 1]); ar = np.arange(p + 1); im = np.maximum.accumulate(np.where(h[:p + 1] >= rm, ar, 0))
    for b in range(p - 3, max(21, p - 30) - 1, -1):
        if c[b] > rm[b - 1] and b - im[b - 1] >= 20:
            L = rm[b - 1]
            if (c[b + 1:p + 1] < L - a).any(): return 0
            if l[p - 2:p + 1].min() <= L + a and c[p] >= L - 0.5 * a:
                vr = v[p - 2:p + 1].mean() / mvp
                return 1 if vr <= 0.8 else (2 if vr >= 1.2 else 0)
            return 0
    return 0


for d, rows in pd.Series(np.arange(N)).groupby(dt).indices.items():
    s0, s1 = day_slice[int(d)]
    o, h, l, c, v, a1, mv, mm = o_[s0:s1], h_[s0:s1], l_[s0:s1], c_[s0:s1], v_[s0:s1], a1_[s0:s1], mv_[s0:s1], m_[s0:s1]
    body = c - o; rng = h - l; n = len(c)
    pos = np.searchsorted(mm, tm[rows])
    for r, p in zip(rows, pos):
        if p >= n or mm[p] != tm[r] or p < 14: continue
        a = a1[p]
        # E1 spring / upthrust with vs against the hourly trend
        if p >= 24 and trend[r] != 0:
            w0 = max(0, p - 39); PL = l[w0:p - 9].min(); PH = h[w0:p - 9].max()
            sp = l[p - 9:p + 1].min() < PL and c[p] >= PL + 0.5 * a; ut = h[p - 9:p + 1].max() > PH and c[p] <= PH - 0.5 * a
            if sp != ut:
                sd = 1 if sp else -1; S["e1"][r] = sd; Kd["e1"][r] = 1 if sd == trend[r] else 2
        # E2 low- vs high-volume retest of a broken session level
        if p >= 26:
            ku = retest(o, h, l, c, v, a, mv[p], p, True); kdn = retest(-o, -l, -h, -c, v, a, mv[p], p, False)
            if ku and not kdn: S["e2"][r], Kd["e2"][r] = 1, ku
            elif kdn and not ku: S["e2"][r], Kd["e2"][r] = -1, kdn
        # E3 no-supply / no-demand test bar
        mvdir = 1 if slp5[r] > 0.5 else (-1 if slp5[r] < -0.5 else 0)
        if mvdir != 0 and body[p] * mvdir < 0:
            quiet = rng[p] <= 0.7 * a and v[p] < v[p - 1] and v[p] < v[p - 2]
            S["e3"][r] = mvdir; Kd["e3"][r] = 1 if quiet else 2
        # E4 hammer / shooting star at the edge of the last 30 bars, with vs without high volume
        if p >= 15:
            w0 = max(0, p - 34); lo30 = l[w0:p - 4].min(); hi30 = h[w0:p - 4].max(); got = 0
            for j in (p, p - 1):
                if rng[j] <= 0: continue
                bd = abs(body[j]); lt = min(o[j], c[j]) - l[j]; ut_ = h[j] - max(o[j], c[j])
                ham = lt > 0 and lt >= 2 * bd and ut_ <= 0.25 * rng[j] and l[j] <= lo30 + a
                star = ut_ > 0 and ut_ >= 2 * bd and lt <= 0.25 * rng[j] and h[j] >= hi30 - a
                if ham != star:
                    S["e4"][r] = 1 if ham else -1; Kd["e4"][r] = 1 if v[j] >= 1.5 * mv[j] else 2; got = 1
                if got: break
        # E5 quiet vs loud wide bar
        if rng[p] >= 1.5 * a and body[p] != 0:
            vr = v[p] / mv[p]
            if vr <= 0.7: S["e5"][r], Kd["e5"][r] = int(np.sign(body[p])), 1
            elif vr >= 1.0: S["e5"][r], Kd["e5"][r] = int(np.sign(body[p])), 2


def cmean(y, d):
    ok = np.isfinite(y); y, d = y[ok], d[ok]
    if len(y) < 50: return None
    m = y.mean(); se = np.sqrt((pd.Series(y - m).groupby(d).sum() ** 2).sum()) / len(y)
    return (round(float(m), 2), round(float(m / se), 2))


def cdiff(ya, da, yb, db_):
    oka, okb = np.isfinite(ya), np.isfinite(yb); ya, da, yb, db_ = ya[oka], da[oka], yb[okb], db_[okb]
    if len(ya) < 50 or len(yb) < 50 or len(np.unique(da)) < 30: return {"n": int(len(ya)), "base_n": int(len(yb)), "days": int(len(np.unique(da)))}
    y = np.concatenate([ya, yb]); x = np.concatenate([np.ones(len(ya)), np.zeros(len(yb))]); dd = np.concatenate([da, db_])
    beta = ya.mean() - yb.mean(); e = y - np.where(x == 1, ya.mean(), yb.mean()); xt = x - x.mean()
    se = np.sqrt((pd.Series(xt * e).groupby(dd).sum() ** 2).sum()) / (xt ** 2).sum()
    return {"n": int(len(ya)), "base_n": int(len(yb)), "days": int(len(np.unique(da))), "read_c": round(float(ya.mean()), 2), "base_c": round(float(yb.mean()), 2), "diff_c": round(float(beta), 2), "t": round(float(beta / se), 2)}


def check(name, key, two_sided=False):
    sd = S[key]; a_mask = Kd[key] == 1; b_mask = Kd[key] == 2; o = {}
    for nm, col in OUTS:
        f = sd * R[col].to_numpy(float); r = {}
        for pn, pm in PERIODS:
            r[pn] = cdiff(f[a_mask & pm], dt[a_mask & pm], f[b_mask & pm], dt[b_mask & pm])
        o[nm] = r
    v = o["60m"]
    if "t" not in v["all"]: o["reading"] = "TOO FEW"
    else:
        firm = all("t" in v[k] for k in ("2019_2020", "2022_Nov2025")) and abs(v["all"]["t"]) >= 2 and np.sign(v["2019_2020"]["diff_c"]) == np.sign(v["2022_Nov2025"]["diff_c"])
        if not firm: o["reading"] = "NOT SHOWN"
        elif two_sided: o["reading"] = "VALID: " + ("quiet wide bars continue MORE (Chen)" if v["all"]["diff_c"] > 0 else "quiet wide bars continue LESS (Wyckoff / Coulling)")
        else: o["reading"] = "VALID" if v["all"]["diff_c"] > 0 else "OPPOSITE"
    f60 = sd * R["f60"].to_numpy(float); o["read_own_mean_60m"] = cmean(f60[a_mask], dt[a_mask])
    out[name] = o
    print("%-44s n %6s / %6s (%4s days) | 60m read %7s base %7s diff %7s (t %5s) | periods %7s / %7s | 30m diff %7s (t %5s) | close diff %7s (t %5s) | read vs zero %s | %s" % (
        name, v["all"].get("n"), v["all"].get("base_n"), v["all"].get("days"), v["all"].get("read_c"), v["all"].get("base_c"), v["all"].get("diff_c"), v["all"].get("t"),
        v["2019_2020"].get("diff_c"), v["2022_Nov2025"].get("diff_c"), o["30m"]["all"].get("diff_c"), o["30m"]["all"].get("t"), o["to_close"]["all"].get("diff_c"), o["to_close"]["all"].get("t"),
        o["read_own_mean_60m"], o["reading"]), flush=True)


out = {"rows": int(N), "days": int(len(np.unique(dt)))}
print("rows %d, days %d" % (N, out["days"]), flush=True)
check("E1 spring / upthrust WITH the hourly trend", "e1")
check("E2 LOW-volume retest of a broken level", "e2")
check("E3 no-supply / no-demand test bar", "e3")
check("E4 hammer / star at the edge WITH volume", "e4")
check("E5 QUIET wide bar (vs loud)", "e5", two_sided=True)
json.dump(out, open(os.path.join(HERE, "nbe_results_v1.json"), "w"), indent=1)
print("NBE_END", flush=True)
