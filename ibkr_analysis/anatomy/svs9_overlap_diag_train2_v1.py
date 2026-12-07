#!/usr/bin/env python3
"""Description only (no verdict): do the hourly 3-point up trades (additions 7-8) fall on the same days as card v1's gated up trades (hold to close)?
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -W ignore svs9_overlap_diag_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
if __name__ == "__main__":
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    R8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU, WD = R8["weights_up"], R8["weights_down"]; out = {}
    for k, args in V.PERIODS.items():
        D, F, Vd = H.load(*args); D = D.copy(); D["net"] = sum(np.where(Vd[v] == 1, WU[v], np.where(Vd[v] == -1, -WD[v], 0.0)) for v in H.ALL); Hh = D[D.net >= 3 - 1e-9]
        _, tr = W.period(*args); T = tr["v1"]; T = T[T.s > 0]; t0 = dict(zip(T.d.astype(int), T.t0.astype(int))); hd, vd = set(Hh.d.astype(int)), set(t0); on = Hh.d.astype(int).isin(vd)
        after = int(sum(1 for d, t in zip(Hh.d[on].astype(int), Hh.t[on].astype(int)) if t >= t0[d]))
        C = pd.read_csv(os.path.join(HERE, "svs9_trades_%s_v1.csv" % k)); C = C[(C.net >= 3 - 1e-9) & C.ITM.notna()]; con = C.d.astype(int).isin(vd)
        v1_on = T[T.d.astype(int).isin(hd)]; v1_off = T[~T.d.astype(int).isin(hd)]
        out[k] = dict(days=int(D.d.nunique()), hourly_days=len(hd), hourly_trades=int(len(Hh)), v1_up_days=len(vd), both_days=len(hd & vd),
                      hourly_trades_on_v1_days=int(on.sum()), of_those_at_or_after_v1_entry=after,
                      hourly_shares_after_cost=dict(on_v1_days=round(float(Hh.rem[on].mean() - H.COST), 1) if on.any() else None, other_days=round(float(Hh.rem[~on].mean() - H.COST), 1)),
                      hourly_call_pct=dict(on_v1_days=dict(n=int(con.sum()), ITM=round(float(C.ITM[con].mean()), 1) if con.any() else None), other_days=dict(n=int((~con).sum()), ITM=round(float(C.ITM[~con].mean()), 1))),
                      v1_shares_after_cost=dict(on_hourly_days=dict(n=int(len(v1_on)), c=round(float(v1_on.net.mean()), 1) if len(v1_on) else None), other_days=dict(n=int(len(v1_off)), c=round(float(v1_off.net.mean()), 1) if len(v1_off) else None)))
        print(k, json.dumps(out[k]))
    json.dump(out, open(os.path.join(HERE, "svs9_overlap_diag_v1.json"), "w"), indent=1, default=float)
