#!/usr/bin/env python3
"""PREREG_2026-12-08_hourly-card-by-hour-type_v1.md: the frozen card's 3-point trades by third of the last hour's movement. Description. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs8_train2_v1 as H
import hri_train2_v1 as R
RES = os.path.join(HERE, "hct_result_v1.json")
if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    VIX, V3 = R.daily("VIX"), R.daily("VIX3M"); D = pd.concat([R.period(p, VIX, V3) for p in R.PER], ignore_index=True); v = D.rv60.to_numpy(); D["third"] = "MID"
    for s in H.SLOTS:
        k = (D.t == s).to_numpy() & np.isfinite(v); q = np.quantile(v[k], [1 / 3, 2 / 3]); D.loc[k & (v < q[0]), "third"] = "QUIET"; D.loc[k & (v > q[1]), "third"] = "BUSY"
    D.loc[~np.isfinite(v), "third"] = "none"; out = {}
    for p in R.PER:
        T = pd.read_csv(os.path.join(HERE, "hen_trades_%s_v1.csv" % p), usecols=["d", "t", "rem", "ITM", "q"]); T = T[T.d <= 20231229].merge(D[["d", "t", "third"]], on=["d", "t"], how="left"); T["third"] = T.third.fillna("none"); out[p] = {}
        for th in ("QUIET", "MID", "BUSY", "none"):
            x = T[T.third == th]; c = x[np.isfinite(x.ITM)]
            out[p][th] = dict(trades=int(len(x)), shares_after_cost=round(float((x.rem - H.COST).mean()), 1) if len(x) else None, right_pct=round(float((x.rem > 0).mean() * 100)) if len(x) else None, call_n=int(len(c)), call_pct=round(float(c.ITM.mean()), 2) if len(c) else None, call_win_pct=round(float((c.ITM > 0).mean() * 100)) if len(c) else None)
        print(p, json.dumps(out[p]))
    json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
