#!/usr/bin/env python3
"""Amendment 2: the wick x volatility control again at 0.30u (the 0.15u version was learned too weakly to mean anything). Scrambled outcomes only."""
import json, os
import numpy as np, pandas as pd
import lw_common as LC
H = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(H, "wxpack"); meta = json.load(open(os.path.join(K, "meta.json"))); CS = meta["CS"]; z = np.load(os.path.join(K, "meta.npz"), allow_pickle=True)
X = np.load(os.path.join(K, "X.npy"), mmap_mode="r"); uw, lw, v = [np.asarray(X[:, CS.index(c)]) for c in ("b2_m5_0_uw", "b2_m5_0_lw", "b0_v")]; Yn = np.load(os.path.join(K, "y_noise.npy"))
up, dn = (uw >= 0.45) & (uw > lw), (lw >= 0.45) & (lw > uw); dr = np.where(up, 1, np.where(dn, -1, 0)); pk = pd.MultiIndex.from_arrays([z["names"][z["sym"]], z["di"], z["m"]]).isin(pd.MultiIndex.from_frame(LC.push_moments("SPY").assign(sym="SPY")[["sym", "di", "m"]]))
t = float(np.nanmedian(v[pk & (dr != 0)])); y = (Yn + np.where(dr != 0, np.where(v >= t, -0.30, 0.30) * dr, 0.0)).astype(np.float32); np.save(os.path.join(K, "y_planted_v3.npy"), y); print("planted_v3 saved, threshold", round(t, 4))
