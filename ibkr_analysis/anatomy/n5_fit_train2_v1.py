#!/usr/bin/env python3
"""Design N5 (`PREREG_2026-12-03_design-n5-pretrain-capped-cross-market_v1.md`): stage 1 = the N1 tree on the 68 chart inputs;
stage 2 = a tree on the 42 other-market columns (since-open columns cut to terciles) fitted to the stage-1 remainder;
final = stage 1 + stage 2 limited row by row to the size of stage 1.   usage: n5_fit_train2_v1.py null | gate
Run with N1_XMKT=1 N1_OUT=n5_out. The N1 fit code is executed as it stands up to its stage switch."""
import json, os, sys, time
import numpy as np
import pandas as pd
import lightgbm as lgb

HERE = os.path.dirname(os.path.abspath(__file__)); STAGE5 = sys.argv[1]
src = open(os.path.join(HERE, "n1_fit_train2_v1.py"), encoding="utf-8").read()
sys.argv = [sys.argv[0], "n5"]
exec(compile(src[:src.index('if STAGE in ("null", "backnull"):')], "n1_fit_train2_v1.py", "exec"), globals())
assert XRAW.shape[1] == 112, "run with N1_XMKT=1"
XR_ALL = XRAW; XM = XR_ALL[:, 70:112]; OPEN_COLS = [k for k in range(42) if k % 3 == 2]      # 14 symbols x (r5, r30, since open)
G = globals()


