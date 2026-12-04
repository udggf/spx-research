# PREREG: learned candle-wick check (LW) and the re-entry breakout test (PX), 4 Dec 2026 (before any feature, count or outcome)

Owner, 4 Dec 2026: the model "dont have to learn me i get things wrong but it needs those info" (candles across timeframes, the forming daily candle, the EMA stack, earlier levels); no hardcoded rules; "Go". Designs: Antigravity (`AG_DESIGN_2026-12-04_learned-wick-and-reentry_v1.md`, `AG_DESIGN_2026-12-04_learned-wick-inputs-pass2_v1.md`) and Claude Fable 5.2 independently (`fable_out/FABLE_2026-12-04_learned-wick-design_independent.md`); combined by Claude (A-line) in `PREREG_2026-12-04_learned-wick-check-and-reentry_DRAFT_v1.md`; this version applies Fable's max-effort review (`fable_out/FABLE_2026-12-04_learned-wick-prereg-review.md`, "EDIT FIRST", 12 edits, all taken). Follows the failed hardcoded wick map (`PREREG_2026-12-03_wick-map-multitimeframe_v1.md`). Every allowed year has been used before: a SCREEN; a pass buys only a frozen forward test (section 10).

## 0. Data, dates, symbols
- Bars, split adjustment, `holdout_2021.keep`, eras (E1 Nov 2018 - 22 Dec 2020, E2 10 Jan 2022 - 19 Nov 2025), the 380-bar day rule, the missing-minute rule and u are those of the wick map (`wm_lib.py`, `wm_run_train2_v1.py`, audited). Regular hours only (the owner's charts may include extended hours, so EMAs here can differ slightly from his).
- Training pool (15): SPY, AAPL, MSFT, NVDA, AMZN, GOOGL, META, TSLA, QQQ, IWM, DIA, SMH, XLF, XLE, XLK. Scored only, never trained on: GLD, TLT. Excluded: HYG, VXX, UVXY.
- **Daily EMAs and the reserved year.** Standing rule (owner, 2 Dec 2026): reserved-year bars may be used as price history only. Here: 2021 daily CLOSES may be used as price history for daily EMAs; nothing else from a reserved window is used. They come from a close-only file (date, close) built once from the 1-minute data; LW code never opens a reserved 1-minute bar and asserts that no moment, outcome, intraday lookback or daily ATR uses a reserved date. The daily close series is split-adjusted continuously across E1, 2021 and E2 (NVDA's 4:1 split of 20 Jul 2021 included); the registered 0.65 - 1.5 ratio check runs on the whole series and the script stops on any failure. The free daily files are used for SPY / QQQ / DIA before Nov 2018 only if they match the 1-minute-built close within 0.2% on at least 99% of overlapping days; otherwise not at all. Every EMA on every timeframe is seeded with the mean of its first k bars and is NaN before bar k. Intraday EMAs, z, RSI and ATR are built inside the era; on 15m, 1h and daily they use closed bars only (daily: days before the moment's day); the numerator is the 5m close at m. LightGBM 4.7.0 sends a NaN to the side learned for missing values when the feature had NaN in training, and treats it as zero otherwise (fold 1 has NaN daily EMAs for the stocks); the dry run reports NaN share by feature, fold and symbol.
- VIX: prior-day close and its 5-day change from `~/mm/in/cboe_vix_daily_pre20251103.csv` (ends 31 Oct 2025); later dates are NaN, never carried forward.

## 1. Moments, mirroring, label
- Rows: every 5m close 09:50 - 15:25 (end minutes 590 - 925) on kept sessions from the 23rd kept session of each era, per symbol (about 1.4 million).
- Features are in raw up/down orientation, and every one-sided feature is stored in both versions (upper and lower, up and down, above and below) in every row. Mirroring is a fixed column permutation plus sign changes (signed returns, bodies, distances, slopes, z -> negated; RSI -> 100 - RSI; close location -> 1 - close location; volatility, volume, clock, flags and VIX unchanged), listed per column in `lw_mirror_map.json` before any outcome. Check: mirror(mirror(x)) = x on 1,000 random rows. Each training row is added as is and mirrored with the label negated. Score f(x) = [pred(x) - pred(mirror(x))] / 2; a push or trade in direction d scores d x f(x).
- Label: y = (close of 1-minute bar t+16 - close of t+1) / u15, clipped at +-4 (p0 = close of t+1, H = 15). Shown only: binary heads (stall vs not; continue-first vs reverse-first at +-1u), H = 30, 60.

## 2. Inputs (causal: only 1-minute bars labelled at or before m; a 15m / 1h bar is closed only after its scheduled end, otherwise forming; when m is a scheduled end the forming bar is empty (zeros); sizes in ATR of their own timeframe unless stated)
**B0, momentum + volatility + structure (no candle shape):**
- Returns over 1, 5, 15, 30, 60 minutes, since the session open, overnight gap, in ATR5. Bollinger z(20) and RSI(14, Wilder) of closes on 5m, 15m, 1h.
- Run and distance (5m, same-session bars, NaN with fewer than 3 before t): up-run = (close_t - min low of t-6..t-1) / ATR5; down-run = (max high of t-6..t-1 - close_t) / ATR5; distance from the high = (max high of t-5..t - close_t) / ATR5; from the low = (close_t - min low of t-5..t) / ATR5.
- Volatility: ATR1 / ATR5, ATR5 / ATR15, ATR15 / ATR60; regime v; day range so far / mean daily range of the previous 20 sessions; signed 20-minute path efficiency (net 1m move / sum of |1m moves|); 5m band width / its 100-bar median.
- Volume: last 5m volume and the session's volume so far vs the same clock time over the previous 20 sessions; 60-minute relative volume.
- Clock (m - 570) / 390; FOMC afternoon flag (decision days, 13:55 - 15:30; dates listed in the dry-run output before any outcome); 10:00 data-slot flag (end minutes 600 - 630); prior-day VIX and its 5-day change.
- EMA stack: (close - EMA_k) / ATR for k = 8, 20, 60, 120, 250 on 5m, 15m, 1h and daily (daily / daily ATR); slopes of the 5m and 15m EMA20 and EMA60 over 5 bars; stack order (Spearman correlation of the five EMA values with their spans) on 5m and daily.
- Levels: prior-day (the previous trading day in the 1-minute data, kept or not) high, low, close; today's open; opening-range high and low (09:31 - 10:00; NaN before 10:00). L_up = the lowest of these above close_t, L_dn = the highest at or below it. Features: (close_{t-j} - L_up) / ATR5 and (close_{t-j} - L_dn) / ATR5 for j = 0..3 (NaN if none). Also signed distance to the day high and low so far and to session VWAP (cumulative typical price x volume).
**B1, bars without wicks (B0 +):**
- Per closed bar: close-to-close return (a session's first bar: close - open), open-to-close body, range, volume vs the same clock time: last 8 bars on 1m and 5m, 6 on 15m, 4 on 1h, 3 daily.
- Forming 15m, forming 1h (scheduled grid), rolling 60-minute window (same session, shorter before 10:30), forming daily: move since the bar's open, body, range so far, share elapsed.
- Thrust efficiency: sum of bodies / sum of ranges, last 3 closed 5m bars.
**B2, full candles (B1 +):**
- Upper and lower wick for every bar and forming bar listed in B1.
- For the last 3 closed 5m and 15m bars: high and low relative to each EMA (8, 20, 60 of that timeframe) and to L_up / L_dn.
- Couplings on 5m bars, each in an upper and a lower version, denominators floored at 0.25 ATR5: upper (lower) wick of bar t / the 6-bar up-run (down-run); change in upper (lower) wick minus change in body over the last 3 bars; relative-volume-weighted (lower wick - upper wick) over the last 2 bars.
- Inside the last two closed 5m bars, from their 1-minute bars: signed minutes between the high and the low / 4; share of 5m volume in 1m bars whose midpoint lies in the upper wick, and in the lower wick; (5m close - volume-weighted typical price) / range.
**Sequences (networks):** raw bars (gap, body, upper wick, lower wick, close location, relative volume, session-start flag) for the last 30 x 1m, 24 x 5m, 16 x 15m, 14 x 1h, 10 daily, plus the forming bars; sequences cross sessions.

## 3. Models (fixed here, identical on every rung, no search)
- Trees: LightGBM regression, Huber alpha 2.0, num_leaves 31, max_depth 6, min_data_in_leaf 2,000, learning rate 0.03, up to 1,500 trees, early stopping with patience 100 on the inner validation days (the last 15% of training days by date, the 20 sessions before them purged), at least 100 trees, the model fitted on the inner 85% used (no refit), feature_fraction 0.5, bagging_fraction 0.5 (bagging_freq 1), seeds 20261204 + 0..4 averaged, deterministic mode. Rungs B0, B1, B2.
- Networks (PyTorch, CPU): N0 = MLP on B0 (2 x 64). N2 = per timeframe three Conv1d layers (16 channels, kernel 3, same padding, ReLU), mean over time concatenated with the last step; context = B0 z-scored on the training fold, NaN -> 0 plus a missing flag, one 32-unit layer; head 192 -> 32 -> 1; about 21k parameters; inputs clipped at +-6; Huber alpha 2.0; AdamW 1e-3, weight decay 1e-4, batch 4,096, at most 12 epochs, patience 2. The mirrored copy is made in the batch, not stored. Networks train on 5m closes at minutes ending in 0 and score all rows; 3 seeds. Walk-forward and rebuilt retrains for networks run only if C-net meets Gate 1 conditions (1) and (2). FiLM runs only if C-net passes (shown only); the two-stage veto is not run. The dry run times one N2 epoch and writes the projected hours here; above 24 hours for the main C-net run, C-net becomes report-only with 1 seed.

## 4. Split
- Six folds by calendar day, all symbols together: Nov 2018 - Dec 2019, 2020, 2022, 2023, 2024, Jan - 19 Nov 2025; 20 kept sessions each side of the test fold purged from training.
- Walk-forward: train E1 -> score 2022; E1 + 2022 -> 2023; ... -> 2025.
- GLD / TLT scored by the fold models, never trained on (shown only).

## 5. Gate 1, information (named tests, p < 0.01 each)
- Population: SPY's registered 5m push moments (the wick map's 27,070 at z = 1.25); score = s x f(x) out of fold. The lowest-scoring 15% is taken within each test fold (within each scored year for the walk-forward), ties broken by a seeded random key; bucket membership is fixed in every resample and subset. The run asserts that all 27,070 have a score. G(model) = mean signed outcome (s x y) of the bucket minus the rest.
- **C-tree:** B2 vs B0. **W-tree:** B2 vs B1. **C-net:** N2 vs the better of B0 and N0 (better = the lower, more negative G on the main run; that pair is then fixed for condition 3). Gated (only if C-tree passes and W-tree fails): **S-tree**, B1 vs B0.
- Pass, per test: (1) G(larger) <= -0.10u; (2) G(larger) - G(smaller) <= -0.05u, p < 0.01 (5-session blocks within era, 20,000 resamples, seed 20261204, p = (1 + resamples with the difference >= 0) / 20,001); (3) the same sign of (2) in E1, E2, the seven stocks' push moments pooled, the walk-forward, and the rebuilt-highs-and-lows run (every bar's high and low rebuilt from its 1-minute opens and closes; population, s and outcomes unchanged; only features rebuilt; both models of the pair retrained).

