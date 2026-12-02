#!/usr/bin/env python3
"""PREREG NB-B (`nbb_notes_batch_b_train2_v1.py`): the owner reads R2b, R3 (fair base), R5, R9, R12, R13, R15, each alone.
Identification checks on SPY, both reserved years excluded by holdout_2021. Difference of means over all rows against a matched base,
day-clustered standard error. No model."""
import glob, json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H

MM = os.path.expanduser("~/mm")
D = np.load(os.path.join(HERE, "ag_a12_dataset.npz"))
dt0 = D["dec_dt"].astype(np.int64); K = H.keep(dt0)
dt = dt0[K]; tm = D["dec_tm"].astype(np.int64)[K]; gk = D["dec_gk"].astype(np.int64)[K]; X = D["Xctx"].astype(np.float32)[K]
H.refuse(dt, "NB-B decisions")
X1 = D["X1m"][gk].astype(np.float32)
fs = [f for f in sorted(glob.glob(MM + "/in/moomoo/1m/SPY/*.parquet")) if "2018-11" <= os.path.basename(f)[:7] <= "2025-11" and not ("2021-01" <= os.path.basename(f)[:7] <= "2021-12")]
raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close"]) for f in fs], ignore_index=True)
ts = pd.to_datetime(raw["time_key"].astype(str)); raw["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int64)
raw = raw[H.keep(raw["di"].to_numpy())]
H.refuse(raw["di"].to_numpy(), "NB-B price bars")
rth = raw[(raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["di", "m"]).sort_values(["di", "m"]).reset_index(drop=True)
px = rth.set_index(["di", "m"])["close"]


def at(s, mm):
    return s.reindex(pd.MultiIndex.from_arrays([dt, mm])).to_numpy()


ent = at(px, tm + 1)
R = pd.DataFrame({"dt": dt, "tm": tm})
for Hh in (30, 60):
    R["f%d" % Hh] = (at(px, tm + 1 + Hh) / ent - 1.0) * 68000.0
R["fc"] = np.where(tm + 1 < 955, (at(px, np.full(len(dt), 955)) / ent - 1.0) * 68000.0, np.nan)
OUTS = (("30m", "f30"), ("60m", "f60"), ("to_close", "fc"))

# the prior hourly candle colour, built as the prep builds its hourly bars
rth["b1h"] = (rth["m"] - 541) // 60
hb = rth.groupby(["di", "b1h"], sort=True).agg(o=("open", "first"), c=("close", "last")).reset_index()
hb["prev_col"] = np.sign(hb["c"] - hb["o"]).shift(1)
dser = pd.to_datetime(hb["di"].astype(str)); gap_days = (dser - dser.shift(1)).dt.days
hb.loc[gap_days > 5, "prev_col"] = np.nan                                       # the seam left by the reserved year
prev_col = hb.set_index(["di", "b1h"])["prev_col"].reindex(pd.MultiIndex.from_arrays([dt, (tm - 541) // 60])).to_numpy()

# whether the last 5 one-minute lows / highs went beyond the 15 bars before them
g = rth.groupby("di", sort=False)
rth["lo5"] = g["low"].transform(lambda s: s.rolling(5, min_periods=5).min()); rth["hi5"] = g["high"].transform(lambda s: s.rolling(5, min_periods=5).max())
rth["lo15p"] = g["low"].transform(lambda s: s.shift(5).rolling(15, min_periods=5).min()); rth["hi15p"] = g["high"].transform(lambda s: s.shift(5).rolling(15, min_periods=5).max())
ix = rth.set_index(["di", "m"])
lo5, lo15p, hi5, hi15p = at(ix["lo5"], tm), at(ix["lo15p"], tm), at(ix["hi5"], tm), at(ix["hi15p"], tm)

htf_dn, htf_up = X[:, 5], X[:, 6]
slp1, slp5, d_push, h1_flip, gap = X[:, 7], X[:, 8], X[:, 31], X[:, 37], X[:, 45]
body, body_med, b1, b5 = X1[:, 0], X1[:, 3], X1[:, 5], X1[:, 6]
S_ = np.where((slp1 > 0.5) & (slp5 > 0.5) & (b1 > 0), 1, np.where((slp1 < -0.5) & (slp5 < -0.5) & (b1 < 0), -1, 0))
PERIODS = (("all", np.ones(len(R), bool)), ("2019_2020", dt < 20210101), ("2022_Nov2025", dt >= 20220101))


def cdiff(ya, da, yb, db_):
    oka, okb = np.isfinite(ya), np.isfinite(yb); ya, da, yb, db_ = ya[oka], da[oka], yb[okb], db_[okb]
    if len(ya) < 50 or len(yb) < 50: return {"n": int(len(ya)), "base_n": int(len(yb))}
    y = np.concatenate([ya, yb]); x = np.concatenate([np.ones(len(ya)), np.zeros(len(yb))]); d = np.concatenate([da, db_])
    beta = ya.mean() - yb.mean(); e = y - np.where(x == 1, ya.mean(), yb.mean()); xt = x - x.mean()
    se = np.sqrt((pd.Series(xt * e).groupby(d).sum() ** 2).sum()) / (xt ** 2).sum()
    return {"n": int(len(ya)), "base_n": int(len(yb)), "days": int(len(np.unique(da))), "read_c": round(float(ya.mean()), 2), "base_c": round(float(yb.mean()), 2), "diff_c": round(float(beta), 2), "t": round(float(beta / se), 2)}


def check(name, side, base_side, expect=1, judged=True):
    """side: +1 / -1 where the read fires (0 elsewhere); base_side: the side asked of the base rows; expect: the sign he predicts."""
    side = np.asarray(side).astype(int); base_side = np.asarray(base_side).astype(int)
    o = {"share_of_moments_pct": round(100 * float((side != 0).mean()), 2), "expect": expect, "judged": judged}
    for nm, col in OUTS:
        f = R[col].to_numpy(float); r = {}
        for pn, pm in PERIODS:
            a = (side != 0) & pm; b = (base_side != 0) & (side == 0) & pm
            r[pn] = cdiff(side[a] * f[a], dt[a], base_side[b] * f[b], dt[b])
        o[nm] = r
    v = o["60m"]
    full = all("t" in v[k] for k in v)
    firm = full and abs(v["all"]["t"]) >= 2 and np.sign(v["2019_2020"]["diff_c"]) == np.sign(v["2022_Nov2025"]["diff_c"])
    o["reading"] = ("VALID READ" if np.sign(v["all"]["diff_c"]) == expect else "OPPOSITE") if firm else ("NOT SHOWN" if full else "TOO FEW")
    if not judged: o["reading"] = "info only (" + o["reading"] + ")"
    out[name] = o
    print("%-46s %5.2f%% n %s / base %s (%s days) | 60m read %s base %s diff %s (t %s) | periods %s / %s | 30m diff %s (t %s) | close diff %s (t %s) | expects %s | %s" % (
        name, o["share_of_moments_pct"], v["all"].get("n"), v["all"].get("base_n"), v["all"].get("days"), v["all"].get("read_c"), v["all"].get("base_c"), v["all"].get("diff_c"), v["all"].get("t"),
        v["2019_2020"].get("diff_c"), v["2022_Nov2025"].get("diff_c"), o["30m"]["all"].get("diff_c"), o["30m"]["all"].get("t"),
        o["to_close"]["all"].get("diff_c"), o["to_close"]["all"].get("t"), "+" if expect > 0 else "-", o["reading"]), flush=True)


def z(c, v):
    return np.where(c, v, 0)


out = {"rows": int(len(R)), "days": int(len(np.unique(dt))), "first": int(dt.min()), "last": int(dt.max())}
print("rows %d, days %d, %d to %d" % (len(R), out["days"], dt.min(), dt.max()), flush=True)
fl = h1_flip.astype(int)
okf = (fl != 0) & np.isfinite(prev_col)
out["flip_vs_prev_colour_agree_pct"] = round(100 * float(np.mean(np.where(fl == 1, prev_col == -1, prev_col == 1)[okf])), 2)
print("flip flag agrees with the rebuilt prior-hour colour: %s%%" % out["flip_vs_prev_colour_agree_pct"], flush=True)
# 1-2  R3 with the fair base
check("1 R3 hourly candle turns up (fair base)", z(fl == 1, 1), z((prev_col == -1) & (fl != 1), 1))
check("2 R3 hourly candle turns down (fair base)", z(fl == -1, -1), z((prev_col == 1) & (fl != -1), -1))
# 3-4  R2b
check("3 R2b opened lower, pushed higher", z((gap <= -0.2) & (d_push >= 0.25), 1), z((gap <= -0.2) & (d_push < 0.25), 1))
check("4 R2b opened higher, now lower", z((gap >= 0.2) & (d_push <= -0.25), -1), z((gap >= 0.2) & (d_push > -0.25), -1))
# 5-6  R5
sd2 = np.where((htf_up >= 2) & (htf_dn < 2), 1, np.where((htf_dn >= 2) & (htf_up < 2), -1, 0)); fade2 = -sd2
r5 = (fade2 != 0) & (S_ == fade2)
check("5 R5a stretch + turn (vs stretch, no turn)", z(r5, fade2), z((fade2 != 0) & ~r5, fade2))
check("6 R5b stretch + turn (vs turn, no stretch)", z(r5, fade2), z((S_ != 0) & (np.where(S_ == 1, htf_dn, htf_up) == 0), S_))
# 7  R9
cdir = np.where((b5 <= -0.5) & (body > 0), 1, np.where((b5 >= 0.5) & (body < 0), -1, 0))
check("7 R9 solid candle (vs star)", z((cdir != 0) & (np.abs(body) >= 0.6) & (body_med >= 1.0), cdir), z((cdir != 0) & (np.abs(body) <= 0.3), cdir))
# 8  R12
dr = np.where(slp5 > 0.5, 1, np.where(slp5 < -0.5, -1, 0)); st = (dr != 0) & (b1 * dr >= 0.85) & (b5 * dr >= 0.85)
check("8 R12 entering into a stretch (vs not)", z(st, dr), z((dr != 0) & (b1 * dr < 0.85) & (b5 * dr < 0.85), dr), expect=-1)
check("8i R12 stretch (vs pulled back to 1m mid)", z(st, dr), z((dr != 0) & (b1 * dr <= 0), dr), expect=-1, judged=False)
# 9  R13
for nm, need, jd in (("9 R13 everything stretched (3 of 4 + short)", 3, True), ("9i R13 everything stretched (4 of 4 + short)", 4, False)):
    sd = np.where(htf_up >= need, 1, np.where(htf_dn >= need, -1, 0)); alls = (sd != 0) & (b1 * sd >= 0.85) & (b5 * sd >= 0.85)
    check(nm, z(alls, -sd), z((sd != 0) & ~alls, -sd), expect=-1, judged=jd)
# 10  R15
dn = (htf_dn >= 1) & (b5 <= -0.5); up = (htf_up >= 1) & (b5 >= 0.5)
stop_ = np.where(dn, lo5 > lo15p, np.where(up, hi5 < hi15p, False)); cont_ = np.where(dn, lo5 <= lo15p, np.where(up, hi5 >= hi15p, False))
sd15 = np.where(dn, 1, np.where(up, -1, 0))
check("10 R15 lower lows stopped (vs still breaking)", z(stop_, sd15), z(cont_, sd15))
json.dump(out, open(os.path.join(HERE, "nbb_results_v1.json"), "w"), indent=1)
print("NBB_END", flush=True)
