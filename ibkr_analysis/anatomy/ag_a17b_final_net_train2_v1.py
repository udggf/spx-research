#!/usr/bin/env python3
"""Cycle A17b step 1 (`ag_a17b_final_net_train2_v1.py`): train and SAVE arm S (the SPY-only network of A16) for forward use, on train2's CPU.
The training function is the A16 one, taken as text (`ag_a17b_net_lib_v1.py`). Train to 31 Oct 2025; early stopping and the
threshold quantile on Nov 2025 - Apr 2026. Nothing after 30 Apr 2026 is read.
First: fold 5 / seed 101 is retrained on the CPU and compared with A16's stored A100 predictions (SPY rows). The CPU run
must agree with stored seed 101 about as well as stored seed 102 does (score correlation no more than 0.05 lower); else stop."""
import hashlib, json, os, sys, time
import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_a15_score_train2_v1 as B
import ag_a16_score_train2_v1 as S
import ag_a17b_net_lib_v1 as N

torch.set_num_threads(6)
os.makedirs(N.MODEL_DIR, exist_ok=True)
t0 = time.time()
train = N.train_fn()
D = np.load(os.path.join(HERE, "ag_a16_dataset.npz"))
dt = D["dec_dt"].astype(np.int32); sym = D["dec_sym"]
assert int(dt.max()) <= 20260430

# 1. reproduction check on fold 5, seed 101
r = train((5, 20250430, 20250501, 20251031, 20251101, 20260430), 101, False, "S")
m_te = (dt >= 20251101) & (dt <= 20260430); spy = sym[m_te] == 0
def stored(seed):
    p = np.load(os.path.join(HERE, "a16_preds", "S_fold5_seed%d.npz" % seed)); return (p["q_te"].astype(np.float32) + 25.0 * p["p_te"].astype(np.float32))[spy]
cpu = (r["q_te"].astype(np.float32) + 25.0 * r["p_te"].astype(np.float32))[spy]; a101 = stored(101); a102 = stored(102)
c_cpu = float(np.corrcoef(cpu.max(1), a101.max(1))[0, 1]); c_ref = float(np.corrcoef(a102.max(1), a101.max(1))[0, 1])
print("[A17b model] check, fold 5 seed 101 on the CPU against the stored A100 run: score correlation %.3f, same action %.1f%% | two stored A100 seeds (101, 102): %.3f, %.1f%% | one run took %.0fs" % (
    c_cpu, 100 * float((cpu.argmax(1) == a101.argmax(1)).mean()), c_ref, 100 * float((a102.argmax(1) == a101.argmax(1)).mean()), time.time() - t0), flush=True)
if c_cpu < c_ref - 0.05:
    sys.exit("STOP: the CPU run does not agree with A16 as well as another A16 seed does")

# 2. the forward models
m_val = (dt >= 20251101) & (dt <= 20260430); sv = sym[m_val] == 0; iv = np.where(m_val)[0][sv]
qv, hashes, vloss = [], {}, {}
for seed in N.SEEDS:
    r = train((6, 20251031, 20251101, 20260430, 20251101, 20260430), seed, False, "S")
    p = os.path.join(N.MODEL_DIR, "S_s%d.pt" % seed)
    torch.save({"state": r["state"], "mu_c": r["mu_c"], "sd_c": r["sd_c"]}, p)
    hashes[str(seed)] = hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]; vloss[str(seed)] = r["best_vloss"]
    qv.append((r["q_val"].astype(np.float32) + 25.0 * r["p_val"].astype(np.float32))[sv])
    print("[A17b model] seed %d saved: validation loss %.4f [%.0fs]" % (seed, r["best_vloss"], time.time() - t0), flush=True)
    drift = np.array(r["drift_tr"], np.float32)
sc_v, sct_v, act_v = S.ensemble(np.stack(qv), True)
tm = D["dec_tm"]; entm = D["dec_entm"]; Y = D["Y_moves"].astype(np.float32); yex = D["Y_exm"]; m15 = D["mv_15m"]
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
meta = {"what": "A16 arm S (SPY-only network), walk-forward step 6 on train2 CPU: train <= 2025-10-31, early stopping and quantile on 2025-11-01..2026-04-30",
        "seeds": list(N.SEEDS), "agree": S.AGREE, "q_star": q_star, "quantile_selection": tried, "drift_raw_cents": [float(x) for x in drift],
        "val_score_level_at_q_star": float(np.quantile(sc_v, q_star)), "check_corr_cpu_vs_stored101": c_cpu, "check_corr_stored102_vs_stored101": c_ref,
        "best_vloss": vloss, "model_sha256_16": hashes, "torch": torch.__version__}
json.dump(meta, open(os.path.join(N.MODEL_DIR, "meta.json"), "w"), indent=1)
print("[A17b model] DONE: quantile %.3f, selection %s, score level %.2f, hashes %s [%.0fs]" % (q_star, tried, meta["val_score_level_at_q_star"], hashes, time.time() - t0), flush=True)