## 6. Gate 2, use on N6 (only for a model that passes Gate 1)
- An entry's score is the model's score at the last 5m close at or before its decision minute, same session, in the trade direction. Entries with no scored row are never skipped and are counted. Skip the lowest-scoring 15% of scored entries within each test fold (ties by seeded key); 10% and 25% shown. The dry run reports the share of the 907 scored and the share exactly on the grid; under 90% scored, Gate 2 is report-only.
- Report: share taken, value per opportunity (kept after-cost cents / 907), value per accepted trade, mean of the skipped.
- Pass, all of: skipped trades average below zero; skipped below kept, one-sided p < 0.05 (registered 5-session blocks, skipped set fixed); value per opportunity above unfiltered N6, above N6 with its own entry score (`score_c` in `n6_out/n6_gate_trades_v1.csv`) used to skip its lowest 15% within each fold, and above the smaller model's filter (of the passed pair); "same sign": skipped mean below kept mean in E1 entries, in E2 entries, and without the 52 reviewed entries (12 on `n6_moments_v1.html`, 40 of the blind read).
- Power (filled from data in the dry run, before any outcome): detectable gap = 2.5 x SD(N6 result) x sqrt(1/136 + 1/771); if above 20 cents, Gate 2 can only catch a large effect.

## 7. PX, re-entry breakout (Perdomo 2026, adapted; wick-map machinery)
- Up side (mirrored for down): P = max high of the previous 20 same-session bars (5m signals from 11:15). Breakout bar: high > P. Event: close <= P and a big upper wick (>= 0.4 ATR and >= 40% of range; SPY 1m also >= $0.03) larger than its lower wick; small body not required. Group 2: all other breakout bars. A bar breaking both the 20-bar high and low is excluded and counted.
- p0, u, horizons (PX1: 1m bars, H = 10; PX5: 5m bars, H = 15), path labels, D and bootstrap as in the wick map. Strata: volatility regime x distance tercile, with the terciles recomputed on all breakout bars of the timeframe (SPY, both eras) in the dry run and written here before any outcome. If used strata hold under 80% of events, the test is report-only.
- **PX1:** D <= -0.15u; **PX5:** D <= -0.10u and <= -12 cents; p < 0.01 each; both also need the stratified D of the reverse-first rate > 0, the same sign in E1, E2 and the seven stocks, and the registered minimum counts; PX5 also the closes-only check.
- Shown only: raw gap vs clean breakouts without strata; continuation measured from the bar's open and from P (Fable's suspected head start in the paper); with the small-body condition; by pierce depth; N6 entries with an event in the trade direction in the last 3 closed 5m bars.

