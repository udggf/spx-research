# PREREG 2026-11-28: Replication of Clarifications 5–7 & Multi-Branch Plan Bot (v1)

**Clock time at registration:** `2026-11-28 21:14 AEST` (`Australia/Brisbane`, verified via Python `zoneinfo`). Written BEFORE running any Task 3 computation or reading Claude's result files (`bot_rerun_clarif5_7_v1.out` / `.csv`). Research only, laptop local only, prefix `ag_bot_`.

## 1. Data, Hygiene, and Zero Look-Ahead Rules
- **Samples (full-screen only; NEVER show or evaluate `s045–s079`):**
  - **Main sample:** SPX desk `s000–s044` (`45` moments: `19` buy, `17` hold, `9` sell; `45/45` have SPXW quotes in `owner_calls_options\extract_quotes_spxdesk_v1.parquet`; `28` trades total, `26` unedited).
  - **Edited-after-outcome sensitivity set:** `s014, s016, s022, s024, s040, s041` (`6` moments: `2` buy, `4` hold). Every key metric is reported **with** (`n=45` / pooled `96`) and **without** (`n=39` / pooled `90`) these 6 moments.
  - **Secondary full-screen sample:** Replay Desk `m069–m119` (`51` moments: `21` buy, `23` sell, `7` hold; `43` quoted in `owner_calls_options\extract_quotes_v2.parquet`, `36` trades).
  - **Training-only optional check:** Teach-back R1 `t000–t029` (`30` moments, `own` + notes), never evaluated as test targets.
