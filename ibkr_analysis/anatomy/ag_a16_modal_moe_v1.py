#!/usr/bin/env python3
"""Cycle A16 Step 2 (`ag_a16_modal_moe_v1.py`): the A15 trainer on the four-symbol dataset, arms S / P / E / R (see PREREG A16).
Launched from train2: `~/mm/modal_venv/bin/modal run ~/mm/ag_work/ag_a16_modal_moe_v1.py`
  - Pure market data ONLY (`ag_a16_dataset.npz`, <= 2026-04-30; May-Oct 2026 NOT included).
  - Trains 21 parallel A100 runs:
      * 5 expanding walk-forward folds x 4 seeds (101..104) = 20 runs
      * 1 Fold-4 shuffled-outcome sanity check (seed 999, `shuffled=True`) = 1 run
  - Saves compact `float16` inner-val + OOS-test predictions & router weights to `~/mm/ag_work/a11_preds/`.
"""
import os
import modal

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_NPZ = os.path.join(HERE, "ag_a16_dataset.npz")
PRED_DIR = os.path.join(HERE, "a16_preds")

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("torch", "numpy")
    .add_local_file(DATA_NPZ, "/job/ag_a16_dataset.npz")
)
app = modal.App("ag-a16-context-moe", image=image)
_CACHE = {}  # one dataset load per container; later runs in the same container reuse it

# (fold_id, train_end_inclusive, val_start, val_end, test_start, test_end)
FOLDS = [
    (1, 20210630, 20210701, 20211231, 20220101, 20221231),
    (2, 20220630, 20220701, 20221231, 20230101, 20231231),
    (3, 20230630, 20230701, 20231231, 20240101, 20241031),
    (4, 20240430, 20240501, 20241031, 20241101, 20251031),
    (5, 20250430, 20250501, 20251031, 20251101, 20260430),
]


