#!/usr/bin/env python3
"""PREREG_2026-12-08_vector-break-sell-step2_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore vbs_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sfz_train2_v1 as Z
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
import hen_train2_v1 as E
import neb_train2_v1 as N
G = H.G; RES = os.path.join(HERE, "vbs_result_v1.json"); PER = N.PER; COST = 9.0; HOUR = (635, 695, 755, 815, 875); N2 = "N2 RSI 1-hour turns low"
S, sh, hi, lo, anyprev, xu = N.S, N.sh, N.hi, N.lo, N.anyprev, N.xu


def early_sell(o, h, l, c, v, mult=2.0, look=3):
    pv = S(v).shift(1); spv = S(v * (h - l)); vec = (v >= mult * pv.rolling(10).mean().to_numpy()) | (spv.to_numpy() >= spv.shift(1).rolling(10).max().to_numpy()); sgl = np.sign(l - sh(l, 1)); dl = sgl + sh(sgl, 1)
    bearf = (dl == 2) & (sh(dl, 2) == -2) & (sh(l, 2) == lo(l, 5)); lv = S(np.where(bearf, sh(l, 2), np.nan)).ffill().to_numpy(); dnc = xu(c, lv); return vec & (c < o) & (dnc | anyprev(dnc, 1, look))


def filed(p):
    """the part 5 candidate's signals: busy (frozen cut) and RSI 1-hour vote down at the five :35 slots"""
    kind, a, b_, m0, m1, blo = V.PERIODS[p]; old = (G["OLD"], G["MM"])
    if kind: G["OLD"], G["MM"] = Z.NPZ[kind], Z.ROOT[kind]
    try: dt, tm, X, X1 = G["rows_of"](G["OLD"], a, b_, True); bars = G["load_bars"](m0, m1, blo, b_); Vv, _ = W.comp2(dt, tm, X, X1, bars)
    finally: G["OLD"], G["MM"] = old
    sl = np.isin(tm, HOUR) & (np.asarray(Vv[N2], int) == -1); D = pd.DataFrame(dict(d=dt[sl], t=tm[sl])); D["rv60"] = B.rv60_of(p, D); D = D[D.rv60 > np.array([B.CUT[t][1] for t in D.t])]; return D


