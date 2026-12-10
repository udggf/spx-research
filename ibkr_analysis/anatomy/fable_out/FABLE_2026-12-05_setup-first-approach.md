## Bottom line

Go setup-first with plan exits, but add two things your plans lack: a blind replay where the owner himself makes the calls, and a separate open module. Demote S4 to a small design step on 2018-2020 only.

My numbers below assume a 1% in-the-money same-day option costs about $5-7, risk (R) is about $1 of SPY, and per-trade SD is about 15% of premium. Check all three on the placebo before the run.

## 1. Best way to test his reading

- **Event-first, plan exits.** Only his setups, scored with stop, target and re-entry.
- **Blind replay.** Take 150 trigger moments and 150 matched random moments from 2022-2025, with charts frozen at the decision and dates hidden. He answers call, put or pass, plus a stop. Score with the fixed plan. This tests his reading itself; a rule test only tests my coding of it.
- **Labels are his.** He writes the setup in his own words and signs off on 30 cut-off charts from 2018-2020 before any code.
- **The open.** Your plan cannot enter before 09:40 (two 5-minute candles), so it skips where his record says his edge is. Add an open module: 1-minute candles 09:31-09:40, with levels known before the bell (prior-day high, low and close, pre-market high and low, $5 numbers).
- **Honest prices.** Buy at the ask and sell at the bid, from quotes 5 seconds after the signal. Skip if there is no two-sided quote or the spread is over 3% of premium, and count the skips.
- **His record.** Never train on it. Use it to define the setup, and to check coverage on all his entries, winners and losers, against the chance rate. If the detector catches both equally, it misses what matters.

## 2. Order

1. Owner definition and blind replay.
2. S4 cut down: votes counted at trigger events only, on 2018-2020 SPY bars, scored in R, to choose the confluence count (1, 2 or 3).
3. The setup-first plan test.
4. A learned model only after a pass, and only with 500+ events.

S4 as written repeats the every-5-minutes, fixed-hold method the owner doubts. It also picks votes on 2022-2025, the same years the plan test is judged on.

## 3. Controls

Keep the placebo, trigger-only and plan vs fixed hold. Change or add:

- **Placebo:** 1,000 draws, not 5. Each draw borrows the stop distance of the real setup it matches, since a random entry has no touch candle.
- **Fake levels:** the same trigger at shifted levels (round numbers moved $1.70, look-back levels moved 0.3 of a daily range). This killed the earlier level models, so it must be here.
- **Trend-only:** reading 1 true, random time. This shows whether the result is just drift.
- **Splits:** calls vs puts, first entries vs re-entries, open vs rest of day. Reported, not selected on.
- **Planted effect:** a planted +5% must be found at least 80% of the time.

## 4. Sample size and pass rules

- **Count:** about 970 sessions. Expect 150-400 setups, not 1,900.
- **Detectable effect:** at 150 trades the standard error is about 1.4% of premium, so about +4% is detectable. At 300 trades, about +3%.
- **In SPY terms:** that is about 0.2-0.25 R, or 20-25 cents. The scorecard edge was 12 cents gross and about 3 cents net, which would need thousands of trades. So this test can only pass if setups plus plan at least double the old edge. That is the real hypothesis.
- **The +5% bar is too strict:** a true +5% edge passes a "mean at least +5%" rule only half the time.

Pass rules I would use:

- mean at least +3% of premium after real spreads;
- 5% lower bound above 0;
- above the 95th percentile of placebo means;
- above fake levels (or rename the edge honestly);
- at least 150 trades;
- positive in 3 of 4 years.

Then one reserved test on 20 Nov 2025 to now (about 50-100 trades), with its rule fixed today: mean above 0 and at least half the design mean.

## 5. Fairness

**Too strict:**
- the +5% bar on an in-the-money option;
- no open;
- 5-minute closes only;
- rules written by me rather than him.

**Too kind:**
- The 70th percentile must be trailing (prior 250 sessions), not full-sample.
- "Trade price of the minute after" may be a bid-side print.
- The readings were chosen because the tree liked them on these same years.
- The count dry run can become tuning. Pre-write the one fallback (confluence of 1 or more if under 150 setups).
- Scoring his profitable days only is hindsight.

**Data facts:**
- SPY had no Tuesday or Thursday same-day expiry until about April-May 2022. Skip those days.
- 2021 had same-day expiries only on Monday, Wednesday and Friday, and a thinner market, so it is a poor reserve year.

**Money:** +5% on a $600 option is about $30 a trade. That is not 10x. Declare an at-the-money version now as the secondary result.

## 6. Plan

1. Owner writes the setup and marks 20 of his own trades, winners and losers. Ask whether his re-entry is same side or a flip.
2. Code it. He signs off on 30 cut-off charts from 2018-2020. Freeze.
3. Build two modules: open (1-minute, 09:31-09:40) and day (5-minute, 09:40-14:00).
4. Make all thresholds trailing.
5. Choose the confluence count on 2018-2020 SPY bars only.
6. Fix prices: ask in, bid out, spread filter, skips counted. Same-day options only; drop the next-day switch.
7. Count-only dry run, with the one pre-written fallback.
8. Measure the placebo SD and write the power statement.
9. Rehearsals: look-ahead spoil, planted +5%, shuffled days.
10. Blind replay with the owner (300 moments). His takes must beat his passes.
11. One run on 2022-2025 with all controls.
12. Apply the pass rules in section 4.
13. One reserved run, 20 Nov 2025 to now.
14. Start a forward log today: a timestamped call before each entry, 1 contract fixed. This also treats the bet-size leak.
15. Only after a pass: a small model or a sizing rule.

## Keep, change, drop

- **Keep:** event-first, plan exits, real options, trigger-only, plan vs fixed hold, block bootstrap, dry run, spoil test, one run.
- **Change:** pass bar, placebo, price source, percentile windows, the open, who writes the labels, use of his record.
- **Drop:** S4 as a gate, vote A, the next-day expiry switch, and "beats placebo by 5 points on 5 draws".