def fit_n5(m_tr, m_st, Yuse, tag):
    # stage 1: the N1 tree, chart inputs only
    G["XRAW"] = XR_ALL[:, :70]; G["KEEP_COLS"] = [i for i in range(70) if i not in (64, 66)]
    pc1, info, _, _ = fit_block(m_tr, m_st, Yuse, tag + " stage 1")
    G["XRAW"] = XR_ALL; G["KEEP_COLS"] = [i for i in range(112) if i not in (64, 66)]
    u = vol / info["median_dec_vol_train"]; allrows = np.arange(len(dt)); p1 = pc1(allrows) / u[:, None]                 # volatility units
    Zc = np.clip(Yuse / u[:, None], -info["cap_vol_units"], info["cap_vol_units"]); R = Zc - p1
    # stage 2: other markets only, since-open columns in three bands
    X2 = XM.copy(); cuts = {}
    for k in OPEN_COLS:
        q = np.quantile(XM[m_tr, k], [1 / 3, 2 / 3]); X2[:, k] = np.searchsorted(q, XM[:, k]).astype(np.float32); cuts[int(k)] = [float(q[0]), float(q[1])]
    codes = pd.factorize(dt[m_tr])[0].astype(np.int64); nd = int(codes.max()) + 1; mcs = MCS0
    for attempt in range(4):
        models = {}; its = np.zeros((len(SEEDS), 8), int)
        for si, seed in enumerate(SEEDS):
            for a in range(8):
                mdl = lgb.LGBMRegressor(random_state=seed, min_child_samples=mcs, **PARAMS)
                mdl.fit(X2[m_tr], R[m_tr, a], eval_set=[(X2[m_st], R[m_st, a])], eval_metric="l2", callbacks=[lgb.early_stopping(50, verbose=False)])
                models[(si, a)] = mdl.booster_; its[si, a] = int(mdl.best_iteration_ or mdl.n_estimators)
        min_days = 10 ** 9
        for (si, a), bst in models.items():
            lv = bst.predict(X2[m_tr], pred_leaf=True, num_iteration=int(its[si, a])).reshape(len(codes), -1)
            for t in range(lv.shape[1]):
                uq = np.unique(lv[:, t].astype(np.int64) * nd + codes); cnt = np.bincount(uq // nd); min_days = min(min_days, int(cnt[cnt > 0].min()))
        P("  [%s stage 2] attempt %d: rows a leaf %d, trees (median by action) %s, fewest days in any leaf %d [%.0fs]" % (tag, attempt + 1, mcs, np.median(its, axis=0).astype(int).tolist(), min_days, time.time() - T0))
        if min_days >= 30: break
        mcs = int(mcs * 1.5)
    else:
        raise SystemExit("STOP: a stage-2 leaf still covers fewer than 30 days (%s)" % tag)

    def predict_cents(rows):
        p2 = np.zeros((len(rows), 8))
        for a in range(8):
            p2[:, a] = np.mean([models[(si, a)].predict(X2[rows], num_iteration=int(its[si, a])) for si in range(len(SEEDS))], axis=0)
        a1 = p1[rows]; lim = np.abs(a1); p2c = np.clip(p2, -lim, lim)
        return (a1 + p2c) * u[rows][:, None], a1 * u[rows][:, None], p2c * u[rows][:, None], p2 * u[rows][:, None]
    info = dict(info); info["stage2_trees_median_by_action"] = dict(zip(ACT, np.median(its, axis=0).astype(int).tolist())); info["stage2_min_child_samples"] = mcs; info["stage2_fewest_days_in_a_leaf"] = min_days
    return predict_cents, info


def run5(f, Yuse, EXuse, tag, use_bar=True):
    m_tr = block(f["tr"][0], f["tr"][1], drop_tail=5); m_st = block(f["st"][0], f["st"][1], drop_tail=f["st_drop"])
    pc, info = fit_n5(m_tr, m_st, Yuse, tag)
    rows = np.where((dt >= f["te"][0]) & (dt <= f["te"][1]) & (sym == SPY) & ROWOK)[0]
    pred, s1, s2c, s2raw = pc(rows)
    T, counted = simulate(rows, pred, Yuse, EXuse, use_bar=True); res = {"info": info, "with_bar": stats(T), "counted_sessions": counted, "_T": T}
    T1, _ = simulate(rows, s1, Yuse, EXuse, use_bar=True); res["stage1_alone_with_bar"] = stats(T1)
    res["stage2_share_of_abs_prediction_pct"] = round(100 * float(np.abs(s2c).sum() / max(np.abs(s1).sum() + np.abs(s2c).sum(), 1e-9)), 1)
    res["stage2_clipped_rows_pct"] = round(100 * float((np.abs(s2raw) > np.abs(s1) + 1e-12).mean()), 1)
    if not use_bar:
        T2, _ = simulate(rows, pred, Yuse, EXuse, use_bar=False); res["without_bar"] = stats(T2)
    # strength table (all rows of the test stretch, errors clustered by day)
    sc = pred.max(axis=1); ac = pred.argmax(axis=1); real = Yuse[rows, ac]; q = pd.Series(sc).rank(pct=True).to_numpy(); d = dt[rows]; tab = {}
    for lo, hi, nm in ((0, .5, "weakest half"), (.5, .8, "50-80"), (.8, .95, "80-95"), (.95, .98, "95-98"), (.98, .995, "98-99.5"), (.995, 1.01, "strongest 0.5%")):
        m = (q > lo) & (q <= hi)
        if m.any():
            mu = real[m].mean(); se = float(np.sqrt((pd.Series(real[m] - mu).groupby(d[m]).sum() ** 2).sum()) / m.sum()); tab[nm] = [int(m.sum()), round(float(sc[m].mean()), 1), round(float(mu), 1), round(se, 1)]
    res["strength_table_rows_predicted_real_se"] = tab
    return res


if STAGE5 == "null":
    rng = np.random.default_rng(int(os.environ.get("N1_NULL_SEED", "20261202")))
    u_all = vol / float(np.median(vol)); Z = Y / u_all[:, None]; Zn = np.zeros_like(Z); EXn = np.zeros_like(EXM); SWAP = [4, 5, 6, 7, 0, 1, 2, 3]; PER = int(len(np.unique(tm)))
    for s in np.unique(sym):
        ids = np.where(sym == s)[0]; cnt = pd.Series(1, index=dt[ids]).groupby(level=0).sum(); full = set(cnt.index[cnt == PER].tolist())
        okd = np.isin(dt[ids], list(full)); ROWOK[ids[~okd]] = False
        idx = ids[okd]; idx = idx[np.lexsort((tm[idx], dt[idx]))]; ndays = len(idx) // PER
        assert len(idx) == ndays * PER and (tm[idx].reshape(ndays, PER) == tm[idx][:PER]).all()
        perm = rng.permutation(ndays); z = Z[idx].reshape(ndays, PER, 8)[perm]; e = EXM[idx].reshape(ndays, PER, 8)[perm]
        flip = rng.random(ndays) < 0.5; z[flip] = z[flip][:, :, SWAP]; e[flip] = e[flip][:, :, SWAP]
        Zn[idx] = z.reshape(-1, 8); EXn[idx] = e.reshape(-1, 8)
    Yn = Zn * u_all[:, None]
    r = run5(FOLDS[2], Yn, EXn, "null 2024", use_bar=False); a, b = r["with_bar"], r["without_bar"]
    ok_a = a["trades"] < 30 or (a["t_before_cost"] is not None and abs(a["t_before_cost"]) <= 2.8)
    ok_b = b["trades"] < 30 or (b["t_before_cost"] is not None and abs(b["t_before_cost"]) <= 2.8)
    out = {"stage": "null", "info": r["info"], "with_bar": a, "without_bar": b, "pass": bool(ok_a and ok_b)}
    P("[N5 null] with the bar: %s -> %s" % (a, "PASS" if ok_a else "FAIL")); P("[N5 null] without the bar: %s -> %s" % (b, "PASS" if ok_b else "FAIL"))
    P("[N5 null] STAGE 0 %s [%.0fs]" % ("PASS" if out["pass"] else "FAIL: everything stops", time.time() - T0))
    json.dump(out, open(os.path.join(OUT, "n5_null_results_v1.json"), "w"), indent=1)

elif STAGE5 == "gate":
    assert json.load(open(os.path.join(OUT, "n5_null_results_v1.json")))["pass"], "the null run has not passed"
    out = {"stage": "gate", "folds": {}}; allT = []
    for f in FOLDS:
        r = run5(f, Y, EXM, "fold " + f["name"]); T = r.pop("_T"); T["fold"] = f["name"]; allT.append(T); out["folds"][f["name"]] = r
        P("[N5 gate] test %s: %s" % (f["name"], r["with_bar"])); P("     stage 1 alone: %s" % {k: r["stage1_alone_with_bar"].get(k) for k in ("trades", "mean_c", "t_before_cost")})
        P("     other markets: %s%% of the absolute prediction; limited by the cap on %s%% of rows; stage-2 trees %s" % (r["stage2_share_of_abs_prediction_pct"], r["stage2_clipped_rows_pct"], r["info"]["stage2_trees_median_by_action"]))
        P("     strength table (rows, predicted, real, se): %s" % r["strength_table_rows_predicted_real_se"])
    TT = pd.concat(allT, ignore_index=True); TT.to_csv(os.path.join(OUT, "n5_gate_trades_v1.csv"), index=False); pooled = stats(TT); out["pooled"] = pooled
    yr = [out["folds"][f["name"]]["with_bar"] for f in FOLDS]
    g1 = all(y["trades"] >= 30 for y in yr); g2 = pooled["trades"] > 0 and pooled["mean_c"] > COST; g3 = sum(1 for y in yr if y["trades"] > 0 and y["mean_c"] > 0) >= 3
    g4 = pooled["trades"] > 0 and pooled.get("t_before_cost") is not None and pooled["t_before_cost"] >= 2.1
    out["gate"] = {"30_trades_each_year": bool(g1), "pooled_mean_above_cost": bool(g2), "3_of_4_years_positive": bool(g3), "t_at_least_2.1": bool(g4), "pass": bool(g1 and g2 and g3 and g4)}
    P("[N5 gate] pooled: %s" % pooled); P("[N5 gate] GATE: %s -> %s [%.0fs]" % (out["gate"], "PASS" if out["gate"]["pass"] else "NO PASS", time.time() - T0))
    json.dump(out, open(os.path.join(OUT, "n5_gate_results_v1.json"), "w"), indent=1)
else:
    raise SystemExit("usage: n5_fit_train2_v1.py null | gate")
