#!/usr/bin/env python3
"""PREREG_2026-12-09_gamma-read-2024-25_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore g25_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import rb1_train2_v1 as R1
R1.YEARS = ["2023", "2024", "2025"]                       # 2023 for history only; read window below
import gmt_train2_v1 as G                                 # signals(): the rb2 rule, unchanged
RES = os.path.join(HERE, "g25_result_v1.json"); FIRST, LAST = "2024-01-02", "2025-10-31"; NSH = 2000

if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    D = R1.load(); HO.refuse(np.array([int(x["date"].replace("-", "")) for x in D]), "g25")
    S = [s for s in G.signals(D) if FIRST <= s[0] <= LAST]
    W = [x for x in D if FIRST <= x["date"] <= LAST]; di = {x["date"]: i for i, x in enumerate(W)}
    slots = list(range(630, 931, 60)); si = {T: k for k, T in enumerate(slots)}
    R1h = np.full((len(W), len(slots)), np.nan); R4h = np.full_like(R1h, np.nan); CL = np.full_like(R1h, np.nan)
    for i, x in enumerate(W):
        cap = 775 if x["half"] else 955
        for T in slots:
            c = R1.close_at(x["a"], T)
            if np.isfinite(c):
                CL[i, si[T]] = c; R1h[i, si[T]] = R1.close_at(x["a"], min(T + 60, cap)) - c; R4h[i, si[T]] = R1.close_at(x["a"], min(T + 240, cap)) - c
    ci = np.array([di[s[0]] for s in S]); ck = np.array([si[s[1]] for s in S]); cs = np.array([s[2] for s in S], float)
    def stats(R, rows):
        r = R[rows, ck]; ok = np.isfinite(r); hit = np.where(ok, (cs * r > 0), False).astype(float)
        bp = np.where(ok, cs * r / CL[rows, ck] * 1e4, np.nan)
        return float(hit.mean()), float(np.nanmean(bp))
    real1, real4 = stats(R1h, ci), stats(R4h, ci)
    yrs = np.array([x["date"][:4] for x in W]); half = np.array([x["half"] for x in W]); rng = np.random.default_rng(1209)
    sh1, sh4 = np.empty((NSH, 2)), np.empty((NSH, 2))
    for s_ in range(NSH):
        p = np.arange(len(W))
        for y in np.unique(yrs):
            for h in (False, True):
                ii = np.where((yrs == y) & (half == h))[0]; p[ii] = rng.permutation(ii)
        sh1[s_] = stats(R1h, p[ci]); sh4[s_] = stats(R4h, p[ci])
    p_hit = float((sh1[:, 0] >= real1[0]).mean()); word = "PASS" if p_hit <= 0.05 else ("NOT RESOLVED" if real1[0] > np.median(sh1[:, 0]) else "FAIL")
    r1 = R1h[ci, ck]; up = float(np.mean(np.where(np.isfinite(r1), r1 > 0, False)))
    by = {}
    for y in ("2024", "2025"):
        m = yrs[ci] == y; rr = r1[m]
        by[y] = dict(calls=int(m.sum()), right=round(float(np.mean(cs[m] * rr > 0)), 4) if m.any() else None, always_up=round(float(np.mean(rr > 0)), 4) if m.any() else None)
    out = dict(WORD=word, window=[FIRST, LAST], days=len(W), calls=int(len(S)), call_days=int(len(set(ci))),
               hit_1h=round(real1[0], 4), p_hit_1h=round(p_hit, 4), shuffle_hit_1h_median=round(float(np.median(sh1[:, 0])), 4), shuffle_hit_1h_p95=round(float(np.percentile(sh1[:, 0], 95)), 4),
               always_up_same_bars=round(up, 4), mean_bp_1h=round(real1[1], 2), p_bp_1h=round(float((sh1[:, 1] >= real1[1]).mean()), 4),
               hit_4h=round(real4[0], 4), mean_bp_4h=round(real4[1], 2), p_bp_4h=round(float((sh4[:, 1] >= real4[1]).mean()), 4), p_hit_4h=round(float((sh4[:, 0] >= real4[0]).mean()), 4),
               up_calls=int((cs > 0).sum()), up_right=round(float(np.mean(r1[cs > 0] > 0)), 4) if (cs > 0).any() else None,
               down_calls=int((cs < 0).sum()), down_right=round(float(np.mean(r1[cs < 0] < 0)), 4) if (cs < 0).any() else None, years=by)
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(out, indent=1, default=float))
