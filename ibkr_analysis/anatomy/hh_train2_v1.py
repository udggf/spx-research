#!/usr/bin/env python3
"""PREREG_2026-12-08_busy-hour-buy-half-hour-slots_v1.md: the busy-hour buy read on the half hours, SPY shares. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
RES = os.path.join(HERE, "hh_result_v1.json"); PER = ("early", "check", "build"); HALF = (665, 725, 785, 845); COST = 9.0; SCREEN = ((20190102, 20201222), (20220110, 20231229)); YRS = 7.86


def cell(X):
    n = len(X)
    if not n: return dict(n=0)
    y = X.rem.to_numpy() - COST; return dict(n=int(n), days=int(X.d.nunique()), after=round(float(y.mean()), 1), right=round(float((X.rem > 0).mean() * 100)), score=round(H.score(y, X.d.to_numpy()), 2) if n >= 20 else None)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    HOUR = tuple(H.SLOTS); P = {p: H.load(*V.PERIODS[p]) for p in PER}

    def weights(ps):
        def sc(k, st, sign):
            x = np.concatenate([P[p][0].exc.to_numpy()[P[p][2][k] == st] * sign for p in ps]); d = np.concatenate([P[p][0].d.to_numpy()[P[p][2][k] == st] for p in ps]); return round(max(round(H.score(x, d), 2), 0.0), 1)
        return {k: sc(k, 1, 1.0) for k in H.ALL}, {k: sc(k, -1, -1.0) for k in H.ALL}
    WT = {p: weights([q for q in PER if q != p]) for p in PER}; hr, hf = [], []
    for p in PER:
        D, F, Vd = P[p]; D = D.copy(); wu, wd = WT[p]; D["net"] = sum(np.where(Vd[k] == 1, wu[k], np.where(Vd[k] == -1, -wd[k], 0.0)) for k in H.ALL); D["rv60"] = B.rv60_of(p, D); D["p"] = p; hr.append(D)
    H.SLOTS = list(HALF)
    try:
        for p in PER:
            D, F, Vd = H.load(*V.PERIODS[p]); D = D.copy(); wu, wd = WT[p]; D["net"] = sum(np.where(Vd[k] == 1, wu[k], np.where(Vd[k] == -1, -wd[k], 0.0)) for k in H.ALL); D["rv60"] = B.rv60_of(p, D); D["p"] = p; hf.append(D)
    finally: H.SLOTS = list(HOUR)
    Hr = pd.concat(hr, ignore_index=True); Hf = pd.concat(hf, ignore_index=True); HO.refuse(Hf.d.to_numpy(), "half-hour slots"); assert set(Hf.t) == set(HALF)
    Hr = Hr[Hr.rv60 > Hr.t.map(lambda s: B.CUT[s][1])]; scr = np.zeros(len(Hf), bool)
    for lo, hi in SCREEN: scr |= ((Hf.d >= lo) & (Hf.d <= hi)).to_numpy()
    cut = {s: float(np.quantile(Hf.rv60[scr & (Hf.t == s).to_numpy() & np.isfinite(Hf.rv60).to_numpy()], 2 / 3)) for s in HALF}; Hf["busy"] = Hf.rv60 > Hf.t.map(cut); Hf["y"] = Hf.d // 10000
    out = dict(half_cuts=cut, baseline_every_busy_half_hour=cell(Hf[Hf.busy]), forms={})
    for nm, bar in (("2 points", 2.0), ("1 point", 1.0)):
        hour = Hr[Hr.net >= bar - 1e-9]; ht = {}
        for d, g in hour.groupby("d"): ht[int(d)] = sorted(g.t.astype(int))
        C = Hf[Hf.busy & (Hf.net >= bar - 1e-9)].sort_values(["d", "t"]); take = []; last = {}
        for r in C.itertuples():
            d, t = int(r.d), int(r.t); ok = all(abs(t - x) >= 60 for x in ht.get(d, [])) and (t - last.get(d, -999) >= 60)
            take.append(ok)
            if ok: last[d] = t
        C = C.assign(taken=take); T = C[C.taken]; new = T[~T.d.isin(set(hour.d))]; per = {p: cell(T[T.p == p]) for p in PER}; c = cell(T); sc = c.get("score") or 0.0
        pos = all(per[p].get("n", 0) > 0 and per[p]["after"] > 0 for p in PER)
        word = "TOO FEW" if c.get("n", 0) < 40 else "ADDS" if (pos and c["n"] >= 60 and sc >= 2.0) else "LEANS" if (pos and sc >= 1.0) else "NO"
        out["forms"][nm] = dict(WORD=word, hourly=cell(hour), hourly_days_a_year=round(hour.d.nunique() / YRS, 1), all_half_signals=cell(C), taken=c, taken_period=per, taken_a_year=round(len(T) / YRS, 1),
                                new_days=cell(new), new_days_a_year=round(new.d.nunique() / YRS, 1), new_days_period={p: cell(new[new.p == p]) for p in PER},
                                slot={int(s): cell(g) for s, g in T.groupby("t")}, year={int(y): cell(g) for y, g in T.groupby("y")})
        if bar == 2.0: C.to_csv(os.path.join(HERE, "hh_trades_v1.csv"), index=False)
        print(nm, word, json.dumps(out["forms"][nm]))
    print("cuts", cut, "baseline", out["baseline_every_busy_half_hour"]); json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
