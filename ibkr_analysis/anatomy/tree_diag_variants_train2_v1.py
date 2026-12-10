#!/usr/bin/env python3
"""PREREG TD1 (`tree_diag_variants_train2_v1.py`): diagnostic re-fits of the frozen tree with one thing changed at a time.
Spent data only; writes to ~/mm/ag_work/tree_diag/ and reads everything else. No book is touched and none is started."""
import json, os, sys, time
import numpy as np
import pandas as pd
import lightgbm as lgb
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_a15_score_train2_v1 as B
import ag_a16_score_train2_v1 as S
import ag_a17_final_tree_train2_v1 as T
import ag_a17e_forward_score_nocap_train2_v1 as E

OUT = os.path.join(HERE, "tree_diag"); os.makedirs(OUT, exist_ok=True)
DAY = [43, 44, 45, 13]
VAR = [("V0 as trained", -150.0, 250.0, "huber", []), ("V1 floor -1000, Huber", -1000.0, 1000.0, "huber", []), ("V5 floor -150, squared error", -150.0, 250.0, "regression", []),
       ("V2 floor -1000, squared error", -1000.0, 1000.0, "regression", []), ("V3 as trained, no day-level inputs", -150.0, 250.0, "huber", DAY), ("V4 floor -1000, squared error, no day-level inputs", -1000.0, 1000.0, "regression", DAY)]
ACT = ["call quick", "call midline", "call runner", "put quick", "put midline", "put runner"]
SEEDS = (101, 102, 103, 104, 105)
t0 = time.time()
Dz = np.load(os.path.join(HERE, "ag_a16_dataset.npz")); dt = Dz["dec_dt"].astype(np.int32); sym = Dz["dec_sym"]; gk = Dz["dec_gk"].astype(np.int64)
Xfull = np.concatenate([Dz["Xctx"][:, :48].astype(np.float32), Dz["X1m"][gk].astype(np.float32), Dz["X5m"][gk].astype(np.float32)], axis=1)
Y = Dz["Y_moves"].astype(np.float32); vol = Dz["dec_vol"].astype(np.float64)
m_tr = dt <= 20251031; m_val = (dt >= 20251101) & (dt <= 20260430); iv = np.where(m_val & (sym == 0))[0]
Z = np.load(os.path.join(HERE, "sealed_read", "sealed_SPY.npz")); zdt = Z["dec_dt"].astype(np.int64); zg = Z["dec_gk"].astype(np.int64)
XZ = np.concatenate([Z["Xctx"][:, :48].astype(np.float32), Z["X1m"][zg].astype(np.float32), Z["X5m"][zg].astype(np.float32)], axis=1); YZ = Z["Y_moves"].astype(np.float32); live = zdt >= 20260501


def target(lo, hi):
    s_row = (float(np.median(vol[m_tr])) / np.maximum(vol, 1e-6)).astype(np.float32)[:, None]; Ys = Y * s_row
    drift_s = Ys[m_tr].mean(axis=0, keepdims=True); sd_tr = np.maximum(Ys[m_tr].std(axis=0, keepdims=True), 1.0); scale = float(sd_tr.mean())
    return np.clip((Ys - drift_s - 9.0 * s_row) / sd_tr * scale, lo, hi)


def shape(dts, tms, entm, ymv, yex, m15, sc, sct, act, q, mask):
    thr = B.rolling_thr(dts, sc, q); tr = E.sim(dts, tms, entm, ymv, yex, m15, sct, act, drift, thr, max_per_day=None, gap=0); tr = tr[mask(tr["date_int"])]
    v = tr["mv_c"].to_numpy(); w = v[v > 0]; l = v[v <= 0]; rows = np.where(mask(pd.Series(dts)).to_numpy())[0]
    ch = ymv[np.arange(len(ymv)), act][rows]; dec = pd.qcut(pd.Series(sc[rows]), 10, labels=False, duplicates="drop").to_numpy()
    return {"trades": int(len(v)), "winners_pct": round(100 * float((v > 0).mean()), 1) if len(v) else None, "avg_winner_c": round(float(w.mean()), 0) if len(w) else None, "avg_loser_c": round(float(l.mean()), 0) if len(l) else None,
            "loser_over_winner": round(float(-l.mean() / w.mean()), 2) if len(w) and len(l) else None, "mean_c": round(float(v.mean()), 2) if len(v) else None,
            "t_by_day": round(float(B.cl_t(v, tr["date"].to_numpy())), 2) if len(v) >= 5 else None, "without_5_best_days_c": round(float(tr[~tr["date"].isin(tr.groupby("date")["mv_c"].sum().nlargest(5).index)]["mv_c"].mean()), 2) if len(v) > 20 else None,
            "worst_trade_c": round(float(v.min()), 0) if len(v) else None, "exits_pct": {k: round(100 * float(((tr["act"] % 3) == i).mean()), 0) for i, k in enumerate(("quick target", "midline hold", "runner"))} if len(v) else None,
            "score_vs_result_rank_corr": round(float(spearmanr(sc[rows], ch)[0]), 4), "winners_pct_lowest_and_highest_score_tenth": [round(100 * float((ch[dec == 0] > 0).mean()), 1), round(100 * float((ch[dec == dec.max()] > 0).mean()), 1)],
            "mean_c_lowest_and_highest_score_tenth": [round(float(ch[dec == 0].mean()), 1), round(float(ch[dec == dec.max()].mean()), 1)]}


