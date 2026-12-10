#!/usr/bin/env python3
"""PREREG_2026-12-09_orb-post-method_v1.md.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore orb_train2_v1.py [rehearse|run]"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
RES = os.path.join(HERE, "orb_result_v1.json"); TRAIN = ["2016", "2018", "2020", "2023"]; JUDGED = ["2017", "2019", "2022"]


def trade(a, form):
    """a = 5 x 390 (open, high, low, close, volume), index 0 = 09:30 bar. Returns dict or None."""
    O, H, L, C = a[0], a[1], a[2], a[3]
    if not np.isfinite(H[:15]).all(): return None
    orh, orl = H[:15].max(), L[:15].min()
    for i in range(15, 91):                                           # 09:45 .. 11:00 bars
        if not np.isfinite(C[i]): continue
        body, rng = abs(C[i] - O[i]), H[i] - L[i]
        side = 1 if (C[i] > orh and C[i] > O[i]) else -1 if (C[i] < orl and C[i] < O[i]) else 0
        if side == 0: continue
        if rng <= 0 or body < 0.5 * rng: continue
        lvl = H[i] + 0.01 if side > 0 else L[i] - 0.01
        for j in range(i + 1, min(i + 6, 385)):
            if not np.isfinite(O[j]): continue
            hit = (H[j] >= lvl) if side > 0 else (L[j] <= lvl)
            if not hit: continue
            entry = (max(lvl, O[j]) if side > 0 else min(lvl, O[j]))
            stop = (L[i] - 0.01 if side > 0 else H[i] + 0.01) if form == "TIGHT" else (orl - 0.01 if side > 0 else orh + 0.01)
            R = (entry - stop) * side
            if R <= 0: return None
            best, reached1 = 0.0, False; k = j; exitp = None
            while k <= 384:
                if k == j:                                             # entry bar: a touch of the stop after entry counts (conservative)
                    if (side > 0 and L[k] <= stop) or (side < 0 and H[k] >= stop): exitp = stop; break
                else:                                                  # stop checked first on later bars
                    if side > 0 and (L[k] <= stop or O[k] <= stop): exitp = min(stop, O[k]); break
                    if side < 0 and (H[k] >= stop or O[k] >= stop): exitp = max(stop, O[k]); break
                fav = ((H[k] - entry) if side > 0 else (entry - L[k])) / R
                best = max(best, fav); reached1 = reached1 or best >= 1.0
                if best >= 1.0:
                    steps = np.floor((best - 1.0) / 0.5 + 1e-9); lockR = 0.0 if steps < 1 else (1.0 + 0.5 * steps) - 1.0
                    stop = max(stop, entry + lockR * R) if side > 0 else min(stop, entry - lockR * R)
                k += 1
            if exitp is None: exitp = C[384]
            r_mult = ((exitp - entry) * side - 0.02) / R                     # 1 cent slippage in and 1 out (rehearsal finding)
            first1 = reached1 and not (r_mult < 0 and not reached1)
            return dict(side=side, entry=float(entry), R=float(R), r=float(r_mult), cents=float(((exitp - entry) * side - 0.02) * 100),
                        first_1R=bool(reached1), overlap=float((np.ptp(np.r_[H[0:5], L[0:5]]) + np.ptp(np.r_[H[5:10], L[5:10]]) + np.ptp(np.r_[H[10:15], L[10:15]])) / max(orh - orl, 1e-9)))
        return None                                                    # first breakout bar only
    return None


def stats(X):
    if len(X) == 0: return dict(n=0)
    g = X.groupby("date").r.agg(["sum", "size"]); m = g["sum"].sum() / g["size"].sum(); Dn = len(g)
    se = np.sqrt(Dn / (Dn - 1) * ((g["sum"] - m * g["size"]) ** 2).sum()) / g["size"].sum() if Dn > 1 else np.nan
    from math import erf, sqrt
    p = 0.5 * (1 - erf((m / se) / sqrt(2))) if se and se > 0 else np.nan
    return dict(n=int(len(X)), mean_R=round(float(m), 4), se=round(float(se), 4), p_one_sided=round(float(p), 4), lo95=round(float(m - 1.96 * se), 4),
                hit=round(float((X.r > 0).mean()), 4), first_1R=round(float(X.first_1R.mean()), 4), cents=round(float(X.cents.mean()), 2),
                cents_after_1c=round(float(X.cents.mean() - 1.0), 2))


def synth(n, drift_after_break, rng):
    """made-up days: random walk minute bars; optional planted continuation after the first OR break."""
    D = []
    for d in range(n):
        p = 300.0; a = np.full((5, 390), np.nan); orh = orl = None; side = 0
        for i in range(390):
            mu = 0.0
            if i >= 15 and orh is not None and side == 0:
                side = 1 if p > orh else -1 if p < orl else 0
            if side and drift_after_break: mu = side * drift_after_break
            o = p; c = o + mu + rng.normal(0, 0.08); h = max(o, c) + abs(rng.normal(0, 0.03)); l = min(o, c) - abs(rng.normal(0, 0.03))
            a[:, i] = [o, h, l, c, 1000]; p = c
            if i == 14: orh, orl = np.nanmax(a[1, :15]), np.nanmin(a[2, :15])
        D.append(dict(date=f"2099-{(d // 28) % 12 + 1:02d}-{d % 28 + 1:02d}#{d}", y="2017", a=a, half=False))
    return D


def run(D):
    out = {}
    for form in ("TIGHT", "WIDE"):
        rows = []
        for x in D:
            if x["half"]: continue
            t = trade(x["a"], form)
            if t: rows.append(dict(date=x["date"], y=x["date"][:4] if "#" not in x["date"] else x["y"], **t))
        X = pd.DataFrame(rows); J = X[X.y.isin(JUDGED)] if len(X) else X
        s = stats(J); word = ("PASS" if s.get("n") and s["p_one_sided"] <= 0.025 and s["mean_R"] > 0 else "FAIL" if s.get("n") and s["mean_R"] + 1.96 * s["se"] < 0.05 else "NOT RESOLVED")
        out[form] = dict(WORD=word, judged=s, train=stats(X[X.y.isin(TRAIN)]) if len(X) else {}, years={y: stats(X[X.y == y]) for y in JUDGED} if len(X) else {},
                         judged_long=stats(J[J.side > 0]) if len(J) else {}, judged_short=stats(J[J.side < 0]) if len(J) else {},
                         judged_overlap_high=stats(J[J.overlap >= J.overlap.median()]) if len(J) else {}, judged_overlap_low=stats(J[J.overlap < J.overlap.median()]) if len(J) else {})
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "run"
    if mode == "rehearse":
        rng = np.random.default_rng(7)
        for name, drift in (("coin", 0.0), ("planted", 0.02)):
            o = run(synth(600, drift, rng)); print(name, {f: (o[f]["WORD"], o[f]["judged"].get("n"), o[f]["judged"].get("mean_R"), o[f]["judged"].get("p_one_sided")) for f in o})
        sys.exit(0)
    assert not os.path.exists(RES), "run already"
    import holdout_2021 as HO
    import rb1_train2_v1 as R1
    D = R1.load(); HO.refuse(np.array([int(x["date"].replace("-", "")) for x in D]), "orb")
    out = run(D); json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(out, indent=1, default=float))
