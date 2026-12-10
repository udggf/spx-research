#!/usr/bin/env python3
"""PREREG_2026-12-08_day-trader-skill-daily-setups-as-card-votes_v1.md. ONE run. Same measure, judge and control as wv11_train2_v2.py.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore dts_votes_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sfz_train2_v1 as Z0
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
import wv11_train2_v2 as WV
G = H.G; RES = os.path.join(HERE, "dts_votes_result_v1.json"); PER = WV.PER; HOUR = WV.HOUR
WU, WD = WV.WU, WV.WD
SETUPS = ("breakout_20d", "bull_flag", "reclaim_ma20", "oversold", "oversold_bounce")


def rsi(closes, n=14):
    """the source's Wilder RSI, verbatim in effect"""
    if len(closes) < n + 1: return None
    g = [max(0.0, closes[i] - closes[i - 1]) for i in range(1, len(closes))]; lo = [max(0.0, closes[i - 1] - closes[i]) for i in range(1, len(closes))]
    ag, al = sum(g[:n]) / n, sum(lo[:n]) / n
    for i in range(n, len(g)): ag = (ag * (n - 1) + g[i]) / n; al = (al * (n - 1) + lo[i]) / n
    return 100 - 100 / (1 + ag / al) if al else 100.0


def find_setups(c):
    """the source's find_setups on closes (oldest first, >= 30), as a set of tags"""
    last = c[-1]; hi20 = max(c[-21:-1]); ma20 = sum(c[-20:]) / 20.0; ma20_prev = sum(c[-21:-1]) / 20.0
    run = c[-6] / c[-16] - 1; rng5 = (max(c[-5:]) - min(c[-5:])) / last; r = rsi(c); r_prev = rsi(c[:-1]); t = set()
    if last > hi20: t.add("breakout_20d")
    if run > 0.10 and rng5 < 0.05: t.add("bull_flag")
    if c[-2] < ma20_prev and last > ma20: t.add("reclaim_ma20")
    if r is not None and r < 30: t.add("oversold")
    if r_prev is not None and r_prev < 30 and last > c[-2]: t.add("oversold_bounce")
    return t


def tags_by_day(days, closes):
    """for each session, tags from the closes of the sessions BEFORE it (the scanner's 3-month window, ~63 closes)"""
    out = {}
    for i, d in enumerate(days):
        win = closes[max(0, i - 63):i]
        out[int(d)] = find_setups(list(win)) if len(win) >= 30 else set()
    return out


def period(p):
    kind, a, b_, m0, m1, blo = V.PERIODS[p]; old = (G["OLD"], G["MM"])
    if kind: G["OLD"], G["MM"] = Z0.NPZ[kind], Z0.ROOT[kind]
    try: dt, tm, X, X1 = G["rows_of"](G["OLD"], a, b_, True); bars = G["load_bars"](m0, m1, blo, b_); Vv, _ = W.comp2(dt, tm, X, X1, bars)
    finally: G["OLD"], G["MM"] = old
    import holdout_2021 as HO
    HO.refuse(dt, "dts votes"); px = bars.set_index(["di", "m"])["close"]; rem = (px.reindex(pd.MultiIndex.from_arrays([dt, tm + 61])).to_numpy() / px.reindex(pd.MultiIndex.from_arrays([dt, tm + 1])).to_numpy() - 1) * 68000.0
    sl = np.isin(tm, HOUR) & np.isfinite(rem); R = pd.DataFrame(dict(d=dt[sl], t=tm[sl], rem=rem[sl])); R["p"] = p; R["exc"] = R.rem - R.groupby("t").rem.transform("mean"); R["busy"] = B.rv60_of(p, R) > np.array([B.CUT[t][1] for t in R.t])
    net = np.zeros(len(dt))
    for nm in WU: v = np.asarray(Vv[nm], int); net += WU[nm] * (v == 1) - WD[nm] * (v == -1)
    R["net"] = net[sl]; R["N1"] = np.asarray(Vv["N1 NEW0 1-hour turns high"], int)[sl]; R["N2"] = np.asarray(Vv["N2 RSI 1-hour turns low"], int)[sl]
    b = bars[(bars.m >= 571) & (bars.m <= 960)].sort_values(["di", "m"]); dc = b.groupby("di").close.last()
    days, closes = dc.index.to_numpy(), dc.to_numpy(float); T = tags_by_day(days, closes)
    n0 = len(days) * 2 // 3; T0 = tags_by_day(days[:n0], closes[:n0]); assert all(T0[int(d)] == T[int(d)] for d in days[:n0]), "look-ahead"
    for s in SETUPS: R[s] = [1 if s in T.get(int(d), set()) else 0 for d in R.d]
    return R


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    R = pd.concat([period(p) for p in PER], ignore_index=True); Rb = R[R.busy]
    def judge(col, side):
        b = WV.cell(Rb[Rb[col] == side], side); valid = b.get("score", 0) >= 2.5 and b.get("wrong_years", 9) <= 1
        ad = WV.cell(Rb[(Rb[col] == side) & (np.sign(Rb.net) != side)], side); adds = ad.get("score", 0) >= 1.5 and ad.get("exc", 0) > 0
        return dict(WORD="CANDIDATE" if (valid and adds) else "VALID, DOES NOT ADD" if valid else "NOT VALID", busy=b, busy_where_card_does_not_agree=ad, all_hours=WV.cell(R[R[col] == side], side))
    ctl = dict(N1_up=judge("N1", 1), N2_down=judge("N2", -1)); void = not (ctl["N2_down"]["WORD"] != "NOT VALID" and ctl["N1_up"]["all_hours"].get("score", 0) >= 2.5)
    out = {s + "|up": judge(s, 1) for s in SETUPS}
    days_on = {s: int(R.groupby("d")[s].max().sum()) for s in SETUPS}
    res = dict(VOID=void, rows=int(len(R)), busy_rows=int(len(Rb)), days_with_vote=days_on, controls=ctl, votes=out, words={k: v["WORD"] for k, v in out.items()})
    json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print("VOID", void, "rows", len(R), "busy", len(Rb), "days with vote", days_on)
    for k, v in {**{"CTL " + a: b for a, b in ctl.items()}, **out}.items():
        print(k, v["WORD"])
        for kk in ("busy", "busy_where_card_does_not_agree", "all_hours"): print("   ", kk, {a: b for a, b in v[kk].items() if a != "years"}, " ".join(f"{y}:{m:+.0f}({n_})" for y, (n_, m) in v[kk].get("years", {}).items()) if kk == "busy" else "")
