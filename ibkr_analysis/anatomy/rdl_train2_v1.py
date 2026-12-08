#!/usr/bin/env python3
"""PREREG_2026-12-08_rsi-down-sell-last-hour_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore rdl_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfz_train2_v1 as Z
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
G = H.G; RES = os.path.join(HERE, "rdl_result_v1.json"); PER = ("early", "check", "build"); COST = 9.0; SCREEN = ((20190102, 20201222), (20220110, 20231229)); YRS = 7.86; N2 = "N2 RSI 1-hour turns low"


def load(p):
    """as svs8_train2_v1.load, for the two slots 14:35 (out t+61) and 15:00 (out 15:55)"""
    kind, lo, hi, m0, m1, blo = V.PERIODS[p]; old = (G["OLD"], G["MM"])
    if kind: G["OLD"], G["MM"] = Z.NPZ[kind], Z.ROOT[kind]
    try:
        dt, tm, X, X1 = G["rows_of"](G["OLD"], lo, hi, True); bars = G["load_bars"](m0, m1, blo, hi); Vv, _ = W.comp2(dt, tm, X, X1, bars)
    finally: G["OLD"], G["MM"] = old
    px = bars.set_index(["di", "m"])["close"]; out_m = np.where(tm == 900, 955, tm + 61); rem = (px.reindex(pd.MultiIndex.from_arrays([dt, out_m])).to_numpy() / px.reindex(pd.MultiIndex.from_arrays([dt, tm + 1])).to_numpy() - 1.0) * 68000.0
    sl = np.isin(tm, (875, 900)) & np.isfinite(rem); D = pd.DataFrame(dict(d=dt[sl], t=tm[sl], rem=rem[sl], dn=(np.asarray(Vv[N2], int) == -1)[sl])); D["p"] = p; D["rv60"] = B.rv60_of(p, D); return D


def cell(X):
    n = len(X)
    if not n: return dict(n=0)
    y = -X.rem.to_numpy() - COST; return dict(n=int(n), a_year=round(n / YRS, 1), sold_after=round(float(y.mean()), 1), right=round(float((X.rem < 0).mean() * 100)), score=round(H.score(y, X.d.to_numpy()), 2) if n >= 20 else None)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    A = pd.concat([load(p) for p in PER], ignore_index=True); HO.refuse(A.d.to_numpy(), "last hour"); A["y"] = A.d // 10000; scr = np.zeros(len(A), bool)
    for lo, hi in SCREEN: scr |= ((A.d >= lo) & (A.d <= hi)).to_numpy()
    c900 = float(np.quantile(A.rv60[scr & (A.t == 900).to_numpy() & np.isfinite(A.rv60).to_numpy()], 2 / 3)); A["busy"] = A.rv60 > np.where(A.t == 900, c900, B.CUT[875][1])
    d875 = set(A.d[(A.t == 875) & A.busy & A.dn]); L = A[A.t == 900]; S = L[L.busy & L.dn]; new = S[~S.d.isin(d875)]; per = {p: cell(new[new.p == p]) for p in PER}; c = cell(new); sc = c.get("score") or 0.0
    pos = all(per[p].get("n", 0) > 0 and per[p]["sold_after"] > 0 for p in PER); word = "TOO FEW" if c.get("n", 0) < 40 else "ADDS" if (pos and c["n"] >= 60 and sc >= 2.0) else "LEANS" if (pos and sc >= 1.0) else "NO"
    out = dict(WORD=word, cut_1500=c900, new_trades=c, new_period=per, new_year={int(v): cell(g) for v, g in new.groupby("y")}, all_1500_signals=cell(S), with_1435_signal=cell(S[S.d.isin(d875)]), baseline_every_busy_1500=cell(L[L.busy]), baseline_every_1500=cell(L), rows_1500=int(len(L)))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    for k, v in out.items(): print(k, v)
