"""PREREG_2026-12-07_crypto-newrule-model-v2-twostage_v1.md, stage 2 (meta-label) on a stage-1 walk-forward (train2 ~/mm/crypto1s).
  python crypto_newrule_stage2_v1.py s1base     -> compares stage 1 alone (margin 0.05) with stage 1 + stage 2 (margin2 0 / 0.02 / 0.04), Oct 2025 - Dec 2026
Stage 2 for month m is trained only on stage-1 candidate trades (p_side >= fitted price + fee) of the out-of-sample stage-1 months before m; label = won."""
import json, sys
import numpy as np
import pandas as pd
import xgboost as xgb
from crypto_newrule_wf_v1 import D, price_of, fee, summ

v = sys.argv[1]
W = pd.read_parquet(f"{D}/wf_{v}_preds.parquet"); fit = json.load(open(f"{D}/pricefit_{v}_realprice_newrule_dec_pre30_v1.json"))
s = np.where(W.p >= 0.5, 1, -1); W["side"] = s; W["ps"] = np.maximum(W.p, 1 - W.p); tab, _ = price_of(W.H60.values * s)
W["fitp"] = fit["a"] + fit["b"] * tab + fit["c"] * (W.ps - 0.5); W["hurdle"] = W.fitp + fee(W.fitp)
W["win"] = ((W.up == 1) == (s > 0)).astype(int); W["price"] = W.fitp; W["ret"] = W.win / W.hurdle - 1
W["h_al"] = W.H60 * s; W["r15_al"] = W.r15m * s; W["rsi_al"] = (W.rsi14 - 50) * s
X2 = ["ps", "fitp", "h_al", "r15_al", "rsi_al", "rv60", "range60", "vratio", "hour", "is_eth"]
P2 = dict(objective="binary:logistic", eta=0.05, max_depth=2, min_child_weight=200, subsample=0.7, colsample_bytree=0.7, nthread=8, seed=0)
cand = W[W.ps >= W.hurdle]; months = sorted(W.month.unique()); test = [m for m in months if m >= "2025-10"]; out = []
for m in test:
    tr = cand[cand.month < m]; te = cand[cand.month == m]
    b = xgb.train(P2, xgb.DMatrix(tr[X2], label=tr.win), 200); out.append(te.assign(q=b.predict(xgb.DMatrix(te[X2]))))
C = pd.concat(out); T = W[W.month.isin(test)]; days = T.t0.nunique() / 96
print(f"{v}: test months {test[0]} - {test[-1]}, {days:.0f} days, stage-2 training trades at the first month {len(cand[cand.month < test[0]])}")
print("stage 1 alone, margin 0.05:", summ(T[T.ps >= T.hurdle + 0.05], days))
print("stage 1 alone, margin 0.03:", summ(T[T.ps >= T.hurdle + 0.03], days))
for m2 in (0, 0.02, 0.04):
    print(f"stage 1 + 2, margin2 {m2}:", summ(C[C.q >= C.hurdle + m2], days))
print("stage-2 win rate by its own reading:\n" + C.groupby(pd.cut(C.q - C.hurdle, [-1, -0.02, 0, 0.02, 0.04, 0.06, 1]), observed=True).win.agg(["size", "mean"]).round(4).to_string())
