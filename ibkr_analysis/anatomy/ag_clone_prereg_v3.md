# PREREG 2026-11-28: Full-Screen Clone + Option Exit Optimisation (v3)

**Clock time at registration:** `2026-11-28 00:30 AEST` (`Australia/Brisbane`, verified via Python `zoneinfo`). Written BEFORE running Part 1 or Part 2 scripts or seeing any results. Research only, laptop local only, prefix `ag_clone_`.

## 1. Strict Data, Hygiene, and Zero Look-Ahead Rules
- **Training/eval labels:**
  - Main set: Replay Desk `m069–m119` (`51` full-screen moments: `21` buy, `23` sell, `7` hold; trade horizons: `25` at `60m`, `14` at `5m`, `4` at `15m`, `1` at `30m`), fields `dir` and `horizon`. Dates/times from `paper_bots\replay_desk_key_v1.json`.
  - Extra training-only set (`+TB` sensitivity run): Teach-back R1 `t000–t029` (`30` moments: `8` buy, `10` sell, `12` hold; field `own`, no horizon), dates/times from `paper_bots\teachback_key_v1_LOCAL_ONLY.json`. Never evaluated as test targets.
  - Check-only (`m000–m068`, `69` pre-`4h/D` moments): NEVER used for training; reported only as a sanity check of the full-51 clone.
  - Forbidden files NEVER opened/imported: `spx_trades_all.csv`, `owner_ibkr_positions_v1.csv`, `owner_real_trades_decompose_v1.csv`, `moomoo_records\`, `trading_strategy_v1.txt`, `STRATEGY_V3_SPX_2026-11-27.md`, `paper_bots\spx_v3_bots.py`, and `agent_blind_trade_MAPPING_do_not_share.json`.
- **Clean SPY bars & causality:** Desk moments use `D:\0dte\market_data\hf_spy_stock_1m_clean.parquet`; Teach-back moments use `moomoo\1m\SPY\*.parquet` (`time_key - 1 min`, passed through `spy_clean_wicks_v1.clean`). Finished `1m/5m/15m/1h` candles must have `end <= t`; forming `4h/D` candles include `1m` bars strictly `m < t`.
- **Option quotes:** `owner_calls_options\extract_quotes_v1.parquet`, matching `price_owner_calls_v1.py` strike/ATM (`t+1`) logic identically (reproducing `owner_calls_priced_v1.csv` on the `36` priced `m069–m119` owner trades to `< 1e-6`). Fill at `ask` at `t+1`; exit at `bid` at `t+1+k` (latest valid quote with `ask > 0` up to `t+1+k`).

---

## 2. PART 1: Two-Stage Clone + Holding-Time Model (LOO on `n=51` Desk Moments)
- **Models:**
  1. `Logit-2Stage` (Primary): Stage 1 Trade/Hold (`15` clarity features, L2=1.0, thresholded at training-fold Desk Hold quantile `~13.7%`), Stage 2 Buy/Sell (`86` features, L2=1.0), Stage 3 Horizon `5/15/30/60` (`16` direction-conditioned features including index-fixed `room_dir`, L2=2.0). Run both `Desk-51` and `Desk-51 + TB-30` (TB used inside Stages 1–2 training folds only).
  2. `kNN-Clone (k=7)`: Inverse-distance weighted `k=7` standardized nearest neighbors for 3-class decision (`Hold` calibrated by distance-weighted probability rank to fold Desk Hold rate) and `k=7` distance-weighted horizon on traded neighbors. Run `Desk-51` and `Desk-51 + TB-30`.
  3. `StumpBoost-2Stage`: 25-round L2-gradient-boosted depth-1 decision stumps (`lr=0.2`, `min_leaf=5`) for Stage 1, Stage 2, and binary `60m` vs `<60m` (refined to `5/15/30` via nearest training neighbor) Stage 3 on `Desk-51`.
- **Baselines:** `Most-Common` (LOO mode), `Random-in-Mix` (analytical expectation + 10,000 draws: exact 3-class `38.9%`, 9-class joint `19.6%` [`509/2601`], Buy vs Sell `50.1%`, Hold-time `41.5%`), and `v1-Refit51` (exact v1 62-input single-stage multinomial `L2=1.0` + 62-input horizon logit).
- **Reported metrics + 10,000-rep bootstrap 90% CIs (seed `20261128`):** (a) Exact 3-class decision (`n=51`), (b) Exact decision + hold (`n=51`, 9 outcomes; also `n=44` 8-outcome trade joint match), (c) Buy vs Sell (`n=44` owner trades), (d) Holding-time bucket (`n=44` owner trades vs `always-60 = 25/44 = 56.8%`), (e) Cohen's kappa (3-class and 9-class).
- **Part 1 PASS Criteria (all 3 required):**
  1. Exact 3-class decision `>= 65.0%` (`>= 34/51` or `66.7%`, wait: `33/51 = 64.7% < 65%`, so `>= 34/51`!).
  2. Exact decision + holding time `>= 2 * Random-in-Mix` (`>= 2 * 19.57% = 39.1%`, i.e. `>= 20/51`).
  3. Holding-time bucket on `n=44` owner trades `> always-60` (`> 25/44 = 56.8%`, i.e. `>= 26/44 = 59.1%`).

---

## 3. PART 2: Pre-Registered 26 Exit Settings & Nested LOO Protocol
Evaluated on ATM option bid/ask (`t+1` entry, max cap `60` min = `t+61`) for:
- **Set (a):** Owner's priced Buy/Sell calls in `m069–m119` (`n=36`).
- **Set (b):** Primary clone's (`Logit-2Stage` Desk-51 LOO) Buy/Sell calls in `m069–m119` that have valid `t+1` option quotes.

**Full Pre-Registered Grid of 26 Exit Settings (all checked at 1m bars `k = 1..60` = `minute t+1+k`, `ret_k = (max(bid,0) - ask0)/ask0 * 100`):**
- **Family 1 — Fixed Time (4):** `F1_fix05` (5m), `F1_fix15` (15m), `F1_fix30` (30m), `F1_fix60` (60m).
- **Family 2 — Option-Bid TP / SL, 60m cap (12):** Exit at first `k <= 60` hitting `ret_k >= TP` or `ret_k <= SL`, else `k=60`:
  - Core `3x3`: `F2_tp20_sl20`, `F2_tp20_sl35`, `F2_tp20_sl50`, `F2_tp40_sl20`, `F2_tp40_sl35`, `F2_tp40_sl50`, `F2_tp80_sl20`, `F2_tp80_sl35`, `F2_tp80_sl50`.
  - Wide tail `3`: `F2_tp120_sl50` (+120%/-50%), `F2_tp150_sl50` (+150%/-50%), `F2_notp_sl50` (no TP / -50% SL).
- **Family 3 — Option-Bid Trailing Give-Back, 60m cap (6):** Once running peak `peak_k = max_{j<=k} ret_j >= X%`, exit at first `k <= 60` where `ret_k <= peak_k * (1 - Y)`:
  - `F3_tr25_40` (+25% / 40% give-back), `F3_tr25_60` (+25% / 60% give-back), `F3_tr40_35` (+40% / 35% give-back), `F3_tr40_50` (+40% / 50% give-back), `F3_tr60_35` (+60% / 35% give-back), `F3_tr60_50` (+60% / 50% give-back).
- **Family 4 — Owner's Clarified Rule, 30m vs 60m (2):**
  - `F4a_claude_v2`: Exact `copy_model_v2_rules.py` logic (`bp[4,5]` vs `bp[0]` OR pre-`t` high/low break in `[t, t+30)` -> 60m, else 30m).
  - `F4b_clarif_fixed`: Index-fixed Clarification 4 + 5 logic (`1m/5m` band beyond `+-0.8` in trade direction AND `D` band opposite sign at `t`, OR any `1m` close in `[t, t+30)` breaks pre-`t` session high/low -> 60m, else 30m).
- **Family 5 — Clone Predicted Hold (1):** `F5_clone_h` — fixed hold equal to Part 1 `Logit-2Stage` LOO predicted horizon (`5/15/30/60`).
- **Family 6 — Underlying Thesis Invalidation (1, AG rule justified prior to data):** `F6_spy_thesis` — SPY options exhibit 1.7–4x lower variance than 0DTE option prints, which spike randomly on spreads/IV bumps. Check *underlying SPY* at `k=15` and `k=30` (finished bars `<= t+k`): exit at `t+1+k` if SPY moved against entry (`sgn*(C_{t+k} - C_t) < 0`) AND `5m` band crossed against (`sgn*5m_band_{t+k} < -0.15`); else hold to `60m`.

**Evaluation & PASS Criteria (Lead for 80-moment SPX Desk / Forward Paper Only):**
- **Nested LOO:** For each trade `i`, select the setting `s*(i)` among the 26 with highest mean return on the remaining `N-1` trades (ties broken by simpler/wider rule index order above) and apply `s*(i)` to trade `i`. Report stitched nested-OOS mean, median, symmetric trim (drop 2 best & 2 worst), and modal chosen rule `s*` alongside the optimistic single in-sample best.
- **Part 2 PASS (all 3 required):**
  1. Nested-OOS mean `>` Owner's own chosen holds (on Set (a)) AND `>` Fixed 60 (`F1_fix60`),
  2. Nested-OOS mean `>` 95th percentile of `10,000` random-direction runs under the same nested/modal exit protocol,
  3. Nested-OOS mean `> 0%` after symmetric trim (drop 2 best & 2 worst trades).
- **Sample-size limit:** `N ≈ 36` has `< 25%` power for a `+10%` edge at `sd ≈ 57%` (`140–200` trades required); any pass is strictly a pre-registered hypothesis for the 80-moment SPX desk.
