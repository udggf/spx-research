#!/usr/bin/env python3
"""Addition 1 of PREREG_2026-12-08_busy-hour-signals-out-of-the-money_v1.md: instrument or period, from bho_trades_v1.csv only."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs8_train2_v1 as H
RES = os.path.join(HERE, "bho2_result_v1.json"); assert not os.path.exists(RES); S = ("ITM", "ATM", "OTM1", "OTM2", "OTM3")
M = pd.read_csv(os.path.join(HERE, "bho_trades_v1.csv")); M["y"] = M.d.astype(int) // 10000; out = dict(by_year={}, pairs={})
for (cp, inst, y), g in M.groupby(["cp", "inst", "y"]):
    out["by_year"]["%s %s %d" % (cp, inst, y)] = dict(n=int(len(g)), **{s: round(float(g[s].mean()), 1) for s in S}); print(cp, inst, y, out["by_year"]["%s %s %d" % (cp, inst, y)])
for cp in ("C", "P"):
    a = M[(M.cp == cp) & (M.inst == "SPY")].set_index(["d", "t"]); b = M[(M.cp == cp) & (M.inst == "SPX")].set_index(["d", "t"]); j = a.join(b, lsuffix="_spy", rsuffix="_spx", how="inner").reset_index(); o = dict(pairs=int(len(j)), years=sorted(set(int(v) // 10000 for v in j.d)))
    for s in S:
        if len(j) < 20: break
        x = (j[s + "_spx"] - j[s + "_spy"]).to_numpy(float); ok = np.isfinite(x); o[s] = dict(n=int(ok.sum()), spy=round(float(j[s + "_spy"][ok].mean()), 1), spx=round(float(j[s + "_spx"][ok].mean()), 1), diff=round(float(x[ok].mean()), 1), score=round(H.score(x[ok], j.d.to_numpy()[ok]), 2))
    out["pairs"][cp] = o; print("PAIRS", cp, json.dumps(o))
json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
