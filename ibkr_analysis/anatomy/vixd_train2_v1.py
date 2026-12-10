#!/usr/bin/env python3
"""PREREG_2026-12-05_v3-full-scope_v1.md, Amendment 1 (step V): daily VIX / SPY model; scores for each session 2022 - 19 Nov 2025 from the previous close only."""
import os, sys, json
import numpy as np, pandas as pd, lightgbm as lgb
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import holdout_2021 as HO
OUT = os.path.join(HERE, "vixd_out"); os.makedirs(OUT, exist_ok=True); SEED = 20261211
def rd(p):
    q = pd.read_csv(os.path.expanduser(p)); q["di"] = pd.to_datetime(q["date"]).dt.strftime("%Y%m%d").astype(np.int64); return q.rename(columns={"close": "c"})[["di", "c"]]
pp = pd.read_parquet(os.path.join(HERE, "lw_out", "daily_SPY.parquet")); pp = pp[(pp["di"] >= 20240101) & pp["c"].notna() & ~pp["reserved"].fillna(False).astype(bool)][["di", "c"]]
S = pd.concat([rd("~/mm/in/long_hist/spy_daily_1993_2014_yahoo.csv"), rd("~/mm/in/spy_daily_to2023.csv"), pp]).sort_values("di").drop_duplicates("di")
S = S[HO.keep(S["di"].to_numpy()) & (S["di"] <= 20251119)].reset_index(drop=True)
V = pd.read_csv(os.path.expanduser("~/mm/in/cboe_vix_daily_pre20251103.csv")); V["di"] = pd.to_datetime(V["DATE"]).dt.strftime("%Y%m%d").astype(np.int64)
V3 = pd.read_csv(os.path.expanduser("~/mm/in/vix3m_cboe_raw.csv")); V3["di"] = pd.to_datetime(V3["DATE"]).dt.strftime("%Y%m%d").astype(np.int64)
D = S.merge(V[["di", "CLOSE"]].rename(columns={"CLOSE": "vix"}), on="di", how="left").merge(V3[["di", "CLOSE"]].rename(columns={"CLOSE": "vix3m"}), on="di", how="left")
D = D[HO.keep(D["di"].to_numpy())].reset_index(drop=True); D["era"] = np.where(D["di"] < 20210101, 1, 2)
F = []
for e, g in D.groupby("era"):                                                                   # all features from each era's own history (no bridge across the closed 2021)
    g = g.copy(); c, v = g["c"], g["vix"]; lr = np.log(c).diff(); r2 = lr.clip(lower=0).ewm(alpha=0.5, adjust=False).mean() / lr.abs().ewm(alpha=0.5, adjust=False).mean() * 100
    g["x_vix"] = v; g["x_vix_med63"] = v / v.rolling(63).median(); g["x_dv1"], g["x_dv5"], g["x_dv10"] = np.log(v).diff(1), np.log(v).diff(5), np.log(v).diff(10)
    g["x_vix_vix3m"] = v / g["vix3m"]; g["x_r5"], g["x_r20"] = np.log(c).diff(5), np.log(c).diff(20); g["x_sma200"] = c / c.rolling(200).mean() - 1
    g["x_rv20"] = lr.rolling(20).std() * np.sqrt(252); g["x_rsi2sum"] = r2 + r2.shift(1); g["x_since_vhi"] = v.rolling(10).apply(lambda a: 9 - int(np.nanargmax(a)) if np.isfinite(a).any() else np.nan, raw=True)
    g["y_up5"] = (c.shift(-5) > c).astype(float).where(c.shift(-5).notna()); g["y_dv5"] = np.log(v.shift(-5)) - np.log(v)
    F.append(g)
F = pd.concat(F).reset_index(drop=True); X = [c for c in F if c.startswith("x_")]
# the score used for session t is made at the close of session t-1 (shift by one row inside each era)
out = []
P = dict(max_depth=3, num_leaves=8, learning_rate=0.03, feature_fraction=0.8, bagging_fraction=0.8, bagging_freq=1, min_data_in_leaf=200, deterministic=True, verbose=-1, num_threads=6)
for yr in (2022, 2023, 2024, 2025):
    tr = F[(F["di"] < yr * 10000) & F["y_up5"].notna()]; tr = tr.iloc[:-5]                       # drop the last 5 sessions before the year (their targets reach into it)
    te = F[(F["di"] // 10000 == yr)]
    pu, pv = np.zeros(len(te)), np.zeros(len(te))
    for sd in range(5):
        m1 = lgb.train(dict(P, objective="binary", seed=SEED + sd, bagging_seed=SEED + sd, feature_fraction_seed=SEED + sd), lgb.Dataset(tr[X], tr["y_up5"]), 300); pu += m1.predict(te[X]) / 5
        t2 = tr[tr["y_dv5"].notna()]; m2 = lgb.train(dict(P, objective="regression", seed=SEED + sd, bagging_seed=SEED + sd, feature_fraction_seed=SEED + sd), lgb.Dataset(t2[X], t2["y_dv5"]), 300); pv += m2.predict(te[X]) / 5
    out.append(pd.DataFrame(dict(di_close=te["di"].to_numpy(), p_up5=pu, d_vix5=pv, y_up5=te["y_up5"].to_numpy(), y_dv5=te["y_dv5"].to_numpy())))
O_ = pd.concat(out).reset_index(drop=True); O_["di"] = O_["di_close"].shift(-1)                   # applied to the NEXT session
O_ = O_[O_["di"].notna()]; O_["di"] = O_["di"].astype(np.int64); O_[["di", "di_close", "p_up5", "d_vix5"]].to_parquet(os.path.join(OUT, "vixd_scores.parquet"), index=False)
from sklearn.metrics import roc_auc_score
res = {}
for yr in (2022, 2023, 2024, 2025):
    q = O_[(O_["di_close"] // 10000 == yr) & O_["y_up5"].notna()]; w = q["y_dv5"].notna()
    res[yr] = dict(n=int(len(q)), auc_up5=round(float(roc_auc_score(q["y_up5"], q["p_up5"])), 3) if q["y_up5"].nunique() > 1 else None, corr_dvix5=round(float(np.corrcoef(q.loc[w, "d_vix5"], q.loc[w, "y_dv5"])[0, 1]), 3), base_up=round(float(q["y_up5"].mean()), 3))
q = O_[O_["y_up5"].notna()]; res["all"] = dict(n=int(len(q)), auc_up5=round(float(roc_auc_score(q["y_up5"], q["p_up5"])), 3), corr_dvix5=round(float(np.corrcoef(q["d_vix5"][q["y_dv5"].notna()], q["y_dv5"][q["y_dv5"].notna()])[0, 1]), 3))
json.dump(res, open(os.path.join(OUT, "vixd_result.json"), "w"), indent=1); print(json.dumps(res, indent=1)); print("VIXD_END")
