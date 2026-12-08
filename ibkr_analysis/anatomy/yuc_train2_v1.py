#!/usr/bin/env python3
"""PREREG_2026-12-08_yearly-upkeep-card_v1.md: sides kept by their last two years, weight 1, walked forward; vs frozen form and v3. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
RES = os.path.join(HERE, "yuc_result_v1.json"); COST = 9.0; SRC = ("early", "check", "build"); SPAN = dict(early=(20170103, 20181231), check=(20190102, 20201222), build=(20220110, 20251119)); YRS = [2017, 2018, 2019, 2020, 2022, 2023, 2024, 2025]; TEST = YRS[2:]


def cell(X, sign=1.0):
    n = len(X)
    if not n: return dict(n=0)
    y = X.rem.to_numpy() * sign - COST; return dict(n=int(n), after=round(float(y.mean()), 1), right=round(float((y > -COST).mean() * 100)), score=round(H.score(y, X.d.to_numpy()), 2) if n >= 20 else None)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    P = {p: H.load(*V.PERIODS[p]) for p in SRC}; rows = []

    def weights(ps):
        def sc(k, st, sign):
            x = np.concatenate([P[p][0].exc.to_numpy()[P[p][2][k] == st] * sign for p in ps]); d = np.concatenate([P[p][0].d.to_numpy()[P[p][2][k] == st] for p in ps]); return round(max(round(H.score(x, d), 2), 0.0), 1)
        return {k: sc(k, 1, 1.0) for k in H.ALL}, {k: sc(k, -1, -1.0) for k in H.ALL}
    for p in SRC:
        D, F, Vd = P[p]; D = D.copy(); wu, wd = weights([q for q in SRC if q != p])
        for k in H.ALL: D["v_" + k] = np.asarray(Vd[k]).astype(int)
        D["net"] = sum(np.where(D["v_" + k] == 1, wu[k], np.where(D["v_" + k] == -1, -wd[k], 0.0)) for k in H.ALL)
        lo, hi = SPAN[p]; D = D[(D.d >= lo) & (D.d <= hi)].reset_index(drop=True); rv = B.rv60_of(p, D); D = D[(rv > D.t.map(lambda s: B.CUT[s][1]).to_numpy()) & np.isfinite(D.rem.to_numpy()) & np.isfinite(D.exc.to_numpy())].reset_index(drop=True); rows.append(D)
    A = pd.concat(rows, ignore_index=True); HO.refuse(A.d.to_numpy(), "yearly upkeep"); A["y"] = A.d // 10000; SIDES = [(k, "up", 1) for k in H.ALL] + [(k, "down", -1) for k in H.ALL]; kept = {}; A["ub"] = False; A["us"] = False
    for y in TEST:
        look = YRS[YRS.index(y) - 2:YRS.index(y)]; L = A[A.y.isin(look)]; ku, kd = [], []
        for k, nm, st in SIDES:
            S = L[L["v_" + k] == st]
            if len(S) >= 20 and float((S.exc * st).mean()) > 0: (ku if st == 1 else kd).append(k)
        kept[y] = dict(look_back=look, up=ku, down=kd); m = (A.y == y).to_numpy(); up = np.zeros(len(A), bool); dn = np.zeros(len(A), bool)
        for k in ku: up |= (A["v_" + k] == 1).to_numpy()
        for k in kd: dn |= (A["v_" + k] == -1).to_numpy()
        A.loc[m & up & ~dn, "ub"] = True; A.loc[m & dn & ~up, "us"] = True; print(y, "look-back", look, "| up kept:", ku, "| down kept:", kd)
    T = A[A.y.isin(TEST)]; V3U = [k for k in H.ALL if k.startswith(("G2", "F4", "N1", "F3"))]; V3D = [k for k in H.ALL if k.startswith(("N2", "N3", "N4"))]
    v3 = np.any([(T["v_" + k] == 1).to_numpy() for k in V3U], axis=0) & ~np.any([(T["v_" + k] == -1).to_numpy() for k in V3D], axis=0)
    forms = dict(upkeep_buy=(T[T.ub], 1.0), frozen_buy=(T[T.net >= 1 - 1e-9], 1.0), v3_buy=(T[v3], 1.0), upkeep_sell=(T[T.us], -1.0)); out = dict(kept=kept, v3_up=V3U, v3_down=V3D)
    for nm, (X, sg) in forms.items():
        out[nm] = dict(all=cell(X, sg), **{str(y): cell(X[X.y == y], sg) for y in TEST}); print("%-12s all %s | %s" % (nm, tuple(out[nm]["all"].get(k) for k in ("n", "after", "right", "score")), {y: (out[nm][str(y)].get("n"), out[nm][str(y)].get("after")) for y in TEST}))
    u, f = out["upkeep_buy"], out["frozen_buy"]; pos = sum((u[str(y)].get("after") or -1) > 0 for y in TEST); hi = sum((u[str(y)].get("after") or -1e9) > (f[str(y)].get("after") or 0) for y in TEST)
    holds = u["all"]["after"] > 0 and (u["all"]["score"] or 0) >= 2.0 and pos >= 5; better = holds and u["all"]["after"] - f["all"]["after"] >= 10 and hi >= 4
    out["verdict"] = dict(years_positive=int(pos), years_above_frozen=int(hi), diff=round(u["all"]["after"] - f["all"]["after"], 1), word="HOLDS, BETTER THAN FROZEN" if better else "HOLDS, NOT BETTER" if holds else "DOES NOT HOLD"); print("VERDICT", out["verdict"])
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
