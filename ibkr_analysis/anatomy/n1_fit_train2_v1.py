#!/usr/bin/env python3
"""Design N1 (`PREREG_2026-12-02_design-n1-tree-real-cents_v1.md`, sections 2-6 and 12): the tree on real cents.
  usage: n1_fit_train2_v1.py null | gate | final
  null  : Stage 0, the null run on day-shuffled, side-flipped outcomes (fold with test year 2024)
  gate  : Stage 1, walk-forward on 2022 / 2023 / 2024 / 2025 inside the allowed rows; prints gate G
  final : Stage 2, the final models (train to 12 May 2025, stop block 20 May to 19 Nov 2025), saved and hashed
Allowed rows only (the dataset holds nothing else; asserted). NOT TO BE RUN before the owner's go on fitting."""
import hashlib, json, os, sys, time
import numpy as np
import pandas as pd
import lightgbm as lgb

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H

STAGE = sys.argv[1]
XMKT = os.environ.get("N1_XMKT") == "1"        # design N2: N1 plus the 42 cross-market columns of cycle A15 (PREREG_2026-12-02_design-n2-tree-cross-market_v1.md)
OUT = os.path.join(HERE, os.environ.get("N1_OUT", "n2_out" if XMKT else "n1_out")); os.makedirs(os.path.join(OUT, "model"), exist_ok=True)
DS = os.path.join(HERE, os.environ.get("N1_DS", "ag_n1_dataset.npz"))        # design N3 reads the one-minute file ag_n1m_dataset.npz
MCS0 = int(os.environ.get("N1_MCS", "1500"))                                  # rows a leaf to start from (N3: 7,500)
T0 = time.time()
P = lambda *a: print(*a, flush=True)  # noqa: E731

D = np.load(DS)
dt = D["dec_dt"].astype(np.int64); H.refuse(dt, "N1 fit"); assert H.keep(dt).all()
tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"].astype(int); vol = D["dec_vol"].astype(np.float64); gk = D["dec_gk"].astype(np.int64)
Y = D["Y_moves"].astype(np.float64); EXM = D["Y_exm"].astype(np.int64)
XRAW = np.concatenate([D["Xctx"][:, :48].astype(np.float32), D["X1m"][gk].astype(np.float32), D["X5m"][gk].astype(np.float32)], axis=1)
assert XRAW.shape[1] == 70 and Y.shape[1] == 8
assert float(np.abs(XRAW[:, 54] - XRAW[:, 64]).max()) < 1e-3 and float(np.abs(XRAW[:, 1] - XRAW[:, 66]).max()) < 1e-3, "positions 64 / 66 are not the duplicates the specification names"
if XMKT:
    A15 = np.load(os.path.join(HERE, os.environ.get("N1_XMKT_FILE", "ag_a15_dataset.npz"))); adt = A15["dec_dt"].astype(np.int64); atm = A15["dec_tm"].astype(np.int64)
    ix = pd.Series(np.arange(len(adt)), index=pd.MultiIndex.from_arrays([adt, atm])).reindex(pd.MultiIndex.from_arrays([dt, tm])).to_numpy()
    assert np.isfinite(ix).all(), "cross-market rows are missing for some decisions"
    XMS = A15["XM"] if "XM" in A15.files else A15["Xctx"][:, 48:90]           # the one-minute file (N3) stores the 42 columns as XM
    XC = XMS.astype(np.float32)[ix.astype(np.int64)]; assert XC.shape[1] == 42 and np.isfinite(XC).all()
    XRAW = np.concatenate([XRAW, XC], axis=1)
KEEP_COLS = [i for i in range(XRAW.shape[1]) if i not in (64, 66)]            # 68 inputs (N1) or 110 (N2)
DAY_COLS = (13, 43, 44, 45)                                                   # daily RSI, prior-day VIX, its 5-day change, the opening gap
ACT = ["call_scalp", "call_target", "call_midline", "call_runner", "put_scalp", "put_target", "put_midline", "put_runner"]
SPY = 0; COST = 9.0; SEEDS = (11, 22, 33, 44, 55)
PARAMS = dict(objective="regression", learning_rate=0.03, num_leaves=15, subsample=0.7, subsample_freq=1, colsample_bytree=0.7, reg_lambda=5.0,
              n_estimators=2000, n_jobs=6, verbose=-1)
SESS = np.unique(dt)
ROWOK = np.ones(len(dt), bool)                                                # the null run switches off rows of incomplete days (it needs equal days)


def block(lo, hi, drop_tail=0):
    """Rows dated lo..hi, with the last `drop_tail` sessions of that stretch left out."""
    s = SESS[(SESS >= lo) & (SESS <= hi)]
    if drop_tail: s = s[:-drop_tail]
    return np.isin(dt, s) & ROWOK


