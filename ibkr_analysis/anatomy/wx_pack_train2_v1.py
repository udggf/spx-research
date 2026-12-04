#!/usr/bin/env python3
"""PREREG_2026-12-05_wick-momentum-interaction_v1.md (amendment 1): packs inputs and labels for the Modal run. Features, rows, scrambles and plants are the audited lw_train_train2_v1.py's.
Usage: wx_pack_train2_v1.py controls   -> wxpack/{X,XPL}.npy, meta.npz, meta.json, y_noise / planted / planted_x / planted_b0 / planted_v.npy
       wx_pack_train2_v1.py real       -> y_real_avg.npy, y_real_path.npy (only with lw_out/WX_RUN_ALLOWED)"""
import hashlib, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); OUT = os.path.join(HERE, "lw_out"); PK = os.path.join(HERE, "wxpack"); os.makedirs(PK, exist_ok=True); WHAT = sys.argv[1]
if WHAT == "real": assert os.path.exists(os.path.join(OUT, "WX_RUN_ALLOWED"))
SRC = open(os.path.join(HERE, "lw_train_train2_v1.py"), encoding="utf-8").read(); SRC = SRC[: SRC.index("def mirror(X, cols):")]
g = 'if MODE == "real": assert os.path.exists(os.path.join(OUT, "REAL_RUN_ALLOWED"))'; assert SRC.count(g) == 1; i = SRC.index(g); SRC = SRC.replace(SRC[i: SRC.index("\n", i)], "pass")


def load(mode, *extra):
    sys.argv = ["lw_train", mode, "folds", "B0", *extra]; G = {"__file__": os.path.join(HERE, "lw_train_train2_v1.py"), "__name__": "lwt"}; exec(compile(SRC, "lw_train", "exec"), G); return G


def save(n, a): np.save(os.path.join(PK, n + ".npy"), a); print("saved", n, a.shape, a.dtype, flush=True)


if WHAT == "controls":
    G = load("noise"); D, COLS, MIR, LC = G["D"], G["COLS"], G["MIR"], G["LC"]; Yn = D["y"].to_numpy(np.float32); save("y_noise", Yn)
    WICK = [c for c in COLS["B2"] if c[-3:] in ("_uw", "_lw") and not c.startswith(("b2_cp", "b2_5_", "b2_15_", "b2_in"))]; REST = COLS["B0"] + COLS["B1"]; CS = REST + WICK
    assert len(WICK) == 66 and {"b2_m5_0_uw", "b2_m5_0_lw"} <= set(WICK) and "b0_rsi15" in REST
    MOM = [c for c in REST if not (MIR[c][0] == c and MIR[c][1] == 1)]; NON = [c for c in REST if c not in MOM]                      # momentum = changes when the chart is turned upside down
    for c in CS: assert (MIR[c][0] in WICK) == (c in WICK) and ((MIR[c][0] in MOM) == (c in MOM))
    assert "b0_rsi15" in MOM and "b0_v" in NON
    X = D[CS].to_numpy(np.float32); save("X", X); meta = dict(CS=CS, REST=REST, WICK=WICK, MOM=MOM, NON=NON, perm=[CS.index(MIR[c][0]) for c in CS], sgn=[float(MIR[c][1]) for c in CS], B0=COLS["B0"],
        TRAIN=G["TRAIN"], sha={f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest() for f in ("lw_train_train2_v1.py", "lw_common.py", "wx_pack_train2_v1.py")})
    json.dump(meta, open(os.path.join(PK, "meta.json"), "w")); sy = pd.Categorical(D["sym"]); np.savez(os.path.join(PK, "meta.npz"), sym=sy.codes.astype(np.int16), di=D["di"].to_numpy(), m=D["m"].to_numpy(), era=D["era"].to_numpy(), fold=D["fold"].to_numpy(),
        dpos=D["dpos"].to_numpy(), names=np.array(list(sy.categories)))
    c = json.load(open(os.path.join(OUT, "lw_dry_v1.json")))["planted_c"]; uw, lw = D["b2_m5_0_uw"], D["b2_m5_0_lw"]; up, dn = (uw >= c) & (uw > lw), (lw >= c) & (lw > uw); dr_ = np.where(up, 1, np.where(dn, -1, 0))
    v = D["b0_v"].to_numpy(); pk = pd.MultiIndex.from_frame(D[["sym", "di", "m"]]).isin(pd.MultiIndex.from_frame(LC.push_moments("SPY").assign(sym="SPY")[["sym", "di", "m"]]))
    t_ = float(np.nanmedian(v[pk & (dr_ != 0)])); save("y_planted_v", (Yn + np.where(dr_ != 0, np.where(v >= t_, -0.15, 0.15) * dr_, 0.0)).astype(np.float32)); print("planted_v threshold", t_, "share", float(np.mean(v[dr_ != 0] >= t_)))
    del G, D, X
    for mo in ("planted", "planted_x", "planted_b0"): G = load(mo); save("y_" + mo, G["D"]["y"].to_numpy(np.float32)); del G
    G = load("noise", "--placebo", "b2"); save("XPL", G["D"][WICK].to_numpy(np.float32)); del G                                          # the wick columns from another day of the same symbol, era and clock time
else:
    G = load("real"); D, LC = G["D"], G["LC"]; save("y_real_avg", D["y"].to_numpy(np.float32)); Y = np.full(len(D), np.nan)
    for s in D["sym"].unique():
        ix = np.where(D["sym"].to_numpy() == s)[0]; px = LC.Px(LC.data(s)); U = px.U(15); dr = D["di"].iloc[ix].map(px.row).to_numpy(float); j = D["m"].to_numpy()[ix] - 571
        ok = np.isfinite(dr) & (j + 16 < px.CM.shape[1]); d_, jj = dr[ok].astype(int), j[ok]; p0, u = px.CM[d_, jj + 1], U[d_, jj]; k = np.arange(2, 17)
        H_, L_ = px.HM[d_[:, None], jj[:, None] + k], px.LM[d_[:, None], jj[:, None] + k]
        with np.errstate(all="ignore"): a, b = H_ >= (p0 + 0.5 * u)[:, None], L_ <= (p0 - 0.5 * u)[:, None]
        fu, fd = np.where(a.any(1), a.argmax(1), 99), np.where(b.any(1), b.argmax(1), 99); z = np.where(fu < fd, 1.0, np.where(fd < fu, -1.0, 0.0))
        z[~(np.isfinite(p0) & np.isfinite(u) & (u > 0) & np.isfinite(px.CM[d_, jj + 16]) & (np.isfinite(H_).sum(1) >= 13))] = np.nan; w = np.full(len(ix), np.nan); w[ok] = z; Y[ix] = w
    save("y_real_path", Y.astype(np.float32)); print("path label up / down / none", [round(float((Y == q).mean()), 3) for q in (1, -1, 0)])
print("WX_PACK_END")
