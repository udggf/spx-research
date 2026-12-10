#!/usr/bin/env python3
"""PREREG_2026-12-08_rsi-down-sell-every-5-minutes_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore rd5_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
RES = os.path.join(HERE, "rd5_result_v1.json"); PER = ("early", "check", "build"); COST = 9.0; SCREEN = ((20190102, 20201222), (20220110, 20231229)); YRS = 7.86
HOUR = (635, 695, 755, 815, 875); T5 = tuple(range(630, 900, 5)); N2 = "N2 RSI 1-hour turns low"


def cell(X):
    n = len(X)
    if not n: return dict(n=0)
    y = -X.rem.to_numpy() - COST; return dict(n=int(n), days=int(X.d.nunique()), sold_after=round(float(y.mean()), 1), right=round(float((X.rem < 0).mean() * 100)), score=round(H.score(y, X.d.to_numpy()), 2) if n >= 20 else None)


def take(C, blocked):
    keep = []; last = {}
    for r in C.itertuples():
        d, t = int(r.d), int(r.t); ok = all(abs(t - x) >= 60 for x in blocked.get(d, [])) and (t - last.get(d, -999) >= 60); keep.append(ok)
        if ok: last[d] = t
    return C[np.array(keep, bool)] if len(C) else C


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    assert tuple(H.SLOTS) == HOUR; H.SLOTS = list(T5); rows = []
    try:
        for p in PER:
            D, F, Vd = H.load(*V.PERIODS[p]); D = D.copy(); D["dn"] = np.asarray(Vd[N2]) == -1; D["p"] = p; D["rv60"] = B.rv60_of(p, D); rows.append(D)
    finally: H.SLOTS = list(HOUR)
    A = pd.concat(rows, ignore_index=True); HO.refuse(A.d.to_numpy(), "RSI-down 5-minute grids"); A["y"] = A.d // 10000; scr = np.zeros(len(A), bool)
    for lo, hi in SCREEN: scr |= ((A.d >= lo) & (A.d <= hi)).to_numpy()
    cut = {s: (B.CUT[s][1] if s in HOUR else float(np.quantile(A.rv60[scr & (A.t == s).to_numpy() & np.isfinite(A.rv60).to_numpy()], 2 / 3))) for s in T5}
    A["busy"] = A.rv60 > A.t.map(cut); Sg = A[A.busy & A.dn].sort_values(["d", "t"]); ph = {}
    for f in range(0, 60, 5):
        X = Sg[Sg.t % 60 == f]; ph[f] = dict(**cell(X), period={p: cell(X[X.p == p]) for p in PER})
    oth = [ph[f]["sold_after"] for f in ph if f != 35]; base = ph[35]["sold_after"]; npos = int(sum(a > 0 for a in oth)); med = float(np.median(oth))
    grid = "ROBUST" if (npos >= 9 and base > 0 and med >= 0.5 * base) else "GRID-SPECIFIC" if (npos <= 5 or med <= 0) else "MIXED"
    hour = Sg[Sg.t.isin(HOUR)]; ht = {int(d): sorted(g.t.astype(int)) for d, g in hour.groupby("d")}; add = take(Sg[~Sg.t.isin(HOUR)], ht); per = {p: cell(add[add.p == p]) for p in PER}; c = cell(add); sc = c.get("score") or 0.0
    pos = all(per[p].get("n", 0) > 0 and per[p]["sold_after"] > 0 for p in PER); word = "TOO FEW" if c.get("n", 0) < 40 else "ADDS" if (pos and c["n"] >= 60 and sc >= 2.0) else "LEANS" if (pos and sc >= 1.0) else "NO"
    out = dict(GRID=grid, others_positive=npos, others_median=round(med, 1), filed_35=base, phase=ph, ADDED=word, added=c, added_period=per, hourly=cell(hour), hourly_period={p: cell(hour[hour.p == p]) for p in PER},
               hourly_year={int(v): cell(g) for v, g in hour.groupby("y")}, phase_year_positive={f: int(sum(cell(g)["sold_after"] > 0 for v, g in Sg[Sg.t % 60 == f].groupby("y") if len(g) >= 8)) for f in ph},
               phase_years_counted={f: int(sum(len(g) >= 8 for v, g in Sg[Sg.t % 60 == f].groupby("y"))) for f in ph}, baseline_every_busy_slot=cell(A[A.busy]))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    print("GRID", grid, "others positive", npos, "median", round(med, 1), "| :35", base); print("phases", {f: (ph[f]["n"], ph[f]["sold_after"], ph[f]["score"]) for f in ph})
    print("years positive / counted", out["phase_year_positive"], out["phase_years_counted"]); print("ADDED", word, c, per); print("hourly", out["hourly"], out["hourly_period"]); print("baseline", out["baseline_every_busy_slot"])