## 8. Before any outcome
1. Count-only dry run: rows, events, NaN share by feature / fold / symbol, the mirror-map check, FOMC dates, the N6 scored share, the power figure, the planted-effect c, PX cut points, one timed N2 epoch.
2. Truncation test: 500 rows (300 random over all symbols; 200 targeted: 09:50 rows, scheduled 15m / 1h ends, the first scored sessions of each era, days after a split, N6 entry rows); all features and network sequences recomputed with every 1-minute bar after m deleted and with the daily-close, VIX and FOMC inputs cut to dates before the moment's day; identical.
3. Noise rehearsal: each kept day's outcomes replaced by those of another kept day of the same era (one seeded permutation of days, all symbols together, same clock minutes); whole pipeline. Null SD = the bootstrap SD of G(B2) - G(B0) in this run. If 0.05u is under 2.5 null SDs, write here before the run that the test is under-powered.
4. Planted-effect rehearsal, on the rehearsal outcomes only, never on real ones: y -= 0.15 where the last closed 5m bar's upper wick >= c x ATR5 and exceeds its lower wick; y += 0.15 on the mirror condition. c is the value in 0.20, 0.25, ..., 0.60 whose against-push share on SPY's registered push moments is closest to 17% (count-only; written here first). C-tree and W-tree must meet Gate 1 conditions (1) and (2); with every B2-only column swapped for the same columns from another day of the same symbol and era (seeded, same clock times), both must fail (2). C-net likewise with 1 seed. Otherwise fix or do not run. (This checks plumbing, mirror signs and power, not the ability to learn interactions.)
5. Independent code audit (Antigravity; Fable at max effort if Antigravity is unavailable).
6. One run; results appended; one log entry.
- Trip-wire: an out-of-fold R^2 gain above 0.5%, or a skip bucket worse than -0.3u, is treated as look-ahead until an audit clears it.

