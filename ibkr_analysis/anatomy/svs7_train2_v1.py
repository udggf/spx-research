#!/usr/bin/env python3
"""PREREG_2026-12-07_stronger-votes-screen_v1.md, addition 6: the weighted card at a bar of 2.5 points (svs6 code, one rung).
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -W ignore svs7_train2_v1.py"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs6_train2_v1 as L
RES = os.path.join(HERE, "svs7_result_v1.json"); L.LADDER = (2.5,)
if __name__ == "__main__":
    assert not os.path.exists(RES), "the 2.5 rung has been run"
    Fb = L.V.load(*L.V.PERIODS["build"])[1]
    for nm, (j, how, sg) in L.W.NEW.items():
        if how != "pos": q = np.quantile(Fb[:, j][np.isfinite(Fb[:, j])], [1 / 3, 2 / 3]); L.W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    R = {k: L.period(k, *v) for k, v in L.V.PERIODS.items()}; al = np.concatenate([np.asarray(R[k][2.5].pop("_exc"), float) for k in R])
    out = dict(periods={k: {str(a): b for a, b in v.items()} for k, v in R.items()}, pooled=dict(n=int(len(al)), exc=round(float(al.mean()), 1), score=round(float(al.mean() / (al.std(ddof=1) / np.sqrt(len(al)))), 2)))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    for k in R: r = R[k][2.5]; print("%s | no gates: n %s exc %s right %s%% | gated: n %s exc %s after cost %s right %s%% | call: n %s mean %s%% win %s%%" % (k, r["m1"]["n"], r["m1"]["exc"], r["m1"]["right"], r["m2"]["n"], r["m2"]["exc"], r["m2"]["after_cost"], r["m2"]["right"], r["call"].get("n"), r["call"].get("mean"), r["call"].get("win")))
    print("pooled gated:", out["pooled"])
