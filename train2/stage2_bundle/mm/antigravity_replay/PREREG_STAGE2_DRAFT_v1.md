# Stage 2 Draft Preregistration — Minute-by-Minute L1–L9 Learner (`v1`, post-audit revision)

> [!IMPORTANT]
> **DRAFT FOR CLAUDE RE-AUDIT & OWNER WRITTEN APPROVAL BEFORE ANY SCORING.**
> Strictly follows `PREREG_2026-11-22_a100-minute-learner-validation_v1.md` (Purged CPCV 2016–23, `N=8, k=2 -> 28 splits -> 7 paths`). Both `2024–25` lockbox and `2025–26` Massive holdout stay **100% SEALED**.
> Updated to resolve all 5 blocking items + 2 minor items from `AUDIT_2026-11-22_stage2-draft_v1.md`.

---

## 1. Inputs & Causality
- **Features:** The exact **`926` learner columns** (`1,000` audited features from Wave 1A + Wave 2 + Wave 1B + Wave 1B-Extra minus the `74` absolute level / raw volume / day-index columns in `LEARNER_EXCLUDE_LEVEL_COLUMNS_v1.csv`). All 74 remain in the matrix for `MinuteReplayEngine` fills/stops and 9-layer journaling.
- **Fit-time mechanical drop (outcome-free):** Drop any column with `> 40%` NaN (`MAX_NAN_SHARE_FIT = 0.40`) or `std <= 1e-8` strictly within each split's 6 training years.
- **Nested Stage-1 Regime Features:** 3-state `CausalStickyHMM` fit strictly on each split's 6 training years' pre-open row `569` sessions (`L4_vix_prev`, `L4_vix_pct252_prev`, `AFML_rv_ratio_daily_prev`, `AFML_kaufman_er_daily_prev`) and causally forward-filtered (`alpha_t`), appending `[HMM_P0, HMM_P1, HMM_P2, HMM_ENTROPY]` per split.

---

## 2. Frozen Design Constants & Session Rules
All design constants below are **fixed before any Stage-2 result is computed**. Under the owner's rule for unknown numbers, any later search or grid sweep over these constants counts as new trials and must be added to the strict DSR trial ledger:

| Constant | Frozen Value | Role |
|---|---|---|
| `stride` | `5` minutes | Decision cadence (`m = 574, 579, ... <= flat_m - 10`) |
| `horizon` (`H`) | `60` minutes | Triple-Barrier vertical time barrier |
| `k_sl` | `1.0` | Stop-loss distance = `1.0 * H_atr` |
| `k_tp` | `1.5` | Take-profit distance = `1.5 * H_atr` (`1.5:1` R:R) |
| `top_k` | `48` | Top features kept per directional head (inner training folds) |
| `DIR_MARGIN` | `0.04` | Minimum directional probability gap `|p_long - p_short|` |
| `MAX_NAN_SHARE_FIT` | `0.40` | Mechanical training-split NaN drop threshold |
| `STAGE2_THR_GRID` | `(0.52, 0.55, 0.58, 0.62)` | 4-value inner-OOF probability threshold grid (`+4` ledger trials) |

- **Halt guard:** Skip any candidate minute where `B_ffill == 1` at decision minute `m` **OR** at execution minute `m + 1`.
- **Strict `m -> m+1` fill rule:** Any `ENTER` or `EXIT` decided at row `m` close (`asof = m+1`) fills strictly on **bar `m + 1` open** (never bar `m`).
- **Session-aware flat time (strictly intraday — zero overnight gap risk):**
  - Full sessions: flat order queued at `m = 957` (`15:57`) → fills at `m = 958` (`15:58`) open.
  - Scheduled NYSE early closes kept in `MarketWorld`: flat order queued at `m = 777` (`12:57`) → fills at `m = 778` (`12:58`) open. (The other half-days without 1m panel rows are skipped identically in both the labeler and the replay engine.)
- **Position & Risk Rails:** One open position at a time enforced by `MinuteReplayEngine` with fixed `$100k` Layer 6 rails (`size = min(1, 10% / 36d EWMA vol)`, `<= 6%` open risk, `-2%` daily loss block, `>= 15%` DD halves size until `<= 10%`).