def fit_block(m_tr, m_st, Yuse, tag):
    """One fit of 8 actions x 5 seeds. Returns a predictor of cents and the facts to log."""
    med = float(np.median(vol[m_tr])); u = vol / med
    X = XRAW.copy(); ter = {}
    for c in DAY_COLS:
        q = np.quantile(XRAW[m_tr, c], [1 / 3, 2 / 3]); X[:, c] = np.searchsorted(q, XRAW[:, c]).astype(np.float32); ter[int(c)] = [float(q[0]), float(q[1])]
    X = X[:, KEEP_COLS]
    Z = Yuse / u[:, None]; B = float(np.quantile(np.abs(Z[m_tr]), 0.998)); Zc = np.clip(Z, -B, B)
    codes = pd.factorize(dt[m_tr])[0].astype(np.int64); nd = int(codes.max()) + 1
    mcs = MCS0
    for attempt in range(4):
        models = {}; its = np.zeros((len(SEEDS), 8), int)
        for si, seed in enumerate(SEEDS):
            for a in range(8):
                mdl = lgb.LGBMRegressor(random_state=seed, min_child_samples=mcs, **PARAMS)
                mdl.fit(X[m_tr], Zc[m_tr, a], eval_set=[(X[m_st], Zc[m_st, a])], eval_metric="l2", callbacks=[lgb.early_stopping(50, verbose=False)])
                models[(si, a)] = mdl.booster_; its[si, a] = int(mdl.best_iteration_ or mdl.n_estimators)
        # leaf audit: distinct training dates in every leaf of every tree, on the full training rows
        min_days = 10 ** 9
        for (si, a), bst in models.items():
            lv = bst.predict(X[m_tr], pred_leaf=True, num_iteration=int(its[si, a]))
            lv = lv.reshape(len(codes), -1)
            for t in range(lv.shape[1]):
                uq = np.unique(lv[:, t].astype(np.int64) * nd + codes); cnt = np.bincount(uq // nd)
                min_days = min(min_days, int(cnt[cnt > 0].min()))
        P("  [%s] attempt %d: rows a leaf %d, trees (median by action) %s, fewest days in any leaf %d [%.0fs]" % (tag, attempt + 1, mcs, np.median(its, axis=0).astype(int).tolist(), min_days, time.time() - T0))
        if min_days >= 30: break
        mcs = int(mcs * 1.5)
    else:
        raise SystemExit("STOP: a leaf still covers fewer than 30 days after three raises of the row minimum (%s)" % tag)

    def predict_cents(rows):
        out = np.zeros((len(rows), 8))
        for a in range(8):
            out[:, a] = np.mean([models[(si, a)].predict(X[rows], num_iteration=int(its[si, a])) for si in range(len(SEEDS))], axis=0) * u[rows]
        return out
    info = {"train_rows": int(m_tr.sum()), "stop_rows": int(m_st.sum()), "median_dec_vol_train": med, "cap_vol_units": B, "terciles": ter, "min_child_samples": mcs,
            "trees_median_by_action": dict(zip(ACT, np.median(its, axis=0).astype(int).tolist())), "fewest_days_in_a_leaf": min_days}
    return predict_cents, info, models, its


def simulate(rows, pred, Yres, EXres, use_bar=True):
    """SPY trades in one test stretch. The 2% bar uses the previous up-to-60 sessions strictly before today; first 20 sessions not traded."""
    o = np.lexsort((tm[rows], dt[rows])); rows = rows[o]; pred = pred[o]
    score = pred.max(axis=1); act = pred.argmax(axis=1); d = dt[rows]; days = np.unique(d)
    byday = {x: np.where(d == x)[0] for x in days}; tr = []
    for i, x in enumerate(days):
        if i < 20: continue
        prior = np.concatenate([score[byday[y]] for y in days[max(0, i - 60):i]]); thr = float(np.quantile(prior, 0.98)); busy = -1
        for j in byday[x]:
            if score[j] >= thr and (score[j] > COST or not use_bar) and tm[rows[j]] >= busy:
                r = rows[j]; a = int(act[j]); since = (int(tm[r]) - busy) if busy >= 0 else -1      # minutes since the previous exit that day (-1 = first trade of the day)
                busy = int(EXres[r, a])
                tr.append((int(x), int(tm[r]), a, float(score[j]), float(Yres[r, a]), float(vol[r]), since))
    T = pd.DataFrame(tr, columns=["date", "tm", "action", "score_c", "result_c", "dec_vol", "since_exit"])
    return T, int(len(days)) - 20


def stats(T):
    if not len(T): return {"trades": 0}
    v = T["result_c"].to_numpy(); m = v.mean(); se = float(np.sqrt((pd.Series(v - m).groupby(T["date"].to_numpy()).sum() ** 2).sum()) / len(v)) if len(v) > 1 else float("nan")
    w = v > 0
    return {"trades": int(len(v)), "days_with_a_trade": int(T["date"].nunique()), "mean_c": round(float(m), 2), "after_cost_c": round(float(m - COST), 2), "se_c": round(se, 2), "t_before_cost": round(float(m / se), 2) if se and se == se and se > 0 else None,
            "winners_pct": round(100 * float(w.mean()), 1), "avg_win_c": round(float(v[w].mean()), 1) if w.any() else None, "avg_loss_c": round(float(v[~w].mean()), 1) if (~w).any() else None,
            "action_share_pct": {ACT[a]: round(100 * float((T["action"] == a).mean()), 1) for a in sorted(T["action"].unique())},
            "entries_off_5min_marks": [int((T["tm"] % 5 != 0).sum()), (round(float(v[(T["tm"] % 5 != 0).to_numpy()].mean()), 2) if (T["tm"] % 5 != 0).any() else None)],
            "reentries_within_5m_of_an_exit": [int(((T["since_exit"] >= 0) & (T["since_exit"] <= 5)).sum()), (round(float(v[((T["since_exit"] >= 0) & (T["since_exit"] <= 5)).to_numpy()].mean()), 2) if ((T["since_exit"] >= 0) & (T["since_exit"] <= 5)).any() else None)],
            "later_entries_same_day": [int((T["since_exit"] > 5).sum()), (round(float(v[(T["since_exit"] > 5).to_numpy()].mean()), 2) if (T["since_exit"] > 5).any() else None)],
            "median_dec_vol_traded": round(float(T["dec_vol"].median()), 5)}


FOLDS = [dict(name="2022", tr=(20181201, 20200630), st=(20200701, 20201222), te=(20220110, 20221231), st_drop=0),
         dict(name="2023", tr=(20181201, 20220630), st=(20220701, 20221231), te=(20230101, 20231231), st_drop=5),
         dict(name="2024", tr=(20181201, 20230630), st=(20230701, 20231231), te=(20240101, 20241231), st_drop=5),
         dict(name="2025", tr=(20181201, 20240630), st=(20240701, 20241231), te=(20250101, 20251119), st_drop=5)]
BACK = dict(name="back", tr=(20220711, 20251119), st=(20220110, 20220630), te=(20181201, 20201222), st_drop=0)   # N4: one backward fold


def run_fold(f, Yuse, EXuse, tag, use_bar=True):
    m_tr = block(f["tr"][0], f["tr"][1], drop_tail=5); m_st = block(f["st"][0], f["st"][1], drop_tail=f["st_drop"])
    pc, info, _, _ = fit_block(m_tr, m_st, Yuse, tag)
    rows = np.where((dt >= f["te"][0]) & (dt <= f["te"][1]) & (sym == SPY) & ROWOK)[0]
    pred = pc(rows)
    res = {"info": info}
    T, counted = simulate(rows, pred, Yuse, EXuse, use_bar=True); res["with_bar"] = stats(T); res["counted_sessions"] = counted; res["_T"] = T
    res["median_dec_vol_all_days"] = round(float(np.median(vol[rows])), 5)
    if not use_bar:
        T2, _ = simulate(rows, pred, Yuse, EXuse, use_bar=False); res["without_bar"] = stats(T2); res["_T2"] = T2
    return res


if STAGE in ("null", "backnull"):
    rng = np.random.default_rng(int(os.environ.get("N1_NULL_SEED", "20261202")))   # N3 amendment 2: other shuffles, nothing else changed
    u_all = vol / float(np.median(vol)); Z = Y / u_all[:, None]; Zn = np.zeros_like(Z); EXn = np.zeros_like(EXM)
    SWAP = [4, 5, 6, 7, 0, 1, 2, 3]
    PER = int(len(np.unique(tm)))                                             # decisions in a full day: 72 on the five-minute grid, about 356 on the one-minute grid
    for s in np.unique(sym):
        ids = np.where(sym == s)[0]; cnt = pd.Series(1, index=dt[ids]).groupby(level=0).sum(); full = set(cnt.index[cnt == PER].tolist())
        okd = np.isin(dt[ids], list(full)); ROWOK[ids[~okd]] = False
        idx = ids[okd]; idx = idx[np.lexsort((tm[idx], dt[idx]))]
        ndays = len(idx) // PER; assert len(idx) == ndays * PER and (tm[idx].reshape(ndays, PER) == tm[idx][:PER]).all(), "full days are not aligned decisions"
        perm = rng.permutation(ndays); z = Z[idx].reshape(ndays, PER, 8)[perm]; e = EXM[idx].reshape(ndays, PER, 8)[perm]
        flip = rng.random(ndays) < 0.5; z[flip] = z[flip][:, :, SWAP]; e[flip] = e[flip][:, :, SWAP]
        Zn[idx] = z.reshape(-1, 8); EXn[idx] = e.reshape(-1, 8)
    Yn = Zn * u_all[:, None]
    P("[N1 null] shuffled-outcome means by action (should be near zero): %s" % dict(zip(ACT, np.round(Yn.mean(axis=0), 2).tolist())))
    r = run_fold(BACK if STAGE == "backnull" else FOLDS[2], Yn, EXn, "null back" if STAGE == "backnull" else "null 2024", use_bar=False)
    a, b = r["with_bar"], r["without_bar"]
    ok_a = a["trades"] < 30 or (a["t_before_cost"] is not None and abs(a["t_before_cost"]) <= 2)
    ok_b = b["trades"] >= 1 and b["t_before_cost"] is not None and abs(b["t_before_cost"]) <= 2
    ja = stats(r["_T"][r["_T"]["since_exit"] >= 0].reset_index(drop=True)); jb = stats(r["_T2"][r["_T2"]["since_exit"] >= 0].reset_index(drop=True))   # N4: trades that are not the first of their day
    if STAGE == "backnull":                                                    # N4 section 4: judged set, limit 2.8
        ok_a = ja["trades"] < 30 or (ja["t_before_cost"] is not None and abs(ja["t_before_cost"]) <= 2.8); ok_b = jb["trades"] < 30 or (jb["t_before_cost"] is not None and abs(jb["t_before_cost"]) <= 2.8)
        P("[N4 backnull] judged set with the bar: %s" % ja); P("[N4 backnull] judged set without the bar: %s" % jb)
    out = {"stage": STAGE, "info": r["info"], "with_bar": a, "without_bar": b, "judged_with_bar": ja, "judged_without_bar": jb, "pass_a": bool(ok_a), "pass_b": bool(ok_b), "pass": bool(ok_a and ok_b)}
    P("[N1 null] with the 9-cent bar: %s -> %s" % (a, "PASS" if ok_a else "FAIL"))
    P("[N1 null] without the bar: %s -> %s" % (b, "PASS" if ok_b else "FAIL"))
    P("[N1 null] STAGE 0 %s [%.0fs]" % ("PASS" if out["pass"] else "FAIL: something leaks; everything stops", time.time() - T0))
    json.dump(out, open(os.path.join(OUT, "n1_null_results_v1.json"), "w"), indent=1)

elif STAGE == "gate":
    _am2 = os.path.join(OUT, "amendment2_verdict.json")                           # N3 amendment 2: seven shuffles read by a fixed rule
    assert json.load(open(os.path.join(OUT, "n1_null_results_v1.json")))["pass"] or (os.path.exists(_am2) and json.load(open(_am2))["verdict"] == "CHANCE"), "the null run has not passed"
    out = {"stage": "gate", "folds": {}}; allT = []
    for f in FOLDS:
        r = run_fold(f, Y, EXM, "fold " + f["name"]); T = r.pop("_T"); T["fold"] = f["name"]; allT.append(T)
        out["folds"][f["name"]] = r
        P("[N1 gate] test %s: %s | counted sessions %d | median dec_vol traded %s vs all %s" % (f["name"], r["with_bar"], r["counted_sessions"], r["with_bar"].get("median_dec_vol_traded"), r["median_dec_vol_all_days"]))
    TT = pd.concat(allT, ignore_index=True); TT.to_csv(os.path.join(OUT, "n1_gate_trades_v1.csv"), index=False)
    pooled = stats(TT); out["pooled"] = pooled
    yr = [out["folds"][f["name"]]["with_bar"] for f in FOLDS]
    g1 = all(y["trades"] >= 30 for y in yr); g2 = pooled["trades"] > 0 and pooled["mean_c"] > COST
    g3 = sum(1 for y in yr if y["trades"] > 0 and y["mean_c"] > 0) >= 3; g4 = pooled["trades"] > 0 and pooled.get("t_before_cost") is not None and pooled["t_before_cost"] >= 1.5
    out["gate"] = {"30_trades_each_year": bool(g1), "pooled_mean_above_cost": bool(g2), "3_of_4_years_positive": bool(g3), "t_at_least_1.5": bool(g4), "pass": bool(g1 and g2 and g3 and g4)}
    P("[N1 gate] pooled: %s" % pooled)
    P("[N1 gate] GATE G: %s -> %s [%.0fs]" % (out["gate"], "PASS" if out["gate"]["pass"] else "NO PASS: the reserved years are not read", time.time() - T0))
    json.dump(out, open(os.path.join(OUT, "n1_gate_results_v1.json"), "w"), indent=1)

elif STAGE == "back":                                                          # N4 (PREREG_2026-12-03_design-n4-reentry-backward-fold_v1.md)
    assert json.load(open(os.path.join(OUT, "n1_null_results_v1.json")))["pass"], "the backward null run has not passed"
    r = run_fold(BACK, Y, EXM, "back"); T = r.pop("_T"); T["fold"] = "back"; T.to_csv(os.path.join(OUT, "n4_back_trades_v1.csv"), index=False)
    J = T[T["since_exit"] >= 0].reset_index(drop=True); F = T[T["since_exit"] < 0].reset_index(drop=True)
    yr = {str(y): stats(J[J["date"] // 10000 == y].reset_index(drop=True)) for y in (2019, 2020)}; pj = stats(J)
    day = (J["result_c"] - COST).groupby(J["date"]).sum().sort_values(ascending=False); wo2 = float(day.iloc[2:].sum()) if len(day) > 2 else float("nan")
    g1 = all(v["trades"] >= 30 for v in yr.values()); g2 = pj["trades"] > 0 and pj["mean_c"] > COST; g3 = all(v["trades"] > 0 and v["mean_c"] > 0 for v in yr.values())
    g4 = pj["trades"] > 0 and pj.get("t_before_cost") is not None and pj["t_before_cost"] >= 2.1; g5 = bool(wo2 > 0)
    out = {"stage": "back", "info": r["info"], "all_trades": r["with_bar"], "first_of_day": stats(F), "judged": pj, "judged_by_year": yr, "judged_after_cost_total_c": round(float(day.sum()), 1) if len(day) else 0.0,
           "judged_after_cost_total_without_2_best_days_c": None if wo2 != wo2 else round(wo2, 1), "judged_within_5m": stats(J[J["since_exit"] <= 5].reset_index(drop=True)), "judged_later": stats(J[J["since_exit"] > 5].reset_index(drop=True)),
           "counted_sessions": r["counted_sessions"], "rule": {"30_judged_trades_each_year": bool(g1), "pooled_mean_above_cost": bool(g2), "both_years_positive": bool(g3), "t_at_least_2.1": bool(g4), "positive_without_2_best_days": g5, "pass": bool(g1 and g2 and g3 and g4 and g5)}}
    for k in ("all_trades", "first_of_day", "judged", "judged_by_year", "judged_within_5m", "judged_later", "judged_after_cost_total_c", "judged_after_cost_total_without_2_best_days_c"): P("[N4 back] %s: %s" % (k, out[k]))
    P("[N4 back] RULE: %s -> %s [%.0fs]" % (out["rule"], "PASS" if out["rule"]["pass"] else "NO PASS", time.time() - T0))
    json.dump(out, open(os.path.join(OUT, "n4_back_results_v1.json"), "w"), indent=1)

elif STAGE == "final":
    assert json.load(open(os.path.join(OUT, "n1_gate_results_v1.json")))["gate"]["pass"], "gate G has not passed: no final models"
    m_tr = block(20181201, 20250512); m_st = block(20250520, 20251119)
    pc, info, models, its = fit_block(m_tr, m_st, Y, "final")
    files = {}
    for (si, a), bst in models.items():
        fn = "N1_s%d_a%d.txt" % (SEEDS[si], a); bst.save_model(os.path.join(OUT, "model", fn), num_iteration=int(its[si, a]))
        files[fn] = hashlib.sha256(open(os.path.join(OUT, "model", fn), "rb").read()).hexdigest()[:16]
    meta = {"stage": "final", "info": info, "dataset_sha256_16": hashlib.sha256(open(DS, "rb").read()).hexdigest()[:16], "params": PARAMS, "seeds": list(SEEDS), "keep_cols": KEEP_COLS,
            "day_cols": list(DAY_COLS), "actions": ACT, "cost_c": COST, "model_files_sha256_16": files, "iterations": its.tolist()}
    json.dump(meta, open(os.path.join(OUT, "model", "meta.json"), "w"), indent=1)
    P("[N1 final] %d model files saved and hashed; info %s [%.0fs]" % (len(files), info, time.time() - T0))
else:
    raise SystemExit("usage: n1_fit_train2_v1.py null | gate | final")
