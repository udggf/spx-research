#!/usr/bin/env python3
"""After v3's one real run (FAIL): open the tree. Shown only - nothing here is a test. Rebuilds the same inputs and the same monthly predictions as the real run."""
import os, sys, json
import numpy as np, pandas as pd, lightgbm as lgb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, "v3_test_train2_v1.py")).read()
src = src.split("live = np.isfinite(pred)")[0].replace('if MODE not in ("noise", "planted", "real"): raise SystemExit("mode")', '').replace('MODE = sys.argv[1] if len(sys.argv) > 1 else ""', 'MODE = "open"')
src = src.replace('if MODE != "real":', 'if False:')
exec(src)
o = {}
pv = pd.Series(pred).groupby(E["ym"]).agg(["min", "median", "max", lambda x: int((x > 0).sum())]); pv.columns = ["min", "median", "max", "n_above_0"]; o["pred_by_month"] = {str(k): [round(float(a), 3) for a in v] for k, v in pv.iterrows()}
gain = np.zeros(X.shape[1])
for sd in range(5): mdl = lgb.train(dict(P, min_data_in_leaf=max(20, int(0.05 * len(XA))), seed=SEED + sd, bagging_seed=SEED + sd, feature_fraction_seed=SEED + sd), lgb.Dataset(XA, yc), num_boost_round=200); gain += mdl.feature_importance("gain")
o["share_of_gain_all_years_pct"] = {c: round(float(100 * g / gain.sum()), 1) for g, c in sorted(zip(gain, X.columns), reverse=True)}
R = (E["R_20"] + E["re_R_20"].fillna(0)).to_numpy(); yo = E["atm_ret_o_20"].to_numpy()
rows = {}
for c in X.columns:
    x = X[c].to_numpy(float); ok = np.isfinite(x)
    if ok.sum() < 200 or np.unique(x[ok]).size < 3: continue
    q = pd.qcut(pd.Series(x[ok]).rank(method="first"), 5, labels=False).to_numpy()
    top, bot = q == 4, q == 0
    rows[c] = dict(n=int(ok.sum()), SPY_R_top_fifth=round(float(R[ok][top].mean()), 3), SPY_R_bottom_fifth=round(float(R[ok][bot].mean()), 3), opt_top=round(float(yo[ok][top].mean()), 3), opt_bottom=round(float(yo[ok][bot].mean()), 3))
o["each_input_top_vs_bottom_fifth"] = rows
o["base"] = dict(n=int(len(E)), SPY_R=round(float(np.nanmean(R)), 3), opt_optimistic=round(float(np.nanmean(yo)), 3), opt_pessimistic=round(float(np.nanmean(y)), 3))
json.dump(o, open(os.path.join(OUT, "v3_open.json"), "w"), indent=1); print(json.dumps(o, indent=1)); print("V3_OPEN_END")
