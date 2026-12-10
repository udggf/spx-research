#!/usr/bin/env python3
"""PREREG_2026-12-08_mechanistic-fair-value-across-the-chain_v1.md: finish-probability model value per strike against the ask, SPX same-day, design block only. ONE run."""
import json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfo_train2_v1 as O
import sfi_train2_v1 as I
import svs_train2_v1 as V
import svs8_train2_v1 as H
import hen_train2_v1 as E
RES = os.path.join(HERE, "mfv_result_v1.json"); DEC = (600, 660, 720, 780, 840, 900); LO, HI = "2022-05-02", "2023-12-29"; BAR = 1.25


def px(job):
    ds, zs = job; out = []; Q = I.load("SPX", ds, sorted({s for t in DEC for s in (t, t + 1, t + 2, t + 3)} | {958, 959, 960})); S = None
    for m in (960, 959, 958):
        S = O.level(Q, m)
        if S is not None: break
    for t in DEC:
        r = dict(ds=ds, t=t); out.append(r)
        if t not in zs or S is None: r["why"] = "no model or settlement"; continue
        sp, z = zs[t]; F = O.level(Q, t)
        if F is None: r["why"] = "no level"; continue
        g = O.valid(Q[Q.qm == t]); g = g[(g.ask >= 0.5) & (((g.cp == "C") & (g.K >= F) & (g.K <= F * 1.015)) | ((g.cp == "P") & (g.K <= F) & (g.K >= F * 0.985)))]
        if not len(g): r["why"] = "no candidate"; continue
        ST = F * np.exp(sp * z); K = g.K.to_numpy(); c = (g.cp == "C").to_numpy(); val = np.where(c, np.maximum(ST[None, :] - K[:, None], 0).mean(1), np.maximum(K[:, None] - ST[None, :], 0).mean(1)); ratio = val / (g.ask.to_numpy() + O.COMM); i = int(np.argmax(ratio))
        r.update(F=F, best_ratio=float(ratio[i]), n_cand=int(len(g)), n_shapes=int(len(z)), speed=float(sp), atm_ratio=float(ratio[int(np.argmin(np.abs(K - F)))]))
        if ratio[i] < BAR: r["why"] = "below bar"; continue
        k, cp = float(K[i]), ("C" if c[i] else "P"); gg = Q[(Q.cp == cp) & (Q.K == k)]; e = O.valid(gg[gg.qm.isin([t + 1, t + 2, t + 3])]).sort_values("qm", kind="stable")
        if not len(e): r["why"] = "no fill"; continue
        a = float(e.ask.iloc[0]); pay = max(S - k, 0.0) if cp == "C" else max(k - S, 0.0); r.update(cp=cp, K=k, dist=abs(k / F - 1) * 100, ask=a, S=S, ret=(pay - a - O.COMM) / a * 100)
    return out


def st(x, d):
    x = np.asarray(x, float); d = np.asarray(d)
    if len(x) < 20: return dict(n=int(len(x)), mean=round(float(x.mean()), 1) if len(x) else None)
    return dict(n=int(len(x)), days=int(len(set(d))), mean=round(float(x.mean()), 2), sd=round(float(x.std()), 1), ratio=round(float(x.mean() / x.std()), 3), win=round(float((x > 0).mean() * 100), 1), median=round(float(np.median(x)), 1), score=round(H.score(x, d), 2))


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"; b = E.bars_of(V.PERIODS["build"]).reset_index(); b = b[(b.di >= 20220110) & (b.di <= 20231229)]; g = b.pivot_table(index="di", columns="m", values="close", aggfunc="last"); HO.refuse(g.index.to_numpy(), "mechanistic fair value")
    lr = np.log(g).diff(axis=1); Z = {}; SP = {}
    for t in DEC:
        w = lr.loc[:, [m for m in range(t - 59, t + 1) if m in lr.columns and m >= 572]]; sp = np.sqrt((w ** 2).mean(axis=1)).where(w.notna().sum(axis=1) >= 25); SP[t] = sp; Z[t] = (np.log(g[960] / g[t]) / sp)
    days = list(g.index); jobs = []
    for i, di in enumerate(days):
        ds = "%d-%02d-%02d" % (di // 10000, di // 100 % 100, di % 100)
        if not (LO <= ds <= HI) or ds not in O.FILES: continue
        zs = {}
        for t in DEC:
            z = Z[t].iloc[max(0, i - 250):i].dropna().to_numpy(); sp = SP[t].iloc[i]
            if len(z) >= 60 and np.isfinite(sp) and sp > 0: zs[t] = (float(sp), z)
        jobs.append((ds, zs))
    with Pool(4) as pool: R = pd.DataFrame([r for rs in pool.map(px, jobs, chunksize=4) for r in rs])
    R.to_csv(os.path.join(HERE, "mfv_rows_v1.csv"), index=False); T = R[np.isfinite(R.get("ret", np.nan))].copy(); T["y"] = T.ds.str[:4]; A = R[np.isfinite(R.best_ratio)]
    main = st(T.ret, T.ds); yr = {y: st(v.ret, v.ds) for y, v in T.groupby("y")}; ok = main.get("n", 0) >= 150 and main["mean"] > 0 and (main.get("score") or 0) >= 2.0 and all(yr.get(y, {}).get("mean", -1) > 0 for y in ("2022", "2023"))
    out = dict(WORD="PASS THE DESIGN BLOCK" if ok else "FAIL", days=int(R.ds.nunique()), decisions=int(len(R)), why=R.why.value_counts().to_dict() if "why" in R else {}, main=main, year=yr, by_time={int(t): st(v.ret, v.ds) for t, v in T.groupby("t")}, by_side={k: st(v.ret, v.ds) for k, v in T.groupby("cp")},
               by_distance={k: st(v.ret, v.ds) for k, v in T.groupby(pd.cut(T.dist, [-0.01, 0.25, 0.5, 1.0, 1.6]).astype(str))}, by_ratio={k: st(v.ret, v.ds) for k, v in T.groupby(pd.cut(T.best_ratio, [1.25, 1.5, 2.0, 3.0, 1e9], right=False).astype(str))},
               model_view=dict(best_ratio_median=round(float(A.best_ratio.median()), 3), atm_ratio_median=round(float(A.atm_ratio.median()), 3), share_of_decisions_above_bar=round(float((A.best_ratio >= BAR).mean() * 100), 1)), median_ask=round(float(T.ask.median()), 2) if len(T) else None, x2_pct=round(float((T.ret >= 100).mean() * 100), 1) if len(T) else None)
    for k, v in out.items(): print(k, json.dumps(v, default=str))
    json.dump(out, open(RES, "w"), indent=1, default=str); os.chmod(RES, 0o444)
