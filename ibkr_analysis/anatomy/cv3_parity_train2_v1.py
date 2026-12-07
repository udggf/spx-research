#!/usr/bin/env python3
"""Coding check for card v2: cv3_reads_v1.reads() against the tested states (cv2 R20 / R2b, tt2 dip) on both screening periods; then, labelled
FITTED, how many busy 2-point buys card v2 adds / removes there. Opens no new day."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hen_train2_v1 as E
import cv2_train2_v1 as P2
import tt2_train2_v1 as T2
import hbr_train2_v1 as R
import cv3_reads_v1 as C3
SPAN = P2.SPAN; out = {}
Fb0 = V.load(*V.PERIODS["build"])[1]
for nm, (j, how, sg) in W.NEW.items():
    if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
S8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU, WD = S8["weights_up"], S8["weights_down"]
for p in ("check", "build"):
    lo, hi = SPAN[p]; b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[b.di <= hi]; X = C3.reads(b); X = X[(X.d >= lo) & (X.d <= hi)]
    A = P2.build(p)[["d", "t", "R20", "R2b", "busy", "rem"]]; T = T2.build(p); T = T[T.t != 575][["d", "t", "f5", "f60"]]; M = A.merge(T, on=["d", "t"]).merge(X, on=["d", "t"], how="left", indicator=True)
    o = dict(rows=int(len(M)), unmatched=int((M._merge != "both").sum()), gap_diff=int(((M.R20 == 1).astype(int) != M.gap_up_holds).sum()), tail_diff=int(((M.R2b == -1).astype(int) != M.long_upper_tail).sum()),
             dip_diff=int((((M.f5 == -1) & (M.f60 == 1)).astype(int) != M.dip_in_rising_hour).sum()), on=dict(gap=int(M.gap_up_holds.sum()), tail=int(M.long_upper_tail.sum()), dip=int(M.dip_in_rising_hour.sum())))
    D, F, Vd = H.load(*V.PERIODS[p]); D = D.copy(); D["net"] = sum(np.where(Vd[k] == 1, WU[k], np.where(Vd[k] == -1, -WD[k], 0.0)) for k in H.ALL); M = M.merge(D[["d", "t", "net"]], on=["d", "t"], how="left")
    M["net2"] = M.net + M.gap_up_holds + M.dip_in_rising_hour - M.long_upper_tail; bz = M.busy == 1; v1 = bz & (M.net >= 2 - 1e-9); v2 = bz & (M.net2 >= 2 - 1e-9)
    o["FITTED_busy_2pt"] = dict(v1=int(v1.sum()), v2=int(v2.sum()), added=int((v2 & ~v1).sum()), removed=int((v1 & ~v2).sum()), added_mean_c=round(float(M.rem[v2 & ~v1].mean()), 1) if (v2 & ~v1).any() else None,
                                removed_mean_c=round(float(M.rem[v1 & ~v2].mean()), 1) if (v1 & ~v2).any() else None, net_missing=int(M.net.isna().sum()))
    out[p] = o; print(p, json.dumps(o))
out["PARITY"] = bool(all(out[p]["unmatched"] == 0 and out[p]["gap_diff"] == 0 and out[p]["tail_diff"] == 0 and out[p]["dip_diff"] == 0 for p in ("check", "build"))); print("PARITY", out["PARITY"])
json.dump(out, open(os.path.join(HERE, "cv3_parity_v1.json"), "w"), indent=1)
