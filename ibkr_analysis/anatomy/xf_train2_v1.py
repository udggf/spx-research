#!/usr/bin/env python3
"""PREREG_2026-12-08_busy-hour-buy-other-funds_v1.md: the frozen busy-hour buy on QQQ / IWM / DIA shares, SPY points, no refit. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); HOME = os.path.expanduser("~")
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
import hen_train2_v1 as E
G = V.G; assert H.S.G is G and E.S.G is G
RES = os.path.join(HERE, "xf_result_v1.json"); FUNDS = ("QQQ", "IWM", "DIA"); PER = ("check", "build"); COST = 9.0; SCREEN = ((20190102, 20201222), (20220110, 20231229)); YEARS = dict(check=2.0, build=3.86)


def root_of(f):
    r = os.path.join(HERE, "xf_roots", f); d = os.path.join(r, "in", "moomoo", "1m"); os.makedirs(d, exist_ok=True); ln = os.path.join(d, "SPY")
    if not os.path.islink(ln): os.symlink(os.path.join(HOME, "mm", "in", "moomoo", "1m", f), ln)
    return r


def load(f, p):
    old = (G["OLD"], G["MM"])
    if f != "SPY": G["OLD"], G["MM"] = os.path.join(HERE, "ag_a16_%s.npz" % f), root_of(f)
    try: D, F, Vd = H.load(*V.PERIODS[p]); D = D.copy(); D["rv60"] = B.rv60_of(p, D)
    finally: G["OLD"], G["MM"] = old
    HO.refuse(D.d.to_numpy(), "other funds"); return D, Vd


def cell(X):
    n = len(X)
    if not n: return dict(n=0)
    y = X.rem.to_numpy() - COST; return dict(n=int(n), days=int(X.d.nunique()), after=round(float(y.mean()), 1), right=round(float((X.rem > 0).mean() * 100)), score=round(H.score(y, X.d.to_numpy()), 2) if n >= 20 else None)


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
    for f in ("SPY",) + FUNDS:
        Ds = {}
        for p in PER:
            D, Vd = load(f, p); wu, wd = WT[p]; D["net"] = sum(np.where(Vd[k] == 1, wu[k], np.where(Vd[k] == -1, -wd[k], 0.0)) for k in H.ALL); D["p"] = p; Ds[p] = D
        A = pd.concat(Ds.values(), ignore_index=True); A["f"] = f; scr = np.zeros(len(A), bool)
        for lo, hi in SCREEN: scr |= ((A.d >= lo) & (A.d <= hi)).to_numpy()
        own = {s: float(np.quantile(A.rv60[scr & (A.t == s).to_numpy() & np.isfinite(A.rv60).to_numpy()], 2 / 3)) for s in H.SLOTS}
        A["busy_own"] = A.rv60 > A.t.map(own); A["busy_spy"] = A.rv60 > A.t.map(lambda s: B.CUT[s][1]); A["busy"] = A.busy_spy if f == "SPY" else A.busy_own; rows.append(A); print(f, "rows", len(A), "own cut", {s: round(v, 5) for s, v in own.items()})
    A = pd.concat(rows, ignore_index=True); A["y"] = A.d // 10000; T = A[(A.net >= 1 - 1e-9) | A.busy]; T.to_csv(os.path.join(HERE, "xf_trades_v1.csv"), index=False)
    spy2 = set(A.d[(A.f == "SPY") & A.busy & (A.net >= 2 - 1e-9)]); out = dict(spy=dict(two=cell(A[(A.f == "SPY") & A.busy & (A.net >= 2 - 1e-9)]), days_a_year=round(len(spy2) / 5.86, 1)), funds={})
    for f in FUNDS:
        X = A[A.f == f]; o = {}
        for nm, bar in (("2 points", 2.0), ("1 point", 1.0)):
            for bz in ("busy", "busy_spy"):
                M = X[X[bz] & (X.net >= bar - 1e-9)]; per = {p: cell(M[M.p == p]) for p in PER}; c = cell(M); pos = all(per[p].get("n", 0) > 0 and per[p]["after"] > 0 for p in PER); sc = c.get("score") or 0.0
                word = "TOO FEW" if c.get("n", 0) < 40 else "CARRIES" if (pos and c["n"] >= 60 and sc >= 2.0) else "LEANS" if (pos and sc >= 1.0) else "NO"
                new = M[~M.d.isin(spy2)]
                o["%s | %s" % (nm, "own cut" if bz == "busy" else "SPY cut")] = dict(WORD=word, pooled=c, period=per, days_a_year=round(c.get("days", 0) / 5.86, 1), new_days=cell(new), new_days_a_year=round(new.d.nunique() / 5.86, 1),
                    new_period={p: cell(new[new.p == p]) for p in PER}, slot={int(s): cell(g) for s, g in M.groupby("t")}, year={int(y): cell(g) for y, g in M.groupby("y")})
        o["every busy hour, no card"] = cell(X[X.busy]); o["2 points outside busy hours"] = cell(X[~X.busy & (X.net >= 2 - 1e-9)]); out["funds"][f] = o
        for k, v in o.items(): print(f, k, json.dumps(v))
    M = A[(A.f != "SPY") & A.busy & (A.net >= 2 - 1e-9)]; new = M[~M.d.isin(spy2)]; alld = set(M.d) | spy2
    out["together"] = dict(fund_trades=cell(M), new_days=cell(new), new_days_a_year=round(new.d.nunique() / 5.86, 1), all_days_a_year=round(len(alld) / 5.86, 1),
                           by_year={int(y): dict(spy=sum(d // 10000 == y for d in spy2), with_funds=sum(d // 10000 == y for d in alld)) for y in sorted(set(A.y))})
    print("together", json.dumps(out["together"])); print("spy", json.dumps(out["spy"])); json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
