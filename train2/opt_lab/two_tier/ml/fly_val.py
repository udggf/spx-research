"""Iteration 5: aim the ensemble at the SIZE of the move. One row per minute; target = the straddle buyer's 45-minute return.
Low score -> sell the straddle with protection (iron butterfly, wings w strikes out); high score -> buy the straddle.
Train Jan 2022 - Jun 2023, validate Jul - Dec 2023. 2024 locked. Every leg 1 cent against us in and out, $0.65 per leg each way."""
import math
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from scipy.stats import spearmanr
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor
from sklearn.model_selection import GroupKFold

HERE = Path(__file__).parent
FEE = 0.65
df = pd.read_parquet(HERE / "ml_2018_2023.parquet")
assert df.night.max() <= "2023-12-31"
UNS = ["f_T", "f_dow", "f_strad_pct", "f_rv30", "f_rvday", "f_strad_vs_rv", "f_strad_vs_hist", "f_range_pct", "f_stockvol_rel", "f_optvol_rel", "f_strad_chg15", "f_abs_ret_open", "f_prev_range"]
for w in (2, 3):
    cr = (df.c_in - 0.01) - (df[f"in_w{w}"] + 0.01); deb = (df.x45 + 0.01) - (df[f"x45_w{w}"] - 0.01).clip(lower=0)
    df[f"leg{w}"] = (cr - deb) * 100 - 4 * FEE; df[f"cr{w}"] = cr
df["buy_usd"] = df.ror45 / 100 * df.cost
c, p = df[df.right == "C"], df[df.right == "P"]
m = c.merge(p, on=["night", "T"], suffixes=("_c", "_p"))
m["strad_ror"] = (m.buy_usd_c + m.buy_usd_p) / (m.cost_c + m.cost_p) * 100
m["strad_usd"] = m.buy_usd_c + m.buy_usd_p
for w in (2, 3):
    m[f"fly{w}"] = np.where((m[f"cr{w}_c"] >= 0.05) & (m[f"cr{w}_p"] >= 0.05), m[f"leg{w}_c"] + m[f"leg{w}_p"], np.nan)
    m[f"flyrisk{w}"] = (w - (m[f"cr{w}_c"] + m[f"cr{w}_p"])) * 100 + 4 * FEE
for f in UNS:
    m[f] = m[f + "_c"]
m["f_cp_skew"] = (m.c_in_c - m.c_in_p) / (m.c_in_c + m.c_in_p); m["f_ret_open_s"] = m.f_ret_open_c; m["f_ret30_s"] = m.f_ret30_c; m["f_ret5_s"] = m.f_ret5_c; m["f_cpvol"] = m.f_cp_vol_imb_c
ta = pd.read_parquet(HERE / "ta_2018_2023.parquet"); vx = pd.read_parquet(HERE / "vix_feat_2018_2023.parquet")
m = m.merge(ta, on=["night", "T"], how="left").merge(vx, on="night", how="left").dropna(subset=["strad_ror"]).reset_index(drop=True)
F = UNS + ["f_cp_skew", "f_ret_open_s", "f_ret30_s", "f_ret5_s", "f_cpvol"] + [x for x in ta.columns if x not in ("night", "T")] + [x for x in vx.columns if x != "night"]
import sys  # noqa: E402
if "--extra" in sys.argv:        # option order flow, cross-asset moves, Cboe volatility indices (build_extra.py)
    ex = pd.read_parquet(HERE / "extra_2018_2023.parquet"); m = m.merge(ex, on=["night", "T"], how="left"); F = F + [x for x in ex.columns if x not in ("night", "T")]
tr, va = m[m.night < "2023-07-01"].copy(), m[m.night >= "2023-07-01"].copy()
print(f"rows: train {len(tr)} / {tr.night.nunique()} days, validation {len(va)} / {va.night.nunique()} days; inputs {len(F)}")
print(f"blind on validation: straddle buyer {va.strad_ror.mean():+.2f}% (${va.strad_usd.mean():+.2f}); iron butterfly $2 wings ${va.fly2.mean():+.2f}, $3 wings ${va.fly3.mean():+.2f}; train fly2 ${tr.fly2.mean():+.2f}")


