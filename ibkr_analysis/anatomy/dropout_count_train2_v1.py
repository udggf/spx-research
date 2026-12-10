#!/usr/bin/env python3
"""Counts only (review round 3, item 1 finding 2): hourly decisions that drop out of the past tests because the exit bar (or entry bar) is missing, per period,
and how many of them were busy hours / carried a 1-point buy or an RSI-down vote. No outcome is read or printed. Writes dropout_count_v1.json."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
N2 = "N2 RSI 1-hour turns low"
if __name__ == "__main__":
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    R8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU, WD = R8["weights_up"], R8["weights_down"]; out = {}
    for p in ("early", "check", "build"):
        D, F, Vd = H.load(*V.PERIODS[p]); D = D.copy(); HO.refuse(D.d.to_numpy(), "dropout count"); D["net"] = sum(np.where(Vd[k] == 1, WU[k], np.where(Vd[k] == -1, -WD[k], 0.0)) for k in H.ALL); D["n2"] = np.asarray(Vd[N2]).astype(int) == -1
        D["rv60"] = B.rv60_of(p, D); D["busy"] = D.rv60 > D.t.map(lambda s: B.CUT[s][1]); miss = ~np.isfinite(D.rem)
        out[p] = dict(decisions=int(len(D)), days=int(D.d.nunique()), no_outcome=int(miss.sum()), no_outcome_busy=int((miss & D.busy).sum()), no_outcome_busy_1pt_buy=int((miss & D.busy & (D.net >= 1 - 1e-9)).sum()), no_outcome_busy_rsi_down=int((miss & D.busy & D.n2).sum()),
                      busy=int(D.busy.sum()), busy_1pt_buy=int((D.busy & (D.net >= 1 - 1e-9)).sum()), busy_rsi_down=int((D.busy & D.n2).sum()), no_rv60=int((~np.isfinite(D.rv60)).sum()), by_slot_no_outcome={int(s): int((miss & (D.t == s)).sum()) for s in H.SLOTS}, days_with_a_missing=sorted(int(x) for x in D.d[miss].unique())[:30])
    print(json.dumps(out, indent=1)); json.dump(out, open(os.path.join(HERE, "dropout_count_v1.json"), "w"), indent=1)
