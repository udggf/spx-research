#!/usr/bin/env python3
"""Plan N6, step 1 (`n6_step1_three_arms_train2_v1.py`): is there an interaction between the candle and momentum reads at all?
SPEC_2026-12-03_non-hardcoded-interaction-map_v1.md, sections 3 and 4. NOT TO BE RUN before Antigravity's line-by-line audit.

Three models on the same 20 stage-1 inputs, fitted on Dec 2018 - Dec 2020 (four symbols), scored once on SPY 2022 - 2024.
No row of 2025 is scored. Target: the eight action outcomes in volatility units, capped at the 99.8th percentile of the fit rows.
  Arm 0  additive only: hinge splines (knots at the 20th / 50th / 80th percentile of the fit rows) of the 14 candle and momentum
         inputs plus the two larger-frame indicators = 58 columns, ridge, one penalty from {0.01..100} x the number of fit rows by 4-block purged day CV (audit S1-B1).
  Arm A  Arm 0's 58 columns + 480 tensor columns (the 30 mapped candle x momentum pairs, 4 x 4 each) + 360 modulator columns
         (each pair's two bilinear summaries x the six context inputs) = 898 columns, ridge with two penalties (main, interaction)
         from {0.1..100}^2 x the number of fit rows by the same CV, scored on the two target actions (audit S1-S1). The unsigned context inputs never enter alone.
  Arm B  randomised-split trees (extra_trees), depth 4, 10 bags of 70% of the training days, early stopping on four held-out
         30-session blocks (5 sessions purged each side), at least 60 distinct days in every leaf.
Primary measure (fixed): for each SPY row the better of the predicted call-target and put-target; rows are banded causally (previous
60 scored sessions, first 20 unscored); outcome = the chosen target action's real result in volatility units.
An arm CONFIRMS the interaction iff (1) its strongest 5% beats Arm 0's strongest 5% (weekly sign-flip bootstrap, one-sided p <= 0.025),
(2) R1: its strongest 5% beats its weakest half (p <= 0.05) and is above zero in cents, (3) R2: its strongest 2% is above zero and not
more than 10 units below its 80-95 band. If neither arm confirms, the plan stops (plan N6, step 1).
Not built here (decides nothing; flagged for the audit): the depth-1 stump check of Arm 0 named in the SPEC."""
import json, os, sys, time
import numpy as np
import pandas as pd
import lightgbm as lgb

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
import n6_inputs_lib as L

T0 = time.time(); P = lambda *a: print(*a, flush=True)  # noqa: E731
OUT = os.path.join(HERE, "n6_out"); os.makedirs(OUT, exist_ok=True)
D = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); Zf = np.load(os.path.join(HERE, "ag_n6_inputs.npz"))
dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"].astype(int); vol = D["dec_vol"].astype(np.float64)
H.refuse(dt, "N6 step 1"); assert H.keep(dt).all()
assert (Zf["dec_dt"] == dt).all() and (Zf["dec_tm"] == tm).all() and (Zf["dec_sym"] == sym).all(), "the inputs file is not row for row with the dataset"
Y = D["Y_moves"].astype(np.float64); X1 = Zf["X1"].astype(np.float64); NAMES = [str(x) for x in Zf["stage1_names"]]; assert NAMES == L.STAGE1
ACT = ["call_scalp", "call_target", "call_midline", "call_runner", "put_scalp", "put_target", "put_midline", "put_runner"]; CT, PT = 1, 5
if os.environ.get("N6_SMOKE") == "1":            # mechanics test only: every outcome row is moved to a random other row, so no real result can show
    Y = Y[np.random.default_rng(1).permutation(len(Y))]; OUT = os.path.join(HERE, "n6_smoke_out"); os.makedirs(OUT, exist_ok=True)
    P("[step1] SMOKE MODE: outcomes scrambled row by row; nothing printed below is a result")
