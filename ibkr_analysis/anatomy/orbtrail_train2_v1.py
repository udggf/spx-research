#!/usr/bin/env python3
"""PREREG_2026-12-09_orb-resting-stop-fractal-trail_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore orbtrail_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import hen_train2_v1 as E
import dts_orb_train2_v1 as D
import bwf_train2_v2 as Z
RES = os.path.join(HERE, "orbtrail_result_v1.json"); PER = D.PER; LAST_ENTRY, FLAT = 930, 955
SETS = [(orm, sk) for orm in (15, 30) for sk in ("mid", "low")]


def trail_table(B):
    """15-minute bars of the continuous session series; at each 15m close: the long base and the short base of bwf's stop rule"""
    X = B.assign(k=(B.m - 571) // 15).groupby(["di", "k"], sort=True).agg(h=("high", "max"), l=("low", "min"), c=("close", "last"), t=("m", "max")).reset_index()
    h, l, c = (X[x].to_numpy(float) for x in "hlc"); n = len(X)
    pc = np.r_[np.nan, c[:-1]]; atr = pd.Series(np.fmax(h - l, np.fmax(np.abs(h - pc), np.abs(l - pc)))).ewm(alpha=1 / 14, adjust=False).mean().to_numpy()
    up, dn = [], []; bl = np.full(n, np.nan); bs = np.full(n, np.nan)
    for t in range(n):
        if t >= 4:
            if Z.frac(h, t, True) and not (up and up[-1][0] == h[t - 2] and (t - 2) - up[-1][1] <= 2): up.append([h[t - 2], t - 2, False]); up[:] = up[-50:]
            if Z.frac(l, t, False) and not (dn and dn[-1][0] == l[t - 2] and (t - 2) - dn[-1][1] <= 2): dn.append([l[t - 2], t - 2, False]); dn[:] = dn[-50:]
        b = Z.stop_from(dn, c[t], 1); bl[t] = c[t] - 2 * atr[t] if b is None else b
        b = Z.stop_from(up, c[t], -1); bs[t] = c[t] + 2 * atr[t] if b is None else b
    return {(int(d), int(tt)): (x, y) for d, tt, x, y in zip(X.di, X.t, bl, bs)}


def day_trade(m, o, h, l, c, di, TT, orm, stop_kind, side):
    if len(m) < 380: return None
    rng = m <= 570 + orm
    if rng.sum() < orm - 2: return None
    oh, ol = h[rng].max(), l[rng].min(); mid = (oh + ol) / 2; lvl = oh if side > 0 else ol
    for i in np.flatnonzero((m > 570 + orm) & (m <= LAST_ENTRY)):
        if not (h[i] >= lvl if side > 0 else l[i] <= lvl): continue
        e = max(o[i], lvl) if side > 0 else min(o[i], lvl)
        stop = mid if stop_kind == "mid" else (ol if side > 0 else oh)
        if (e - stop) * side < 0.0005 * e: return None
        if (side > 0 and l[i] <= stop) or (side < 0 and h[i] >= stop): return side * (stop / e - 1) * 68000.0
        for k in np.flatnonzero((m > m[i]) & (m <= FLAT)):
            if side > 0 and l[k] <= stop: return (min(o[k], stop) / e - 1) * 68000.0
            if side < 0 and h[k] >= stop: return -(max(o[k], stop) / e - 1) * 68000.0
            if (m[k] - 570) % 15 == 0 and m[k] - 15 >= m[i]:            # a 15m bar closed at m[k] and it started at or after the fill minute
                bl, bs = TT.get((di, int(m[k])), (np.nan, np.nan))
                if side > 0 and np.isfinite(bl): stop = max(stop, bl)
                if side < 0 and np.isfinite(bs): stop = min(stop, bs)
        return side * (c[np.flatnonzero(m <= FLAT)[-1]] / e - 1) * 68000.0
    return None


def run(B, TT, days=None):
    rows = []
    for di, g in B.groupby("di", sort=True):
        if days is not None and di not in days: continue
        a = [g[x].to_numpy(float) for x in ("m", "open", "high", "low", "close")]; a[0] = a[0].astype(int)
        for s in SETS:
            for side in (1, -1):
                y = day_trade(*a, int(di), TT, *s, side)
                if y is not None: rows.append((di, s, side, y))
    return rows


def driftless_check():
    rng = np.random.default_rng(11); nd = 400
    steps = rng.normal(0, 0.0007 / np.sqrt(200), (nd * 390, 200)); px = 400 * np.exp(np.cumsum(steps.ravel())).reshape(nd * 390, 200)
    o = np.r_[400.0, px[:-1, -1]]
    B = pd.DataFrame(dict(di=np.repeat(np.arange(nd) + 20990101, 390), m=np.tile(np.arange(571, 961), nd), open=o, high=np.maximum(px.max(1), o), low=np.minimum(px.min(1), o), close=px[:, -1]))
    y = np.array([r[3] for r in run(B, trail_table(B))]); se = y.std() / np.sqrt(len(y))
    print(f"driftless check: {len(y)} trades, mean {y.mean():+.2f}c (se {se:.2f})"); assert abs(y.mean()) < 3 * se, "engine biased"


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    driftless_check(); allrows = []
    for series in (("early", "check"), ("build",)):
        B = pd.concat([E.bars_of(V.PERIODS[p]).reset_index() for p in series]).drop_duplicates(["di", "m"])
        B = B[(B.m >= 571) & (B.m <= 960)].sort_values(["di", "m"]).reset_index(drop=True); TT = trail_table(B)
        ds = sorted(B.di.unique()); cut = ds[: len(ds) * 2 // 3]; B0 = B[B.di.isin(cut)]; TT0 = trail_table(B0)
        assert all(TT0[k] == TT[k] or (np.isnan(TT0[k]).all() and np.isnan(TT[k]).all()) for k in TT0), "look-ahead in the trail"
        for di, s, sd, y in run(B, TT):
            p = next((q for q in PER if V.PERIODS[q][1] <= di <= V.PERIODS[q][2]), None)
            if p: allrows.append((p, di, s, sd, y))
    G = pd.DataFrame(allrows, columns=["p", "d", "s", "side", "y"])
    out = {f"OR{s[0]}|stop {s[1]}|trail|{'long' if sd > 0 else 'short'}": D.cell(G[(G.s == s) & (G.side == sd)]) for s in SETS for sd in (1, -1)}
    res = dict(counts={w: sum(v.get("word") == w for v in out.values()) for w in ("PASS", "LEAN", "NO", "TOO FEW")}, cells=out)
    json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    print(res["counts"])
    for k, v in out.items(): print(k, v)
