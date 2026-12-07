#!/usr/bin/env python3
"""PREREG_2026-12-07_stronger-votes-screen_v1.md, addition: ten confluence states (and mirrors), same trade and excess measure as svs_train2_v1.py.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -W ignore svs2_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
RES = os.path.join(HERE, "svs2_result_v2.json"); NM = V.CTX + V.M1; ix = lambda n: NM.index(n)   # noqa: E731
TREND = ["daily EMA stack", "hourly average slope", "price against hourly average", "30-min slope", "MACD 1-hour", "RSI 1-hour"]; BIG = TREND[:2]
DIP = ["15-min Bollinger position", "RSI 15-min", "100-min Bollinger position", "price against VWAP"]
if __name__ == "__main__":
    assert not os.path.exists(RES), "the confluence screen has been run"
    P = {k: V.load(*v) for k, v in V.PERIODS.items()}; Fb = P["build"][1]; cut = {n: (np.quantile(Fb[:, ix(n)][np.isfinite(Fb[:, ix(n)])], [1 / 3, 2 / 3]) if len(np.unique(Fb[:, ix(n)][np.isfinite(Fb[:, ix(n)])])) > 6 else np.array([0.0, 0.0])) for n in set(TREND + DIP + ["day push from the open"])}   # v2: a measure with 6 or fewer values is cut at zero, as the plan says (v1 cut the daily EMA stack at its top value: no up state could hold)

    def states(k, u):
        """u = +1 for the up trade, -1 for the mirror"""
        D, F, Vd = P[k]; hi = lambda n: F[:, ix(n)] > cut[n][1]; lo = lambda n: F[:, ix(n)] < cut[n][0]; w = (lambda n: hi(n)) if u > 0 else (lambda n: lo(n)); a = (lambda n: lo(n)) if u > 0 else (lambda n: hi(n))   # noqa: E731
        ntr = sum(w(n).astype(int) for n in TREND); big = w(BIG[0]) & w(BIG[1]); ndip = sum(a(n).astype(int) for n in DIP)
        trig = (F[:, ix("1-min reversal candle up" if u > 0 else "1-min reversal candle down")] > 0) | (F[:, ix("15-min reversal candle up" if u > 0 else "15-min reversal candle down")] > 0) | (F[:, ix("hourly turn")] * u > 0) | (F[:, ix("holds the 1-min mid band")] * u > 0)
        stretched = F[:, ix("bigger charts stretched low" if u > 0 else "bigger charts stretched high")] >= 2; card = Vd["CARD first 2+ signal"] == u; day = w("price against VWAP") & w("day push from the open") & (ntr >= 4)
        return {"K1 trend aligned": ntr >= 5, "K2 trend aligned + trigger": (ntr >= 5) & trig, "K3 pullback in the trend": big & (ndip >= 2), "K4 pullback in the trend + trigger": big & (ndip >= 2) & trig,
                "K5 dip + trigger": (ndip >= 3) & trig, "K6 washed out + trigger": stretched & trig, "K7 trend day so far": day, "K8 trend day + card signal": day & card, "K9 big trend + card signal": big & card, "K10 trend (4+) + card signal": (ntr >= 4) & card}
    rows = []
    for u, side in ((1, "up"), (-1, "down")):
        S = {k: states(k, u) for k in P}
        for nm in S["build"]:
            tr = {k: V.first(P[k][0], S[k][nm]) for k in P}; al = np.concatenate([tr[k].exc.to_numpy() for k in P]) * u; n = {k: len(tr[k]) for k in P}
            t = float(al.mean() / (al.std(ddof=1) / np.sqrt(len(al)))) if len(al) > 10 else 0.0; ms = {k: (float(tr[k].exc.mean() * u) if n[k] else 0.0) for k in P}
            same = all(n[k] >= 30 for k in P) and all(m > 0 for m in ms.values()); word = ("PASS" if t >= 3.0 else "LEAN") if (same and t >= 2.3) else "-"
            rows.append(dict(state=nm, side=side, pooled_t=round(t, 2), pooled_mean_c=round(float(al.mean()), 1) if len(al) else None, word=word, **{k: dict(n=n[k], exc=round(ms[k], 1), raw=round(float(tr[k].rem.mean() * u), 1) if n[k] else None, right_pct=round(float((tr[k].rem * u > 0).mean() * 100)) if n[k] else None, median_t=int(tr[k].t.median()) if n[k] else None) for k in P}))
    json.dump(dict(rows=rows), open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    f = lambda r, k: "%s n %d exc %+.0f raw %+.0f right %s%%" % (k, r[k]["n"], r[k]["exc"], r[k]["raw"] or 0, r[k]["right_pct"])   # noqa: E731
    for r in rows: print("%-34s %-4s t %+5.2f pooled %+6.1fc | %s | %s | %s | %s" % (r["state"], r["side"], r["pooled_t"], r["pooled_mean_c"] or 0, f(r, "build"), f(r, "check"), f(r, "early"), r["word"]))
