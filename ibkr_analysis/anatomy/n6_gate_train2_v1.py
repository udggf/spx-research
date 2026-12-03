#!/usr/bin/env python3
"""Plan N6, part 2 (`n6_gate_train2_v1.py`): stage 2 (confirm or cancel), the null runs and the walk-forward gate.
SPEC_2026-12-03_non-hardcoded-interaction-map_v1.md section 4B steps 2 and 3; plan N6 sections 5 to 7.
NOT TO BE RUN before (a) step 1 has confirmed an arm and (b) this file has been audited.   usage: n6_gate_train2_v1.py null | gate | final
  final : the freeze (plan section 18). Fits the same pipeline on all allowed rows to 19 Nov 2025 less the last five sessions, saves
          every fitted number and model under n6_out/frozen_v1/ with sha256 hashes, and scores nothing.

Stage 1 is the arm that step 1 chose (read from n6_out/n6_step1_results_v1.json): "A" = the 898-column ridge, "B" = the bagged
randomised trees. Inside each fold it is fitted five times: once on all training rows (the predictions used to trade) and once with
each of four contiguous day blocks held out (5 sessions purged), which gives every training row a stage-1 prediction from a model
that did not see its day. Stage 2 is fitted only where that held-out prediction is above 0.5 units, on the relative remainder
clip((outcome - p1) / p1, -2, 2) with weight p1 squared, from 14 inputs (five day-level inputs in three bands, nine other-market
factors). Final prediction: stage 1 untouched when it is zero or negative; otherwise stage 1 x clip(1 + stage 2, 0, 2).
Entry (rank only; owner 3 Dec 2026, plan section 15): one SPY position at a time; score above zero and at or above the 98th percentile
of the previous 60 scored sessions (volatility units); first 20 sessions of a test stretch scored but not traded. No predicted-cents
hurdle: the 9-cent cost is charged in the result and in every money condition of the gate.
ENTRY_ACTIONS = call target and put target only (Antigravity, audit of 3 Dec, section F): the pair that step 1 validated; step 0 found
that the best-of-eight choice is where the old ranking broke. Tree models are fitted for these two actions only. The 60-day top-2%
bar is taken on the score in volatility units. Stage 2 is used for both entry actions in a fold or for neither (independent audit, S2).
Choices made where the SPEC left room, flagged for the audit: the weekly bootstrap and the day permutation test the AFTER-COST mean
(result minus 9 cents) against zero; the training rows of a fold are all allowed rows before the test year less the last 5 sessions."""
import hashlib, json, os, pickle, sys, time
import numpy as np
import pandas as pd
import lightgbm as lgb

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
import n6_inputs_lib as L

STAGE = sys.argv[1]; T0 = time.time(); P = lambda *a: print(*a, flush=True)  # noqa: E731
OUT = os.path.join(HERE, "n6_out"); COST = 9.0
ACT = ["call_scalp", "call_target", "call_midline", "call_runner", "put_scalp", "put_target", "put_midline", "put_runner"]
CENTS_HURDLE = False                              # False = rank-only entry (the damped model predicts about 1 unit; a 6-to-9-cent hurdle would block every trade). confirmed by the owner on 3 Dec 2026 (plan section 15)
ENTRY_ACTIONS = [1, 5]                            # call target, put target: fixed by the audit of 3 Dec (section F), the pair step 1 validated; no search
D = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); Zf = np.load(os.path.join(HERE, "ag_n6_inputs.npz"))
dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"].astype(int); vol = D["dec_vol"].astype(np.float64)
H.refuse(dt, "N6 gate"); assert H.keep(dt).all() and (Zf["dec_dt"] == dt).all() and (Zf["dec_tm"] == tm).all() and (Zf["dec_sym"] == sym).all()
Y = D["Y_moves"].astype(np.float64); EXM = D["Y_exm"].astype(np.int64); X1 = Zf["X1"].astype(np.float64); D5 = Zf["D5"].astype(np.float64); XM = Zf["XM"].astype(np.float64)
SESS = np.unique(dt); ROWOK = np.ones(len(dt), bool); SPY = 0
SMOKE = os.environ.get("N6_SMOKE") == "1"          # mechanics test only: outcomes scrambled row by row, arm given by hand, separate output folder
if SMOKE:
    Y = Y[np.random.default_rng(1).permutation(len(Y))]; OUT = os.path.join(HERE, "n6_smoke_out"); os.makedirs(OUT, exist_ok=True); ARM = os.environ["N6_ARM"]
    P("[N6 gate] SMOKE MODE (arm %s): outcomes scrambled; nothing printed below is a result" % ARM)
