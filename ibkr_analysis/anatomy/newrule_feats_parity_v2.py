"""Parity v2 (train2 ~/mm/crypto1s): newrule_feats.features with four coins against the panel code's inputs - SOL / XRP rows of
realask_solxrp_rows_v1.parquet (the rows the SOL / XRP test scored) and BTC / ETH rows of panel_dev_v1.parquet, 1 - 4 Dec 2026 windows."""
import numpy as np, pandas as pd, xgboost as xgb
from newrule_feats import features, FEATS
D = "/home/replay/mm/crypto1s"; A = 1796083200  # 1 Dec 2026 00:00 UTC
R = pd.read_parquet(f"{D}/realask_solxrp_rows_v1.parquet"); R = R[R.t0 >= A]; Pn = pd.read_parquet(f"{D}/panel_dev_v1.parquet"); Pn = Pn[(Pn.t0 >= A) & (Pn.t0 <= R.t0.max())]
REF = pd.concat([R[["coin", "t0"] + FEATS], Pn[["coin", "t0"] + FEATS]])
S, M1 = {}, {}
for c in ("BTC", "ETH", "SOL", "XRP"):
    d = pd.concat([pd.read_parquet(f"{D}/{c}/2026-{k}.parquet") for k in ("11-30", "12-01", "12-02", "12-03", "12-04")])
    S[c] = {int(t): (np.log((h + l) / 2), np.log(h), np.log(l)) for t, h, l in zip(d.ts, d.high, d.low)}
    M1[c] = pd.read_parquet(f"{D}/m1/klines_{c}USDT_1m_to20261206.parquet")
rows = []
for t0 in sorted(R.t0.unique())[::3]:
    m1 = {c: M1[c][(M1[c].ts <= t0 - 120)].tail(1000) for c in M1}
    sec = {c: {s: S[c][s] for s in range(t0 - 120, t0 - 5) if s in S[c]} for c in S}  # only bars the live book has at the decision
    for c, f in features(sec, m1, t0).items(): rows.append(dict(coin=c, t0=t0, **{k: f[k] for k in FEATS}))
L = pd.DataFrame(rows).merge(REF, on=["coin", "t0"], suffixes=("", "_p"))
for c, g in L.groupby("coin"):
    diff = {k: float(np.nanmax(np.abs(g[k] - g[k + "_p"]))) for k in FEATS}
    print(c, len(g), "windows; max abs diff per input:", {k: round(v, 8) for k, v in diff.items() if v > 1e-6} or "all < 1e-6")
b = xgb.Booster(); b.load_model(f"{D}/frozen_newrule_s1base_fwd_v1.xgb")
pl, pp = b.predict(xgb.DMatrix(L[FEATS])), b.predict(xgb.DMatrix(L[[k + "_p" for k in FEATS]].set_axis(FEATS, axis=1)))
print("snapshot model chance, live inputs vs panel inputs: max abs diff", float(np.max(np.abs(pl - pp))), "rows", len(L))
