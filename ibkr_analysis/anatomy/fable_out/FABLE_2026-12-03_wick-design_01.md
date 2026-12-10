**Short verdict:** the wick idea deserves one cheap, pre-registered descriptive test, not an encoder yet. Past data can only kill it, not confirm it. The realistic best case is a "skip this entry" filter on volatile days, not a reversal signal.

## 1. Wick-map spec (ready to preregister)

**Purpose.** A kill-or-continue screen. On already-used data a null is trustworthy and a positive is inflated.

**Bars.** Use 5-minute bars on the fixed clock grid, built from the 1-minute bars. SPY 1-minute wicks are a few cents, mostly tick and print noise, so they are not a primary measure.

**Moments.** A 5-minute close between 09:50 and 15:25, full sessions only, where:
- **Band edge:** the 20-bar Bollinger z of the 5-minute close is at least 1.5 in absolute value; its sign is the push direction.
- **Run:** the close minus the lowest low of the prior 6 bars (mirrored for down pushes) is at least 2.0 × ATR5(20).
- **Spacing:** at least 30 minutes since the last kept moment in that symbol.
- **Reference price:** the open of the next 1-minute bar, not the signal close.
- **Second population:** N6's 907 entries, used only as a direction-of-effect check.

**Wick measures.** Everything is sign-flipped so up and down pushes pool. The "against-wick" is the tail on the push side (the upper tail in an up push, the lower tail in a down push).
- **Big against-wick:** at least 0.4 × ATR5 and at least 40% of the bar's range.
- **K:** the number of big against-wicks in the last 4 bars.
- **Shrink:** the last body is under half the mean absolute body of the prior 3.

| Class | Definition | Trader's example |
|---|---|---|
| A, clean | K = 0; last body with the push and at least 60% of range | best puts |
| B, single exhaustion | K = 1 on the last bar, Shrink, prior 3 bodies with the push | trade 6 |
| C, repeated absorption | K ≥ 2 | trade 3 |
| D, other | everything else | none |

