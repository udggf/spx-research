#!/usr/bin/env python3
"""PREREG_2026-12-08_outside-votes-in-busy-hours_v1.md: the nine outside measures of hov, busy hours only, two steps. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
import hov_train2_v1 as O
RES = os.path.join(HERE, "ovb_result_v1.json"); SPAN = dict(check=(20190102, 20201222), build=(20220110, 20251119))

if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    rows = []; HM = {}
    for p in ("check", "build"):
        D = H.load(*V.PERIODS[p])[0].copy(); HM[p] = O.measures(D, V.PERIODS[p]); D["i"] = np.arange(len(D)); lo, hi = SPAN[p]; ins = ((D.d >= lo) & (D.d <= hi)).to_numpy(); rv = np.full(len(D), np.nan); rv[ins] = B.rv60_of(p, D[ins].reset_index(drop=True))
        D["busy"] = ins & (rv > D.t.map(lambda s: B.CUT[s][1]).to_numpy()) & np.isfinite(D.exc.to_numpy()); D["src"] = p; rows.append(D)
    fin = np.isfinite(HM["check"][0]["UVXY"]) & np.isfinite(HM["check"][0]["SPY"]); b = float(np.polyfit(HM["check"][0]["SPY"][fin], HM["check"][0]["UVXY"][fin], 1)[0]); M = []
    for p in ("check", "build"):
        h1, op = HM[p]; M.append(np.column_stack([h1["QQQ"] - h1["SPY"], h1["IWM"] - h1["SPY"], op["QQQ"] - op["SPY"], op["IWM"] - op["SPY"], np.mean([h1[s] for s in O.BIG], axis=0) - h1["SPY"], h1["SMH"] - h1["SPY"], h1["HYG"], h1["TLT"], h1["UVXY"] - b * h1["SPY"]]))
    A = pd.concat(rows, ignore_index=True); X = np.vstack(M); keep = A.busy.to_numpy(); A = A[keep].reset_index(drop=True); X = X[keep]; HO.refuse(A.d.to_numpy(), "outside votes busy")
    per = np.where(A.d < 20210101, "2019-20", np.where(A.d < 20240101, "2022-23", "2024-25")); s1 = per != "2024-25"; exc = A.exc.to_numpy(); d = A.d.to_numpy(); out = dict(rows={k: int((per == k).sum()) for k in ("2019-20", "2022-23", "2024-25")}, uvxy_slope=round(b, 3), tries=[], step2=[])
    oth = {"2019-20": "2022-23", "2022-23": "2019-20"}
    for j, nm in enumerate(O.NAMES):
        col = X[:, j]; cut = {k: np.nanquantile(col[per == k], [1 / 3, 2 / 3]) for k in oth}; call = np.nanquantile(col[s1], [1 / 3, 2 / 3])
        for state, side in (("HIGH", 1), ("LOW", 0)):
            m = np.zeros(len(A), bool)
            for k in oth: m |= (per == k) & ((col > cut[oth[k]][1]) if side else (col < cut[oth[k]][0]))
            ns = [int((m & (per == k)).sum()) for k in oth]; r = dict(measure=nm, state=state, n=ns)
            if min(ns) < 40: r["word"] = "too few"; out["tries"].append(r); continue
            means = [float(exc[m & (per == k)].mean()) for k in oth]; sc = H.score(exc[m], d[m]); same = np.sign(means[0]) == np.sign(means[1]); r.update(means=[round(v, 1) for v in means], score=round(sc, 2), same_sign=bool(same), word="GOES ON" if (same and abs(sc) >= 2.5) else "-"); out["tries"].append(r)
            if r["word"] == "GOES ON":
                m2 = (per == "2024-25") & ((col > call[1]) if side else (col < call[0])); sg = np.sign(sc); x2 = exc[m2] * sg; s2 = H.score(x2, d[m2]) if m2.sum() >= 20 else float("nan")
                out["step2"].append(dict(measure=nm, state=state, sign=int(sg), n=int(m2.sum()), mean_signed=round(float(x2.mean()), 1) if m2.sum() else None, score=round(float(s2), 2), word="VOTE" if (m2.sum() >= 20 and x2.mean() > 0 and s2 >= 1.5) else "NO"))
    for r in sorted([r for r in out["tries"] if "score" in r], key=lambda r: -abs(r["score"])): print("%-40s %-5s score %+5.2f means %s n %s %s" % (r["measure"][:40], r["state"], r["score"], r["means"], r["n"], r["word"]))
    print("rows", out["rows"], "| tries", len(out["tries"]), "| step 2:", out["step2"]); json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
