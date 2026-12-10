"""PREREG_2026-12-07_crypto-newrule-model-v2-twostage_v1.md, Amendment 2 (train2 ~/mm/crypto1s): price development trades at recorded t0-5 s asks.
  python crypto_newrule_askfit_v1.py s1base"""
import json, sys
import numpy as np
import pandas as pd
from crypto_newrule_wf_v1 import D, price_of, fee, summ

v = sys.argv[1]
W = pd.read_parquet(f"{D}/wf_{v}_preds.parquet"); B = pd.DataFrame(json.load(open(f"{D}/books_oldrule_t05_v1.json")))
J = W.merge(B, on=["coin", "t0"]); rows = []
for sd, col in ((1, "ask_up"), (-1, "ask_dn")):
    tb, _ = price_of(J.H60.values * sd); q = (J.p.values if sd > 0 else 1 - J.p.values) - 0.5
    rows.append(pd.DataFrame(dict(ask=J[col].astype(float), tab=tb, q=q, hz=J.H60.values * sd / np.maximum(J.rv60.values, 0.5), l5=J.last5.values * sd)))
F = pd.concat(rows).dropna()
A = np.c_[np.ones(len(F)), F.tab, F.q]; co, *_ = np.linalg.lstsq(A, F.ask, rcond=None); res = F.ask - A @ co
A2 = np.c_[A, F.hz, F.l5]; co2, *_ = np.linalg.lstsq(A2, F.ask, rcond=None); res2 = F.ask - A2 @ co2
print(f"{v}: real-ask fit on {len(F)} side-asks ({len(J)} windows): ask = {co[0]:.4f} + {co[1]:.4f} * table + {co[2]:.4f} * (p_side - 0.5); resid sd {res.std():.4f}")
print(f"  diagnostic with H60/rv60 and last5: {np.round(co2, 4)}; resid sd {res2.std():.4f}")
json.dump(dict(a=co[0], b=co[1], c=co[2], n=len(F)), open(f"{D}/askfit_{v}_oldrule_v1.json", "w"))
s = np.where(W.p >= 0.5, 1, -1); ps = np.maximum(W.p, 1 - W.p).values; tab, _ = price_of(W.H60.values * s)
price = co[0] + co[1] * tab + co[2] * (ps - 0.5); win = ((W.up == 1) == (s > 0)).astype(int)
X = W.assign(price=price, win=win, ret=win / (price + fee(price)) - 1); days = X.t0.nunique() / 96
for mg in (0.03, 0.05):
    t = X[ps >= price + fee(price) + mg]; print(f"  dev at the real-ask fit, margin {mg}:", summ(t, days), "avg price", round(float(t.price.mean()), 4) if len(t) else None)
t = X[ps >= price + fee(price) + 0.05]
if len(t): print("  margin 0.05 by vol tercile:", t.groupby(pd.qcut(X.rv60, 3, labels=["low", "mid", "high"]).loc[t.index], observed=True).ret.agg(["size", "mean"]).round(4).to_dict("index"))
# direct check: the recorded ask itself on the 3,416 windows
sj = np.where(J.p >= 0.5, 1, -1); pj = np.maximum(J.p, 1 - J.p).values; ask = np.where(sj > 0, J.ask_up, J.ask_dn).astype(float); wj = ((J.up == 1) == (sj > 0)).astype(int)
Y = J.assign(ask=ask, win=wj, ret=wj / (ask + fee(ask)) - 1); dj = Y.t0.nunique() / 96
for mg in (0.0, 0.03, 0.05):
    t = Y[np.isfinite(ask) & (pj >= ask + fee(ask) + mg)]; print(f"  DIRECT at the recorded ask, margin {mg}:", summ(t, dj), "avg ask", round(float(t.ask.mean()), 4) if len(t) else None)
