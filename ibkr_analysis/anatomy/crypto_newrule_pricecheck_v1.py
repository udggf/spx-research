"""Development check for PREREG_2026-12-07_crypto-newrule-model-dev_v1.md: does the price table (binned by H60 alignment only) under-price the windows
the model picks? On the real new-rule windows (4 Dec 16:45 - 6 Dec 2026, development data), compare the real open price (highest BUY print in [t0-10, t0+10))
of the side the model buys with the table price of the same trade.   python crypto_newrule_pricecheck_v1.py v1"""
import json, os, sys
import numpy as np
import pandas as pd
from crypto_newrule_wf_v1 import D, price_of, fee

v = sys.argv[1]
W = pd.read_parquet(f"{D}/wf_{v}_preds.parquet")
R = pd.DataFrame(json.load(open(f"{D}/realprice_newrule_dec_v1.json")))
X = W.merge(R, on=["coin", "t0"])
side = np.where(X.p >= 0.5, 1, -1); ps = np.maximum(X.p, 1 - X.p).values
tab, _ = price_of(X.H60.values * side); real = np.where(side > 0, X.real_up, X.real_dn).astype(float)
print("joined windows", len(X), "rebuilt outcome = real settlement", (X.up == X.settled_up).mean().round(4))
for name, take in [("all windows, model side", np.ones(len(X), bool))] + [(f"model margin {mg}", ps >= tab + fee(tab) + mg) for mg in (0, 0.02, 0.03, 0.05)]:
    k = take & np.isfinite(real)
    win = ((X.settled_up == 1) == (side > 0))[k].astype(int)
    rr = lambda p: (win / (p + fee(p)) - 1).mean()  # noqa: E731
    print(f"{name}: n {k.sum()}, table price {tab[k].mean():.4f}, real price {real[k].mean():.4f}, gap {np.mean(real[k] - tab[k]):+.4f}, "
          f"win {win.mean():.3f}, mean/$1 at table {rr(tab[k]):+.4f}, at real {rr(real[k]):+.4f}")
