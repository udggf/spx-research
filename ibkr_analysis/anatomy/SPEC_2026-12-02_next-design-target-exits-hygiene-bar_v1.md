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
   - This changes every input built on that band (position, width, slope, midline hold) and the exits that read it. It is part of the dataset rebuild.
   - **The slope stays within the day too** (Antigravity, second audit): the change of the within-day average since 25 bars ago, or since its first value of the day while the day is younger than that. It never reaches back to yesterday's close.
   - **The width is compared with its own time of day:** the within-day band is narrow early by construction, so its width is divided by the median width at the same minute over the prior 20 sessions (not by a long-run median across all minutes, which would turn the input into a clock).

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

## 9. How the checks are computed, and what the dry run on the OLD outcomes showed (2 Dec 2026, about 23:10 AEST)
Script `n1_checks_abcd_train2_v1.py` (allowed rows only; nothing fitted). Written before the new dataset exists and tried on the old one (`ag_a16_dataset.npz`, 425,088 rows, 1,476 days, six actions). Numbers: `n1_checks_old_dataset_v1.json`.
**Definitions fixed here, before the new dataset is built:**
- **The cap:** one bound per symbol = the 99th percentile of the absolute outcome over all that symbol's actions (about half a percent beyond on each side).
- **A:** per action and symbol, mean of the capped outcomes minus mean of the uncapped; pass within 3 cents in every cell. Fallback as in section 3: the 99.8th percentile, then no cap.
- **B:** per exit style, pooled over symbols: the row-by-row sum of call and put outcomes minus the drift allowance, with a day-clustered standard error. **A POSITIVE sum beyond 2 standard errors stops the build** (money from nowhere: a look-ahead or a built-in answer). **A negative sum beyond 2 standard errors is reported as a cost of that exit and does not stop the build** (it means the exit loses a little on both sides, which is a real property of exiting after adverse closes, not a fault in the data). This one-sided reading was added after the dry run below showed a small negative sum; it is stated before any new outcome exists.
- **C:** the same in ten equal-count bands of the 5-minute band position. Stops the build if any cell is POSITIVE beyond 3 standard errors, or if more than 10% of cells are beyond 2 either way.
- **D:** printed; cells above 60% winners with a mean at or below zero are listed.

**The dry run on the old outcomes (real cents, before cost):**
- **A fails for the runner** with this cap: the capped mean is 3 to 4.3 cents below the true mean (its large wins are cut). The other actions are within 1 cent. So the new dataset will most likely need the wider cap or none; the check does its job.
- **B:** quick target -0.3 cents (z -0.6), runner +0.8 (z 0.4), midline -1.5 (z -2.1): a small cost on both sides, not money from nowhere.
- **C passes** (2 of 30 cells beyond 2 standard errors, none beyond 3). **D flags nothing.**
- **In real cents no band of the 5-minute band position pays for any exit style.** Every one of the 60 cell means lies between -3.3 and +6.2 cents before the 9-cent cost. The band position by itself is not an edge, at the edge or anywhere else.

**What the OLD scoring made of the same outcomes** (its target: scaled by volatility, cost taken off, clipped at -150 / +250, fitted with Huber 75; the level it would fit, against the plain mean of what it scored):

| Action | Where | Plain mean after cost | Level the old scoring fitted | Lift from the scoring |
|---|---|---|---|---|
| Call, quick target | price in the TOP tenth of its 5-minute band | -9.5 | +18.8 | +28.4 |
| Put, quick target | price in the BOTTOM tenth | -8.9 | +26.8 | +35.6 |
| Call, midline | top tenth | -10.4 | -1.0 | +9.3 |
| Put, midline | bottom tenth | -10.0 | -0.2 | +9.8 |
| Every other band, every action | | -5 to -14 | -16 to -38 | -5 to -30 |

**Reading:** the old scoring turned a loss of about 9 cents a trade into an apparent gain of 19 to 27 cents in exactly one place: a quick-target trade taken in the direction of a stretched 5-minute band. Everywhere else it pushed the level down. That one place is where the frozen tree made 98% of its trades. The tree did what it was scored to do.

## 10. Check A redefined before the new dataset is checked (2 Dec 2026, about 22:35 AEST; from Antigravity's audit of the design plan)
The design fits the outcome in volatility units, so the cap and check A move there. This replaces the cap and check A of section 9; B, C and D are unchanged (they are computed on real cents).
- **Volatility unit** of a row = its `dec_vol` divided by the median `dec_vol` of the rows in hand. **Scaled outcome** = cents divided by the unit.
- **The cap:** one symmetric bound on the absolute scaled outcome, all actions and symbols together. Tried in this order: the 99th percentile, the 99.8th, none. The first that passes A1 is used.
- **A1 (does the cap move the mean?):** per action and symbol: mean of (capped scaled outcome times the unit) minus mean of the real cents. Pass: within 3 cents in every cell.
- **A2 (does fitting in volatility units misstate cents?):** per action, symbols together, in each third of `dec_vol`: (the mean of the capped scaled outcome over all rows, times the mean unit of that third) minus the real mean cents of that third, with a day-clustered standard error on the real mean. Fails only where the gap is above 3 cents AND above two standard errors. If any cell fails, the volatility third becomes an input of the design.

