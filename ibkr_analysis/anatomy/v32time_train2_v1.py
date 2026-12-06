#!/usr/bin/env python3
"""PREREG_2026-12-06_v32-by-time-of-day_v1.md: v3.2's learned model (order flow, v2) split by time of day. Build 2019-2020 out-of-fold, check 2022-2025 frozen.
Reproduces the judged check totals first. Writes fr_out/v32time_result_v1.json."""
import os, json
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import GroupKFold
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fr_out")
A = pd.read_parquet(os.path.join(OUT, "learn_rows_v2_2019_2020.parquet")); B = pd.read_parquet(os.path.join(OUT, "learn_rows_v2_2022_2025.parquet"))
FEATS = [c for c in A.columns if c not in ("di", "m", "call", "put", "y", "grid", "cheat3")]; assert FEATS == [c for c in B.columns if c not in ("di", "m", "call", "put", "y", "grid", "cheat3")]
P = dict(max_depth=3, learning_rate=0.05, max_iter=200, min_samples_leaf=200, random_state=0)
oof = np.zeros(len(A)); y = A["y"].to_numpy()
for tr, te in GroupKFold(5).split(A, y, A["di"]): oof[te] = HistGradientBoostingRegressor(**P).fit(A.iloc[tr][FEATS], y[tr]).predict(A.iloc[te][FEATS])
A["pred"] = oof; mdl = HistGradientBoostingRegressor(**P).fit(A[FEATS], A["y"]); B["pred"] = mdl.predict(B[FEATS])


def prep(X):
    X = X[X["grid"] == 1].copy(); X = X[X["pred"] != 0]; s = np.sign(X["pred"])
    X["sk"] = np.where(s > 0, X["call"] - X["put"], X["put"] - X["call"]) / 2; X["r"] = np.where(s > 0, X["call"], X["put"])
    X["top"] = X["pred"].abs() >= X["pred"].abs().quantile(0.8)
    X["seg"] = np.where(X["m"] <= 600, "S1_0930_1000", np.where(X["m"] <= 690, "S2_1000_1130", np.where(X["m"] <= 810, "S3_1130_1330", "S4_1330_1600")))
    X["first2h"] = X["m"] <= 690; return X


A, B = prep(A), prep(B)
tb = B[B["top"]]; repro = {"n": int(len(tb)), "mean_bp": float(tb["r"].mean())}
assert repro["n"] == 14362 and abs(repro["mean_bp"] - 0.06959451706914598) < 1e-6, f"does not reproduce the judged run: {repro}"


def st(t, col, seed=81):
    if len(t) < 30: return {"n": int(len(t))}
    g = t.groupby("di")[col]; sm, cn = g.sum().to_numpy(), g.count().to_numpy(); i = np.random.default_rng(seed).integers(0, len(sm), (4000, len(sm)))
    bt = sm[i].sum(1) / cn[i].sum(1)
    return {"n": int(len(t)), "days": int(t["di"].nunique()), "mean_bp": float(t[col].mean()), "lo95": float(np.percentile(bt, 2.5)), "hi95": float(np.percentile(bt, 97.5)),
            "by_year": {int(k): float(v) for k, v in t.groupby(t["di"] // 10000)[col].mean().items()}}


out = {"reproduced_check_totals": repro}
for per, X in (("build_2019_2020", A), ("check_2022_2025", B)):
    o = {}
    for sel, T in (("all_picks", X), ("top_fifth", X[X["top"]])):
        o[sel] = {"segments": {s: {"result": st(g, "r"), "side_skill": st(g, "sk")} for s, g in T.groupby("seg")},
                  "first_two_hours": {"result": st(T[T["first2h"]], "r"), "side_skill": st(T[T["first2h"]], "sk")},
                  "rest_of_day": {"result": st(T[~T["first2h"]], "r"), "side_skill": st(T[~T["first2h"]], "sk")}}
    out[per] = o
b, c = out["build_2019_2020"]["top_fifth"], out["check_2022_2025"]["top_fifth"]
out["PASS"] = bool(b["first_two_hours"]["result"]["mean_bp"] > b["rest_of_day"]["result"]["mean_bp"] and c["first_two_hours"]["result"]["mean_bp"] > 0
                   and c["first_two_hours"]["result"]["lo95"] > 0 and c["first_two_hours"]["result"]["mean_bp"] > c["rest_of_day"]["result"]["mean_bp"])
json.dump(out, open(os.path.join(OUT, "v32time_result_v1.json"), "w"), indent=1, default=float); print(json.dumps({"repro": repro, "PASS": out["PASS"]}))
