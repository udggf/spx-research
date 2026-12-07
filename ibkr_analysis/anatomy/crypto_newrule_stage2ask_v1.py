"""PREREG_2026-12-07_crypto-newrule-model-v2-twostage_v1.md, Amendment 3 (train2 ~/mm/crypto1s): stage 2 on real asks, leave one week out."""
import json
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from crypto_newrule_wf_v1 import D, fee

B = pd.DataFrame(json.load(open(f"{D}/books_oldrule_rich_v1.json")))
J = pd.read_parquet(f"{D}/wf_s1base_preds.parquet", columns=["coin", "t0", "p", "H60"]).merge(B, on=["coin", "t0"])
s = np.where(J.p >= .5, 1, -1); pick = lambda a, b: np.where(s > 0, J[a], J[b]).astype(float); lg = lambda x: np.log(x / (1 - x))  # noqa: E731
J = J.assign(ps=np.maximum(J.p, 1 - J.p), ask=pick("ask_up", "ask_dn"), bid=pick("bid_up", "bid_dn"), asz=pick("asz_up", "asz_dn"), win=((J.up_actual == 1) == (s > 0)).astype(int),
             over=J.ask_up.astype(float) + J.ask_dn.astype(float) - 1, al=J.H60 * s, wk=pd.cut(J.t0, [0, 1795305600, 1795910400, 2e9], labels=["w1", "w2", "w3"]).astype(str))
J = J.dropna(subset=["ask", "bid", "asz", "over"]); J = J[(J.ask > 0.02) & (J.ask < 0.98)].reset_index(drop=True)
J["lp"] = lg(J.ps); J["la"] = lg(J.ask); J["spread"] = J.ask - J.bid; J["lsz"] = np.log(np.maximum(J.ask * J.asz, 1)); F = ["lp", "la", "spread", "over", "lsz", "al"]
J["p2"] = np.nan
for w in ("w1", "w2", "w3"):
    tr, te = J[J.wk != w], J[J.wk == w]; mu, sd = tr[F].mean(), tr[F].std()
    m = LogisticRegression(C=1.0, max_iter=500).fit((tr[F] - mu) / sd, tr.win); J.loc[te.index, "p2"] = m.predict_proba((te[F] - mu) / sd)[:, 1]
    print(w, "held out; coefficients (standardised):", dict(zip(F, np.round(m.coef_[0], 3))), "intercept", round(float(m.intercept_[0]), 3))
J["ret"] = J.win / (J.ask + fee(J.ask)) - 1; h = J.ask + fee(J.ask)
ll = lambda p: -np.mean(J.win * np.log(p) + (1 - J.win) * np.log(1 - p))  # noqa: E731
print(f"rows {len(J)}; logloss: ask alone {ll(J.ask.clip(.02, .98)):.5f}, S1-base chance {ll(J.ps):.5f}, stage 2 (held out) {ll(J.p2):.5f}")
f = lambda t: f"n {len(t)} win {t.win.mean():.3f} ask {t.ask.mean():.3f} ret {t.ret.mean():+.3f} (t {t.ret.mean() / t.ret.std() * np.sqrt(len(t)):.2f}) weeks " + \
    str({k: round(float(g.ret.mean()), 3) for k, g in t.groupby("wk")}) if len(t) > 5 else f"n {len(t)}"  # noqa: E731
print("S1   p_side >= ask + fee + 0.03:", f(J[J.ps >= h + 0.03]))
for mg in (0.02, 0.03, 0.04): print(f"S2   stage 2 >= ask + fee + {mg}:", f(J[J.p2 >= h + mg]))
print("GATE S1 and stage 2 >= ask + fee:", f(J[(J.ps >= h + 0.03) & (J.p2 >= h)]))
print("S1 trades the gate drops:", f(J[(J.ps >= h + 0.03) & (J.p2 < h)]))
