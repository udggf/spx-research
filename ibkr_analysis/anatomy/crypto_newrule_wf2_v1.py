"""PREREG_2026-12-07_crypto-newrule-model-v2-twostage_v1.md: stage-1 walk-forward for v2 variants (train2 ~/mm/crypto1s).
  python crypto_newrule_wf2_v1.py s1base|s1candle|s1flow   -> wf_{variant}_preds.parquet (then crypto_newrule_pricefit_v1.py {variant} realprice_newrule_dec_pre30_v1.json)
Month m (Apr 2025 - Dec 2026) is predicted by a model trained on 2023 - 2024 plus development months before m, weight 0.5 ^ (age months / 12). 2021 - 22 never read."""
import sys
import numpy as np
import pandas as pd
import xgboost as xgb
from crypto_newrule_wf_v1 import D, BASE, PARAMS
from crypto_newrule_extra_v2 import CANDLE, FLOW

V = {"s1base": (BASE, ""), "s1candle": (BASE + CANDLE, "_candle"), "s1flow": (BASE + FLOW, "_flow")}
MON = 30.4375 * 86400


def load(v):
    feats, suf = V[v]
    H = pd.concat([pd.read_parquet(f"{D}/{f}{suf}.parquet") for f in ("panel_2023_train_v1", "panel_2024_SEALED_v1")], ignore_index=True)
    P = pd.read_parquet(f"{D}/panel_dev_v1{suf}.parquet")
    assert H.t0.min() >= 1672531200 and P.t0.min() >= 1735689600, "2021 - 22 must never be in training or development"
    return feats, H, P


def weights(t0, t_m):
    return 0.5 ** (((t_m - t0) / MON) / 12)


def main():
    v = sys.argv[1]; feats, H, P = load(v); out = []
    months = sorted(P.month.unique())
    for m in months[3:]:
        te = P[P.month == m]; tr = pd.concat([H, P[P.month < m]]); tm = te.t0.min()
        bst = xgb.train(PARAMS, xgb.DMatrix(tr[feats], label=tr.up, weight=weights(tr.t0.values, tm)), 300)
        out.append(te.assign(p=bst.predict(xgb.DMatrix(te[feats])))); print(m, len(tr), flush=True)
    W = pd.concat(out, ignore_index=True); W.to_parquet(f"{D}/wf_{v}_preds.parquet")
    ll = -np.mean(W.up * np.log(W.p) + (1 - W.up) * np.log(1 - W.p))
    print(f"{v}: {len(W)} windows, logloss {ll:.5f} (v1 0.68880, v3 0.68840)")


if __name__ == "__main__":
    main()
