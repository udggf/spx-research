"""M2 scorecard blend's tested trades (margin 0.03, four coins, 16 Nov - 4 Dec) at the best ask and at $10 / $50 / $100 fills, both fee versions; and
the exact order-path rule (cap from the largest fee, rounded down, ceiling 0.60). train2 ~/mm/crypto1s. Descriptive: no new decision."""
import json
import numpy as np
import pandas as pd
from crypto_newrule_wf_v1 import D, fee

RATE = {"BTC": 0.05, "ETH": 0.01, "SOL": 0.01, "XRP": 0.01}
X = pd.read_parquet(f"{D}/realask_solxrp_rows_v2.parquet"); X = X.assign(p=X.p_m2)
B = pd.DataFrame(json.load(open(f"{D}/books_oldrule_rich_v1.json"))).drop(columns=["market_id", "rules", "fee_type"])
W = pd.read_parquet(f"{D}/wf_mech_base_preds.parquet", columns=["coin", "t0", "p_m2"]).rename(columns={"p_m2": "p"}).merge(B, on=["coin", "t0"])
cols = ["coin", "t0", "p", "up_actual"] + [f"{k}_{s}" for k in ("ask", "asz", "w10", "w50", "w100") for s in ("up", "dn")]
J = pd.concat([X[cols], W[cols]], ignore_index=True); s = np.where(J.p >= .5, 1, -1); pk = lambda k: np.where(s > 0, J[k + "_up"], J[k + "_dn"]).astype(float)  # noqa: E731
J = J.assign(ps=np.maximum(J.p, 1 - J.p), ask=pk("ask"), asz=pk("asz"), w10=pk("w10"), w50=pk("w50"), w100=pk("w100"), win=((J.up_actual == 1) == (s > 0)).astype(int)); J = J[np.isfinite(J.ask)]
f = lambda r: f"{r.mean():+.3f} (t {r.mean() / r.std() * np.sqrt(len(r)):.2f})"  # noqa: E731
pf = lambda a, c: c.map(RATE) * a * (1 - a)  # noqa: E731
t = J[J.ps >= J.ask + fee(J.ask) + 0.03]
print(f"M2 margin 0.03, four coins: n {len(t)}, win {t.win.mean():.3f}, ask {t.ask.mean():.3f}, median $ at best ask {np.median(t.ask * t.asz):.0f}")
for nm, a in (("best ask", t.ask), ("$10 fill", t.w10.fillna(t.ask + 0.05)), ("$50 fill", t.w50.fillna(t.ask + 0.05)), ("$100 fill", t.w100.fillna(t.ask + 0.05))):
    print(f"   {nm}: fee 0.07 {f(t.win / (a + fee(a)) - 1)} | published fee {f(t.win / (a + pf(a, t.coin)) - 1)}")
cap = np.minimum(np.floor((J.ps - 0.0175 - 0.03) * 100 + 1e-9) / 100, 0.60); o = J[J.ask <= cap]; r = o.win / (o.ask + fee(o.ask)) - 1; pw = o.assign(r=r).groupby("t0").r.mean()
print(f"exact order-path rule: n {len(o)} ({len(o) / (J.t0.nunique() / 96):.1f} a day), win {o.win.mean():.3f}, ask {o.ask.mean():.3f}, ret {f(r)}, by window {pw.mean():+.3f} (t {pw.mean() / pw.std() * np.sqrt(len(pw)):.2f}), published fee {f(o.win / (o.ask + pf(o.ask, o.coin)) - 1)}")
print("   by coin:", {k: f"n {len(g)} {(g.win / (g.ask + fee(g.ask)) - 1).mean():+.3f}" for k, g in o.groupby("coin")})