res = {}; drift = Y[m_tr].mean(axis=0)
for name, lo, hi, obj, drop in VAR:
    cols = [j for j in range(70) if j not in drop]; X = Xfull[:, cols]; R = target(lo, hi); params = dict(T.PARAMS, objective=obj)
    qv = np.zeros((len(SEEDS), len(iv), 6), np.float32); qz = np.zeros((len(SEEDS), len(XZ), 6), np.float32); trees = []
    for si, seed in enumerate(SEEDS):
        for a in range(6):
            mdl = lgb.LGBMRegressor(random_state=seed, **params)
            mdl.fit(X[m_tr], R[m_tr, a], eval_set=[(X[m_val], R[m_val, a])], callbacks=[lgb.early_stopping(30, verbose=False)])
            qv[si, :, a] = mdl.predict(X[iv]); qz[si, :, a] = mdl.predict(XZ[:, cols]); trees.append(int(mdl.best_iteration_ or 0))
    sc_v, sct_v, act_v = S.ensemble(qv, True); best_t, q_star = -1e9, 0.960
    for q in S.QGRID:
        thr_v = B.rolling_thr(dt[iv], sc_v, q); df_v = E.sim(dt[iv], Dz["dec_tm"][iv], Dz["dec_entm"][iv], Y[iv], Dz["Y_exm"][iv], Dz["mv_15m"][iv], sct_v, act_v, drift, thr_v, max_per_day=2, gap=10)
        n_live = int(len(np.unique(dt[iv][np.isfinite(thr_v)])))
        if len(df_v) < max(15, int(0.18 * n_live)): continue
        t_v = B.cl_t(df_v["mv_nodrift_c"].to_numpy(), df_v["date"].to_numpy())
        if np.isfinite(t_v) and t_v > best_t: best_t, q_star = t_v, q
    sc_z, sct_z, act_z = S.ensemble(qz, True)
    o = {"quantile": q_star, "trees_median": int(np.median(trees)), "models_at_the_cap": int(sum(1 for x in trees if x > 370)), "inputs": len(cols),
         "sealed_months": shape(zdt, Z["dec_tm"], Z["dec_entm"], YZ, Z["Y_exm"], Z["mv_15m"], sc_z, sct_z, act_z, q_star, lambda s: s >= 20260501),
         "tuning_months": shape(dt[iv].astype(np.int64), Dz["dec_tm"][iv], Dz["dec_entm"][iv], Y[iv], Dz["Y_exm"][iv], Dz["mv_15m"][iv], sc_v, sct_v, act_v, q_star, lambda s: s >= 20251101)}
    res[name] = o; json.dump(res, open(os.path.join(OUT, "tree_diag_results_v1.json"), "w"), indent=1)
    s_ = o["sealed_months"]
    print("%-50s q %.3f | SEALED trades %4d winners %s%% avg win %s loss %s ratio %s mean %s (t %s) worst %s exits %s | score-result corr %s | winners low/high tenth %s, mean %s [%.0fs]" % (
        name, q_star, s_["trades"], s_["winners_pct"], s_["avg_winner_c"], s_["avg_loser_c"], s_["loser_over_winner"], s_["mean_c"], s_["t_by_day"], s_["worst_trade_c"], s_["exits_pct"], s_["score_vs_result_rank_corr"],
        s_["winners_pct_lowest_and_highest_score_tenth"], s_["mean_c_lowest_and_highest_score_tenth"], time.time() - t0), flush=True)
    if name.startswith("V0") and not (s_["trades"] == 179 and abs(s_["mean_c"] - 2.61) < 0.02):
        sys.exit("STOP: V0 does not reproduce the saved model (179 trades, +2.61)")
print("DONE", flush=True)
