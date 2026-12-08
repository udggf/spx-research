#!/usr/bin/env python3
"""PREREG_2026-12-08_big-tech-veto-on-v3-buy-calls_v1.md: priced calls that are also v3 buys, split by the big-tech vote. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hov_train2_v1 as O
RES = os.path.join(HERE, "btc2_result_v1.json")

if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    C = json.load(open(os.path.join(HERE, "hov_result_v1.json")))["cuts_build"]; cb, cq = C["biggest 7 stocks minus SPY, last hour"], C["QQQ minus SPY, last hour"]; rows = []
    U = [k for k in H.ALL if k.startswith(("G2", "F4", "N1", "F3"))]; Dn = [k for k in H.ALL if k.startswith(("N2", "N3", "N4"))]
    for p in ("check", "build"):
        D, F, Vd = H.load(*V.PERIODS[p]); D = D[["d", "t"]].copy(); D["v3"] = np.any([np.asarray(Vd[k]) == 1 for k in U], axis=0) & ~np.any([np.asarray(Vd[k]) == -1 for k in Dn], axis=0)
        h1, op = O.measures(D, V.PERIODS[p]); D["big7"] = np.mean([h1[s] for s in O.BIG], axis=0) - h1["SPY"]; D["qqq"] = h1["QQQ"] - h1["SPY"]; rows.append(D)
    A = pd.concat(rows, ignore_index=True).drop_duplicates(["d", "t"]); T = pd.read_csv(os.path.join(HERE, "bho_trades_v1.csv")); print("doubled put hours:", int(T[T.cp == "P"].duplicated(["d", "t"]).sum())); T = T[(T.cp == "C") & (T.d >= 20190101)].sort_values("inst", ascending=False).drop_duplicates(["d", "t"]).merge(A, on=["d", "t"], how="left"); HO.refuse(T.d.to_numpy(), "veto on calls")
    out = dict(calls_2019_on=int(len(T)), matched=int(T.v3.notna().sum())); T = T[(T.v3 == True) & np.isfinite(T.big7) & np.isfinite(T.qqq)].reset_index(drop=True)   # noqa: E712
    s = (0.5 * (T.big7 > cb[1]) - 0.25 * (T.big7 < cb[0]) - 0.25 * (T.qqq < cq[0])).to_numpy(); y = (T.d // 10000).to_numpy(); rng = np.random.default_rng(20261208)
    for col in ("ITM", "ATM"):
        ok = np.isfinite(T[col].to_numpy()); r = T[col].to_numpy()[ok]; s_, y_, b7 = s[ok], y[ok], T.big7.to_numpy()[ok]; good = s_ >= -1e-9
        def gap(g, m=None):
            m = np.ones(len(r), bool) if m is None else m; a, b = r[m & g], r[m & ~g]; return float(a.mean() - b.mean()) if len(a) and len(b) else float("nan")
        G = gap(good); idx = [np.where(y_ == Y)[0] for Y in np.unique(y_)]; cnt = 0
        for _ in range(10000):
            g = good.copy()
            for ix in idx: g[ix] = good[rng.permutation(ix)]
            cnt += gap(g) >= G
        pv = (cnt + 1) / 10001; q = np.quantile(b7, [1 / 3, 2 / 3]); d3 = [round(float(r[b7 < q[0]].mean()), 2), round(float(r[(b7 >= q[0]) & (b7 <= q[1])].mean()), 2), round(float(r[b7 > q[1]].mean()), 2)]; yr = {}
        for Y in np.unique(y_):
            m = y_ == Y; a, b = int((m & good).sum()), int((m & ~good).sum())
            if a >= 8 and b >= 8: yr[int(Y)] = (a, b, round(gap(good, m), 1))
        pos = sum(v[2] > 0 for v in yr.values()); o = dict(n=int(len(r)), not_lagging=(int(good.sum()), round(float(r[good].mean()), 2), round(float((r[good] > 0).mean() * 100))), lagging=(int((~good).sum()), round(float(r[~good].mean()), 2), round(float((r[~good] > 0).mean() * 100))), gap=round(G, 2), p=round(pv, 4), dose_lagging_mid_leading=d3, dose_ok=bool(d3[2] > d3[1] > d3[0]), years=yr, years_ok=bool(len(yr) >= 3 and pos >= len(yr) - 1))
        o["all_mean"] = round(float(r.mean()), 2); o["score_not_lagging"] = round(H.score(r[good], T.d.to_numpy()[ok][good]), 2); o["score_all"] = round(H.score(r, T.d.to_numpy()[ok]), 2)
        o["reading"] = "REACHES OPTIONS" if (G >= 3 and pv <= 0.05 and o["dose_ok"] and o["years_ok"]) else "SHARES ONLY"; out[col] = o; print(col, o)
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