## 11. The checks on the NEW dataset (2 Dec 2026, about 22:55 AEST): A passes, D clean, B and C tripped by a half-cent effect
`ag_n1_dataset.npz` (sha256 c6ec53c8b21172f1; 425,088 allowed rows, 1,476 days, four symbols, eight actions; Antigravity's frozen-future test: 0 mismatches on 12 allowed cases). Script `n1_checks_abcd_train2_v2.py`, numbers `n1_checks_new_dataset_v2.json` (train2). Nothing fitted.

**The eight actions in real cents (all rows, before cost):**

| Action | Winners | Mean | Average win / loss | Held | Swing (sd) |
|---|---|---|---|---|---|
| Call scalp | 53.7% | +0.46 | +61 / -70 | 7 min | 94 |
| Call target | 40.0% | +1.10 | +138 / -91 | 24 min | 164 |
| Call midline | 44.9% | -0.36 | +111 / -91 | 23 min | 165 |
| Call runner | 38.6% | +2.65 | +204 / -124 | 56 min | 244 |
| Put scalp | 51.3% | +0.01 | +63 / -67 | 7 min | 94 |
| Put target | 37.8% | -0.91 | +140 / -87 | 21 min | 162 |
| Put midline | 42.9% | -1.08 | +111 / -85 | 21 min | 162 |
| Put runner | 34.4% | -1.44 | +213 / -114 | 47 min | 234 |

- **The trap shape is gone.** No action has many small wins beside a few large losses: the scalp wins and loses about the same size, the other three win more than they lose and win less often. Every mean is within 3 cents of zero, as it should be for an exit applied to every moment.
- **A: PASS.** Cap rule chosen by A1: the 99.8th percentile of the scaled outcome (711 volatility units); worst gap 1.9 cents. (The 99th fails for the runner, 4 to 5.4 cents.) A2 passes for that rule: fitting in volatility units does not misstate cents in any third of volatility, so the volatility third is NOT added to the inputs.
- **D: nothing flagged.** No cell has more than 60% winners with a mean at or below zero. By band of the within-day 5-minute band, every action's mean stays between -5.1 and +6.1 cents.
- **B: TRIPPED by the scalp.** Call plus put: scalp +0.47 cents (z +4.4), target +0.02 (z 0.0), midline -1.57 (z -2.1, the known cost), runner +0.78 (z 0.4). By the written rule a positive sum beyond 2 standard errors stops the build.
- **C: TRIPPED for the same two reasons.** 5 of 40 cells beyond 2 standard errors (the limit is 4): three scalp cells positive (z 2.2 to 3.0), two midline cells negative. None positive beyond 3.

**What the scalp's half cent is (diagnosed from the exit minutes, same file):**
- When both sides leave at the same minute (48.6% of moments, the 10-minute clock) the sum is exactly zero.
- When the call takes its target first (25.8%) the sum is +0.5 cents; when the put takes its target first (24.4%) it is +1.2 cents (z 3.9). In words: after a quick move of 0.30 of a 15-minute range, price gives back about a cent before the other side leaves. A small real pull-back after a quick move, stronger after a quick drop.
- It is not a look-ahead (the frozen-future test is clean for all eight outcomes) and it is not a scoring artefact (this is plain cents). It is about one twentieth of the 9-cent cost.

**Where this leaves the build:** the rule as written says stop, so the build is stopped at this point and NOT waved through. Proposed amendment, made AFTER seeing the result and therefore put to Antigravity for an independent check and to the owner before it counts: B and C stop the build only for a positive sum that is beyond 2 standard errors AND larger than 3 cents (the same materiality line check A uses). Under that line B and C pass. If Antigravity finds a fault in the scalp code instead, that is fixed first.

## 12. Antigravity's independent check of the scalp sum, and the amendment to checks B and C (2 Dec 2026, about 23:10 AEST). APPROVED BY THE OWNER ("yes", 2 Dec 2026)
**Its findings (owner paste; its own script on the same file):**
- **No fault in the scalp code.** The order of the stop, target and clock tests cannot change a row; the end-of-day guard is hit on 0 of 425,088 rows; the exit is causal (0 of 96 mismatches under shocks).
- **Why the sum is positive, exactly:** because the target (0.30) is nearer than the stop (0.45), a side can never be stopped before the other side has taken its target. So whenever the two sides leave at different minutes (51.4% of rows) the WINNER left first, and the sum is the give-back of that move until the other side leaves (2 minutes at the median). A small pull-back after a sharp move on one-minute index bars makes it +0.47 cents. It reads as z 4.4 only because the error is tiny (0.11 cents): 48.6% of rows are exactly zero and the rest cover 2 to 3 minutes.
- **The split, corrected** (mine left 1.2% unclassified): same exit minute 48.63% (the 10-minute clock 32.85%, both sides stopped out or filled on the same jump 15.78%), sum exactly 0; call takes its target first 26.34%, +0.67 cents after the drift allowance (z 2.4); put first 25.03%, +1.17 (z 3.8). By symbol +0.44 to +0.51 cents.
- **A materiality line is sound,** logged openly as made after the result, with one tightening: tighter on the pooled check B than on the per-band check C.

**The amendment (replaces the stop conditions of B and C in section 9):**
- **B stops the build** only for a POSITIVE sum that is beyond 2 standard errors AND above 1.5 cents (pooled over symbols, per exit style).
- **C stops the build** only for a cell that is POSITIVE beyond 2 standard errors AND above 3 cents.
- Negative sums stay a reported cost of the exit. The frozen-future test (0 mismatches) stays the hard gate against look-ahead.
- **Under the amendment:** B passes (largest positive: scalp +0.47 cents); C passes (largest positive cell +0.80 cents). Reported beside it: the midline exit costs about 1.6 cents on the two sides together.
- **Stated plainly:** this line was drawn after seeing the result. It is defensible because the effect is one twentieth of the cost and its cause is identified, and because an independent audit looked for a code fault and found none. The owner agreed on 2 Dec 2026 ("yes" to both the amendment and the go on fitting).
