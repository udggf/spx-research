#!/usr/bin/env python3
"""Cycle A17c step 1 (`ag_a17c_final_tree_gaps_train2_v1.py`): train and SAVE the two tree versions A16 never ran, for forward use only.
  TS = arm T's tree on SPY rows only (70 decision-bar values).
  TQ = arm T's tree on the four-symbol pool with the bar sequences (48 context + 24 x 12 one-minute + 8 x 10 five-minute = 416 values).
Fit / save / predict and the target are the functions of `ag_a17_final_tree_train2_v1.py` (same settings, same 5 seeds).
Train to 31 Oct 2025; early stopping and the threshold quantile on Nov 2025 - Apr 2026. Nothing after 30 Apr 2026 is read
and no walk-forward result is produced. `X_of` is also used by the forward scorer, so training and forward inputs are built by one function."""
import hashlib, json, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_a15_score_train2_v1 as B
import ag_a16_score_train2_v1 as S
import ag_a17_final_tree_train2_v1 as T
import ag_a17b_net_lib_v1 as N

BOOKS = ("TS", "TQ")
# Tree cap per book. TS keeps arm T's 400. TQ: owner 2 Dec 2026 ("I approve dont undertrain") after its first fit ran into the 400 cap on most
# models (416 inputs need more trees): cap 2000, so the recipe's own early stopping (30 rounds on the validation loss) decides the length.
CAP = {"TS": 400, "TQ": 2000}


def X_of(F, tag, rows=None):
    """Model inputs for the rows of a prep / dataset file. TS: the 70 decision-bar values. TQ: context + full sequences (416)."""
    rows = np.arange(len(F["dec_gk"])) if rows is None else rows
    if tag == "TS":
        gk = F["dec_gk"].astype(np.int64)[rows]
        return np.concatenate([F["Xctx"][rows][:, :48].astype(np.float32), F["X1m"][gk].astype(np.float32), F["X5m"][gk].astype(np.float32)], axis=1)
    s1, s5, ctx = N.tensors(F, rows)
    return np.concatenate([ctx, s1.reshape(len(ctx), -1), s5.reshape(len(ctx), -1)], axis=1)


def main():
    t0 = time.time()
    Dz = np.load(os.path.join(HERE, "ag_a16_dataset.npz")); D = {k: Dz[k] for k in Dz.files}
    dt = D["dec_dt"].astype(np.int32); sym = D["dec_sym"]
    assert int(dt.max()) <= 20260430
    Y = D["Y_moves"].astype(np.float32); vol = D["dec_vol"].astype(np.float64)
    tm = D["dec_tm"]; entm = D["dec_entm"]; yex = D["Y_exm"]; m15 = D["mv_15m"]
    in_val = (dt >= 20251101) & (dt <= 20260430)
    for tag in ([a for a in sys.argv[1:] if a in BOOKS] or BOOKS):
        T.PARAMS = dict(T.PARAMS, n_estimators=CAP[tag])
        ok = (sym == 0) if tag == "TS" else np.ones(len(dt), bool)
        X = X_of(D, tag)
        m_tr = (dt <= 20251031) & ok; m_val = in_val & ok
        R = T.target(Y, vol, m_tr); trees, hashes = {}, {}
        for seed in T.SEEDS:
            trees[str(seed)] = T.fit_save(X, R, m_tr, m_val, seed, tag)
            for a in range(6):
                hashes["%d_%d" % (seed, a)] = hashlib.sha256(open(os.path.join(T.MODEL_DIR, "%s_s%d_a%d.txt" % (tag, seed, a)), "rb").read()).hexdigest()[:12]
            print("[A17c %s] seed %d: trees per action %s [%.0fs]" % (tag, seed, trees[str(seed)], time.time() - t0), flush=True)
        iv = np.where(in_val & (sym == 0))[0]
        qv = np.stack([T.predict(X[iv], s, tag) for s in T.SEEDS])
        sc_v, sct_v, act_v = S.ensemble(qv, True)
        drift = Y[m_tr].mean(axis=0)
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
        allh = hashlib.sha256("".join(hashes[k] for k in sorted(hashes)).encode()).hexdigest()[:16]
        meta = {"what": "A17c book %s: arm T recipe, %s; train <= 2025-10-31, early stopping and quantile on 2025-11-01..2026-04-30; never scored on 2022-Apr 2026" % (
                    tag, "SPY rows only, 70 decision-bar inputs" if tag == "TS" else "four-symbol pool, 416 inputs with the bar sequences"),
                "seeds": list(T.SEEDS), "agree": S.AGREE, "q_star": q_star, "quantile_selection": tried, "drift_raw_cents": [float(x) for x in drift],
                "trees_per_action": trees, "train_rows": int(m_tr.sum()), "inputs": int(X.shape[1]), "val_score_level_at_q_star": float(np.quantile(sc_v, q_star)),
                "model_files_sha256_16": allh, "tree_cap": CAP[tag], "models_within_30_of_cap": int(sum(1 for v in trees.values() for x in v if x > CAP[tag] - 30))}
        json.dump(meta, open(os.path.join(T.MODEL_DIR, "meta_%s.json" % tag), "w"), indent=1)
        print("[A17c %s] DONE: inputs %d, train rows %d, quantile %.3f, selection %s, score level %.2f, files hash %s [%.0fs]" % (
            tag, X.shape[1], int(m_tr.sum()), q_star, tried, meta["val_score_level_at_q_star"], allh, time.time() - t0), flush=True)
        del X, R


if __name__ == "__main__":
    main()
