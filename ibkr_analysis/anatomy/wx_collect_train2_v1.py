#!/usr/bin/env python3
"""Assembles the per-fold Modal results (wxres/) into lw_out/oof_wx_<label>_<arm>.parquet. Usage: wx_collect_train2_v1.py "noise:J noise:M ..." """
import json, os, sys
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); O, R, K = [os.path.join(H, d) for d in ("lw_out", "wxres", "wxpack")]; z = np.load(os.path.join(K, "meta.npz"), allow_pickle=True); n = len(z["di"]); man = json.load(open(os.path.join(K, "manifest.json"))); sha = dict(man["code"], data=man["common"])
for lab, arm in [j.split(":") for j in sys.argv[1].split()]:
    S = np.full(n, np.nan, np.float32); info = []
    for f in range(1, 7):
        b = os.path.join(R, f"{lab}__{arm}__{f}"); te = np.fromfile(b + ".te", np.int32); sc = np.fromfile(b + ".sc", np.float32); assert len(te) == len(sc) == int((z["fold"] == f).sum()) and (z["fold"][te] == f).all(); S[te] = sc; info.append(json.load(open(b + ".json")))
    o = pd.DataFrame(dict(sym=z["names"][z["sym"]], di=z["di"], m=z["m"], era=z["era"], fold=z["fold"], score=S, y=np.load(os.path.join(K, f"y_{lab}.npy")))); o.to_parquet(os.path.join(O, f"oof_wx_{lab}_{arm}.parquet"), index=False)
    json.dump(dict(info=info, sha=sha), open(os.path.join(O, f"oof_wx_{lab}_{arm}.json"), "w")); print(lab, arm, "scored", int(np.isfinite(S).sum()), "mixed branches", sum(i["mixed_branches"] for i in info))
