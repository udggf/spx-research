"""Four-coin real-ask trades (selected exactly as before, with the assumed 0.07 fee) re-costed at Polymarket's published taker fee:
fee = shares x rate x p x (1 - p), rate 0.05 for BTC 5 / 15-minute, 0.01 for other crypto (docs.polymarket.com/trading/fees; market feeSchedule). train2."""
import json
import numpy as np
import pandas as pd
from crypto_newrule_wf_v1 import D, fee

RATE = {"BTC": 0.05, "ETH": 0.01, "SOL": 0.01, "XRP": 0.01}
B = pd.DataFrame(json.load(open(f"{D}/books_oldrule_rich_v1.json"))); A = pd.read_parquet(f"{D}/wf_s1base_preds.parquet", columns=["coin", "t0", "p"]).merge(B, on=["coin", "t0"])
S = pd.read_parquet(f"{D}/realask_solxrp_rows_v1.parquet"); J = pd.concat([A, S[A.columns.intersection(S.columns)]], ignore_index=True)
s = np.where(J.p >= .5, 1, -1); pick = lambda a, b: np.where(s > 0, J[a], J[b]).astype(float)  # noqa: E731
J = J.assign(ps=np.maximum(J.p, 1 - J.p), ask=pick("ask_up", "ask_dn"), w50=pick("w50_up", "w50_dn"), win=((J.up_actual == 1) == (s > 0)).astype(int)); J = J[np.isfinite(J.ask)]
J["rate"] = J.coin.map(RATE); J["edge"] = J.ps - J.ask - fee(J.ask); pf = lambda px: J.loc[px.index, "rate"] * px * (1 - px)  # noqa: E731
J["ret07"] = J.win / (J.ask + fee(J.ask)) - 1; J["retpub"] = J.win / (J.ask + pf(J.ask)) - 1; w = J.w50.fillna(J.ask + 0.05); J["retpub50"] = J.win / (w + pf(w)) - 1
f = lambda r: f"{r.mean():+.3f} (t {r.mean() / r.std() * np.sqrt(len(r)):.2f})"  # noqa: E731
for mg in (0.02, 0.03, 0.05):
    t = J[J.edge >= mg]; pw = t.groupby("t0").retpub.mean()
    print(f"margin {mg} (same trades): n {len(t)} assumed fee {f(t.ret07)} | published fee {f(t.retpub)} | by window {pw.mean():+.3f} (t {pw.mean() / pw.std() * np.sqrt(len(pw)):.2f}) | $50 fill, published fee {f(t.retpub50)}")
    if mg == 0.03: print("   by coin, published fee:", {k: f"n {len(g)} {f(g.retpub)}" for k, g in t.groupby("coin")}, "| mean fee per $1 staked: assumed", round(float((fee(t.ask) / t.ask).mean()), 4), "published", round(float((pf(t.ask) / t.ask).mean()), 4))