def period(p):
    b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[(b.m >= 571) & (b.m <= 960)].sort_values(["di", "m"]).reset_index(drop=True); days = np.sort(b.di.unique())
    Cc = b.pivot(index="di", columns="m", values="close").reindex(index=days, columns=range(571, 961)).ffill(axis=1, limit=5).to_numpy(float); lr = np.diff(np.log(Cc), axis=1, prepend=np.nan); lr[:, 0] = np.nan; cs = np.cumsum(np.nan_to_num(lr) ** 2, axis=1); rv = np.sqrt(cs - np.concatenate([np.zeros((len(days), 60)), cs[:, :-60]], axis=1))
    g = b.assign(k=(b.m - 571) // 5).groupby(["di", "k"], sort=True); X = g.agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"), volume=("volume", "sum"), m=("m", "max")).reset_index(); X = X[X.m % 5 == 0].reset_index(drop=True)
    return dict(days=days, Cc=Cc, rv=rv, X=X, ok=(X.m.to_numpy() >= N.M0) & (X.m.to_numpy() <= N.M1) & (np.arange(len(X)) >= 300), a=[X[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume")])


def trades(P, fire, cut, p, hold=60):
    d, m = P["X"].di.to_numpy(), P["X"].m.to_numpy(); rows = []; last = (0, -999)
    for i in np.flatnonzero(fire):
        k = m[i] - 571
        if (d[i] == last[0] and m[i] < last[1] + hold + 1) or k + 1 + hold > 389: continue
        di = np.searchsorted(P["days"], d[i]); e, x = P["Cc"][di, k + 1], P["Cc"][di, k + 1 + hold]
        if not (np.isfinite(e) and np.isfinite(x)): continue
        last = (d[i], m[i])  # as pool 10: the one-at-a-time lock runs over all hours, busy is read afterwards
        if P["rv"][di, k] > cut[k]: rows.append((d[i], m[i], (x / e - 1) * 68000.0, p))
    return rows


def run(P, cut, **kw):
    hold = kw.pop("hold", 60); return pd.DataFrame([r for p in PER for r in trades(P[p], early_sell(*P[p]["a"], **kw) & P[p]["ok"], cut, p, hold)], columns=["d", "m", "rem", "p"])


def cell(T):
    if not len(T): return dict(n=0)
    y = -T.rem.to_numpy() - COST; return dict(n=int(len(T)), after=round(float(y.mean()), 1), pct=round(float(y.mean()) / 680, 3), right=round(float((T.rem < 0).mean() * 100)), score=round(float(H.score(y, T.d.to_numpy())), 2) if len(T) >= 20 else None, per={p: round(float(y[(T.p == p).to_numpy()].mean()), 1) for p in PER if (T.p == p).any()})


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    P = {p: period(p) for p in PER}; rvs = []
    for p in PER:
        dd = P[p]["days"]; mk = np.zeros(len(dd), bool)
        for a, b_ in N.SCREEN: mk |= (dd >= a) & (dd <= b_)
        rvs.append(P[p]["rv"][mk])
    cut = np.nanquantile(np.vstack(rvs), 2 / 3, axis=0); T = run(P, cut); base = cell(T); assert base["n"] == 387 and base["after"] == 51.5, base
    # 1 NEW
    F = pd.concat([filed(p) for p in PER], ignore_index=True); fm = {}
    for d_, t_ in zip(F.d, F.t): fm.setdefault(int(d_), []).append(int(t_))
    near = np.array([any(abs(m_ - t_) <= 60 for t_ in fm.get(int(d_), [])) for d_, m_ in zip(T.d, T.m)]); new = cell(T[~near]); c1 = new["n"] >= 60 and new["after"] > 0 and (new["score"] or 0) >= 1.5
    # 2 YEARS
    T["y"] = T.d // 10000; yrs = {int(y): cell(g) for y, g in T.groupby("y")}; cnt = [v for v in yrs.values() if v["n"] >= 20]; c2 = sum(v["after"] > 0 for v in cnt) >= 5
    # 3 CHANCE: same number of busy 5-minute times per year
    pool = []
    for p in PER:
        X = P[p]["X"]; ok = P[p]["ok"]; d, m = X.di.to_numpy()[ok], X.m.to_numpy()[ok]; di = np.searchsorted(P[p]["days"], d); k = m - 571; rem = (P[p]["Cc"][di, k + 61] / P[p]["Cc"][di, k + 1] - 1) * 68000.0; keep = np.isfinite(rem) & (P[p]["rv"][di, k] > cut[k]); pool.append(pd.DataFrame(dict(y=d[keep] // 10000, rem=rem[keep])))
    pool = pd.concat(pool); rng = np.random.default_rng(88); ny = T.groupby("y").size(); by = {int(y): g.rem.to_numpy() for y, g in pool.groupby("y")}; obs = float((-T.rem - COST).mean())
    draws = np.array([np.concatenate([-rng.choice(by[int(y)], int(n_), replace=False) - COST for y, n_ in ny.items()]).mean() for _ in range(2000)]); pch = float((draws >= obs).mean()); c3 = pch < 0.01
    # 4 NEIGHBOURS
    nb = {"mult 1.5": cell(run(P, cut, mult=1.5)), "mult 2.5": cell(run(P, cut, mult=2.5)), "look 2": cell(run(P, cut, look=2)), "look 4": cell(run(P, cut, look=4)), "hold 30": cell(run(P, cut, hold=30)), "hold 90": cell(run(P, cut, hold=90))}; c4 = sum(v["after"] > 0 for v in nb.values()) >= 5
    word = "HOLDS" if (c1 and c2 and c3 and c4) else "NOT INDEPENDENT" if not c1 else "PARTLY" if (c2 or c3) else "NO"
    out = dict(WORD=word, checks=dict(new=c1, years=c2, chance=c3, neighbours=c4), base=base, new=new, near_filed=cell(T[near]), filed_signals=int(len(F)), years=yrs, chance=dict(p=pch, draws_mean=round(float(draws.mean()), 1), draws_95=round(float(np.quantile(draws, 0.95)), 1), observed=round(obs, 1)), neighbours=nb, by_hour={int(h_): cell(g) for h_, g in T.groupby(T.m // 60)})
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    for k, v in out.items(): print(k, v)
