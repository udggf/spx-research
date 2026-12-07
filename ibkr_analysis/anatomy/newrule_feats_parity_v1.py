"""Parity: newrule_feats.features (live code) against panel_dev_v1.parquet on 4 - 6 Dec 2026 windows, from the same Binance history. train2 ~/mm/crypto1s."""
import numpy as np, pandas as pd, xgboost as xgb
from newrule_feats import features, FEATS
D = "/home/replay/mm/crypto1s"
P = pd.read_parquet(f"{D}/panel_dev_v1.parquet"); P = P[P.t0 >= 1796402700]  # 4 Dec 16:45 UTC
S, M1 = {}, {}
for c in ("BTC", "ETH"):
    d = pd.concat([pd.read_parquet(f"{D}/{c}/2026-12-0{k}.parquet") for k in (3, 4, 5, 6)])
    S[c] = {int(t): (np.log((h + l) / 2), np.log(h), np.log(l)) for t, h, l in zip(d.ts, d.high, d.low)}
    M1[c] = pd.read_parquet(f"{D}/m1/klines_{c}USDT_1m_to20261206.parquet")
rows = []
for t0 in sorted(P.t0.unique())[::3]:
    m1 = {c: M1[c][(M1[c].ts <= t0 - 120)].tail(1000) for c in M1}
    sec = {c: {s: S[c][s] for s in range(t0 - 120, t0) if s in S[c]} for c in S}  # only bars before the decision
    for c, f in features(sec, m1, t0).items(): rows.append(dict(coin=c, t0=t0, **{k: f[k] for k in FEATS}))
L = pd.DataFrame(rows).merge(P, on=["coin", "t0"], suffixes=("", "_p"))
diff = {k: float(np.nanmax(np.abs(L[k] - L[k + "_p"]))) for k in FEATS}
print(len(L), "windows; max abs diff per input:", {k: v for k, v in diff.items() if v > 1e-6} or "all < 1e-6")
b = xgb.Booster(); b.load_model(f"{D}/frozen_newrule_v1.xgb")
pl, pp = b.predict(xgb.DMatrix(L[FEATS])), b.predict(xgb.DMatrix(L[[k + "_p" for k in FEATS]].set_axis(FEATS, axis=1)))
print("model p max abs diff", float(np.max(np.abs(pl - pp))))
