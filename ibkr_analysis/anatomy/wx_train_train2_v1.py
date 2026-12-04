#!/usr/bin/env python3
"""PREREG_2026-12-05_wick-momentum-interaction_v1.md: same inputs, same trees; J may combine wicks with anything, A may not.
Usage: wx_train_train2_v1.py <noise|planted_x|planted_b0|real> <avg|path> <A J>      (data, labels, mirroring and fit code are the audited lw_train_train2_v1.py's)"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); OUT = os.path.join(HERE, "lw_out")
MODE, LABEL, ARMS = sys.argv[1], sys.argv[2], sys.argv[3:] or ["A", "J"]
assert MODE in ("noise", "planted_x", "planted_b0", "real") and LABEL in ("avg", "path") and set(ARMS) <= {"A", "J"}
if LABEL == "path": assert MODE == "real"
if MODE == "real": assert os.path.exists(os.path.join(OUT, "WX_RUN_ALLOWED")), "needs the audit and the controls first"
src = open(os.path.join(HERE, "lw_train_train2_v1.py"), encoding="utf-8").read()
src = src[: src.index("for rung in RUNGS:")]; g = 'if MODE == "real": assert os.path.exists(os.path.join(OUT, "REAL_RUN_ALLOWED"))'; assert src.count(g) == 1
src = src.replace(src[src.index(g): src.index("\n", src.index(g))], "pass  # guarded by WX_RUN_ALLOWED above")
sys.argv = ["lw_train", MODE, "folds", "B0"]; G = {"__file__": os.path.join(HERE, "lw_train_train2_v1.py"), "__name__": "lwt"}; exec(compile(src, "lw_train", "exec"), G)
D, TRAIN, FOLDS, COLS, log, P, LC = G["D"], G["TRAIN"], G["FOLDS"], G["COLS"], G["log"], G["P"], G["LC"]
WICK = [c for c in COLS["B2"] if c[-3:] in ("_uw", "_lw") and not c.startswith("b2_cp")]; REST = COLS["B0"] + COLS["B1"]; CS = REST + WICK
assert all(G["MIR"][c][0] in CS for c in CS) and len(WICK) == 66; log("wick columns", len(WICK), "other", len(REST))
if LABEL == "path":                                                                          # which side is reached first: +-0.5 u15 in the 15 minutes after the entry minute
    Y = np.full(len(D), np.nan)
    for s in D["sym"].unique():
        ix = np.where(D["sym"].to_numpy() == s)[0]; px = LC.Px(LC.data(s)); U = px.U(15); dr = D["di"].iloc[ix].map(px.row).to_numpy(float); j = D["m"].to_numpy()[ix] - 571
        ok = np.isfinite(dr) & (j + 16 < px.CM.shape[1]); d_, jj = dr[ok].astype(int), j[ok]; p0, u = px.CM[d_, jj + 1], U[d_, jj]; k = np.arange(2, 17)
        H_, L_ = px.HM[d_[:, None], jj[:, None] + k], px.LM[d_[:, None], jj[:, None] + k]
        with np.errstate(all="ignore"): up, dn = H_ >= (p0 + 0.5 * u)[:, None], L_ <= (p0 - 0.5 * u)[:, None]
        fu, fd = np.where(up.any(1), up.argmax(1), 99), np.where(dn.any(1), dn.argmax(1), 99); z = np.where(fu < fd, 1.0, np.where(fd < fu, -1.0, 0.0)); z[~(np.isfinite(p0) & np.isfinite(u) & (u > 0))] = np.nan
        v = np.full(len(ix), np.nan); v[ok] = z; Y[ix] = v
    D["y"] = Y.astype(np.float32); log("path label share up / down / none", [round(float((Y == q).mean()), 3) for q in (1, -1, 0)])
n = len(REST); IC = [list(range(n)), list(range(n, len(CS)))]
for arm in ARMS:
    if arm == "A": P["interaction_constraints"] = IC
    else: P.pop("interaction_constraints", None)
    scores = np.full(len(D), np.nan); fc = np.zeros(len(D), int); info = []
    for k, a, b in (FOLDS[:1] if os.environ.get("LW_SMOKE") == "1" else FOLDS):
        fo, dp = D["fold"].to_numpy(), D["dpos"].to_numpy(); te = np.where(fo == k)[0]; lo, hi = dp[te].min(), dp[te].max()
        tr = np.where((fo != k) & ((dp < lo - 20) | (dp > hi + 20)))[0]; pe, nt = G["fit_predict"](tr, te, CS); scores[te] = pe; fc[te] = k; info.append({"fold": k, "trees": nt}); log(arm, "fold", k, "trees", nt)
    o = D[["sym", "di", "m", "era"]].copy(); o["fold"] = fc; o["score"] = scores.astype(np.float32); o["y"] = D["y"]
    o.to_parquet(os.path.join(OUT, f"oof_wx_{MODE}_{LABEL}_{arm}.parquet"), index=False); json.dump(info, open(os.path.join(OUT, f"oof_wx_{MODE}_{LABEL}_{arm}.json"), "w")); log("saved", arm)
log("WX_TRAIN_END")
