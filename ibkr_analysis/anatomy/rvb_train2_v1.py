#!/usr/bin/env python3
"""PREREG_2026-12-08_rsi-down-split-by-prior-vector-break_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore rvb_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import vbs_train2_v1 as S2
RES = os.path.join(HERE, "rvb_result_v1.json"); PER = S2.PER; COST = 9.0


def cell(T):
    if not len(T): return dict(n=0)
    y = -T.rem.to_numpy() - COST; return dict(n=int(len(T)), after=round(float(y.mean()), 1), pct=round(float(y.mean()) / 680, 3), right=round(float((T.rem < 0).mean() * 100)), score=round(float(H.score(y, T.d.to_numpy())), 2) if len(T) >= 20 else None)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    rows = []
    for p in PER:
        P = S2.period(p); F = S2.filed(p); X = P["X"]; fire = S2.early_sell(*P["a"]) & (np.arange(len(X)) >= 300); bd, bm = X.di.to_numpy()[fire], X.m.to_numpy()[fire]; br = {}
        for d_, m_ in zip(bd, bm): br.setdefault(int(d_), []).append(int(m_))
        for d_, t_ in zip(F.d.to_numpy(), F.t.to_numpy()):
            di = np.searchsorted(P["days"], d_); k = int(t_) - 571; e, x = P["Cc"][di, k + 1], P["Cc"][di, k + 61]
            if np.isfinite(e) and np.isfinite(x): rows.append((int(d_), int(t_), (x / e - 1) * 68000.0, p, sum(t_ - 60 <= m_ <= t_ for m_ in br.get(int(d_), []))))
    T = pd.DataFrame(rows, columns=["d", "t", "rem", "p", "nb"]); T["y"] = T.d // 10000; T["brk"] = T.nb > 0; A, Bn = T[T.brk], T[~T.brk]; y = -T.rem.to_numpy() - COST
    per = {p: dict(with_break=cell(A[A.p == p]), without=cell(Bn[Bn.p == p])) for p in PER}; c_per = all(per[p]["with_break"].get("n", 0) > 0 and per[p]["with_break"]["after"] > per[p]["without"]["after"] for p in PER)
    rng = np.random.default_rng(89); obs = y[T.brk.to_numpy()].mean() - y[~T.brk.to_numpy()].mean(); lab = T.brk.to_numpy(); yy = T.y.to_numpy(); dr = []
    for _ in range(2000):
        s = lab.copy()
        for v in np.unique(yy): ix = np.flatnonzero(yy == v); s[ix] = rng.permutation(s[ix])
        dr.append(y[s].mean() - y[~s].mean())
    pch = float((np.array(dr) >= obs).mean()); yrs = {int(v): dict(with_break=cell(g[g.brk]), without=cell(g[~g.brk])) for v, g in T.groupby("y")}; cy = [v["with_break"] for v in yrs.values() if v["with_break"].get("n", 0) >= 15]; c_y = sum(v["after"] > 0 for v in cy) >= 4
    c_n = len(A) >= 60; c_p = pch < 0.05; k = sum([c_n, c_per, c_p, c_y]); word = "TOO FEW" if len(A) < 40 else "CONFIRMS" if k == 4 else "LEANS" if k == 3 else "NO"
    first = T.sort_values(["d", "t"]).groupby("d").head(1)
    out = dict(WORD=word, checks=dict(n60=c_n, periods=c_per, chance=c_p, years=c_y), all=cell(T), with_break=cell(A), without=cell(Bn), gap=round(float(obs), 1), p=pch, period=per, year=yrs, slot={int(t_): dict(with_break=cell(g[g.brk]), without=cell(g[~g.brk])) for t_, g in T.groupby("t")},
               dose={"0": cell(T[T.nb == 0]), "1": cell(T[T.nb == 1]), "2+": cell(T[T.nb >= 2])}, first_of_day=dict(with_break=cell(first[first.brk]), without=cell(first[~first.brk])))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    for kk, v in out.items(): print(kk, v)
