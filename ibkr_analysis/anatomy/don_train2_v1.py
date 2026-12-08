#!/usr/bin/env python3
"""PREREG_2026-12-08_donchian-channel-book-rule-on-its-own_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore don_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs8_train2_v1 as H
import hen_train2_v1 as E
RES = os.path.join(HERE, "don_result_v1.json"); PER = ("early", "check", "build"); COST = 9.0


def bars(p, tf):
    b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[(b.m >= 571) & (b.m <= 960)].sort_values(["di", "m"])
    k = (b.m - 571) // tf if tf else b.m * 0
    return b.assign(k=k).groupby(["di", "k"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), v=("volume", "sum"), m=("m", "max")).reset_index()


def signals(X, T, daily):
    """+1 close above the prior T-bar high, -1 close below the prior T-bar low; surge = volume above 1.5 x its average. Past bars only."""
    hi = X.h.rolling(T).max().shift(1); lo = X.l.rolling(T).min().shift(1)
    sg = np.where(X.c > hi, 1, np.where(X.c < lo, -1, 0))
    av = X.v.rolling(20).mean().shift(1) if daily else X.groupby("k").v.transform(lambda s: s.rolling(20).mean().shift(1))
    return sg, (X.v > 1.5 * av).to_numpy()


def trades(p, tf, T):
    X = bars(p, tf); daily = tf == 0; sg, surge = signals(X, T, daily); c = X.c.to_numpy(float); d = X.di.to_numpy(); m = X.m.to_numpy(); rows = []
    n0 = len(X) * 2 // 3; s0, u0 = signals(X.iloc[:n0], T, daily); assert (s0 == sg[:n0]).all() and (u0 == surge[:n0]).all(), "look-ahead"
    if daily:
        for i in np.flatnonzero(sg[:-1] != 0): rows.append((p, int(d[i + 1]), int(sg[i]), bool(surge[i]), sg[i] * (c[i + 1] / c[i] - 1) * 68000.0))
        return rows, float(((c[1:] / c[:-1] - 1) * 68000.0).mean())
    last = np.r_[np.flatnonzero(d[1:] != d[:-1]), len(d) - 1]; end = last[np.searchsorted(last, np.arange(len(d)))]; seen = set()
    for i in np.flatnonzero((sg != 0) & (m <= 930)):
        key = (d[i], sg[i])
        if key in seen: continue
        seen.add(key); rows.append((p, int(d[i]), int(sg[i]), bool(surge[i]), sg[i] * (c[end[i]] / c[i] - 1) * 68000.0))
    return rows, None


def cell(G, flip):
    if len(G) < 20: return dict(n=int(len(G)))
    y = (-G.rem.to_numpy() if flip else G.rem.to_numpy()) - COST; per = {p: round(float(y[(G.p == p).to_numpy()].mean()), 1) for p in PER if (G.p == p).any()}
    sc = float(H.score(y, G.d.to_numpy())); ok = len(per) == 3 and all(v > 0 for v in per.values())
    word = "TOO FEW" if len(G) < 60 else "PASS" if ok and sc >= 2.5 else "LEAN" if ok and sc >= 1.5 else "NO"
    return dict(n=int(len(G)), after=round(float(y.mean()), 1), pct=round(float(y.mean()) / 680, 3), right=round(float((y + COST > 0).mean() * 100)), score=round(sc, 2), per=per, word=word)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    out = {}; hold = {}
    for tf, Ts in ((15, (10, 20, 55)), (0, (5, 10, 20, 55))):
        for T in Ts:
            rows = []
            for p in PER:
                r, base = trades(p, tf, T); rows += r
                if base is not None: hold[p] = round(base, 1)
            G = pd.DataFrame(rows, columns=["p", "d", "sd", "surge", "rem"])
            for sd, snm in ((1, "up-break"), (-1, "down-break")):
                for vol in ("all", "surge"):
                    g = G[(G.sd == sd) & (G.surge if vol == "surge" else True)]; nm = f"{'15m' if tf else 'daily'}|T{T}|{snm}|{vol}"
                    out[nm + "|breakout"] = cell(g, False); out[nm + "|reversal"] = cell(g, True)
            nm = f"{'15m' if tf else 'daily'}|T{T}|both sides|all"; out[nm + "|breakout"] = cell(G, False); out[nm + "|reversal"] = cell(G, True)
    res = dict(holding_next_day_cents=hold, counts={w: sum(v.get("word") == w for v in out.values()) for w in ("PASS", "LEAN", "NO", "TOO FEW")}, cells=out)
    json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    print(res["holding_next_day_cents"], res["counts"])
    for k, v in out.items(): print(k, v)