## 9. Stop rules and expectation (written first)
- All named tests fail (LW and PX): candle shape from OHLC bars is closed; no new labels, horizons or architectures on the same bars; reopen only with new information (order flow, volume at price, option quotes).
- Gate 1 passes and Gate 2 fails: real but useless to N6; coverage is not tuned to rescue it. One run; a FiLM-only win changes nothing.
- Expectation: Antigravity 80% fail; Fable about 1 in 6 passes Gate 1 and about 1 in 20 ends as a useful N6 filter; PX expected to fail. Even a pass reaches the $5k -> $50k goal only as a filter on N6, confirmed forward.

## 10. If something passes
The model, mirror map and cut are frozen. The forward verdict is Gate 1's G on SPY and the seven stocks' push moments in reserved data, one look, length fixed before any forward outcome is read. N6 makes about 150 entries a year (about 23 skips a year at 15%), so N6 alone cannot confirm the filter for years. Skip flags are logged in shadow; after 30 forward skips, if skipped trades out-earned kept ones, the filter is dropped. Scores from Yahoo and moomoo bars must rank-correlate at least 0.9 on shared days; otherwise the rebuilt-highs-and-lows model is used.

## 11. Values and deviations written before any real outcome (4 Dec 2026)
**Values (count-only or scrambled outcomes):**
- Truncation test, 500 rows including the network sequences: 0 mismatched (repeated with FOMC dates after the decision day removed; result below).
- SPY push moments 27,070, all with a feature row. N6 entries with a scored row 90.3% (819 of 907), exactly on the grid 86.8%: Gate 2 stays binding.
- Gate 2 power: SD of an N6 result 201.84 cents, detectable gap 46.9 cents. This is above 20 cents, so **Gate 2 can only catch a large effect**.
- Planted-effect c = 0.45 (against-push share 16.0%).
- Noise rehearsal: null SD of G(B2) - G(B0) = 0.0307u (W-tree pair 0.0208u). 2.5 null SDs = 0.077u, above 0.05u: **C-tree is under-powered**; a true difference near 0.05u will usually be missed. All tree tests fail on scrambled outcomes, as they should.
- One N2 epoch 31.4 s on 498,644 training rows: at most about 1.9 hours for the main C-net run (6 folds x 3 seeds x 12 epochs), under the 24-hour limit.
- PX1: 23,086 events in 120,295 breakout bars, distance terciles 0.2057 / 0.5041. PX5: 3,189 events in 17,317, terciles 0.2005 / 0.4884. Events fall only in the two farther terciles (a re-entry wick of 0.4 ATR cannot sit closer), so four strata are used; they hold 100% of events. Strata are fixed from the dry run.

