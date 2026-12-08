"""The frozen M3 (m3_structure_v1.json, fitted on 2025) on the months it had never been checked on: Mar - Oct 2026, BTC + ETH (the review of 8 Dec found the
filed "Jan - Oct" check was Jan - Feb only; the 1-second files for Mar - Oct were fetched afterwards). Bar unchanged from the prereg: log loss below
the base rate's and AUC >= 0.53. train2 ~/mm/crypto1s."""
import datetime as dt
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import log_loss, roc_auc_score

ns = {}; exec(open("crypto_m3_structure_v1.py").read().split("cache = ")[0], ns)   # noqa: S102
F = ns["FEATS"]; m3 = xgb.XGBClassifier(); m3.load_model("m3_structure_v1.json")
W = ns["span"](["BTC", "ETH"], dt.date(2026, 3, 1), dt.date(2026, 10, 31)).dropna(subset=F + ["y"])
W.to_parquet("m3_windows_mar_oct_2026_v1.parquet")
p = m3.predict_proba(W[F])[:, 1]; W["p"] = p; base = np.full(len(W), 0.5075)
ps = np.maximum(p, 1 - p); right = (p >= .5) == (W.y.values == 1)
print(f"Mar - Oct 2026: {len(W)} windows on {W.t0.floordiv(86400).nunique()} days; log loss {log_loss(W.y, p):.5f} vs base {log_loss(W.y, np.full(len(W), W.y.mean())):.5f}; "
      f"AUC {roc_auc_score(W.y, p):.4f}; side chance >= 0.55: {(ps >= .55).sum()} ({(ps >= .55).mean():.1%}), right {right[ps >= .55].mean():.1%}; "
      f">= 0.58: {(ps >= .58).sum()}, right {right[ps >= .58].mean():.1%}")
print(f"says Up in {np.mean(p >= .5):.1%} of windows; Up settled in {W.y.mean():.1%}")
W["month"] = pd.to_datetime(W.t0, unit="s").dt.strftime("%Y-%m")
for mth, g in W.groupby("month"):
    q = np.maximum(g.p, 1 - g.p); r = (g.p >= .5) == (g.y == 1)
    print(f"  {mth}: {len(g)} windows, AUC {roc_auc_score(g.y, g.p):.3f}, right {r[q >= .55].mean():.1%} where >= 0.55 ({(q >= .55).sum()})")
print("M3 PASSES the unseen-months bar" if log_loss(W.y, p) < log_loss(W.y, np.full(len(W), W.y.mean())) and roc_auc_score(W.y, p) >= 0.53 else "M3 FAILS the unseen-months bar")
