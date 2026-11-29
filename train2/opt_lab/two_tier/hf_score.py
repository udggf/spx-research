"""Score the 2022-2024 pipeline output against PREREG_2026-11-18_hf-2022-2024.md. Test 1: frozen model. Test 2: walk-forward refit."""
import math
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import RobustScaler

HERE = Path(__file__).parent
FEATS = ["is_rev", "is_mom", "signed_ret_5m", "signed_ret_15m", "signed_ret_30m", "iv_rv_ratio", "ma_align", "macd_align"]
ev = pd.concat([pd.read_csv(HERE / f"hf_events_{y}.csv") for y in (2022, 2023, 2024)], ignore_index=True)
en = pd.concat([pd.read_csv(HERE / f"hf_entries_{y}.csv") for y in (2022, 2023, 2024)], ignore_index=True)
assert ev.night.max() <= "2024-12-31" and en.night.max() <= "2024-12-31"
days = {y: sorted(ev[ev.night.str.startswith(str(y))].night.unique()) for y in (2022, 2023, 2024)}
NIGHTS = {2022: 170, 2023: 250, 2024: 252}
print("events:", len(ev), {y: int(ev.night.str.startswith(str(y)).sum()) for y in NIGHTS}, "| per option day:", {y: round(ev.night.str.startswith(str(y)).sum() / NIGHTS[y], 1) for y in NIGHTS})
print("events with a score:", int(ev.score.notna().sum()), "| priced:", int(ev.ror.notna().sum()), "| frozen-model score quartiles:", ev.score.quantile([.25, .5, .75, .9]).round(4).to_dict(), "| share >= 0.4259:", round(float((ev.score >= 0.4259).mean()) * 100, 1), "%")
allp = ev.dropna(subset=["ror_call", "ror_put"])
print(f"all candidate minutes, blind: call {allp.ror_call.mean():+.2f}%, put {allp.ror_put.mean():+.2f}%; candidates' own side {ev.ror.mean():+.2f}%")


def report(name, tr, years=(2023, 2024), verdict=True):
    tr = tr[tr.night.str[:4].astype(int).isin(years)]
    n_ent = len(tr); p = tr.dropna(subset=["ror"]); x = p.ror.to_numpy(); n = len(x)
    nn = sum(NIGHTS[y] for y in years)
    print(f"\n--- {name} | {years} | entries {n_ent} on {nn} option days, priced {n}, unpriced {n_ent - n} ---")
    if n < 5:
        print("too few trades"); return
    rng = np.random.default_rng(7); bm = np.array([rng.choice(x, n).mean() for _ in range(10000)]); pv = float((bm <= 0).mean())
    wo2 = float(np.sort(x)[:-2].mean()); nightly = np.zeros(nn); nightly[:n] = x
    print(f"calls {int((p.right == 'C').sum())} puts {int((p.right == 'P').sum())} | win {(x > 0).mean() * 100:.0f}% | mean {x.mean():+.2f}% median {np.median(x):+.2f}% sd {x.std(ddof=1):.1f} t {x.mean() / (x.std(ddof=1) / math.sqrt(n)):+.2f}")
    print(f"sum of returns {x.sum():+.0f}% | without best 2 {wo2:+.2f}% | bootstrap P(mean<=0) {pv:.4f}, 95% {np.quantile(bm, .025):+.2f} .. {np.quantile(bm, .975):+.2f}")
    if "pnl" in p:
        print(f"one contract: total ${p.pnl.sum():+,.0f}, mean ${p.pnl.mean():+.1f}, mean cost ${p.cost.mean():.0f}")
    print(f"nightly Sharpe with zeros {nightly.mean() / nightly.std(ddof=1) * math.sqrt(252):+.2f} | same minutes: always call {p.ror_call.mean():+.2f}%, always put {p.ror_put.mean():+.2f}%")
    by = {y: (round(p[p.night.str.startswith(str(y))].ror.mean(), 2), int(p.night.str.startswith(str(y)).sum())) for y in years}
    print("by year (mean %, trades):", by)
    if verdict:
        unp = (n_ent - n) / max(1, n_ent)
        if n < 100 or unp > 0.03:
            v = "INVALID"
        elif x.mean() <= 0:
            v = "FAIL"
        elif pv < 0.05 and wo2 > 0 and all(m > 0 for m, _ in by.values()) and ("pnl" not in p or p.pnl.sum() > 0):
            v = "PASS"
        else:
            v = "INCONCLUSIVE"
        print("VERDICT:", v)


