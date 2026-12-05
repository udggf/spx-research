#!/usr/bin/env python3
"""Count only: touches whose first full-lot print at the level (tolerance 0.00005) comes more than 5 s after the t0 used."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(HERE, "qr_out"); F = pd.read_parquet(os.path.join(O, "feat_dev_v2.parquet"), columns=["i", "di", "m", "side", "t0"]); E = pd.read_csv(os.path.join(O, "events_dev_v2.csv"))
src = open(os.path.join(HERE, "qr_features_train2_v1.py")).read(); BAD = eval(src.split("BAD = ")[1].split(";")[0].split("\n")[0].split("#")[0]); late = none = any_late = 0
for i, di, m, s, t0 in F.itertuples(index=False):
    z = np.load(os.path.join(O, "sec", f"{di}_{m:03d}_{'u' if s > 0 else 'd'}.npz")); g = np.array([not (set(str(c)) & BAD) for c in z["cond"]], bool); tt, tp, tv = [z[x].astype(float)[g] for x in ("tt", "tp", "tv")]; lv = E["price"].iloc[i]
    w = (tt >= 20) & (tt < 80) & (s * (tp - lv) >= -5e-5); h = np.where(w & (tv >= 100))[0]; h2 = np.where(w)[0]
    any_late += (not len(h2)) or tt[h2[0]] > t0 + 5; none += not len(h); late += bool(len(h)) and tt[h[0]] > t0 + 5
print("touches", len(F), "| first full-lot print more than 5 s later", late, "| no full-lot print at all", none, "| first print of any size more than 5 s later or missing", any_late); print("LP_END")