---

## 3. Dual Triple-Barrier Net-of-Cost Targets & Exact Replay Parity
For each eligible decision row `m` (day `t`), compute two exact net-of-cost intraday trade outcomes entering strictly at **`bar m + 1` open** (`entry_px = open[m+1]`):
- **Causal Intraday Barrier Scale:** `H_atr = prev_atr14[t] * sqrt(H / 390)` (strictly from day `t - 1`; for `H = 60` min, `H_atr ≈ 0.392 * prev_atr14`).
- **Fill-Anchored Barriers (1-to-1 parity between labels and `MinuteReplayEngine`):**
  - `Stage2MinutePolicy` emits causal **distances** (`stop_dist = k_sl * H_atr`, `target_dist = k_tp * H_atr`) rather than bar-`m` close prices. When `MinuteReplayEngine` fills the queued `MARKET` order at `fill_px = open[m+1]`, the engine anchors:
    - **Long (`+1`):** `stop = fill_px - k_sl * H_atr`, `target = fill_px + k_tp * H_atr`, vertical barrier = `min(m + 1 + H, flat_m)`.
    - **Short (`-1`):** `stop = fill_px + k_sl * H_atr`, `target = fill_px - k_tp * H_atr`, vertical barrier = `min(m + 1 + H, flat_m)`.
- **Barrier Path Resolution (strictly conservative, `j >= m + 1` INCLUDING the entry bar `j = m + 1`):**
  - On **every bar `j >= m + 1`** up to `end_m = min(m + 1 + H, flat_m)` (starting on the **entry bar `j = m + 1`** right after the open fill, in BOTH the labeler and `engine.py` Step 2b!):
    1. **Stop check FIRST:** If `low[j] <= stop` (long) or `high[j] >= stop` (short), assume the stop was hit first (even if target is also inside bar `j`, and including on the entry bar `j = m + 1`!). Stop fills at `min(open[j], stop)` (long) / `max(open[j], stop)` (short) — which on the entry bar `j = m + 1` equals `stop` — plus `$0.01/sh` stop slippage.
    2. **Target check at bar `j` close:** If stop was not hit and `close[j] >= target` (long) / `close[j] <= target` (short), queue a `MARKET` exit filling strictly at `open[j + 1]`.
    3. **Vertical time / session-flat exit:** If neither barrier hit through `j = end_m`, queue a `MARKET` exit at `end_m` close filling strictly at `open[end_m + 1]` (`12:58` on early closes, `15:58` on full sessions).
- **Exact Costs Subtracted:** `$0.009/sh` round-trip commission + `$0.02/sh` round-trip market/stop slippage (`$0.01` entry + `$0.01` exit).
- **Binary Targets:** `y_long = 1` iff `net_ret_long > 0`; `y_short = 1` iff `net_ret_short > 0`.
- **Verified Mechanical Parity:** `--verify-stage2` runs a label-vs-engine parity check on **`1,200` random non-overlapping label events** (`600` Long + `600` Short, explicitly covering entry-bar stops and early closes), asserting 100% identical exit minute, 100% identical exit reason, and `|exit_px_engine - exit_px_label| <= $0.01` on all 1,200 trades.

---

## 4. Dual-Head Nested Model & Owner Hardware Choice (`--hardware`)
Inside each of the **28 nested Purged CPCV splits** (6 training years only; purge overlapping days + embargo `E = 1` session):
1. Compute minute-resolution AFML average uniqueness weights (`avgU`) strictly on the 6 training years' `[t0, t1]` intervals.
2. Inner purged + embargoed year-folds (`E_inner = 1` session) split into **disjoint** halves:
   - **Feature selection (`feat_splits`):** Rank valid columns strictly inside training folds by **LightGBM split-gain importance** (`top_k = 48`; L2 logistic coefficient magnitude fallback only in synthetic laptop verification without LightGBM).
   - **Ensemble weighting, Platt calibration & threshold pick (`cal_splits`):** Compute inner OOF probabilities strictly on disjoint `cal_splits` for inverse-logloss weighting, Platt calibration, and `thr ∈ STAGE2_THR_GRID` selection.
