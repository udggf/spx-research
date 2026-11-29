"""Daily model for options with 1-5 trading days left. Forward-chained by year: each of 2019..2023 is predicted by models fitted
only on earlier years (from 2014). Thresholds from a calibration slice inside the training years. 2024-2025 locked, never read.
One contract; real bid/ask; $1.04 per leg per trade. One new position a day at most; for hold-to-expiry, none while one is open."""
import math
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from scipy.stats import spearmanr
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor

HERE = Path(__file__).parent
D = pd.read_parquet(HERE / "daily_2014_2023.parquet")
assert D.date.max() < "2024-01-01"
F = [c for c in D.columns if c.startswith("f_")]
D["yr"] = D.date.str[:4].astype(int)
TARGETS = {"s_h1": ("straddle", "1 day", lambda d: d.cost_c + d.cost_p), "s_exp": ("straddle", "to expiry", lambda d: d.cost_c + d.cost_p),
           "c_h1": ("call", "1 day", lambda d: d.cost_c), "c_exp": ("call", "to expiry", lambda d: d.cost_c),
           "p_h1": ("put", "1 day", lambda d: d.cost_p), "p_exp": ("put", "to expiry", lambda d: d.cost_p),
           "s_h2": ("straddle", "2 days", lambda d: d.cost_c + d.cost_p), "s_h3": ("straddle", "3 days", lambda d: d.cost_c + d.cost_p)}
SEEDS = (7, 11, 23)


def fit_predict(a, b, tgt):
    y = np.clip(a[tgt].to_numpy(float), -100, 200); nun = a[F].nunique(dropna=True); F2 = [c for c in F if nun[c] >= 2]; med = a[F2].median(); out = np.zeros(len(b))
    for sd in SEEDS:
        m1 = xgb.XGBRegressor(max_depth=3, learning_rate=0.03, n_estimators=300, min_child_weight=40, subsample=0.7, colsample_bytree=0.5, reg_lambda=20.0, random_state=sd, n_jobs=4).fit(a[F2], y)
        m2 = HistGradientBoostingRegressor(max_depth=3, learning_rate=0.03, max_iter=300, min_samples_leaf=40, l2_regularization=20.0, random_state=sd).fit(a[F2], y)
        m3 = ExtraTreesRegressor(n_estimators=300, min_samples_leaf=25, max_features=0.4, random_state=sd, n_jobs=4).fit(a[F2].fillna(med).fillna(0), y)
        out += (m1.predict(b[F2]) + m2.predict(b[F2]) + m3.predict(b[F2].fillna(med).fillna(0))) / 3
    return out / len(SEEDS), pd.Series(m1.feature_importances_, index=F2)


print(f"rows {len(D)}, days {D.date.nunique()}, inputs {len(F)}; test years 2019-2023, trained on all earlier years from 2014\n")
res = []; imp_all = {}
for tgt, (what, hold, costf) in TARGETS.items():
    d = D.dropna(subset=[tgt]).copy(); d["usd"] = d[tgt] / 100 * costf(d); parts = []
    for y in range(2019, 2024):
        tr, te = d[d.yr < y], d[d.yr == y].copy()
        dd_ = sorted(tr.date.unique()); cut = dd_[int(len(dd_) * 0.8)]
        cal, _ = fit_predict(tr[tr.date < cut], tr[tr.date >= cut], tgt); te["score"], imp = fit_predict(tr, te, tgt)
        for q in (0.30, 0.20, 0.10, 0.05):
            te[f"thr{q}"] = float(np.quantile(cal, 1 - q))
        parts.append(te); imp_all[tgt] = imp_all.get(tgt, 0) + imp
    o = pd.concat(parts); rho = spearmanr(o.score, o[tgt]).correlation; rho_y = [round(float(spearmanr(g.score, g[tgt]).correlation), 3) for _, g in o.groupby("yr")]
    print(f"{what:8s} {hold:9s}: blind buyer {o[tgt].mean():+6.2f}% (${o.usd.mean():+.2f}); rank skill {rho:+.3f}; by year {rho_y}")
    for q in (0.30, 0.20, 0.10, 0.05):
        sel = o[o.score >= o[f"thr{q}"]].sort_values(["date", "score"], ascending=[True, False]).groupby("date").first().reset_index()
        if hold == "to expiry":                                        # one position at a time
            keep = []; busy = ""
            for r in sel.itertuples():
                if r.date > busy:
                    keep.append(r.Index); busy = r.expiry
            sel = sel.loc[keep]
        x = sel.usd.to_numpy(); n = len(x)
        if n < 15:
            continue
        eq = np.cumsum(x); dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()); by = sel.groupby("yr").usd.mean()
        res.append(dict(buy=what, hold=hold, top=f"{int(q * 100)}%", n=n, mean=round(x.mean(), 2), t=round(x.mean() / (x.std(ddof=1) / math.sqrt(n)), 2), total=round(x.sum()), win=round((x > 0).mean(), 2),
                        worst=round(x.min()), max_dd=round(dd), wo_best2=round(float(np.sort(x)[:-2].mean()), 2), years_pos=f"{int((by > 0).sum())}/{len(by)}", avg_cost=round(float(costf(sel).mean())),
                        ret_on_cost=round(float(sel[tgt].mean()), 2), rank_skill=round(rho, 3)))
R = pd.DataFrame(res).sort_values("t", ascending=False); R.to_csv(HERE / "daily_model_results.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 100)
print("\nRULES, pooled over 2019-2023 (dollars for one contract, after costs):\n" + R.to_string(index=False))
print(f"\nvariants {len(R)}; with t >= 2: {int((R.t >= 2).sum())} (chance about {len(R) * 0.023:.1f}); with t >= 3: {int((R.t >= 3).sum())}")
for tgt in ("s_h1", "s_exp", "c_exp", "p_h1"):
    g = imp_all[tgt] / imp_all[tgt].sum(); print(f"top inputs for {tgt}:", {k: round(float(v), 3) for k, v in g.sort_values(ascending=False).head(8).items()})