FIT = dt <= 20201222; CHK = (dt >= 20220110) & (dt <= 20241231) & (sym == 0)
assert int(dt[FIT].min()) >= 20181201 and not ((dt >= 20250101) & CHK).any()
u = vol / float(np.median(vol[FIT])); Zs = Y / u[:, None]; CAP = float(np.quantile(np.abs(Zs[FIT]), 0.998)); Zc = np.clip(Zs, -CAP, CAP)
qs6 = np.quantile(X1[FIT, 19], [1 / 3, 2 / 3]); s6 = np.searchsorted(qs6, X1[:, 19]).astype(np.float64) - 1.0          # larger-frame side in three states
sess = np.unique(dt[FIT]); S = len(sess); fit_rows = np.where(FIT)[0]; chk_rows = np.where(CHK)[0]
P("[step1] fit rows %d on %d sessions (%d..%d); check rows %d (SPY %d..%d); cap %.1f units" % (len(fit_rows), S, sess[0], sess[-1], len(chk_rows), dt[chk_rows].min(), dt[chk_rows].max(), CAP))

# ---------------------------------------------------------------- design matrix (statistics from the fit rows only)
C_ = {"C1": 0, "C2": 1, "C3": 2, "C4": 3, "C5": 4, "C6": 5, "C7": 6, "C8": 7}; M_ = {"M1": 8, "M2": 9, "M3": 10, "M4": 11, "M5": 12, "M6": 13}
PAIRS = [("I1", c, m) for c in ("C1", "C2", "C3") for m in ("M1", "M2", "M3", "M6")] + [("I2", c, m) for c in ("C1", "C2", "C4") for m in ("M4", "M5")] + \
        [("I3", c, m) for c in ("C5", "C6", "C7", "C8") for m in ("M2", "M4", "M5")]
assert len(PAIRS) == 30
use = np.concatenate([fit_rows, chk_rows]); nf = len(fit_rows); Xu = X1[use]; s6u = s6[use]


def zfit(a):
    """Standardise columns with the mean and spread of the fit rows; a column with no spread there becomes zero."""
    mu = a[:nf].mean(axis=0); sd = a[:nf].std(axis=0); ok = sd > 1e-9
    return np.where(ok, (a - mu) / np.where(ok, sd, 1.0), 0.0)


knots = {j: np.quantile(Xu[:nf, j], [0.2, 0.5, 0.8]) for j in range(14)}
B = {j: zfit(np.column_stack([Xu[:, j]] + [np.maximum(Xu[:, j] - k, 0.0) for k in knots[j]])) for j in range(14)}        # 4 columns an input
main = np.column_stack([B[j] for j in range(14)] + [zfit(np.column_stack([(s6u == -1.0).astype(float), (s6u == 1.0).astype(float)]))]); assert main.shape[1] == 58
zraw = zfit(Xu[:, :14]); mods = zfit(np.column_stack([Xu[:, 14], Xu[:, 15], Xu[:, 16], Xu[:, 17], Xu[:, 18], s6u]))             # S1..S5 and the banded S6
blocks = [main]; chan = ["main"] * 58
for ch, c, m in PAIRS:
    bc, bm = B[C_[c]], B[M_[m]]
    blocks.append(zfit(np.column_stack([bc[:, i] * bm[:, k] for i in range(4) for k in range(4)]))); chan += [ch] * 16
for ch, c, m in PAIRS:
    p = zfit(np.column_stack([zraw[:, C_[c]] * zraw[:, M_[m]], np.abs(zraw[:, C_[c]]) * zraw[:, M_[m]]]))
    blocks.append(zfit(np.column_stack([p[:, a] * mods[:, k] for a in range(2) for k in range(6)]))); chan += [("I4" if k < 2 else "I5") for a in range(2) for k in range(6)]
PHI = np.column_stack(blocks); chan = np.array(chan); assert PHI.shape[1] == 898 and len(chan) == 898 and np.isfinite(PHI).all()
is_main = chan == "main"; PF = PHI[:nf]; PC = PHI[nf:]; YF = Zc[fit_rows]; dF = dt[fit_rows]
P("[step1] design matrix %s built [%.0fs]" % (PHI.shape, time.time() - T0))


def ridge(Pm, Ym, lam):
    mu = Pm.mean(axis=0); yb = Ym.mean(axis=0); G = Pm.T @ Pm - len(Pm) * np.outer(mu, mu); R = Pm.T @ Ym - len(Pm) * np.outer(mu, yb)
    beta = np.linalg.solve(G + np.diag(lam), R); return beta, yb - mu @ beta


