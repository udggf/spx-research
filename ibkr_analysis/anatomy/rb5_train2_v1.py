#!/usr/bin/env python3
"""PREREG_2026-12-09_research-batch5-practitioner-reads_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore rb5_train2_v1.py"""
import json, os, sys
from collections import deque
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rb1_train2_v1 as R1
import rb3_train2_v1 as R3
RES = os.path.join(HERE, "rb5_result_v1.json"); ca = R1.close_at


def value_area(a):
    tp = (a[1] + a[2] + a[3]) / 3; v = a[4]; ok = np.isfinite(tp) & np.isfinite(v) & (v > 0)
    if ok.sum() < 30: return np.nan, np.nan
    b = np.round(tp[ok] / 0.10).astype(int); vb = pd.Series(v[ok]).groupby(b).sum().sort_index()
    ks, vs = vb.index.to_numpy(), vb.to_numpy(); tot = vs.sum(); i = lo = hi = int(np.argmax(vs)); acc = vs[i]
    while acc < 0.70 * tot and (lo > 0 or hi < len(vs) - 1):
        up = vs[hi + 1] if hi < len(vs) - 1 else -1; dn = vs[lo - 1] if lo > 0 else -1
        if up >= dn: hi += 1; acc += vs[hi]
        else: lo -= 1; acc += vs[lo]
    return ks[hi] * 0.10, ks[lo] * 0.10


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    D = R1.load(); X = {k: [] for k in ("1_MORNING_VWAP_HOLD", "2_SWEEP_RECLAIM", "3_ROUND_NUMBERS", "4_EIGHTY_PCT_RULE")}
    h15 = deque(maxlen=20); prev = None
    for j, day in enumerate(D):
        a = day["a"]; O, Hh, L, C, V = a
        r15 = np.full(390, np.nan)
        for T in range(585, 961, 5):
            i = T - 571; s0 = max(0, i - 14); r15[i] = np.nanmax(Hh[s0:i + 1]) - np.nanmin(L[s0:i + 1])
        ok_prev = prev is not None and (pd.Timestamp(day["date"]) - pd.Timestamp(prev["date"])).days <= 4
        if not day["half"] and len(h15) == 20:
            M15 = np.nanmedian(np.array(h15), 0); tp = (Hh + L + C) / 3; cvw = np.nancumsum(np.nan_to_num(tp * V)); cvo = np.nancumsum(np.nan_to_num(V))
            for T in range(585, 691, 5):                                       # 1 morning VWAP hold, 09:45-11:30
                i = T - 571; c = C[i]
                if not np.isfinite(c) or cvo[i] <= 0: continue
                vw = cvw[i] / cvo[i]; band = 0.3 * M15[i]; bl, bh = np.nanmin(L[i - 4:i + 1]), np.nanmax(Hh[i - 4:i + 1]); s = 0
                if np.isfinite(band):
                    if np.nanmax(Hh[:i + 1]) > vw and vw <= bl <= vw + band and c >= vw: s = 1
                    elif np.nanmin(L[:i + 1]) < vw and vw - band <= bh <= vw and c <= vw: s = -1
                R3.row(X["1_MORNING_VWAP_HOLD"], day, s, ca(a, T + 15) - c, ca(a, T + 60) - c)
            pdh = np.nanmax(prev["a"][1]) if ok_prev and not prev["half"] else np.nan; pdl = np.nanmin(prev["a"][2]) if ok_prev and not prev["half"] else np.nan
            usedU = usedD = False
            for T in range(580, 951, 5):                                       # 2 sweep and reclaim; 3 round numbers (09:40-15:50)
                i = T - 571; c = C[i]
                if not np.isfinite(c): continue
                bl, bh = np.nanmin(L[i - 4:i + 1]), np.nanmax(Hh[i - 4:i + 1]); s2 = s3 = 0
                if T >= 580 and np.isfinite(pdl):
                    if not usedU and bl < pdl and c > pdl: s2 = 1; usedU = True
                    elif not usedD and bh > pdh and c < pdh: s2 = -1; usedD = True
                if T >= 580 and i >= 15 and np.isfinite(C[i - 15]):
                    N = np.ceil(c); fr = N - c; Nf = np.floor(c); fa = c - Nf
                    if 0 < fr < 0.10 and c > C[i - 15]: s3 = -1
                    elif 0 < fa < 0.10 and c < C[i - 15]: s3 = 1
                R3.row(X["2_SWEEP_RECLAIM"], day, s2, ca(a, min(T + 30, 955)) - c, ca(a, min(T + 60, 955)) - c)
                R3.row(X["3_ROUND_NUMBERS"], day, s3, ca(a, min(T + 15, 955)) - c, ca(a, min(T + 60, 955)) - c)
            s4, T4 = 0, 630                                                     # 4 eighty-percent rule
            if ok_prev and not prev["half"]:
                vah, val = value_area(prev["a"])
                if np.isfinite(vah) and np.isfinite(O[0]):
                    side = -1 if O[0] > vah else 1 if O[0] < val else 0; run = 0
                    if side:
                        for T in range(600, 931, 30):
                            cc = ca(a, T); run = run + 1 if (np.isfinite(cc) and val <= cc <= vah) else 0
                            if run == 2: s4, T4 = side, T; break
            c = ca(a, T4)
            if np.isfinite(c): R3.row(X["4_EIGHTY_PCT_RULE"], day, s4, ca(a, min(T4 + 30, 955)) - c, ca(a, 955) - c)
        h15.append(r15); prev = day
    out = {}
    for k, rows in X.items():
        sc = R1.score(rows); out[k] = dict(H1=sc["next_1_bar"], H2=sc["next_4_bars"]); print(k, sc["next_1_bar"]["WORD"], sc["next_4_bars"]["WORD"], flush=True)
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
