# Independent review of the 0DTE / 1DTE programme (1 Dec 2026, v1)

Reviewer: an agent that ran none of the tests. Read cold: `CYCLE_LOG_0dte_v1.md` (all 832 lines), `ag_HANDOVER_CLAUDE_2026-12-01_v1.md`, `ZDTE_INVENTORY_2026-11-26.md`, `ZDTE_LITERATURE_2026-11-26.md`, `ROADMAP_0dte_v1.md`, `BRIEF_ANTIGRAVITY_2026-12-01_findings_v1.md`, `PREREG_2026-11-26_zdte-search_v1.md` (Z1-Z14), three other 26-27 Nov pre-registrations, four scripts and two small result files. Nothing was run except light arithmetic. No file was changed. No May - Oct 2026 data was loaded.

## Verdict in six lines

1. The honesty of the work is good. The direction of the work is wrong: about 20 of today's 30 cycles ask one question, "which way does SPY go in the next 15 to 60 minutes", and that question has now been answered about 40 times in two weeks. The answer is 3 to 4 cents on SPY at best. The trade costs 5.7 cents. The goal needs 12.
2. All three tracks the roadmap lists as open (order flow, lean map by period, option-chain inputs) are that same question. Two of them were already tested on 26-27 Nov and the roadmap does not know it. Cycle 21's result file shows 0 of 221 cells found.
3. The binding constraint is not a better signal of the same kind. It is the cost floor of one option round trip (one tick of spread plus commission, divided by a delta of 0.5, is about 5 to 6 cents on SPY whatever the expiry) against leans that public information gives at these horizons (4 cents or less).
4. The only place in the whole record where a measured lean is larger than the measured cost is the day horizon on special days (close-drift signal days, fear-dip mornings). Those were closed, or left on paper, on option tests too small to tell +10% from −10%.
5. The goal arithmetic is stated wrongly at the top of the log, the cost figures left out commission until 13:27 today, and the "sealed data" list in the handover has at least two false entries.
6. Move the effort from "15 minutes, many trades" to "one position a day at most, day-level signal, next-day (1DTE) contract, judged by lean minus cost on the index". Tell the owner plainly that every leg known today adds up to well under a quarter of what 10x a year needs.

---

## A. Method

### What is sound
- Designs are written before results, the primary cell is named, failures are logged as failures. [every "design" section]
- The two agents caught two real bugs in each other's work: the circular time-shift control that paid the model for a move it had not yet seen [Audit note, 10:04], and the "bid must exist" filter that dropped the calendar's losing trades [Audit of cycle 11]. Both changed a verdict.
- The index-level fast gate [Cycle 13 result, "Kept as a tool"] and the cost map [Cycle A4 result] are the two best tools built today. They should have come first, not on cycle 13 and cycle A4.

### Arithmetic checks
- **"5.7 cents to break even": consistent.** Quote loss 1.59 cents of premium plus $1.40 commission (1.40 cents) is 2.99 cents. Divided by a delta of 0.50 that is about 6.0 cents at the sample's own SPY price (the table's 0.0083% implies about $720) and 5.6 cents rescaled to $680. [Cycle A4 result, table 1]
- **"About 12 cents for the goal": consistent** with +3% of premium after costs. 3% of a $1.13 premium is 3.4 cents; divided by 0.5 is 6.8 cents; plus 5.7 is 12.5 cents. [Cycle A4 result, section 4]
- **One loose figure:** "$1.40 = 1.57% of a $113 premium" [handover, row 9]. $1.40 / $113 is 1.24%. The 1.57% is the average of $1.40 / premium over all entry times, which is pulled up by cheap late-day options. The all-in loss is 3.52% as an average of percentages and 2.65% as dollars lost over dollars paid. Both are right; say which.
- **The goal line at the top of the log is wrong.** "2 trades a day at 30-50% of the account, +2 points a trade after costs, compounds to roughly 10x" [log, line 5].
  - Before any allowance for swings it gives 20x (30%) to 140x (50%), not 10x.
  - With the real swing of a 15-minute at-the-money trade it gives a loss. Cycle A4 measured a standard error of 2.34% on 186 random trades, so one trade swings by about 32% of premium (38% from the 200-seed spread). At 40% of the account that is a 13% account swing per trade. The drag from swings is about 2.0% a day, against 1.6% a day of expected gain. The typical path shrinks.
  - The line is true only if every trade is bracketed at about +8% / −11%. Later cycles dropped that exit.