**Deviations and readings, fixed here:**
- All 907 N6 entries are in E2 (first one 8 Feb 2022), so the E1 part of Gate 2's "same sign" condition has no data and is treated as met.
- The "better of B0 and N0" and all Gate 1 blocks use the feature days of SPY and the seven stocks; Gate 2 and PX blocks use SPY's data days.
- Network context is z-scored on the training rows together with their mirror images; the network head has Dropout 0.1.
- `b0_vix` is missing for dates after 31 Oct 2025 (file end).
- Not produced (shown-only items in the text, no verdict depends on them): FiLM, binary heads, horizons 30 / 60, and G for GLD / TLT.
- Gate 2 is computed only for a pair that passed Gate 1. A result that trips a trip-wire is recorded as HELD, not as a pass, until an independent audit clears it.
- A bug found on 4 Dec before any reading: the noise rehearsal's first Gate 2 block used the real N6 results with scores trained on scrambled outcomes. Its file was deleted unread and rehearsals now use shuffled N6 results.

**Audits:** Antigravity 4 Dec (`AG_AUDIT_2026-12-04_lw-px-code_v1.md`, F1-F8, all fixed); Fable 5.2 re-check 4 Dec (`fable_out/FABLE_2026-12-04_lw-px-recheck.md`: no look-ahead, sign, pairing or bootstrap error; N1-N5 and minor items, fixed).

