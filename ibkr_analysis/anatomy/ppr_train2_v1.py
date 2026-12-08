#!/usr/bin/env python3
"""PREREG_2026-12-08_put-rule-rsi-and-bollinger-down_v1.md: R / P1 / P2 down forms in busy hours, shares with chance and years; P1 on the puts already priced. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
RES = os.path.join(HERE, "ppr_result_v1.json"); COST = 9.0; SRC = ("early", "check", "build"); SPAN = dict(early=(20170103, 20181231), check=(20190102, 20201222), build=(20220110, 20251119)); SPANY = 7.86

if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    rows = []
    for p in SRC:
        D, F, Vd = H.load(*V.PERIODS[p]); D = D.copy()
        for k in H.ALL: D["v_" + k] = np.asarray(Vd[k]).astype(int)
        lo, hi = SPAN[p]; D = D[(D.d >= lo) & (D.d <= hi)].reset_index(drop=True); rv = B.rv60_of(p, D); D = D[(rv > D.t.map(lambda s: B.CUT[s][1]).to_numpy()) & np.isfinite(D.rem.to_numpy())].reset_index(drop=True); rows.append(D)
    A = pd.concat(rows, ignore_index=True); HO.refuse(A.d.to_numpy(), "put rule"); A["y"] = A.d // 10000; kk = lambda pre: [k for k in H.ALL if k.startswith(pre)][0]   # noqa: E731
    up = np.any([(A["v_" + kk(x)] == 1).to_numpy() for x in ("G2", "F4", "N1", "F3")], axis=0); n2 = (A["v_" + kk("N2")] == -1).to_numpy(); n4 = (A["v_" + kk("N4")] == -1).to_numpy()
    A["R"] = n2 & ~up; A["P1"] = n2 & n4 & ~up; A["P2"] = n4 & ~up; out = dict(busy_rows=int(len(A)), shares={}); rng = np.random.default_rng(20261208); r_all = -A.rem.to_numpy() - COST; y_all = A.y.to_numpy()
    for f in ("R", "P1", "P2"):
        T = A[A[f]]; r = -T.rem.to_numpy() - COST; ns = T.y.value_counts().to_dict(); pools = {int(y): r_all[y_all == y] for y in ns}; cnt = 0
        for _ in range(10000): cnt += np.concatenate([rng.choice(pools[int(y)], n, replace=False) for y, n in ns.items()]).mean() >= r.mean()
        pv = (cnt + 1) / 10001; yr = {int(y): (int(len(g)), round(float(-g.rem.mean() - COST), 1)) for y, g in T.groupby("y")}; c = [v for v in yr.values() if v[0] >= 8]; pos = sum(v[1] > 0 for v in c)
        o = dict(n=int(len(T)), a_year=round(len(T) / SPANY, 1), days_a_year=round(T.d.nunique() / SPANY, 1), after=round(float(r.mean()), 1), right=round(float((T.rem < 0).mean() * 100)), score=round(H.score(r, T.d.to_numpy()), 2), p=round(float(pv), 4), years=yr, positive="%d of %d" % (pos, len(c)))
        o["PASS"] = bool(r.mean() > 0 and pv <= 0.017 and len(c) >= 5 and pos >= len(c) - 1); out["shares"][f] = o; print("SHARES", f, o)
    T = pd.read_csv(os.path.join(HERE, "bho_trades_v1.csv")); T = T[(T.cp == "P") & np.isfinite(T.ITM)]; assert not T.duplicated(["d", "t"]).any(); T = T.merge(A[["d", "t", "R", "P1", "P2", "y"]], on=["d", "t"], how="left"); out["puts"] = dict(rows=int(len(T)), matched=int(T.P1.notna().sum()), in_R=int((T.R == True).sum()))   # noqa: E712
    T = T[T.P1.notna()].reset_index(drop=True); g = T.P1.to_numpy().astype(bool); r = T.ITM.to_numpy(); y = T.y.to_numpy()
    def cellp(m):
        x = r[m]; yr = {int(Y): (int((m & (y == Y)).sum()), round(float(r[m & (y == Y)].mean()), 1)) for Y in np.unique(y[m])}; c = [v for v in yr.values() if v[0] >= 8]; pos = sum(v[1] > 0 for v in c)
        return dict(n=int(len(x)), ret=round(float(x.mean()), 2), win=round(float((x > 0).mean() * 100)), score=round(H.score(x, T.d.to_numpy()[m]), 2) if len(x) >= 20 else None, atm=round(float(np.nanmean(T.ATM.to_numpy()[m])), 2), years=yr, positive="%d of %d" % (pos, len(c)), years_ok=bool(len(c) >= 4 and pos >= len(c) - 1))
    a, b = cellp(g), cellp(~g); G = a["ret"] - b["ret"]; idx = [np.where(y == Y)[0] for Y in np.unique(y)]; cnt = 0
    for _ in range(10000):
        s = g.copy()
        for ix in idx: s[ix] = g[rng.permutation(ix)]
        cnt += (r[s].mean() - r[~s].mean()) >= G
    pv = (cnt + 1) / 10001; out["puts"].update(P1=a, rsi_only=b, gap=round(G, 2), p=round(pv, 4)); print("PUTS P1", a); print("PUTS RSI only", b); print("gap", round(G, 2), "p", round(pv, 4))
    cand = out["shares"]["P1"]["PASS"] and a["ret"] >= 5 and (a["score"] or 0) >= 2.0 and a["years_ok"]; out["reading"] = ("PUT RULE CANDIDATE (P1)" + (", BETTER THAN RSI ALONE" if pv <= 0.05 else ", not shown better than RSI alone")) if cand else "NOT A CANDIDATE: " + ", ".join(w for w, ok in (("shares", out["shares"]["P1"]["PASS"]), ("put mean 5%", a["ret"] >= 5), ("put score 2.0", (a["score"] or 0) >= 2.0), ("put years", a["years_ok"])) if not ok)
    print("READING", out["reading"]); json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
