#!/usr/bin/env python3
"""Which retrains the registered conditions still call for (prereg sections 3, 5): prints jobs 'wf:N2', 'co:B2', ... not yet on disk."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(HERE, "lw_out"); MODE = sys.argv[1]
g = json.load(open(os.path.join(O, f"gates_{MODE}.json"))); small = g.get("c_net_small", "B0"); T = g["tests"]; J = set()
P = {"C-tree": ("B2", "B0"), "W-tree": ("B2", "B1"), "S-tree (gated)": ("B1", "B0"), "C-net": ("N2", small)}
for n, pr in P.items():
    t = T.get(n)
    if not t or "missing" in t: continue
    if MODE == "noise": J |= {f"co:{r}" for r in pr} if n in ("C-tree", "C-net") else set(); J |= {f"wf:{r}" for r in pr} if n == "C-net" else set(); continue   # rehearsal: force both branches once
    if n == "C-net" and t["cond1"] and t["cond2"] and "diff_wf" not in t: J |= {f"wf:{r}" for r in pr}; continue       # networks: walk-forward only after (1) and (2)
    if t.get("pass") is None: J |= {f"co:{r}" for r in pr}
have = lambda j: os.path.exists(os.path.join(O, f"oof_{MODE}_wf_{j[3:]}.parquet" if j[:2] == "wf" else f"oof_{MODE}_co_folds_{j[3:]}.parquet"))  # noqa: E731
print(" ".join(sorted(j for j in J if not have(j))))
