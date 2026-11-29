"""Ensemble of tree models that learns from everything: pricing/trend/volume inputs + all technical, candlestick and
chart-pattern indicators + daily VIX. Separate call and put models. Train Jan 2022 - Jun 2023, validate Jul - Dec 2023. 2024 locked."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from scipy.stats import spearmanr
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor
from sklearn.model_selection import GroupKFold

HERE = Path(__file__).parent
TARGET = sys.argv[1] if len(sys.argv) > 1 else "ror45"
FEE = 0.65
df = pd.read_parquet(HERE / "ml_2018_2023.parquet")
ta = pd.read_parquet(HERE / "ta_2018_2023.parquet"); vx = pd.read_parquet(HERE / "vix_feat_2018_2023.parquet")
assert df.night.max() <= "2023-12-31" and ta.night.max() <= "2023-12-31" and vx.night.max() <= "2023-12-31"
TA = [c for c in ta.columns if c not in ("night", "T")]; VX = [c for c in vx.columns if c != "night"]
df = df.merge(ta, on=["night", "T"], how="left").merge(vx, on="night", how="left")
BASE = [c for c in df.columns if c.startswith("f_") and c != "f_is_call"]
cr = (df.c_in - 0.01) - (df.in_w2 + 0.01); deb = (df.x45 + 0.01) - (df.x45_w2 - 0.01).clip(lower=0)
df["sp2_45"] = np.where(cr >= 0.05, (cr - deb) * 100 - 4 * FEE, np.nan)
if "--extra" in sys.argv:        # option order flow, cross-asset moves, Cboe volatility indices (build_extra.py)
    ex = pd.read_parquet(HERE / "extra_2018_2023.parquet"); df = df.merge(ex, on=["night", "T"], how="left"); VX = VX + [x for x in ex.columns if x not in ("night", "T")]
df = df.dropna(subset=[TARGET]).reset_index(drop=True)
print(f"target {TARGET}; rows {len(df)}; features: base {len(BASE)}, technical/pattern {len(TA)}, VIX {len(VX)}; TA coverage {df[TA[0]].notna().mean() * 100:.1f}%, VIX coverage {df[VX[0]].notna().mean() * 100:.1f}%")
tr, va = df[df.night < "2023-07-01"].copy(), df[df.night >= "2023-07-01"].copy()


def fit(a, b, F):
    y = np.clip(a[TARGET].to_numpy(float), -100, 150); out = np.zeros(len(b)); gain = pd.Series(0.0, index=F)
    for side in ("C", "P"):
        ma, mb = (a.right == side).to_numpy(), (b.right == side).to_numpy()
        Xa, Xb = a.loc[ma, F], b.loc[mb, F]; med = Xa.median()
        m1 = xgb.XGBRegressor(max_depth=4, learning_rate=0.03, n_estimators=300, min_child_weight=150, subsample=0.7, colsample_bytree=0.4, reg_lambda=20.0, random_state=7, n_jobs=4).fit(Xa, y[ma])
        m2 = HistGradientBoostingRegressor(max_depth=4, learning_rate=0.03, max_iter=300, min_samples_leaf=150, l2_regularization=20.0, max_features=0.5, random_state=7).fit(Xa, y[ma])
        m3 = ExtraTreesRegressor(n_estimators=300, min_samples_leaf=100, max_features=0.3, random_state=7, n_jobs=4).fit(Xa.fillna(med).fillna(0), y[ma])
        out[mb] = (m1.predict(Xb) + m2.predict(Xb) + m3.predict(Xb.fillna(med).fillna(0))) / 3
        gain += pd.Series(m1.feature_importances_, index=F) / 2
    return out, gain


def boot(d, n=400):
    rng = np.random.default_rng(7); gs = [g for _, g in d.groupby("night")]
    v = np.array([spearmanr(x.score, x[TARGET]).correlation for x in (pd.concat([gs[k] for k in rng.integers(0, len(gs), len(gs))]) for _ in range(n))])
    return float((v <= 0).mean()), float(np.quantile(v, .025)), float(np.quantile(v, .975))


for name, F in (("BASE (28 inputs)", BASE), ("EVERYTHING (base + technicals + patterns + VIX)", BASE + TA + VX)):
    oof = np.zeros(len(tr))
    for i, j in GroupKFold(5).split(tr, groups=tr.night):
        oof[j], _ = fit(tr.iloc[i], tr.iloc[j], F)
    tr["score"] = oof; va["score"], gain = fit(tr, va, F)
    print(f"\n==================== {name} ====================")
    for nm, d in (("train out-of-fold", tr), ("VALIDATION", va)):
        p, lo, hi = boot(d)
        print(f"{nm}: rank correlation {spearmanr(d.score, d[TARGET]).correlation:+.4f} (P<=0 {p:.3f}, 95% {lo:+.3f}..{hi:+.3f}); calls {spearmanr(d[d.right == 'C'].score, d[d.right == 'C'][TARGET]).correlation:+.4f}, puts {spearmanr(d[d.right == 'P'].score, d[d.right == 'P'][TARGET]).correlation:+.4f}")
        cuts = np.quantile(oof, np.arange(.1, 1, .1)); dec = np.searchsorted(cuts, d.score.to_numpy())
        print("   buyer's mean return by score decile, low to high:", [round(float(d[TARGET].to_numpy()[dec == k].mean()), 1) if (dec == k).any() else None for k in range(10)])
        for q in (0.90, 0.95, 0.98):
            sel = d[d.score >= np.quantile(oof, q)]
            if len(sel) < 20:
                continue
            one = sel.sort_values(["night", "T", "score"], ascending=[True, True, False]).groupby("night").first(); x = one[TARGET].to_numpy(); usd = one[TARGET] / 100 * one.cost
            eq = usd.cumsum().to_numpy(); dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())
            print(f"   BUY top {round((1 - q) * 100)}%: rows {len(sel)}, all rows {sel[TARGET].mean():+.2f}% | one a day: n {len(x)}, mean {x.mean():+.2f}%, t {x.mean() / (x.std(ddof=1) / math.sqrt(len(x))):+.2f}, win {(x > 0).mean() * 100:.0f}%, one contract ${usd.sum():+.0f}, max drawdown ${dd:.0f}, calls {int((one.right == 'C').sum())}/{len(one)}")
        for q in (0.10, 0.05, 0.02):
            sel = d[(d.score <= np.quantile(oof, q))].dropna(subset=["sp2_45"])
            if len(sel) < 20:
                continue
            one = sel.sort_values(["night", "T", "score"]).groupby("night").first(); x = one.sp2_45.to_numpy(); eq = np.cumsum(x); dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())
            print(f"   SELL bottom {round(q * 100)}% as a $2 spread, 45 min: rows {len(sel)}, buyer's return there {sel[TARGET].mean():+.1f}%, all rows ${sel.sp2_45.mean():+.2f} | one a day: n {len(x)}, mean ${x.mean():+.2f}, t {x.mean() / (x.std(ddof=1) / math.sqrt(len(x))):+.2f}, win {(x > 0).mean() * 100:.0f}%, total ${x.sum():+.0f}, max drawdown ${dd:.0f}")
    g = gain / gain.sum()
    print("   importance share: base", round(float(g[BASE].sum()), 3), "| technical+pattern", round(float(g[[c for c in F if c in TA]].sum()), 3) if len(F) > len(BASE) else 0, "| VIX", round(float(g[[c for c in F if c in VX]].sum()), 3) if len(F) > len(BASE) else 0)
    print("   top 20 inputs:", {k: round(float(v), 3) for k, v in g.sort_values(ascending=False).head(20).items()})
    va[["night", "T", "right", "score", TARGET, "cost", "sp2_45"]].to_parquet(HERE / f"val_{'base' if F is BASE else 'full'}_{TARGET}.parquet", index=False)
