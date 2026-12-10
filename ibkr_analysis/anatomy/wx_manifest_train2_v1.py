#!/usr/bin/env python3
"""Fingerprints of the pack: wxpack/manifest.json. 'files' = every pack file; 'common' = inputs and rows shared by all labels; 'code' = the scripts that made or trained them."""
import hashlib, json, os, sys
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(H, "wxpack"); h = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()  # noqa: E731
F = {f: h(os.path.join(K, f)) for f in sorted(os.listdir(K)) if f != "manifest.json"}
meta = json.load(open(os.path.join(K, "meta.json"))); cur = {f: h(os.path.join(H, f)) for f in ("lw_train_train2_v1.py", "lw_common.py")}
assert all(meta["sha"][f] == cur[f] for f in cur), "training or label code changed since the pack was made"
json.dump(dict(files=F, common={f: F[f] for f in ("X.npy", "XPL.npy", "meta.json", "meta.npz")}, code={f: h(os.path.join(H, f)) for f in ("lw_train_train2_v1.py", "lw_common.py", "wx_pack_train2_v1.py", "wx_modal_train2_v1.py")}), open(os.path.join(K, "manifest.json"), "w"))
z = np.load(os.path.join(K, "meta.npz"), allow_pickle=True); X = np.load(os.path.join(K, "X.npy"), mmap_mode="r"); CS = meta["CS"]; uw, lw, v = [np.asarray(X[:, CS.index(c)]) for c in ("b2_m5_0_uw", "b2_m5_0_lw", "b0_v")]
sys.path.insert(0, H); import lw_common as LC
pk = pd.MultiIndex.from_arrays([z["names"][z["sym"]], z["di"], z["m"]]).isin(pd.MultiIndex.from_frame(LC.push_moments("SPY").assign(sym="SPY")[["sym", "di", "m"]])); w = ((uw >= 0.45) & (uw > lw)) | ((lw >= 0.45) & (lw > uw)); t = float(np.nanmedian(v[pk & w]))
print("manifest ok", len(F), "files | planted_v: share of push wicks at high volatility %.3f, volatility known on %.4f of wick rows, distinct values %d" % (np.mean(v[pk & w] >= t), np.isfinite(v[w]).mean(), len(np.unique(v[pk & w]))))
print("non-momentum inputs:", " ".join(meta["NON"]))
