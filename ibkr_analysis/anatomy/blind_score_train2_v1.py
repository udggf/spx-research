#!/usr/bin/env python3
"""PREREG_2026-12-03_blind-chart-read-claude_v1.md: score Claude's committed calls (blind_v1/calls.csv: id,call,path,reason) against the sealed key."""
import json, os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, "blind_v1")
K = pd.read_csv(os.path.join(B, "sealed", "key.csv")); C = pd.read_csv(os.path.join(B, "calls.csv")); X = K.merge(C, on="id"); assert len(X) == 40
tk = (X["call"].str.upper() == "TAKE").to_numpy(); v = X["after_cost_c"].to_numpy(float); out = {"n_take": int(tk.sum()), "n_skip": int((~tk).sum())}
if tk.any(): out["take_mean_c"] = round(float(v[tk].mean()), 1)
if (~tk).any(): out["skip_mean_c"] = round(float(v[~tk].mean()), 1)
out["all_mean_c"] = round(float(v.mean()), 1)
if tk.sum() and (~tk).sum():
    d = v[tk].mean() - v[~tk].mean(); g = np.random.default_rng(20261203)
    out["D_c"] = round(float(d), 1); out["p"] = float((np.array([v[s].mean() - v[~s].mean() for s in (g.permutation(tk) for _ in range(10000))]) >= d).mean())
    out["pass"] = bool(d > 0 and out["p"] <= 0.05 and tk.sum() >= 10 and (~tk).sum() >= 10)
pth = X["path_y"] if "path_y" in X else X["path"]
out["path_accuracy_claude"] = round(float((X["path_y"].str.lower() == X["path_x"]).mean()), 3) if "path_y" in X else None
out["path_accuracy_n6_always_continue"] = round(float((X["path_x"] == "continue").mean()), 3)
out["majority_class"] = X["path_x"].value_counts().to_dict()
X.to_csv(os.path.join(B, "scored.csv"), index=False); json.dump(out, open(os.path.join(B, "score.json"), "w"), indent=1); print(json.dumps(out, indent=1))