**Context.**
- **Tested:** one split only, push with versus against the daily/4-hour side.
- **Shown, not tested:** RSI extreme (≥80 or ≤20) or not, run of 2–3 versus over 3 ATR, volatile versus calm day (N6's definition), FOMC 14:00–16:00, a range-shock flag (5-minute range over 4× the same-time median), and up versus down push.

**Outcomes.**
- **Unit u:** the standard deviation of 30-minute moves at that time of day over the prior 20 sessions. This is roughly $1–1.5 on SPY on a normal day and is independent of the push itself.
- **Classes:** continue means +1.0u is touched before −1.0u within 30 minutes; reverse is the opposite; stall is neither. A driftless random walk gives about 31/37/31.
- **Calibration:** check that split once on all bars, blind to wick class, then freeze it.
- **Primary number:** the mean signed 30-minute move in u; on SPY also in cents minus 9.
- **Report only:** 15 and 60 minutes, and real-option P&L where quotes exist (buy at ask, sell at bid).
- **Dropped or separated:** drop the 5-minute horizon; report moments with u under 27 cents separately.

**Named comparisons (three, no more).**
- **H1:** class C has a lower mean signed move than class A.
- **H2:** class B has a higher stall rate than class A.
- **H3:** the A−C gap is larger when the push is against the daily/4-hour side.
- **Required control for H1 and H2:** the gap must survive stratifying on the distance of the close from the push extreme (terciles, in ATR5). Otherwise the wick is just the 1-minute pullback N6 already sees.

**Pass rule.** Each hypothesis must meet all of the following; if H1 and H2 both fail, close the wick line.
- One-sided p < 0.01 by day-block bootstrap, with all symbols' moments on a day resampled together.
- Same sign in both halves (Nov 2018–2020 and 2022–Nov 2025).
- Same sign in the single-stock group and in GLD/TLT.
- On SPY, an A−C gap of at least 15 cents (H1) or a stall-rate gap of at least 8 points (H2).
- Same sign on the 907 N6 entries.

**Counts.**
- Run a count-only pass (no outcomes) first; thresholds may change only at that stage.
- Each tested cell needs at least 300 moments from 100 distinct days on SPY, or 1,500 from 300 days pooled.
- Thin cells are reported as "insufficient" and never merged afterwards.
- My guess, to be verified, is 4–6 thousand SPY moments with class C at 10–20%.

**Symbols.**
- **Primary:** SPY.
- **Replication:** the seven single stocks, and GLD/TLT.
- **Shown only:** QQQ, IWM, DIA and the sector ETFs. They are near-copies of SPY in the same minutes and do not count as replication.
- **Excluded:** HYG (its range is a few ticks) and VXX/UVXY (inverse to equities, reverse splits, and the 2022 VXX issuance halt, as I recall).

**Years.** Use all allowed years. Rolling 20-session statistics must not reach into 2021, so 2022 moments start once the lookbacks fill.

**Power.** If the ±6 on 907 trades is a standard error, per-trade SD is about 180 cents. A class of about 700 clustered moments then has a standard error near 8–10 cents. The map can therefore see gaps of about 25 cents or more, and nothing smaller.

## 2. Learning design (only if the map passes)

**Explicit features first; encoder later, if ever.**
- **Sample size:** you have about 1,500 sessions, not millions of samples. The 20 symbols mostly share the same minutes, so effective sample size is far below the row count.
- **What an encoder would learn:** at this signal-to-noise, a conv net or transformer learns volatility, time of day and symbol identity first. It will look good on a three-class target and add nothing on direction.
- **Feature set:** about 12 explicit features, all sign-normalised:
  - against-wick, with-wick and body for each of the last 4 five-minute bars;
  - K over 4 and 8 bars;
  - "wasted effort" (sum of against-wicks over net progress);
  - Shrink;
  - an efficiency ratio (net move over the sum of 1-minute ranges, 20 minutes);
  - distance from, and bars since, the push extreme;
  - relative volume in wick bars versus body bars.
- **Encoder condition:** try one only if the explicit features pass. Use a small 1-D conv (under 10k parameters) on 12 five-minute candles, and require it to beat the explicit model on the same folds by a pre-set margin. I expect it will not.

**Targets and labels.**
- **Three classes:** keep them for the map only. For learning they waste magnitude, and "stall" is mostly a volatility label, which is easy to predict and will dominate the loss.
- **Two heads instead:**
  - the signed 30-minute move in u, clipped at ±3 (direction);
  - the absolute move in u (size).
- **Baselines:** score the heads separately, against "always continue" and against a volatility-only model.
- **No look-ahead:** features use closed bars only, labels start at the next 1-minute open, u comes from past sessions, and all scalers and knots are fit in-fold.
- **Overlap in time:** use walk-forward folds by date with a 5-session embargo. Keep one moment per symbol per 30 minutes, or weight by one over the overlap count.
- **Overlap across symbols:** all symbols for a date go in the same fold. Pretraining on QQQ for day D and testing SPY on day D is leakage, because the labels are nearly the same.
- **Final SPY money tuning:** fit at most 1–2 numbers (a skip threshold or a size multiplier on frozen N6). Do not fine-tune a network on about 900 trades.

**Candles-first without hard-coding.** "Candles first, RSI as modifier" is a hypothesis, so test it rather than build it in.
- **Blocks:** fit nested models on the same folds, with a separate ridge penalty per block chosen by inner CV:
  - M0: N6's momentum and context inputs;
  - M1: the candle block alone;
  - M2: M0 plus the candle block;
  - M3: M2 plus interactions.
- **Interactions:** compress the candle block to 1–2 scores in-fold. Multiply them by four modifiers (RSI zone, band position, trend side, run size), giving 8 terms rather than 240.
- **Reading the result:** the trader's claim holds only if M1 is at least as good as M0 and M3 beats M2 out of sample. If M0 is as good as M2, the claim is false in this data.
- **Importance:** judge it by drop-one-block out-of-sample loss, not by ridge weights; the "RSI = 100" table says little with correlated inputs.

**Honest evaluation.**
- **Past data:** it gives kill decisions and stability checks (two halves, leave-one-year-out, sign agreement on single stocks and GLD/TLT). None of that is a pass. Held-out symbols show a mechanism generalises across instruments, not across time, because they share the same days.
- **Reserved 2021:** it is a calm year, where N6 makes nothing and wicks are small. It is a weak test for a volatile-day effect. I would not spend it here, except as a later "does no harm" check.
- **Forward block (Nov 2025 onward):** this is the real test, and the power is poor.
  - N6 makes about 235 trades a year.
  - A skip rule removing 20% of trades has a standard error on kept-minus-skipped of about 450/√n cents.
  - That is 15 cents on the past 907 trades and 29 cents on one forward year.
  - Skipped trades would have to be about 50 cents worse to show in about two years. A 25-cent gap needs close to a decade.
- **What to confirm forward:** make H1 on the broad moment set the confirmatory test, pooled over SPY, the single stocks and GLD/TLT in u, with day clustering. Report the N6-plus-skip money result, but do not lean on it before about 500 trades.

## 3. My ideas

- **Stall as a volatility-versus-price problem.** After four big bodies, the ATM option is at its most expensive. You have quotes, so compute the straddle-implied move for the next 30 minutes and compare it with a forecast of realised range. "Skip when the priced move exceeds the forecast move" attacks trade 6 directly and may do more than any wick feature.
- **Confirmation entry.** Both worst trades were entered at the most stretched close. Run one named test: enter only if price trades beyond the signal bar's extreme within the next 5 minutes. It gives up some of the continuation and skips stalls. It is close to things that failed, so one test and done.
- **VWAP inside the bar.** Turnover over volume gives each 1-minute bar's VWAP. Where the VWAP sits between low and high, and close minus VWAP, show where trade actually happened. It is the only sub-minute information you have and is a volume-weighted wick.
- **High/low order.** Inside a 5-minute bar you can compute which minute made the extreme and how long ago. Inside a 1-minute bar you cannot know; do not infer it from OHLC.
- **Volume at the wick.** Measure the share of the bar's volume in the minutes that formed the against-wick. A heavy share suggests absorption; a light one suggests drift.
- **Wick location.** Record whether an against-wick poked through the prior-day or session high/low, or the opening range, and closed back inside. C5/C6 only look 5–19 minutes back.
- **Event clock.** Trade 3 was in a Fed press conference. Trade 6 was, if I have the time right (please check), about 20 minutes after the tariff-pause headline. A "minutes since event or range shock" input may explain these better than wicks, so run the wick effects with and without it.
- **Bigger lever.** Calm days are most trades and earn −2 ± 6. A volatility gate known at entry probably does more than wicks. That split was found on used data, so it also needs forward proof.

**Why the wick line may not pay.**
- **Already in the model:** wicks are in N6 with weight 9, and a 5-minute against-wick is a 1-minute pullback that the 1-minute band position and acceleration already see.
- **Prior failures:** many bar-shape tests have failed, and the trader's own reversal rule counted but did not pay.
- **Chart read:** the blind read by the trader's method scored 30% against a 35% base rate.
- **Selected anecdotes:** the two worst trades were picked by outcome; the same wicks surely appear in winners.
- **Economics:** N6 itself is +9 ± 6 and break-even in options. Even a good filter lifts it by an amount you cannot verify for years.

## 4. Traps

- **Selection on outcome.** For every wick pattern seen in a loser, count it in all entries before believing it.
- **Inflated n.** Twenty correlated symbols at 5-minute sampling is not 20 times the data. Use day-block inference everywhere.
- **Stall flattery.** Three-class accuracy rises with any volatility proxy. Demand a gain on direction and on money.
- **Bad prints.** Wicks are the feature most sensitive to data quality. Free feeds (single-venue versus consolidated) give different highs and lows. Recompute the wicks from 1-minute closes only as a robustness version, and require the same sign.
- **Untradable entry.** Outcomes measured from the signal close overstate results. Use the next-minute open.
- **Threshold forking.** The 0.4 ATR, K ≥ 2 and 1.0u values are fixed before outcomes are seen. Any later change is a new, exploratory registration.
- **Changing the entry set.** Adding wick inputs to the score changes which moments are in the top 2%, which makes it a new model with no history. Keep N6 frozen and test a one-parameter overlay.
- **Flat 9-cent cost.** The same stall costs a same-day option far more at 15:00 than at 10:30. Cents on the underlying hide this, so check with real quotes by time of day.
- **Calls versus puts.** Pooling is fine for power, but down pushes are faster and skew differs. Report the sides separately and require the same sign.
- **Reserved data.** Do not open 2021 or the Nov 2025 onward block for this line unless the map passes every rule above.