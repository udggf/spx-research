#!/usr/bin/env python3
"""Cycle A17 step 2 (`ag_a17_final_tree_train2_v1.py`): train and SAVE the frozen tree model (arm T of A16) for forward use.
Same recipe as `ag_a16_tree_train2_v1.py`, the next walk-forward step: train to 31 Oct 2025, early stopping and the
threshold quantile on Nov 2025 - Apr 2026 (SPY rows, seed-agreement rule, the A16 scorer's own selection). Nothing after
30 Apr 2026 is read. First it retrains fold 5 / seed 101, saves and reloads it, and stops unless the reloaded model
reproduces the A16 prediction file (so the save / load path is proven before the forward model is written).
"""
import hashlib, json, os, sys, time
import numpy as np
import lightgbm as lgb

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ag_a15_score_train2_v1 as B
import ag_a16_score_train2_v1 as S

MODEL_DIR = os.path.join(HERE, "a17_fwd", "model")
SEEDS = (101, 102, 103, 104, 105)
PARAMS = dict(objective="huber", alpha=75.0, n_estimators=400, learning_rate=0.03, num_leaves=15, min_child_samples=200,
              subsample=0.7, subsample_freq=1, colsample_bytree=0.7, reg_lambda=5.0, n_jobs=6, verbose=-1)


def target(Y, vol, m_tr):
    s_row = (float(np.median(vol[m_tr])) / np.maximum(vol, 1e-6)).astype(np.float32)[:, None]
    Ys = Y * s_row
    drift_s = Ys[m_tr].mean(axis=0, keepdims=True); sd_tr = np.maximum(Ys[m_tr].std(axis=0, keepdims=True), 1.0); scale = float(sd_tr.mean())
    return np.clip((Ys - drift_s - 9.0 * s_row) / sd_tr * scale, -150.0, 250.0)


def fit_save(X, R, m_tr, m_val, seed, tag):
    its = []
    for a in range(6):
        mdl = lgb.LGBMRegressor(random_state=seed, **PARAMS)
        mdl.fit(X[m_tr], R[m_tr, a], eval_set=[(X[m_val], R[m_val, a])], callbacks=[lgb.early_stopping(30, verbose=False)])
        mdl.booster_.save_model(os.path.join(MODEL_DIR, "%s_s%d_a%d.txt" % (tag, seed, a)))
        its.append(int(mdl.best_iteration_ or 0))
    return its


def predict(X, seed, tag):
    return np.stack([lgb.Booster(model_file=os.path.join(MODEL_DIR, "%s_s%d_a%d.txt" % (tag, seed, a))).predict(X) for a in range(6)], axis=1).astype(np.float32)


def main():
    t0 = time.time()
    os.makedirs(MODEL_DIR, exist_ok=True)
    p = os.path.join(HERE, "ag_a16_dataset.npz")
    D = np.load(p)
    gk = D["dec_gk"].astype(np.int64); dt = D["dec_dt"].astype(np.int32)
    assert int(dt.max()) <= 20260430
    X = np.concatenate([D["Xctx"][:, :48].astype(np.float32), D["X1m"][gk].astype(np.float32), D["X5m"][gk].astype(np.float32)], axis=1)
    Y = D["Y_moves"].astype(np.float32); vol = D["dec_vol"].astype(np.float64)

    # 1. save / load check on fold 5, seed 101
    m_tr = dt <= 20250430; m_val = (dt >= 20250501) & (dt <= 20251031); m_te = (dt >= 20251101) & (dt <= 20260430)
    fit_save(X, target(Y, vol, m_tr), m_tr, m_val, 101, "check5")
    ref = np.load(os.path.join(HERE, "a16_preds", "T_fold5_seed101.npz"))["q_te"].astype(np.float32)
    diff = float(np.abs(predict(X[m_te], 101, "check5") - ref).max())
    print("[A17 model] save / load check, fold 5 seed 101: largest difference from the A16 prediction file %.4f (limit 0.10) [%.0fs]" % (diff, time.time() - t0), flush=True)
    if diff > 0.10:
        sys.exit("STOP: the reloaded model does not reproduce A16")

    # 2. the forward model
    m_tr = dt <= 20251031; m_val = (dt >= 20251101) & (dt <= 20260430)
    R = target(Y, vol, m_tr); trees = {}
    for seed in SEEDS:
        trees[seed] = fit_save(X, R, m_tr, m_val, seed, "T")
        print("[A17 model] seed %d: trees per action %s [%.0fs]" % (seed, trees[seed], time.time() - t0), flush=True)
    sv = D["dec_sym"][m_val] == 0; iv = np.where(m_val)[0][sv]
    qv = np.stack([predict(X[iv], s, "T") for s in SEEDS])
    sc_v, sct_v, act_v = S.ensemble(qv, True)
    drift = Y[m_tr].mean(axis=0)
    tm = D["dec_tm"]; entm = D["dec_entm"]; yex = D["Y_exm"]; m15 = D["mv_15m"]
    best_t, q_star, tried = -1e9, 0.960, {}
    for q in S.QGRID:
        thr_v = B.rolling_thr(dt[iv], sc_v, q)
        df_v, _ = B.sim_trades_on_split(dt[iv], tm[iv], entm[iv], Y[iv], yex[iv], m15[iv], sct_v, act_v, None, drift, thr_v)
        n_live = int(len(np.unique(dt[iv][np.isfinite(thr_v)])))
        if len(df_v) < max(15, int(0.18 * n_live)):
            tried[str(q)] = {"trades": int(len(df_v)), "skipped": "too few trades"}; continue
        t_v = B.cl_t(df_v["mv_nodrift_c"].to_numpy(), df_v["date"].to_numpy())
        tried[str(q)] = {"trades": int(len(df_v)), "t_nodrift": round(float(t_v), 2)}
        if np.isfinite(t_v) and t_v > best_t:
            best_t, q_star = t_v, q
    meta = {
        "what": "A16 arm T, walk-forward step 6: train <= 2025-10-31, early stopping and quantile on 2025-11-01..2026-04-30",
        "seeds": list(SEEDS), "agree": S.AGREE, "q_star": q_star, "quantile_selection": tried, "drift_raw_cents": [float(x) for x in drift],
        "trees_per_action": {str(k): v for k, v in trees.items()}, "train_rows": int(m_tr.sum()), "val_rows_all_symbols": int(m_val.sum()), "val_rows_spy": int(len(iv)),
        "val_score_level_at_q_star": float(np.quantile(sc_v, q_star)), "save_load_check_max_diff": diff,
        "dataset_sha256_16": hashlib.sha256(open(p, "rb").read()).hexdigest()[:16], "params": {k: v for k, v in PARAMS.items()},
    }
    json.dump(meta, open(os.path.join(MODEL_DIR, "meta.json"), "w"), indent=1)
    print("[A17 model] DONE: quantile %.3f, selection %s, score level at that quantile on the validation months %.2f [%.0fs]" % (q_star, tried, meta["val_score_level_at_q_star"], time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
