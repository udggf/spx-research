#!/usr/bin/env python3
"""Information after the part A result of PREREG_2026-12-07_carbon-ideas-1-and-3-share-stage_v1.md: next-day SPY return on calm days by the lag of a 2% day.
Reuses the reviewed loader of cid_train2_v1.py. Writes cid/cid_lagprofile_v1.json."""
import os, json
import numpy as np, pandas as pd
import cid_train2_v1 as M
D = M.spy_daily(); d = D.d.to_numpy(); seg = pd.Series(M.seg_of(d)); c = D.close.astype(float); g = lambda s: s.groupby(seg)   # noqa: E731
r = (c + D["div"]) / g(c).shift(1) - 1; y = (g(r).shift(-1) * 1e4).to_numpy(); dnext = g(pd.Series(d)).shift(-1)
valid = np.isfinite(g(r).shift(31).to_numpy()) & np.isfinite(y) & ~dnext.isin(M.VETO).to_numpy() & (r.abs() <= 0.0065).to_numpy()
vx = pd.read_csv(os.path.join(M.H, "mm", "oos", "VIX_History_ext.csv")); vx["d"] = pd.to_datetime(vx.DATE, format="%m/%d/%Y").dt.strftime("%Y%m%d").astype(np.int64)
vprev = g(pd.Series(d).map(dict(zip(vx.d, vx.CLOSE.astype(float))))).shift(1).to_numpy(); lowv = vprev <= 28
big = {k: (g(r).shift(k).abs() >= 0.02).to_numpy() for k in range(1, 31)}
prof = {k: dict(n=int((valid & big[k]).sum()), mean=round(float(np.mean(y[valid & big[k]])), 1), n_vix_le_28=int((valid & big[k] & lowv).sum()),
                mean_vix_le_28=round(float(np.mean(y[valid & big[k] & lowv])), 1)) for k in range(1, 31)}
m = lambda ks: float(np.mean([prof[k]["mean"] for k in ks]))                                       # noqa: E731
out = dict(profile=prof, lag10_minus_neighbours=round(prof[10]["mean"] - m((8, 9, 11, 12)), 1), lag20_minus_neighbours=round(prof[20]["mean"] - m((18, 19, 21, 22)), 1),
           calm_days_with_any_2pct_day_in_last_30=dict(n=int((valid & np.any([big[k] for k in big], axis=0)).sum()), mean=round(float(np.mean(y[valid & np.any([big[k] for k in big], axis=0)])), 1)),
           calm_days_with_none=dict(n=int((valid & ~np.any([big[k] for k in big], axis=0)).sum()), mean=round(float(np.mean(y[valid & ~np.any([big[k] for k in big], axis=0)])), 1)))
out["WINDOW_TIED"] = bool(out["lag10_minus_neighbours"] >= 15 and out["lag20_minus_neighbours"] >= 15)
json.dump(out, open(os.path.join(M.OUT, "cid_lagprofile_v1.json"), "w"), indent=1)
print(" k   n  mean | vix<=28 n mean"); [print(f"{k:2d} {v['n']:4d} {v['mean']:6.1f} | {v['n_vix_le_28']:4d} {v['mean_vix_le_28']:6.1f}") for k, v in prof.items()]
print({k: v for k, v in out.items() if k != "profile"})
