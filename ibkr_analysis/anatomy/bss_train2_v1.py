#!/usr/bin/env python3
"""PREREG_2026-12-08_big-tech-share-sort-stress-checks_v1.md: chance, dose, one-stock, years checks on the big-tech sort of v3 BUY / SELL share signals. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
import hov_train2_v1 as O
RES = os.path.join(HERE, "bss_result_v1.json"); SPAN = dict(check=(20190102, 20201222), build=(20220110, 20251119))

if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    C = json.load(open(os.path.join(HERE, "hov_result_v1.json")))["cuts_build"]; cb, cq = C["biggest 7 stocks minus SPY, last hour"], C["QQQ minus SPY, last hour"]; rows = []
    for p in ("check", "build"):
        D, F, Vd = H.load(*V.PERIODS[p]); D = D.copy()
        for k in H.ALL: D["v_" + k] = np.asarray(Vd[k]).astype(int)
        h1, op = O.measures(D, V.PERIODS[p]); D["spy"] = h1["SPY"]; D["qqq"] = h1["QQQ"] - h1["SPY"]
        for s in O.BIG: D["s_" + s] = h1[s]
        lo, hi = SPAN[p]; D = D[(D.d >= lo) & (D.d <= hi)].reset_index(drop=True); rv = B.rv60_of(p, D); D = D[(rv > D.t.map(lambda s: B.CUT[s][1]).to_numpy()) & np.isfinite(D.rem.to_numpy())].reset_index(drop=True); rows.append(D)
    A = pd.concat(rows, ignore_index=True); HO.refuse(A.d.to_numpy(), "share sort stress"); A = A[np.isfinite(A.qqq) & np.isfinite(A[["s_" + s for s in O.BIG]]).all(axis=1)].reset_index(drop=True)
    U = [k for k in H.ALL if k.startswith(("G2", "F4", "N1", "F3"))]; Dn = [k for k in H.ALL if k.startswith(("N2", "N3", "N4"))]; up = np.any([(A["v_" + k] == 1).to_numpy() for k in U], axis=0); dn = np.any([(A["v_" + k] == -1).to_numpy() for k in Dn], axis=0); n2 = (A["v_" + Dn[0]] == -1).to_numpy()
    out = {}; rng = np.random.default_rng(20261208)
    for side, mask, sg in (("BUY", up & ~dn, 1.0), ("SELL", n2 & ~up, -1.0)):
        T = A[mask].reset_index(drop=True); r = sg * T.rem.to_numpy(); y = (T.d // 10000).to_numpy(); qq = T.qqq.to_numpy()
        def big(leave=None): return np.mean([T["s_" + s].to_numpy() for s in O.BIG if s != leave], axis=0) - T.spy.to_numpy()
        def small(b): return 0.5 * (b > cb[1]) - 0.25 * (b < cb[0]) - 0.25 * (qq < cq[0])
        def gap(s, m=None):
            m = np.ones(len(r), bool) if m is None else m; good = (s >= -1e-9) if sg > 0 else (s <= 1e-9); a, b = r[m & good], r[m & ~good]; return float(a.mean() - b.mean()) if len(a) and len(b) else float("nan")
        b7 = big(); s0 = small(b7); G = gap(s0); good0 = (s0 >= -1e-9) if sg > 0 else (s0 <= 1e-9); o = dict(n=int(len(T)), with_vote=int(good0.sum()), against=int((~good0).sum()), mean_with=round(float(r[good0].mean()), 1), mean_against=round(float(r[~good0].mean()), 1), G=round(G, 1))
        idx = [np.where(y == Y)[0] for Y in np.unique(y)]; cnt = 0
        for _ in range(10000):
            s = s0.copy()
            for ix in idx: s[ix] = s0[rng.permutation(ix)]
            cnt += gap(s) >= G
        pv = (cnt + 1) / 10001; o["1_chance"] = dict(p=round(pv, 4), one_look=bool(pv <= 0.05), beyond_search=bool(pv <= 0.05 / 14))
        q = np.quantile(b7, [1 / 3, 2 / 3]); d3 = [round(float(r[b7 < q[0]].mean()), 1), round(float(r[(b7 >= q[0]) & (b7 <= q[1])].mean()), 1), round(float(r[b7 > q[1]].mean()), 1)]; o["2_dose"] = dict(most_lagging=d3[0], middle=d3[1], most_leading=d3[2], passes=bool((d3[2] > d3[1] > d3[0]) if sg > 0 else (d3[0] > d3[1] > d3[2])))
        loo = {s: round(gap(small(big(s))), 1) for s in O.BIG}; o["3_one_stock"] = dict(gaps=loo, passes=bool(all(v > 0 and v >= G / 2 for v in loo.values())))
        yr = {}
        for Y in np.unique(y):
            m = y == Y; a, b = int((m & good0).sum()), int((m & ~good0).sum())
            if a >= 8 and b >= 8: yr[int(Y)] = (a, b, round(gap(s0, m), 1))
        pos = sum(v[2] > 0 for v in yr.values()); o["4_years"] = dict(years=yr, positive=int(pos), counted=len(yr), passes=bool(len(yr) >= 4 and pos >= len(yr) - 1))
        ok = o["2_dose"]["passes"] and o["3_one_stock"]["passes"] and o["4_years"]["passes"] and o["1_chance"]["one_look"]; o["reading"] = "SURVIVES" if ok else "FAILED: " + ", ".join(k for k in ("1_chance", "2_dose", "3_one_stock", "4_years") if not o[k].get("passes", o[k].get("one_look")))
        out[side] = o; print(side); [print("  ", k, v) for k, v in o.items()]
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
