#!/usr/bin/env python3
"""PREREG_2026-12-09_research-batch4-gamma-loop-jumps-bursts-volume_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore rb4_train2_v1.py"""
import json, os, sys
from collections import deque
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rb1_train2_v1 as R1
import rb3_train2_v1 as R3                                       # daystate(), row(), kthr()
RES = os.path.join(HERE, "rb4_result_v1.json"); ca = R1.close_at
FOMC = {l.strip() for l in open(os.path.join(HERE, "a16_inputs", "fomc_decision_days.txt")) if l.strip()}


def m20(h):
    return np.nanmedian(np.array(h), 0) if len(h) == 20 else None


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    D = R1.load(); ST = R3.daystate(D)
    X = {k: [] for k in ("1_5M_GEX_LOOP", "2_JUMP_FADE", "2s_FOMC_1400_FADE", "3_DRIFT_BURST_REV", "4_HIGH_VOLUME_REV")}
    h5, hsq, hv30, hlv30, hb30 = (deque(maxlen=20) for _ in range(5))
    T5 = list(range(575, 951, 5)); T30 = list(range(600, 931, 30))
    for j, day in enumerate(D):
        a = day["a"]; O, Hh, L, C, V = a; pc = day["pc"]; st = ST[j]
        pC = np.concatenate([[pc], C[:-1]]); lm = np.log(C / pC); lm[0] = np.nan
        b5 = np.full(390, np.nan); v30 = np.full(390, np.nan); lv30b = np.full(390, np.nan); b30 = np.full(390, np.nan)
        for T in T5:
            i = T - 571; b5[i] = C[i] / C[i - 5] - 1 if i >= 5 else C[i] / O[0] - 1
        for T in range(600, 951, 5):
            i = T - 571; v30[i] = np.nansum(V[i - 29:i + 1])
        for T in T30:
            i = T - 571; b30[i] = C[i] / C[i - 30] - 1 if i >= 30 else C[i] / O[0] - 1; vv = np.nansum(V[i - 29:i + 1]); lv30b[i] = np.log(vv) if vv > 0 else np.nan
        M5, MSQ, MV30, MB30 = m20(h5), m20(hsq), m20(hv30), m20(hb30)
        if not day["half"] and np.isfinite(pc) and M5 is not None:
            sh = st["sh"]
            for T in T5:
                i = T - 571; c = C[i]
                if not np.isfinite(c): continue
                b = b5[i]; s1 = s2 = 0
                if T >= 580 and np.isfinite(b):
                    m = c / pc - 1
                    if st["low"] and np.isfinite(sh) and abs(m) >= R3.kthr(sh, T) and np.sign(b) == np.sign(m) and abs(b) >= 1.5 * M5[i]: s1 = np.sign(m)
                    if day["date"] not in FOMC and M5[i] > 0 and abs(b / M5[i]) >= 4: s2 = -np.sign(b)
                R3.row(X["1_5M_GEX_LOOP"], day, s1, ca(a, min(T + 5, 955)) - c, ca(a, min(T + 20, 955)) - c)
                R3.row(X["2_JUMP_FADE"], day, s2, ca(a, min(T + 30, 955)) - c, ca(a, min(T + 60, 955)) - c)
            if day["date"] in FOMC:
                c, c0 = ca(a, 845), ca(a, 840)
                if np.isfinite(c) and np.isfinite(c0): R3.row(X["2s_FOMC_1400_FADE"], day, -np.sign(c - c0), ca(a, 875) - c, ca(a, 905) - c)
            for T in range(600, 951, 5):
                i = T - 571; c = C[i]
                if not np.isfinite(c): continue
                s = 0; seg = MSQ[i - 29:i + 1]
                base = C[i - 30] if i >= 30 else O[0]                                    # no wrap-around at 10:00
                if np.isfinite(base) and np.isfinite(seg).all() and seg.sum() > 0:
                    z = np.log(c / base) / np.sqrt(seg.sum())
                    if abs(z) >= 2.576 and np.isfinite(MV30[i]) and v30[i] >= 1.5 * MV30[i]: s = -np.sign(z)
                R3.row(X["3_DRIFT_BURST_REV"], day, s, ca(a, min(T + 30, 955)) - c, ca(a, min(T + 60, 955)) - c)
            LV = np.array(hlv30)
            for T in T30:
                i = T - 571; c = C[i]
                if not np.isfinite(c): continue
                s = 0; mu, sd = np.nanmean(LV[:, i]), np.nanstd(LV[:, i], ddof=1)
                if np.isfinite(lv30b[i]) and sd > 0 and (lv30b[i] - mu) / sd >= 1.5 and np.isfinite(b30[i]) and abs(b30[i]) >= MB30[i] and b30[i] != 0: s = -np.sign(b30[i])
                R3.row(X["4_HIGH_VOLUME_REV"], day, s, ca(a, min(T + 30, 955)) - c, ca(a, min(T + 60, 955)) - c)
        h5.append(np.abs(b5)); hsq.append(lm ** 2); hv30.append(v30); hlv30.append(lv30b); hb30.append(np.abs(b30))
    out = {}
    for k, rows in X.items():
        sc = R1.score(rows); out[k] = dict(H1=sc["next_1_bar"], H2=sc["next_4_bars"]); print(k, sc["next_1_bar"]["WORD"], sc["next_4_bars"]["WORD"], flush=True)
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
