#!/usr/bin/env python3
"""PREREG_2026-12-08_put-candidate-qqq-carrier-shares_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore pqc_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hov_train2_v1 as O
import holdout_2021 as HO
import vbs_train2_v1 as S2
RES = os.path.join(HERE, "pqc_result_v1.json"); PER = ("check", "build"); SLOTS = S2.HOUR


def stat(x, d):
    return dict(n=int(len(x)), mean_pct=round(float(x.mean()) * 100, 4), right=round(float((x > 0).mean() * 100)), score=round(float(H.score(x, d)), 2) if len(x) >= 20 else None)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    rows = []; ks = {}
    for p in PER:
        P = S2.period(p); F = S2.filed(p); days = P["days"]; kind, lo, hi, m0, m1, blo = V.PERIODS[p]
        qc = O.other("QQQ", m0, m1, set(int(x) for x in days[HO.keep(days)]))[0].unstack("m").reindex(index=days, columns=range(571, 961)).to_numpy(float); sc = P["Cc"]
        mv = lambda C, k: C[:, k + 61] / C[:, k + 1] - 1.0   # noqa: E731
        a = np.concatenate([np.c_[mv(sc, int(t) - 571), mv(qc, int(t) - 571)] for t in SLOTS if int(t) - 571 + 61 < 390]); a = a[np.isfinite(a).all(1)]; k = float(np.abs(a[:, 1]).mean() / np.abs(a[:, 0]).mean()); ks[p] = round(k, 3)
        for d_, t_ in zip(F.d.to_numpy(), F.t.to_numpy()):
            di = np.searchsorted(days, d_); j = int(t_) - 571; s, q = -mv(sc, j)[di], -mv(qc, j)[di]
            if np.isfinite(s) and np.isfinite(q): rows.append((p, int(d_), int(t_), s, q, q / k))
    T = pd.DataFrame(rows, columns=["p", "d", "t", "spy", "qqq", "qs"]); T["y"] = T.d // 10000; T["diff"] = T.qs - T.spy; T["raw"] = T.qqq - T.spy
    def block(G): d = G.d.to_numpy(); return dict(spy=stat(G.spy.to_numpy(), d), qqq=stat(G.qqq.to_numpy(), d), qqq_scaled=stat(G.qs.to_numpy(), d), diff_scaled=stat(G["diff"].to_numpy(), d), diff_raw=stat(G.raw.to_numpy(), d))
    al = block(T); per = {p: block(T[T.p == p]) for p in PER}; ok = all(per[p]["diff_scaled"]["mean_pct"] > 0 for p in PER); sc_ = al["diff_scaled"]["score"]
    word = "TOO FEW" if len(T) < 60 else "QQQ CARRIES MORE" if ok and sc_ >= 2.0 else "LEANS" if ok and sc_ >= 1.0 else "NO GAIN"
    out = dict(WORD=word, k=ks, all=al, period=per, year={int(y): block(g) for y, g in T.groupby("y")}, corr=round(float(np.corrcoef(T.spy, T.qqq)[0, 1]), 3))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    for kk, v in out.items(): print(kk, v)
