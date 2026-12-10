"""PREREG_2026-12-08_crypto-fit-age_v1.md: S1-base refitted on different fit data (E_m, E_w, S3, S6, R3, R6, R12); scored on the unseen Mar - Oct 2026
and alone at the recorded asks 16 Nov - 4 Dec. train2 ~/mm/crypto1s. Only the fit data changes."""
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import log_loss, roc_auc_score

BASE = ["H30", "H60", "H90", "late_share", "last5", "range60", "r1m", "r3m", "r5m", "r15m", "r60m", "r240m", "rsi14", "rv60", "vratio",
        "taker5", "taker15", "x_H60", "x_r5m", "hour", "wday", "is_eth"]
PARAMS = dict(objective="binary:logistic", eta=0.05, max_depth=4, min_child_weight=500, subsample=0.7, colsample_bytree=0.7, nthread=4, seed=0, eval_metric="logloss")
P = pd.read_parquet("panel_dev_v1.parquet"); assert P.t0.min() >= 1735689600
X = pd.read_parquet("realask_solxrp_rows_v2.parquet")                                   # SOL / XRP rows of 16 Nov - 4 Dec (inputs only; never fitted on)
months = sorted(P.month.unique()); mi = {m: i for i, m in enumerate(months)}
TEST_M = [m for m in months if "2026-03" <= m <= "2026-12"]
T0 = 1772323200                                                                          # 1 Mar 2026 00:00 UTC
P["week"] = (P.t0 - T0) // (7 * 86400); X["week"] = (X.t0 - T0) // (7 * 86400)
X["month"] = pd.to_datetime(X.t0, unit="s").dt.strftime("%Y-%m")


def fit(tr):
    return xgb.train(PARAMS, xgb.DMatrix(tr[BASE], label=tr.up), 300)


def pred(b, df): return b.predict(xgb.DMatrix(df[BASE]))


preds = {k: [] for k in ("E_m", "S3", "S6", "R3", "R6", "R12", "E_w")}
for m in TEST_M:
    i = mi[m]; te = [P[P.month == m], X[X.month == m]]
    sets = {"E_m": P[P.month < m], "S3": P[P.month < months[i - 3]], "S6": P[P.month < months[i - 6]],
            "R3": P[(P.month >= months[i - 3]) & (P.month < m)], "R6": P[(P.month >= months[i - 6]) & (P.month < m)], "R12": P[(P.month >= months[i - 12]) & (P.month < m)]}
    for k, tr in sets.items():
        b = fit(tr)
        for d in te:
            if len(d): preds[k].append(d[["coin", "t0"]].assign(p=pred(b, d)))
    print(m, {k: len(v) for k, v in sets.items()}, flush=True)
for w in sorted(P.week[P.week >= 0].unique()):
    b = fit(P[P.week < w]) if w > 0 else fit(P[P.t0 < T0])
    for d in (P[P.week == w], X[X.week == w]):
        if len(d): preds["E_w"].append(d[["coin", "t0"]].assign(p=pred(b, d)))
PR = None
for k, v in preds.items():
    d = pd.concat(v, ignore_index=True).rename(columns={"p": k}); PR = d if PR is None else PR.merge(d, on=["coin", "t0"], how="outer")
PR.to_parquet("fit_age_preds_v1.parquet")

# ---- 1. unseen Mar - Oct 2026
C = P[(P.month >= "2026-03") & (P.month <= "2026-10")][["coin", "t0", "up"]].merge(PR, on=["coin", "t0"]); y = C.up.values; day = (C.t0 // 86400).values
print(f"== 1. Mar - Oct 2026: {len(C)} windows")
rng = np.random.default_rng(0); ud = np.unique(day); idx = {d: np.where(day == d)[0] for d in ud}
draws = [np.concatenate([idx[d] for d in rng.choice(ud, len(ud))]) for _ in range(2000)]
base_auc = [roc_auc_score(y[ix], C.E_m.values[ix]) for ix in draws]
res = {}
for k in preds:
    p = C[k].values; a = roc_auc_score(y, p); diff = [roc_auc_score(y[ix], p[ix]) - b0 for ix, b0 in zip(draws, base_auc)] if k != "E_m" else [0.0]
    lo, hi = np.percentile(diff, [2.5, 97.5]); res[k] = (a, lo, hi)
    print(f"  {k}: log loss {log_loss(y, np.clip(p, 1e-4, 1 - 1e-4)):.5f}, AUC {a:.4f}" + ("" if k == "E_m" else f", AUC - E_m {a - res['E_m'][0]:+.4f} [{lo:+.4f}, {hi:+.4f}]"))

# ---- 2. alone at the recorded asks, 16 Nov - 4 Dec, four coins, actual settlement
ld = {}; exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0], ld)   # noqa: S102
J = ld["J"].merge(PR, on=["coin", "t0"], how="left").dropna(subset=["up_actual"]).reset_index(drop=True)
f07 = lambda a: 0.07 * a * (1 - a)  # noqa: E731
print(f"== 2. alone at the recorded asks, 16 Nov - 4 Dec, {len(J)} coin-windows (p1 = the filed walk-forward S1-base)")
out = {}
for k in ["p1"] + list(preds):
    p = J[k].values; up = p >= .5; ps = np.maximum(p, 1 - p); ask = np.where(up, J.ask_up, J.ask_dn).astype(float)
    take = np.isfinite(p) & np.isfinite(ask) & (ask > 0) & (ps >= ask + f07(ask) + 0.03 - 1e-9)
    won = ((J.up_actual.values == 1) == up).astype(float); r = (won / (ask + f07(ask)) - 1)[take]
    out[k] = (take.sum(), won[take].mean(), r.mean(), r.mean() / r.std() * np.sqrt(take.sum()))
    print(f"  {k}: trades {out[k][0]}, won {out[k][1]:.1%}, {out[k][2]:+.1%} a trade, t {out[k][3]:.2f}")
for k in preds:
    if k == "E_m": continue
    a, lo, hi = res[k]
    if lo > 0 and out[k][2] >= out["E_m"][2]: print(f"PROPOSED: {k}")
print("staleness hurts: " + ("SHOWN" if res["S3"][2] < 0 or res["S6"][2] < 0 else "not shown"))