@app.function(gpu="A100", timeout=1200)
def train_fold_seed(fold_cfg: tuple, seed: int, shuffled: bool = False, arm: str = "P") -> dict:
    import time
    import numpy as np
    import torch
    import torch.nn as nn
    import torch.nn.functional as F

    t0 = time.time()
    torch.manual_seed(seed)
    np.random.seed(seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    fid, tr_end, v_s, v_e, te_s, te_e = fold_cfg
    if "D" not in _CACHE:
        Dz = np.load("/job/ag_a16_dataset.npz")
        _CACHE["D"] = {k: Dz[k] for k in Dz.files}
        _CACHE["X1m"] = torch.from_numpy(_CACHE["D"]["X1m"].astype(np.float32)).to(device)
        _CACHE["X5m"] = torch.from_numpy(_CACHE["D"]["X5m"].astype(np.float32)).to(device)
        _CACHE["ds"] = torch.from_numpy(_CACHE["D"]["day_start_rth"].astype(np.int64)).to(device)
    D = _CACHE["D"]; X1m_all = _CACHE["X1m"]; X5m_all = _CACHE["X5m"]; day_start = _CACHE["ds"]

    dec_gk = D["dec_gk"].astype(np.int64)
    dec_dt = D["dec_dt"].astype(np.int32)
    Xctx_np = D["Xctx"].astype(np.float32)
    if arm != "E":
        Xctx_np = Xctx_np[:, :48]  # only arm E sees the 15 calendar / VIX-curve columns
    Y_np = D["Y_moves"].astype(np.float32)
    dec_sym = D["dec_sym"].astype(np.int8)
    sym_ok = (dec_sym == 0) if arm == "S" else np.ones(len(dec_sym), bool)  # S = SPY only; P, E, R = the four symbols

    m_tr = (dec_dt <= tr_end) & sym_ok
    if arm == "R":
        m_tr &= dec_dt > (tr_end - 30000)  # only the 3 years before the training end (dates are yyyymmdd integers)
    m_val_all = (dec_dt >= v_s) & (dec_dt <= v_e)  # predictions are written for every symbol
    m_te = (dec_dt >= te_s) & (dec_dt <= te_e)
    m_val = m_val_all & sym_ok                     # early stopping uses the arm's own symbols

    # Standardize Xctx strictly on training fold!
    mu_c = Xctx_np[m_tr].mean(axis=0, keepdims=True)
    sd_c = np.maximum(Xctx_np[m_tr].std(axis=0, keepdims=True), 1e-4)
    Xctx_norm = np.clip((Xctx_np - mu_c) / sd_c, -6.0, 6.0)

    # A14: CLEAN target (A12's within-day average is gone: it leaked the day's past). Real outcome minus the training
    # drift of that action (as A11), minus the MEASURED cost of 9 cents, then divided by that action's training
    # standard deviation (risk-adjusted), times the mean standard deviation so the scale stays in cents.
    # A15: VOLATILITY-SCALED. Each row's outcome is sized by the day's normal range (known before the open):
    # s_row = (median training-day range) / (this day's range), so wide-range days cannot dominate the fit.
    vol = D["dec_vol"].astype(np.float64)
    ref_vol = float(np.median(vol[m_tr]))
    s_row = (ref_vol / np.maximum(vol, 1e-6)).astype(np.float32)[:, None]
    Ys = Y_np * s_row
    Y_tr = Ys[m_tr].copy()
    s_tr = s_row[m_tr].copy()
    if shuffled:
        rng = np.random.default_rng(seed)
        perm_i = rng.permutation(len(Y_tr))
        Y_tr = Y_tr[perm_i]; s_tr = s_tr[perm_i]
    drift_s = Y_tr.mean(axis=0, keepdims=True)   # training drift per action, in scaled cents
    sd_tr = np.maximum(Y_tr.std(axis=0, keepdims=True), 1.0)
    SCALE = float(sd_tr.mean())
    HURDLE_C = 9.0                               # the cost is in real cents, so it is scaled with the row
    drift_tr = Y_np[m_tr].mean(axis=0, keepdims=True)  # raw training drift, saved only for the scorer's bar 3

    R_tr = np.clip((Y_tr - drift_s - HURDLE_C * s_tr) / sd_tr * SCALE, -150.0, 250.0)
    R_val = np.clip((Ys[m_val] - drift_s - HURDLE_C * s_row[m_val]) / sd_tr * SCALE, -150.0, 250.0)

    gk_tr = torch.from_numpy(dec_gk[m_tr]).to(device)
    ctx_tr = torch.from_numpy(Xctx_norm[m_tr]).to(device)
    r_tr_t = torch.from_numpy(R_tr / 50.0).to(device)  # scaled in 50c units

    gk_val = torch.from_numpy(dec_gk[m_val]).to(device)
    ctx_val = torch.from_numpy(Xctx_norm[m_val]).to(device)
    r_val_t = torch.from_numpy(R_val / 50.0).to(device)

    gk_te = torch.from_numpy(dec_gk[m_te]).to(device)
    ctx_te = torch.from_numpy(Xctx_norm[m_te]).to(device)
    gk_va = torch.from_numpy(dec_gk[m_val_all]).to(device)
    ctx_va = torch.from_numpy(Xctx_norm[m_val_all]).to(device)

    offs1 = torch.arange(-23, 1, device=device, dtype=torch.int64).unsqueeze(0)  # (1, 24)
    offs5 = torch.tensor([-35, -30, -25, -20, -15, -10, -5, 0], device=device, dtype=torch.int64).unsqueeze(0)  # (1, 8)

    def gather_batch(gk_b, ctx_b):
        ds = day_start[gk_b].unsqueeze(1)
        idx1 = torch.maximum(gk_b.unsqueeze(1) + offs1, ds)
        idx5 = torch.maximum(gk_b.unsqueeze(1) + offs5, ds)
        return X1m_all[idx1], X5m_all[idx5], ctx_b

    class ContextSwitchMoE(nn.Module):
        def __init__(self, d_1m=12, d_5m=10, d_ctx=48, d=64):
            super().__init__()
            self.proj1 = nn.Linear(d_1m, d)
            self.pos1 = nn.Parameter(torch.randn(1, 24, d) * 0.02)
            enc_layer = nn.TransformerEncoderLayer(d_model=d, nhead=4, dim_feedforward=128, dropout=0.20, batch_first=True, activation="gelu")
            self.enc1 = nn.TransformerEncoder(enc_layer, num_layers=2)

            self.proj5 = nn.Linear(d_5m, d)
            self.pos5 = nn.Parameter(torch.randn(1, 8, d) * 0.02)
            self.xattn = nn.MultiheadAttention(embed_dim=d, num_heads=4, dropout=0.20, batch_first=True)
            self.norm_x = nn.LayerNorm(d)

            self.ctx_mlp = nn.Sequential(nn.Linear(d_ctx, d), nn.LayerNorm(d), nn.GELU(), nn.Dropout(0.20))

            # Context-Attention Router over 4 Specialist Experts (zero if/else!)
            self.router = nn.Sequential(nn.Linear(d * 3, d), nn.GELU(), nn.Linear(d, 4))
            # 4 Specialist Experts -> each outputs expected utility Q_k(x, 1..6)
            self.experts = nn.ModuleList([
                nn.Sequential(nn.Linear(d * 3, 48), nn.LayerNorm(48), nn.GELU(), nn.Dropout(0.20), nn.Linear(48, 6))
                for _ in range(4)
            ])
            # Calibrated Action-vs-WAIT policy scale & bias
            self.pol_scale = nn.Parameter(torch.tensor(2.0))
            self.pol_bias = nn.Parameter(torch.full((6,), -1.2))

        def forward(self, s1, s5, ctx):
            h1 = self.enc1(self.proj1(s1) + self.pos1)        # (B, 24, d)
            q1 = h1[:, -1:, :]                                # current bar representation (B, 1, d)
            k5 = self.proj5(s5) + self.pos5                   # (B, 8, d)
            hx, _ = self.xattn(q1, k5, k5)                    # 1m querying 5m/15m trajectory!
            h_cross = self.norm_x((q1 + hx).squeeze(1))       # (B, d)
            h_ctx = self.ctx_mlp(ctx)                         # (B, d)
            fused = torch.cat([h1[:, -1, :], h_cross, h_ctx], dim=-1)  # (B, 3d)

            gates = F.softmax(self.router(fused), dim=-1)     # (B, 4)
            q_stack = torch.stack([ex(fused) for ex in self.experts], dim=1)  # (B, 4, 6)
            q_pred = torch.sum(gates.unsqueeze(-1) * q_stack, dim=1)          # (B, 6)

            logits7 = torch.cat([
                torch.zeros(len(fused), 1, device=fused.device),
                self.pol_scale * q_pred + self.pol_bias.unsqueeze(0)
            ], dim=-1)  # class 0 = WAIT, 1..6 = (side, style)
            return q_pred, logits7, gates

    model = ContextSwitchMoE(d_1m=X1m_all.shape[1], d_5m=X5m_all.shape[1], d_ctx=Xctx_np.shape[1]).to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=1.5e-3, weight_decay=1e-2)
    BS = 512 if arm == "S" else 2048  # pooled arms have four times the rows: same number of optimiser steps
    EPOCHS = 8
    n_tr = len(gk_tr)
    steps_per_ep = max(1, n_tr // BS)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=EPOCHS * steps_per_ep)

    def make_soft_targets(r_scaled):
        # r_scaled in 50c units: > +0.16 means > +8c above 7c hurdle (+15c raw move!)
        max_r, arg_r = torch.max(r_scaled, dim=-1)
        act_w = torch.clamp((max_r - 0.16) / 1.40, 0.0, 0.90)
        tgt = torch.zeros(len(r_scaled), 7, device=r_scaled.device)
        tgt[:, 0] = 1.0 - act_w
        tgt.scatter_add_(1, (arg_r + 1).unsqueeze(1), act_w.unsqueeze(1))
        return tgt

    @torch.no_grad()
    def eval_split(gk_s, ctx_s, r_s=None):
        model.eval()
        qs, ps, gs = [], [], []
        val_loss = 0.0
        n_b = 0
        for i in range(0, len(gk_s), 4096):
            s1, s5, c_b = gather_batch(gk_s[i:i+4096], ctx_s[i:i+4096])
            qp, lg7, gt = model(s1, s5, c_b)
            pr7 = F.softmax(lg7, dim=-1)
            if r_s is not None:
                rb = r_s[i:i+4096]
                loss_q = F.huber_loss(qp, rb, delta=1.5)
                tgt = make_soft_targets(rb)
                loss_ce = -torch.sum(tgt * F.log_softmax(lg7, dim=-1), dim=-1).mean()
                val_loss += float(loss_q + 0.5 * loss_ce)
                n_b += 1
            qs.append((qp * 50.0).cpu().numpy().astype(np.float16))
            ps.append(pr7[:, 1:].cpu().numpy().astype(np.float16))
            gs.append(gt.cpu().numpy().astype(np.float16))
        return (val_loss / max(n_b, 1)), np.concatenate(qs), np.concatenate(ps), np.concatenate(gs)

    best_vloss = 1e18
    best_state = None
    for ep in range(EPOCHS):
        model.train()
        perm = torch.randperm(n_tr, device=device)
        for i in range(0, n_tr - BS + 1, BS):
            b_idx = perm[i:i+BS]
            s1, s5, c_b = gather_batch(gk_tr[b_idx], ctx_tr[b_idx])
            rb = r_tr_t[b_idx]
            qp, lg7, gt = model(s1, s5, c_b)
            loss_q = F.huber_loss(qp, rb, delta=1.5)
            tgt = make_soft_targets(rb)
            loss_ce = -torch.sum(tgt * F.log_softmax(lg7, dim=-1), dim=-1).mean()
            # Mild load-balance entropy across 4 experts so router stays alive
            g_mean = gt.mean(dim=0)
            loss_lb = torch.sum(g_mean * torch.log(torch.clamp(g_mean, min=1e-6)))
            loss = loss_q + 0.5 * loss_ce + 0.02 * loss_lb
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            sched.step()

        vloss, _, _, _ = eval_split(gk_val, ctx_val, r_val_t)
        if vloss < best_vloss:
            best_vloss = vloss
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}

    if best_state is not None:
        model.load_state_dict({k: v.to(device) for k, v in best_state.items()})

    _, q_val, p_val, g_val = eval_split(gk_va, ctx_va)
    _, q_te, p_te, g_te = eval_split(gk_te, ctx_te)

    return {
        "fold": fid,
        "seed": seed,
        "shuffled": shuffled,
        "arm": arm,
        "best_vloss": round(best_vloss, 5),
        "drift_tr": drift_tr.squeeze(0).tolist(),
        "seconds": round(time.time() - t0, 1),
        "q_val": q_val, "p_val": p_val,
        "q_te": q_te, "p_te": p_te, "g_te": g_te,
    }


