#!/usr/bin/env python3
"""The four "no built-in answer" checks, as redefined in SPEC section 10 (cap and check A in volatility units; B, C, D on real cents).
Arithmetic on outcomes; nothing is fitted. Allowed rows only.   usage: n1_checks_abcd_train2_v2.py <dataset.npz> <out.json>"""
import json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H

path, outp = sys.argv[1], sys.argv[2]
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
    ok = np.isfinite(v); v, d = v[ok], d[ok]; m = v.mean()
    se = np.sqrt((pd.Series(v - m).groupby(d).sum() ** 2).sum()) / len(v)
    return float(m), float(se), int(len(v))


# ---- the volatility unit and the scaled outcome
u = vol / np.median(vol); Z = Y / u[:, None]
ter = np.searchsorted(np.quantile(vol, [1 / 3, 2 / 3]), vol)
out["unit"] = {"median_dec_vol": round(float(np.median(vol)), 5), "mean_unit_by_third": [round(float(u[ter == t].mean()), 3) for t in range(3)], "median_dec_vol_by_symbol": {str(s): round(float(np.median(vol[sym == s])), 5) for s in SYMS}}
print("volatility unit: %s" % out["unit"], flush=True)

# ---- A1 / A2 for each cap rule, in the stated order; the first rule that passes A1 is used
out["A"] = {}; chosen = None
for rule, q in (("p99", 0.99), ("p99.8", 0.998), ("none", None)):
    B = float(np.quantile(np.abs(Z), q)) if q else np.inf
    Zc = np.clip(Z, -B, B); Yc = Zc * u[:, None]
    a1 = {}; a1_fail = 0; worst = 0.0
    for a, nm in enumerate(ACT):
        row = {}
        for s in SYMS:
            m = sym == s; g = float(Yc[m, a].mean() - Y[m, a].mean()); row[str(s)] = round(g, 2); worst = max(worst, abs(g)); a1_fail += abs(g) > 3
        a1[nm] = row
    a2 = {}; a2_fail = 0
    for a, nm in enumerate(ACT):
        c = float(Zc[:, a].mean()); cells = []
        for t in range(3):
            m = ter == t; real, se, _ = cl_mean(Y[m, a], dt[m]); gap = c * float(u[m].mean()) - real
            bad = abs(gap) > 3 and abs(gap) > 2 * se; a2_fail += bad
            cells.append({"third": t, "implied_c": round(c * float(u[m].mean()), 2), "real_c": round(real, 2), "gap_c": round(gap, 2), "se": round(se, 2), "fail": bool(bad)})
        a2[nm] = cells
    out["A"][rule] = {"bound_vol_units": (round(B, 1) if q else None), "A1_cells_beyond_3c": int(a1_fail), "A1_worst_gap_c": round(worst, 2), "A1": a1, "A2_cells_failing": int(a2_fail), "A2": a2}
    print("\nCHECK A  cap rule %-6s bound %s vol-units | A1: %d of %d cells beyond 3 cents (worst %.2f) | A2: %d of 24 cells failing" % (rule, out["A"][rule]["bound_vol_units"], a1_fail, len(ACT) * len(SYMS), worst, a2_fail), flush=True)
    for nm in ACT:
        print("  %-12s A1 by symbol %s | A2 gap by vol third %s" % (nm, list(a1[nm].values()), [(x["gap_c"], x["se"], "FAIL" if x["fail"] else "ok") for x in a2[nm]]), flush=True)
    if chosen is None and a1_fail == 0: chosen = rule
out["A"]["cap_rule_chosen"] = chosen; out["A"]["A2_pass_for_chosen"] = bool(out["A"][chosen]["A2_cells_failing"] == 0)
print("\n  cap rule chosen by A1: %s | A2 for that rule: %s" % (chosen, "PASS" if out["A"]["A2_pass_for_chosen"] else "FAIL -> the volatility third becomes an input"), flush=True)