- **The roadmap's line holds:** 5 trades a day, 10% of the account each, +3% net. Expected gain 1.5% a day, drag about 0.3%, net about 1.2% a day, about 20x a year. About +2.5% net gives 10x. [Roadmap, section 1]
- **Commission was missing from every option result in cycles 0 to 9c.** `confluence_bench_v1.py` returns bid / ask − 1 with no fee. So "mean at bid > 0" bars were about 1.2 to 1.6 points too easy, and cycle 9's "first positive cell, +1.6%" [Cycle 9] was about zero after commission before any control was run. Nothing passed, so no harm, but early log lines such as "the SPY spread is about 1 point" [Cycle 2b result] understate the cost by more than half.
- **The yardstick moved.** "Goal" is 0.015% of the index (10 cents) in cycles 13 to 18 and in the findings brief, 0.018% (12 cents) in A4 and the roadmap, and cycle 19's gate is 0.012% (8 cents). A signal exactly at cycle 19's gate earns 8 − 5.7 = 2.3 cents on SPY, about +1% of premium a trade. That is a tenth of the goal, not the goal. Passing a gate and reaching the goal have become different things.

### Leakage and look-ahead
- Found and fixed today: circular null; context inputs normalised over 2017-2026; best epoch chosen on the scoring months. Found on 27 Nov: the strike-range leak. Good.
- **Still open: zero delay.** The bench buys at the quote of the decision minute itself, and the index gates measure from the same bar the signal is built on (`cycle21_lean_map_v1.py`, `fw = S[m+h]/S[m]`). Inventory rule 7 requires one minute of delay. For chart signals this hardly matters. For order flow it matters a lot: the 26 Nov order-book test found the information is gone within a minute (see B1). A one-minute-later entry exists as label `c19d` in `conf_nulls_v1.py`. Make it the rule, not a side row.
- Cycle 17 notes that a nearly untrained network scored +0.040 correlation on the same two months [Cycle 17 result]. That is most of the "lean" (+0.051). It points to something trivial about March - April, not to order flow. It was noted and then cycle 19 was run anyway.

