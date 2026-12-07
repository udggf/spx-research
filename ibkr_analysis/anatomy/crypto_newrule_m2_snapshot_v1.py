"""PREREG_2026-12-07_crypto-realask-variants-solxrp_v1.md (PASS): M2 forward snapshot (train2 ~/mm/crypto1s). Trains on 2023 - 6 Dec 2026, weights at
7 Dec, as the S1-base snapshot.  python crypto_newrule_m2_snapshot_v1.py -> frozen_newrule_m2_fwd_v1_{m1,sc}.xgb, _zs.npy, .json (sha256).
Reads no 2021 - 22 and no forward window. Checks: (1) the live module newrule_m2.M2 gives the research formula's chance on the same rows;
(2) live inputs (newrule_feats.features) against panel inputs, 1 - 4 Dec, four coins."""
import hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd
import xgboost as xgb
from crypto_newrule_wf_v1 import D, PARAMS
from crypto_newrule_wf2_v1 import load, weights
from newrule_feats import features, FEATS
from newrule_m2 import M2

T = 1796601600  # 7 Dec 2026 00:00 UTC
lg = lambda p: np.log(p / (1 - p)); sg = lambda x: 1 / (1 + np.exp(-x))  # noqa: E731
feats, H, P = load("s1base"); assert feats == FEATS; tr = pd.concat([H, P], ignore_index=True); assert tr.t0.max() < T and tr.t0.min() >= 1672531200
tr["s_rem"] = np.maximum(tr.rv60, 0.5) * np.sqrt(14 + 1 / 3); tr["z0"] = (55 / 60) * tr.H60 / tr.s_rem; tr["zf"] = tr.move_end / tr.s_rem
F = feats + ["z0"]; w = weights(tr.t0.values, T); zs = np.sort(tr.zf.dropna().values)
pm = lambda z: np.clip(1 - np.searchsorted(zs, -z.values, side="right") / len(zs), 0.02, 0.98)  # noqa: E731
btr = lg(pm(tr.z0)); m1 = xgb.train(PARAMS, xgb.DMatrix(tr[F], label=tr.up, weight=w, base_margin=btr), 300)
sc = xgb.train(dict(PARAMS, max_depth=1), xgb.DMatrix(tr[F], label=tr.up, weight=w, base_margin=btr), 300)
files = dict(m1="frozen_newrule_m2_fwd_v1_m1.xgb", sc="frozen_newrule_m2_fwd_v1_sc.xgb", zs="frozen_newrule_m2_fwd_v1_zs.npy")
m1.save_model(f"{D}/{files['m1']}"); sc.save_model(f"{D}/{files['sc']}"); np.save(f"{D}/{files['zs']}", zs)
J = dict(feats=F, params=PARAMS, scorecard_depth=1, rounds=300, n_train=len(tr), n_zs=len(zs), t0_min=int(tr.t0.min()), t0_max=int(tr.t0.max()),
         weight="0.5^(age months/12) at 2026-12-07", files=files, sha256={k: hashlib.sha256(open(f"{D}/{f}", "rb").read()).hexdigest() for k, f in files.items()})
json.dump(J, open(f"{D}/frozen_newrule_m2_fwd_v1.json", "w"), indent=1); print(J["n_train"], J["n_zs"], J["t0_min"], J["t0_max"], J["sha256"])
# (1) live module against the research formula, last 20,000 training rows (in-sample: a code check, not a score)
L = M2(Path(D), FEATS); te = tr.tail(20000); bt = lg(pm(te.z0))
ref = sg(0.5 * lg(m1.predict(xgb.DMatrix(te[F], base_margin=bt))) + 0.5 * lg(sc.predict(xgb.DMatrix(te[F], base_margin=bt))))
print("live module vs research formula, 20,000 rows: max abs diff", float(np.abs(L.p(te[FEATS]) - ref).max()))
one = L.p(pd.DataFrame([{k: te.iloc[-1][k] for k in FEATS}])); print("one row passed as the live code passes it:", float(one[0]), "against", float(ref[-1]))
# (2) live inputs against panel inputs, 1 - 4 Dec, four coins (as newrule_feats_parity_v2.py)
A = 1796083200; R = pd.read_parquet(f"{D}/realask_solxrp_rows_v1.parquet"); R = R[R.t0 >= A]; Pn = P[(P.t0 >= A) & (P.t0 <= R.t0.max())]
REF = pd.concat([R[["coin", "t0"] + FEATS], Pn[["coin", "t0"] + FEATS]]); S, M1 = {}, {}
for c in ("BTC", "ETH", "SOL", "XRP"):
    d = pd.concat([pd.read_parquet(f"{D}/{c}/2026-{k}.parquet") for k in ("11-30", "12-01", "12-02", "12-03", "12-04")])
    S[c] = {int(t): (np.log((h + l) / 2), np.log(h), np.log(l)) for t, h, l in zip(d.ts, d.high, d.low)}
    M1[c] = pd.read_parquet(f"{D}/m1/klines_{c}USDT_1m_to20261206.parquet")
rows = []
for t0 in sorted(R.t0.unique())[::3]:
    m1k = {c: M1[c][(M1[c].ts <= t0 - 120)].tail(1000) for c in M1}; sec = {c: {s: S[c][s] for s in range(t0 - 120, t0 - 5) if s in S[c]} for c in S}
    for c, f in features(sec, m1k, t0).items(): rows.append(dict(coin=c, t0=t0, **{k: f[k] for k in FEATS}))
G = pd.DataFrame(rows).merge(REF, on=["coin", "t0"], suffixes=("", "_p")); pl = L.p(G[FEATS]); pp = L.p(G[[k + "_p" for k in FEATS]].set_axis(FEATS, axis=1))
print("M2 snapshot chance, live inputs vs panel inputs: max abs diff", float(np.max(np.abs(pl - pp))), "rows", len(G), "by coin", G.assign(d=np.abs(pl - pp)).groupby("coin").d.max().round(8).to_dict())
