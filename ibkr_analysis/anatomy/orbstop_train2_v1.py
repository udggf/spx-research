#!/usr/bin/env python3
"""PREREG_2026-12-08_orb-resting-stop-entry_v1.md. ONE run. Same data, cells and judge as dts_orb_train2_v1.py; entry by a resting stop.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore orbstop_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import hen_train2_v1 as E
import dts_orb_train2_v1 as D
RES = os.path.join(HERE, "orbstop_result_v1.json"); PER = D.PER; LAST_ENTRY, FLAT = 930, 955


def day_trade(m, o, h, l, c, orm, stop_kind, R, side):
    """one day's 1-minute bars (m = bar END minute) -> cents per $680 share, or None"""
    if len(m) < 380: return None
    rng = m <= 570 + orm
    if rng.sum() < orm - 2: return None
    oh, ol = h[rng].max(), l[rng].min(); mid = (oh + ol) / 2; lvl = oh if side > 0 else ol
    for i in np.flatnonzero((m > 570 + orm) & (m <= LAST_ENTRY)):
        hit = h[i] >= lvl if side > 0 else l[i] <= lvl
        if not hit: continue
        e = max(o[i], lvl) if side > 0 else min(o[i], lvl)
        stop = mid if stop_kind == "mid" else (ol if side > 0 else oh); risk = (e - stop) * side
        if risk < 0.0005 * e: return None
        tgt = e + side * R * risk
        if (side > 0 and l[i] <= stop) or (side < 0 and h[i] >= stop): return side * (stop / e - 1) * 68000.0   # stopped in the fill bar
        for k in np.flatnonzero((m > m[i]) & (m <= FLAT)):
            if side > 0:
                if l[k] <= stop: return (min(o[k], stop) / e - 1) * 68000.0
                if h[k] >= tgt: return (max(o[k], tgt) / e - 1) * 68000.0
            else:
                if h[k] >= stop: return -(max(o[k], stop) / e - 1) * 68000.0
                if l[k] <= tgt: return -(min(o[k], tgt) / e - 1) * 68000.0
        return side * (c[np.flatnonzero(m <= FLAT)[-1]] / e - 1) * 68000.0
    return None


def run(B, days=None):
    rows = []
    for di, g in B.groupby("di", sort=True):
        if days is not None and di not in days: continue
        a = [g[x].to_numpy(float) for x in ("m", "open", "high", "low", "close")]; a[0] = a[0].astype(int)
        for s in D.SETS:
            for side in (1, -1):
                y = day_trade(*a, *s, side)
                if y is not None: rows.append((di, s, side, y))
    return rows


def driftless_check():
    rng = np.random.default_rng(9); rows = []
    for d in range(600):
        steps = rng.normal(0, 0.0007 / np.sqrt(200), (390, 200)); path = 400 * np.exp(np.cumsum(steps.ravel())).reshape(390, 200)
        o = np.r_[400.0, path[:-1, -1]]; h = np.maximum(path.max(1), o); l = np.minimum(path.min(1), o); c = path[:, -1]; m = np.arange(571, 961)
        for s in D.SETS:
            for side in (1, -1):
                y = day_trade(m, o, h, l, c, *s, side)
                if y is not None: rows.append(y)
    y = np.array(rows); se = y.std() / np.sqrt(len(y))
    print(f"driftless check: {len(y)} trades, mean {y.mean():+.2f}c (se {se:.2f})"); assert abs(y.mean()) < 3 * se, "fill engine is biased"


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    driftless_check(); allrows = []
    for p in PER:
        B = E.bars_of(V.PERIODS[p]).reset_index(); B = B[(B.m >= 571) & (B.m <= 960)].sort_values(["di", "m"])
        r = run(B); allrows += [(p,) + x for x in r]
        ds = sorted(B.di.unique()); cut = set(ds[: len(ds) * 2 // 3]); r0 = run(B, cut)
        assert sorted(r0) == sorted(x for x in r if x[0] in cut), "look-ahead"
    G = pd.DataFrame(allrows, columns=["p", "d", "s", "side", "y"])
    out = {f"OR{s[0]}|stop {s[1]}|{s[2]:.0f}R|{'long' if sd > 0 else 'short'}": D.cell(G[(G.s == s) & (G.side == sd)]) for s in D.SETS for sd in (1, -1)}
    res = dict(counts={w: sum(v.get("word") == w for v in out.values()) for w in ("PASS", "LEAN", "NO", "TOO FEW")}, cells=out)
    json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    print(res["counts"])
    for k, v in out.items(): print(k, v)
