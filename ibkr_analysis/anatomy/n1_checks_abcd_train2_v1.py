#!/usr/bin/env python3
"""The four "no built-in answer" checks of SPEC_2026-12-02_next-design-target-exits-hygiene-bar_v1.md (section 3 and section 9).
Arithmetic on outcomes; nothing is fitted. Allowed rows only (holdout_2021.keep, then refuse).
  usage: n1_checks_abcd_train2_v1.py <dataset.npz> <out.json> [old]
With `old` it also reports what the OLD scoring (vol-scaled, clipped -150 / +250, Huber 75) made of the same outcomes."""
import json, os, sys
import numpy as np
import pandas as pd
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H

path, outp = sys.argv[1], sys.argv[2]; OLD = len(sys.argv) > 3 and sys.argv[3] == "old"
D = np.load(path)
K = H.keep(D["dec_dt"].astype(np.int64))
dt = D["dec_dt"].astype(np.int64)[K]; H.refuse(dt, "checks A-D")
Y = D["Y_moves"].astype(np.float64)[K]; EX = D["Y_exm"].astype(np.float64)[K]; ENT = D["dec_entm"].astype(np.float64)[K]
sym = D["dec_sym"].astype(int)[K]; mv15 = D["mv_15m"].astype(np.float64)[K]; vol = D["dec_vol"].astype(np.float64)[K]
b5 = D["X1m"][D["dec_gk"].astype(np.int64)[K]][:, 6].astype(np.float64)
NS = Y.shape[1] // 2
STY = {3: ["quick_target", "midline", "runner"], 4: ["scalp", "target", "midline", "runner"]}[NS]
ACT = ["call_" + s for s in STY] + ["put_" + s for s in STY]
SYMS = sorted(np.unique(sym).tolist())
HOLD = EX - ENT[:, None]
out = {"dataset": os.path.basename(path), "rows": int(len(dt)), "days": int(len(np.unique(dt))), "first": int(dt.min()), "last": int(dt.max()), "styles": STY}
print("rows %d, days %d, %d to %d, %d styles a side, symbols %s" % (len(dt), out["days"], dt.min(), dt.max(), NS, SYMS), flush=True)


def cl_mean(v, d):
    """mean and day-clustered standard error"""
    ok = np.isfinite(v); v, d = v[ok], d[ok]; m = v.mean()
    se = np.sqrt((pd.Series(v - m).groupby(d).sum() ** 2).sum()) / len(v)
    return float(m), float(se), int(len(v))


def huber_loc(y, delta):
    f = lambda c: np.clip(y - c, -delta, delta).sum()
    return float(brentq(f, y.min(), y.max()))


# ---- the cap: one absolute bound per symbol = the 99th percentile of |outcome| over all its actions (0.5% beyond on each side, roughly)
CAP = {s: float(np.quantile(np.abs(Y[sym == s]), 0.99)) for s in SYMS}
Yc = Y.copy()
for s in SYMS:
    Yc[sym == s] = np.clip(Y[sym == s], -CAP[s], CAP[s])
out["cap_cents_by_symbol"] = {str(s): round(v, 1) for s, v in CAP.items()}
print("cap by symbol (cents): %s" % out["cap_cents_by_symbol"], flush=True)

# ---- A. location: the squared-error constant of the capped target (its mean) against the mean of the uncapped outcomes
A = {}; a_fail = 0
print("\nCHECK A  capped mean minus uncapped mean, cents (pass within 3)")
for a, nm in enumerate(ACT):
    row = {}
    for s in SYMS + ["all"]:
        m = np.ones(len(dt), bool) if s == "all" else (sym == s)
        gap = float(Yc[m, a].mean() - Y[m, a].mean()); row[str(s)] = {"uncapped_mean": round(float(Y[m, a].mean()), 2), "capped_minus_uncapped": round(gap, 2)}
        if s != "all" and abs(gap) > 3: a_fail += 1
    A[nm] = row
    print("  %-18s " % nm + "  ".join("%s: %+6.2f (mean %+6.2f)" % (k, v["capped_minus_uncapped"], v["uncapped_mean"]) for k, v in row.items()), flush=True)
out["A"] = {"cells": A, "cells_beyond_3c": a_fail, "pass": a_fail == 0}
print("  A: %s (%d action-symbol cells beyond 3 cents)" % ("PASS" if a_fail == 0 else "FAIL", a_fail))

# ---- B. call plus put of each style, minus the drift allowance; pooled over symbols (judged) and by symbol (shown)
mu = {s: float(mv15[sym == s].mean()) / 15.0 for s in SYMS}; mu_row = np.array([mu[s] for s in sym])
Bq = {}; b_fail = 0
print("\nCHECK B  call + put of each style minus drift allowance, cents (judged pooled: pass within 2 standard errors)")
for k, st in enumerate(STY):
    ssum = Y[:, k] + Y[:, NS + k] - mu_row * (HOLD[:, k] - HOLD[:, NS + k])
    m_, se, n = cl_mean(ssum, dt); z = m_ / se
    if abs(z) > 2: b_fail += 1
    bys = {}
    for s in SYMS:
        ms, ss, _ = cl_mean(ssum[sym == s], dt[sym == s]); bys[str(s)] = {"sum_c": round(ms, 2), "z": round(ms / ss, 2)}
    Bq[st] = {"sum_c": round(m_, 2), "se": round(se, 2), "z": round(z, 2), "raw_sum_c": round(float((Y[:, k] + Y[:, NS + k]).mean()), 2),
              "hold_call_m": round(float(HOLD[:, k].mean()), 1), "hold_put_m": round(float(HOLD[:, NS + k].mean()), 1), "by_symbol": bys}
    print("  %-13s sum %+6.2f (se %.2f, z %+5.2f) | raw %+6.2f | held %.1f / %.1f min | by symbol z: %s" % (st, m_, se, z, Bq[st]["raw_sum_c"], Bq[st]["hold_call_m"], Bq[st]["hold_put_m"], {s: v["z"] for s, v in bys.items()}), flush=True)
