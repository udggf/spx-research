# Architecture & Design: Full-Screen Clone + Option Exit (v3)

**Date:** 28 Nov 2026 00:30 AEST | **Target files:** Prefix `ag_clone_` in `D:\0dte\ibkr_analysis\anatomy`

## 1. Why This Design

1. **Train only on full-screen moments (`m069–m119`, `n=51`).** Before `m069`, `4h` and `D` charts were missing on screen, making `m000–m068` unlearnable (`52.2%` LOO vs `55.1%` guessing). Mixing both screens crushed the v1 copy (`55.8%`), whereas `m069–m119` alone already reaches `62.7%`. Teach-back R1 (`t000–t029`, `n=30`) lacks holding times and came after seeing Claude's call (`23/30`), so it is tested strictly as an extra training-only boost (`+TB`) alongside Desk-only (`51`).
2. **Fix v1's "0 Holds" failure with a Two-Stage split.** v1 predicted Hold `0/22` times because a flat linear hyperplane between Buy (`21`) and Sell (`23`) passes straight through Hold (`7`). **Stage 1 (`Trade vs Hold`)** predicts *whether* to act using non-directional setup-clarity cues (stretch across all 6 timeframes, gap magnitude, chop/efficiency ratios, range compression, and Stage-2 directional confidence). To match Desk calibration without collapsing to 0 Holds (and without importing TB's `40%` Hold rate), Stage 1 flags the lowest-clarity `k_hold` training fraction (`round(13.7% * n)` on Desk, or fold's Desk Hold rate). **Stage 2 (`Buy vs Sell`)** then scores direction cleanly on traded examples (`n=44`, or `n=62` with TB).
3. **Stage 3 (`Holding Time: 5 / 15 / 30 / 60`).** Uses `16` direction-conditioned features (`sgn_hat *` higher/lower TF bands and slopes, Clarification 5's **index-fixed** `room_dir` = `1m/5m` stretched with `D` room, Clarification 4 entry breakout, `5m/15m` chop/efficiency, `tod`, `abs_gap`, `conf_dir`). Because `m069–m119` trades are bimodal (`25` at `60m`, `14` at `5m`, `4` at `15m`, `1` at `30m`), Stage 3 learns when short frames have daily room vs when to take quick profits or get out early.

## 2. Inputs (`86` Clean Causal Features — Zero Look-Ahead)

All regular-hours `1m/5m/15m/1h` candles end strictly `<= t`; forming `4h/D` candles use minutes `< t` only. Desk uses `hf_spy_stock_1m_clean.parquet`; Teach-back uses `moomoo 1m` (`time_key - 1 min`, clamped via `spy_clean_wicks_v1.clean`):
- **62 v1 summary numbers:** 6 timeframes × 10 indicators (`band`, `slope`, `rsi6`, `n0s/m/l`, `body`, `uwick`, `lwick`, `mom3`) + `gap` + `tod`.
- **12 compact candle-shape / structure features:** `1m/5m/15m` 12-bar efficiency ratios (`|net move| / sum |bar moves|`), `5m/15m/1h` 3-vs-15 bar range compression, `15m/1h` 3-bar wick asymmetry, multi-TF band alignment (`D/4h/1h` mean minus `1m/5m`), TF band dispersion (`std`), pre-`t` session range position, and `abs_gap`.
- **12 clarified rules:** All 10 from `copy_model_v2_rules.py` **plus** `room_buy` and `room_sell` fixing the index bug in `copy_model_v2_rules.py` line 72 (where `bp[4,5]` (`4h/D`) and `bp[0]` (`1m`) were swapped instead of checking `1m/5m` stretched with `D` room).

## 3. Model Families & Part 2 Honest Exit Search

- **Families compared in LOO (`n=51`):** (1) `Logit-2Stage` (primary L2 logistic cascade), (2) `kNN-Clone` (`k=7` inverse-distance standardized k-NN, non-linear local matcher), (3) `StumpBoost-2Stage` (25-round depth-1 decision stumps, non-linear interaction baseline), vs Baselines (`Most-Common`, `Random-in-Mix`, `v1-Refit51`).
- **Part 2 (Real ATM Options):** Uses `t+1` ask / `t+1+k` bid via `price_owner_calls_v1.py`. Because tight TP/SL failed earlier (`-4%`) and `n=36–40` is far below the `140–200` trades needed at `sd ≈ 57%`, Part 2 searches a small **26-setting** grid weighted toward wide stops/trails plus thesis-invalidation and clarified rules, evaluated strictly by **nested leave-one-out** with a symmetric 2-best / 2-worst trim.