## 12. Planted-effect rehearsal: FAILED as registered (4 Dec 2026, 07:20 UTC). The real run is not started.
Scrambled outcomes only; no real outcome has been read.
- **C-tree:** G(B2) -0.1533, G(B0) -0.1227, difference -0.0307 (p 0.043). **W-tree:** difference -0.0260 (p 0.025). Both meet condition (1) and fail condition (2) (needs <= -0.05 and p < 0.01).
- **C-net** (1 seed): difference +0.0072: fails.
- **With B2-only columns shuffled:** all fail condition (2), as required.
- **Diagnosis** (`lw_diag_oracle_train2_v1.py`): on the planted part alone, a perfect wick reader scores -0.1691, the trees with wicks -0.1672, the trees without wicks -0.1178 (momentum and structure inputs already reveal most of a large wick). The largest difference condition (2) could see is about -0.055u, so the registered bar is close to unreachable for an effect of 0.15u.
- **All-rows statistic, for reference** (`lw_diag_power_train2_v1.py`): out-of-fold squared-error gain over all 15 training symbols, 5-session day blocks, one z each.
  - B2 vs B1: planted 18.9, wick columns shuffled -0.9, noise -1.1.
  - B2 vs B0: planted 18.8, shuffled 8.7 (B1 columns are not shuffled), noise 1.0.
  - B1 vs B0: noise 1.5 on all symbols, but 3.0 on SPY rows alone, so a single noise draw is not a full calibration.
- Section 8.4 says "fix or do not run". The fix is being designed and reviewed before any real outcome is read.

## 13. PX runs alone (4 Dec 2026, owner: "Do breakout"), written before any real outcome
- The owner chose to run the re-entry breakout test (section 7) now, separately from the learned-wick test. PX's rules, strata, terciles, thresholds and bootstrap are unchanged from sections 7 and 11. This is PX's one real run.
- The learned-wick test stays not run (section 12). Its redesign may not use the PX result: Fable's proposal was committed first (149f6ed), and any other designer is told not to open the PX outputs.
- The section 9 line "all named tests fail (LW and PX): candle shape is closed" is not triggered by a PX fail alone.

## 14. PX RESULT (4 Dec 2026, one real run): both FAIL
- **PX1 (1m, 10 minutes):** 23,086 events on 1,452 days. D +0.018u (needed <= -0.15u), p 0.97; reverse-first difference -0.012 (needed > 0); E1 +0.050, E2 +0.002, seven stocks +0.005.
- **PX5 (5m, 15 minutes):** 3,189 events on 1,295 days. D +0.020u and +0.5 cents (needed <= -0.10u and <= -12 cents), p 0.79; reverse-first difference -0.022; E1 +0.066, E2 -0.001, seven stocks +0.004, closes-only +0.005.
- **Why (shown item):** measured from the breakout bar's OPEN, the re-entry bars look strongly reversed (-0.26u on 1m, -0.48u on 5m). Measured from the first price you could trade after the bar closes, the difference is zero. The reversal has already happened inside the bar that shows it.
- Files: `wm_out/px_results_v1.json`, `wm_out/px_real.log`. Earlier rehearsals on scrambled outcomes were silent.

