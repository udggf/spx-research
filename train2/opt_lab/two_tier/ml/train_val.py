"""Train (Jan 2022 - Jun 2023) / validate (Jul - Dec 2023). 2024 is locked and never read here.
Usage: train_val.py [target=ror45] [tag]"""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import GroupKFold

HERE = Path(__file__).parent
TARGET = sys.argv[1] if len(sys.argv) > 1 else "ror45"
df = pd.read_parquet(HERE / "ml_2022_2023.parquet")
assert df.night.max() <= "2023-12-31"
F = [c for c in df.columns if c.startswith("f_")]
df = df.dropna(subset=[TARGET]).reset_index(drop=True)
tr, va = df[df.night < "2023-07-01"].copy(), df[df.night >= "2023-07-01"].copy()
print(f"target {TARGET}; features {len(F)}; train rows {len(tr)} on {tr.night.nunique()} days; validation rows {len(va)} on {va.night.nunique()} days")
print(f"blind on validation: calls {va[va.right == 'C'][TARGET].mean():+.2f}%, puts {va[va.right == 'P'][TARGET].mean():+.2f}%")


def fit(a, b):
    y = np.clip(a[TARGET].to_numpy(float), -100, 150)
    m1 = HistGradientBoostingRegressor(max_depth=4, learning_rate=0.03, max_iter=300, min_samples_leaf=200, l2_regularization=20.0, random_state=7).fit(a[F], y)
    m2 = xgb.XGBRegressor(max_depth=4, learning_rate=0.03, n_estimators=300, min_child_weight=200, subsample=0.7, colsample_bytree=0.6, reg_lambda=20.0, random_state=7, n_jobs=4).fit(a[F], y)
    return (m1.predict(b[F]) + m2.predict(b[F])) / 2, m2


oof = np.zeros(len(tr))
for i, j in GroupKFold(5).split(tr, groups=tr.night):
    oof[j], _ = fit(tr.iloc[i], tr.iloc[j])
tr["score"] = oof
va["score"], model = fit(tr, va)


def nightboot(d, stat, n=1000):
    rng = np.random.default_rng(7); gs = [g for _, g in d.groupby("night")]
    v = np.array([stat(pd.concat([gs[k] for k in rng.integers(0, len(gs), len(gs))])) for _ in range(n)])
    return float((v <= 0).mean()), float(np.quantile(v, .025)), float(np.quantile(v, .975))


for name, d in (("TRAIN out-of-fold", tr), ("VALIDATION", va)):
    rho = spearmanr(d.score, d[TARGET]).correlation; p, lo, hi = nightboot(d, lambda x: spearmanr(x.score, x[TARGET]).correlation, 400)
    print(f"\n{name}: rank correlation {rho:+.4f} (P<=0 {p:.3f}, 95% {lo:+.3f}..{hi:+.3f})")
    print("  mean return by score decile (cuts from train out-of-fold):", [round(float(d[(d.score >= lo_) & (d.score < hi_)][TARGET].mean()), 1) for lo_, hi_ in zip(np.quantile(oof, np.arange(0, 1, .1)).tolist()[:1] + np.quantile(oof, np.arange(.1, 1, .1)).tolist(), np.quantile(oof, np.arange(.1, 1, .1)).tolist() + [1e9])])
    for q in (0.90, 0.95, 0.98):
        thr = float(np.quantile(oof, q)); sel = d[d.score >= thr]
        if len(sel) < 20:
            continue
        nm = sel.groupby("night")[TARGET].mean()
        one = sel.sort_values(["night", "T", "score"], ascending=[True, True, False]).groupby("night").first()
        best = sel.sort_values(["night", "score"], ascending=[True, False]).groupby("night").first()
        x = one[TARGET].to_numpy()
        print(f"  score >= train q{int(q * 100)} ({thr:+.2f}): rows {len(sel)} ({len(sel) / len(d) * 100:.1f}%), nights {len(nm)}/{d.night.nunique()}, all rows mean {sel[TARGET].mean():+.2f}%, night-mean {nm.mean():+.2f}% (t {nm.mean() / (nm.std() / math.sqrt(len(nm))):+.2f})"
              f" | first-per-night: n {len(x)}, mean {x.mean():+.2f}%, t {x.mean() / (x.std(ddof=1) / math.sqrt(len(x))):+.2f}, win {(x > 0).mean() * 100:.0f}%, 1-contract ${(one[TARGET] / 100 * one.cost).sum():+.0f}, calls {int((one.right == 'C').sum())}/{len(one)}"
              f" | same minutes other side {sel.merge(d[['night', 'T', 'right', TARGET]].assign(right=lambda z: z.right.map({'C': 'P', 'P': 'C'})), on=['night', 'T', 'right'], suffixes=('', '_o'))[TARGET + '_o'].mean():+.2f}%")
imp = pd.Series(model.feature_importances_, index=F).sort_values(ascending=False)
print("\ntop features (XGBoost gain share):", {k: round(float(v), 3) for k, v in imp.head(12).items()})
va[["night", "T", "right", "score", TARGET, "cost"]].to_parquet(HERE / f"val_scores_{TARGET}.parquet", index=False)