3. **Owner Hardware & Ensemble Choice (MUST be selected in writing BEFORE launch — ZERO silent fallback):**
   - **Option A — `--hardware a100_gpu` (A100 CUDA host):**
     Ensemble = `L2 Logistic Regression` + `LightGBM` (`max_depth=4, num_leaves=15, reg_alpha=2.0, reg_lambda=10.0, colsample_bytree=0.6`) + `PyTorch CUDA Residual MLP` (`LayerNorm + SiLU + Dropout 0.35 + AdamW weight decay 3e-2`, included in inner `cal_splits` OOF and full-train fit). **The runner HARD-STOPS (`RuntimeError`) if PyTorch CUDA is unavailable.**
   - **Option B — `--hardware train2_cpu` (`train2` CPU host, no GPU):**
     Ensemble = `L2 Logistic Regression` + `LightGBM` (CPU ensemble only; **no MLP**).
4. **Action Selection (`LONG / SHORT / CASH`):**
   - `p_best = max(p_long, p_short)`, `side = +1 if p_long >= p_short else -1`.
   - Emit `ENTER(side)` iff `p_best >= thr` **AND** `|p_long - p_short| >= 0.04`; otherwise **`CASH` (`0`)**.

---

## 5. Preregistered Gates, Full Decision Journaling, Diagnostics & Freeze
- **Replay & Full Decision Journaling (Owner Rule):**
  - Stitch all `28` splits into `7` complete `2016–2023` OOS paths via $K_8$ 1-factorization and replay every path in `MinuteReplayEngine` with `record_all_decisions=True` (`$100k` fixed Layer 6 rails).
  - Save **every candidate decision minute across all 7 paths** (`path_id, date, minute, p_long, p_short, thr, action, reason`, reconciling L6 skips & stop-bar exits) to `stage2_all7paths_decisions_v1.parquet`.
  - Save the **full L1–L9 engine journal for Path 0** (every candidate decision minute + every `QUEUE`/`ENTER`/`EXIT`/`SKIP` populated with real `L1_*`–`L4_*` matrix snapshots via `StridedMatrixSnapshotProvider`) to `stage2_path0_journal_L1_L9_v1.parquet`.
- **Gate 1 (Paths + Joint Holm–Bonferroni `m = 3`):**
  - `>= 5/7` paths with `mean net per trade > 0`, **AND**
  - Pooled per-day mean across 7 paths one-sided `p` passing **Holm–Bonferroni at `alpha = 0.05` across the joint family `m = 3` = `{Stage-1 B, Stage-1 E, Stage-2}`**, reading Stage 1's exact p-values directly from `--stage1-summary` (`stage1_filter_summary_v1.json`).
- **Gate 2 (Matched 8k Random Entry-Minute Benchmark):**
  - Beat **`>= 90%`** of `8,000` random entry-minute runs matching exact trade count per year AND exact long/short direction mix, replayed through exact single-position + `$100k` Layer 6 rails.
- **Gate 3 (Bootstrap):**
  - `2,500`-resample bootstrap of pooled OOS daily P&L: `P(total < 0) < 5%`.
- **Diagnostics:** `CSCV PBO`, strict-ledger `DSR` (`N = 428,546 + 8 (Stage 1) + 4 (Stage 2) = 428,558`), `HHI` (+/- days), total ex-2-best days, Carver cost speed (`flag > 0.13`), `2020-12-31` truncation look-ahead check, first 10 trades (Path 0), Path 0 & all-7-paths blotters.
- **Freeze:** Refit once on all of `2016–23` with frozen settings, save bundle + JSON settings (including exact `hardware` & `ensemble_members`) + SHA-256 hash. Lockbox `2024–25` and Massive holdout stay **SEALED** unless Stage 2 passes all 3 gates AND the owner gives explicit written authorization to open them once.

---

## Owner Sign-Off Checklist (Required Before Launch)
1. Approve this revised `PREREG_STAGE2_DRAFT_v1.md` (including Holm `m = 3` and frozen design constants).
2. Choose hardware: **Option A (`--hardware a100_gpu`)** or **Option B (`--hardware train2_cpu`)**.
3. Give the launch word after Claude's re-audit passes.
