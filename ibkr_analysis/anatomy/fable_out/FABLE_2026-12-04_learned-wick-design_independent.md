[fable] thread learnwick | input 12643 tokens | this call up to about $2.53 | spent $14.40 of $199.00 cap
**Short answer.** Run the learned check once, trees first, as a closing test. My guess is about 1 in 6 that anything passes its first gate and about 1 in 20 that it ends as a useful N6 filter. The Perdomo test is cheap to add, but its headline numbers look like a measurement artefact. Nothing can be confirmed on used years, so a pass only buys a forward test.

## 1. Learned check

**Set-up**
- **Moments:** every 5m close 09:50–15:25, pooled over 15 equity symbols (SPY, the seven stocks, QQQ, IWM, DIA, SMH, XLF, XLE, XLK), about 1.4M rows. GLD and TLT are scored, not trained on.
- **Label:** the registered outcome, the 15-minute move from p0 in units of u, clipped at ±4u. Train on raw up/down features plus each row's mirror image (up and down swapped, label negated). A trade's score is direction × prediction.
- **Shown only:** stall and continue-first as two binary models, and 30/60 minutes. Stall is mostly volatility, which the baseline already has from ranges.
- **No classes or thresholds:** every input is a raw size or distance in ATR of its own timeframe. Volume is relative to the same clock time over 20 sessions. No symbol identity.
- **Causal rule:** only 1-minute bars labelled at or before the decision minute. A higher-timeframe bar is closed only after its scheduled end; otherwise it is forming.

| Rung | Inputs added | Asks |
|---|---|---|
| B0 baseline | **Momentum:** returns over 1, 5, 15, 30, 60 min, since open, overnight gap; z and RSI on 5m, 15m, 1h; the registered run and distance from the push extreme. **Volatility:** ATR ratios, regime v, day range so far vs 20-day, volume ratios, clock time, FOMC flag. **Structure from closes only:** distance of the last close to EMA 8/20/60/120/250 on 5m, 15m, 1h and to daily EMA 8/20; EMA slopes and stack order; distance to prior-day high/low/close, today's open, 30-minute opening range, day high/low so far, session VWAP; the last 4 closes relative to the nearest level above and below. | — |
| B1 bars without wicks | Per bar: close-to-close return, range, volume ratio (last 8 bars on 1m and 5m, 6 on 15m, 4 on 1h, 3 daily). Forming 15m, 1h, 4h, daily bars: move since bar open, range so far, share elapsed. | Do body size and sequence add? |
| B2 full candles | Upper and lower wick for every bar and forming bar. High and low of the last 3 bars (5m, 15m) relative to each EMA and the nearest levels, so "wick touched, body held" can be learned. | Do wicks add? |
| N0, N2 nets | N0: B0 inputs only. N2: adds raw bar sequences (30×1m, 24×5m, 16×15m, 14×1h, 10 daily, plus forming bars) with gap, body, both wicks, volume. | Does a sequence model see what lag columns miss? |
| FiLM | N2's inputs; the B0 context scales and shifts the candle encoder. | Shown only |

Two limits to tell the owner:
- **Daily EMAs:** 60/120/250 cannot be filled inside an era without losing 120–500 sessions or touching reserved rows. Leave them out unless he rules otherwise.
- **Extended hours:** his charts may include them and ours cannot, so EMAs and 4h candles will differ slightly from what he sees.

**Sizes**
- **Trees (LightGBM):** depth 6, 31 leaves, at least 2,000 rows per leaf, learning rate 0.03, up to 1,500 trees with early stopping on an inner time split, 50% feature and day sampling, Huber loss, 5 seeds averaged. Use the same settings on every rung, written before outcomes are joined. With no search, PBO and deflated Sharpe are not needed.
- **Nets:** one 3-layer 1-D conv encoder per timeframe (16 channels), a 32-unit context layer, 20–50k parameters in total, dropout 0.1, weight decay, 5 seeds. Size to the effective sample (about 10^5 after overlap and cross-symbol correlation), not to 1.4M rows.
- **Skip:** interaction-constrained trees and the two-stage model add forks, not information.
- **FiLM:** it is a prior, not new information. At these effect sizes it cannot be told apart from plain concatenation.

**Split**
- Every year is used, so this is a screen, not a test.
- Leave-one-year-out, six folds (2018–19, 2020, 2022, 2023, 2024, 2025), with 20 sessions purged on each side. An expanding walk-forward over E2 must agree in sign.
- Before real outcomes: count-only dry run, truncation test on every feature, noise rehearsal, and a planted-effect rehearsal. Plant −0.15u where a wick-at-EMA condition holds (about 10% of moments); the pass rule must fire for B2 and stay silent when wick columns are shuffled across days.
- The noise run also gives the null spread of the pass statistics. If the size bars below are under 2.5 null SDs, say before running that the test is under-powered.
- Trip-wire: an out-of-fold R² gain above 0.5%, or a skip bucket worse than −0.3u, is look-ahead until an audit says otherwise. A learned model will find any leak, such as the forming-bar bug your step 2 caught.

**Pass rule**

Named tests, p < 0.01 each: C-tree (B2 vs B0), W-tree (B2 vs B1), C-net (N2 vs the better of B0 and N0).

