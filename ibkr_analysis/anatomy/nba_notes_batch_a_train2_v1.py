#!/usr/bin/env python3
"""PREREG NB-A (`nba_notes_batch_a_train2_v1.py`): the owner's reads R2, R3, R4, R19, R20, each alone, as identification checks.
States from columns already in `ag_a12_dataset.npz`. Difference of means over all rows, day-clustered standard error. No model."""
import glob, json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_a15_score_train2_v1 as B

MM = os.path.expanduser("~/mm")
D = np.load(os.path.join(HERE, "ag_a12_dataset.npz"))
dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); gk = D["dec_gk"].astype(np.int64); X = D["Xctx"].astype(np.float32)
assert dt.max() <= 20260430
fs = [f for f in sorted(glob.glob(MM + "/in/moomoo/1m/SPY/*.parquet")) if "2018-11" <= os.path.basename(f)[:7] <= "2026-04"]
raw = pd.concat([pd.read_parquet(f, columns=["time_key", "close"]) for f in fs], ignore_index=True)
ts = pd.to_datetime(raw["time_key"].astype(str)); raw["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int64)
px = raw[(raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["di", "m"]).set_index(["di", "m"])["close"]
ent = px.reindex(pd.MultiIndex.from_arrays([dt, tm + 1])).to_numpy()
R = pd.DataFrame({"dt": dt, "tm": tm, "date": [B.dt_str(x) for x in dt]})
for H in (30, 60):
    R["f%d" % H] = (px.reindex(pd.MultiIndex.from_arrays([dt, tm + 1 + H])).to_numpy() / ent - 1.0) * 68000.0
R["fc"] = np.where(tm + 1 < 955, (px.reindex(pd.MultiIndex.from_arrays([dt, np.full(len(dt), 955)])).to_numpy() / ent - 1.0) * 68000.0, np.nan)
slp1, slp5, slp15, slp30 = X[:, 7], X[:, 8], X[:, 9], X[:, 10]
b1 = D["X1m"][gk][:, 5].astype(np.float32)
S_ = np.where((slp1 > 0.5) & (slp5 > 0.5) & (b1 > 0), 1, np.where((slp1 < -0.5) & (slp5 < -0.5) & (b1 < 0), -1, 0))   # the TF1 short-timeframe state
d_lt, d_ut, h4_lt, h4_ut, h1_flip, n0_1h, bw5, gap = X[:, 32], X[:, 33], X[:, 35], X[:, 36], X[:, 37], X[:, 38], X[:, 42], X[:, 45]
OUTS = (("30m", "f30"), ("60m", "f60"), ("to_close", "fc"))


def cdiff(ya, da, yb, db_):
    oka, okb = np.isfinite(ya), np.isfinite(yb); ya, da, yb, db_ = ya[oka], da[oka], yb[okb], db_[okb]
    if len(ya) < 50 or len(yb) < 50: return {"n": int(len(ya)), "base_n": int(len(yb))}
    y = np.concatenate([ya, yb]); x = np.concatenate([np.ones(len(ya)), np.zeros(len(yb))]); d = np.concatenate([da, db_])
    beta = ya.mean() - yb.mean(); e = y - np.where(x == 1, ya.mean(), yb.mean()); xt = x - x.mean()
    se = np.sqrt((pd.Series(xt * e).groupby(d).sum() ** 2).sum()) / (xt ** 2).sum()
    return {"n": int(len(ya)), "base_n": int(len(yb)), "read_c": round(float(ya.mean()), 2), "base_c": round(float(yb.mean()), 2), "diff_c": round(float(beta), 2), "t": round(float(beta / se), 2)}


def check(name, side, base_side, sel=None):
    """side: +1 / -1 where the read fires (0 elsewhere); base_side: the side asked of the base rows (0 = not a base row)."""
    sel = np.ones(len(R), bool) if sel is None else sel
    o = {"share_of_moments_pct": round(100 * float(((side != 0) & sel).mean()), 2)}
    for nm, col in OUTS:
        f = R[col].to_numpy(float); dd = R["date"].to_numpy(); r = {}
        for pn, pm in (("all", np.ones(len(R), bool)), ("2019_2021", dt < 20220101), ("2022_Apr2026", dt >= 20220101)):
            a = (side != 0) & sel & pm; b = (base_side != 0) & (side == 0) & sel & pm
            r[pn] = cdiff(side[a] * f[a], dd[a], base_side[b] * f[b], dd[b])
        o[nm] = r
    v = o["60m"]
    ok = all("t" in v[k] for k in v) and abs(v["all"]["t"]) >= 2 and np.sign(v["2019_2021"]["diff_c"]) == np.sign(v["2022_Apr2026"]["diff_c"])
    o["reading"] = ("VALID READ (%s)" % ("as he reads it" if v["all"]["diff_c"] > 0 else "but the OPPOSITE way")) if ok else "NOT SHOWN"
    out[name] = o
    print("%-46s %5.2f%% of moments | 60m: read %s, base %s, diff %s (t %s) | halves %s / %s | to close diff %s (t %s) | %s" % (
        name, o["share_of_moments_pct"], v["all"].get("read_c"), v["all"].get("base_c"), v["all"].get("diff_c"), v["all"].get("t"), v["2019_2021"].get("diff_c"), v["2022_Apr2026"].get("diff_c"),
        o["to_close"]["all"].get("diff_c"), o["to_close"]["all"].get("t"), o["reading"]), flush=True)


out = {"rows": int(len(R))}
ones = np.ones(len(R), int)
# R2: forming candle shape. Base = moments with neither tail that long, asked the same (bullish) side, so the difference is the shape's own effect.
for nm, lt, ut in (("R2 daily candle shape", d_lt, d_ut), ("R2 4-hour candle shape", h4_lt, h4_ut)):
    side = np.where(lt >= 0.5, 1, np.where(ut >= 0.5, -1, 0))
    check(nm + ": long lower tail (bullish)", np.where(side == 1, 1, 0), np.where(side == 0, 1, 0))
    check(nm + ": long upper tail (bearish)", np.where(side == -1, -1, 0), np.where(side == 0, -1, 0))
# R3: hourly colour change
fl = h1_flip.astype(int)
check("R3 hourly candle turns up", np.where(fl == 1, 1, 0), np.where(fl == 0, 1, 0)); check("R3 hourly candle turns down", np.where(fl == -1, -1, 0), np.where(fl == 0, -1, 0))
# R4: what NEW0 adds to a short-timeframe turn
check("R4 hourly NEW0 oversold + 1m/5m turn up", np.where((n0_1h <= -1.0) & (S_ == 1), 1, 0), np.where((n0_1h > -1.0) & (S_ == 1), 1, 0))
check("R4 hourly NEW0 overbought + 1m/5m turn down", np.where((n0_1h >= 1.0) & (S_ == -1), -1, 0), np.where((n0_1h < 1.0) & (S_ == -1), -1, 0))
# R19: a short-timeframe turn inside a range against outside one (his read is right if the difference is NEGATIVE)
rng_ = (np.abs(slp15) < 0.5) & (np.abs(slp30) < 0.5) & (bw5 < 1.0)
check("R19 1m/5m turn inside a range (vs outside)", np.where(rng_, S_, 0), np.where(~rng_, S_, 0))
# R20: following a big gap in the first 75 minutes (his caution is right if this is zero or negative)
early = tm <= 660; g_side = np.sign(gap).astype(int)
check("R20 follow a gap of 0.5%+ (09:45-11:00)", np.where(np.abs(gap) >= 0.5, g_side, 0), np.where(np.abs(gap) < 0.5, g_side, 0), sel=early)
json.dump(out, open(os.path.join(HERE, "nba_results_v1.json"), "w"), indent=1)
