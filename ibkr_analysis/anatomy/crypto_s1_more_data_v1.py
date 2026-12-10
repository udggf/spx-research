"""PREREG_2026-12-10_crypto-s1-more-training-data_v1.md: the live S1-base recipe trained on more history (2021 - 2022 added; and a 24-month memory).
Walk-forward by month; scored on Mar - Oct 2026 and alone at the recorded asks 16 Nov - 4 Dec. train2 ~/mm/crypto1s. Same scoring code as
crypto_s1_plus_owner_rules_v1.py test(). Run once:  nice -n 10 ~/mm/venv/bin/python crypto_s1_more_data_v1.py"""
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import log_loss, roc_auc_score
from crypto_newrule_wf2_v1 import load, MON

PARAMS = dict(objective="binary:logistic", eta=0.05, max_depth=4, min_child_weight=500, subsample=0.7, colsample_bytree=0.7, nthread=4, seed=0, eval_metric="logloss")
BASE, H, P = load("s1base")
OLD = pd.concat([pd.read_parquet(f"panel_{y}_v1.parquet") for y in (2021, 2022)], ignore_index=True)
assert set(BASE + ["coin", "t0", "up"]) <= set(OLD.columns), "2021 - 22 panels lack an input"
assert OLD.t0.max() < H.t0.min(), "2021 - 22 must end before 2023"
HY = pd.concat([OLD[H.columns.intersection(OLD.columns)], H], ignore_index=True)
print(f"history rows: 2023 - 24 {len(H)}, 2021 - 24 {len(HY)} (2021 - 22 added {len(OLD)}); inputs present on 2021 - 22: {OLD[BASE].notna().all(axis=1).mean():.1%}")
X = pd.read_parquet("realask_solxrp_rows_v2.parquet"); X["month"] = pd.to_datetime(X.t0, unit="s").dt.strftime("%Y-%m")
VAR = {"S": (H, 12), "S+Y": (HY, 12), "S+Y24": (HY, 24)}
months = sorted(P.month.unique()); preds = {k: [] for k in VAR}
for m in [m for m in months if "2026-03" <= m <= "2026-12"]:
    te = P[P.month == m]; tm = te.t0.min()
    for k, (hist, hl) in VAR.items():
        tr = pd.concat([hist, P[P.month < m]]); w = 0.5 ** (((tm - tr.t0.values) / MON) / hl)
        b = xgb.train(PARAMS, xgb.DMatrix(tr[BASE], label=tr.up, weight=w), 300)
        for d in (te, X[X.month == m]):
            if len(d): preds[k].append(d[["coin", "t0"]].assign(p=b.predict(xgb.DMatrix(d[BASE]))))
    print(m, flush=True)
PR = None
for k, v in preds.items():
    d = pd.concat(v, ignore_index=True).rename(columns={"p": k}); PR = d if PR is None else PR.merge(d, on=["coin", "t0"], how="outer")
PR.to_parquet("s1more_preds_v1.parquet")
filed = pd.read_parquet("wf_s1base_preds.parquet", columns=["coin", "t0", "p"])
C = P[(P.month >= "2026-03") & (P.month <= "2026-10")][["coin", "t0", "up"]].merge(PR, on=["coin", "t0"]).merge(filed, on=["coin", "t0"]); y = C.up.values; day = (C.t0 // 86400).values
print(f"== 1. Mar - Oct 2026: {len(C)} windows; S against the filed S1-base: largest difference {np.abs(C.S - C.p).max():.2e}, filed AUC {roc_auc_score(y, C.p):.4f}")
rng = np.random.default_rng(0); ud = np.unique(day); idx = {d: np.where(day == d)[0] for d in ud}
draws = [np.concatenate([idx[d] for d in rng.choice(ud, len(ud))]) for _ in range(2000)]; b0 = [roc_auc_score(y[ix], C.S.values[ix]) for ix in draws]; res = {}
for k in VAR:
    p = C[k].values; a = roc_auc_score(y, p); diff = [roc_auc_score(y[ix], p[ix]) - b for ix, b in zip(draws, b0)] if k != "S" else [0.0]
    lo, hi = np.percentile(diff, [2.5, 97.5]); res[k] = (a, lo, hi)
    print(f"  {k}: log loss {log_loss(y, np.clip(p, 1e-4, 1 - 1e-4)):.5f}, AUC {a:.4f}" + ("" if k == "S" else f", AUC - S {a - res['S'][0]:+.4f} [{lo:+.4f}, {hi:+.4f}]"))
ld = {}; exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0], ld)   # noqa: S102
J = ld["J"].merge(PR, on=["coin", "t0"], how="left").dropna(subset=["up_actual"]).reset_index(drop=True); f07 = lambda a: 0.07 * a * (1 - a)  # noqa: E731
print(f"== 2. alone at the recorded asks, 16 Nov - 4 Dec, {len(J)} coin-windows"); out = {}
for k in ["p1"] + list(VAR):
    p = J[k].values; up = p >= .5; ps = np.maximum(p, 1 - p); ask = np.where(up, J.ask_up, J.ask_dn).astype(float)
    take = np.isfinite(p) & np.isfinite(ask) & (ask > 0) & (ps >= ask + f07(ask) + 0.03 - 1e-9)
    won = ((J.up_actual.values == 1) == up).astype(float); r = won / (ask + f07(ask)) - 1; alt = take & J.coin.isin(["SOL", "XRP"]).values
    out[k] = (won[take].mean(), r[take].mean(), won[alt].mean(), r[alt].mean())
    print(f"  {k}: trades {take.sum()}, won {won[take].mean():.1%}, {r[take].mean():+.1%} a trade, t {r[take].mean() / r[take].std() * np.sqrt(take.sum()):.2f} | "
          f"SOL + XRP: {alt.sum()} trades, won {won[alt].mean():.1%}, {r[alt].mean():+.1%}")
for k in VAR:
    if k == "S": continue
    ok = res[k][1] > 0 and all(out[k][j] >= out["S"][j] for j in range(4))
    print(f"  {k}: {'A BETTER S1 (snapshot, review, dry run, forward read, owner)' if ok else 'not a better S1'}")
