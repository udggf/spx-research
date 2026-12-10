#!/usr/bin/env python3
"""Description only, seen days (SPX May 2022 - Nov 2025, SPY 2019-2020), nothing fitted: does anything known AT THE SIGNAL say how far the day goes
after it? Frozen UP trades from sfi_trades_v1.csv (in-the-money call result filed there). Measures, fixed before the run:
  vix        prior day's VIX close (bands under 15 / 15-20 / 20 and over)
  so_far     move from the open to the signal, % of price
  range_rel  the day's range so far / the average full-day range of the 20 days before
  gap        overnight gap, % (open against the prior close), absolute size
  vol_rel    volume so far / the average volume to the same minute over the 20 days before
  prev_rel   the prior day's range / the average of the 20 days before it
  time       signal time (09:45-10:00, 10:05-10:30, later)
Each measure is cut into thirds inside each period (vix and time by their bands). A measure is worth carrying to untouched days only if the SAME order
shows in both periods. train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfm_magnitude_diag_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sft_train2_v1 as S
G = S.G
T = pd.read_csv(os.path.join(HERE, "sfi_trades_v1.csv")); T["d"] = T.date.str.replace("-", "").astype(int)
vx = pd.read_csv(os.path.expanduser("~/mm/oos/VIX_yahoo_daily.csv")); vx["date"] = vx.date.astype(str).str[:10]; vx = vx[vx.date <= "2025-11-19"].dropna(subset=["close"]).sort_values("date"); vd, vc = vx.date.to_numpy(), vx.close.to_numpy(float)
rows = []
for per, (m0, m1, blo, hi) in dict(SPX=("2022-01", "2025-11", 20220103, 20251119), SPY=("2018-11", "2020-12", 20181101, 20201222)).items():
    B = G["load_bars"](m0, m1, blo, hi); days = np.sort(B.di.unique()); byd = {int(d): g for d, g in B.groupby("di", sort=True)}; pos = {int(d): i for i, d in enumerate(days)}
    dr = B.groupby("di", sort=True).agg(h=("high", "max"), l=("low", "min"), c=("close", "last")); rng = ((dr.h - dr.l) / dr.c * 100).to_numpy(); cl = dr.c.to_numpy()
    for t in T[T.period == per].itertuples():
        g = byd[t.d]; i = pos[t.d]; m = g.m.to_numpy(); o, h, l, c, v = (g[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
        if i < 21: continue
        p = int(np.searchsorted(m, t.t0)); pe = int(np.searchsorted(m, t.t0 + 1)); pc = int(np.searchsorted(m, 955)); assert m[p] == t.t0 and m[pe] == t.t0 + 1 and m[pc] == 955
        prior = [byd[int(days[j])] for j in range(i - 20, i)]; vprior = np.mean([x.volume.to_numpy(float)[x.m.to_numpy() <= t.t0].sum() for x in prior])
        rows.append(dict(period=per, d=t.d, call=t.ITM, shares=t.spy_c, rem=(c[pc] / c[pe] - 1) * 100, vix=float(vc[np.searchsorted(vd, t.date) - 1]), so_far=(c[p] / o[0] - 1) * 100,
                         range_rel=(h[:p + 1].max() - l[:p + 1].min()) / c[p] * 100 / rng[i - 20:i].mean(), gap=abs(o[0] / cl[i - 1] - 1) * 100, vol_rel=v[:p + 1].sum() / vprior,
                         prev_rel=rng[i - 1] / rng[i - 21:i - 1].mean(), time="1 09:45-10:00" if t.t0 <= 600 else ("2 10:05-10:30" if t.t0 <= 630 else "3 later")))
D = pd.DataFrame(rows); D["vixband"] = np.where(D.vix < 15, "1 under 15", np.where(D.vix < 20, "2 15-20", "3 20 and over")); out = {}
def cell(x): return dict(n=int(len(x)), call=round(float(x.call.mean()), 1), shares_c=round(float(x.shares.mean()), 0), big_day_pct=round(float((x.rem >= 0.5).mean() * 100), 0), went_against_pct=round(float((x.rem <= -0.5).mean() * 100), 0), abs_move_median=round(float(x.rem.abs().median()), 2))
for per, g in D.groupby("period"):
    o = dict(all=cell(g)); 
    for k in ("so_far", "range_rel", "gap", "vol_rel", "prev_rel"):
        q = pd.qcut(g[k], 3, labels=["low", "mid", "high"]); o[k] = {lab: dict(cell(g[q == lab]), measure_median=round(float(g[k][q == lab].median()), 2)) for lab in ("low", "mid", "high")}
        o[k]["rank_corr_with_move"] = round(float(stats.spearmanr(g[k], g.rem)[0]), 2); o[k]["rank_corr_with_size"] = round(float(stats.spearmanr(g[k], g.rem.abs())[0]), 2)
    o["vix"] = {k: cell(x) for k, x in g.groupby("vixband")}; o["vix"]["rank_corr_with_move"] = round(float(stats.spearmanr(g.vix, g.rem)[0]), 2); o["vix"]["rank_corr_with_size"] = round(float(stats.spearmanr(g.vix, g.rem.abs())[0]), 2)
    o["time"] = {k: cell(x) for k, x in g.groupby("time")}; out[per] = o
json.dump(out, open(os.path.join(HERE, "sfm_magnitude_diag_result_v1.json"), "w"), indent=1)
for per in ("SPX", "SPY"):
    print("==", per, out[per]["all"])
    for k in ("vix", "time", "so_far", "range_rel", "gap", "vol_rel", "prev_rel"):
        print(" ", k, {a: b for a, b in out[per][k].items() if a.startswith("rank")})
        for lab, c in out[per][k].items():
            if not lab.startswith("rank"): print("     ", str(lab).ljust(14), c)
