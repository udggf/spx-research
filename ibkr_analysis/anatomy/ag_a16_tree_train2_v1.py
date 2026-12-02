#!/usr/bin/env python3
"""Cycle A16 arm T (`ag_a16_tree_train2_v1.py`): gradient-boosted trees as a control for the neural model (train2 CPU).
  - Same four-symbol dataset, folds and volatility-scaled risk-adjusted target as arm P of `ag_a16_modal_moe_v1.py`.
  - Inputs: the 48 context columns + the decision bar's 12 one-minute and 10 five-minute values (70 columns).
  - One LightGBM model per action (6), 5 seeds, early stopping on the validation window.
  - Writes prediction files in the trainer's format (`a16_preds/T_fold<k>_seed<s>.npz`) so the same scorer reads them.
"""
import os, time
import numpy as np
import lightgbm as lgb

HERE = os.path.dirname(os.path.abspath(__file__))
PRED_DIR = os.path.join(HERE, "a16_preds")
FOLDS = [
    (1, 20210630, 20210701, 20211231, 20220101, 20221231),
    (2, 20220630, 20220701, 20221231, 20230101, 20231231),
    (3, 20230630, 20230701, 20231231, 20240101, 20241031),
    (4, 20240430, 20240501, 20241031, 20241101, 20251031),
    (5, 20250430, 20250501, 20251031, 20251101, 20260430),
]
SEEDS = (101, 102, 103, 104, 105)


def main():
    t0 = time.time()
    os.makedirs(PRED_DIR, exist_ok=True)
    D = np.load(os.path.join(HERE, "ag_a16_dataset.npz"))
    gk = D["dec_gk"].astype(np.int64); dt = D["dec_dt"].astype(np.int32)
    X = np.concatenate([D["Xctx"][:, :48].astype(np.float32), D["X1m"][gk].astype(np.float32), D["X5m"][gk].astype(np.float32)], axis=1)
    Y = D["Y_moves"].astype(np.float32); vol = D["dec_vol"].astype(np.float64)
    for fid, tr_end, v_s, v_e, te_s, te_e in FOLDS:
        m_tr = dt <= tr_end; m_val = (dt >= v_s) & (dt <= v_e); m_te = (dt >= te_s) & (dt <= te_e)
        s_row = (float(np.median(vol[m_tr])) / np.maximum(vol, 1e-6)).astype(np.float32)[:, None]
        Ys = Y * s_row
        drift_s = Ys[m_tr].mean(axis=0, keepdims=True); sd_tr = np.maximum(Ys[m_tr].std(axis=0, keepdims=True), 1.0); scale = float(sd_tr.mean())
        R = np.clip((Ys - drift_s - 9.0 * s_row) / sd_tr * scale, -150.0, 250.0)
        drift_raw = Y[m_tr].mean(axis=0)
        for seed in SEEDS:
            qv = np.zeros((int(m_val.sum()), 6), np.float32); qt = np.zeros((int(m_te.sum()), 6), np.float32); its = []
            for a in range(6):
                mdl = lgb.LGBMRegressor(objective="huber", alpha=75.0, n_estimators=400, learning_rate=0.03, num_leaves=15, min_child_samples=200,
                                        subsample=0.7, subsample_freq=1, colsample_bytree=0.7, reg_lambda=5.0, random_state=seed, n_jobs=6, verbose=-1)
                mdl.fit(X[m_tr], R[m_tr, a], eval_set=[(X[m_val], R[m_val, a])], callbacks=[lgb.early_stopping(30, verbose=False)])
                qv[:, a] = mdl.predict(X[m_val]); qt[:, a] = mdl.predict(X[m_te]); its.append(int(mdl.best_iteration_ or 0))
            np.savez_compressed(os.path.join(PRED_DIR, f"T_fold{fid}_seed{seed}.npz"),
                                q_val=qv.astype(np.float16), p_val=np.zeros_like(qv, np.float16), q_te=qt.astype(np.float16), p_te=np.zeros_like(qt, np.float16),
                                g_te=np.zeros((len(qt), 4), np.float16), drift_tr=drift_raw.astype(np.float32))
            print(f"[A16 Tree] fold {fid} seed {seed}: trees per action {its}, pred spread {float(qt.std(0).mean()):.2f} [{time.time()-t0:.0f}s]", flush=True)
    print("[A16 Tree] DONE", flush=True)


if __name__ == "__main__":
    main()
