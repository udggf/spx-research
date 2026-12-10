#!/usr/bin/env python3
"""Design N3, integrity check before any fit (`n3_integrity_check_train2_v1.py`): every row of the one-minute file that falls on a
five-minute close must equal the same row of the N1 file exactly (inputs, outcomes, exit minutes, volatility unit). Exit code 0 = pass."""
import json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H

A = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); B = np.load(os.path.join(HERE, "ag_n1m_dataset.npz"))
bdt = B["dec_dt"].astype(np.int64); H.refuse(bdt, "N3 dataset"); assert H.keep(bdt).all(), "the one-minute file holds a row outside the allowed dates"
ka = pd.MultiIndex.from_arrays([A["dec_sym"].astype(int), A["dec_dt"].astype(np.int64), A["dec_tm"].astype(int)])
kb = pd.Series(np.arange(len(bdt)), index=pd.MultiIndex.from_arrays([B["dec_sym"].astype(int), bdt, B["dec_tm"].astype(int)]))
ix = kb.reindex(ka).to_numpy(); found = np.isfinite(ix); ixi = ix[found].astype(np.int64); ia = np.where(found)[0]
res = {"n1_rows": int(len(ka)), "found_in_one_minute_file": int(found.sum()), "one_minute_rows": int(len(bdt)), "days": int(len(np.unique(bdt))),
       "rows_a_day_by_symbol": {str(s): round(float((B["dec_sym"] == s).sum() / len(np.unique(bdt[B["dec_sym"] == s]))), 1) for s in np.unique(B["dec_sym"])}}
diffs = {}
for k in ("Xctx", "Y_moves", "Y_exm", "dec_vol", "dec_entm", "mv_15m"):
    a = A[k][ia].astype(np.float64); b = B[k][ixi].astype(np.float64); diffs[k] = float(np.nanmax(np.abs(a - b))) if len(a) else None
for k in ("X1m", "X5m"):
    a = A[k][A["dec_gk"].astype(np.int64)[ia]].astype(np.float64); b = B[k][B["dec_gk"].astype(np.int64)[ixi]].astype(np.float64); diffs[k] = float(np.nanmax(np.abs(a - b)))
res["largest_difference"] = diffs
ok = bool(found.all() and all(v == 0.0 for v in diffs.values()))
res["pass"] = ok
print(json.dumps(res, indent=1)); json.dump(res, open(os.path.join(HERE, "n3_out", "n3_integrity_v1.json"), "w"), indent=1)
print("N3 INTEGRITY %s" % ("PASS" if ok else "FAIL"), flush=True)
sys.exit(0 if ok else 1)
