#!/usr/bin/env python3
"""PREREG_2026-12-09_research-batch6-periodicity-overnight-monthend-autocorr_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore rb6_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rb1_train2_v1 as R1
import rb3_train2_v1 as R3
RES = os.path.join(HERE, "rb6_result_v1.json"); ca = R1.close_at; TRAIN = ["2016", "2018", "2020", "2023"]

if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    D = R1.load(); n = len(D); X = {k: [] for k in ("1_SAME_HALF_HOUR", "2_OVERNIGHT_TUG", "3_MONTH_END_CYCLE", "4_AUTOCORR_REGIME")}
    on = np.array([np.log(x["a"][0, 0] / x["pc"]) if np.isfinite(x["pc"]) and np.isfinite(x["a"][0, 0]) else np.nan for x in D])
    E = np.full(n, np.nan); e = np.nan
    for j in range(n):
        if np.isfinite(on[j]): e = on[j] if not np.isfinite(e) else e + (on[j] - e) / 121
        E[j] = e
    yrs = np.array([x["date"][:4] for x in D]); half = np.array([x["half"] for x in D])
    tr = np.isin(yrs, TRAIN) & ~half & np.isfinite(E); q20, q80 = np.quantile(E[tr], [0.2, 0.8])
    ym = [x["date"][:7] for x in D]
    kend = [sum(1 for i in range(j + 1, min(n, j + 40)) if ym[i] == ym[j]) for j in range(n)]
    kst = [sum(1 for i in range(j - 1, max(-1, j - 40), -1) if ym[i] == ym[j]) for j in range(n)]
    rho = np.full(n, np.nan)
    for j, x in enumerate(D):
        c5 = x["a"][3][4::5]; c5 = c5[np.isfinite(c5)]
        if len(c5) > 5:
            r = np.diff(np.log(c5))
            if np.std(r[:-1]) > 0 and np.std(r[1:]) > 0: rho[j] = np.corrcoef(r[:-1], r[1:])[0, 1]
    for j, day in enumerate(D):
        if day["half"]: continue
        a = day["a"]; yd = D[j - 1] if j > 0 else None
        yok = yd is not None and not yd["half"] and (pd.Timestamp(day["date"]) - pd.Timestamp(yd["date"])).days <= 4
        for T in range(600, 931, 30):
            c = ca(a, T)
            if not np.isfinite(c): continue
            s1 = 0
            if yok:
                y0, y1 = ca(yd["a"], T), ca(yd["a"], min(T + 30, 960))
                if np.isfinite(y0) and np.isfinite(y1) and y1 != y0: s1 = np.sign(y1 - y0)
            R3.row(X["1_SAME_HALF_HOUR"], day, s1, ca(a, min(T + 30, 955)) - c, ca(a, min(T + 60, 955)) - c)
            s4 = 0; c0 = ca(a, T - 30) if T > 600 else a[0, 0]
            if yok and np.isfinite(rho[j - 1]) and np.isfinite(c0) and c != c0:
                if rho[j - 1] > 0.10: s4 = np.sign(c - c0)
                elif rho[j - 1] < -0.10: s4 = -np.sign(c - c0)
            R3.row(X["4_AUTOCORR_REGIME"], day, s4, ca(a, min(T + 30, 955)) - c, ca(a, min(T + 60, 955)) - c)
        c = ca(a, 575)
        if np.isfinite(c):
            s2 = -1 if np.isfinite(E[j]) and E[j] >= q80 else 1 if np.isfinite(E[j]) and E[j] <= q20 else 0
            R3.row(X["2_OVERNIGHT_TUG"], day, s2, ca(a, 720) - c, ca(a, 955) - c)
            s3 = -1 if 4 <= kend[j] <= 8 else 1 if (kend[j] <= 3 or kst[j] <= 2) else 0
            R3.row(X["3_MONTH_END_CYCLE"], day, s3, ca(a, 720) - c, ca(a, 955) - c)
    out = dict(overnight_cuts=[float(q20), float(q80)])
    for k, rows in X.items():
        sc = R1.score(rows); out[k] = dict(H1=sc["next_1_bar"], H2=sc["next_4_bars"]); print(k, sc["next_1_bar"]["WORD"], sc["next_4_bars"]["WORD"], flush=True)
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
