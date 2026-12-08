#!/usr/bin/env python3
"""PREREG_2026-12-08_fractal-break-15m-same-day-step2_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore fb2_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hen_train2_v1 as E
import bwf_train2_v1 as Z
import vbs_train2_v1 as S2
RES = os.path.join(HERE, "fb2_result_v1.json"); PER = Z.PER; COST = 9.0


def bars(p, tf):
    b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[(b.m >= 571) & (b.m <= 960)].sort_values(["di", "m"]); g = b.assign(k=(b.m - 571) // tf).groupby(["di", "k"], sort=True)
    return g.agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), m=("m", "max")).reset_index()


def trades(tf):
    rows = []; keep = {}
    for p in PER:
        X = bars(p, tf); o, h, l, c = (X[k].to_numpy(float) for k in "ohlc"); d, m = X.di.to_numpy(), X.m.to_numpy(); keep[p] = (c, d)
        for tb, sd, e, x, tx in Z.run(o, h, l, c, d, m, "B", False):
            if tb >= 60: rows.append((p, int(d[tb]), int(m[tb]), sd, sd * (x / e - 1) * 68000.0, tx - tb))
    return pd.DataFrame(rows, columns=["p", "d", "m", "sd", "rem", "held"]), keep


def cell(T):
    if not len(T): return dict(n=0)
    y = T.rem.to_numpy() - COST; return dict(n=int(len(T)), after=round(float(y.mean()), 1), pct=round(float(y.mean()) / 680, 3), right=round(float((T.rem > 0).mean() * 100)), held=int(T.held.median()), score=round(float(H.score(y, T.d.to_numpy())), 2) if len(T) >= 20 else None, per={p: round(float(y[(T.p == p).to_numpy()].mean()), 1) for p in PER if (T.p == p).any()})


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Z.MAXU = 1; T, keep = trades(15); T["y"] = T.d // 10000; base = cell(T); lg, st = cell(T[T.sd > 0]), cell(T[T.sd < 0])
    c1 = base["n"] >= 60 and len(base["per"]) == 3 and all(v > 0 for v in base["per"].values()) and base["score"] >= 2.5 and lg["after"] > 0 and st["after"] > 0
    yrs = {int(y): cell(g) for y, g in T.groupby("y")}; cnt = [v for v in yrs.values() if v["n"] >= 50]; c2 = sum(v["after"] > 0 for v in cnt) >= 5
    # chance: same year, same side, same bars held, random bar
    rng = np.random.default_rng(90); pools = {}
    for p in PER:
        c, d = keep[p]; last = np.r_[np.flatnonzero(d[1:] != d[:-1]), len(d) - 1]; end = last[np.searchsorted(last, np.arange(len(d)))]
        for y in np.unique(d // 10000): pools[(p, int(y))] = (c, end, np.flatnonzero((d // 10000 == y) & (np.arange(len(d)) < end)))
    obs = float((T.rem - COST).mean()); G = [(pools[(p, int(y))], g.sd.to_numpy(), g.held.to_numpy()) for (p, y), g in T.groupby(["p", "y"])]; draws = []
    for _ in range(2000):
        tot = 0.0
        for (c, end, idx), sd, held in G: i = rng.choice(idx, len(sd)); j = np.minimum(i + np.maximum(held, 1), end[i]); tot += float((sd * (c[j] / c[i] - 1) * 68000.0 - COST).sum())
        draws.append(tot / len(T))
    draws = np.array(draws); pch = float((draws >= obs).mean()); c3 = pch < 0.01
    nb = {f"{tf}m": cell(trades(tf)[0]) for tf in (10, 20, 30)}; c4 = sum(v["after"] > 0 for v in nb.values()) >= 2
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    fd = set(int(x) for p in PER for x in S2.filed(p).d); onf = T.d.isin(fd)
    k = sum([c1, c2, c3, c4]); word = "HOLDS" if k == 4 else "PARTLY" if k == 3 else "NO"
    out = dict(WORD=word, checks=dict(one_unit=c1, years=c2, chance=c3, neighbours=c4), base=base, long=lg, short=st, years=yrs, chance=dict(p=pch, draws_mean=round(float(draws.mean()), 1), draws_95=round(float(np.quantile(draws, 0.95)), 1), observed=round(obs, 1)), neighbours=nb,
               by_hour={int(h_): cell(g) for h_, g in T.groupby(T.m // 60)}, on_rsi_down_days=cell(T[onf]), other_days=cell(T[~onf]), short_on_rsi_down_days=cell(T[onf & (T.sd < 0)]), short_other_days=cell(T[~onf & (T.sd < 0)]))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    for kk, v in out.items(): print(kk, v)
