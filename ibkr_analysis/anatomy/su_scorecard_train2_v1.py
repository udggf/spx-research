#!/usr/bin/env python3
"""Amendment 1, item 3: on 2018-2020 trigger events only (real levels), SPY plan result in units of risk (20-minute plan, re-entry included), by number of agreeing readings; picks k."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from su_readings import add_readings
E = pd.read_parquet(os.path.join(HERE, "su_out", "su_events.parquet")); E = E[E["fake"] == 0]
E = add_readings(E); E = E[E["di"] < 20210101].copy(); E["Rtot"] = E["R_20"] + E["re_R_20"].fillna(0)
def stat(x):
    d = x.groupby(x.index.map(lambda i: E.loc[i, "di"])).mean(); return dict(n=int(len(x)), days=int(len(d)), mean_R=round(float(x.mean()), 3), t=round(float(d.mean() / (d.std(ddof=1) / np.sqrt(len(d)))), 2) if len(d) > 2 else None)
out = {"all": stat(E["Rtot"]), "by_k_at_least": {k: stat(E.loc[E["k"] >= k, "Rtot"]) for k in (1, 2, 3)}, "each_reading": {c: stat(E.loc[E[c] == 1, "Rtot"]) for c in ("R1", "R2", "R3")}}
pick = 1
for k in (1, 2, 3):
    s = out["by_k_at_least"][k]
    if s["n"] >= 100 and s["mean_R"] >= 0.10: pick = k; break
out["k_chosen"] = pick; out["rule"] = "smallest k with mean >= +0.10 R on >= 100 events, else 1"
json.dump(out, open(os.path.join(HERE, "su_out", "su_scorecard.json"), "w"), indent=1); print(json.dumps(out, indent=1)); print("SU_SC_END")
