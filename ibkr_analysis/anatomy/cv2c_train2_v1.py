#!/usr/bin/env python3
"""PREREG_2026-12-08_dip-against-rising-hour_v1.md Part B: busy x R2b DOWN and busy x R20 UP on 2 Jan 2024 - 19 Nov 2025 only. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs8_train2_v1 as H
import cv2_train2_v1 as P2
RES = os.path.join(HERE, "cv2c_result_v1.json")
if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    P2.SPAN["build"] = (20240102, 20251119); A = P2.build("build"); assert A.d.min() >= 20240102 and A.d.max() <= 20251119; d = A.d.to_numpy(); out = dict(rows=int(len(A)), days=int(A.d.nunique()), busy_rows=int(A.busy.sum()), cells=[])
    for nm, r, sg in (("B1 busy x R2b long upper tail -> DOWN", "R2b", -1), ("B2 busy x R20 big gap up holds -> UP", "R20", 1)):
        m = ((A[r] == sg) & (A.busy == 1)).to_numpy(); y = A.exc.to_numpy() * sg; n = int(m.sum()); sc = H.score(y[m], d[m]) if n >= 20 else 0.0; mean = float(y[m].mean()) if n else None; yr = d[m] // 10000
        word = "TOO FEW" if n < 20 else "PASS" if (mean > 0 and sc >= 1.5) else "LEAN" if (mean > 0 and sc >= 1.0) else "FAIL"
        o = dict(cell=nm, n=n, days=int(len(np.unique(d[m]))), mean=round(mean, 1) if n else None, raw_move_c=round(float((A.rem.to_numpy()[m] * sg).mean()), 1) if n else None, right_pct=round(float((A.rem.to_numpy()[m] * sg > 0).mean() * 100)) if n else None,
                 score=round(sc, 2), word=word, year={int(a): [int((yr == a).sum()), round(float(y[m][yr == a].mean()), 1)] for a in np.unique(yr)})
        out["cells"].append(o); print(json.dumps(o))
    json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
