# Stage 2 PREREG - Amendment 1: hardware option "train2_cpu_mlp" (22 Nov 2026, before any Stage 2 result)
Owner's decision, answering "Which should Stage 2 run?": **"CPU with network (Recommended)"**. It amends
`antigravity_replay\PREREG_STAGE2_DRAFT_v1.md` (approved as written; SHA-256 prefix 922459661f623104) by adding a third hardware
option. Nothing else changes.

## New option C - `--hardware train2_cpu_mlp`
**The ensemble is identical to Option A (`a100_gpu`):** L2 logistic regression + LightGBM + the same residual MLP.
- **Network:** 48 -> 128 (LayerNorm, SiLU, Dropout 0.35) + one residual block + head.
- **Training:** AdamW lr 1e-3, weight decay 3e-2, 18 epochs, batch 2,048, BCE weighted by uniqueness, seed = split seed.
- **The only difference:** the network trains on the CPU (all cores) instead of CUDA.
  - The member is named `cpu_resmlp` instead of `a100_cuda_resmlp`, so the frozen settings record where it trained.
  - Floating-point details can differ slightly from a GPU; the model family, data, design constants, CPCV, nesting, gates, Holm
    m = 3 and the ledger (+4 trials) are unchanged.
- **Guard:** the run stops if PyTorch is missing. Nothing is dropped silently.

## Environment and timing
- **train2 `~/mm/venv`:** the pinned versions (numpy 2.5.5, pandas 3.1.1, pyarrow 26.0.1, scipy 1.18.1, lightgbm 4.7.0,
  scikit-learn 1.9.1) plus torch 2.14.1+cpu, from the official PyTorch CPU index.
- **Timing:** one full-size network fit (105,000 x 48, 18 epochs) took 85 s. About 8 network fits per split, so the full run
  takes about 5.5-6 h.

## Checks before launch
- `--verify-stage2 --hardware train2_cpu_mlp` on train2: all 7 checks plus the new 5b PASS.
- Code: `PATCH2_DIFF_2026-11-22_v1.diff`; runner SHA-256 prefix 3c9531625bd902a6; engine 585bb2d7743260cd (PATCH1).
- Antigravity reviews PATCH1 + PATCH2 before the launch (owner: "let antigravity do a review").
