"""Confluence model v1, step 2 (runs on train2, ~/mm/venv): LightGBM per side and per feature block.
Fit < 2023-01-01, early stop on 2023, predict >= 2023-01-01. Label-based checks are printed ONLY for 2023 and 2024-01..2025-10 (the confirm year stays unread).
  nice ~/mm/venv/bin/python confluence_v1_train.py"""
import json, numpy as np, pandas as pd, lightgbm as lgb
O = pd.read_parquet("confluence_v1_feats.parquet"); blk = json.load(open("confluence_v1_blocks.json"))
feats = list(blk); SETS = {"full": feats, "T": [f for f in feats if blk[f] == "T"], "A": [f for f in feats if blk[f] == "A"], "P": [f for f in feats if blk[f] == "P"], "L": [f for f in feats if blk[f] == "L"]}
tr = (O.date < "2023-01-01").values; va = ((O.date >= "2023-01-01") & (O.date < "2024-01-01")).values; te = (O.date >= "2023-01-01").values
tune = ((O.date >= "2024-01-01") & (O.date <= "2025-10-31")).values
P = O.loc[te, ["date", "e", "c", "P_est", "y_call", "y_put"]].reset_index(drop=True)
par = dict(objective="regression", learning_rate=0.03, num_leaves=15, min_data_in_leaf=2000, feature_fraction=0.7, bagging_fraction=0.7, bagging_freq=1,
           lambda_l2=10.0, num_threads=6, verbose=-1, seed=7)
print(f"train rows {tr.sum():,} | val 2023 {va.sum():,} | predict {te.sum():,}", flush=True)
for name, fs in SETS.items():
    for side, y in (("call", "y_call"), ("put", "y_put")):
        dtr = lgb.Dataset(O.loc[tr, fs], O.loc[tr, y]); dva = lgb.Dataset(O.loc[va, fs], O.loc[va, y])
        m = lgb.train(par, dtr, 800, valid_sets=[dva], callbacks=[lgb.early_stopping(60, verbose=False)])
        p = m.predict(O.loc[te, fs], num_iteration=m.best_iteration); P[f"p_{side}_{name}"] = p.astype(np.float32)
        line = f"{name:5s} {side:4s} trees {m.best_iteration:3d}"
        for lab, mask in (("2023", va[te]), ("2024-25", tune[te])):
            pp, yy = p[mask], O.loc[te, y].values[mask]; base = yy.mean()
            line += f" | {lab}: base {base:+.2f}"
            for qv in (0.20, 0.05, 0.01):
                thr = np.quantile(pp, 1 - qv); line += f" top{int(qv*100)}% {yy[pp >= thr].mean():+.2f}"
        if name == "full":
            imp = pd.Series(m.feature_importance("gain"), index=fs).sort_values(ascending=False); line += " | top: " + ", ".join(imp.index[:10])
        print(line, flush=True)
P.to_parquet("confluence_v1_preds.parquet", index=False); print("saved preds", len(P))
