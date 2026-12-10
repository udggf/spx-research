"""PREREG_2026-12-07_crypto-newrule-model-v2-twostage_v1.md, Amendment 1: mechanics + lean (M1), learned scorecard blend (M2), calibration (M3).
train2 ~/mm/crypto1s:  python crypto_newrule_mech_v1.py [base|flow]   (input set; flow only if S1-flow beat S1-base)
Walk-forward as crypto_newrule_wf2_v1.py; scored at the decision-time price refit per design (Amendment 3 of the v1 prereg) with each design's gate."""
import json, sys
import numpy as np
import pandas as pd
import xgboost as xgb
from crypto_newrule_wf_v1 import D, BASE, PARAMS, price_of, fee, summ
from crypto_newrule_wf2_v1 import load, weights

inp = sys.argv[1] if len(sys.argv) > 1 else "base"
feats, H, P = load({"base": "s1base", "flow": "s1flow"}[inp])
for X in (H, P):
    X["s_rem"] = np.maximum(X.rv60, 0.5) * np.sqrt(14 + 1 / 3); X["z0"] = (55 / 60) * X.H60 / X.s_rem; X["zf"] = X.move_end / X.s_rem
F = feats + ["z0"]; lg = lambda p: np.log(p / (1 - p))  # noqa: E731
P1 = dict(PARAMS); P2 = dict(PARAMS, max_depth=1); PR = dict(PARAMS, objective="reg:pseudohubererror", eval_metric="mphe")
out = []
for m in sorted(P.month.unique())[3:]:
    te = P[P.month == m].copy(); tr = pd.concat([H, P[P.month < m]]); w = weights(tr.t0.values, te.t0.min())
    zs = np.sort(tr.zf.dropna().values)
    pm = lambda z: np.clip(1 - np.searchsorted(zs, -z.values, side="right") / len(zs), 0.02, 0.98)  # noqa: E731  P(zf > -z0)
    btr, bte = lg(pm(tr.z0)), lg(pm(te.z0))
    m1 = xgb.train(P1, xgb.DMatrix(tr[F], label=tr.up, weight=w, base_margin=btr), 300)
    sc = xgb.train(P2, xgb.DMatrix(tr[F], label=tr.up, weight=w, base_margin=btr), 300)
    ok = tr.zf.notna(); rg = xgb.train(PR, xgb.DMatrix(tr[F][ok], label=tr.zf[ok], weight=w[ok.values]), 300)
    te["p_mech"] = pm(te.z0); te["p_m1"] = m1.predict(xgb.DMatrix(te[F], base_margin=bte)); te["p_sc"] = sc.predict(xgb.DMatrix(te[F], base_margin=bte))
    te["yhat"] = rg.predict(xgb.DMatrix(te[F])); out.append(te); print(m, flush=True)
W = pd.concat(out, ignore_index=True)
W["p_m2"] = 1 / (1 + np.exp(-(0.5 * lg(W.p_m1) + 0.5 * lg(W.p_sc))))
W.to_parquet(f"{D}/wf_mech_{inp}_preds.parquet")
R = pd.DataFrame(json.load(open(f"{D}/realprice_newrule_dec_pre30_v1.json")))


def score(name, pcol, gate=None, extra_price=False):
    X = W.assign(p=W[pcol]); s = np.where(X.p >= 0.5, 1, -1); ps = np.maximum(X.p, 1 - X.p).values; tab, _ = price_of(X.H60.values * s)
    # decision-time price refit for this design on the 4 - 6 Dec real prints
    J = X.merge(R, on=["coin", "t0"]); rows = []
    for sd, col in ((1, "real_up"), (-1, "real_dn")):
        tb, _ = price_of(J.H60.values * sd); q = (J.p.values if sd > 0 else 1 - J.p.values) - 0.5
        rows.append(pd.DataFrame(dict(real=J[col].astype(float), tab=tb, q=q, hz=np.abs(J.H60.values) / J.rv60.values * np.sign(J.H60.values) * sd)))
    Fd = pd.concat(rows).dropna(); A = np.c_[np.ones(len(Fd)), Fd.tab, Fd.q] if not extra_price else np.c_[np.ones(len(Fd)), Fd.tab, Fd.q, Fd.hz]
    co, *_ = np.linalg.lstsq(A, Fd.real, rcond=None)
    hz = np.abs(X.H60.values) / X.rv60.values * np.sign(X.H60.values) * s
    price = co[0] + co[1] * tab + co[2] * (ps - 0.5) + (co[3] * hz if extra_price else 0)
    X = X.assign(price=price, ret=((X.up == 1) == (s > 0)) / (price + fee(price)) - 1, win=((X.up == 1) == (s > 0)).astype(int))
    g = np.ones(len(X), bool) if gate is None else gate(X, s)
    days = X.t0.nunique() / 96; ll = -np.mean(X.up * np.log(X.p) + (1 - X.up) * np.log(1 - X.p))
    print(f"\n{name}: logloss {ll:.5f}; price fit {np.round(co, 4)}")
    for mg in (0.03, 0.05):
        t = X[(ps >= price + fee(price) + mg) & g]; print(f"  margin {mg}:", summ(t, days))
    t = X[(ps >= price + fee(price) + 0.05) & g]
    if len(t): print("  margin 0.05 by vol tercile (dev rv60 cuts):", t.groupby(pd.qcut(X.rv60, 3, labels=["low", "mid", "high"]).loc[t.index], observed=True).ret.agg(["size", "mean"]).round(4).to_dict("index"))


score("p_mech alone (no lean)", "p_mech")
score("M1a classifier only (no gate)", "p_m1")
score("M1 mechanics + lean (gate: predicted end move leans the trade's way)", "p_m1", gate=lambda X, s: X.yhat.values * s > 0)
score("M2 scorecard blend (gate: scorecard lean points agree)", "p_m2", gate=lambda X, s: (np.log(X.p_sc / (1 - X.p_sc)) - np.log(X.p_mech / (1 - X.p_mech))).values * s > 0)
score("DIAGNOSTIC: M1 with |H|/vol in the price fit", "p_m1", gate=lambda X, s: X.yhat.values * s > 0, extra_price=True)
