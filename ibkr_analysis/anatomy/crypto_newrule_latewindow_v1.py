"""PREREG_2026-12-07_crypto-newrule-late-window_v1.md, step 1 (train2 ~/mm/crypto1s): late-window taker BUY prints against actual settlements.
  python crypto_newrule_latewindow_v1.py prints_dev_dec4_6_v1.json [new|all]     (new: new-wording windows only)"""
import json, sys
import numpy as np
import pandas as pd
from crypto_newrule_wf_v1 import D, fee

W = [w for w in json.load(open(f"{D}/{sys.argv[1]}")) if "err" not in w]
if len(sys.argv) > 2 and sys.argv[2] == "new": W = [w for w in W if w.get("new_wording")]
rows = []
for w in W:
    for ti, tk, sd, p, sz in w["prints"]:
        s = ti - w["t0"]
        if sd != "BUY" or not (600 <= s < 897) or not (0.5 <= p < 0.99): continue
        rows.append((w["coin"], w["t0"], s, p, sz * p, int((tk == w["tok_up"]) == (w["up"] == 1))))
X = pd.DataFrame(rows, columns=["coin", "t0", "s", "p", "usd", "win"]); X["ret"] = X.win / (X.p + fee(X.p)) - 1
X["tb"] = pd.cut(X.s, [600, 780, 840, 870, 885, 897], right=False); X["pb"] = pd.cut(X.p, [0.5, 0.7, 0.85, 0.95, 0.99], right=False)
print(f"{sys.argv[1]}: {len(W)} windows, {len(X)} late BUY prints at 0.50 - 0.99, ${X.usd.sum():,.0f}")
for (tb, pb), g in X.groupby(["tb", "pb"], observed=True):
    pw = g.groupby(["coin", "t0"]).apply(lambda q: np.average(q.ret, weights=q.usd)); n = len(pw)
    t = pw.mean() / pw.std() * np.sqrt(n) if n > 5 else float("nan")
    print(f" {str(tb):>10} {str(pb):>12}: prints {len(g):5d} ${g.usd.sum():9,.0f} windows {n:4d} avg price {np.average(g.p, weights=g.usd):.3f} win {np.average(g.win, weights=g.usd):.3f} "
          f"$-weighted ret {np.average(g.ret, weights=g.usd):+.4f} | per-window mean {pw.mean():+.4f} (t {t:.2f})")
