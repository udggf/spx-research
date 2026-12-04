#!/usr/bin/env python3
"""Which extra runs the registered conditions still call for (prereg section 15 + audit): prints jobs 'co:B2', 'pl:b2', 'pl:b12' not yet on disk."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(HERE, "lw_out"); MODE = sys.argv[1]
T = json.load(open(os.path.join(O, f"gates_{MODE}.json")))["tests"]; J = set()
P = {"C-tree": ("B2", "B0"), "W-tree": ("B2", "B1"), "S-tree (gated)": ("B1", "B0")}; PB = {"C-tree": "pl:b12", "W-tree": "pl:b2"}
if MODE == "noise": J = {"co:B0", "co:B1", "co:B2", "pl:b2", "pl:b12"}                                  # rehearsal: force every branch once
else:
    for n, pr in P.items():
        t = T.get(n)
        if t and "missing" not in t and t["open"] and t["pass"] is None: J |= {f"co:{r}" for r in pr}; J |= {PB[n]} if n in PB else set()
have = lambda j: os.path.exists(os.path.join(O, f"oof_{MODE}_co_folds_{j[3:]}.parquet" if j[:2] == "co" else f"oof_{MODE}_pl{j[3:]}_folds_B2.parquet"))  # noqa: E731
print(" ".join(sorted(j for j in J if not have(j))))
