#!/usr/bin/env python3
"""Plan N6, no-hindsight test of the new inputs (`n6_inputs_frozen_future_train2_v1.py`). Reads NO outcome array.
For 200 random decision rows (seed 20261203; 50 a symbol): every bar after the decision minute is removed (the rest of that day and
all later days), the 12 new stage-1 inputs are rebuilt by the same library code, and they must equal the values in `ag_n6_inputs.npz`.
For 40 random decision moments the 42 other-market columns are rebuilt the same way from the 14 symbols cut at that minute.
Pass = 0 mismatches (tolerance 1e-6 against the float32 file). Exit code 0 = pass.
The eight stage-1 inputs taken unchanged from the N1 file were covered by Antigravity's test of that file (0 mismatches)."""
import json, os, sys, time
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
import n6_inputs_lib as L

T0 = time.time(); P = lambda *a: print(*a, flush=True)  # noqa: E731
Z = np.load(os.path.join(HERE, "ag_n6_inputs.npz")); dt = Z["dec_dt"].astype(np.int64); tm = Z["dec_tm"].astype(np.int64); sym = Z["dec_sym"].astype(int)
H.refuse(dt, "N6 frozen-future test"); X1 = Z["X1"]; XM = Z["XM"]; names = [str(x) for x in Z["stage1_names"]]
col = {nm: names.index(nm) for nm in L.NEW12}; rng = np.random.default_rng(20261203); res = {"stage1": {}, "other_markets": {}}
bad = 0; worst = 0.0
for s, name in enumerate(L.SYMS4):
    rth = L.load_rth(name); key = L.date_int(rth["date"]) * 1000 + rth["m"].to_numpy(np.int64)
    rows = rng.choice(np.where(sym == s)[0], 50, replace=False); nb = 0
    for r in rows:
        k = int(dt[r] * 1000 + tm[r]); cut = rth[key <= k].reset_index(drop=True)           # nothing after the decision minute exists
        F = L.stage1_new(cut)[-1]; stored = np.array([X1[r, col[nm]] for nm in L.NEW12], np.float64)
        d = np.abs(F.astype(np.float32).astype(np.float64) - stored); worst = max(worst, float(np.nanmax(d)))
        if not (np.isfinite(F).all() and (d <= 1e-6).all()): nb += 1
    bad += nb; res["stage1"][name] = {"tested": 50, "mismatches": int(nb)}
    P("[frozen future] %s: 50 rows, %d mismatches [%.0fs]" % (name, nb, time.time() - T0))
res["stage1"]["largest_difference"] = worst

spy = L.load_rth("SPY", cols=("close",)); nbars = spy.groupby("date", sort=True)["m"].size(); spy = spy[spy["date"].isin(nbars.index[nbars >= 180])].reset_index(drop=True)
allc = {s: (spy if s == "SPY" else L.load_rth(s, cols=("close",)))[["date", "m", "close"]] for s in L.XS}
keys = {s: L.date_int(allc[s]["date"]) * 1000 + allc[s]["m"].to_numpy(np.int64) for s in L.XS}
pick = rng.choice(np.where(sym == 0)[0], 40, replace=False); nbx = 0; worstx = 0.0
for r in pick:
    k = int(dt[r] * 1000 + tm[r]); cl = {s: allc[s][keys[s] <= k].reset_index(drop=True) for s in L.XS}
    kx, arr, _ = L.xmkt_columns(cl["SPY"], cl); assert int(kx[-1]) == k
    d = np.abs(arr[-1].astype(np.float64) - XM[r].astype(np.float64)); worstx = max(worstx, float(d.max()))
    if not (d <= 1e-6).all(): nbx += 1
res["other_markets"] = {"tested": 40, "mismatches": int(nbx), "largest_difference": worstx}
P("[frozen future] other markets: 40 moments, %d mismatches [%.0fs]" % (nbx, time.time() - T0))
res["pass"] = bool(bad == 0 and nbx == 0)
json.dump(res, open(os.path.join(HERE, "n6_inputs_frozen_future_results_v1.json"), "w"), indent=1)
P("N6 FROZEN FUTURE %s: stage 1 %d of 200 mismatched (largest difference %.2e); other markets %d of 40 (largest %.2e)" % ("PASS" if res["pass"] else "FAIL", bad, worst, nbx, worstx))
sys.exit(0 if res["pass"] else 1)
