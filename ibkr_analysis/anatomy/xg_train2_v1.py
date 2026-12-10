#!/usr/bin/env python3
"""PREREG_2026-12-08_busy-hour-buy-more-funds_v1.md: frozen card, 1 point, busy hours, on GLD / TLT / XLK / SMH / XLE / XLF (and SPY, DIA, QQQ, IWM for the day count). ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
import hov_train2_v1 as O
import xf_train2_v1 as X
RES = os.path.join(HERE, "xg_result_v1.json"); NEW = ("GLD", "TLT", "XLK", "SMH", "XLE", "XLF"); OLD = ("DIA", "QQQ", "IWM"); PER = ("check", "build"); COST = 9.0; YRS_SPAN = 5.86


def cell(M):
    n = len(M)
    if not n: return dict(n=0)
    y = M.rem.to_numpy() - COST; return dict(n=int(n), days=int(M.d.nunique()), after=round(float(y.mean()), 1), pct=round(float((y / M.px.to_numpy()).mean()), 3), right=round(float((M.rem > 0).mean() * 100)), score=round(H.score(y, M.d.to_numpy()), 2) if n >= 20 else None)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    P = {p: H.load(*V.PERIODS[p]) for p in ("early", "check", "build")}

    def weights(ps):
        def sc(k, st, sign):
            x = np.concatenate([P[p][0].exc.to_numpy()[P[p][2][k] == st] * sign for p in ps]); d = np.concatenate([P[p][0].d.to_numpy()[P[p][2][k] == st] for p in ps]); return round(max(round(H.score(x, d), 2), 0.0), 1)
        return {k: sc(k, 1, 1.0) for k in H.ALL}, {k: sc(k, -1, -1.0) for k in H.ALL}
    WT = {p: weights([q for q in ("early", "check", "build") if q != p]) for p in PER}; rows = []
    for f in ("SPY",) + OLD + NEW:
        Ds = []
        for p in PER:
            D, Vd = X.load(f, p); wu, wd = WT[p]; D["net"] = sum(np.where(Vd[k] == 1, wu[k], np.where(Vd[k] == -1, -wd[k], 0.0)) for k in H.ALL); D["p"] = p; kind, lo, hi, m0, m1, blo = V.PERIODS[p]
            if f == "SPY": D["px"] = 100.0 * 1.0
            else:
                c = O.other(f, m0, m1, set(int(x) for x in D.d.unique()))[0]; D["px"] = c.reindex(pd.MultiIndex.from_arrays([D.d.to_numpy(), D.t.to_numpy()])).to_numpy()   # dollars; cents / dollars = % of price
            Ds.append(D)
        A = pd.concat(Ds, ignore_index=True); A["f"] = f; scr = np.zeros(len(A), bool)
        for lo, hi in X.SCREEN: scr |= ((A.d >= lo) & (A.d <= hi)).to_numpy()
        own = {s: float(np.quantile(A.rv60[scr & (A.t == s).to_numpy() & np.isfinite(A.rv60).to_numpy()], 2 / 3)) for s in H.SLOTS}; A["busy"] = (A.rv60 > A.t.map(lambda s: B.CUT[s][1])) if f == "SPY" else (A.rv60 > A.t.map(own)); rows.append(A[np.isfinite(A.rem)]); print(f, "rows", len(A), flush=True)
    A = pd.concat(rows, ignore_index=True); A["y"] = A.d // 10000; out = dict(funds={}); word = {}
    for f in OLD + NEW:
        Xf = A[A.f == f]; M = Xf[Xf.busy & (Xf.net >= 1 - 1e-9)]; c = cell(M); per = {p: cell(M[M.p == p]) for p in PER}; yr = {int(y): cell(g) for y, g in M.groupby("y")}; cnt = [v for v in yr.values() if v["n"] >= 10]; ypos = sum(v["after"] > 0 for v in cnt)
        pos = all(per[p].get("n", 0) > 0 and per[p]["after"] > 0 for p in PER); sc = c.get("score") or 0.0
        w = "TOO FEW" if c.get("n", 0) < 40 else "CARRIES" if (pos and c["n"] >= 60 and sc >= 2.0 and ypos >= len(cnt) - 1) else "LEANS" if (pos and sc >= 1.0) else "NO"; word[f] = w
        out["funds"][f] = dict(WORD=w, pooled=c, period=per, year={k: (v["n"], v.get("after")) for k, v in yr.items()}, years_positive="%d of %d" % (ypos, len(cnt)), baseline_every_busy_hour=cell(Xf[Xf.busy]), median_price=round(float(Xf.px.median()), 1), slot={int(s): (len(g), round(float(g.rem.mean() - COST), 1)) for s, g in M.groupby("t")})
        print(f, json.dumps(out["funds"][f]), flush=True)
    have = set(); steps = []
    for f in ("SPY", "DIA") + tuple(g for g in ("QQQ", "IWM") + NEW if word[g] in ("CARRIES", "LEANS")):
        M = A[(A.f == f) & A.busy & (A.net >= 1 - 1e-9)]; new = M[~M.d.isin(have)]; have |= set(M.d); steps.append(dict(fund=f, word=word.get(f, "part 4"), days_a_year=round(M.d.nunique() / YRS_SPAN, 1), new_days_a_year=round(new.d.nunique() / YRS_SPAN, 1), new_days=cell(new), total_days_a_year=round(len(have) / YRS_SPAN, 1)))
        print("STEP", json.dumps(steps[-1]), flush=True)
    out["day_count"] = steps; json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
