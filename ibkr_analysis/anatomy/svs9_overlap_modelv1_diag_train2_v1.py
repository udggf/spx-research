#!/usr/bin/env python3
"""Description only (no verdict): do the hourly 3-point up trades (additions 7-8) fall on Trading Model V1's days? Model V1 buys a call at 16:01 on its
signal day D and sells in the next session D+1, so two overlaps are counted: the hourly card trading on D (before the signal) and on D+1 (while the call is held).
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -W ignore svs9_overlap_modelv1_diag_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); H0 = os.path.expanduser("~")
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
iso = lambda d: "%s-%s-%s" % (str(d)[:4], str(d)[4:6], str(d)[6:8]) if "-" not in str(d) else str(d)   # noqa: E731
if __name__ == "__main__":
    P = json.load(open(os.path.join(H0, "dipq", "plan.json"))); F1 = {v["date"] for v in P.values() if v["fund"] == "SPY"}
    S1 = set(json.load(open(os.path.join(H0, "mm", "conf_v1", "setup1_call_result_v1.json")))["signal_days"]); EC = {iso(t["d"]) for t in json.load(open(os.path.join(HERE, "ecr_result_v1.json")))["trade_list"]}
    for nm, s in (("F1", F1), ("setup 1", S1), ("exhaustion close", EC)): print(nm, len(s), min(s), max(s))
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    R8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU, WD = R8["weights_up"], R8["weights_down"]; out = {}
    for k, args in V.PERIODS.items():
        D, F, Vd = H.load(*args); D = D.copy(); D["net"] = sum(np.where(Vd[v] == 1, WU[v], np.where(Vd[v] == -1, -WD[v], 0.0)) for v in H.ALL); D["ds"] = D.d.map(iso)
        days = sorted(D.ds.unique()); nxt = dict(zip(days[:-1], days[1:])); lo, hi = ("2022-05-02", "2025-11-18") if k == "build" else (days[0], days[-1])
        Hh = D[(D.net >= 3 - 1e-9) & (D.ds >= lo) & (D.ds <= hi)]; hd = set(Hh.ds); o = dict(window=[lo, hi], sessions=sum(lo <= d <= hi for d in days), hourly_days=len(hd), hourly_trades=int(len(Hh)), parts={})
        for nm, s in (("F1", F1), ("setup 1", S1), ("exhaustion close", EC), ("Model V1 (any part)", F1 | S1 | EC)):
            sig = {d for d in s if lo <= d <= hi and d in nxt}; held = {nxt[d] for d in sig}; on_sig = Hh.ds.isin(sig); on_held = Hh.ds.isin(held)
            o["parts"][nm] = dict(signal_days=len(sig), hourly_also_on_signal_day=len(sig & hd), hourly_on_the_next_session=len(held & hd), hourly_trades_next_session=int(on_held.sum()),
                                  hourly_shares_after_cost_next_session=round(float(Hh.rem[on_held].mean() - H.COST), 1) if on_held.any() else None, hourly_shares_after_cost_signal_day=round(float(Hh.rem[on_sig].mean() - H.COST), 1) if on_sig.any() else None)
        allv = {d for d in (F1 | S1 | EC) if lo <= d <= hi and d in nxt}; touch = allv | {nxt[d] for d in allv}; off = ~Hh.ds.isin(touch)
        o["hourly_trades_on_days_model_v1_is_not_involved"] = dict(n=int(off.sum()), share_pct=round(float(off.mean() * 100)), shares_after_cost=round(float(Hh.rem[off].mean() - H.COST), 1))
        C = pd.read_csv(os.path.join(HERE, "svs9_trades_%s_v1.csv" % k)); C = C[(C.net >= 3 - 1e-9) & C.ITM.notna() & (C.ds >= lo) & (C.ds <= hi)]; con = C.ds.isin(touch)
        o["hourly_call_pct"] = dict(on_model_v1_days=dict(n=int(con.sum()), ITM=round(float(C.ITM[con].mean()), 1) if con.any() else None), other_days=dict(n=int((~con).sum()), ITM=round(float(C.ITM[~con].mean()), 1) if (~con).any() else None))
        out[k] = o; print(k, json.dumps(o))
    json.dump(out, open(os.path.join(HERE, "svs9_overlap_modelv1_diag_v1.json"), "w"), indent=1, default=float)
