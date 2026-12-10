#!/usr/bin/env python3
"""PREREG_2026-12-08_smh-busy-hour-buy-stress-and-carry_v1.md: SMH busy-hour buy, units, clean day count, chance, years, SPY carry. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
import hov_train2_v1 as O
import xf_train2_v1 as X
RES = os.path.join(HERE, "xs_result_v1.json"); PER = ("check", "build"); COST = 9.0; SPANY = 5.86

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
    WT = {p: weights([q for q in ("early", "check", "build") if q != p]) for p in PER}; R = {}
    for f in ("SPY", "DIA", "SMH"):
        Ds = []
        for p in PER:
            D, Vd = X.load(f, p); wu, wd = WT[p]; D["net"] = sum(np.where(Vd[k] == 1, wu[k], np.where(Vd[k] == -1, -wd[k], 0.0)) for k in H.ALL); D["p"] = p
            if f == "SMH":
                kind, lo, hi, m0, m1, blo = V.PERIODS[p]; c = O.other("SMH", m0, m1, set(int(x) for x in D.d.unique()))[0]; ix = lambda mm: c.reindex(pd.MultiIndex.from_arrays([D.d.to_numpy(), mm])).to_numpy()   # noqa: E731
                D["px"] = ix(D.t.to_numpy()); D["own_c"] = (ix(D.t.to_numpy() + 61) - ix(D.t.to_numpy() + 1)) * 100.0
            Ds.append(D)
        A = pd.concat(Ds, ignore_index=True); scr = np.zeros(len(A), bool)
        for lo, hi in X.SCREEN: scr |= ((A.d >= lo) & (A.d <= hi)).to_numpy()
        own = {s: float(np.quantile(A.rv60[scr & (A.t == s).to_numpy() & np.isfinite(A.rv60).to_numpy()], 2 / 3)) for s in H.SLOTS}; A["busy"] = (A.rv60 > A.t.map(lambda s: B.CUT[s][1])) if f == "SPY" else (A.rv60 > A.t.map(own)); A["y"] = A.d // 10000; R[f] = A[np.isfinite(A.rem)].reset_index(drop=True)
    S = R["SMH"]; ok = np.isfinite(S.own_c); out = dict(units=dict(rows=int(ok.sum()), ratio_rem_to_own=round(float(np.sum(S.rem[ok] * S.own_c[ok]) / np.sum(S.own_c[ok] ** 2)), 4), corr=round(float(np.corrcoef(S.rem[ok], S.own_c[ok])[0, 1]), 4), median_price=round(float(S.px.median()), 1)))
    print("UNITS", out["units"]); buy = {f: R[f][R[f].busy & (R[f].net >= 1 - 1e-9)] for f in R}; spy_d, dia_d = set(buy["SPY"].d), set(buy["DIA"].d); M = buy["SMH"]; only = M[~M.d.isin(spy_d | dia_d)]; shared = M[M.d.isin(spy_d | dia_d)]
    def cell(T, col="rem"):
        if not len(T): return dict(n=0)
        y = T[col].to_numpy() - COST; return dict(n=int(len(T)), days=int(T.d.nunique()), after=round(float(y.mean()), 1), pct_of_price=round(float((T[col] / T.px).mean()), 3) if "px" in T else None, right=round(float((T[col] > 0).mean() * 100)), score=round(H.score(y, T.d.to_numpy()), 2) if len(T) >= 20 else None, per={p: (int((T.p == p).sum()), round(float(T[col][T.p == p].mean() - COST), 1)) for p in PER})
    out["count"] = dict(spy=round(len(spy_d) / SPANY, 1), dia_new=round(len(dia_d - spy_d) / SPANY, 1), smh_new=round(only.d.nunique() / SPANY, 1), total=round(len(spy_d | dia_d | set(M.d)) / SPANY, 1)); print("COUNT", out["count"])
    out["smh_all"] = cell(M); out["smh_only"] = cell(only); out["smh_shared"] = cell(shared); out["smh_only_own_cents"] = cell(only[np.isfinite(only.own_c)], "own_c"); [print(k, out[k]) for k in ("smh_all", "smh_only", "smh_shared", "smh_only_own_cents")]
    rng = np.random.default_rng(20261208); Bz = S[S.busy]
    def chance(T):
        obs = float(T.rem.mean()); pools = {int(y): Bz.rem[Bz.y == y].to_numpy() for y in T.y.unique()}; ns = T.y.value_counts().to_dict(); cnt = 0
        for _ in range(10000): cnt += np.concatenate([rng.choice(pools[int(y)], n, replace=False) for y, n in ns.items()]).mean() >= obs
        return round((cnt + 1) / 10001, 4)
    out["chance"] = dict(all=chance(M), smh_only=chance(only)); print("CHANCE", out["chance"])
    yr = {int(y): (int(len(g)), round(float(g.rem.mean() - COST), 1)) for y, g in only.groupby("y")}; cnt = [v for v in yr.values() if v[0] >= 8]; pos = sum(v[1] > 0 for v in cnt); out["years"] = dict(years=yr, positive=int(pos), counted=len(cnt), passes=bool(len(cnt) >= 3 and pos >= len(cnt) - 1)); print("YEARS", out["years"])
    J = only[["d", "t"]].merge(R["SPY"][["d", "t", "rem", "net", "busy"]], on=["d", "t"], how="left"); out["carry"] = dict(hours=int(len(J)), spy_rows=int(J.rem.notna().sum()), spy_mean_c=round(float(J.rem.mean()), 1), spy_up_pct=round(float((J.rem > 0).mean() * 100)), spy_busy_pct=round(float(J.busy.mean() * 100)), spy_net_mean=round(float(J.net.mean()), 2)); print("CARRY", out["carry"])
    holds = all(v[1] > 0 for v in out["smh_only"]["per"].values()) and out["chance"]["smh_only"] <= 0.05 and out["years"]["passes"]
    out["reading"] = ("SMH-ONLY HOLDS" + (", WORTH PRICING AS SPY CALLS" if (out["carry"]["spy_up_pct"] >= 55 and out["carry"]["spy_mean_c"] > 20) else ", SPY does not carry it")) if holds else "LOWERED: re-trades SPY's days"; print("READING", out["reading"])
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
