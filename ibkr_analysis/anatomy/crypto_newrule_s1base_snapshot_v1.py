"""PREREG_2026-12-07_crypto-newrule-realask-rule_v1.md: S1-base forward snapshot (train2 ~/mm/crypto1s). Trains on 2023 - 6 Dec 2026, weights at 7 Dec.
  python crypto_newrule_s1base_snapshot_v1.py   -> frozen_newrule_s1base_fwd_v1.xgb + .json (sha256). Reads no 2021 - 22 and no forward window."""
import hashlib, json
import pandas as pd
import xgboost as xgb
from crypto_newrule_wf_v1 import D, PARAMS
from crypto_newrule_wf2_v1 import load, weights

T = 1796601600  # 7 Dec 2026 00:00 UTC
feats, H, P = load("s1base"); tr = pd.concat([H, P]); assert tr.t0.max() < T
bst = xgb.train(PARAMS, xgb.DMatrix(tr[feats], label=tr.up, weight=weights(tr.t0.values, T)), 300); mf = f"{D}/frozen_newrule_s1base_fwd_v1.xgb"; bst.save_model(mf)
J = dict(feats=feats, params=PARAMS, rounds=300, n_train=len(tr), t0_min=int(tr.t0.min()), t0_max=int(tr.t0.max()), weight="0.5^(age months/12) at 2026-12-07",
         model_sha256=hashlib.sha256(open(mf, "rb").read()).hexdigest())
json.dump(J, open(f"{D}/frozen_newrule_s1base_fwd_v1.json", "w"), indent=1); print(J["n_train"], J["t0_min"], J["t0_max"], J["model_sha256"])
