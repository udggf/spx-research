#!/usr/bin/env python3
"""Data for the v3.0 'open the tree' report (shown only, after the one real run)."""
import os, sys, json
import numpy as np, pandas as pd, lightgbm as lgb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, "v3_test_train2_v1.py")).read()
src = src.split("live = np.isfinite(pred)")[0].replace('if MODE not in ("noise", "planted", "real"): raise SystemExit("mode")', '').replace('MODE = sys.argv[1] if len(sys.argv) > 1 else ""', 'MODE = "open"').replace('if MODE != "real":', 'if False:')
exec(src)
R = (E["R_20"] + E["re_R_20"].fillna(0)).to_numpy(); yo = E["atm_ret_o_20"].to_numpy(); live = np.isfinite(pred)
o = {"base": dict(n=int(len(E)), n_scored=int(live.sum()), spy_R=float(np.nanmean(R)), opt_fair=float(np.nanmean(yo)), opt_cautious=float(np.nanmean(y)), win_fair=float((yo > 0).mean()))}
E["yr"] = E["di"] // 10000
o["by_year"] = {int(k): dict(n=int(len(g)), spy_R=float(R[g.index].mean()), opt_fair=float(yo[g.index].mean()), opt_cautious=float(y[g.index].mean())) for k, g in E.groupby("yr")}
o["by_level"] = {k: dict(n=int(len(g)), spy_R=float(R[g.index].mean()), opt_fair=float(yo[g.index].mean())) for k, g in E.groupby("level")}
o["by_module"] = {k: dict(n=int(len(g)), spy_R=float(R[g.index].mean()), opt_fair=float(yo[g.index].mean())) for k, g in E.groupby("module")}
o["by_side"] = {("call" if k > 0 else "put"): dict(n=int(len(g)), spy_R=float(R[g.index].mean()), opt_fair=float(yo[g.index].mean())) for k, g in E.groupby("side")}
exit_mix = (E["why_20"].value_counts(normalize=True)).to_dict(); o["exit_mix"] = {k: float(v) for k, v in exit_mix.items()}; o["reentry_share"] = float(E["re_j_20"].notna().mean())
pv = pd.DataFrame(dict(ym=E["ym"], p=pred))[live]; o["pred_by_month"] = {str(k): dict(median=float(g["p"].median()), max=float(g["p"].max()), above0=int((g["p"] > 0).sum()), n=int(len(g))) for k, g in pv.groupby("ym")}
gain = np.zeros(X.shape[1]); split = np.zeros(X.shape[1])
for sd in range(5):
    mdl = lgb.train(dict(P, min_data_in_leaf=max(20, int(0.05 * len(XA))), seed=SEED + sd, bagging_seed=SEED + sd, feature_fraction_seed=SEED + sd), lgb.Dataset(XA, yc), num_boost_round=200); gain += mdl.feature_importance("gain"); split += mdl.feature_importance("split")
o["importance"] = {c: dict(gain_pct=float(100 * g / gain.sum()), splits_pct=float(100 * s_ / split.sum())) for g, s_, c in sorted(zip(gain, split, X.columns), reverse=True)}
inp = {}
for c in X.columns:
    x = X[c].to_numpy(float); ok = np.isfinite(x)
    if ok.sum() < 200 or np.unique(x[ok]).size < 3: continue
    q = pd.qcut(pd.Series(x[ok]).rank(method="first"), 5, labels=False).to_numpy(); idx = np.flatnonzero(ok)
    inp[c] = dict(n=int(ok.sum()), spy_R=[float(R[idx[q == b]].mean()) for b in range(5)], opt_fair=[float(np.nanmean(yo[idx[q == b]])) for b in range(5)], pred=[float(np.nanmean(pred[idx[q == b]])) for b in range(5)])
o["inputs_by_fifth"] = inp
o["trades"] = [dict(date=str(int(E.at[i, "di"])), time=f"{(570 + int(E.at[i, 'j']) + 1) // 60:02d}:{(570 + int(E.at[i, 'j']) + 1) % 60:02d}", side="call" if E.at[i, "side"] > 0 else "put", level=E.at[i, "level"], pred=float(pred[i]), opt_cautious=float(y[i]), opt_fair=float(yo[i]), spy_R=float(R[i]))
               for i in np.flatnonzero(live & (pred > 0))]
json.dump(o, open(os.path.join(OUT, "v3_report_data.json"), "w"), indent=1, default=float); print("V3_REPORT_END", len(o["trades"]))