- **Forbidden files NEVER opened:** `spx_trades_all.csv`, `owner_ibkr_positions_v1.csv`, `owner_real_trades_decompose_v1.csv`, `moomoo_records\`, `trading_strategy_v1.txt`, `STRATEGY_V3_SPX_2026-11-27.md`, `paper_bots\spx_v3_bots.py`, `agent_blind_trade_MAPPING_do_not_share.json`. Claude's `bot_rerun_clarif5_7_v1.out` / `.csv` will NOT be opened until all `ag_bot_*.py` outputs are saved.
- **Unified clean 1m SPY candles:** Exact top-of-`candle_shape_copy_v1.py` logic (`hf_spy_stock_1m_clean.parquet` before `2018-11-20`; `moomoo\1m\SPY\*.parquet` with `time_key - 1 min` clamped via `spy_clean_wicks_v1.clean` from `2018-11-20` onward; regular hours `570..959`, full days `size >= 385`).
- **Strict causality:** Decision at minute `t` sees finished `1m/5m/15m/1h` candles ending `<= t` (`1m` start `m < t`) and forming `4h/D` candles using `m < t` only. Option fill is ATM at `t+1` ask (`price_owner_calls_v1.py` parity logic for SPX/SPXW; `s0` for SPY). Any dynamic exit triggered by a confirming candle finishing at minute `m_end` exits at the first quote minute after it finishes (`m_end + 1`, clamped `>= t+2`, capped at `t + 1 + cap`, using latest valid quote `ask > 0` `<= exit_min`, bid `max(bid, 0)`).

---

## 2. Part 1: Independent Replication of Claude's Tests 1–4 (+ 2 Exit Variants)
Implemented strictly from the written rules in `PREREG_2026-11-28_bot-rerun-clarif5-7_v1.md`:
- **Claude Note Rule:** Case-insensitive substring match on `note` for: `["wait", "confirm", "also hold", "can hold", "could hold", "or hold", "maybe hold", "hold is reasonable", "hold as well", "no clear sign", "unclear", "hard to say", "not sure", "??"]`. Buy/Sell matching = `CONDITIONAL`.
- **Test 1 (Reversal Exit):** Watch finished `1m` bars `m >= t`. For Buy (mirror Sell): `(a)` `1m` close crosses below `1m` 20-bar middle (`c[m-1] > mid[m-1]` and `c[m] < mid[m]`) AND next bar stays below (`c[m+1] < mid[m+1]`), OR `(b)` forming `1h` bar (9:30 buckets, up to `m`) is down (`c < h_open`) with running high `>=` highest of last 20 hourly highs. Report caps `60m` (main), `120m`, and `15:55` (`955`), median minutes held, share out in `<= 5m`, plus **two pre-registered sensitivity variants**:
  - `Rev1m_AfterProfit`: `1m` middle-line cross only arms after SPY moves `>= +0.05%` in trade's favour (or `>= 5m` elapsed); `1h` flip always active; cap `60m`.
  - `Rev5m_Mid`: Finished `5m` bar closes across `5m` 20-bar middle line against trade OR `1h` flip; cap `60m`.
- **Test 2 (1m Confirmation Entry):** On `CONDITIONAL` Buy (mirror Sell), enter on first finished `1m` bar in `[t, t+15)` closing `> prev_high` AND `> 1m_mid`; fill at next quote minute, then reversal exit capped `60m` from entry; unconfirmed = `0%`.
- **Test 3 (Copy Bot LOO `n=96`):** v1 `62` + `10` clarified-rule inputs (`L2=0.2` and `L2=1.0`), 3-class LOO `(i)` as clicked vs `(ii)` note-adjusted (`CONDITIONAL -> Hold`), Cohen's kappa for both.
- **Test 4 (Bot Money):** LOO Buy/Sell calls from `(ii)` priced with reversal exit vs fixed `60m`.

---

## 3. Part 2: Multi-Branch Plan Bot (Clarification 6)

### 3A. Written, Pre-Registered Note-Parsing Rule (`(dir, horizon, note) -> (side, entry_mode, exit_plan)`)
Applied identically to all `96` full-screen moments (`s000–s044` + `m069–m119`), case-insensitive:
1. **`side` (`buy` / `sell` / `wait` — notes outrank button):**
   - If `note` contains `"for now will sell"` -> `side = "sell"`.
   - Else if `dir == "hold"` AND `note` contains any of `["would buy", "buy 60m", "buy 30m", "can enter buy"]` -> `side = "buy"`.
   - Else if `dir == "hold"` AND `note` contains any of `["would sell", "sell 60m", "sell 30m", "would put"]` -> `side = "sell"`.
   - Else `side = "wait"` if `dir == "hold"` else `dir`.
2. **`entry_mode` (`now` / `confirm_1m` / `wait`):**
   - If `side == "wait"` -> `"wait"`.
   - Else if `note` contains any of: `["wait", "confirm", "also hold", "alsp hold", "can hold", "could hold", "or hold", "maybe hold", "hold is reasonable", "hold as well", "no clear sign", "hard to say", "not sure", "??", "key is see", "to see if 1m"]` -> `"confirm_1m"` (with trigger subtype `break_hl` if `note` mentions `["higher high", "breaj previous high", "break previous high", "break previous low", "breaking high", "break lower", "break above", "break down"]`, else `reclaim_mid`).
   - Else -> `"now"`.
3. **`exit_plan` (`rev_tight` / `rev_room` / `wait`):**
   - If `side == "wait"` -> `"wait"`.
   - Else if `horizon in (5, 15)` OR `note` contains any of `["30m for now", "30m hold", "sell 30m", "sell on 30m", "30m low", "5m to be safe", "may correct", "may retrace"]` -> `"rev_tight"`.
   - Else (`horizon == 60`, or `30` without tight cue when note says `"extend"`/`"keep holding"`) -> `"rev_room"` (note: if `horizon == 30` and no explicit room phrase `"give it time"` / `"keep holding"` / `"60m"`, classify as `"rev_tight"` so `30m` scalps stay tight).

### 3B. Inputs & Model Families (LOO on `96` Pooled, Reported Pooled / SPX-45 / Unedited-90 & 39)
- **78 Causal Inputs:** `62` v1 summary + `12` clarified rules (`10` from `copy_model_v2_rules` + index-fixed `room_buy`, `room_sell`) + `4` structure inputs (`eff_5m`, `eff_15m`, `tf_disp`, `abs_gap`).
- **3 Model Families Compared:**
  1. **`kNN-Plan` (`k=5`, inverse-distance standardized L2):** Retrieves the 5 nearest full-screen historical moments (LOO) and outputs weighted votes for `side`, `entry_mode` (among traded neighbors), and `exit_plan` (among traded neighbors), plus interpretable top-5 neighbor IDs.
  2. **`Logit-Plan` (`L2=1.0`):** 3-class L2 logistic for `side`; conditional L2 binary logistic (`L2=1.5`) for `entry_mode` (`confirm_1m` vs `now`) on setup-clarity cues; conditional L2 binary logistic (`L2=1.5`) for `exit_plan` (`rev_room` vs `rev_tight`) on direction-signed room/trend cues.
  3. **`StumpBoost-Plan` (20 rounds depth-1 boosted stumps, `lr=0.2`, `min_leaf=6`):** One-vs-rest for `side`, binary boosted stumps for `entry_mode` and `exit_plan`.
- **Agreement Metrics (Part-by-Part with 10,000-rep Bootstrap 90% CIs, seed `20261128`):**
  - `side` accuracy & Cohen's kappa (`buy/sell/wait`),
  - `entry_mode` accuracy & kappa (`now/confirm_1m/wait` on all `96`, plus conditional `now` vs `confirm_1m` on traded moments),
  - `exit_plan` accuracy & kappa (`rev_tight/rev_room/wait` on all `96`, plus conditional on traded moments),
  - Full 3-part exact plan match (`side` AND `entry_mode` AND `exit_plan`), vs Majority & Random-in-Mix baselines.

### 3C. Executable Plan-Execution Grid (8 Variants, Nested LOO on Real Option Quotes)
Evaluated on ATM SPXW/SPY options (`t+1` entry, max cap `60m`) for (a) Owner's parsed plans, (b) `kNN-Plan` LOO plans, and (c) `Logit-Plan` LOO plans:
1. `P1_direct_fix60`: Enter `side` at `t+1`, exit at `60m`.
2. `P2_direct_rev1m`: Enter `side` at `t+1`, exit on Claude `1m` mid-line cross (2 closes) or `1h` flip, cap `60m`.
3. `P3_direct_rev1m_profit`: Enter `side` at `t+1`, exit on `1m` mid-line cross after `+0.05%` SPY profit or `>= 5m` held, or `1h` flip, cap `60m`.
4. `P4_direct_rev5m`: Enter `side` at `t+1`, exit on finished `5m` mid-line cross against trade or `1h` flip, cap `60m`.
5. `P5_branch_rev1m_5m`: If `confirm_1m`, wait `<= 15m` for `1m` confirmation (`break_hl`: close beyond prior 1m H/L; `reclaim_mid`: close across 1m mid + right-color body; skip if unconfirmed = `0%`); exit `rev_tight -> Rev1m_AfterProfit`, `rev_room -> Rev5m_Mid`, cap `60m`.
6. `P6_branch_rev5m_fix60`: Same conditional `1m` entry branch; exit `rev_tight -> Rev5m_Mid`, `rev_room -> 60m` (or `1h` flip).
7. `P7_branch_2rej`: Same conditional `1m` entry branch; exit `rev_tight` on **2 consecutive `1m` rejection bars** against trade (after `>= 5m`), `rev_room -> Rev5m_Mid`, cap `60m`.
8. `P8_branch_clarif4b`: Same conditional `1m` entry branch; exit via Task 2's index-fixed `F4b_clarif_fixed` (`30m` vs `60m`).

- **Nested LOO & Pass Gate (Lead for `s045–s079` only):** For each priced trade `i`, pick the variant `p*(i)` maximizing mean return on the other `N-1` trades (skipped trades counted as `0%`, reported alongside traded-only mean), apply to `i`, compare stitched nested-OOS mean against: (1) Owner's own calls/holds, (2) Fixed `60m`, (3) `95th` percentile of `10,000` random-direction runs under the same plan, and (4) `> 0%` after symmetric 2-best/2-worst trim.

## 4. Pre-Registered Freeze Target for Fresh OOS Set `s045–s079` (35 Moments)
Before the owner answers `s045–s079`, `ag_bot_results_v1.md` will freeze **one** Plan Bot family + **one** execution rule to score cleanly on `s045–s079` with zero peeking (`pass` hypothesis on `s045–s079`: side kappa `>= 0.25`, mean option return `> 0%` and `> fixed 60` after symmetric trim).


---

# ADDENDUM v2 PREREG (2026-11-28 21:37 AEST): Clarifications 8 & 9 + 18 Must-Have Plan Bot

**Clock time at registration:** `2026-11-28 21:37 AEST` (`Australia/Brisbane`, verified via Python `zoneinfo`). Written BEFORE running `ag_bot_addendum_v2.py`. Incorporates `PROMPT_ANTIGRAVITY_2026-11-28_bot-rerun-plans_v1_ADDENDUM.md` (Clarifications 8 & 9, 8 must-haves, `<= 20` inputs, nested LOO inside the 96 moments, never showing `s045–s079`).

## A1. Exact 18 Must-Have Causal Inputs (`<= 20`, Zero Look-Ahead)
Built strictly from unified clean 1m SPY (`< t` for `1m/5m/15m/1h` finished bars; forming `D/4h/1h` `< t` only):
- **Must-Have 1 — `D/4h/1h` Candle SHAPE (Clarification 9, primary) + Band (secondary) [8 inputs]:**
  1. `D_body`: forming Daily `(c - o) / range` (pushing up vs down)
  2. `D_tail_asym`: forming Daily `(lwick - uwick) / range` (long lower tail `+` vs long upper tail `-`)
  3. `4h_body`: forming 4h `(c - o) / range`
  4. `4h_tail_asym`: forming 4h `(lwick - uwick) / range`
  5. `1h_body`: forming 1h `(c - o) / range`
  6. `1h_tail_asym`: forming 1h `(lwick - uwick) / range`
  7. `htf_band`: `0.5 * (4h_band + D_band)` (mean-reversion context)
  8. `htf_slope`: `0.5 * (4h_slope + D_slope)`
- **Must-Have 2 — `1m/5m` Bollinger Middle Line [2 inputs]:**
  9. `m1_band`: finished `1m` Bollinger band position
  10. `m5_mid_state`: `(fail_mid_up - fail_mid_dn) + clip(m5_band, -1, 1)`
- **Must-Have 3 — Confirming `1m/5m` Candle [2 inputs]:**
  11. `m1_body`: last finished `1m` `(c - o) / range`
  12. `m5_body_tail`: last finished `5m` `(c - o)/range + 0.5*(lwick - uwick)/range`
- **Must-Have 4 — Earlier High / Low Broken or Holding [1 input]:**
  13. `brk_net`: `clip(brk_hi, -2, 2) - clip(brk_lo, -2, 2)`
- **Must-Have 5 — Not Chasing a Stretch [1 input]:**
  14. `stretch_net`: `(n_up_str - n_dn_str) / 6.0`
- **Must-Have 6 — `1h` Flip from High / Low [1 input]:**
  15. `flip_1h`: `flip_up_1h - flip_dn_1h`
- **Must-Have 7 — Gap / Open [2 inputs]:**
  16. `gap`: today's open vs yesterday's close (`%`)
  17. `abs_gap`: `|gap|` (gap-open Wait cue)
- **Must-Have 8 — Clear Trend or Wait [1 input]:**
  18. `eff_15m`: 12-bar Kaufman efficiency ratio on `15m` (clear trend vs sideways chop)

**Ultra-minimal 8-input Shape+Color subset (Claude's #1 test):** `[D_body, D_tail_asym, 4h_body, 4h_tail_asym, gap, m1_body, m5_body_tail, m1_band]`.

## A2. Models Compared by Strict Nested LOO Inside `n=96` (As-Clicked `dir` & Parsed 3-Part Plan)
1. **`kNN-ShapeColor` (8 inputs):** Inverse-distance standardized k-NN; nested LOO chooses `k in {5, 7, 9}`.
2. **`kNN-MustHave` (18 inputs):** Inverse-distance standardized k-NN; nested LOO chooses `k in {5, 7, 9}` (also `+TB 30` check).
3. **`Logit-MustHave` (18 inputs):** Balanced-prior 3-class L2 logistic (`L2 in {0.5, 1.5, 4.0}` chosen by nested LOO, preventing the `74/96` buy collapse seen in `must_haves_bot_v1`).
4. **`Hybrid-MustHave` (18 inputs):** 50/50 average of `kNN-MustHave` and `Logit-MustHave` probabilities.

## A3. Clarification 8 Plan Branches (Entry + Other-TF Exit, 5 Variants, Nested LOO on Real Options)
- **No-Chase Entry Branch (not a hard gate!):** If predicted side is `Buy` and `max(1m_band, 5m_band) >= +0.8` (mirror `<= -0.8` for `Sell`), branch to `wait_pullback`: watch finished `1m` bars up to `20m` for pullback (`1m_low <= 1m_mid` or `1m_band < 0.5`; mirror Sell), THEN enter on the first subsequent confirming `1m` candle (`c > o` and `c > 1m_mid`; mirror Sell). Unconfirmed in `20m` = skipped (`0%`).
- **5 Pre-Registered Exit / Plan Execution Variants (`NaN bid = \$0.00`, cap `60m`; also report `120m` cap for `E2`):**
  1. `E1_fix60`: Immediate `t+1` entry, fixed `60m` exit (benchmark).
  2. `E2_5m2_1h`: Immediate entry; hold through `1m` stretch; exit ONLY on **`5m` lost middle line & failed to recover** (2 consecutive finished `5m` closes on wrong side of `5m` 20-bar middle after being on right side) **OR `1h` candle flip** from 20h extreme, cap `60m`.
  3. `E3_5m2_1h_3rej`: Same as `E2_5m2_1h` **OR `3` consecutive `1m` rejections** against trade (3 straight `1m` bars closing against trade or opposing wick `> 45%` of range, after `>= 5m`), cap `60m`.
  4. `E4_nochase_5m2_1h`: No-chase pullback entry branch + `E2_5m2_1h` exit, cap `60m`.
  5. `E5_nochase_5m2_1h_3rej`: No-chase pullback entry branch + `E3_5m2_1h_3rej` exit, cap `60m`.

## A4. Fresh Out-of-Sample Pass Bars on `s045–s079` (`35` Unanswered Moments)
- Agreement: `kappa >= +0.338` against his clicks, plus per-part plan agreement (`side`, `entry_branch`, `exit_branch`).
- Money: Real SPXW quotes (`extract_quotes_spxdesk_v1.parquet`, `NaN bid = \$0.00`), against his own calls, fixed `60m`, and `10,000` random-direction runs.
- Anonymous count of clear `D / 4h` shapes in `s045–s079` reported (`X / 35`) without revealing any individual moment.


---

# FINAL FREEZE FOR FRESH OUT-OF-SAMPLE TEST `s045–s079` (`35` Moments)

**Frozen at:** `2026-11-28 21:42:29 AEST` (`Australia/Brisbane`). Zero tuning allowed after this timestamp; `s045–s079` answers have NOT been inspected or shown to the owner. Ready-to-run scorer: [ag_bot_score_s045_v2.py](file:///D:/0dte/ibkr_analysis/anatomy/ag_bot_score_s045_v2.py).

- **Training Set (fixed, `120` rows):** `90` unedited full-screen moments (`m069–m119` [`51`] + `s000–s044` excluding the 6 edited moments `s014, s016, s022, s024, s040, s041` [`39`]) + `30` Teach-back R1 moments (`t000–t029`, `own`).
- **Frozen Inputs (`18` Must-Have causal inputs, zero look-ahead):** Exact `MUST18_COLS` defined in Section A1 (`D_body, D_tail_asym, 4h_body, 4h_tail_asym, 1h_body, 1h_tail_asym, htf_band, htf_slope, m1_band, m5_mid_state, m1_body, m5_body_tail, brk_net, stretch_net, flip_1h, gap, abs_gap, eff_15m`), standardized using training-set mean and SD only.
- **Frozen Primary Plan Bot (`Hybrid-MustHave 18+TB`):**
  - `side` (`buy / hold / sell`): `argmax` of `0.5 * P_kNN(k=5, inverse-distance) + 0.5 * P_Logit(L2=1.5, sqrt-balanced)` (also logs top-5 nearest training moments and their notes for transparency).
  - `entry_branch` (Clarification 8 no-chase branch, not a hard gate): If `side in {buy, sell}` and `1m/5m` stretched (`max(1m_band, 5m_band) >= +0.8` for Buy; `min <= -0.8` for Sell), wait `<= 20m` for pullback (`1m_low <= 1m_mid` or `1m_band < 0.5`; mirror Sell) + confirming `1m` close (`c > o` and `c > 1m_mid`; mirror Sell); else enter immediately at `t+1` ask.
  - `exit_branch` (Clarifications 5 + 8 other-TF exit): Hold through `1m` stretch; exit on **`E2_5m2_1h`** (`5m` loses its 20-bar middle line for 2 straight finished `5m` closes after being on right side **OR** forming `1h` candle flips against trade from 20h extreme, cap `60m`, `NaN bid = \$0.00`). Report `E4_nochase_5m2_1h` (full branch) alongside direct `E2_5m2_1h` and `E1_fix60`.
- **Secondary Pre-Registered Benchmark (money check only):** `kNN-ShapeColor (8 in, k=9)` trained on the `90` unedited full-screen moments + `E1_fix60` / `E2_5m2_1h` (since it reached `+8.72%` / `+11.22%` on unedited options despite lower kappa).
- **Pre-Registered Pass Bars on `s045–s079` (`n=35`):**
  1. **Agreement:** `Hybrid-MustHave (18+TB)` 3-class `kappa >= +0.338` against the owner's clicks (plus part-by-part `side`, `entry_branch`, `exit_branch` agreement & kappa).
  2. **Money (SPXW `extract_quotes_spxdesk_v1.parquet`, `NaN bid = \$0.00`):** Mean return `> 0%`, `> Fixed 60`, `> 0%` after symmetric 2-best/2-worst trim, and `> 95th` percentile of `10,000` random-direction runs (and reported alongside owner's own calls).
  3. **Sample-size honesty:** `35` moments (`~20–28` trades) is strictly a fresh out-of-sample gate toward `140–200` trades, not live-money proof.
