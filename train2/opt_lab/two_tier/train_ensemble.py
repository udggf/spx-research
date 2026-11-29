"""Learned two-tier ensemble, ONE run (PREREG_2026-11-18_learned-two-tier-ensemble.md, with its amendment: no sealed nights)."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).parent
df = pd.read_csv(HERE / "two_tier_dataset.csv")
assert df.night.max() <= "2026-07-09"
F = [c for c in df.columns if c.startswith("f_")]
nights = sorted(df.night.unique())
FIRST, STEP = 60, 20
print(f"rows {len(df)}, nights {len(nights)} ({nights[0]} .. {nights[-1]}), features {len(F)}")


def fit_predict(tr: pd.DataFrame, te: pd.DataFrame) -> np.ndarray:
    y = np.clip(tr["ror"].to_numpy(float), -100, 150)
    Xtr, Xte = tr[F].to_numpy(float), te[F].to_numpy(float)
    sc = StandardScaler().fit(np.nan_to_num(Xtr, nan=np.nanmean(Xtr, axis=0)))
    mu = np.nanmean(Xtr, axis=0)
    z = lambda X: np.nan_to_num(sc.transform(np.where(np.isnan(X), mu, X)), nan=0.0)  # noqa: E731
    p1 = Ridge(alpha=100.0).fit(z(Xtr), y).predict(z(Xte))
    p2 = HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, max_iter=200, min_samples_leaf=100, l2_regularization=10.0, random_state=7).fit(Xtr, y).predict(Xte)
    p3 = xgb.XGBRegressor(max_depth=3, learning_rate=0.05, n_estimators=200, min_child_weight=100, subsample=0.7, colsample_bytree=0.7,
                          reg_lambda=10.0, random_state=7, n_jobs=4).fit(Xtr, y).predict(Xte)
    return (p1 + p2 + p3) / 3.0


parts = []
for i in range(FIRST, len(nights), STEP):
    tr = df[df.night.isin(nights[:i])]; te = df[df.night.isin(nights[i:i + STEP])].copy()
    oof = np.zeros(len(tr))
    for a, b in GroupKFold(5).split(tr, groups=tr.night):
        oof[b] = fit_predict(tr.iloc[a], tr.iloc[b])
    te["score"] = fit_predict(tr, te); te["thr"] = max(0.0, float(np.quantile(oof, 0.90)))
    parts.append(te)
    print(f"fold from night {i + 1}: train {tr.night.nunique()} nights, threshold {te['thr'].iloc[0]:+.2f}, test rows {len(te)}, share above {float((te.score >= te.thr).mean()) * 100:.1f}%", flush=True)
oos = pd.concat(parts, ignore_index=True); oos.to_parquet(HERE / "ensemble_oos.parquet", index=False)
tn = sorted(oos.night.unique()); half = tn[len(tn) // 2]


def boot(frame, stat, n=4000):
    rng = np.random.default_rng(7); gs = [g for _, g in frame.groupby("night")]
    v = np.array([stat(pd.concat([gs[j] for j in rng.integers(0, len(gs), len(gs))])) for _ in range(n)])
    return float((v <= 0).mean()), float(np.quantile(v, .025)), float(np.quantile(v, .975))


rho = lambda d: spearmanr(d.score, d.ror).correlation  # noqa: E731
p_rho, lo, hi = boot(oos, rho, 1000)
print(f"\n1. RANKING SKILL over {len(oos)} test rows on {len(tn)} nights: Spearman {rho(oos):+.4f}, P(<=0) {p_rho:.3f}, 95% {lo:+.4f} .. {hi:+.4f}")
oos["dec"] = pd.qcut(oos.score.rank(method="first"), 10, labels=False)
print("   mean return by score decile (low to high):", [round(v, 1) for v in oos.groupby("dec").ror.mean()])
print(f"   blind on the same rows: calls {oos[oos.right == 'C'].ror.mean():+.2f}%, puts {oos[oos.right == 'P'].ror.mean():+.2f}%")

sig = oos[oos.score >= oos.thr].sort_values(["night", "mo", "score"], ascending=[True, True, False])
tr_ = sig.groupby("night").first().reset_index()
tr_.to_csv(HERE / "ensemble_trades.csv", index=False)
x = tr_.ror.to_numpy(); n = len(x)
print(f"\n2. TRADES: {n} on {len(tn)} test nights")
if n >= 3:
    rng = np.random.default_rng(7); bm = np.array([rng.choice(x, n).mean() for _ in range(10000)])
    p = float((bm <= 0).mean()); wo2 = float(np.sort(x)[:-2].mean())
    h1, h2 = tr_[tr_.night < half].ror.mean(), tr_[tr_.night >= half].ror.mean()
    print(f"   mean {x.mean():+.2f}% median {np.median(x):+.2f}% sd {x.std(ddof=1):.1f} t {x.mean() / (x.std(ddof=1) / math.sqrt(n)):.2f} win {(x > 0).mean() * 100:.0f}%")
    print(f"   bootstrap P(mean<=0) {p:.4f}, 95% {np.quantile(bm, .025):+.2f} .. {np.quantile(bm, .975):+.2f}; without best 2 {wo2:+.2f}%; halves {h1:+.2f}% / {h2:+.2f}%")
    print(f"   one contract: total ${tr_.pnl.sum():+.0f}, mean cost ${tr_.cost.mean():.0f}; calls {int((tr_.right == 'C').sum())} puts {int((tr_.right == 'P').sum())}")
    nightly = np.zeros(len(tn)); nightly[:n] = x
    print(f"   nightly Sharpe with zeros: {nightly.mean() / nightly.std(ddof=1) * math.sqrt(252):.2f}")
    if n < 30:
        v = "INVALID (fewer than 30 trades)"
    elif x.mean() <= 0:
        v = "FAIL"
    elif p < 0.05 and wo2 > 0 and h1 > 0 and h2 > 0 and tr_.pnl.sum() > 0 and rho(oos) > 0 and p_rho < 0.05:
        v = "PASS"
    else:
        v = "INCONCLUSIVE"
    print("\nVERDICT:", v)
else:
    print("\nVERDICT: INVALID (fewer than 30 trades)")