@app.local_entrypoint()
def main(smoke: bool = False):
    import numpy as np
    os.makedirs(PRED_DIR, exist_ok=True)
    if smoke:
        jobs = [(FOLDS[3], 999, True, "P")]  # one pooled shuffled run: times a pooled job; its file is not scored
    else:
        jobs = []
        jobs += [(f, s, False, "S") for f in FOLDS for s in range(101, 113)]   # 12 seeds, SPY only
        jobs += [(FOLDS[3], s, True, "S") for s in range(901, 913)]            # 12 shuffled-outcome runs, Fold 4
        jobs += [(f, s, False, "P") for f in FOLDS for s in range(101, 121)]   # 20 seeds, four symbols (primary)
        jobs += [(f, s, False, "E") for f in FOLDS for s in range(101, 109)]   # 8 seeds, + calendar / VIX curve
        jobs += [(f, s, False, "R") for f in FOLDS for s in range(101, 109)]   # 8 seeds, recent 3 years only

    print(f"[A16 Modal] Launching {len(jobs)} A100 jobs...", flush=True)
    for r in train_fold_seed.starmap(jobs, return_exceptions=True):
        if isinstance(r, Exception):
            print("JOB FAILED:", repr(r)[:300], flush=True)
            continue
        tag = f"{r['arm']}_fold{r['fold']}_seed{r['seed']}" + ("_SHUF" if r["shuffled"] else "")
        out_f = os.path.join(PRED_DIR, f"{tag}.npz")
        np.savez_compressed(
            out_f,
            q_val=r["q_val"], p_val=r["p_val"],
            q_te=r["q_te"], p_te=r["p_te"], g_te=r["g_te"],
            drift_tr=np.array(r["drift_tr"], np.float32),
        )
        print(f"  Saved {tag}: vloss={r['best_vloss']:.4f}, time={r['seconds']}s", flush=True)
