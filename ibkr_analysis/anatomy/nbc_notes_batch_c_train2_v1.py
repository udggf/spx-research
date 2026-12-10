#!/usr/bin/env python3
"""PREREG NB-C (`nbc_notes_batch_c_train2_v1.py`): the owner's sequence reads R10, R16, R17/R29, R18, R22, R27, R28, R30, R31, each alone.
Identification checks on SPY. No row of either reserved year is loaded; the margin days serve only as lookback for the daily series.
Difference of means over all rows against a matched base, day-clustered standard error. No model."""
import glob, json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H

MM = os.path.expanduser("~/mm")
D = np.load(os.path.join(HERE, "ag_a12_dataset.npz"))
dt0 = D["dec_dt"].astype(np.int64); K = H.keep(dt0)
dt = dt0[K]; tm = D["dec_tm"].astype(np.int64)[K]; gk = D["dec_gk"].astype(np.int64)[K]; X = D["Xctx"].astype(np.float32)[K]
H.refuse(dt, "NB-C decisions")
X1 = D["X1m"][gk].astype(np.float32)
N = len(dt)
fs = [f for f in sorted(glob.glob(MM + "/in/moomoo/1m/SPY/*.parquet")) if "2018-11" <= os.path.basename(f)[:7] <= "2025-11" and not ("2021-01" <= os.path.basename(f)[:7] <= "2021-12")]
raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]) for f in fs], ignore_index=True)
ts = pd.to_datetime(raw["time_key"].astype(str)); raw["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int64)
raw = raw[(~H.in_holdout(raw["di"].to_numpy())) & (raw["di"] < H.Y2_PURGE_FIRST)]          # kept days plus the margin days, as lookback
H.refuse(raw["di"].to_numpy(), "NB-C price bars")
rth = raw[(raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["di", "m"]).sort_values(["di", "m"]).reset_index(drop=True)
rth["seg"] = (rth["di"] > 20210101).astype(int)
px = rth.set_index(["di", "m"])["close"]


def at(s, mm, dd=None):
    return s.reindex(pd.MultiIndex.from_arrays([dt if dd is None else dd, mm])).to_numpy()


ent = at(px, tm + 1)
R = pd.DataFrame({"dt": dt, "tm": tm})
for Hh in (30, 60):
    R["f%d" % Hh] = (at(px, tm + 1 + Hh) / ent - 1.0) * 68000.0
R["fc"] = np.where(tm + 1 < 955, (at(px, np.full(N, 955)) / ent - 1.0) * 68000.0, np.nan)
OUTS = (("30m", "f30"), ("60m", "f60"), ("to_close", "fc"))
PERIODS = (("all", np.ones(N, bool)), ("2019_2020", dt < 20210101), ("2022_Nov2025", dt >= 20220101))

# ---------- one-minute arrays ----------
o_, h_, l_, c_ = (rth[k].to_numpy(np.float64) for k in ("open", "high", "low", "close"))
a1_ = np.maximum(pd.Series(h_ - l_).rolling(20, min_periods=5).mean().to_numpy(), 1e-4)
ma_ = pd.Series(c_).rolling(20, min_periods=10).mean().to_numpy()
sd_ = np.maximum(pd.Series(c_).rolling(20, min_periods=10).std(ddof=0).to_numpy(), 1e-5)
di_ = rth["di"].to_numpy(); m_ = rth["m"].to_numpy()
ud, ustart, ucount = np.unique(di_, return_index=True, return_counts=True)
day_slice = {int(d): (int(s), int(s + n)) for d, s, n in zip(ud, ustart, ucount)}

# ---------- daily series (restarted in each period; no 2021 price anywhere) ----------
dd = rth.groupby("di", sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), seg=("seg", "first")).reset_index()
gs = dd.groupby("seg", sort=False)
dd["n_in_seg"] = gs.cumcount()
dd["e20"] = gs["c"].transform(lambda s: s.ewm(span=20, adjust=False).mean().shift(1)); dd["e60"] = gs["c"].transform(lambda s: s.ewm(span=60, adjust=False).mean().shift(1))
dd.loc[dd["n_in_seg"] < 120, ["e20", "e60"]] = np.nan
dd["rg"] = dd["h"] - dd["l"]
dd["atr"] = dd.groupby("seg", sort=False)["rg"].transform(lambda s: s.rolling(14, min_periods=14).mean().shift(1))
for k in ("o", "h", "l", "c"):
    dd["p" + k] = dd.groupby("seg", sort=False)[k].transform(lambda s: s.shift(1))
gs = dd.groupby("seg", sort=False)
dd["bp"] = (dd["c"] - gs["c"].transform(lambda s: s.rolling(20, min_periods=20).mean())) / (2.0 * np.maximum(gs["c"].transform(lambda s: s.rolling(20, min_periods=20).std(ddof=0)), 1e-6))
dd["up"] = (dd["c"] > dd["o"]).astype(float); dd["dn"] = (dd["c"] < dd["o"]).astype(float)
gs = dd.groupby("seg", sort=False)
dd["up3"] = gs["up"].transform(lambda s: s.shift(1) + s.shift(2) + s.shift(3)); dd["dn3"] = gs["dn"].transform(lambda s: s.shift(1) + s.shift(2) + s.shift(3))
dd["bp4"] = gs["bp"].transform(lambda s: s.shift(4))
DD = dd.set_index("di")

# ---------- hourly volume ----------
rth["b1h"] = (rth["m"] - 541) // 60
hb = rth.groupby(["di", "b1h"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), v=("volume", "sum"), seg=("seg", "first")).reset_index()
hb["atr"] = (hb["h"] - hb["l"]).rolling(14, min_periods=5).mean().shift(1)
hb["vmed"] = hb.groupby(["seg", "b1h"], sort=False)["v"].transform(lambda s: s.rolling(20, min_periods=20).median().shift(1))
hb["vr"] = hb["v"] / np.maximum(hb["vmed"], 1.0)
HB = hb.set_index(["di", "b1h"])

# ---------- the event loop ----------
S = {k: np.zeros(N, int) for k in ("r10", "r17", "r18", "r30", "r27", "r16")}      # the side
Kd = {k: np.zeros(N, int) for k in S}                                               # 1 = read, 2 = base
dec_by_day = pd.Series(np.arange(N)).groupby(dt).indices


def hold(L, A, opn, runlo, runhi, since_lo, since_hi, cp):
    """+1 = held from above at L, -1 = held from below, 0 = neither."""
    if not (np.isfinite(L) and np.isfinite(A)): return 0
    if opn > L + 0.15 * A and abs(runlo - L) <= 0.15 * A and since_lo <= 60 and cp > L: return 1
    if opn < L - 0.15 * A and abs(runhi - L) <= 0.15 * A and since_hi <= 60 and cp < L: return -1
    return 0


for d, rows in dec_by_day.items():
    s0, s1 = day_slice[int(d)]
    o, h, l, c, a1, ma, sd, mm = o_[s0:s1], h_[s0:s1], l_[s0:s1], c_[s0:s1], a1_[s0:s1], ma_[s0:s1], sd_[s0:s1], m_[s0:s1]
    n = len(c); ar = np.arange(n)
    runlo = np.minimum.accumulate(l); runhi = np.maximum.accumulate(h)
    ilo = np.maximum.accumulate(np.where(l <= runlo, ar, 0)); ihi = np.maximum.accumulate(np.where(h >= runhi, ar, 0))
    dif = c - ma
    dr = DD.loc[int(d)]
    A, e20, e60, po, ph, pl, pc = dr["atr"], dr["e20"], dr["e60"], dr["po"], dr["ph"], dr["pl"], dr["pc"]
    reals = [e for e in (e20, e60) if np.isfinite(e)]
    plcs = [e + s * A for e in reals for s in (0.7, -0.7)] if np.isfinite(A) else []
    plcs = [L for L in plcs if all(abs(L - e) >= 0.3 * A for e in reals)]
    prng = ph - pl if np.isfinite(ph) else np.nan
    lw = (min(po, pc) - pl) / prng if np.isfinite(prng) and prng > 0 else np.nan
    uw = (ph - max(po, pc)) / prng if np.isfinite(prng) and prng > 0 else np.nan
    pos = np.searchsorted(mm, tm[rows])
    for r, p in zip(rows, pos):
        if p >= n or mm[p] != tm[r]: continue
        a = a1[p]
        # R10: the most recent close-through of the midline, 3 to 15 bars ago
        for j in range(p - 3, max(1, p - 15) - 1, -1):
            if np.isfinite(dif[j - 1]) and dif[j - 1] * dif[j] < 0:
                dirn = 1 if dif[j] > 0 else -1; sg = slice(j + 1, p + 1)
                back = (dif[sg] * dirn < 0).any()
                retest = ((h[sg] >= ma[sg] - 0.5 * sd[sg]).any() if dirn == -1 else (l[sg] <= ma[sg] + 0.5 * sd[sg]).any())
                if (not back) and retest: S["r10"][r], Kd["r10"][r] = dirn, 1
                elif back and dif[p] * dirn < 0: S["r10"][r], Kd["r10"][r] = dirn, 2
                break
        # R17 / R29: the earlier session high / low, broken and held against failed
        if p >= 30:
            L = h[:p - 29].max(); res = 0
            if h[p - 29:p - 9].max() < L and h[p - 9:p + 1].max() >= L - a:
                res = 1 if c[p] > L else (2 if c[p] < L - a else 0)
                if res: S["r17"][r], Kd["r17"][r] = 1, res
            if not res:
                L = l[:p - 29].min()
                if l[p - 29:p - 9].min() > L and l[p - 9:p + 1].min() <= L + a:
                    res = 1 if c[p] < L else (2 if c[p] > L + a else 0)
                    if res: S["r17"][r], Kd["r17"][r] = -1, res
        # R18: separate pushes into the top / bottom zone of the last 15 bars
        if p >= 14:
            hw, lw_ = h[p - 14:p + 1], l[p - 14:p + 1]
            Hm, Lm = hw.max(), lw_.min()
            zt = hw >= Hm - 0.5 * a; zb = lw_ <= Lm + 0.5 * a
            nt = int(zt[0]) + int((zt[1:] & ~zt[:-1]).sum()); nb = int(zb[0]) + int((zb[1:] & ~zb[:-1]).sum())
            at_ = 14 - int(np.nonzero(zt)[0][-1]); ab = 14 - int(np.nonzero(zb)[0][-1])
            okt = at_ <= 5 and c[p] <= Hm - a; okb = ab <= 5 and c[p] >= Lm + a
            if okt and okb:
                if at_ < ab: okb = False
                elif ab < at_: okt = False
                else: okt = okb = False
            if okt: S["r18"][r], Kd["r18"][r] = -1, (1 if nt >= 2 else 2)
            elif okb: S["r18"][r], Kd["r18"][r] = 1, (1 if nb >= 2 else 2)
        # R30: a failed breakdown / breakout of the 30 bars that ended 10 bars ago
        if p >= 24:
            w0 = max(0, p - 39)
            PL = l[w0:p - 9].min(); PH = h[w0:p - 9].max(); lo_c = hi_c = 0
            if l[p - 9:p + 1].min() < PL: lo_c = 1 if c[p] >= PL + 0.5 * a else (2 if c[p] < PL else 0)
            if h[p - 9:p + 1].max() > PH: hi_c = 1 if c[p] <= PH - 0.5 * a else (2 if c[p] > PH else 0)
            if lo_c and not hi_c: S["r30"][r], Kd["r30"][r] = 1, lo_c
            elif hi_c and not lo_c: S["r30"][r], Kd["r30"][r] = -1, hi_c
        # R27 and R16: a hold at a daily average (against a placebo level) and at yesterday's extreme (long tail against short)
        args = (o[0], runlo[p], runhi[p], p - ilo[p], p - ihi[p], c[p])
        hr = [hold(L, A, *args) for L in reals]
        up_, dn_ = any(x == 1 for x in hr), any(x == -1 for x in hr)
        if up_ != dn_: S["r27"][r], Kd["r27"][r] = (1 if up_ else -1), 1
        elif not (up_ or dn_):
            hp = [hold(L, A, *args) for L in plcs]
            up_, dn_ = any(x == 1 for x in hp), any(x == -1 for x in hp)
            if up_ != dn_: S["r27"][r], Kd["r27"][r] = (1 if up_ else -1), 2
        hl = 1 if hold(pl, A, *args) == 1 else 0; hh = 1 if hold(ph, A, *args) == -1 else 0
        if hl and not hh and np.isfinite(lw): S["r16"][r], Kd["r16"][r] = 1, (1 if lw >= 0.4 else 2)
        elif hh and not hl and np.isfinite(uw): S["r16"][r], Kd["r16"][r] = -1, (1 if uw >= 0.4 else 2)


def cdiff(ya, da, yb, db_):
    oka, okb = np.isfinite(ya), np.isfinite(yb); ya, da, yb, db_ = ya[oka], da[oka], yb[okb], db_[okb]
    if len(ya) < 50 or len(yb) < 50 or len(np.unique(da)) < 30: return {"n": int(len(ya)), "base_n": int(len(yb)), "days": int(len(np.unique(da)))}
    y = np.concatenate([ya, yb]); x = np.concatenate([np.ones(len(ya)), np.zeros(len(yb))]); d = np.concatenate([da, db_])
    beta = ya.mean() - yb.mean(); e = y - np.where(x == 1, ya.mean(), yb.mean()); xt = x - x.mean()
    se = np.sqrt((pd.Series(xt * e).groupby(d).sum() ** 2).sum()) / (xt ** 2).sum()
    return {"n": int(len(ya)), "base_n": int(len(yb)), "days": int(len(np.unique(da))), "base_days": int(len(np.unique(db_))), "read_c": round(float(ya.mean()), 2), "base_c": round(float(yb.mean()), 2), "diff_c": round(float(beta), 2), "t": round(float(beta / se), 2)}


def check(name, side, base_side, expect=1):
    side = np.asarray(side).astype(int); base_side = np.asarray(base_side).astype(int)
    o = {"share_of_moments_pct": round(100 * float((side != 0).mean()), 2), "expect": expect}
    for nm, col in OUTS:
        f = R[col].to_numpy(float); r = {}
        for pn, pm in PERIODS:
            a = (side != 0) & pm; b = (base_side != 0) & (side == 0) & pm
            r[pn] = cdiff(side[a] * f[a], dt[a], base_side[b] * f[b], dt[b])
        o[nm] = r
    v = o["60m"]
    if "t" not in v["all"]: o["reading"] = "TOO FEW"
    else:
        halves = all("t" in v[k] for k in ("2019_2020", "2022_Nov2025"))
        firm = halves and abs(v["all"]["t"]) >= 2 and np.sign(v["2019_2020"]["diff_c"]) == np.sign(v["2022_Nov2025"]["diff_c"])
        o["reading"] = ("VALID READ" if np.sign(v["all"]["diff_c"]) == expect else "OPPOSITE") if firm else "NOT SHOWN"
    out[name] = o
    print("%-48s %5.2f%% n %s / base %s (%s / %s days) | 60m read %s base %s diff %s (t %s) | periods %s / %s | 30m diff %s (t %s) | close diff %s (t %s) | %s" % (
        name, o["share_of_moments_pct"], v["all"].get("n"), v["all"].get("base_n"), v["all"].get("days"), v["all"].get("base_days"), v["all"].get("read_c"), v["all"].get("base_c"), v["all"].get("diff_c"), v["all"].get("t"),
        v["2019_2020"].get("diff_c"), v["2022_Nov2025"].get("diff_c"), o["30m"]["all"].get("diff_c"), o["30m"]["all"].get("t"),
        o["to_close"]["all"].get("diff_c"), o["to_close"]["all"].get("t"), o["reading"]), flush=True)


def z(cnd, v):
    return np.where(cnd, v, 0)


out = {"rows": int(N), "days": int(len(np.unique(dt))), "first": int(dt.min()), "last": int(dt.max())}
print("rows %d, days %d, %d to %d" % (N, out["days"], dt.min(), dt.max()), flush=True)
ev = lambda k: (z(Kd[k] == 1, S[k]), z(Kd[k] == 2, S[k]))
check("1 R10 lost the midline, failed to recover", *ev("r10"))
check("2 R17/R29 broke the earlier extreme and held", *ev("r17"))
check("3 R18 two or more rejections (vs one)", *ev("r18"))
check("4 R30 failed breakdown / breakout", *ev("r30"))
# 5  R22
b1, b5, bdp = X1[:, 5], X1[:, 6], X[:, 4]
upst = (b1 >= 0.85) & (b5 >= 0.85); dnst = (b1 <= -0.85) & (b5 <= -0.85)
check("5 R22 short stretch with the daily on the far side", z(upst & (bdp <= -0.3), 1) + z(dnst & (bdp >= 0.3), -1), z(upst & (bdp > -0.3), 1) + z(dnst & (bdp < 0.3), -1))
check("6 R27 hold at a daily average (vs placebo level)", *ev("r27"))
# 7  R28
k1 = (tm - 541) // 60
vr_prev = HB["vr"].reindex(pd.MultiIndex.from_arrays([dt, k1 - 1])).to_numpy()
hop = HB["o"].reindex(pd.MultiIndex.from_arrays([dt, k1])).to_numpy(); hatr = HB["atr"].reindex(pd.MultiIndex.from_arrays([dt, k1])).to_numpy()
pnow = at(px, tm)
mv = (pnow - hop) / np.maximum(hatr, 0.1)
dr_ = np.where(mv >= 0.15, 1, np.where(mv <= -0.15, -1, 0)); okv = (k1 >= 1) & np.isfinite(vr_prev) & np.isfinite(mv)
check("7 R28 move after a huge-volume hour (vs not huge)", z(okv & (vr_prev >= 1.5), dr_), z(okv & (vr_prev < 1.5), dr_))
# 8  R31
up3 = DD["up3"].reindex(dt).to_numpy(); dn3 = DD["dn3"].reindex(dt).to_numpy(); bp4 = DD["bp4"].reindex(dt).to_numpy()
lowst = np.isfinite(bp4) & (bp4 <= -0.5) & np.isfinite(up3); hist = np.isfinite(bp4) & (bp4 >= 0.5) & np.isfinite(dn3)
check("8 R31 three daily candles off the band", z(lowst & (up3 == 3), 1) + z(hist & (dn3 == 3), -1), z(lowst & (up3 < 3), 1) + z(hist & (dn3 < 3), -1))
check("9 R16 hold at yesterday's long-tail extreme", *ev("r16"))
json.dump(out, open(os.path.join(HERE, "nbc_results_v1.json"), "w"), indent=1)
print("NBC_END", flush=True)