def fit(a, b):
    y = np.clip(a.strad_ror.to_numpy(float), -80, 120); Xa, Xb = a[F], b[F]; med = Xa.median()
    m1 = xgb.XGBRegressor(max_depth=4, learning_rate=0.03, n_estimators=300, min_child_weight=150, subsample=0.7, colsample_bytree=0.4, reg_lambda=20.0, random_state=7, n_jobs=4).fit(Xa, y)
    m2 = HistGradientBoostingRegressor(max_depth=4, learning_rate=0.03, max_iter=300, min_samples_leaf=150, l2_regularization=20.0, max_features=0.5, random_state=7).fit(Xa, y)
    m3 = ExtraTreesRegressor(n_estimators=300, min_samples_leaf=100, max_features=0.3, random_state=7, n_jobs=4).fit(Xa.fillna(med).fillna(0), y)
    return (m1.predict(Xb) + m2.predict(Xb) + m3.predict(Xb.fillna(med).fillna(0))) / 3, pd.Series(m1.feature_importances_, index=F)


oof = np.zeros(len(tr))
for i, j in GroupKFold(5).split(tr, groups=tr.night):
    oof[j], _ = fit(tr.iloc[i], tr.iloc[j])
tr["score"] = oof; va["score"], gain = fit(tr, va)


def line(one, col, risk=None):
    x = one[col].to_numpy(); eq = np.cumsum(x); dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())
    return f"n {len(x)}, mean ${x.mean():+.2f}, t {x.mean() / (x.std(ddof=1) / math.sqrt(len(x))):+.2f}, win {(x > 0).mean() * 100:.0f}%, total ${x.sum():+.0f}, worst ${x.min():+.0f}, max drawdown ${dd:.0f}" + (f", avg risk ${one[risk].mean():.0f}" if risk else "")


for name, d in (("TRAIN out-of-fold", tr), ("VALIDATION", va)):
    rng = np.random.default_rng(7); gs = [g for _, g in d.groupby("night")]
    bs = np.array([spearmanr(x.score, x.strad_ror).correlation for x in (pd.concat([gs[k] for k in rng.integers(0, len(gs), len(gs))]) for _ in range(400))])
    print(f"\n===== {name}: rank correlation of score with the straddle buyer's return {spearmanr(d.score, d.strad_ror).correlation:+.4f} (P<=0 {float((bs <= 0).mean()):.3f}, 95% {np.quantile(bs, .025):+.3f}..{np.quantile(bs, .975):+.3f}) =====")
    cuts = np.quantile(oof, np.arange(.1, 1, .1)); dec = np.searchsorted(cuts, d.score.to_numpy())
    print("  straddle buyer's mean return by score decile, low to high:", [round(float(d.strad_ror.to_numpy()[dec == k].mean()), 1) if (dec == k).any() else None for k in range(10)])
    print("  iron butterfly ($2 wings) mean $ by score decile, low to high:", [round(float(np.nanmean(d.fly2.to_numpy()[dec == k])), 1) if (dec == k).any() else None for k in range(10)])
    for q in (0.20, 0.10, 0.05):
        sel = d[d.score <= np.quantile(oof, q)]
        for w in (2, 3):
            s2 = sel.dropna(subset=[f"fly{w}"])
            if len(s2) < 20:
                continue
            nm = s2.groupby("night")[f"fly{w}"].mean(); one = s2.sort_values(["night", "T"]).groupby("night").first()
            print(f"  SELL lowest {int(q * 100)}%, ${w} wings: rows {len(s2)} on {s2.night.nunique()} days, all rows ${s2[f'fly{w}'].mean():+.2f} (night-mean t {nm.mean() / (nm.std() / math.sqrt(len(nm))):+.2f}) | one a day: {line(one, f'fly{w}', f'flyrisk{w}')}")
    for q in (0.90, 0.95):
        sel = d[d.score >= np.quantile(oof, q)]
        if len(sel) < 20:
            continue
        nm = sel.groupby("night").strad_usd.mean(); one = sel.sort_values(["night", "T"]).groupby("night").first()
        print(f"  BUY straddle, top {round((1 - q) * 100)}%: rows {len(sel)} on {sel.night.nunique()} days, all rows {sel.strad_ror.mean():+.2f}% (night-mean t {nm.mean() / (nm.std() / math.sqrt(len(nm))):+.2f}) | one a day: {line(one, 'strad_usd')}")
g = gain / gain.sum(); print("\ntop 15 inputs:", {k: round(float(v), 3) for k, v in g.sort_values(ascending=False).head(15).items()})