# ---- B: call plus put of each style minus the drift allowance (positive beyond 2 se stops the build; negative is a cost of the exit)
mu = {s: float(mv15[sym == s].mean()) / 15.0 for s in SYMS}; mu_row = np.array([mu[s] for s in sym])
Bq = {}; b_stop = 0
print("\nCHECK B  call + put of each style minus drift allowance, cents")
for k, st in enumerate(STY):
    ssum = Y[:, k] + Y[:, NS + k] - mu_row * (HOLD[:, k] - HOLD[:, NS + k])
    m_, se, n = cl_mean(ssum, dt); z = m_ / se; b_stop += z > 2
    bys = {str(s): round(cl_mean(ssum[sym == s], dt[sym == s])[0] / cl_mean(ssum[sym == s], dt[sym == s])[1], 2) for s in SYMS}
    Bq[st] = {"sum_c": round(m_, 2), "se": round(se, 2), "z": round(z, 2), "hold_call_m": round(float(HOLD[:, k].mean()), 1), "hold_put_m": round(float(HOLD[:, NS + k].mean()), 1),
              "mean_call_c": round(float(Y[:, k].mean()), 2), "mean_put_c": round(float(Y[:, NS + k].mean()), 2), "z_by_symbol": bys,
              "reading": "STOP" if z > 2 else ("cost of the exit" if z < -2 else "zero")}
    print("  %-8s sum %+6.2f (se %.2f, z %+5.2f) | call %+5.2f put %+5.2f | held %.1f / %.1f min | z by symbol %s | %s" % (st, m_, se, z, Bq[st]["mean_call_c"], Bq[st]["mean_put_c"], Bq[st]["hold_call_m"], Bq[st]["hold_put_m"], bys, Bq[st]["reading"]), flush=True)
out["B"] = {"styles": Bq, "pass": bool(b_stop == 0)}
print("  B: %s" % ("PASS" if b_stop == 0 else "FAIL"))

# ---- C: the same in ten bands of the 5-minute band position
edges = np.quantile(b5, np.linspace(0.1, 0.9, 9)); band = np.searchsorted(edges, b5); out["band_edges"] = [round(float(e), 3) for e in edges]
Cq = {}; c2 = c3p = cells = 0
print("\nCHECK C  the same by band of the (within-day) 5-minute band position; band 0 = lowest")
for k, st in enumerate(STY):
    ssum = Y[:, k] + Y[:, NS + k] - mu_row * (HOLD[:, k] - HOLD[:, NS + k]); zs = []; ms_ = []
    for b in range(10):
        m_, se, n = cl_mean(ssum[band == b], dt[band == b]); z = m_ / se; zs.append(round(z, 2)); ms_.append(round(m_, 2)); cells += 1; c2 += abs(z) > 2; c3p += z > 3
    Cq[st] = {"sum_c": ms_, "z": zs}
    print("  %-8s sums %s" % (st, ms_)); print("  %-8s z    %s" % ("", zs), flush=True)
c_pass = (c3p == 0) and (c2 <= 0.10 * cells)
out["C"] = {"styles": Cq, "cells": int(cells), "beyond_2se": int(c2), "positive_beyond_3se": int(c3p), "pass": bool(c_pass)}
print("  C: %s (%d of %d cells beyond 2 standard errors, %d positive beyond 3)" % ("PASS" if c_pass else "FAIL", c2, cells, c3p))

# ---- D: win rate beside the mean, by action and band
Dq = {}; flagged = []
print("\nCHECK D  winners %% / mean cents by band")
for a, nm in enumerate(ACT):
    w = [round(100 * float((Y[band == b, a] > 0).mean()), 1) for b in range(10)]; mn = [round(float(Y[band == b, a].mean()), 2) for b in range(10)]
    al = {"win_pct": round(100 * float((Y[:, a] > 0).mean()), 1), "mean_c": round(float(Y[:, a].mean()), 2), "avg_win_c": round(float(Y[Y[:, a] > 0, a].mean()), 1), "avg_loss_c": round(float(Y[Y[:, a] <= 0, a].mean()), 1), "hold_m": round(float(HOLD[:, a].mean()), 1), "sd_c": round(float(Y[:, a].std()), 1)}
    Dq[nm] = {"win_pct": w, "mean_c": mn, "all": al}
    flagged += ["%s band %d (%.1f%%, %+.2f)" % (nm, b, w[b], mn[b]) for b in range(10) if w[b] > 60 and mn[b] <= 0]
    print("  %-12s all: win %.1f%% mean %+.2f avg win %+.1f avg loss %+.1f held %.1f min sd %.0f" % (nm, al["win_pct"], al["mean_c"], al["avg_win_c"], al["avg_loss_c"], al["hold_m"], al["sd_c"]))
    print("  %-12s win by band %s" % ("", w)); print("  %-12s mean by band %s" % ("", mn), flush=True)
out["D"] = {"actions": Dq, "flagged": flagged}
print("  D flagged: %s" % (flagged or "none"))
json.dump(out, open(outp, "w"), indent=1)
print("\nCHECKS_END cap %s  A2 %s  B %s  C %s" % (chosen, out["A"]["A2_pass_for_chosen"], out["B"]["pass"], out["C"]["pass"]), flush=True)