## 15. AMENDMENT (4 Dec 2026, before any real LW outcome): Gate 1 statistic replaced, trees only. One amendment only; no third version.
Sources: Antigravity (`AG_DESIGN_2026-12-04_wick-test-redesign_v1.md`) and Fable 5.2 (`fable_out/FABLE_2026-12-04_lw-test-fix.md`), written independently of each other; both say fix and run once. Sections 5 and 12 stay on file, and v1's statistic is printed beside this one without a say in the verdict.
**Independence note:** the copy of this file that Antigravity read held section 14 (the PX result), which the prompt had asked it not to open; that was an error in the prompt. Its statistic was developed on the rehearsal files, and it cites PX only in its remarks on trading value.
**Models:** LightGBM rungs B0, B1, B2 as registered. N0, N2, C-net and FiLM are withdrawn: N2 did not read the planted wick that the trees read almost completely.
**Rows:** SPY's 27,070 registered push moments, out of fold, all scored.
**Statistic C (larger, smaller):** per moment c = (y - s_small)(s_big - g s_small), where s is the out-of-fold raw score and g = max(0, sum s_big s_small / sum s_small^2) from the OTHER test folds' scores only, never from y. C = mean of c; size = sign(C) x sqrt(|C|) in u.
**Named tests:** W-tree (B2 vs B1) is the wick verdict; C-tree (B2 vs B0); S-tree (B1 vs B0) only if C-tree passes and W-tree fails.
**Pass, all of:** (1) G(larger) <= -0.10u, as first registered. (2) C >= 0.0009 and one-sided p < 0.01 (5-session blocks within era, 20,000 resamples, seed 20261204, p = (1 + resamples with C <= 0) / 20,001). (3) C > 0 in E1, in E2, on the seven stocks' push moments pooled, in the walk-forward, and in the rebuilt-highs-and-lows run. Trip-wires (section 8) hold a pass until audited.
**Reading the outcome:**
- W-tree passes: wick columns add information beyond momentum, structure and candle bodies; section 10 applies (forward check, shadow flags). It is not evidence of a tradable edge.
- (2) and (3) met but (1) not ("information only"): wicks carry information, but the model as a whole is too weak to matter. Reported as that, not as a pass.
- W-tree fails: no wick effect of the detectable size exists on these bars beyond the baseline; section 9's closure applies to wicks in OHLC bars, in those words. Rare or interaction-only effects are not excluded.
**Gate 2:** computed only for a pair that passes Gate 1, with the conditions first registered. The detectable gap is about 47 to 49 cents, so a fail there says little about small effects.
**Rehearsals required before the real run (scrambled outcomes; code in `lw_gates_train2_v1.py`, reproduced independently from Antigravity's definition and matching its figures):**
- Already run and passing: noise (C p 0.77 and 1.00), planted 0.15u wick (C 0.00356 and 0.00205, both p 0.00005, all subsets positive), B2 columns shuffled (W-tree p 0.34).
- Still running (`lw_chain4.sh`): B1 and B2 columns shuffled together (C-tree must fail (2)); an effect of 0.075u planted on B0 inputs only (both tests must fail (2)); truncation test with later FOMC dates cut (0 mismatches); the real-run script rehearsed on noise.
- If any of these fails, LW is not run.
**Smallest detectable effect (Antigravity's estimate, 80% power):** 0.075u for C-tree and 0.09u for W-tree on moments with an active wick, about 4.5 to 5.4 SPY cents since 2022.

## 16. Combined-effect rehearsal (owner, 4 Dec 2026: "Need combined one"), written before it runs and before any real LW outcome
- Scrambled outcomes only. Planted on the 5m wick condition (c = 0.45): reversal of 0.15u when the 15m RSI is stretched towards the wick, continuation of 0.15u otherwise. The RSI threshold is count-only: half the wicks at SPY's push moments lie on each side, so there the wick alone carries no information; only the wick and momentum together do.
- W-tree (B2 vs B1), section 15 conditions (1) and (2) reported.
- **Report-only.** It does not decide whether the real run starts. It fixes how a W-tree fail is read: if this combination is detected, a fail also speaks against combined effects of this size; if it is missed, a fail does not exclude combined effects, and the result says so.
- Code: mode `planted_x` in `lw_train_train2_v1.py`, `lw_chain5.sh`.
- Timing (4 Dec, owner: "speed up where possible"): this combined rehearsal runs after the real run instead of before it. Its code and its reading are fixed above and cannot depend on the real result.

## 17. Audit corrections to section 15 (Fable 5.2, 4 Dec 2026, `fable_out/FABLE_2026-12-04_lw-amendment-audit.md`), before any real LW outcome
- **Placebo arm (added to condition 2; it can only remove passes):** the larger model is also trained with its extra columns taken from other days (W-tree: the B2-only columns; C-tree: B1 and B2). The mean of c minus the placebo's c must be above zero, one-sided p < 0.05, on the same blocks. Reason: a noisy baseline lets a second model look better without new information.
- **g is computed on the same test fold's scores** (never from y), so no outcome-free term enters C.
- **Calibration on scrambled outcomes** (`lw_diag_calib_train2_v1.py`, 2,000 day reshuffles, scores fixed): the reshuffled statistic averages 0.000000; its SD matches the bootstrap SD (B2 vs B0 0.000032 / 0.000031; B2 vs B1 0.000018 / 0.000019; B1 vs B0 0.000028 / 0.000027); 1.0 to 1.2% of draws exceed the 2.33 SD line.
- **The B0-only control is replaced** by a weak graded effect (0.03u x clipped difference of the distances from the 6-bar low and high), the regime where a baseline is fitted imperfectly. Silent controls must show p > 0.05.
- **`information only`** now also needs the rebuilt-highs-and-lows run and the placebo arm. S-tree is report-only. The trip-wires also act on an absolute R^2 above 0.5% and on `information only`.
- **Narrower readings:**
  - A W-tree pass means the B2-only columns add to B1's score on SPY push moments at 15 minutes, more than the same columns from other days. Those columns also hold highs and lows against EMAs and levels, 1-minute timing and volume shares; it is not proof of wick information alone.
  - A W-tree fail means the B2-only columns add nothing detectable to B1 there. The baseline already holds most of the last bar's wick (distance from the high; range minus body), so a fail does not close "wicks in OHLC bars". The report names the condition that failed.
  - The 0.075u and 0.09u detectable sizes in section 15 were estimates; only 0.15u was rehearsed.
- Re-check of these fixes (Fable, 4 Dec, `fable_out/FABLE_2026-12-04_lw-amendment-recheck.md`): statistics and pass logic confirmed. One blocking item, a preflight that could accept rehearsals from older code, fixed the same day. The -2.8 SD noise figure for B2 vs B1 is a 1-in-400 draw on the safe side: the day reshuffle is the exact null and is centred on zero. The combined rehearsal (section 16) uses the RSI stored as distance from 50, so it is mirror-consistent.

## 18. Rehearsal results, recorded while the real run trains and before any real result was read (4 Dec 2026, about 13:00 UTC)
All required rehearsals passed; the preflight reported OK and the one real run started at about 12:44 UTC. C and p of condition (2):
- Noise: C-tree -0.00002 (p 0.73), W-tree -0.00005 (p 1.00): silent.
- Planted 0.15u wick: C-tree 0.00350, W-tree 0.00203, both p 0.00005 and both above the placebo (p 0.00005): found.
- B2 columns shuffled: W-tree 0.00002 (p 0.27): silent. B1 and B2 columns shuffled: C-tree 0.00001 (p 0.44): silent.
- Weak effect on B0 inputs only: C-tree 0.00007 (p 0.23), W-tree 0.00000 (p 0.51): silent.
- Truncation test with later FOMC dates cut: 0 of 500 rows mismatched, sequences included.
- The run script was rehearsed on noise, and the real-only branches on planted files (pass, fail, S-tree and Gate 2 paths behaved as registered).

## 19. LW RESULT (one real run, finished 5 Dec 2026 00:37 AEST): FAIL, both tests
- **W-tree (wicks beyond bodies):** C +0.000019, about 0.004u (needed +0.0009, 0.03u); p 0.39; E1 +0.000026, E2 +0.000016, seven stocks 0.000, walk-forward +0.000142. Fails (1), (2) and (3).
- **C-tree (full candles beyond momentum and structure):** C +0.000029; p 0.36. Fails (1) and (2).
- G(B2) -0.012u (needed -0.10u). Out-of-fold R^2 is about zero for every model, including the one without candles: on SPY's next 15 minutes, nothing in these inputs predicts direction. The wicks do not change that.
- S-tree was not opened and Gate 2 was not run (no pass). The closes-only and placebo runs were not needed. Trip-wires clear.
- **Reading (section 17):** the wick columns add nothing detectable to a model that already holds bodies, ranges, highs and lows, momentum and levels. In the rehearsals the same test found a planted 0.15u wick effect easily, so an effect of that size and kind is not there. Smaller, rarer or combination-only effects are not excluded by this test; the combination has its own test (`PREREG_2026-12-05_wick-momentum-interaction_v1.md`, committed before this result).
- Files: `wm_out/lw_gates_real.json`; on train2 `lw_out/gates_real_final.log`.
