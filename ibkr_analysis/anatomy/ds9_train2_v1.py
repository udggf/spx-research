#!/usr/bin/env python3
"""PREREG_2026-12-08_down-side-screen-busy-hours-pool9_v1.md: the 58 measures as down-side states / turns in busy hours. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore ds9_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
RES = os.path.join(HERE, "ds9_result_v1.json"); PER = ("early", "check", "build"); COST = 9.0; YRS = 7.86; HOUR = (635, 695, 755, 815, 875); GRID = tuple(range(585, 900, 5)); NM = V.CTX + V.M1; N2 = "N2 RSI 1-hour turns low"; BAR, LEAN = 3.7, 3.0


def turned(st, d, t):
    """state on, and its current run began with a switch-on inside the day (W.newvotes, generalised)"""
    prev_ok = np.r_[False, (d[1:] == d[:-1]) & (t[1:] - t[:-1] == 5)]; cont = np.r_[False, st[:-1]] & prev_ok; start = st & ~cont; run = np.cumsum(start); tu = np.zeros(run.max() + 1, bool); tu[run[start & prev_ok]] = True
    return st & tu[run]


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    assert tuple(H.SLOTS) == HOUR and len(NM) == 58; H.SLOTS = list(GRID); P = {}
    try:
        for p in PER: P[p] = H.load(*V.PERIODS[p])
    finally: H.SLOTS = list(HOUR)
    Fb = P["build"][1]; cuts = []
    for j in range(58):
        c = Fb[:, j]; c = c[np.isfinite(c)]; cuts.append(tuple(np.quantile(c, [1 / 3, 2 / 3])) if len(np.unique(c)) > 6 else (0.0, 0.0))
    parts = []; S = {}                                              # S[(j, side, form)] -> bool over the stacked busy :35 rows
    for p in PER:
        D, F, Vd = P[p]; d, t = D.d.to_numpy(), D.t.to_numpy(); assert (np.diff(d) >= 0).all(); hr = np.isin(t, HOUR); Dh = D[hr].copy(); Dh["p"] = p; Dh["rv60"] = B.rv60_of(p, Dh); busy = (Dh.rv60 > Dh.t.map(lambda s: B.CUT[s][1])).to_numpy()
        Dh["n2"] = (np.asarray(Vd[N2]) == -1)[hr]; parts.append(Dh[busy])
        for j in range(58):
            x = F[:, j].astype(float); lo, hi = cuts[j]
            for side, st in (("HIGH", x > hi), ("LOW", x < lo)):
                st = st & np.isfinite(x)
                for form, v in (("is", st), ("turned", turned(st, d, t))): S.setdefault((j, side, form), []).append(v[hr][busy])
    A = pd.concat(parts, ignore_index=True); HO.refuse(A.d.to_numpy(), "down-side screen"); A["y"] = A.d // 10000; sold = -A.exc.to_numpy(); dd = A.d.to_numpy(); pp = A.p.to_numpy(); rows = []
    for (j, side, form), v in S.items():
        m = np.concatenate(v); n = [int((m & (pp == p)).sum()) for p in PER]
        if m.sum() < 80 or min(n) < 15: continue
        means = [float(sold[m & (pp == p)].mean()) for p in PER]; rows.append(dict(measure=NM[j], j=j, state="%s %s" % (form, side), n=n, means=[round(x, 1) for x in means], mean=round(float(sold[m].mean()), 1), score=round(H.score(sold[m], dd[m]), 2), same=bool(all(x > 0 for x in means))))
    R = pd.DataFrame(rows).sort_values("score", ascending=False).reset_index(drop=True); R["word"] = np.where(R.same & (R.score >= BAR), "PASS", np.where(R.same & (R.score >= LEAN), "LEAN", "-"))
    ctl = A[A.n2]; control = dict(n=int(len(ctl)), sold_exc=round(float(-ctl.exc.mean()), 1), score=round(H.score(-ctl.exc.to_numpy(), ctl.d.to_numpy()), 2)); out = dict(tried=int(len(R)), busy_hours=int(len(A)), control_rsi_vote=control, VOID=bool(control["score"] < 2.5),
                                                                                                                                                                              passes=R[R.word == "PASS"].to_dict("records"), leans=R[R.word == "LEAN"].to_dict("records"), top=R.head(20).to_dict("records"), step2={})
    for r in R[R.word.isin(["PASS", "LEAN"])].to_dict("records"):
        form, side = r["state"].split(); m = np.concatenate(S[(r["j"], side, form)]); X = A[m & ~A.n2.to_numpy()]; y = -X.rem.to_numpy() - COST; yrs = [(int(v), int(len(g)), round(float((-g.rem - COST).mean()), 1)) for v, g in X.groupby("y") if len(g) >= 8]
        sc = round(H.score(y, X.d.to_numpy()), 2) if len(X) >= 20 else None; neg = sum(a <= 0 for _, _, a in yrs)
        ok = r["word"] == "PASS" and len(X) >= 60 and y.mean() > 0 and (sc or 0) >= 2.0 and neg <= 1
        out["step2"]["%s | %s" % (r["measure"], r["state"])] = dict(word=r["word"], new_hours=int(len(X)), a_year=round(len(X) / YRS, 1), new_days_a_year=round(X.d.nunique() / YRS, 1), sold_after=round(float(y.mean()), 1) if len(X) else None, score=sc, years=yrs, NEW_DOWN_SIGNAL=bool(ok),
                                                                   overlap_with_rsi=int((m & A.n2.to_numpy()).sum()))
    out["READING"] = "VOID (control failed)" if out["VOID"] else ("NEW DOWN SIGNAL: " + ", ".join(k for k, v in out["step2"].items() if v["NEW_DOWN_SIGNAL"])) if any(v["NEW_DOWN_SIGNAL"] for v in out["step2"].values()) else "NO NEW DOWN SIGNAL"
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    print(out["READING"], "| tried", out["tried"], "busy hours", out["busy_hours"], "| control", control)
    for r in R.head(14).to_dict("records"): print("  %-32s %-12s score %+5.2f mean %6.1f means %s n %s %s" % (r["measure"][:32], r["state"], r["score"], r["mean"], r["means"], r["n"], r["word"]))
    print("bottom (buy side, for reference)"); [print("  %-32s %-12s score %+5.2f means %s n %s" % (r["measure"][:32], r["state"], r["score"], r["means"], r["n"])) for r in R.tail(4).to_dict("records")]
    for k, v in out["step2"].items(): print("step 2", k, v)
