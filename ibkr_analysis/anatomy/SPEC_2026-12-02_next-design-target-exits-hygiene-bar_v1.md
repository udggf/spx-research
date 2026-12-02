# Specification for the next design: what it is scored on, the exits, data hygiene, the entry bar

**Status:** on paper. Claude, 2 Dec 2026, about 22:05 AEST (train2 clock). **Revised about 22:40 AEST after Antigravity's tasks T1, T2, T3 and its audit of this file** (section 8 lists every change). Plan items 1, 2 and 3 of `PLAN_2026-12-02_next-design-mitigations_v1.md`. Nothing here is fitted or run. The owner says go before anything is built.
**Rules in force:** no fitting; both reserved years (2021; 2 Dec 2025 to 2 Dec 2026) excluded from everything; numbers below that come from data are taken from the allowed training rows only (Dec 2018 to 22 Dec 2020; 10 Jan 2022 to 19 Nov 2025).

## 0. The owner's decision on the scalp exit (2 Dec 2026)
"It is allowed. Quick scalp might exist for a sudden rebound or drop within a minute, from low to high or vice versa, and quick exits."
**How this specification reads it (for him to correct):** the scalp stays, as a trade of its own for one situation: price snaps off an extreme within a minute or a few, he takes the snap and is out quickly. It is NOT the default way out of any trade that happens to be entered at the edge of the band, which is what the old exit code made it.