out["B"] = {"styles": Bq, "styles_beyond_2se": b_fail, "pass": b_fail == 0}
print("  B: %s" % ("PASS" if b_fail == 0 else "FAIL"))

# ---- C. the same in ten bands of the 5-minute band position. Fail: any cell beyond 3 standard errors, or more than 10% of cells beyond 2.
edges = np.quantile(b5, np.linspace(0.1, 0.9, 9)); band = np.searchsorted(edges, b5)
out["band_edges"] = [round(float(e), 3) for e in edges]
Cq = {}; c2 = c3 = cells = 0
print("\nCHECK C  call + put minus drift allowance by band of the 5-minute band position (z; band 0 = lowest)")
for k, st in enumerate(STY):
    ssum = Y[:, k] + Y[:, NS + k] - mu_row * (HOLD[:, k] - HOLD[:, NS + k]); zs = []; ms_ = []
    for b in range(10):
        m_, se, n = cl_mean(ssum[band == b], dt[band == b]); z = m_ / se; zs.append(round(z, 2)); ms_.append(round(m_, 2)); cells += 1
        c2 += abs(z) > 2; c3 += abs(z) > 3
    Cq[st] = {"sum_c": ms_, "z": zs}
    print("  %-13s sums %s" % (st, ms_)); print("  %-13s z    %s" % ("", zs), flush=True)
c_pass = (c3 == 0) and (c2 <= 0.10 * cells)
out["C"] = {"styles": Cq, "cells": int(cells), "beyond_2se": int(c2), "beyond_3se": int(c3), "pass": bool(c_pass)}
print("  C: %s (%d of %d cells beyond 2 standard errors, %d beyond 3)" % ("PASS" if c_pass else "FAIL", c2, cells, c3))

# ---- D. win rate beside the mean, by action and band; cells above 60% winners with a mean at or below zero are listed
Dq = {}; flagged = []
print("\nCHECK D  winners %% / mean cents by band (cells above 60%% winners with a mean at or below zero are flagged)")
for a, nm in enumerate(ACT):
    w = [round(100 * float((Y[band == b, a] > 0).mean()), 1) for b in range(10)]; mn = [round(float(Y[band == b, a].mean()), 2) for b in range(10)]
    Dq[nm] = {"win_pct": w, "mean_c": mn}
    flagged += ["%s band %d (%.1f%%, %+.2f)" % (nm, b, w[b], mn[b]) for b in range(10) if w[b] > 60 and mn[b] <= 0]
    print("  %-18s win %s" % (nm, w)); print("  %-18s mean %s" % ("", mn), flush=True)
out["D"] = {"actions": Dq, "flagged": flagged}
print("  D flagged: %s" % (flagged or "none"))

# ---- the OLD scoring on the same outcomes: how far its fitted level sat above the plain mean of what it was scoring
if OLD:
    s_row = (np.median(vol) / np.maximum(vol, 1e-6))[:, None]
    Ys = Y * s_row; drift = Ys.mean(axis=0, keepdims=True); sd = np.maximum(Ys.std(axis=0, keepdims=True), 1.0); scale = float(sd.mean())
    U = (Ys - drift - 9.0 * s_row) / sd * scale; Rr = np.clip(U, -150.0, 250.0)
    O = {}
    print("\nOLD SCORING  Huber-75 level of the clipped target minus the plain mean of the unclipped one, cents (the lift the scoring itself added)")
    for a, nm in enumerate(ACT):
        allv = huber_loc(Rr[:, a], 75.0) - float(U[:, a].mean())
        byb = [round(huber_loc(Rr[band == b, a], 75.0) - float(U[band == b, a].mean()), 1) for b in range(10)]
        O[nm] = {"lift_all_c": round(allv, 1), "lift_by_band_c": byb, "plain_mean_by_band_c": [round(float(U[band == b, a].mean()), 1) for b in range(10)], "huber_level_by_band_c": [round(huber_loc(Rr[band == b, a], 75.0), 1) for b in range(10)]}
        print("  %-18s all %+6.1f | by band %s" % (nm, allv, byb)); print("  %-18s plain mean by band %s | Huber level by band %s" % ("", O[nm]["plain_mean_by_band_c"], O[nm]["huber_level_by_band_c"]), flush=True)
    out["old_scoring"] = O
json.dump(out, open(outp, "w"), indent=1)
print("\nCHECKS_END A %s  B %s  C %s" % (out["A"]["pass"], out["B"]["pass"], out["C"]["pass"]), flush=True)