print("\n================ TEST 1: FROZEN MODEL (rule's own entries) ================")
report("frozen System B", en)
report("frozen System B, 2022 (reported only)", en, years=(2022,), verdict=False)


def fit_score(Xtr, ybin, yreg, Xte):
    sc = RobustScaler(); Xs, Xt = sc.fit_transform(Xtr), None
    Xt = sc.transform(Xte)
    m1 = Ridge(alpha=80.0, random_state=42).fit(Xs, yreg)
    m2 = LogisticRegression(C=0.08, max_iter=500, random_state=42).fit(Xs, ybin)
    m3 = HistGradientBoostingClassifier(max_depth=2, max_leaf_nodes=5, min_samples_leaf=max(15, len(Xtr) // 12), l2_regularization=20.0, learning_rate=0.03, max_iter=80, random_state=42).fit(Xtr, ybin)
    m4 = xgb.XGBClassifier(n_estimators=80, max_depth=2, min_child_weight=max(15, len(Xtr) // 12), learning_rate=0.03, subsample=0.75, colsample_bytree=0.8,
                           reg_alpha=4.0, reg_lambda=10.0, eval_metric="logloss", random_state=42, n_jobs=1).fit(Xtr, ybin)
    return 0.30 * m2.predict_proba(Xt)[:, 1] + 0.25 * m3.predict_proba(Xte)[:, 1] + 0.20 * m4.predict_proba(Xte)[:, 1] + 0.25 * (1 / (1 + np.exp(-m1.predict(Xt) / 15.0)))


print("\n================ TEST 2: WALK-FORWARD REFIT ================")
d = ev.dropna(subset=FEATS + ["ror"]).copy(); d["yr"] = d.night.str[:4].astype(int)
trades = []
for test_y in (2023, 2024):
    tr = d[d.yr < test_y]; te = d[d.yr == test_y].copy()
    X, yb, yr_ = tr[FEATS].to_numpy(float), (tr.ror > 5).astype(int).to_numpy(), np.clip(tr.ror.to_numpy(float), -60, 120)
    oof = np.zeros(len(tr))
    for a, b in GroupKFold(5).split(X, groups=tr.night):
        oof[b] = fit_score(X[a], yb[a], yr_[a], X[b])
    thr = float(np.quantile(oof, 0.75)); te["s2"] = fit_score(X, yb, yr_, te[FEATS].to_numpy(float))
    rho = te[["s2", "ror"]].corr(method="spearman").iloc[0, 1]
    print(f"fold test {test_y}: train events {len(tr)} on {tr.night.nunique()} nights, threshold {thr:.4f}, test events {len(te)}, share above {float((te.s2 >= thr).mean()) * 100:.1f}%, rank correlation score vs return {rho:+.4f}")
    pick = te[te.s2 >= thr].sort_values(["night", "time_et", "s2"], ascending=[True, True, False]).groupby("night").first().reset_index()
    pick["cost"] = (pick.c_in + 0.01) * 100 + 0.65; pick["pnl"] = pick.ror / 100 * pick.cost
    trades.append(pick)
t2 = pd.concat(trades, ignore_index=True); t2.to_csv(HERE / "hf_test2_trades.csv", index=False)
report("walk-forward refit", t2)
fz = ev.dropna(subset=["score", "ror"]); fz = fz[fz.night >= "2023"]
print(f"\nfrozen model, rank correlation of score with return over all {len(fz)} priced 2023-2024 candidates: {fz[['score', 'ror']].corr(method='spearman').iloc[0, 1]:+.4f}")