edges = np.linspace(0, S, 5).astype(int); folds = []
for k in range(4):
    held = sess[edges[k]:edges[k + 1]]; purge = sess[max(0, edges[k] - 5):min(S, edges[k + 1] + 5)]
    folds.append((~np.isin(dF, purge), np.isin(dF, held)))


def cv_choose(cols, grid):
    """grid: list of penalty vectors (one value a column). Returns the index with the lowest held-out squared error over the 8 actions."""
    err = np.zeros(len(grid))
    for tr, va in folds:
        Pt = PF[tr][:, cols]; Yt = YF[tr]; mu = Pt.mean(axis=0); yb = Yt.mean(axis=0); G = Pt.T @ Pt - len(Pt) * np.outer(mu, mu); R = Pt.T @ Yt - len(Pt) * np.outer(mu, yb)
        Pv = PF[va][:, cols] - mu; Yv = YF[va]
        for gi, lam in enumerate(grid):
            beta = np.linalg.solve(G + np.diag(lam), R); err[gi] += float(((Pv @ beta[:, (CT, PT)] + yb[[CT, PT]] - Yv[:, (CT, PT)]) ** 2).sum())
    return int(np.argmin(err)), err


cols0 = np.where(is_main)[0]; g0 = [np.full(58, nf * c) for c in (0.01, 0.1, 1.0, 10.0, 100.0)]; i0, e0 = cv_choose(cols0, g0)
b0, a0 = ridge(PF[:, cols0], YF, g0[i0]); pred0 = PC[:, cols0] @ b0 + a0
P("[step1] Arm 0: penalty %.0f (%.2gxN; CV error %s) [%.0fs]" % (g0[i0][0], g0[i0][0] / nf, np.round(e0 / e0.min(), 5).tolist(), time.time() - T0))
gA = []; labA = []
for cm in (0.1, 1.0, 10.0, 100.0):
    for ci in (0.1, 1.0, 10.0, 100.0): lm, li = nf * cm, nf * ci; gA.append(np.where(is_main, lm, li)); labA.append((lm, li))
iA, eA = cv_choose(np.arange(898), gA); bA, aA = ridge(PF, YF, gA[iA]); predA = PC @ bA + aA
var_tot = float(np.var(PC @ bA, axis=0).sum()); share = {c: round(100 * float(np.var(PC[:, chan == c] @ bA[chan == c], axis=0).sum()) / max(var_tot, 1e-12), 1) for c in ("main", "I1", "I2", "I3", "I4", "I5")}
P("[step1] Arm A: penalties main %g, interaction %g; spread of its check-block prediction by channel (%% of total, overlapping): %s [%.0fs]" % (labA[iA][0], labA[iA][1], share, time.time() - T0))

