#!/usr/bin/env python3
"""PREREG_2026-12-08_day-trader-skill-orb-on-its-own_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore dts_orb_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs8_train2_v1 as H
import hen_train2_v1 as E
RES = os.path.join(HERE, "dts_orb_result_v1.json"); PER = ("early", "check", "build"); COST = 9.0
LAST_ENTRY, FLAT = 930, 955          # bar close minutes: 15:30, 15:55 (m = the 1-minute bar's END minute, 571 = 9:31)


def day_trades(m, o, h, l, c, orm, stop_kind, R, side):
    """One day's 1-minute bars (arrays, m ascending) -> P&L in cents per $680 share, or None. Closed bars only."""
    n5 = orm // 5; k = (m - 571) // 5; nb = int(k.max()) + 1
    if nb < n5 + 1 or len(m) < 380: return None
    bh = np.array([h[k == j].max() for j in range(nb)]); bl = np.array([l[k == j].min() for j in range(nb)]); bc = np.array([c[k == j][-1] for j in range(nb)])
    bt = np.array([m[k == j].max() for j in range(nb)])
    oh, ol = bh[:n5].max(), bl[:n5].min(); mid = (oh + ol) / 2
    for j in range(n5, nb):
        if bt[j] > LAST_ENTRY: return None
        hit = bc[j] > oh if side > 0 else bc[j] < ol
        if not hit: continue
        e = bc[j]; stop = (mid if stop_kind == "mid" else (ol if side > 0 else oh)); risk = (e - stop) * side
        if risk < 0.0005 * e: return None
        tgt = e + side * R * risk; t_in = bt[j]
        for i in np.flatnonzero((m > t_in) & (m <= FLAT)):
            if side > 0:
                if l[i] <= stop: x = min(o[i], stop); break
                if h[i] >= tgt: x = max(o[i], tgt); break
            else:
                if h[i] >= stop: x = max(o[i], stop); break
                if l[i] <= tgt: x = min(o[i], tgt); break
        else:
            x = c[np.flatnonzero(m <= FLAT)[-1]]
        return side * (x / e - 1) * 68000.0
    return None


SETS = [(orm, sk, R) for orm in (15, 30) for sk in ("mid", "low") for R in (1.0, 2.0)]


def run(B, days=None):
    rows = []
    for di, g in B.groupby("di", sort=True):
        if days is not None and di not in days: continue
        a = [g[x].to_numpy(float) for x in ("m", "open", "high", "low", "close")]; a[0] = a[0].astype(int)
        for s in SETS:
            for side in (1, -1):
                y = day_trades(*a, *s, side)
                if y is not None: rows.append((di, s, side, y))
    return rows


def driftless_check():
    rng = np.random.default_rng(7); rows = []
    for d in range(600):
        steps = rng.normal(0, 0.0007 / np.sqrt(200), (390, 200)); path = 400 * np.exp(np.cumsum(steps.ravel())).reshape(390, 200)
        o = np.r_[400.0, path[:-1, -1]]; h = np.maximum(path.max(1), o); l = np.minimum(path.min(1), o); c = path[:, -1]; m = np.arange(571, 961)
        for s in SETS:
            for side in (1, -1):
                y = day_trades(m, o, h, l, c, *s, side)
                if y is not None: rows.append(y)
    y = np.array(rows); se = y.std() / np.sqrt(len(y))
    print(f"driftless check: {len(y)} trades, mean {y.mean():+.2f}c (se {se:.2f})"); assert abs(y.mean()) < 3 * se, "fill engine is biased"


def cell(G):
    if len(G) < 20: return dict(n=int(len(G)))
    y = G.y.to_numpy() - COST; per = {p: round(float(y[(G.p == p).to_numpy()].mean()), 1) for p in PER if (G.p == p).any()}
    sc = float(H.score(y, G.d.to_numpy())); ok = len(per) == 3 and all(v > 0 for v in per.values())
    word = "TOO FEW" if len(G) < 60 else "PASS" if ok and sc >= 2.5 else "LEAN" if ok and sc >= 1.5 else "NO"
    return dict(n=int(len(G)), before=round(float(G.y.mean()), 1), after=round(float(y.mean()), 1), pct=round(float(y.mean()) / 680, 3),
                right=round(float((G.y > 0).mean() * 100)), score=round(sc, 2), per=per, word=word)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    driftless_check()
    allrows = []
    for p in PER:
        B = E.bars_of(V.PERIODS[p]).reset_index(); B = B[(B.m >= 571) & (B.m <= 960)].sort_values(["di", "m"])
        r = run(B); allrows += [(p,) + x for x in r]
        ds = sorted(B.di.unique()); cut = set(ds[: len(ds) * 2 // 3]); r0 = run(B, cut)
        assert sorted(r0) == sorted(x for x in r if x[0] in cut), "look-ahead"
    G = pd.DataFrame(allrows, columns=["p", "d", "s", "side", "y"])
    out = {f"OR{s[0]}|stop {s[1]}|{s[2]:.0f}R|{'long (as designed)' if sd > 0 else 'short (mirror)'}": cell(G[(G.s == s) & (G.side == sd)]) for s in SETS for sd in (1, -1)}
    res = dict(counts={w: sum(v.get("word") == w for v in out.values()) for w in ("PASS", "LEAN", "NO", "TOO FEW")}, cells=out)
    json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    print(res["counts"])
    for k, v in out.items(): print(k, v)
