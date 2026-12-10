#!/usr/bin/env python3
"""PREREG_2026-12-08_m2-style-move-forecast-vs-market_v1.md, stage A: walk-forward move forecast against the straddle. Design block only. ONE run."""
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
RES = os.path.join(HERE, "m2a_result_v1.json"); DEC = (600, 660, 720, 780, 840, 900); LO, HI = "2022-05-02", "2023-12-29"


def px(ds):
    Q = I.load("SPX", ds, sorted(set(DEC) | {958, 959, 960})); S = None; out = []
    for m in (960, 959, 958):
        S = O.level(Q, m)
        if S is not None: break
    for t in DEC:
        F = O.level(Q, t)
        if F is None or S is None: continue
        g = O.valid(Q[Q.qm == t]); c = g[g.cp == "C"].set_index("K"); p = g[g.cp == "P"].set_index("K"); ks = c.index.intersection(p.index)
        if not len(ks): continue
        k = float(ks[int(np.argmin(np.abs(np.array(ks) - F)))]); cm = float((c.bid[k] + c.ask[k]) / 2); pm = float((p.bid[k] + p.ask[k]) / 2)
        out.append(dict(ds=ds, t=t, F=F, S=S, straddle=cm + pm - abs(F - k), spread=float(c.ask[k] - c.bid[k] + p.ask[k] - p.bid[k])))   # E|S-F| ~ E|S-k| - |F-k| near the money (first order)
    return out


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"; b = E.bars_of(V.PERIODS["build"]).reset_index(); b = b[(b.di >= 20220110) & (b.di <= 20231229)]; HO.refuse(b.di.unique(), "m2 stage A")
    g = b.pivot_table(index="di", columns="m", values="close", aggfunc="last"); hi = b.groupby("di").high.max(); lo = b.groupby("di").low.min(); rng = (hi / lo - 1); lr = np.log(g).diff(axis=1); prev = g[960].shift(1); rows = []
    for t in DEC:
        w = lr.loc[:, [m for m in range(t - 59, t + 1) if m in lr.columns and m >= 572]]; sp = np.sqrt((w ** 2).mean(axis=1)).where(w.notna().sum(axis=1) >= 25); R = np.log(g[960] / g[t]).abs()
        uR = R.rolling(60).median().shift(1); uS = sp.rolling(60).median().shift(1); D = pd.DataFrame(dict(t=t, absR=R, usual=uR, x1=sp / uS, x2=np.log(g[t] / prev).abs() / uR, x3=(rng / rng.rolling(60).median()).shift(1), mech=sp * np.sqrt(960 - t) * np.sqrt(2 / np.pi))).dropna(); rows.append(D.reset_index())
    A = pd.concat(rows); A["y"] = A.absR / A.usual; days = sorted(A.di.unique()); pred = []
    for i, di in enumerate(days):
        if i < 40: continue
        for t in DEC:
            tr = A[(A.di < di) & (A.t == t)]; te = A[(A.di == di) & (A.t == t)]
            if len(tr) < 40 or not len(te): continue
            X = np.c_[np.ones(len(tr)), tr[["x1", "x2", "x3"]].to_numpy()]; beta = np.linalg.lstsq(X, tr.y.to_numpy(), rcond=None)[0]; f = max(0.3, float(np.r_[1.0, te[["x1", "x2", "x3"]].to_numpy()[0]] @ beta)); pred.append((di, t, f * float(te.usual.iloc[0]), float(te.mech.iloc[0]), float(te.x1.iloc[0]), beta.tolist()))
    Pm = pd.DataFrame(pred, columns=["di", "t", "model_log", "mech_log", "x1", "beta"]); Pm["ds"] = ["%d-%02d-%02d" % (d // 10000, d // 100 % 100, d % 100) for d in Pm.di]
    dss = sorted(d for d in Pm.ds.unique() if LO <= d <= HI and d in O.FILES)
    with Pool(4) as pool: Qr = pd.DataFrame([r for rs in pool.map(px, dss, chunksize=4) for r in rs])
    M = Qr.merge(Pm, on=["ds", "t"], how="inner"); M["real"] = (M.S - M.F).abs(); M["model"] = M.model_log * M.F; M["mech"] = M.mech_log * M.F; M["y"] = M.ds.str[:4]
    for c in ("model", "mech", "straddle"): M["e_" + c] = (M[c] - M.real) ** 2
    M["d"] = M.e_straddle - M.e_model
    def blk(X): return dict(n=int(len(X)), days=int(X.ds.nunique()), realised=round(float(X.real.mean()), 2), market=round(float(X.straddle.mean()), 2), model=round(float(X.model.mean()), 2), mechanics=round(float(X.mech.mean()), 2), mse_market=round(float(X.e_straddle.mean()), 1), mse_model=round(float(X.e_model.mean()), 1), mse_mechanics=round(float(X.e_mech.mean()), 1), paired_score=round(H.score(X.d.to_numpy(), X.ds.to_numpy()), 2) if len(X) >= 20 else None, corr_market=round(float(np.corrcoef(X.straddle, X.real)[0, 1]), 3), corr_model=round(float(np.corrcoef(X.model, X.real)[0, 1]), 3))
    out = dict(all=blk(M), year={y: blk(v) for y, v in M.groupby("y")}, by_time={int(t): blk(v) for t, v in M.groupby("t")}, by_speed={k: blk(v) for k, v in M.groupby(pd.cut(M.x1, [0, 0.8, 1.25, 99]).astype(str))}, last_fit_weights_const_speed_daymove_range={int(t): [round(x, 3) for x in v.beta.iloc[-1]] for t, v in M.groupby("t")},
               model_minus_market={k: (int(len(v)), round(float(v.real.mean() / v.straddle.mean()), 3)) for k, v in M.groupby(pd.cut(M.model / M.straddle, [0, 0.7, 0.85, 1.0, 1.15, 9]).astype(str))})
    ok = all(out["year"][y]["mse_model"] < out["year"][y]["mse_market"] for y in out["year"]) and (out["all"]["paired_score"] or 0) >= 2.0; out["WORD"] = "MODEL BEATS THE MARKET" if ok else "STOP"
    for k, v in out.items(): print(k, json.dumps(v))
    M.drop(columns=["beta"]).to_csv(os.path.join(HERE, "m2a_rows_v1.csv"), index=False); json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
