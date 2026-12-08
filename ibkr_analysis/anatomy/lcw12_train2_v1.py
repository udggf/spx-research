#!/usr/bin/env python3
"""PREREG_2026-12-09_lens-candle-wick-readings-as-card-votes-pool12_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore lcw12_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sfz_train2_v1 as Z0
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
import holdout_2021 as HO
import wv11_train2_v2 as P11
G = H.G; RES = os.path.join(HERE, "lcw12_result_v1.json"); PER = P11.PER; HOUR = P11.HOUR; WU, WD = P11.WU, P11.WD
NAMES = {"wick": "1 long wick", "pos": "2 close position", "ham": "3 hammer / star", "eng": "4 engulfing"}


def votes(o, h, l, c):
    """per closed bar: +1 up, -1 down, 0 none. Uses this bar and the one before only."""
    rg = h - l; ok = rg > 0; body = np.abs(c - o); uw = h - np.maximum(o, c); lw = np.minimum(o, c) - l; r = np.where(ok, rg, np.nan)
    wick = np.where(ok & (lw / r >= 0.5) & ~(uw / r >= 0.5), 1, np.where(ok & (uw / r >= 0.5) & ~(lw / r >= 0.5), -1, 0))
    cp = (c - l) / r; pos = np.where(ok & (cp >= 0.8), 1, np.where(ok & (cp <= 0.2), -1, 0))
    po, pc = np.r_[np.nan, o[:-1]], np.r_[np.nan, c[:-1]]
    be = ok & (c > o) & (pc < po) & (c >= po) & (o <= pc); se = ok & (c < o) & (pc > po) & (c <= po) & (o >= pc); eng = np.where(be, 1, np.where(se, -1, 0))
    free = ok & ~be & ~se & (body > 0.1 * rg); ham = np.where(free & (lw >= 2 * body) & (uw <= 0.15 * rg), 1, np.where(free & (uw >= 2 * body) & (lw <= 0.15 * rg), -1, 0))
    return dict(wick=wick, pos=pos, ham=ham, eng=eng)


def period(p):
    kind, a, b_, m0, m1, blo = V.PERIODS[p]; old = (G["OLD"], G["MM"])
    if kind: G["OLD"], G["MM"] = Z0.NPZ[kind], Z0.ROOT[kind]
    try: dt, tm, X, X1 = G["rows_of"](G["OLD"], a, b_, True); bars = G["load_bars"](m0, m1, blo, b_); Vv, _ = W.comp2(dt, tm, X, X1, bars)
    finally: G["OLD"], G["MM"] = old
    HO.refuse(dt, "pool 12"); px = bars.set_index(["di", "m"])["close"]; rem = (px.reindex(pd.MultiIndex.from_arrays([dt, tm + 61])).to_numpy() / px.reindex(pd.MultiIndex.from_arrays([dt, tm + 1])).to_numpy() - 1) * 68000.0
    sl = np.isin(tm, HOUR) & np.isfinite(rem); R = pd.DataFrame(dict(d=dt[sl], t=tm[sl], rem=rem[sl])); R["p"] = p; R["exc"] = R.rem - R.groupby("t").rem.transform("mean"); R["busy"] = B.rv60_of(p, R) > np.array([B.CUT[t][1] for t in R.t])
    net = np.zeros(len(dt))
    for nm in WU: v = np.asarray(Vv[nm], int); net += WU[nm] * (v == 1) - WD[nm] * (v == -1)
    R["net"] = net[sl]; R["N1"] = np.asarray(Vv["N1 NEW0 1-hour turns high"], int)[sl]; R["N2"] = np.asarray(Vv["N2 RSI 1-hour turns low"], int)[sl]
    b = bars[(bars.m >= 571) & (bars.m <= 960)].sort_values(["di", "m"])
    for tf in (15, 60):
        Xb = b.assign(k=(b.m - 571) // tf).groupby(["di", "k"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), m=("m", "max")).reset_index()
        a4 = [Xb[k].to_numpy(float) for k in "ohlc"]; S = votes(*a4); n0 = len(Xb) * 2 // 3; S0 = votes(*[x[:n0] for x in a4]); assert all((S0[k] == S[k][:n0]).all() for k in S), "look-ahead"
        key = Xb.di.to_numpy().astype(np.int64) * 1000 + Xb.m.to_numpy(); i = np.searchsorted(key, R.d.to_numpy().astype(np.int64) * 1000 + R.t.to_numpy(), side="right") - 1
        same = (i >= 1) & (Xb.di.to_numpy()[np.maximum(i, 0)] == R.d.to_numpy()) & (Xb.m.to_numpy()[np.maximum(i, 0)] % tf == (570 % tf))   # a full bar of today
        for k in S: R[f"{k}{tf}"] = np.where(same, S[k][np.maximum(i, 0)], 0)
    return R


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    R = pd.concat([period(p) for p in PER], ignore_index=True); Rb = R[R.busy]; out = {}; cell = P11.cell
    def judge(col, side):
        b = cell(Rb[Rb[col] == side], side); valid = b.get("score", 0) >= 2.5 and b.get("wrong_years", 9) <= 1; ad = cell(Rb[(Rb[col] == side) & (np.sign(Rb.net) != side)], side); adds = ad.get("score", 0) >= 1.5 and ad.get("exc", 0) > 0
        return dict(WORD="CANDIDATE" if (valid and adds) else "VALID, DOES NOT ADD" if valid else "NOT VALID", busy=b, busy_where_card_does_not_agree=ad, all_hours=cell(R[R[col] == side], side))
    ctl = dict(N1_up=judge("N1", 1), N2_down=judge("N2", -1)); void = not (ctl["N2_down"]["WORD"] != "NOT VALID" and ctl["N1_up"]["all_hours"].get("score", 0) >= 2.5)
    for k, nm in NAMES.items():
        for tf in (15, 60):
            for side, sn in ((1, "up"), (-1, "down")): out[f"{nm}|{tf}m|{sn}"] = judge(f"{k}{tf}", side)
    res = dict(VOID=void, rows=int(len(R)), busy_rows=int(len(Rb)), controls=ctl, votes=out, words={k: v["WORD"] for k, v in out.items()})
    json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print("VOID", void, "rows", len(R), "busy", len(Rb))
    for k, v in {**{"CTL " + a: b for a, b in ctl.items()}, **out}.items():
        print(k, v["WORD"])
        for kk in ("busy", "busy_where_card_does_not_agree", "all_hours"): print("   ", kk, {a: b for a, b in v[kk].items() if a != "years"})