## 1. What went wrong, now with numbers (autopsy; Antigravity T3a)
- The old "quick target" exit left as soon as the 5-minute band was stretched 0.85 in the trade's favour with a profit of 0.30 of a 15-minute range and a stalling bar, with a stop far away. On entries made at the band's edge (98% of the old tree's trades) **that shortcut took 43% of all exits and 75% of the winning exits.**
- **It added no money and changed the shape.** On stretched SPY entries: with the shortcut 58.8% winners, +96 / -132 cents, mean +1.8; without it 46.0% winners, +149 / -124, mean +1.5. Over all 31,763 SPY rows the shortcut took, the mean before and after removing it is +88.95 against +88.96.
- The fitting loss (Huber, width 75 cents) counted a 150-cent loss and a 450-cent loss the same, so the model read the first shape as profitable (+33 where the true mean was -7). The exit made the shape; the loss mistook it for an edge.

## 2. Item 1a. The exits
Four named exit styles for each side (eight actions, was six):

| Style | What it is | Change from the old code |
|---|---|---|
| **Scalp** | The owner's quick trade on a sudden snap | New, split out of "quick target". Rules below |
| **Target** | Take profit at about one 15-minute range (0.75 to 1.50 of it, as now), stop under the 15-bar extreme, the 20-minute "going nowhere" rule | The 0.85 band shortcut is REMOVED from it |
| **Midline hold** | As now | Unchanged |
| **Runner** | As now | Unchanged |

**Scalp rules:**
1. **A target and a stop of the same order.** Take profit at 0.30 of a 15-minute range. Stop at 1.5 times that from entry (0.45 of a 15-minute range), on a close.
2. **A clock.** Out at the close of the 10th minute if neither was hit. In Antigravity's diff (`sim_4_exit_styles`): `q - ent_k >= 9 -> ex_k0 = q + 1`, with the same end-of-day guard as the other styles.
3. **No hard-coded situation.** The scalp is available at every decision; when it is worth taking is for the model to learn.
4. **Outcomes do not look ahead.** The frozen-future test passes for all eight actions.
- The three numbers (0.30, 1.5, 10 minutes) were stated before any outcome was computed and are not tuned. If the owner's own numbers differ, his replace them before the dataset is built, not after.

## 3. Item 1b. What the model is scored on
1. **The target is the real outcome in cents.** No floor at -150. No transformation that treats a large loss as a small one.
2. **Extreme values.** Antigravity's T1 inspected every outcome beyond 1,500 cents (1,662 decision rows on 86 dates): **all are real moves, none a bad print** (March 2020, the April 2025 tariff days). No row is removed. Outcomes are capped symmetrically at the 0.5% and 99.5% points of the allowed training rows, **one absolute bound for each symbol** (IWM holds 41% of the extremes, so a single bound would clip it more than SPY). Symmetric is the point: a cap on losses only is a built-in answer.
3. **The loss is squared error.** It fits the mean, and the mean is the money. A robust loss may be used only if it passes check A; Huber with a width of 75 does not.
4. **The model is chosen on the mean cents of the trades it takes**, reported with the average winner, the average loser and the break-even win rate. Win rate alone is never a criterion.

**The "no built-in answer" checks, done on the outcomes before any fit (allowed rows only):**
- **A. Location.** For each action and symbol: the constant that minimises the chosen loss on the CAPPED target must be within 3 cents of the plain mean of the UNCAPPED real outcomes. So a cap cannot hide a shift of the mean on a lopsided action such as the runner. If it fails because of the cap, the cap is widened to the 0.1% and 99.9% points, then removed; the loss is not changed to make it pass.
- **B. The sum of the two sides.** For each exit style: the mean outcome of the call action plus the mean of the put action, over all rows, minus the drift allowance, must be zero within two day-clustered standard errors. **Drift allowance** = the average move of the symbol per minute over the allowed rows, times (average minutes held by the call minus average minutes held by the put). Without it a market that drifts up, held a little longer on one side, would stop the build for half a cent to two cents that is not a fault.
- **C. By band position.** The same as B in ten bands of the 5-minute band position. This is where the old trap lived.
- **D. Win rate against mean.** For each action and band the win rate and the mean are printed side by side. A cell with a win rate above 60% and a mean at or below zero is listed by name in the design plan.
- A, B and C are pass / fail. A failure stops the build until the target or the exit is fixed.

## 4. Item 2. Data and day-memory hygiene
1. **Duplicate inputs removed** (Antigravity's indices 64 and 66). 68 inputs.
2. **Day-level inputs** (prior-day VIX, its 5-day change, the opening gap, the daily RSI) become three bands each, the boundaries being the terciles of the allowed training rows, computed once.
   - Why, from T2: 68.5% of the old tree's leaves sit under a split on one of these inputs; of those, 10.7% cover 10 days or fewer and 21.4% cover 20 or fewer (against 0.1% and 0.8% for leaves that use none). Among small leaves under such a split the median is 11 days. "It isolates single days" is partly true: one-day leaves are rare (0.11%); clusters of a few days are common.
   - What is kept, also from T2: as a LEVEL (calls plus puts) these inputs carry a real, steady meaning (how big moves are when VIX is high, and so on). Three bands keep that and remove the ability to pick out dates.
3. **A leaf must cover many days.** After any fit every leaf is audited for distinct dates among its training rows; the minimum is 30. The fitting minimum of rows per leaf starts at 1,500. If the audit finds a leaf under 30 days the row minimum is raised and the fit repeated. A structural rule, never tuned on results. Antigravity's T2 checks this floor against the measured rows per day and agrees with it.
4. **The 100-minute ("5-minute") band restarts each day** (T3c). Its average and width are computed within the trading day only (at least 10 bars, so valid by 09:45, full by 11:10).
   - Why: carried across the overnight gap it called 34% of 09:45-10:25 moments "stretched", tracked the opening gap (correlation 0.47; 0.67 on gap days), and on gap days pointed the OPPOSITE way to the within-day picture 19% of the time. Within the day the share is 23% and the tie to the gap is gone (0.02).
   - This changes every input built on that band (position, width, slope, midline hold) and the midline exit that reads it. It is part of the dataset rebuild.

## 5. Item 3. The entry bar, fixed in advance
1. **Score = the predicted cents of the best of the eight actions**, the average over the seeds. The old "70% of seeds agree" rule is dropped (the seeds agreed 99.6% of the time).
2. **Enter when both hold:** the score is in the top 2% of the scores of the previous 60 scored days (about 1.4 entries a day), and the score is above the cost of the trade. **Cost = 9 cents of SPY move a trade**, the reference the running books and the reserved-year plan use (1.3% of the next-day at-the-money SPY option's price). The earlier draft's 5.7 cents was the same-day SPX figure and is not used.
3. **One position at a time. No daily cap and no gap** (the owner's rule).
4. **Logged, not gated:** the share of each of the eight actions among the entries. Under squared error a high-variance action (the runner) can win the "best of eight" more often than it should; if one style takes over, that is reported at the read, not tuned away before it.
5. No other rate is tried. A design that trades too little to reach the goal is a new design with its own plan.

## 6. What is not in this specification
- The model family and its settings: the design plan, written after the owner's go on items 1 to 5.
- The owner's reads: Batches A, B and C found none that works alone (29 checks, chance level; Batches B and C audited by Antigravity: hold). None goes in as new information. The two worth a place are ALREADY among the 68 inputs: the hourly flip flag ("hourly candle turning up") and the 1-minute, 5-minute and daily band positions ("stay in when the short frames are stretched your way and the daily is low"). Nothing is added for them.
- The reads of the two reserved years and their bar: `PREREG_2026-12-02_reserved-year-reads_v1.md` (plan item 5).

## 7. For Antigravity
Re-check section 8 against your four points, then audit the reserved-year plan.

## 8. Changes after Antigravity's audit (2 Dec 2026, about 22:40 AEST)
1. Check A now compares the capped target's loss-minimising constant with the mean of the UNCAPPED outcomes, with a stated fallback (widen the cap, then remove it).
2. Checks B and C carry a drift allowance.
3. The cost hurdle of the entry bar is 9 cents (SPY, next-day option), aligned with the reserved-year plan; action shares are logged.
4. Section 4.4 adopts the within-day band (T3c); section 6 notes the two reads are already among the inputs.
5. From T1: no row removed; the cap is one bound per symbol. From T2: the numbers behind the three-band rule and the 30-day floor. From T3a: the numbers in section 1. From T3b: the scalp's clock index.