*Gate 1, information.* Use SPY's registered 5m push moments with out-of-fold scores in the push direction. G = mean outcome of the lowest-scoring 15% minus the rest.
1. G of the larger model ≤ −0.10u.
2. G(larger) − G(smaller) ≤ −0.05u, p < 0.01, registered block bootstrap.
3. Same sign of (2) in E1, E2, R, the walk-forward, and with highs and lows rebuilt from 1-minute opens and closes. Wicks are the noisiest field; your two daily feeds disagreed on 10% of wick flags.

*Gate 2, use.* Use N6's 907 entries with out-of-fold scores in the trade direction and N6's own after-cost result.
- Skip the lowest 15%, with the threshold set on training folds; 10% and 25% are shown.
- Report share taken, value per opportunity (kept P&L / 907), value per accepted trade, and the mean of the skipped.
- Pass needs all of:
  - skipped trades average below zero;
  - skipped below kept at one-sided p < 0.05;
  - value per opportunity above unfiltered N6, above N6 with its own threshold raised to the same coverage, and above the smaller model's filter;
  - same sign in both eras and without the 52 reviewed entries.
- Power: the detectable gap is about 0.23 × the SD of an N6 trade result (2.5 × √(1/136 + 1/771)). I don't have that SD; at an assumed 60 cents it is 14 cents. If the real figure is above about 20 cents, Gate 2 can only catch a large effect and the prereg should say so.

**Use of a pass**
- Freeze model and threshold, and log skip flags on N6 in shadow.
- If C-tree passes and W-tree fails, B1 goes forward if it clears the same bars against B0; otherwise B2.
- N6 makes about 150 entries a year, so 15% is about 23 skips a year. N6 alone cannot confirm the filter for years.
- The forward verdict therefore rests on Gate 1's statistic on SPY + R in the reserved data, one look, fixed length. Kill rule: after 30 forward skips, drop it if skipped trades out-earned kept ones.
- Scores from Yahoo and moomoo bars must rank-correlate ≥ 0.9 on shared days.

## 2. Perdomo re-entry test

- **Read the paper's definition first.** Controls "continuing" 76–80% of the time over 5 minutes cannot be a move measured from the bar's close. It is probably measured from the bar's open or the broken level, which gives clean breakouts a head start equal to their own body. If so, most of the 12–24 point gap is arithmetic.
- **Definitions (SPY 1m and 5m, up side, mirrored for down):** P = max high of the prior 20 same-session bars, so 5m signals start at 11:15. A breakout bar has high > P. The event is a breakout bar with close ≤ P and a big upper wick by the registered definition (≥ 0.4 ATR, ≥ 40% of range, 1m ≥ $0.03) that is larger than the lower wick. Small body is not required. Group 2 is all other breakout bars.
- **Machinery:** entry at p0 after the bar; u, horizons (10 and 15 min), path labels, strata (volatility regime × distance tercile), D and bootstrap exactly as registered, using the same audited code.
- **Named tests, p < 0.01 each:** PX1 D ≤ −0.15u; PX5 D ≤ −0.10u and ≤ −12 cents. Both also need a higher reverse-first rate in events, the same sign in E1, E2 and R, and the registered minimum counts. PX5 also needs the closes-only check.
- **Dry run first:** events sit in the top distance tercile, so the comparison group there may be thin.
- **Shown only:** the raw gap vs clean breakouts without distance strata; continuation measured from the open and from P (to size the head start); with small body; by pierce depth.
- **N6 read:** entries with an event in the trade's direction in the last 3 closed 5m bars. This is likely well under 100 entries, so no verdict is possible there.
- **Expectation:** fail. The event overlaps heavily with classes B and C, which were flat.

## 3. Honest read

- **The nine failures are informative.** H1's p of 0.42 at D = −0.006u implies a standard error near 0.03u, so class effects beyond about ±0.06u are ruled out. That is roughly 2–4 cents on SPY if u is 40–60 cents (check). K shows no dose-response.
- **The bar for N6 is much higher.** A veto has to move a group of trades by more than N6's +10.6 cent average. The learned model needs an effect several times larger than anything the classes could have hidden.
- **Why I expect little.** Beyond return and range, a candle adds one number per bar: where the body sits in the range. A higher-timeframe wick is also the same thing as distance from the extreme on a lower timeframe, which the map held fixed.
- **What was not tested.** Wick at an EMA or level, forming higher-timeframe candles, and learned thresholds. That gap is the only reason to run this.
- **The N6 hint is four trades.** Dropping the 4 reviewed entries moves class C from −24.8 to −6.6 cents, so those four averaged about −190 cents each.
- **T15's opposite sign is noise.** It flips on a 5-minute grid shift.
- **Why run it anyway.** It is cheap, it gives the owner a null he cannot blame on hand-made rules, and the feature store and filter harness serve the level and stall-exit tests already on your list.

**Stop rules**
1. Before the run: if the planted effect is not found, fix it or do not run.
2. If all named tests fail (both parts), candle shape from OHLC bars is closed. No new labels, horizons or architectures on the same bars. Reopen only with new information such as order flow, volume at price or option quotes.
3. If Gate 1 passes and Gate 2 fails, the effect is real but useless to N6. Do not tune coverage to rescue it.
4. One run. A FiLM-only win changes nothing.

If candles matter to an option buyer at all, the documented route is volatility: a dead half hour costs theta. That needs option quotes and is a separate test.

[fable] claude-fable-5-2 | stop end_turn | in 4 (+12639 cache write, 0 cache read) out 60013 | $2.5269 | total $16.93 of $199.00 | saved /home/replay/fable/out/learnwick_01.md
