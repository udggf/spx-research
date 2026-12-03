#!/usr/bin/env python3
"""PREREG_2026-12-03_forward-slices-and-jump-continuation_v1.md, S1 / S2: read-only summary of two slices of the N6 forward ledger."""
import json, os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(HERE, "n6_fwd", "n6_forward_trades.csv"); out = {}
T = pd.read_csv(F) if os.path.exists(F) else pd.DataFrame(columns=["date", "tm", "u", "after_cost_c"])
for nm, m in (("S1 volatile (u >= 1.3)", T["u"].astype(float) >= 1.3), ("S2 entered 11:00-12:59", (T["tm"].astype(int) // 60).isin([11, 12])), ("whole forward book", pd.Series(True, index=T.index))):
    v = T.loc[m, "after_cost_c"].astype(float).to_numpy(); g = T.loc[m, "date"].to_numpy(); o = {"trades": int(len(v))}
    if len(v):
        s = pd.Series(v - v.mean()).groupby(g).sum().to_numpy(); G = len(s); se = float(np.sqrt((s ** 2).sum()) / len(v) * np.sqrt(G / max(G - 1, 1))) if G > 1 else float("nan")
        o.update(mean_c=round(float(v.mean()), 2), se_c=round(se, 2), t=round(float(v.mean() / se), 2) if se > 0 else None, read_due=len(v) >= 20)
        if len(v) >= 20 and nm[0] == "S": o["pass"] = bool(v.mean() > 0 and se > 0 and v.mean() / se >= 2)
    out[nm] = o
json.dump(out, open(os.path.join(HERE, "n6_fwd", "slices_summary.json"), "w"), indent=1); print("[N6 slices]", out)
