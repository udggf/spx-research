#!/usr/bin/env python3
"""Frozen cutoffs for 'busy hour': per slot, the 1/3 and 2/3 quantile of last-60-minute movement (rv60) on the SCREENING years only
(2 Jan 2019 - 22 Dec 2020, 10 Jan 2022 - 29 Dec 2023), exactly as hct_train2_v1.py split them. Reads no held-out year. Written once."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs8_train2_v1 as H
import hri_train2_v1 as R
RES = os.path.join(HERE, "hbz_cuts_v1.json")
if __name__ == "__main__":
    assert not os.path.exists(RES), "cut already"
    VIX, V3 = R.daily("VIX"), R.daily("VIX3M"); D = pd.concat([R.period(p, VIX, V3) for p in R.PER], ignore_index=True); v = D.rv60.to_numpy(); out = {}
    for s in H.SLOTS:
        k = (D.t == s).to_numpy() & np.isfinite(v); q = np.quantile(v[k], [1 / 3, 2 / 3]); out[str(s)] = [float(q[0]), float(q[1])]
    print(json.dumps(out)); json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