# ---------------------------------------------------------------- Arm B
XB = X1.copy(); XB[:, 19] = s6
stop_s = np.concatenate([sess[(q + 1) * S // 4 - 30:(q + 1) * S // 4] for q in range(4)])
purged = np.concatenate([sess[max(0, (q + 1) * S // 4 - 35):min(S, (q + 1) * S // 4 + 5)] for q in range(4)])
train_s = sess[~np.isin(sess, purged)]; m_stop = FIT & np.isin(dt, stop_s)
PRM = dict(objective="regression", learning_rate=0.03, num_leaves=15, max_depth=4, extra_trees=True, colsample_bytree=0.8, reg_lambda=10.0, n_estimators=2000, n_jobs=6, verbose=-1)
mcs = 2000
for attempt in range(4):
    models = {}; its = np.zeros((10, 8), int); min_days = 10 ** 9
    for b in range(10):
        days_b = np.random.default_rng(1000 + b).choice(train_s, int(0.7 * len(train_s)), replace=False); m_b = FIT & np.isin(dt, days_b)
        codes = pd.factorize(dt[m_b])[0].astype(np.int64); nd = int(codes.max()) + 1
        for a in range(8):
            mdl = lgb.LGBMRegressor(random_state=1000 + b, min_child_samples=mcs, **PRM)
            mdl.fit(XB[m_b], Zc[m_b, a], eval_set=[(XB[m_stop], Zc[m_stop, a])], eval_metric="l2", callbacks=[lgb.early_stopping(50, verbose=False)])
            models[(b, a)] = mdl.booster_; its[b, a] = int(mdl.best_iteration_ or mdl.n_estimators)
            lv = mdl.booster_.predict(XB[m_b], pred_leaf=True, num_iteration=int(its[b, a])).reshape(len(codes), -1)
            for t in range(lv.shape[1]):
                uq = np.unique(lv[:, t].astype(np.int64) * nd + codes); cnt = np.bincount(uq // nd); min_days = min(min_days, int(cnt[cnt > 0].min()))
    P("[step1] Arm B attempt %d: rows a leaf %d, trees (median by action) %s, fewest days in any leaf %d [%.0fs]" % (attempt + 1, mcs, np.median(its, axis=0).astype(int).tolist(), min_days, time.time() - T0))
    if min_days >= 60: break
    mcs = int(mcs * 1.5)
else:
    raise SystemExit("STOP: an Arm B leaf still covers fewer than 60 days after three raises")
predB = np.zeros((len(chk_rows), 8)); gain = np.zeros(20)
for (b, a), bst in models.items():
    predB[:, a] += bst.predict(XB[chk_rows], num_iteration=int(its[b, a])) / 10.0
    g = bst.feature_importance(importance_type="gain", iteration=int(its[b, a])); gain += g / max(g.sum(), 1e-12) / 80.0
grp = {"candle (C1-C8)": round(100 * float(gain[:8].sum()), 1), "momentum (M1-M6)": round(100 * float(gain[8:14].sum()), 1), "context (S1-S6)": round(100 * float(gain[14:].sum()), 1)}
P("[step1] Arm B gain share: %s" % grp)

# ---------------------------------------------------------------- scoring on the check block
d = dt[chk_rows]; days = np.unique(d); byday = {x: np.where(d == x)[0] for x in days}; uc = u[chk_rows]
wk = pd.to_datetime(pd.Series(d).astype(str)).dt.strftime("%G%V").to_numpy(); weeks = np.unique(wk); wi = np.searchsorted(weeks, wk)
RNG = np.random.default_rng(20261203); FLIPS = RNG.choice([-1.0, 1.0], size=(10000, len(weeks)))


def cr1(v, g):
    v = np.asarray(v, float)
    if len(v) < 2: return float("nan")
    s = pd.Series(v - v.mean()).groupby(np.asarray(g)).sum().to_numpy(); G = len(s)
    return float(np.sqrt((s ** 2).sum()) / len(v) * np.sqrt(G / max(G - 1, 1)))


def bands(sc):
    band = np.full(len(sc), -1); top2 = np.zeros(len(sc), bool)
    for i, x in enumerate(days):
        if i < 20: continue
        q = np.quantile(np.concatenate([sc[byday[y]] for y in days[max(0, i - 60):i]]), [0.5, 0.8, 0.95, 0.98]); j = byday[x]
        band[j] = np.searchsorted(q[:3], sc[j], side="right"); top2[j] = sc[j] >= q[3]
    return band, top2


def week_terms(mask, val):
    """Per-week sums of (value - group mean) / group size: their total is zero and their sign flips give the null of the mean."""
    m = val[mask].mean(); return np.bincount(wi[mask], weights=(val[mask] - m) / mask.sum(), minlength=len(weeks)), float(m)


def boot_p(dw, t_obs): return float(((FLIPS @ dw) >= t_obs).mean())


def score(pred, both_targets=True):
    if both_targets:
        sc = np.maximum(pred[:, CT], pred[:, PT]); ac = np.where(pred[:, CT] >= pred[:, PT], CT, PT)
    else:
        sc = pred.max(axis=1); ac = pred.argmax(axis=1)
    yc = Y[chk_rows, ac]; yv = yc / uc; band, top2 = bands(sc); tab = {}
    for nm, m in (("B1 weakest half", band == 0), ("B2 50-80", band == 1), ("B3 80-95", band == 2), ("B4 strongest 5%", band == 3), ("strongest 2%", top2)):
        tab[nm] = None if not m.any() else {"rows": int(m.sum()), "days": int(len(np.unique(d[m]))), "predicted_units": round(float(sc[m].mean()), 2), "real_units": round(float(yv[m].mean()), 2), "se_units": round(cr1(yv[m], d[m]), 2),
                                            "se_units_by_week": round(cr1(yv[m], wk[m]), 2), "real_c": round(float(yc[m].mean()), 2), "se_c": round(cr1(yc[m], d[m]), 2), "puts_pct": round(100 * float((ac[m] >= 4).mean()))}
    return {"table": tab, "yv": yv, "yc": yc, "band": band, "top2": top2}


res = {}; out = {"fit": {"rows": int(nf), "sessions": int(S), "cap_units": CAP, "arm0_penalty": float(g0[i0][0]), "armA_penalties": list(labA[iA]), "armA_channel_share_pct": share,
                         "armB_rows_a_leaf": int(mcs), "armB_trees_median_by_action": dict(zip(ACT, np.median(its, axis=0).astype(int).tolist())), "armB_gain_share_pct": grp}, "arms": {}}
for nm, pr in (("Arm 0 additive", pred0), ("Arm A surfaces", predA), ("Arm B random trees", predB)):
    res[nm] = score(pr); alt = score(pr, both_targets=False)
    P("\n[step1] %s | better of the two target actions (primary)" % nm)
    for k, r in res[nm]["table"].items():
        P("   %-18s %s" % (k, "rows 0" if r is None else "rows %6d days %4d | predicted %6.2f | real %6.2f (se %5.2f, by week %5.2f) units | %7.2f (se %5.2f) cents | puts %3d%%" % (r["rows"], r["days"], r["predicted_units"], r["real_units"], r["se_units"], r["se_units_by_week"], r["real_c"], r["se_c"], r["puts_pct"])))
    P("   best of eight (reported, decides nothing): %s" % {k: (None if r is None else [r["rows"], r["real_units"], r["se_units"]]) for k, r in alt["table"].items()})
    out["arms"][nm] = {"primary": res[nm]["table"], "best_of_eight": alt["table"]}

base = res["Arm 0 additive"]; verdict = {}
for nm in ("Arm A surfaces", "Arm B random trees"):
    r = res[nm]; t = r["table"]; b4, b1, b0 = r["band"] == 3, r["band"] == 0, base["band"] == 3
    if not (b4.any() and b1.any() and b0.any() and r["top2"].any() and (r["band"] == 2).any()): verdict[nm] = {"confirmed": False, "reason": "a band is empty"}; continue
    a4, m4 = week_terms(b4, r["yv"]); a1, m1 = week_terms(b1, r["yv"]); a0, m0 = week_terms(b0, base["yv"])
    p_vs0 = boot_p(a4 - a0, m4 - m0); p_r1 = boot_p(a4 - a1, m4 - m1)
    c1 = bool(m4 - m0 > 0 and p_vs0 <= 0.025); r1 = bool(m4 - m1 > 0 and p_r1 <= 0.05 and t["B4 strongest 5%"]["real_c"] > 0)
    r2 = bool(t["strongest 2%"]["real_units"] > 0 and t["strongest 2%"]["real_c"] > 0 and t["strongest 2%"]["real_units"] >= t["B3 80-95"]["real_units"] - 10.0)
    verdict[nm] = {"strongest5_minus_arm0_units": round(m4 - m0, 2), "p_vs_arm0": p_vs0, "beats_arm0": c1, "strongest5_minus_weakest_half_units": round(m4 - m1, 2), "p_R1": p_r1, "R1": r1, "R2": r2,
                   "strongest2_cents": t["strongest 2%"]["real_c"], "confirmed": bool(c1 and r1 and r2)}
    P("\n[step1] %s: %s" % (nm, verdict[nm]))
ok = [nm for nm in verdict if verdict[nm]["confirmed"]]
if len(ok) == 2:
    mA = res["Arm A surfaces"]["table"]["B4 strongest 5%"]["real_units"]; mB = res["Arm B random trees"]["table"]["B4 strongest 5%"]["real_units"]
    chosen = "Arm A surfaces" if mA >= mB - 1.0 else "Arm B random trees"
else:
    chosen = ok[0] if ok else None
out["verdict"] = verdict; out["chosen_arm"] = chosen; out["decision"] = "INTERACTION CONFIRMED: continue to stage 2 with %s" % chosen if chosen else "NO INTERACTION CONFIRMED: the plan stops here (no stage 2, no gate, no confirmation read)"
P("\n[step1] DECISION: %s" % out["decision"])
json.dump(out, open(os.path.join(OUT, "n6_step1_results_v1.json"), "w"), indent=1)
P("STEP1_END [%.0fs]" % (time.time() - T0))
