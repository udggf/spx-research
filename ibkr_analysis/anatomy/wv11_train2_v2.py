#!/usr/bin/env python3
"""PREREG_2026-12-08_williams-readings-as-card-votes-pool11_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore wv11_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sfz_train2_v1 as Z0
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
import bwf_train2_v2 as Z
G = H.G; RES = os.path.join(HERE, "wv11_result_v2.json"); PER = Z.PER; HOUR = (635, 695, 755, 815, 875); BUF = 0.01
W8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU, WD = W8["weights_up"], W8["weights_down"]


def state(o, h, l, c):
    """close-of-bar readings of the fractal engine (as bwf_train2_v1.run, no trading); bar t reads bars <= t"""
    n = len(c); hl2 = (h + l) / 2; bl = pd.Series(hl2).ewm(alpha=1 / 13, adjust=False).mean().shift(8).to_numpy(); ao = Z.sma(hl2, 5) - Z.sma(hl2, 34); ac = ao - Z.sma(ao, 5)
    up, dn = [], []; actU = actD = None; lb = 0; A = np.zeros(n, int); Bv = np.zeros(n, int); C = np.zeros(n, int); D = np.zeros(n, int)
    for t in range(4, n):
        rbp = None if actU is None else actU + BUF; rsp = None if actD is None else actD - BUF
        for f in up:
            if not f[2] and h[t] >= f[0] + BUF: f[2] = True
        for f in dn:
            if not f[2] and l[t] <= f[0] - BUF: f[2] = True
        if Z.frac(h, t, True) and not (up and up[-1][0] == h[t - 2] and (t - 2) - up[-1][1] <= 2): up.append([h[t - 2], t - 2, False]); up[:] = up[-50:]
        if Z.frac(l, t, False) and not (dn and dn[-1][0] == l[t - 2] and (t - 2) - dn[-1][1] <= 2): dn.append([l[t - 2], t - 2, False]); dn[:] = dn[-50:]
        actU = next((f[0] for f in reversed(up) if not f[2]), None); actD = next((f[0] for f in reversed(dn) if not f[2]), None)
        bu = rbp is not None and h[t] >= rbp; bd = rsp is not None and l[t] <= rsp
        if bu and bd: lb = 1 if c[t] >= o[t] else -1
        elif bu: lb = 1
        elif bd: lb = -1
        if not (np.isfinite(ao[t - 1]) and np.isfinite(ac[t]) and np.isfinite(bl[t])): continue
        dB, dM, dD, dA = c[t] > bl[t], ao[t] > 0, ao[t] > ao[t - 1], ac[t] > 0; bull = int(lb > 0) + int(dB) + int(dM) + int(dD) + int(dA)
        A[t] = lb; Bv[t] = 1 if dB else -1; C[t] = 1 if (dM and dD) else -1 if (not dM and not dD) else 0; D[t] = 1 if bull == 5 else -1 if (bull == 0 and lb < 0) else 0
    return dict(A=A, B=Bv, C=C, D=D)


def period(p):
    kind, a, b_, m0, m1, blo = V.PERIODS[p]; old = (G["OLD"], G["MM"])
    if kind: G["OLD"], G["MM"] = Z0.NPZ[kind], Z0.ROOT[kind]
    try: dt, tm, X, X1 = G["rows_of"](G["OLD"], a, b_, True); bars = G["load_bars"](m0, m1, blo, b_); Vv, _ = W.comp2(dt, tm, X, X1, bars)
    finally: G["OLD"], G["MM"] = old
    import holdout_2021 as HO
    HO.refuse(dt, "pool 11"); px = bars.set_index(["di", "m"])["close"]; rem = (px.reindex(pd.MultiIndex.from_arrays([dt, tm + 61])).to_numpy() / px.reindex(pd.MultiIndex.from_arrays([dt, tm + 1])).to_numpy() - 1) * 68000.0
    sl = np.isin(tm, HOUR) & np.isfinite(rem); R = pd.DataFrame(dict(d=dt[sl], t=tm[sl], rem=rem[sl])); R["p"] = p; R["exc"] = R.rem - R.groupby("t").rem.transform("mean"); R["busy"] = B.rv60_of(p, R) > np.array([B.CUT[t][1] for t in R.t])
    net = np.zeros(len(dt))
    for nm in WU: v = np.asarray(Vv[nm], int); net += WU[nm] * (v == 1) - WD[nm] * (v == -1)
    R["net"] = net[sl]; R["N1"] = np.asarray(Vv["N1 NEW0 1-hour turns high"], int)[sl]; R["N2"] = np.asarray(Vv["N2 RSI 1-hour turns low"], int)[sl]
    b = bars[(bars.m >= 571) & (bars.m <= 960)].sort_values(["di", "m"]); g = b.assign(k=(b.m - 571) // 15).groupby(["di", "k"], sort=True); Xb = g.agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), m=("m", "max")).reset_index()
    S = state(*(Xb[k].to_numpy(float) for k in "ohlc")); key = Xb.di.to_numpy().astype(np.int64) * 1000 + Xb.m.to_numpy(); i = np.searchsorted(key, R.d.to_numpy().astype(np.int64) * 1000 + R.t.to_numpy(), side="right") - 1
    same = (i >= 60) & (Xb.di.to_numpy()[np.maximum(i, 0)] == R.d.to_numpy())
    for k in "ABCD": R[k] = np.where(same, S[k][np.maximum(i, 0)], 0)
    return R


def cell(X, side):
    if len(X) < 20: return dict(n=int(len(X)))
    y = side * X.exc.to_numpy(); yr = X.d.to_numpy() // 10000; ys = {int(v): (int((yr == v).sum()), round(float(y[yr == v].mean()), 1)) for v in np.unique(yr)}; cnt = [m for n_, m in ys.values() if n_ >= 20]
    return dict(n=int(len(X)), exc=round(float(y.mean()), 1), pct=round(float(y.mean()) / 680, 3), score=round(float(H.score(y, X.d.to_numpy())), 2), years_right=f"{sum(m > 0 for m in cnt)}/{len(cnt)}", wrong_years=len(cnt) - sum(m > 0 for m in cnt), years=ys)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    R = pd.concat([period(p) for p in PER], ignore_index=True); Rb = R[R.busy]; out = {}; names = dict(A="A fractal", B="B balance", C="C momentum", D="D five")
    def judge(col, side):
        b = cell(Rb[Rb[col] == side], side); valid = b.get("score", 0) >= 2.5 and b.get("wrong_years", 9) <= 1; ad = cell(Rb[(Rb[col] == side) & (np.sign(Rb.net) != side)], side); adds = ad.get("score", 0) >= 1.5 and ad.get("exc", 0) > 0
        return dict(WORD="CANDIDATE" if (valid and adds) else "VALID, DOES NOT ADD" if valid else "NOT VALID", busy=b, busy_where_card_does_not_agree=ad, all_hours=cell(R[R[col] == side], side))
    ctl = dict(N1_up=judge("N1", 1), N2_down=judge("N2", -1)); void = not (ctl["N2_down"]["WORD"] != "NOT VALID" and ctl["N1_up"]["all_hours"].get("score", 0) >= 2.5)
    for k, nm in names.items():
        for side, sn in ((1, "up"), (-1, "down")): out[f"{nm}|{sn}"] = judge(k, side)
    res = dict(VOID=void, rows=int(len(R)), busy_rows=int(len(Rb)), controls=ctl, votes=out, words={k: v["WORD"] for k, v in out.items()})
    json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print("VOID", void, "rows", len(R), "busy", len(Rb))
    for k, v in {**{"CTL " + a: b for a, b in ctl.items()}, **out}.items():
        print(k, v["WORD"]); 
        for kk in ("busy", "busy_where_card_does_not_agree", "all_hours"): print("   ", kk, {a: b for a, b in v[kk].items() if a != "years"}, " ".join(f"{y}:{m:+.0f}({n_})" for y, (n_, m) in v[kk].get("years", {}).items()) if kk == "busy" else "")
