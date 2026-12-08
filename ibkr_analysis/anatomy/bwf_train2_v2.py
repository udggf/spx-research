#!/usr/bin/env python3
"""PREREG_2026-12-08_bill-williams-fractal-system-on-its-own_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore bwf_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
RES = os.path.join(HERE, "bwf_result_v2.json"); PER = ("early", "check", "build"); COST = 9.0; BUF = 0.01; MAXU = 6


def sma(x, n): return pd.Series(x).rolling(n).mean().to_numpy()


def frac(x, t, up):
    """fractal centred at t-2, known at t"""
    c = x[t - 2]; sl = sr = False
    for i in (1, 2):
        a, b = x[t - 2 - i], x[t - 2 + i]
        if (up and (a > c or b > c)) or (not up and (a < c or b < c)): return False
        sl |= (a < c) if up else (a > c); sr |= (b < c) if up else (b > c)
    return sl and sr


def stop_from(opp, ref, d):
    if not opp: return None
    f1 = opp[-1][0]; f2 = opp[-2][0] if len(opp) > 1 else f1; cand = min(f1, f2) if d > 0 else max(f1, f2)
    if (cand < ref) if d > 0 else (cand > ref): return cand
    for lvl, _, _ in reversed(opp):
        if (lvl < ref) if d > 0 else (lvl > ref): return lvl
    return None


def run(o, h, l, c, day, mend, form, strict, daily=False):
    """returns unit trades (entry bar, side, entry, exit, exit bar). Orders decided at the close of t-1 fill on bar t."""
    n = len(c); hl2 = (h + l) / 2; bl = pd.Series(hl2).ewm(alpha=1 / 13, adjust=False).mean().shift(8).to_numpy(); ao = sma(hl2, 5) - sma(hl2, 34); ac = ao - sma(ao, 5)
    pc = np.r_[np.nan, c[:-1]]; atr = pd.Series(np.fmax(h - l, np.fmax(np.abs(h - pc), np.abs(l - pc)))).ewm(alpha=1 / 14, adjust=False).mean().to_numpy()
    up, dn = [], []; actU = actD = None; lastbreak = 0; pos = 0; units = []; stop = None; bullet = False; pl = ps = None; out = []
    def close_all(px, t):
        nonlocal pos, units, stop
        for (tb, e) in units: out.append((tb, pos, e, px, t))
        pos = 0; units = []; stop = None
    for t in range(4, n):
        exited = False
        if pos and bullet: close_all(o[t], t); exited = True
        elif pos and stop is not None:
            if pos > 0 and l[t] <= stop: close_all(min(o[t], stop), t); exited = True
            elif pos < 0 and h[t] >= stop: close_all(max(o[t], stop), t); exited = True
        if not exited:
            bl_hit = pl is not None and pos >= 0 and h[t] >= pl; ss_hit = ps is not None and pos <= 0 and l[t] <= ps
            if bl_hit and ss_hit: bl_hit = o[t] >= pl or (not o[t] <= ps and c[t] >= o[t]); ss_hit = not bl_hit
            if bl_hit and len(units) < MAXU: units.append((t, max(o[t], pl))); pos = 1
            elif ss_hit and len(units) < MAXU: units.append((t, min(o[t], ps))); pos = -1
        # close-of-bar script
        rbp = None if actU is None else actU + BUF; rsp = None if actD is None else actD - BUF
        for f in up:
            if not f[2] and h[t] >= f[0] + BUF: f[2] = True
        for f in dn:
            if not f[2] and l[t] <= f[0] - BUF: f[2] = True
        if frac(h, t, True) and not (up and up[-1][0] == h[t - 2] and (t - 2) - up[-1][1] <= 2): up.append([h[t - 2], t - 2, False]); up[:] = up[-50:]
        if frac(l, t, False) and not (dn and dn[-1][0] == l[t - 2] and (t - 2) - dn[-1][1] <= 2): dn.append([l[t - 2], t - 2, False]); dn[:] = dn[-50:]
        actU = next((f[0] for f in reversed(up) if not f[2]), None); actD = next((f[0] for f in reversed(dn) if not f[2]), None)
        bu = rbp is not None and h[t] >= rbp; bd = rsp is not None and l[t] <= rsp
        if bu and bd: lastbreak = 1 if c[t] >= o[t] else -1
        elif bu: lastbreak = 1
        elif bd: lastbreak = -1
        if not np.isfinite(ao[t - 1]) or not np.isfinite(ac[t]) or not np.isfinite(bl[t]): pl = ps = None; continue
        dB, dM, dD, dA = c[t] > bl[t], ao[t] > 0, ao[t] > ao[t - 1], ac[t] > 0; bull = int(lastbreak > 0) + int(dB) + int(dM) + int(dD) + int(dA)
        lok = dB and (not strict or (dM and dD and dA)); sok = (not dB) and (not strict or (not dM and not dD and not dA))
        pl = actU + BUF if (actU is not None and lok and pos >= 0 and len(units) < MAXU and actU + BUF > c[t]) else None
        ps = actD - BUF if (actD is not None and sok and pos <= 0 and len(units) < MAXU and actD - BUF < c[t]) else None
        if pos > 0: base = stop_from(dn, c[t], 1); base = c[t] - 2 * atr[t] if base is None else base; stop = base if stop is None else max(stop, base)
        elif pos < 0: base = stop_from(up, c[t], -1); base = c[t] + 2 * atr[t] if base is None else base; stop = base if stop is None else min(stop, base)
        bullet = (pos > 0 and 5 - bull >= 5) or (pos < 0 and bull >= 5)
        if form == "B":
            last = t + 1 >= n or day[t + 1] != day[t]
            if last and pos: close_all(c[t], t)
            if last or mend[t] >= 930: pl = ps = None
            if last: bullet = False
    return out


def period(p):
    import svs_train2_v1 as V
    import hen_train2_v1 as E
    b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[(b.m >= 571) & (b.m <= 960)].sort_values(["di", "m"]).reset_index(drop=True); rows = []
    for tf in (5, 15, 60, 0):
        g = b.assign(k=0 if tf == 0 else (b.m - 571) // tf).groupby(["di", "k"], sort=True); X = g.agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), m=("m", "max")).reset_index()
        o, h, l, c = (X[k].to_numpy(float) for k in "ohlc"); d = X.di.to_numpy(); m = X.m.to_numpy()
        for form in ("A", "B") if tf else ("A",):
            for strict in (False, True):
                for tb, sd, e, x, tx in run(o, h, l, c, d, m, form, strict):
                    if tb < 60: continue
                    rows.append((p, "daily" if tf == 0 else f"{tf}m", form, "all five agree" if strict else "default", "long" if sd > 0 else "short", int(d[tb]), sd * (x / e - 1) * 68000.0, tx - tb, (c[min(tx, len(c) - 1)] / c[tb] - 1) * 68000.0))
    return rows


def cell(T, score):
    if not len(T): return dict(n=0, WORD="TOO FEW")
    y = T.rem.to_numpy() - COST; per = {p: round(float(y[(T.p == p).to_numpy()].mean()), 1) for p in PER if (T.p == p).any()}; sc = float(score(y, T.d.to_numpy())) if len(T) >= 20 else 0.0; pos = len(per) == 3 and all(v > 0 for v in per.values())
    return dict(n=int(len(T)), before=round(float(T.rem.mean()), 1), after=round(float(y.mean()), 1), pct=round(float(y.mean()) / 680, 3), right=round(float((T.rem > 0).mean() * 100)), bars_held=int(T.held.median()), spy_same_bars=round(float(T.spy.mean()), 1), score=round(sc, 2), per=per,
                WORD="TOO FEW" if len(T) < 60 else "PASS" if (pos and sc >= 2.5) else "LEAN" if (pos and sc >= 1.5) else "NO")


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    import svs8_train2_v1 as H8
    T = pd.DataFrame([r for p in PER for r in period(p)], columns=["p", "tf", "form", "ver", "side", "d", "rem", "held", "spy"]); out = {f"{ver}|{side}|{tf}|{form}": cell(g, H8.score) for (tf, form, ver, side), g in T.groupby(["tf", "form", "ver", "side"])}
    both = {f"{ver}|both|{tf}|{form}": cell(g, H8.score) for (tf, form, ver), g in T.groupby(["tf", "form", "ver"])}
    res = dict(tries=len(out), PASS=[k for k, v in out.items() if v["WORD"] == "PASS"], LEAN=[k for k, v in out.items() if v["WORD"] == "LEAN"], cells=out, both_sides=both)
    json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print("tries", len(out), "PASS", res["PASS"], "LEAN", res["LEAN"])
    for k, v in sorted({**out, **both}.items(), key=lambda kv: -(kv[1].get("score") or -9)): print(k, v)
