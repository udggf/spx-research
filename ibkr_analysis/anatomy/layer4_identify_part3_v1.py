"""Layer 4 identification part 3: Crabel upthrust / spring, Shannon AVWAP cross. PREREG_2026-11-22_layer4-identification-daily-v1.md (part 3).
python -I layer4_identify_part3_v1.py <panel parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
P = Panel(sys.argv[1]); OUT = sys.argv[2]
DES, CON = [str(y) for y in range(2016, 2020)], [str(y) for y in range(2020, 2024)]


def detect(B):                                   # copied from layer4B2.py (Crabel strict 4-rule upthrust / spring)
    o, h, l, c = B["o"], B["h"], B["l"], B["c"]; n = len(c); R = h - l; out = []
    for t in range(6, n):
        mid = (h[t] + l[t]) / 2
        if R[t] <= R[t - 1]:
            continue
        for p in range(t - 5, t - 1):
            if h[p] > h[p - 1] and h[p] > h[p + 1] and h[t] > h[p] and c[t] < min(c[t - 1], c[t - 2]) and c[t] < h[p] and c[t] < o[t] and c[t] < mid:
                out.append((t, -1)); break
        else:
            for p in range(t - 5, t - 1):
                if l[p] < l[p - 1] and l[p] < l[p + 1] and l[t] < l[p] and c[t] > max(c[t - 1], c[t - 2]) and c[t] > l[p] and c[t] > o[t] and c[t] > mid:
                    out.append((t, 1)); break
    return out


def z2(a, na, b, nb):
    p = (a + b) / (na + nb); se = np.sqrt(p * (1 - p) * (1 / na + 1 / nb)); return (a / na - b / nb) / se if se > 0 and na and nb else np.nan


rows = []


def judge(name, sig, hit, base_m, yr, info=None, info_hit=None):
    out = dict(item=name)
    for per, yrs in (("D", DES), ("C", CON)):
        s = sig & np.isin(yr, yrs); m = base_m & np.isin(yr, yrs)
        out[f"n{per}"] = int(s.sum()); out[f"h{per}"] = hit[s].mean() if s.sum() else np.nan; out[f"b{per}"] = hit[m].mean()
        out[f"z{per}"] = z2(hit[s].sum(), s.sum(), hit[m].sum(), m.sum())
        if info is not None:
            ih = hit if info_hit is None else info_hit
            mi = info & np.isin(yr, yrs); out[f"i{per}"] = ih[mi].mean() if mi.sum() else np.nan
    ys = [y for y in DES + CON if (sig & (yr == y)).sum() >= 5]
    good = sum(hit[sig & (yr == y)].mean() > hit[base_m & (yr == y)].mean() for y in ys)
    out["years"] = f"{good}/{len(ys)}"; rare = out["nD"] < 30 or out["nC"] < 30
    ok = (not rare) and all(out[f"h{p}"] > out[f"b{p}"] and out[f"z{p}"] >= 2 for p in "DC") and good >= 0.75 * max(len(ys), 1)
    out["verdict"] = "TOO RARE" if rare else ("PASS" if ok else "FAIL"); rows.append(out)


Dd = P.bars("daily"); s50 = pd.Series(Dd["c"]).rolling(50).mean().values
stage = np.where((Dd["c"] > s50) & (s50 > np.r_[np.nan, s50[:-1]]) & (Dd["st"] > 0), 1, np.where((Dd["c"] < s50) & (s50 < np.r_[np.nan, s50[:-1]]) & (Dd["st"] < 0), -1, 0))
stage_prev = np.r_[0, stage[:-1]]
for tf in ("15m", "1h", "4h", "daily"):
    B = P.bars(tf); n = B["n"]; h, l, c, atr, yr = B["h"], B["l"], B["c"], B["atr"], B["yr"]
    valid = (np.arange(n) < n - 12); valid[:40] = False
    isH, isL = np.zeros(n, bool), np.zeros(n, bool)
    for known, i, kind, p in B["piv"]:
        (isH if kind == "H" else isL)[i] = True
    winH, winL = np.zeros(n, bool), np.zeros(n, bool)
    for dk in range(4):
        winH[:n - dk] |= isH[dk:]; winL[:n - dk] |= isL[dk:]
    up3, dn3 = c > np.r_[np.full(3, np.nan), c[:-3]], c < np.r_[np.full(3, np.nan), c[:-3]]
    ev = detect(B); ut, sp = np.zeros(n, bool), np.zeros(n, bool)
    for t, d in ev:
        (sp if d > 0 else ut)[t] = True
    judge(f"{tf} Crabel UPTHRUST -> swing top", ut & valid, winH, valid, yr, info=valid & up3)
    judge(f"{tf} Crabel SPRING -> swing bottom", sp & valid, winL, valid, yr, info=valid & dn3)
    if tf in ("15m", "1h"):
        race = np.zeros(n, int)
        for k in range(n - 11):
            for t in range(k + 1, k + 11):
                if c[t] > h[k] + 0.5 * atr[k]:
                    race[k] = 1; break
                if c[t] < l[k] - 0.5 * atr[k]:
                    race[k] = -1; break
        t4 = (B["o"] + h + l + c) / 4; C1, C0 = np.cumsum(t4 * B["v"]), np.cumsum(B["v"])
        A = {1: np.zeros(n, bool), -1: np.zeros(n, bool)}; Bx = {1: np.zeros(n, bool), -1: np.zeros(n, bool)}
        for known, p, kind, price in B["piv"]:                 # copied logic from layer4C.py
            d = 1 if kind == "H" else -1
            if stage_prev[B["day"][known]] != d:
                continue
            b1, b0 = (C1[p - 1], C0[p - 1]) if p > 0 else (0.0, 0.0)
            a_idx = -1
            for t in range(known, min(known + 50, n)):
                if (d > 0 and h[t] > price) or (d < 0 and l[t] < price):
                    break
                av = (C1[t] - b1) / (C0[t] - b0)
                below = (c[t] < av) if d > 0 else (c[t] > av)
                if a_idx < 0 and below:
                    a_idx = t; A[d][t] = True
                elif a_idx >= 0 and not below:
                    Bx[d][t] = True; break
        for d, nm in ((1, "LONG (uptrend resumes)"), (-1, "SHORT (downtrend resumes)")):
            judge(f"{tf} AVWAP cross entry B {nm}", Bx[d] & valid, race == d, valid, yr, info=A[d] & valid)
R = pd.DataFrame(rows); R.to_csv(os.path.join(OUT, "layer4_identify_part3_v1.csv"), index=False)
lines = ["LAYER 4 IDENTIFICATION PART 3 - CRABEL UPTHRUST / SPRING, SHANNON AVWAP CROSS (vs every bar; z >= 2 both halves)", ""]
for _, r in R.iterrows():
    lab = "after a 3-bar move" if "Crabel" in r["item"] else "entry A (buy the dip)"
    inf = f" | [info] {lab} {100 * r.iD:.0f}/{100 * r.iC:.0f}%" if pd.notna(r.get("iD")) else ""
    lines.append(f"{r['item']:45s} n {r.nD}/{r.nC} | hit {100 * r.hD:.1f}/{100 * r.hC:.1f}% vs every bar {100 * r.bD:.1f}/{100 * r.bC:.1f}% (z {r.zD:+.1f}/{r.zC:+.1f}) | years {r.years}{inf} -> {r.verdict}")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer4_identify_part3_v1_report.txt"), "w", encoding="utf-8").write(txt)
