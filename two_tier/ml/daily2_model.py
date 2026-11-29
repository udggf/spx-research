"""Model-driven selection for the one-week structures (capped-risk selling and in-the-money call buying). Forward by year 2019-2023,
trained on earlier years from 2014; thresholds from a calibration slice inside training. 2024-2025 locked. Hold to expiry, one
position at a time. Dollars for one contract / one $5-wide spread, real bid/ask, $1.04 a leg."""
import math
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from scipy.stats import spearmanr
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor

HERE = Path(__file__).parent
D = pd.read_parquet(HERE / "daily2_2014_2023.parquet"); assert D.date.max() < "2024-01-01"
F = [c for c in D.columns if c.startswith("f_")]; D["yr"] = D.date.str[:4].astype(int)
TARGETS = {"sell_pcs_atm_exp": ("sell put spread, at the money", "risk_pcs_atm"), "sell_pcs_otm_exp": ("sell put spread, $3 out", "risk_pcs_otm"), "sell_ccs_otm_exp": ("sell call spread, $3 out", "risk_ccs_otm"),
           "sell_condor_exp": ("sell iron condor, $3 out", "risk_condor"), "sell_ifly_exp": ("sell iron butterfly", "risk_ifly"),
           "buy_c-2_exp": ("buy call $2 in the money", "cost_c-2"), "buy_c0_exp": ("buy call at the money", "cost_c0"), "buy_c-5_exp": ("buy call $5 in the money", "cost_c-5")}


def fit_predict(a, b, y):
    nun = a[F].nunique(dropna=True); F2 = [c for c in F if nun[c] >= 2]; med = a[F2].median()
    m1 = xgb.XGBRegressor(max_depth=3, learning_rate=0.03, n_estimators=250, min_child_weight=40, subsample=0.7, colsample_bytree=0.5, reg_lambda=20.0, random_state=7, n_jobs=6).fit(a[F2], y)
    m2 = HistGradientBoostingRegressor(max_depth=3, learning_rate=0.03, max_iter=250, min_samples_leaf=40, l2_regularization=20.0, random_state=7).fit(a[F2], y)
    m3 = ExtraTreesRegressor(n_estimators=200, min_samples_leaf=25, max_features=0.4, random_state=7, n_jobs=6).fit(a[F2].fillna(med).fillna(0), y)
    return (m1.predict(b[F2]) + m2.predict(b[F2]) + m3.predict(b[F2].fillna(med).fillna(0))) / 3


res = []
for tgt, (label, riskcol) in TARGETS.items():
    d = D.dropna(subset=[tgt, riskcol]).copy(); d["ret"] = d[tgt] / d[riskcol] * 100; parts = []
    for y in range(2019, 2024):
        tr, te = d[d.yr < y], d[d.yr == y].copy(); dd_ = sorted(tr.date.unique()); cut = dd_[int(len(dd_) * 0.8)]
        clip = lambda s: np.clip(s.to_numpy(float), -100, 150)   # noqa: E731
        cal = fit_predict(tr[tr.date < cut], tr[tr.date >= cut], clip(tr[tr.date < cut].ret)); te["score"] = fit_predict(tr, te, clip(tr.ret))
        for q in (1.0, 0.30, 0.10):
            te[f"thr{q}"] = -1e9 if q == 1.0 else float(np.quantile(cal, 1 - q))
        parts.append(te)
    o = pd.concat(parts); rho = spearmanr(o.score, o.ret).correlation
    for q, name in ((1.0, "every day (no model)"), (0.30, "model top 30%"), (0.10, "model top 10%")):
        sel = o[o.score >= o[f"thr{q}"]].sort_values(["date", "score"], ascending=[True, False]).groupby("date").first().reset_index()
        keep = []; busy = ""
        for r in sel.itertuples():
            if r.date > busy:
                keep.append(r.Index); busy = r.expiry
        sel = sel.loc[keep]; x = sel[tgt].to_numpy(); n = len(x)
        if n < 15:
            continue
        eq = np.cumsum(x); dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()); by = sel.groupby("yr")[tgt].mean()
        post = sel[sel.date >= "2022-05-16"][tgt]
        res.append(dict(trade=label, pick=name, n=n, mean=round(x.mean(), 2), t=round(x.mean() / (x.std(ddof=1) / math.sqrt(n)), 2), total=round(x.sum()), win=round((x > 0).mean(), 2), worst=round(x.min()),
                        max_dd=round(dd), years_pos=f"{int((by > 0).sum())}/{len(by)}", at_risk=round(float(sel[riskcol].mean())), after_may22=round(float(post.mean()), 2) if len(post) > 5 else None, rank_skill=round(rho, 3)))
R = pd.DataFrame(res); R.to_csv(HERE / "daily2_model_results.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 100)
print("ONE-WEEK STRUCTURES, held to expiry, one position at a time, 2019-2023 (dollars after costs):\n" + R.to_string(index=False))
