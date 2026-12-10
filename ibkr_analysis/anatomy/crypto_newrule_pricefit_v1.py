"""Amendment 1 to PREREG_2026-12-07_crypto-newrule-model-dev_v1.md (development data only): the H60-only price table under-prices the model's picks.
Fit the real open price (highest BUY print in [t0-10, t0+10)) of a side on the real new-rule windows (4 Dec 16:45 - 6 Dec 2026), from the table price of that
side and the model's probability for that side, then rescore the development walk-forward at the fitted price.   python crypto_newrule_pricefit_v1.py v1"""
import json, sys
import numpy as np
import pandas as pd
from crypto_newrule_wf_v1 import D, price_of, fee, book, summ

v = sys.argv[1]
W = pd.read_parquet(f"{D}/wf_{v}_preds.parquet")
RP = sys.argv[2] if len(sys.argv) > 2 else "realprice_newrule_dec_v1.json"  # alternative: realprice_newrule_dec_pre30_v1.json (prints in [t0-30, t0-3))
R = pd.DataFrame(json.load(open(f"{D}/{RP}")))
X = W.merge(R, on=["coin", "t0"]); rows = []
for s, col in ((1, "real_up"), (-1, "real_dn")):
    tab, _ = price_of(X.H60.values * s); ps = X.p.values if s > 0 else 1 - X.p.values
    rows.append(pd.DataFrame(dict(real=X[col].astype(float), tab=tab, q=ps - 0.5)))
F = pd.concat(rows).dropna()
A = np.c_[np.ones(len(F)), F.tab, F.q]; coef, *_ = np.linalg.lstsq(A, F.real, rcond=None)
res = F.real - A @ coef; se = np.sqrt(np.diag(np.linalg.inv(A.T @ A)) * res.var(ddof=3))
print(f"fit on {len(F)} real side-prices: real = {coef[0]:.4f} + {coef[1]:.4f} * table + {coef[2]:.4f} * (p_side - 0.5); se {np.round(se, 4)}; resid sd {res.std():.4f}")
json.dump(dict(a=coef[0], b=coef[1], c=coef[2], n=len(F)), open(f"{D}/pricefit_{v}_{RP[:-5]}.json", "w"))
fit = lambda tab, q: coef[0] + coef[1] * tab + coef[2] * q  # noqa: E731
side = np.where(W.p >= 0.5, 1, -1); ps = np.maximum(W.p, 1 - W.p).values; days = W.t0.nunique() / 96
tab, _ = price_of(W.H60.values * side); pf = fit(tab, ps - 0.5)
for mg in (0, 0.01, 0.02, 0.03, 0.05):
    t = book(W, side, ps >= pf + fee(pf) + mg); t["price"] = fit(t.price.values, np.maximum(t.p, 1 - t.p).values - 0.5)
    t["ret"] = t.win / (t.price + fee(t.price)) - 1
    print(f"fitted price, margin {mg}:", summ(t, days), "avg price", round(t.price.mean(), 4))