### Gates that a real effect could not pass
Inventory rule 4 says: if the test cannot reach its bar even when the effect is real, do not run it as pass / fail. Three of today's closures break that rule.
- **Cycle 16 (close-drift signal, SPX call, 72 trades).** One trade swings by about 120% of premium, so the standard error of the mean is about 14 points. "t ≥ 2" needed a mean of +28% a trade. "Above zero without the best 3 of 72" needed roughly +15%. The index lean (0.09%) predicts +6% to +12%. The test could not pass. Result −10.0% (t −0.71) is 1.4 standard errors below the prediction. It says nothing either way.
- **Cycle 15 step 2 (last half-hour fade, one trade a day).** Standard error 5 to 6 points; expected net edge about +4% on SPX. Uninformative, as the log half admits ("for information only").
- **Cycle A1 (debit spread with the day's move, 203 trades).** The with-minus-against gap is +1.16 with t +0.08, so its standard error is about 14.5 points. The 2016-23 gap was about 21 points. The test cannot tell "gone" from "fully there".
- "Above zero without the best 3 trades" is harmless on 900 trades and close to impossible on 70 trades of a long option, where three trades are a fifth of the result by design.
- **Cycle 20's neighbour rule** (3 of 4 neighbouring minutes above 5.5 cents) fails a true 6 to 8 cent effect about half the time, because each neighbour has a standard error of about 4.6 cents. The closure is still right for another reason: the five entry times average 4.4 cents, under the cost. [Cycle 20 step 1 result]

### Gates that were about right
- Cycles 13, 14, 17, 18, 21: index level, years of data or all minutes, t ≥ 2.5 to 3. These had enough power for a goal-sized effect and found none. These closures are solid.
- Cycle 9c's one read of the second half: 808 trades, standard error about 1.3 points. Fair, and it failed clearly (−2.97%, gap −3.43). [Cycle 9c, the ONE read]

### Data re-use
- **SPY Nov 2025 - Oct 2026 is not a holdout in any strict sense.** Before today: 37 looks for direction books [log, line 11]; the old bot was built on it [Inventory, section 1]; Z1, Z3, Z5, Z14 read the full year; on 26 Nov the order-book test fitted and read 30 Apr - 29 Oct 2026, and the option-implied-direction test used 1 May - 29 Oct 2026 as its read half. Today: cycle 9c's read and the A4 cost map. "Unread half" is true only per frozen rule.
- **March - April 2026 has been scored five times for order flow** (laptop run, Colab run, cycle 14, cycle 17, cycle 19 pending), once with the epoch chosen on those months.
- **The last sealed SPX set (Group B) was opened eight minutes after its Stage 1 result**, on a rule that was the best of 36 cells, with the owner's approval but with no audit by the other agent. [Cycle 10 Stage 1 / Stage 2] An hour later the same agent's other Stage 1 "qualifier" was voided for a pricing bug. [Audit of cycle 11] The Group B read happened to be clean, but the order of events was luck.
- No untouched SPY or SPX intraday quote history is left. Forward paper is the only clean confirmation. The programme says this and then keeps designing "one read of the unread half" gates as if it were not so.

### Factual errors and contradictions in the record
1. **Handover section 3: "SPY EOD 12-year chain 2024-2025: 100% sealed / never loaded".** False for the programme. Z2 used that file for 2018-2025 (`PREREG_2026-11-26_zdte-search_v1.md`, Z2 "Data"), and the dip-buy and fear-dip call tests used it for 2014-25 [Inventory rows 70-71]. It was never loaded by Antigravity today. That is all.
2. **Handover section 3 and cycle 19: May - Oct 2026 "unread for order flow", "spent ONLY for" the cycle 9c picks and the A4 cost map.** Both false for the programme. Z1, Z3, Z5 and Z14 read those months, the 26 Nov option-implied test used them as its read half, and the 26 Nov order-book test (`PREREG_2026-11-26_orderbook-seconds_v1.md`) fitted on 30 Apr - 31 Jul 2026 and read 3 Aug - 29 Oct 2026, on the same one-second feed.
3. **Roadmap track 3: option-chain inputs "never fed to a direction test at minute level".** They were, twice: 26 Nov on the SPY chain (15-minute AUC 0.504) and 27 Nov on SPX quotes (0.49 to 0.52 after the leak fix, "line closed").
4. **Cycle 15 design: the last-half-hour fade "was never tried with options".** Z5 did exactly that on 26 Nov on the same SPY year. The inventory was written an hour before the Z-series and never updated.
5. **Log line 5:** the goal arithmetic, above.
6. **Cycle 16 reading: "decay takes more"** than the drift. Its own control shows a 10:01 call on other days lost only 2.2% (5.7% in the second row), against a drift worth about 14% of premium. The result was noise, not decay. One contract a day summed to +$8,890 on the same 72 days, which is about +6.6% of the average premium; the sign of the result depends on how trades are weighted. The findings brief then cites this as evidence that "inventory item 6 is now dead for 2024 onward". Not shown.
7. **Cycle 10 trade counts do not reconcile.** Filed: 336 trades (Group A) and 198 (Group B). Re-check in A3: 275 and 230, explained as differing "slightly" because of a GEX filter. One count fell 18% and the other rose 16%. The verdict (fail) is the same on both, but the re-check did not reproduce the filed trade set.
8. **The one-second feed is described two ways:** 127 days from 30 Apr 2026 (26 Nov order-book file) and 247 days from 3 Nov 2025 (cycle 8 design; 26 Nov option-implied file). I cannot tell which is right. Also, that feed has a median quoted spread of 3.0 cents (26 Nov file), so it is not the full national best bid and offer. Cycles 8 to 19 never say so.
9. Clock errors of 3 hours and of 10 hours are admitted in the log. The order of filing rests on trust.

One check I made on a claim (from `cycle15_days.csv`, January 2024 to April 2026 only, 584 days): the fade is +0.013% of the index from 15:30 to 15:55 (t 1.6) and +0.005% from 15:55 to 16:00 (t 1.0). So the log's "t 2.1 to 15:55" is in line, and the last five minutes are not a separate effect. Z5 and cycle 15 disagree on the SPY year (gap 17.6 points against 2.1) only because Z5 sold at 15:59 and cycle 15 at 15:55. A result that turns on four minutes is fragile.

---

## B. Dead ends still open, or retried in new clothes

**B1. Order-flow sequence model (roadmap track 1; cycles 8, 14, 17, 19).**
- Best figure: +0.0044% of the index, about 3 cents, t 1.7, on 43 days [Cycle 17 result]. Break-even 5.7 cents. Goal 12.
- The small honest model on the same data found zero (−0.0016%, t −0.5) [Cycle 14 result].
- The 26 Nov test on the same feed found the book calls the next second (AUC 0.575), 0.520 at 30 seconds, 0.505 at 5 minutes, top picks worth half a cent. That is the prior, and it is a null.
- A nearly untrained network scored 0.040 of the 0.051.
- Even a pass at cycle 19's gate (8 cents) nets about +1% a trade.
- Verdict: dead on this data. Score cycle 19 because it is already trained, with the one-minute-later entry as the rule. Then stop. Do not spend May - Oct 2026 on it. Reopen only with a true depth-of-book feed, and even then the target is four times the best lean seen.

**B2. Lean map by period of the day (roadmap track 2; cycle 21; the "day plan").**
- `cycle21_lean_map.csv` is on disk: 221 cells, **0 found** on 2019-23. Only 6 cells reach |t| ≥ 2, fewer than chance gives. The cells with the same sign in both periods are 2 to 4 cents (QQQ minus SPY at mid-day, 60 minutes: 3.7 then 3.3 cents against a 7.2 cent cost).
- "One strategy per period" adds its parts, and no part is above its cost.
- Verdict: closed by its own rule. Do not run more signals times periods.

**B3. Option-chain inputs as leads (roadmap track 3).**
- Already tested three ways: option trade flow (AUC up 0.015 to 0.020 to the close only, nothing on 60 minutes) [Inventory rows 11, 13]; SPY option quotes (15 minutes 0.504; to the close 0.541); SPX option quotes (0.49 to 0.52).
- A 0.54 to the close is worth roughly 10 cents on SPY against a to-the-close cost of 13.7 to 20.7 cents.
- Verdict: dead before it starts. The only new piece (per-contract volume from trade bars) is the flow test again.

**B4. Chart, candle, moving-average and breadth direction.** Marked closed, yet cycles 18, 20 and 21 are the same family (the "board", "the first hour continues", 14 plain signals). Three model families and 218 inputs gave 0 to +1 point [Cycle 3 result]; 3,267 unseen picks gave +0.003% [Cycle 13 result]. Stop for good.

**B5. "Lower the cost, not raise the lean" (roadmap track 4).** A4 answered it: no contract halves the hurdle. SPY same-day 5.7 cents, one strike in the money 5.6, next-day 7.0, SPX 5.4 (4.5 at its best window). The floor is the tick plus the fee over the delta. There is nothing above the floor to rescue.

**B6. Structures with the side chosen by the confluence score** (cycles 10, 11, A1). The score follows the move; it does not lead it [Cycle 9c, "What it teaches"]. Correctly closed. A2 (butterflies away from the money) is the same bet with more legs and should stay parked.

**The pattern across B1 to B5:** every information source tried (price, candles, breadth, cross-asset, option flow, option quotes, order book, dealer gamma) gives a 15 to 60 minute lean between 0 and 4 cents out of sample. That is about forty separate measurements. A forty-first is not research.

---

## C. Closed for a weak reason

**C1. The close-drift signal (CD). This is the one I would re-test.**
- Index lean: +0.096% to 15:55 on 2016-23 (8 of 8 years), +0.091% on the sealed 2024-25 days against +0.003% on other days [Inventory row 48]. On SPY at $680 that is about 62 to 65 cents.
- Cost to the close, all-in: 20.7 cents for the same-day option, **13.7 cents for the next-day option** [Cycle A4 result, table 1]. The lean is 3 to 4.7 times the cost. Nothing else in the record has a ratio above 1.
- Why it was closed: the sealed share test had 72 days and its interval crossed zero ("it failed its test for lack of days, not for sign" [Cycle 16 design]); the option test had 72 trades and a 14-point standard error (A, above). It was never priced in the next-day contract, which the cost map shows is the cheap one for an all-day hold.
- Counter-evidence, stated: on 2016-23 real quotes the same-day call was "about break-even" [Inventory row 48], so the same-day form is at best thin.
- The proper test is in F.

**C2. "With the day's move to the close" (inventory item 6).** Declared dead for 2024 onward on A1 and cycle 16. Neither could tell. But it was never positive after costs in the same-day option even in 2016-23 (−1.1%). Proper re-test: the index move to 15:55 after a move of 0.5% or more from the open, on January 2024 - October 2026 (711 days), against the 13.7 cent next-day cost. Cycle 21 covers this signal only for 15 to 60 minute holds. It is one more hold length in a script that already exists. Do it inside F, not as its own cycle.

**C3. Last half-hour fade.** Closed on an uninformative option test after a bar that the log admits was set wrongly. I would still leave it closed: the sign was the other way in 2019-23 (t −2.0), the since-2024 figure is t 1.6 to 2.1, the result turns on the exit minute, and the best case is about +4% once a day on SPX. Record it as "not shown false", not as "does not turn into option money".

**C4. Mid-price fills.** Closed fairly for single legs (Z13, cycle 7). Not answered: a multi-leg order sent as one package. That cannot be answered on paper or from history. See D3.

Fairly closed, in my reading: buying the move (cycle 4), at-the-money iron butterflies (5b and earlier), SPX credit spreads at 15:00 (cycle 10), day calendars after the pricing fix (A3), opening drive (cycle 12), the weak-close night with next-day calls (Z1b: 156 nights, negative at mid too), multi-day put credit spreads (A5).

---

## D. Blind spots

An honest preface: inside "SPY / SPX, 0 or 1 day to expiry, long options or defined-risk spreads, cross the spread", the search has been wide. About 75 earlier families, Z1-Z15, four "routes" and today's 30 cycles leave little that is truly untried. What is left is below, ranked by my estimate of the chance it clears real costs on unseen data.

| # | Direction | Chance | Data already on disk | First cheap test |
|---|---|---:|---|---|
| 1 | **Day-level signal, one position, next-day (1DTE) contract, held to the close.** Start with CD, then C2. Judged by index lean minus the measured cost, not by 70 option trades | about 30% | CD45 scores to Oct 2025; SPY minutes and VIX to score Nov 2025 - Oct 2026 (never scored for CD); next-day quotes Nov 2025 - Oct 2026 (`claude_cache_spy1dte`) | F below |
| 2 | **More underlyings (breadth).** SPY and SPX give one bet per time slot. Single-stock and sector options with 0 to 7 days give hundreds of nearly separate day-level bets a year. This is outside the stated SPY / SPX scope, so it is the owner's decision | 15-20% for one net-positive leg | The 178-stock 0-7 day files; the 2024+ part is listed as sealed (I could not check that claim) | A cost map only, on the already-seen years: random-side cost over the size of the day's move. If that ratio is not below SPY's (about 0.05 for a next-day hold to the close), close it without touching the sealed part |
| 3 | **Execution that history cannot show.** (a) Package orders on SPX structures that are positive at mid (the 15:00 short butterfly: +$18.7 at mid, −$24.9 crossed). (b) The fee: commission is 2.8 of the 5.7 cents on SPY | under 10% that it changes a verdict | none; needs real one-lot orders, which the owner has ruled out for now | None on paper. Log it as an untested assumption, not as a closed question |
| 4 | Long straddle only when the option is cheap against VIX1D on the day | 5-10% | daily VIX1D; SPY quotes 2022-23 | One table: 10:00 straddle result by tenths of (VIX1D-implied move / straddle price). The published version of this rule went flat in 2022 [Literature, section 4] |
| 5 | Butterflies away from the money, broken-wing (A2) | about 5% | SPX quotes within 10 points only | Do not run. It is a direction bet with three or four spreads to cross |

Things I looked for and found already done, so they are not blind spots: overnight calls (Z1, Z1b), news-eve calls (Z2), Fed afternoons (Z4, Z12), day-type screen of 24 conditions (Z8, Z9), CPI and jobs mornings (Z11), last half-hour with options (Z5), opening minutes (cycle 12, Z10), delta choice (A4), gamma (several), exits (several).

Two account facts nobody has written down, both unverified by me (no network): (i) in a margin account under US$25,000 the pattern-day-trader rule limits day trades to three in five days; (ii) in a cash account, option proceeds settle the next day, so the premium bought in one day cannot exceed settled cash. "Five trades a day at 10%" fits a cash account. "Two trades at 30-50%" barely does. The owner should confirm which applies before any plan counts trades per day. Also check the broker's minimum fee per order: $1.40 a round trip assumes several contracts per order.

---

## E. The goal itself

**What 10x needs, in one number.** Growth depends on two things: how many separate trades a year (N), and each trade's edge after costs divided by its swing (call it the quality, q). At the best bet size, yearly log growth is N × q² / 2. Ten times needs N × q² of about 4.6, and about 6 at a safer half-size bet. That is a yearly reward-to-risk ratio (Sharpe) of about 2.2 to 2.5 after all costs.

**In SPY cents, for a 15-minute at-the-money trade** (one trade swings about 79 cents of SPY; cost 5.7):

| Trades a day | Lean needed | Share of account per trade | Best lean measured |
|---:|---:|---:|---:|
| 26 (every 15 minutes) | about 8 cents | 5-10% | 3-4 |
| 5 | about 11-12 cents | 10-20% | 3-4 |
| 2 | about 13-14 cents | about 25% | 3-4 |

**For one trade a day held to the close in the next-day option** (the move from late morning swings about 300 to 370 cents; cost 13.7): the lean needed is about 55 to 65 cents, 0.08% to 0.09% of the index, every day, at 25-30% of the account. Nothing unconditional comes near.

**What the known legs add up to** (N × q², generous figures, if all are real):
- Fear-dip morning call (on paper): about 5 days a year, about 0.1 to 0.25.
- CD in the next-day call (unconfirmed): about 45 days a year, quality (65 − 13.7) / 300 to 370 = 0.14 to 0.17, about 0.9 to 1.3 at most; more likely half that.
- News-eve call: positive at mid, about nothing after the spread.
- Multi-day dip-buy calls: real money on paper but outside 0 / 1 day.
- Every 15 to 60 minute idea: negative.
- Total: under 1.5 at the very best, against 4.6 needed. In plain terms the known legs, sized hard, are worth perhaps +30% to +100% a year, not +900%.

**Is the programme measuring the right thing?** Partly.
- "Signed SPY move against the cost of that hold" is the right first filter. Keep it.
- It is the wrong scoreboard. The scoreboard should be N × q² per leg, summed, against 4.6. That one number shows at a glance that a +1% edge twice a day is nowhere, and that a day-level leg with a 3x lean-to-cost ratio on 45 days is worth more than any intraday lean found so far.
- The 15-minute horizon was chosen at the start (the owner's quick exit) and never questioned. Cost per unit of swing is 5.7 / 79 = 0.07 at 15 minutes, 7.2 / 150 = 0.05 at an hour, and 13.7 / 300 = 0.046 to the close in the next-day option. The shortest hold is the dearest place to trade, and it is where about 20 cycles went.

**The binding constraints, in order:**
1. The cost floor of a single option round trip against the size of leans available from public information at 15 to 60 minutes.
2. Breadth: one underlying, so few separate bets at the horizons where lean exceeds cost.
3. Position sizing: the log's own sizing (30-50% a trade) loses money on a +2% edge. Sizing has to come from edge over swing squared; for a +3% edge on a 35% swing that is about 20% at most, 10% to be safe.
4. Account mechanics (D, last paragraph), unverified.

This is not an argument to stop. It is an argument that "find a better 15-minute direction signal" is the one route the evidence has closed, and that the search should say so.

---

## F. The single next test

**One read of the frozen close-drift signal (CD45) on the year it has never been scored on, at index level, against the next-day option's measured cost.**

- Signal: CD45, frozen, threshold 0.548262, first decision of the day, entry one minute later. Nothing refitted. Score 3 Nov 2025 - 30 Oct 2026 (needs only SPY minutes and VIX).
- Measure 1 (the lean): signed SPY move from entry to 15:55 on signal days, in cents at $680. New year alone, and pooled with the 105 CD45 days of 2024 - Oct 2025.
- Measure 2 (the cost on those days): random-side loss of the SPY next-day at-the-money option from the entry minute to 15:55, on signal days against other days, from the 2025-26 chain. This checks that signal days are not days when the option is dearer than usual.
- Added row, same script, not a separate cycle: "move of 0.5% or more from the open, held to 15:55" on Jan 2024 - Oct 2026 (C2).
- Written before the run: with about 150 pooled signal days and a day move that swings about 0.55%, the standard error is about 30 cents. If the true lean is the 62 cents measured before, the expected t is about 2.0. So this test has about an even chance of reaching t 2 even if the effect is fully real. It therefore updates a ledger; it does not "close" on a miss.
  - Pooled lean at or above 27 cents (twice the cost) with t ≥ 2, and the new year alone above 13.7 cents: the leg goes to forward paper in next-day calls at once, 20 signal days, rule frozen.
  - Between 13.7 and 27 cents: unproven; paper only if it costs nothing to record.
  - Pooled below 13.7 cents, or the new year negative: closed for good.
- Cost: minutes on the laptop. No sealed option data. One look at a year whose SPY path is already known, with a frozen rule.

**What would change my mind.**
- If the pooled lean is under the 13.7 cent cost: I withdraw C1 and D1. Then no SPY / SPX leg in the record has lean above cost except the fear dip (about 5 days a year), and the honest next step is the owner's choice between wider scope (D2), real one-lot execution tests (D3), or a smaller target.
- If it is at or above 27 cents: the programme should re-centre on day-level legs in the next-day contract and build the next ones the same way (the 24-condition screen of Z8, re-read against the next-day cost instead of the same-day call).
- On B: nothing in this test bears on it. What would change my mind there is an order-flow lean of 12 cents or more, with entry one minute late, on days the model has not seen. Cycle 19 cannot show that; its gate is 8.

Also finish scoring cycle 19, since the training is done. Say before reading it that a pass nets about +1% a trade and does not earn the May - Oct read.

---

## G. Process

1. **One live index of what has been tested.** The inventory stopped at 00:16 on 26 Nov. Since then Z1-Z15, four routes, the 27-30 Nov work and today's 30 cycles are not in it. That is why cycle 15 repeated Z5, why roadmap track 3 repeats two closed tests, and why track 1 ignores a null on the same feed. Rule: no design is filed without a line "nearest earlier test: <file>, result, why this is different", checked against that index.
2. **One ledger of data use**, one row per read: dataset, dates, who, when, what question. The handover's sealed list has two false rows. Until the ledger exists, treat every "sealed" label as unproven.
3. **Pre-registration by commit, not by clock.** The folder is a git repository. Commit the design before the script runs and quote the commit id in the log. Today's pre-registration files from Antigravity contain their own results and were last saved after the result files; clocks were wrong by 3 and by 10 hours on two occasions. I see no sign of bad faith. There is also no proof.
4. **Write the expected t in every design.** "If the effect equals the target, this test's t is about X." Under 2: run it as a measurement, never as pass / fail, and never close a line on it.
5. **Audit before spending, always.** The roadmap now says so. It was written after Group B was spent. Keep it, and extend it: a Stage 1 "qualifier" is audited by the other agent before the owner is asked for approval, so the owner approves audited results only.
6. **Commission and a one-minute delay in every figure**, from the bench up. Fix `confluence_bench_v1.py` once.
7. **One pricing rule for a missing bid.** Today it is $0 in most scripts and intrinsic value in cycle 5b. Use the larger of intrinsic and zero for a sold leg, and count each case.
8. **Stop counting cycles.** Thirty cycles in a day, most designed and run inside ten minutes, is mostly one idea tested twenty ways. The roadmap's "at most two rescue variants" rule is right; apply it to the family (15 to 60 minute direction), not to each sub-track.
9. **Change the scoreboard** to N × q² per leg against 4.6, shown to the owner at each checkpoint, with each leg's status (measured on seen data / confirmed on unseen / on paper for n days).
10. **Start forward paper the day a lead appears**, with the day count fixed. Time is the only source of clean data left, and it is free.
11. **Do not compute confirmation columns for cells that were not found.** `cycle21_lean_map_v1.py` writes the 2024-26 result for all 221 cells into the same file. Zero cells were found, so nothing was harmed, but eleven cells with t above 2 in 2024-26 are now on disk and visible. Do not pick from them.
12. Keep the cross-audit. It is the part of the process that demonstrably worked today.

---

Unsure, and said so: the true day count of the one-second feed (A, item 8); whether the 178-stock 2024+ files are untouched (D2); the account rules (D); the broker's fee floor (D); the exact swing of a next-day option held to the close (I used the index swing times delta; the option's own swing is somewhat larger). The log ends at the cycle 21 design; cycle 19 and cycle 21 results were not yet logged when I read it, and my cycle 21 figures come from its result file.

---

## Addendum after cycle 19 (same reviewer)

Written after reading the four cycle 19 sections at the end of the log, `cycle19_score_v1.py`, `cycle19_checks_v1.py`, `cycle19_tradeable_v1.py`, `conf_nulls_v1.py` (the `c19` labels), `colab_cycle8/cycle17_flow_seeds.py` and one seed's training log and config. Nothing run, no data loaded.

**Facts checked against the log: all as stated to me.** 16-seed mean. Tradable picks, entry one minute late: strongest 10% +9.5 cents (t 1.5), and its option replay met 0 of 4 controls one minute late (gap t 0.80). Strongest 5%: +22.5 cents (t 2.7); on quotes 163 trades, +4.90% at bid, +3.79% after commission, gap +13.63 (t 2.72), flip p 0.005, random-side p 0.030, later-only p 0.140, calls +6.0% (127), puts +1.0% (36), t of the mean 1.72, and +1.49% without the best 3 trades. I found no look-ahead in the training script: inputs end at the decision second, the volatility scale is a trailing window, normalisation and the cut-off use training days only, the chart inputs are switched off. One correction to my own list: the training file holds 247 days (3 Nov 2025 - 29 Oct 2026), so the cycle 8 day count is right (item 8 of my error list).

### 1. Dead end, or lead?

**It is a lead. It is not yet evidence of order flow, and by the programme's own rules it has failed once.** I said my mind would change at "12 cents or more, one minute late, on days the model has not seen". The number is there (22.5 cents). The third condition is only half met: the models did not train on March - April, but the horizon, the two epochs and above all the threshold were chosen on those days, after the pre-written threshold failed. The roadmap's own rule says "same data, different threshold is not a variant". So: I move it from "dead" to "worth one honest test", and I put the chance that it holds at 12 cents or more on fresh days at roughly 10-15% (it was about 3%).

Why not more:
- **Every control it passes is a test of SIDE. The one control that tests TIMING fails every time** (later-only p 0.27 and 0.34 for the tenth, 0.14 and 0.16 for the 5% and 2%). The with-minus-against gap, the day flip and the random-side control are all passed by any rule that is mostly long in two rising months. The book is 78% calls.
- **Puts earn nothing after commission** (+1.0% at bid on 36 trades; −1.9% on 15 in the 2% book).
- **The signal is zero at one minute and grows with the hold.** Seed 11's log: correlation with the next 1 minute +0.003, 5 minutes +0.030, 15 minutes +0.039; the tenth earns +20, +24, +36 cents at 15, 30, 60 minutes. Order-book information does the opposite: the 26 Nov test on the same feed found it strongest at one second and gone by a minute. A reading of the last 10 minutes that says nothing about the next minute and more and more about the next hour is a slow state of the day, not order flow.
- **Sixteen seeds agreeing proves the learned function is stable. It proves nothing about the days.** All sixteen share the same training days and the same 43 test days.
- The all-minutes correlation (+0.078) implies about 12 cents for the strongest 5%, not 22.5. The band between the top 5% and the top 10% works out at about −3 cents on tradable picks ((9.5 × 327 − 22.5 × 163) / 164, approximate). A result that is nothing just below the chosen line and large just above it is what a line chosen after the fact looks like.
- Three trades of 163 carry 2.3 of the 3.79 points.

**Most likely artefact:** a long-leaning, buy-the-dip reading of the day's state (the forecast leans against the last 1-30 minutes and is 78-79% long), scored on two months in which that paid (a fear-dip signal on 27-30 March, then a recovery), with the threshold then picked on the same days. Not a bug. Period plus selection.

**Cheapest checks, none touching May - Oct, in order:**
1. **Month-by-month cross-fit on the training months (the one that decides).** Same design, nothing changed: leave out November, fit on the other five months of Nov - Apr, forecast November; the same for December, January, February. Cut-off = 95th percentile of the absolute forecast on each fold's own training days. Score tradable picks, one minute late, on index and on quotes with the four controls. No score has ever been read on those 78 days and no design choice was made on them. If the effect is as measured the expected t on the index is about 3.7 (2.74 × √(78/43)); at half size about 1.9. Cost: 4 folds × 16 seeds × 6.7 minutes, about 7 GPU hours; 8 seeds a fold halves it. Bar, written now: tradable lean ≥ 12 cents with day-clustered t ≥ 2.5 over the four months, at least 3 of 4 months positive, shorts alone ≥ 5.7 cents. Under 5.7 cents overall: closed, May - Oct not spent.
2. **From the trade files already on train2 (minutes):** result by day; without the best 3 DAYS; a balanced book (strongest 2.5% of positive forecasts and strongest 2.5% of negative, cut-offs from training days) and the forecast with its training-month mean taken off. If the balanced book falls to the puts' level, it is the long lean.
3. **Placebo ensemble:** 16 networks trained with the targets shuffled across days (or stopped after 15 steps), same pipeline, same 43 days. If a placebo also shows 15-20 cents, the months did it.
4. **Distil it:** regress the 16-seed forecast on plain minute-level figures (time of day, volatility level, spread, position in the day's range, the 1/5/10/30-minute moves) on the training months. If these explain most of it, test that plain rule on 2019-2025 minute bars for nothing.

The feed not being the full national best bid and offer weakens the inputs; it cannot create a false result. It is not my main worry.

### 2. If one read of May - Oct 2026 is made

**Rule to freeze (nothing refitted; a refit is a new, untested model):**
- The 16 saved models (seeds 11-26), 15-minute output, each seed divided by its own standard deviation on days to 28 Feb 2026, mean of the 16.
- Signal where the absolute mean is at or above the 95th percentile of the training days. Write that number into the log and hash `cycle19_ens16_preds.csv` in a git commit before the read. The May - Oct forecasts already sit in that file beside the minute prices; the read is one line of code away, so the commit is the seal.
- **Both sides, as traded.** Not calls-only: both agents know SPY's path for May - Oct, so a side choice made now is contaminated.
- One position at a time; signals 09:45-15:14; entry at the quote one minute after the signal; exit 15 minutes after entry; at-the-money SPY same-day option; ask in, bid out, missing bid = $0; $1.40 commission off every trade; no stop, no cap.

**Pass bars, with the expected t if the effect is as measured (126 days, about 500 trades) and, in brackets, if it is the 12 cents the correlation implies:**
- P1, index: tradable signed move ≥ 12 cents with day-clustered t ≥ 2.5. Expected t 4.7 (2.5).
- P2, options: mean after commission > 0; both quarters > 0; > 0 without the best 3 days. Expected t of the mean 2.3 (1.3). No t bar on the mean: half a year cannot give one honestly.
- P3, skill: gap t ≥ 2, expected 4.8 (2.9); **and later-only p ≤ 0.05.** This is the control that failed; with three times the trades a real timing effect of the measured size should clear it (about 2.5 to 3 standard errors).
- P4, both sides: longs and shorts each ≥ 5.7 cents on the index, no t bar.
- All four: milestone M4, then forward paper. P1 between 5.7 and 12 cents with P3 met: real but under the goal; keep as a leg, no more reads. Anything else: closed.
- Honest power: about 60-70% to pass if the effect is fully as measured; about 15-20% if it is half.

**Does the 26 Nov order-book test spoil the read?** No, not for validity. Nothing about these sixteen models, their threshold or their rule was shaped by that test, and the statistic is fixed before the read. It does two other things: it lowers the prior (plain order-flow measures showed nothing at 5 minutes on August - October of this very feed), and it means my error list stands: the half is not "unread for order flow". Call the read "one frozen-rule read", not "sealed data".

### 3. Read now, or forward paper?

**Not now.** Do check 1 first. It is free, it is out of sample for the design, it has more power than the March - April result had, and it spends nothing. If it fails, the read is saved for something else. If it passes, make the read at once with the rule above, after Antigravity's audit, and start forward paper the same day whatever the read says.

Forward paper alone is not enough here and may not be free: this model needs a live one-second quote feed, and I do not know that one is on hand without a paid subscription. If it is not, May - Oct is the only confirmation this model will ever get, which is the reason not to spend it on a threshold chosen an hour ago.

### 4. CD45 test or order-flow read first?

**CD45 first, today. The order-flow read last.** They do not compete: CD45 is minutes of laptop CPU and spends nothing sealed. Start the cross-fit on the GPU at the same time.

By size of prize the order is the other way round, and I say so plainly: if the 5% rule were real as measured (+3.8% net, four trades a day) it is the goal by itself (N × q² about 11 against 4.6 needed), where CD is a modest leg at best. That is exactly why it gets the slower, stricter path. A claim of that size, from ten minutes of a partial quote feed, with its timing control failing and its short side flat, has to earn its one read.
