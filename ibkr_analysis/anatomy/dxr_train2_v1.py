#!/usr/bin/env python3
"""PREREG_2026-12-09_dix-regime-label-on-held-signals_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore dxr_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import wv11_train2_v2 as P11
import dix2_train2_v1 as D2
RES = os.path.join(HERE, "dxr_result_v1.json"); PER = P11.PER; COST = 9.0


def cell(G, side):
    if len(G) < 20: return dict(n=int(len(G)))
    y = side * G.rem.to_numpy() - COST; sc = float(H.score(y, G.d.to_numpy())); return dict(n=int(len(G)), days=int(G.d.nunique()), after=round(float(y.mean()), 1), pct=round(float(y.mean()) / 680, 3), right=round(float((y > -COST).mean() * 100)), score=round(sc, 2), se=round(abs(float(y.mean()) / sc), 2) if sc else None)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    R = pd.concat([P11.period(p) for p in PER], ignore_index=True); rk = D2.ranks(250); sig = pd.Series(rk.to_numpy()[:-1], index=rk.index.to_numpy()[1:])
    R["rank"] = sig.reindex(R.d.to_numpy()).to_numpy(); R = R[np.isfinite(R["rank"])]; R["high"] = R["rank"] >= 2 / 3; out = {}
    for nm, S, side in (("BUY busy, net 1+", R[R.busy & (R.net >= 1 - 1e-9)], 1), ("SELL busy, RSI down", R[R.busy & (R.N2 == -1)], -1)):
        h, o = cell(S[S.high], side), cell(S[~S.high], side); z = (h["after"] - o["after"]) / np.hypot(h["se"], o["se"]) if h.get("se") and o.get("se") else None
        per = {p: (cell(S[S.high & (S.p == p)], side).get("after"), cell(S[~S.high & (S.p == p)], side).get("after")) for p in PER}; gaps = [a - b for a, b in per.values() if a is not None and b is not None]
        same = z is not None and sum(np.sign(g) == np.sign(z) for g in gaps) >= 2
        word = "DIFFERENT" if z is not None and abs(z) >= 2 and same and h["n"] >= 40 and o["n"] >= 40 else "SAME"
        out[nm] = dict(WORD=word, high=h, other=o, z_high_minus_other=None if z is None else round(float(z), 2), periods_high_other=per)
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    for k, v in out.items(): print(k, v)
