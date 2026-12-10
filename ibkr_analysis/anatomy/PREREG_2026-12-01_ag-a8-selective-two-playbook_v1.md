# PREREG Cycle A8: Owner-Tailored Two-Playbook Selective Model (`TP3-Selective`, v1)

Filed **1 Dec 2026 22:18 AEST** (clock-read), **before** any Cycle A8 code is written or run.
Assigned directly by the owner (*"I hand you the more important task: revisit that model we mentioned [80%]. Design the model fast"*).
**Privacy & Compute:** Laptop CPU only (`< 30 s` runtime; zero GPU use). Reads owner records locally only; prints and logs **totals only** (zero individual trades). Never opens `trading_strategy_v1.txt`, `STRATEGY_V3_SPX_2026-11-27.md`, `paper_bots\spx_v3_bots.py`, or `s045-s079`.

---

## 1. Nearest Earlier Tests & Why This Differs (Solving Both TP2 and Cycle 28's Ceiling)
- **Nearest earlier tests:**
  1. `TP2` (`PREREG_2026-11-29_two-part-bot-tp2_v1.md`, `bot_tp2_two_part_v1.py`: side AUC `0.480`, timing AUC `0.482`);
  2. `must_haves_bot_v1` (`PREREG_2026-11-28_must-haves-bot_v1.md`: fired Buy/Sell on `95/96` moments, kappa `+0.206`);
  3. `MB1 / MB1.1` (`629,856` rigid `AND` cutoffs: `-0.023%` on 2025–26);
  4. `Cycle 28` (`cycle28_owner_entries_exit_v2.py`: all `633` entries pooled = `~6c` SPY / `-0.2%` on `E3`, **but** `owner_real_trades_decompose_v3.out` + Cycle 28 line 1403 revealed that `IBKR` had `-5.4c` / `-$28,007` noise while **`moomoo` US-hours (`n = 557`) averaged `+0.025%` = `+17.0 cents` of SPY at the owner's actual exits (`+$16,301` total, `+$25,542` on quick `<15m` trades, `+$9,264` first lot vs `-$1,439` under rigid `E3`), and shuffling his holding times across trades cut `+17.0c` in half to `+8.8c` (`94%` percentile)**).
- **Why cloning *all* clicks hit a 6-cent ceiling — and how A8 fixes all 4 flaws at once:**
  1. **Two-Playbook Non-Linear Architecture (fixes linear XOR cancellation):** Replaces flat L2 logistic regression (`Z @ w + b`) with two explicit regime-routed shallow interaction-tree heads (**Head R: Multi-TF Stretched Reversal** vs **Head T: HTF Trend Pullback**, `HistGradientBoostingClassifier`, `max_depth=3`, `min_samples_leaf=25`, `l2_regularization=5.0`) + an unfitted **Hard Wait Pre-Gate** from Clarifications 1, 3, 8, 10, 11.
  2. **Short-Sequence Transition + Forming-HTF-Candle Features (fixes bar-`[-1]` snapshot blindness):** `28` strictly causal features encoding the **3–10 bar micro-story** (`flush depth -> rejection wick -> stopped lower lows -> 1m/5m middle-line reclaim -> solid vs star body`) plus **forming `4h / Daily` candle shape** (`open-to-now push`, `tail-to-range`, `1h flip`, `1h/4h NEW0` pit/peak, `significant 15m/1h swing levels`).
  3. **Selective A-Game Teacher Labels + Full-Session Wait Base Rate (fixes the 6c ceiling & 59%–75% fake action rate):**
     - Drops `IBKR` entries completely. Uses **`moomoo` US-hours entries + pre-cutoff desk calls** (converting conditional-note clicks like *"waiting for confirmation"* to `Wait` per Clarif. 7).
     - **De-tilt teacher filter (TRAIN only):** Excludes rapid `< 15m` chop/loss-chasing repeat clicks and weights clean A-game setups (`w = 2.0` when initial 5–15m excursion worked; `w = 0.0` = Wait when an impulse click went straight underwater without +3c excursion). At TEST/VAL time, zero future info is ever read.
     - **True Session Wait Base Rate (~1.5%–2%):** Trains against full-day `5m` grid minutes (`09:45–15:30` NY) across **all** TRAIN days (including 100% of zero-trade days and midday chop hours), up-weighting **near-miss fakeout Waits** (stretched HTF or single green 1m bounce in a downtrend where the owner was active that day and held back).
  4. **State-Dependent Exit Matched to Clarifications 4, 5 & 8 (fixes why `moomoo` actual made `+$9,264` while rigid `E3` lost `-$1,439`):**
     - **5m follow-through check:** if at `+5m` price has neither moved `>= 0.25 ATR_1m` in favor nor held the `1m` 20MA, scratch at `+6m` bid.
     - **Runner vs Scalp switch (Clarif. 4 & 8):** if `5m` stretches in favor (`|5m_band| >= 0.8`) while `Daily` has room (`D_band * side < +0.5`) or breaks the prior intraday pivot high/low, hold up to `45m` cap until armed `1m` 20MA failure (`+1m` bid) or `1h` candle flip; else `15m` / armed-reversal exit (`+1m` bid). Reported side-by-side with fixed `15m` and Cycle 28 `E3`.

---

## 2. Exact Splits & Zero-Leakage Protocol
- **Chronological 3-way split by calendar date (all regular US hours `09:45–15:30` NY):**
  - **TRAIN (`2024-08-01 .. 2025-07-31`):** Fit Head R, Head T, feature scalers, and nested day-block CV calibration. Pre-cutoff Replay/SPX(`s000–s044`)/Teach-back desk labels dated `< 2025-08-01` included (`s045–s079` NEVER opened).
  - **VALIDATION / YARDSTICK GATE (`2025-08-01 .. 2025-11-30`):** Tunes **at most one** top-quantile firing rate (`1.5` vs `2.5` trades/day) and checks whether **Head R + Head T** (or a single head alone) clears **SPY lean `>= +8.0 cents` (`+1m` entry delay)**. **Hard stop rule:** if Validation SPY lean is `< +5.7 cents` (all-in option break-even), **STOP — 2026 Holdout stays unread and A8 is closed.**
  - **SEALED HOLDOUT (`2025-12-01 .. 2026-10-30`, ~230 trading days):** Scored **ONCE** only if Validation passes.

---

## 3. Expected `t` & Pre-Registered Pass Bars (on Sealed Holdout)
- **Expected `t` (written first):** At `~2.0` trades/day across `~230` holdout days (`N ≈ 460` trades), per-trade SPY 15–30m swing is `~95 cents` (`SE ≈ 5.0 cents` day-clustered) and option swing is `~35%` of premium (`SE ≈ 1.9%`). If the selective model captures the owner's `moomoo` A-game lean (`+15` to `+17 cents` SPY, `~+5%` net option return), expected `t` is **`+3.0` to `+3.4` on SPY** and **`+2.4` to `+2.7` on real option quotes**.
- **PASS requires ALL 4 on the Holdout (`2025-12-01 .. 2026-10-30`):**
  1. **SPY Yardstick (`+1m` entry delay):** Mean signed move **`>= +12.0 cents`** at `$680` with day-clustered **`t >= 2.5`**, beating `>= 95%` of `2,000` random-timing draws on the same days;
  2. **Real Option Quotes (SPXW `cbbo-1m` + SPY chain, `ask` in `+1m`, `bid` out `+1m`, `missing bid = $0`, `$2.60` SPX / `$1.40` SPY commission):** Mean net return **`> 0`** with day-clustered **`t >= 2.0`**;
  3. **Robustness:** Positive **without the best 5 days** AND positive in **both chronological halves** of the holdout;
  4. **Selectivity check (descriptive alongside):** On holdout days where the owner traded `moomoo`, `P(Act)` PR-AUC `>= 1.5x` chance (vs `TP2`'s `0.99x`).


---

## 4. Amendment v1.1 (1 Dec 2026 22:38 AEST — Raw Replay Zip Discoveries & `train2`-First Execution, Logged BEFORE Model Build)
Inspection of `OWNER_RAW_REPLAY_FILES_2026-12-01_LOCAL_ONLY.zip` (before any model code was written) revealed four critical facts omitted by earlier scripts:
1. **`playback_db_LOCAL_ONLY` (`53` clean sessions after honoring `13` `excluded: true` flags; `9,504` minutes watched, `130` trades, `1.37%/min` rate):** `60.0%` win, **`+32.2c` SPY/trade** (`1st` trade of session `n=47`: **`70.2%` win, `+71.9c` SPY** vs `2nd+` `n=83`: `+9.8c`); by hold time: `0–9m` `-18.1c`, `10–24m` `+19.0c`, **`25–59m` `+105.0c` (`75%` win)**, **`60m+` `+56.9c` (`65.5%` win)**; `275` `+5m` stalk-skips and `43` `+60m` fast-skips logged.
2. **`replay_desk_answers` `tfs` & `horizon`:** `55` of `98` Buy/Sell calls lacked `4h/D` (`240/390`) on screen (`+7.3c` noise), whereas calls **with `4h/D` and `horizon >= 15m` (`n=29`)** won **`79.3%` (`+99.9c` SPY)**, and `horizon=5m` (`n=36`) lost `-15.2c`.
3. **Date distribution:** `45` of `66` Playback sessions sit in `2026`, so splitting at `2025-12-01` would discard most of Playback from training.

### Fixed v1.1 Adjustments (Before Any Run)
- **Chronological split moved to `2026-05-01` (matching the project's `May–Oct 2026` boundary):**
  - **Discovery (`< 2026-05-01`):** Clean pre-May-2026 teacher set = `Playback` (`excluded != true`, 1st-of-session `w=3.0`, `+5m` stalk-skips `w=3.0` Wait, `+60m`/0-trade sessions Wait) + `Replay` (`240/390 in tfs` & `horizon >= 15m` for Buy/Sell, plus Holds) + `SPX s000–s044` + `Teach-back` + `BotCheck` (`edited_after_reveal` excluded) + 1st-of-session/fresh (`>=45m` gap) `moomoo` US-hours entries.
  - **Validation Gate (4-fold chronological block CV inside `2024-08 .. 2026-04`):** Hard stop if out-of-fold SPY `+1m` lean `< +5.7c` (`May–Oct 2026` stays unread).
  - **Sealed Holdout (`2026-05-01 .. 2026-10-30`, `~127` market days + unseen `>= 2026-05-01` clean Playback sessions):** Scored **once** on SPY (`+1m` entry delay), real `SPY 0DTE ATM` **and** `SPY 1DTE ATM` option quotes (`$1.40` comm, `missing bid = $0`), and out-of-sample Playback cloning AUC / PR-AUC.
- **Sniper cooldown & runner cap:** Max **2 trades/day** (`>= 45m` cooldown after exit); duds scratched at `+6m` (`+7m` bid), working trades held on armed `5m` 20MA / `1h` flip up to **`60m` cap** (reported alongside fixed `15m` and `45m`).
- **`train2`-first compute split:** Pure market features + ATM option quote tables built on `train2:~/mm/ag_work/` (`nice -n 10`, `<= 2` workers, scratch deleted after download); laptop runs only a `< 3 s` single-process join & shallow tree fit on local private labels.
