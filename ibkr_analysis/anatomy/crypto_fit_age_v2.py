"""PREREG_2026-12-08_crypto-fit-age_v1.md ADDENDUM: fit age on the LIVE S1-base recipe (2023 - 2024 + development months, age weights), variants
M12 (filed) / W12 (weekly refit) / M6 / M24 / M0. Scored on Mar - Oct 2026 and alone at the recorded asks 16 Nov - 4 Dec. train2 ~/mm/crypto1s."""
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import log_loss, roc_auc_score
from crypto_newrule_wf2_v1 import load, MON

PARAMS = dict(objective="binary:logistic", eta=0.05, max_depth=4, min_child_weight=500, subsample=0.7, colsample_bytree=0.7, nthread=4, seed=0, eval_metric="logloss")
BASE, H, P = load("s1base")
X = pd.read_parquet("realask_solxrp_rows_v2.parquet"); X["month"] = pd.to_datetime(X.t0, unit="s").dt.strftime("%Y-%m")
months = sorted(P.month.unique()); TEST_M = [m for m in months if "2026-03" <= m <= "2026-12"]
T0 = 1772323200; P["week"] = (P.t0 - T0) // (7 * 86400); X["week"] = (X.t0 - T0) // (7 * 86400)


def fit(tr, t_ref, half):
    w = None if half is None else 0.5 ** (((t_ref - tr.t0.values) / MON) / half)
    return xgb.train(PARAMS, xgb.DMatrix(tr[BASE], label=tr.up, weight=w), 300)


preds = {k: [] for k in ("M12", "M6", "M24", "M0", "W12")}
for m in TEST_M:
    te = P[P.month == m]; tr = pd.concat([H, P[P.month < m]]); tm = te.t0.min()
    for k, half in (("M12", 12), ("M6", 6), ("M24", 24), ("M0", None)):
        b = fit(tr, tm, half)
        for d in (te, X[X.month == m]):
            if len(d): preds[k].append(d[["coin", "t0"]].assign(p=b.predict(xgb.DMatrix(d[BASE]))))
    print(m, len(tr), flush=True)
for w in sorted(P.week[P.week >= 0].unique()):
    te = P[P.week == w]; tr = pd.concat([H, P[P.t0 < te.t0.min()]]); b = fit(tr, te.t0.min(), 12)
    for d in (te, X[X.week == w]):
        if len(d): preds["W12"].append(d[["coin", "t0"]].assign(p=b.predict(xgb.DMatrix(d[BASE]))))
PR = None
for k, v in preds.items():
    d = pd.concat(v, ignore_index=True).rename(columns={"p": k}); PR = d if PR is None else PR.merge(d, on=["coin", "t0"], how="outer")
PR.to_parquet("fit_age_preds_v2.parquet")
filed = pd.read_parquet("wf_s1base_preds.parquet", columns=["coin", "t0", "p"])
C = P[(P.month >= "2026-03") & (P.month <= "2026-10")][["coin", "t0", "up"]].merge(PR, on=["coin", "t0"]).merge(filed, on=["coin", "t0"])
y = C.up.values; day = (C.t0 // 86400).values
print(f"== 1. Mar - Oct 2026: {len(C)} windows; M12 against the filed S1-base: correlation {np.corrcoef(C.M12, C.p)[0, 1]:.4f}, filed AUC {roc_auc_score(y, C.p):.4f}")
rng = np.random.default_rng(0); ud = np.unique(day); idx = {d: np.where(day == d)[0] for d in ud}
draws = [np.concatenate([idx[d] for d in rng.choice(ud, len(ud))]) for _ in range(2000)]
b0 = [roc_auc_score(y[ix], C.M12.values[ix]) for ix in draws]; res = {}
for k in preds:
    p = C[k].values; a = roc_auc_score(y, p); diff = [roc_auc_score(y[ix], p[ix]) - b for ix, b in zip(draws, b0)] if k != "M12" else [0.0]
    lo, hi = np.percentile(diff, [2.5, 97.5]); res[k] = (a, lo, hi)
    print(f"  {k}: log loss {log_loss(y, np.clip(p, 1e-4, 1 - 1e-4)):.5f}, AUC {a:.4f}" + ("" if k == "M12" else f", AUC - M12 {a - res['M12'][0]:+.4f} [{lo:+.4f}, {hi:+.4f}]"))
ld = {}; exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0], ld)   # noqa: S102
J = ld["J"].merge(PR, on=["coin", "t0"], how="left").dropna(subset=["up_actual"]).reset_index(drop=True)
f07 = lambda a: 0.07 * a * (1 - a)  # noqa: E731
print(f"== 2. alone at the recorded asks, 16 Nov - 4 Dec, {len(J)} coin-windows (p1 = the filed S1-base)")
out = {}
for k in ["p1"] + list(preds):
    p = J[k].values; up = p >= .5; ps = np.maximum(p, 1 - p); ask = np.where(up, J.ask_up, J.ask_dn).astype(float)
    take = np.isfinite(p) & np.isfinite(ask) & (ask > 0) & (ps >= ask + f07(ask) + 0.03 - 1e-9)
    won = ((J.up_actual.values == 1) == up).astype(float); r = (won / (ask + f07(ask)) - 1)[take]
    out[k] = (take.sum(), won[take].mean(), r.mean(), r.mean() / r.std() * np.sqrt(take.sum()))
    print(f"  {k}: trades {out[k][0]}, won {out[k][1]:.1%}, {out[k][2]:+.1%} a trade, t {out[k][3]:.2f}")
prop = [k for k in preds if k != "M12" and res[k][1] > 0 and out[k][2] >= out["M12"][2]]
print("PROPOSED:", ", ".join(prop) if prop else "none")