else:
    ARM = {"Arm A surfaces": "A", "Arm B random trees": "B"}[json.load(open(os.path.join(OUT, "n6_step1_results_v1.json")))["chosen_arm"]]
FOLDS = [dict(name="2022", tr_end=20201222, te=(20220110, 20221231)), dict(name="2023", tr_end=20221231, te=(20230101, 20231231)),
         dict(name="2024", tr_end=20231231, te=(20240101, 20241231)), dict(name="2025", tr_end=20241231, te=(20250101, 20251119))]
C_ = {"C1": 0, "C2": 1, "C3": 2, "C4": 3, "C5": 4, "C6": 5, "C7": 6, "C8": 7}; M_ = {"M1": 8, "M2": 9, "M3": 10, "M4": 11, "M5": 12, "M6": 13}
PAIRS = [("I1", c, m) for c in ("C1", "C2", "C3") for m in ("M1", "M2", "M3", "M6")] + [("I2", c, m) for c in ("C1", "C2", "C4") for m in ("M4", "M5")] + \
        [("I3", c, m) for c in ("C5", "C6", "C7", "C8") for m in ("M2", "M4", "M5")]
XI = {s: i for i, s in enumerate(L.XS)}; EQ10 = ["SPY", "QQQ", "IWM", "DIA", "SMH", "XLF", "XLE", "NVDA", "AAPL", "MSFT"]; LEAD3 = ["QQQ", "SMH", "IWM"]


def day_blocks(sess, k=4, purge=5):
    e = np.linspace(0, len(sess), k + 1).astype(int)
    return [(sess[e[i]:e[i + 1]], sess[max(0, e[i] - purge):min(len(sess), e[i + 1] + purge)]) for i in range(k)]


