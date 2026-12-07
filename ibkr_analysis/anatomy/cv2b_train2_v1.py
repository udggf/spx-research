#!/usr/bin/env python3
"""PREREG_2026-12-08_candidate-votes-pool2-step2_v1.md: R20 UP, R2b DOWN, R11 UP on 2017-18, states built by cv2_train2_v1.build unchanged. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import cv2_train2_v1 as P2
RES = os.path.join(HERE, "cv2b_result_v1.json"); CAND = (("R20", 1), ("R2b", -1), ("R11", 1))
if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    A = P2.build("early").merge(P2.netof("early"), on=["d", "t"], how="left"); d = A.d.to_numpy(); out = dict(rows=int(len(A)), days=int(A.d.nunique()), cands=[])
    for r, sg in CAND:
        m = (A[r] == sg).to_numpy(); y = A.exc.to_numpy() * sg; n = int(m.sum()); sc = H.score(y[m], d[m]) if n >= 20 else 0.0; mean = float(y[m].mean()) if n else None
        word = "TOO RARE" if n < 30 else "PASS" if (mean > 0 and sc >= 2.0) else "LEAN" if (mean > 0 and sc >= 1.5) else "FAIL"; sil = m & ((A.net < 1) if sg == 1 else (A.net > -1)).to_numpy(); bz = m & (A.busy == 1).to_numpy(); yr = d[m] // 10000
        o = dict(read=r, side="UP" if sg == 1 else "DOWN", n=n, mean=round(mean, 1) if n else None, score=round(sc, 2), word=word, card_silent=dict(n=int(sil.sum()), mean=round(float(y[sil].mean()), 1) if sil.any() else None),
                 busy=dict(n=int(bz.sum()), mean=round(float(y[bz].mean()), 1) if bz.any() else None), year={int(a): [int((yr == a).sum()), round(float(y[m][yr == a].mean()), 1)] for a in np.unique(yr)})
        out["cands"].append(o); print(json.dumps(o))
    json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