def stop_blocks(sess):
    S = len(sess); st = np.concatenate([sess[(q + 1) * S // 4 - 30:(q + 1) * S // 4] for q in range(4)])
    pu = np.concatenate([sess[max(0, (q + 1) * S // 4 - 35):min(S, (q + 1) * S // 4 + 5)] for q in range(4)])
    return st, sess[~np.isin(sess, pu)]


def leaf_days(bst, Xm, codes, nd, it):
    lv = bst.predict(Xm, pred_leaf=True, num_iteration=it).reshape(len(codes), -1); m = 10 ** 9
    for t in range(lv.shape[1]):
        uq = np.unique(lv[:, t].astype(np.int64) * nd + codes); cnt = np.bincount(uq // nd); m = min(m, int(cnt[cnt > 0].min()))
    return m


def bagged_trees(Xall, target, weight, m_fit, prm, mcs0, tag, n_bags=10, row_ok=None, allow_drop=False):
    """Day-bagged trees with four held-out stop blocks and a 60-day leaf floor, fitted action by action. target: (n, 8); row_ok: (n, 8)
    rows a model may use. allow_drop (stage 2 only): an action that cannot meet the row minimums or the leaf floor after three raises
    gets no model (its multiplier stays 1) instead of stopping the run."""
    sess = np.unique(dt[m_fit]); st, tr_s = stop_blocks(sess); m_stop = m_fit & np.isin(dt, st)
    bags = [m_fit & np.isin(dt, np.random.default_rng(1000 + b).choice(tr_s, int(0.7 * len(tr_s)), replace=False)) for b in range(n_bags)]
    models = {}; its = np.zeros((n_bags, 8), int); facts = {}
    for a in ENTRY_ACTIONS:
        ms = m_stop if row_ok is None else (m_stop & row_ok[:, a]); mts = [m_b if row_ok is None else (m_b & row_ok[:, a]) for m_b in bags]
        mcs = mcs0; done = False; why = None; min_days = None; cand = {}
        for attempt in range(4):
            if ms.sum() < 200 or len(np.unique(dt[ms])) < 20 or any(mt.sum() < 4 * mcs or len(np.unique(dt[mt])) < 120 for mt in mts):
                why = ((why + "; then ") if why else "") + "too few rows or days (stop rows %d on %d days; smallest bag %d rows)" % (int(ms.sum()), len(np.unique(dt[ms])), min(int(mt.sum()) for mt in mts)); break
            cand = {}; min_days = 10 ** 9
            for b, mt in enumerate(mts):
                mdl = lgb.LGBMRegressor(random_state=1000 + b, min_child_samples=mcs, **prm)
                mdl.fit(Xall[mt], target[mt, a], sample_weight=None if weight is None else weight[mt, a], eval_set=[(Xall[ms], target[ms, a])],
                        eval_sample_weight=None if weight is None else [weight[ms, a]], eval_metric="l2", callbacks=[lgb.early_stopping(50, verbose=False)])
                it = int(mdl.best_iteration_ or mdl.n_estimators); cand[b] = (mdl.booster_, it)
                codes = pd.factorize(dt[mt])[0].astype(np.int64); min_days = min(min_days, leaf_days(mdl.booster_, Xall[mt], codes, int(codes.max()) + 1, it))
            if min_days >= 60: done = True; break
            why = "a leaf covers %d days after %d raises" % (min_days, attempt); mcs = int(mcs * 1.5)
        if done:
            for b, (bst, it) in cand.items(): models[(b, a)] = (bst, it); its[b, a] = it
        facts[ACT[a]] = {"model": bool(done), "rows_a_leaf": int(mcs) if done else None, "fewest_days_in_a_leaf": int(min_days) if done else None, "trees_median": int(np.median(its[:, a])) if done else None, "reason_if_none": None if done else why}
        P("  [%s] %s: %s [%.0fs]" % (tag, ACT[a], facts[ACT[a]], time.time() - T0))
        if not done and not allow_drop: raise SystemExit("STOP: %s, %s: %s" % (tag, ACT[a], why))

    if allow_drop and 0 < len({a for (_, a) in models}) < len(ENTRY_ACTIONS):          # stage 2 for both entry actions or for neither
        for a in ENTRY_ACTIONS:
            if facts[ACT[a]]["model"]: facts[ACT[a]].update(model=False, reason_if_none="dropped: the other entry action has no stage 2 in this fold")
        models.clear(); P("  [%s] stage 2 dropped for both entry actions in this fold" % tag)

    def predict(rows):
        out = np.zeros((len(rows), 8)); cnt = np.zeros(8)
        for (b, a), (bst, it) in models.items(): out[:, a] += bst.predict(Xall[rows], num_iteration=it); cnt[a] += 1
        return out / np.maximum(cnt, 1.0)
    predict.models = models
    return predict, {"by_action": facts}


def stage1_fit(m_fit, Zc, tag):
    """Returns predict(rows) -> (n, 8) volatility units, with every statistic taken from the rows of m_fit only."""
    q6 = np.quantile(X1[m_fit, 19], [1 / 3, 2 / 3]); s6 = np.searchsorted(q6, X1[:, 19]).astype(np.float64) - 1.0
    if ARM == "B":
        assert SMOKE, "step 1 chose the surfaces arm; the tree arm would first need the shared early stopping of audit section F"
        XB = X1.copy(); XB[:, 19] = s6
        prm = dict(objective="regression", learning_rate=0.03, num_leaves=15, max_depth=4, extra_trees=True, colsample_bytree=0.8, reg_lambda=10.0, n_estimators=2000, n_jobs=6, verbose=-1)
        return bagged_trees(XB, Zc, None, m_fit, prm, 2000, tag + " stage 1")
    fr = np.where(m_fit)[0]; Xf = X1[fr]; kn = {j: np.quantile(Xf[:, j], [0.2, 0.5, 0.8]) for j in range(14)}; st = {}

    def z(a, key, fit):
        if fit: mu = a.mean(axis=0); sd = a.std(axis=0); st[key] = (mu, sd)
        mu, sd = st[key]; ok = sd > 1e-9
        return np.where(ok, (a - mu) / np.where(ok, sd, 1.0), 0.0)

    def design(rows, fit=False):
        Xr = X1[rows]; s = s6[rows]
        Bz = {j: z(np.column_stack([Xr[:, j]] + [np.maximum(Xr[:, j] - k, 0.0) for k in kn[j]]), ("b", j), fit) for j in range(14)}
        blocks = [np.column_stack([Bz[j] for j in range(14)] + [z(np.column_stack([(s == -1.0).astype(float), (s == 1.0).astype(float)]), "s6", fit)])]
        zr = z(Xr[:, :14], "raw", fit); md = z(np.column_stack([Xr[:, 14], Xr[:, 15], Xr[:, 16], Xr[:, 17], Xr[:, 18], s]), "mods", fit)
        for i, (ch, c, m) in enumerate(PAIRS):
            blocks.append(z(np.column_stack([Bz[C_[c]][:, a] * Bz[M_[m]][:, k] for a in range(4) for k in range(4)]), ("t", i), fit))
        for i, (ch, c, m) in enumerate(PAIRS):
            pp = z(np.column_stack([zr[:, C_[c]] * zr[:, M_[m]], np.abs(zr[:, C_[c]]) * zr[:, M_[m]]]), ("p", i), fit)
            blocks.append(z(np.column_stack([pp[:, a] * md[:, k] for a in range(2) for k in range(6)]), ("m", i), fit))
        return np.column_stack(blocks)

    PF = design(fr, fit=True); YF = Zc[fr]; dF = dt[fr]; is_main = np.arange(898) < 58; assert PF.shape[1] == 898
    grid = [np.where(is_main, len(PF) * cm, len(PF) * ci) for cm in (0.1, 1.0, 10.0, 100.0) for ci in (0.1, 1.0, 10.0, 100.0)]; err = np.zeros(16)
    for held, purge in day_blocks(np.unique(dF)):
        tr = ~np.isin(dF, purge); va = np.isin(dF, held); Pt = PF[tr]; Yt = YF[tr]; mu = Pt.mean(axis=0); yb = Yt.mean(axis=0)
        G = Pt.T @ Pt - len(Pt) * np.outer(mu, mu); R = Pt.T @ Yt - len(Pt) * np.outer(mu, yb); Pv = PF[va] - mu
        for gi, lam in enumerate(grid): err[gi] += float(((Pv @ np.linalg.solve(G + np.diag(lam), R)[:, ENTRY_ACTIONS] + yb[ENTRY_ACTIONS] - YF[va][:, ENTRY_ACTIONS]) ** 2).sum())
    lam = grid[int(np.argmin(err))]; mu = PF.mean(axis=0); yb = YF.mean(axis=0)
    beta = np.linalg.solve(PF.T @ PF - len(PF) * np.outer(mu, mu) + np.diag(lam), PF.T @ YF - len(PF) * np.outer(mu, yb)); icpt = yb - mu @ beta
    P("  [%s stage 1] ridge penalties main %gxN, interaction %gxN [%.0fs]" % (tag, lam[0] / len(PF), lam[-1] / len(PF), time.time() - T0))

    def predict(rows):
        out = np.zeros((len(rows), 8))
        for i in range(0, len(rows), 50000): out[i:i + 50000] = design(rows[i:i + 50000]) @ beta + icpt
        return out
    predict.params = {"arm": "A", "q6": q6, "knots": kn, "standardise": st, "beta": beta, "intercept": icpt, "penalties": [float(lam[0]), float(lam[-1])]}
    return predict, {"ridge_penalties": [float(lam[0]), float(lam[-1])]}


def stage2_inputs(m_fit):
    """The 14 confirm-or-cancel inputs; bands and scales from the rows of m_fit only."""
    cols = []; prm = {"d5_cuts": [], "sd": {}, "open_cuts": []}
    for j in range(5):
        q = np.quantile(D5[m_fit, j], [1 / 3, 2 / 3]); prm["d5_cuts"].append(q.tolist()); cols.append(np.searchsorted(q, D5[:, j]).astype(np.float64) - 1.0)
    def col(s, h): return XM[:, 3 * XI[s] + h]
    def sdz(s, h): prm["sd"][(s, h)] = max(float(col(s, h)[m_fit].std()), 1e-9); return col(s, h) / prm["sd"][(s, h)]
    for h in (0, 1):
        f = [np.median(np.column_stack([col(s, h) for s in EQ10]), axis=1), np.median(np.column_stack([col(s, h) for s in LEAD3]), axis=1) - col("SPY", h),
             (sdz("HYG", h) - sdz("TLT", h)) - 0.5 * sdz("VXX", h)]
        cols += [np.where(tm >= 600, x, 0.0) for x in f] if h == 1 else f
    for x in (np.median(np.column_stack([col(s, 2) for s in EQ10]), axis=1), sdz("HYG", 2) - sdz("TLT", 2), col("VXX", 2)):
        q = np.quantile(x[m_fit], [1 / 3, 2 / 3]); prm["open_cuts"].append(q.tolist()); cols.append(np.searchsorted(q, x).astype(np.float64) - 1.0)
    X2 = np.column_stack(cols); assert X2.shape[1] == 14 and np.isfinite(X2).all(); stage2_inputs.params = prm; return X2


def fit_fold(f, Yuse, tag):
    s_tr = SESS[SESS <= f["tr_end"]][:-5]; m_tr = np.isin(dt, s_tr) & ROWOK
    med = float(np.median(vol[m_tr])); u = vol / med; Zs = Yuse / u[:, None]; cap = float(np.quantile(np.abs(Zs[m_tr]), 0.998)); Zc = np.clip(Zs, -cap, cap)
    p1 = np.full((len(dt), 8), np.nan)                                       # held-out stage-1 predictions on the training rows
    for i, (held, purge) in enumerate(day_blocks(np.unique(dt[m_tr]))):
        pr, _ = stage1_fit(m_tr & ~np.isin(dt, purge), Zc, "%s oof %d" % (tag, i + 1)); r = np.where(m_tr & np.isin(dt, held))[0]; p1[r] = pr(r)
    assert np.isfinite(p1[m_tr]).all()
    pred1, info1 = stage1_fit(m_tr, Zc, tag + " full")
    pos = np.nan_to_num(p1, nan=0.0) > 0.5; den = np.where(pos, p1, 1.0)
    y2 = np.clip((Zc - np.where(pos, p1, 0.0)) / den, -2.0, 2.0); w2 = np.where(pos, p1 ** 2, 0.0); X2 = stage2_inputs(m_tr)
    prm2 = dict(objective="regression", learning_rate=0.03, num_leaves=7, max_depth=3, extra_trees=True, colsample_bytree=0.8, reg_lambda=10.0, n_estimators=2000, n_jobs=6, verbose=-1)
    pred2, info2 = bagged_trees(X2, y2, w2, m_tr, prm2, 4000, tag + " stage 2", row_ok=pos & m_tr[:, None], allow_drop=True)

    def final(rows):
        a1 = pred1(rows); g = pred2(rows); return np.where(a1 > 0, a1 * np.clip(1.0 + g, 0.0, 2.0), a1), a1
    final.pred1 = pred1; final.pred2 = pred2; final.s2params = stage2_inputs.params; final.med = med; final.cap = cap; final.m_tr = m_tr
    return final, u, {"train_rows": int(m_tr.sum()), "median_dec_vol_train": med, "cap_units": cap, "stage1": info1, "stage2": info2,
                      "stage2_rows_by_action": dict(zip(ACT, (pos & m_tr[:, None]).sum(axis=0).astype(int).tolist()))}


def simulate(rows, cents, uu, Yres, EXres, use_bar=True):
    o = np.lexsort((tm[rows], dt[rows])); rows = rows[o]; cents = cents[o][:, ENTRY_ACTIONS]; uu = uu[o]
    score = cents.max(axis=1); act = np.array(ENTRY_ACTIONS)[cents.argmax(axis=1)]; su = score / uu; d = dt[rows]; days = np.unique(d); byday = {x: np.where(d == x)[0] for x in days}; tr = []
    for i, x in enumerate(days):
        if i < 20: continue
        thr = float(np.quantile(np.concatenate([su[byday[y]] for y in days[max(0, i - 60):i]]), 0.98)); busy = -1        # the rank bar in volatility units
        for j in byday[x]:
            if su[j] >= thr and su[j] > 0.0 and (not use_bar or not CENTS_HURDLE or score[j] > max(6.0, COST * uu[j])) and tm[rows[j]] >= busy:
                r = rows[j]; a = int(act[j]); busy = int(EXres[r, a]); tr.append((int(x), int(tm[r]), a, float(score[j]), float(Yres[r, a]), float(uu[j])))
    return pd.DataFrame(tr, columns=["date", "tm", "action", "score_c", "result_c", "u"]).astype({"date": "int64", "tm": "int64", "action": "int64", "score_c": "float64", "result_c": "float64", "u": "float64"}), int(len(days)) - 20


def cr1_t(v, g):
    v = np.asarray(v, float)
    if len(v) < 2: return None, None
    s = pd.Series(v - v.mean()).groupby(np.asarray(g)).sum().to_numpy(); G = len(s)
    if G < 2: return None, None
    se = float(np.sqrt((s ** 2).sum()) / len(v) * np.sqrt(G / (G - 1))); return (round(float(v.mean() / se), 2) if se > 0 else None), round(se, 2)


def week_of(d): return pd.to_datetime(pd.Series(np.asarray(d)).astype(str)).dt.strftime("%G%V").to_numpy()


def stats(T):
    if not len(T): return {"trades": 0}
    v = T["result_c"].to_numpy(); t, se = cr1_t(v, T["date"].to_numpy())
    return {"trades": int(len(v)), "days_with_a_trade": int(T["date"].nunique()), "mean_c": round(float(v.mean()), 2), "after_cost_c": round(float(v.mean() - COST), 2), "se_c": se, "t_before_cost": t,
            "winners_pct": round(100 * float((v > 0).mean()), 1), "action_share_pct": {ACT[a]: round(100 * float((T["action"] == a).mean()), 1) for a in sorted(T["action"].unique())}, "median_u_traded": round(float(T["u"].median()), 2)}


def shuffled_outcomes(seed):
    """Day blocks of the scaled outcomes permuted within each symbol, calls and puts swapped by day at random (the null of N1)."""
    rng = np.random.default_rng(seed); ua = vol / float(np.median(vol)); Z = Y / ua[:, None]; Zn = np.zeros_like(Z); En = np.zeros_like(EXM); SW = [4, 5, 6, 7, 0, 1, 2, 3]; PER = int(len(np.unique(tm)))
    ok = np.ones(len(dt), bool)
    for s in np.unique(sym):
        ids = np.where(sym == s)[0]; cnt = pd.Series(1, index=dt[ids]).groupby(level=0).sum(); full = np.isin(dt[ids], cnt.index[cnt == PER].to_numpy()); ok[ids[~full]] = False
        idx = ids[full]; idx = idx[np.lexsort((tm[idx], dt[idx]))]; nd = len(idx) // PER; assert len(idx) == nd * PER
        perm = rng.permutation(nd); z = Z[idx].reshape(nd, PER, 8)[perm]; e = EXM[idx].reshape(nd, PER, 8)[perm]; fl = rng.random(nd) < 0.5; z[fl] = z[fl][:, :, SW]; e[fl] = e[fl][:, :, SW]
        Zn[idx] = z.reshape(-1, 8); En[idx] = e.reshape(-1, 8)
    return Zn * ua[:, None], En, ok


if STAGE == "null":
    res = []
    for seed in (1001, 1002, 1003, 1004, 1005):
        Yn, En, ok = shuffled_outcomes(seed); ROWOK[:] = ok; f = FOLDS[2]
        final, u, info = fit_fold(f, Yn, "null %d" % seed); rows = np.where((dt >= f["te"][0]) & (dt <= f["te"][1]) & (sym == SPY) & ROWOK)[0]
        fin, _ = final(rows); cents = fin * u[rows][:, None]
        Ta, _ = simulate(rows, cents, u[rows], Yn, En, use_bar=True); Tb, _ = simulate(rows, cents, u[rows], Yn, En, use_bar=False)
        res.append({"seed": seed, "with_bar": stats(Ta), "without_bar": stats(Tb)}); P("[N6 null] seed %d: with bar %s | without bar %s" % (seed, res[-1]["with_bar"], res[-1]["without_bar"]))
    tb = [r["without_bar"].get("t_before_cost") for r in res]; nb = [r["without_bar"]["trades"] for r in res]
    ok_b = all(n >= 30 for n in nb) and all(t is not None for t in tb) and abs(float(np.mean(tb))) <= 1.0 and sum(abs(t) > 2.5 for t in tb) <= 1 and sum(abs(t) > 3.5 for t in tb) == 0
    wa = [r["with_bar"]["t_before_cost"] for r in res if r["with_bar"]["trades"] >= 30 and r["with_bar"].get("t_before_cost") is not None]
    ok_a = not (len(wa) >= 2 and float(np.mean(wa)) > 2.0)
    out = {"stage": "null", "arm": ARM, "cents_hurdle": CENTS_HURDLE, "entry_actions": [ACT[a] for a in ENTRY_ACTIONS], "shuffles": res, "without_bar_ok": bool(ok_b), "with_bar_ok": bool(ok_a), "pass": bool(ok_a and ok_b)}
    P("[N6 null] without the bar: trades %s, t %s -> %s; with the bar (shuffles of 30+ trades: t %s) -> %s" % (nb, tb, "PASS" if ok_b else "FAIL", wa, "PASS" if ok_a else "FAIL"))
    P("[N6 null] STAGE 0 %s [%.0fs]" % ("PASS" if out["pass"] else "FAIL: everything stops", time.time() - T0))
    json.dump(out, open(os.path.join(OUT, "n6_null_results_v1.json"), "w"), indent=1)

elif STAGE == "gate":
    assert json.load(open(os.path.join(OUT, "n6_null_results_v1.json")))["pass"], "the null runs have not passed"
    out = {"stage": "gate", "arm": ARM, "cents_hurdle": CENTS_HURDLE, "entry_actions": [ACT[a] for a in ENTRY_ACTIONS], "folds": {}}; allT = []; rk = []
    for f in FOLDS:
        final, u, info = fit_fold(f, Y, "fold " + f["name"]); rows = np.where((dt >= f["te"][0]) & (dt <= f["te"][1]) & (sym == SPY))[0]
        fin, a1 = final(rows); cents = fin * u[rows][:, None]; T, counted = simulate(rows, cents, u[rows], Y, EXM); T["fold"] = f["name"]; allT.append(T)
        T1, _ = simulate(rows, a1 * u[rows][:, None], u[rows], Y, EXM)
        o = np.lexsort((tm[rows], dt[rows])); rr = rows[o]; fu = fin[o][:, ENTRY_ACTIONS]; sc = fu.max(axis=1); ac = np.array(ENTRY_ACTIONS)[fu.argmax(axis=1)]; dd = dt[rr]; days = np.unique(dd); byday = {x: np.where(dd == x)[0] for x in days}
        band = np.full(len(rr), -1); top2 = np.zeros(len(rr), bool)
        for i, x in enumerate(days):
            if i < 20: continue
            q = np.quantile(np.concatenate([sc[byday[y]] for y in days[max(0, i - 60):i]]), [0.5, 0.8, 0.95, 0.98]); j = byday[x]; band[j] = np.searchsorted(q[:3], sc[j], side="right"); top2[j] = sc[j] >= q[3]
        rk.append(pd.DataFrame({"date": dd, "band": band, "top2": top2, "yv": Y[rr, ac] / u[rr], "yc": Y[rr, ac]}))
        changed = float((np.abs(fin - a1)[:, ENTRY_ACTIONS] > 1e-12).mean()) * 100
        mult = {ACT[a]: (round(float((fin[:, a][a1[:, a] > 0] / a1[:, a][a1[:, a] > 0]).mean()), 3) if (a1[:, a] > 0).any() else None) for a in ENTRY_ACTIONS}
        out["folds"][f["name"]] = {"info": info, "with_bar": stats(T), "stage1_alone": stats(T1), "counted_sessions": counted, "entry_predictions_changed_by_stage2_pct": round(changed, 1), "mean_stage2_multiplier_on_positive_signals": mult}
        P("[N6 gate] test %s: %s" % (f["name"], out["folds"][f["name"]]["with_bar"])); P("     stage 1 alone: %s | stage 2 changed %.1f%% of the entry-action predictions" % ({k: out["folds"][f["name"]]["stage1_alone"].get(k) for k in ("trades", "mean_c", "t_before_cost")}, changed))
    json.dump(out, open(os.path.join(OUT, "n6_gate_folds_v1.json"), "w"), indent=1, default=str)
    TT = pd.concat(allT, ignore_index=True); TT.to_csv(os.path.join(OUT, "n6_gate_trades_v1.csv"), index=False); pooled = stats(TT); out["pooled"] = pooled
    out["pooled_2022_2024"] = stats(TT[TT["fold"] != "2025"].reset_index(drop=True)); yr = [out["folds"][f["name"]]["with_bar"] for f in FOLDS]
    # statistics on the after-cost result
    rng = np.random.default_rng(20261203); net = TT["result_c"].to_numpy() - COST if len(TT) else np.zeros(0)
    if len(TT):
        wk = week_of(TT["date"]); wsum = pd.Series(net - net.mean()).groupby(wk).sum().to_numpy() / len(net)
        p_boot = float(((rng.choice([-1.0, 1.0], size=(10000, len(wsum))) @ wsum) >= net.mean()).mean())
        key = pd.Series(np.arange(len(dt)), index=pd.MultiIndex.from_arrays([sym, dt, tm])); hits = 0
        for _ in range(1000):
            tot = 0.0
            for f in FOLDS:
                tf = TT[TT["fold"] == f["name"]]
                if not len(tf): continue
                days = np.unique(dt[(dt >= f["te"][0]) & (dt <= f["te"][1]) & (sym == SPY)]); mp = dict(zip(days.tolist(), rng.permutation(days).tolist()))
                idx = key.reindex(pd.MultiIndex.from_arrays([np.zeros(len(tf), int), tf["date"].map(mp).to_numpy(), tf["tm"].to_numpy()])).to_numpy()
                okk = np.isfinite(idx); tot += float((Y[idx[okk].astype(np.int64), tf["action"].to_numpy()[okk]] - COST).sum())
            hits += tot / len(TT) >= net.mean()
        p_perm = hits / 1000.0; day = pd.Series(net).groupby(TT["date"].to_numpy()).sum().sort_values(ascending=False); wo2 = float(day.iloc[2:].sum()) if len(day) > 2 else float("nan")
    else:
        p_boot = p_perm = 1.0; wo2 = float("nan")
    RK = pd.concat(rk, ignore_index=True); wkr = week_of(RK["date"]); weeks = np.unique(wkr); wi = np.searchsorted(weeks, wkr)
    def wt(m): v = RK["yv"].to_numpy()[m]; return np.bincount(wi[m], weights=(v - v.mean()) / m.sum(), minlength=len(weeks)), float(v.mean())
    b4 = (RK["band"] == 3).to_numpy(); b1 = (RK["band"] == 0).to_numpy(); b3 = (RK["band"] == 2).to_numpy(); t2 = RK["top2"].to_numpy()
    if b4.any() and b1.any() and b3.any() and t2.any():
        a4, m4 = wt(b4); a1_, m1 = wt(b1); p_r1 = float(((rng.choice([-1.0, 1.0], size=(10000, len(weeks))) @ (a4 - a1_)) >= (m4 - m1)).mean())
        m2 = float(RK["yv"][t2].mean()); m3 = float(RK["yv"][b3].mean()); c4 = float(RK["yc"][b4].mean()); c2 = float(RK["yc"][t2].mean())
        R1 = bool(m4 - m1 > 0 and p_r1 <= 0.05 and c4 > 0); R2 = bool(m2 > 0 and c2 > 0 and m2 >= m3 - 10.0)
        out["ranking"] = {"strongest5_units": round(m4, 2), "weakest_half_units": round(m1, 2), "p_R1": p_r1, "strongest5_cents": round(c4, 2), "strongest2_units": round(m2, 2), "strongest2_cents": round(c2, 2), "band_80_95_units": round(m3, 2), "R1": R1, "R2": R2}
    else:
        R1 = R2 = False; out["ranking"] = {"R1": False, "R2": False, "reason": "a band is empty"}
    g_a = pooled["trades"] >= 120 and all(y["trades"] >= 15 for y in yr); g_b = pooled["trades"] > 0 and pooled["mean_c"] > COST and sum(1 for y in yr if y["trades"] > 0 and y["mean_c"] > 0) >= 3
    g_c = bool(wo2 > 0); g_d = bool(p_boot <= 0.025 and p_perm <= 0.025)
    out["tests"] = {"weekly_bootstrap_p_after_cost": p_boot, "day_permutation_p_after_cost": p_perm, "after_cost_total_without_2_best_days_c": None if wo2 != wo2 else round(wo2, 1)}
    out["gate"] = {"trades": bool(g_a), "mean_and_years": bool(g_b), "without_2_best_days": g_c, "bootstrap_and_permutation": g_d, "R1": R1, "R2": R2, "pass": bool(g_a and g_b and g_c and g_d and R1 and R2)}
    P("[N6 gate] pooled: %s" % pooled); P("[N6 gate] 2022-2024 alone: %s" % out["pooled_2022_2024"]); P("[N6 gate] tests: %s | ranking: %s" % (out["tests"], out["ranking"]))
    P("[N6 gate] GATE: %s -> %s [%.0fs]" % (out["gate"], "PASS: freeze, audit, then the single confirmation on the owner's word" if out["gate"]["pass"] else "NO PASS: the confirmation period is not read", time.time() - T0))
    json.dump(out, open(os.path.join(OUT, "n6_gate_results_v1.json"), "w"), indent=1)
elif STAGE == "final":
    assert not SMOKE and ARM == "A"
    FD = os.path.join(OUT, "frozen_v1"); os.makedirs(FD)                    # fails if a freeze already exists: a freeze is made once
    final, u, info = fit_fold(dict(name="final", tr_end=20251119, te=(0, 0)), Y, "final")
    assert int(dt[final.m_tr].max()) <= 20251119 and H.keep(dt[final.m_tr]).all()
    prm = {"stage1": final.pred1.params, "median_dec_vol_train": final.med, "cap_units": final.cap, "stage2_inputs": final.s2params, "entry_actions": ENTRY_ACTIONS, "cents_hurdle": CENTS_HURDLE,
           "pairs": PAIRS, "stage1_names": L.STAGE1, "xs": L.XS, "stage2_models": sorted([b, a, it] for (b, a), (bst, it) in final.pred2.models.items()), "train_last_date": int(dt[final.m_tr].max()), "train_rows": int(final.m_tr.sum())}
    pickle.dump(prm, open(os.path.join(FD, "params.pkl"), "wb"), protocol=4)
    for (b, a), (bst, it) in final.pred2.models.items(): bst.save_model(os.path.join(FD, "s2_b%d_a%d.txt" % (b, a)), num_iteration=it)
    left = SESS[SESS <= 20251119][-5:]; rr = np.where(np.isin(dt, left) & (sym == SPY))[0]; fin, a1 = final(rr)         # the five sessions left out of the fit: predictions only, for the reload test
    np.savez_compressed(os.path.join(FD, "reference_predictions.npz"), rows=rr, dec_dt=dt[rr], dec_tm=tm[rr], final_units=fin, stage1_units=a1, u=u[rr])
    man = {fn: hashlib.sha256(open(os.path.join(FD, fn), "rb").read()).hexdigest() for fn in sorted(os.listdir(FD))}
    man["_script"] = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest(); man["_all"] = hashlib.sha256(json.dumps(man, sort_keys=True).encode()).hexdigest()
    json.dump({"files": man, "info": info}, open(os.path.join(FD, "MANIFEST.json"), "w"), indent=1, default=str)
    P("[N6 final] frozen: %d files, stage-2 models %d, train rows %d to %d; stage 2 by action %s" % (len(man) - 2, len(final.pred2.models), prm["train_rows"], prm["train_last_date"], info["stage2"]["by_action"]))
    P("[N6 final] FREEZE sha256 %s [%.0fs]" % (man["_all"], time.time() - T0))
else:
    raise SystemExit("usage: n6_gate_train2_v1.py null | gate | final")
