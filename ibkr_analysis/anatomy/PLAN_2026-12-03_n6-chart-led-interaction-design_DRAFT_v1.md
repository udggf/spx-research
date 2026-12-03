# DRAFT PLAN N6: a chart-led tree that learns candle and momentum together, other markets confirm only

Written 3 Dec 2026 (Claude, A-line) from Antigravity's audit and design (`AG_REPLY_2026-12-03_n5-design-ideas-and-audit_v1.md`, `SPEC_2026-12-03_non-hardcoded-interaction-map_v1.md`) and the owner's decisions of the same day. **Draft for the owner and Antigravity to read. Nothing is fitted, no code is written, no reserved period is read.** It replaces the quick N5 plan, which was stopped before any result.

## 1. Corrections to what the owner was told (Antigravity's audit; I accept all five)
1. **The "first tree as rules" numbers were wrong.** My script divided each leaf by the learning rate without taking out the starting value the library folds into the first tree. Every leaf I quoted was about 25 to 30 cents too low. Correct reading: the big leaf (143,977 rows) is about zero, not -25.7; the two "sell-off day" leaves are about +50 to +55, not +26 and +27. The sentence "nearly every moment is scored as a loser" was wrong. The description of which branches are positive (broad sell-off days) stands.
2. **"72% from other markets" is 66.8% when weighted by the actions that actually traded.** The list I gave (MSFT, HYG, XLE, TLT, IWM, GLD, VXX) was each market's total over three time windows, not the since-open columns alone.
3. **I gave the 2025 strength table without its errors.** Strongest 0.5%: -74.5 cents plus or minus 75.2 (16 days). 98th to 99.5th: -35.3 plus or minus 24.0. None of the 2025 rows is clearly different from zero. "The top is upside down" was stated more firmly than the numbers allow.
4. **"Negative without its two best days" for the one-minute tree is after cost** (-1,458 cents). Before cost it stays slightly positive (+215).
5. **"It memorised days" is one of three explanations the evidence cannot yet separate:** memorising clusters of days; 2025 simply being a different kind of year in the far tail (the single-input relations held, with the same sign and larger); or the row-by-row choice of the best of eight unequally grown actions. A contributing cause I had not seen: the other-market columns are identical across the four ETFs trained together, which gives them a built-in advantage when the tree chooses where to split.

Also accepted: my overnight repeat-shuffle rule (amendment 2 of N3) was badly built (shuffles that did not trade were averaged in as zero, so almost any first result would have read "chance"); the gate result is kept and flagged, the rule is never to be reused. The "times 1.4" correction is not adequate and is replaced (section 7). The stopped N5 code had two real faults (the second stage was fitted on leftovers the first stage had already seen, and the cap mishandled negative signals): it was right to stop it.

## 2. The question
Do the owner's reads, taken together and learnt as smooth combinations of candle shape, momentum and stretch (not as fixed yes / no rules and not one at a time), rank moments on years the model has not seen; and does that survive the cost when other markets may only confirm or cancel?

## 3. The data and how often each part has been looked at
| Block | Use in this plan | Honest status |
|---|---|---|
| Dec 2018 to Dec 2020 | Fit block of step 1 | Used as training by every tree; a test once (N4, backwards) |
| 2022 to 2024 | Check block of step 1; three of the four folds of the gate | **Not untouched:** scored by the N1, N2, N3 gates (trade results by year are known); never opened row by row |
| 2025 to 19 Nov | Fourth fold of the gate, always reported separately | Opened row by row for N2 |
| 2 Dec 2025 to 25 Nov 2026 | The single confirmation (owner's decision) | Read once for the S3 votes; May to Oct was the sealed read of the old trees; never scored by this family |
| Calendar 2021 | Not used | Untouched |

## 4. Inputs (Antigravity's map of all 112 columns; SPEC section 2)
- **Stage 1, 20 inputs, all changing inside the day:** eight continuous candle and sequence summaries over 3 to 20 bars (body of the 5-minute bar, body persistence, tail asymmetry, range expansion, progress of highs, progress of lows, lowest and highest distance from the middle line over 4 bars); six momentum and stretch inputs (position in the 1-minute, 5-minute and 15-minute bands, 5-minute slope, acceleration, 5-minute RSI, all restarted each day); six context inputs (volume against the same minute of the last 20 days, band width, distance to support and to resistance, time of day, and one three-state "larger frame" side from the daily and 4-hour bands).
- **Stage 2, 14 inputs, confirm or cancel only:** the five day-level inputs in three bands each, and nine compressed other-market factors (equity breadth, leadership of QQQ / SMH / IWM over SPY, credit against bonds and volatility; the since-open versions in three bands).
- **Dropped:** every hour-constant, half-day-constant and multi-day input found in the audit (the hourly and 4-hour stochastics, hourly RSI and MACD, daily and 4-hour tails, rolling windows that cross the overnight gap), the fixed yes / no candle flags, and near-copies.
- **No fixed yes / no rules.** The six joint reads of the owner are not coded as conditions; they are regions of the smooth surfaces the model is allowed to learn (SPEC section 3: stretch with candle rejection; velocity with candle persistence; break or stall with trend; each modulated by volume, band width, room to the wall, time and the larger frame).

## 5. The steps, in order. Each one can stop the plan
**Step 0 (optional, the owner decides): which fault was it?** The check Antigravity describes in A1: inside the training years only, score the N2 tree on days held out of each fit, for the put-target action alone and for the best-of-eight choice. If the top collapses there, it was day-memorising; if only the best-of-eight version degrades, it was the action choice; if both hold, 2025 was a different year. Reads no test-year outcome. About 20 minutes.

**Step 1: is there an interaction at all?** Three models on the same 20 inputs, fitted on Dec 2018 to Dec 2020 and scored on SPY 2022 to 2024:
- Arm 0: additive only (each input alone, no combinations).
- Arm A: smooth surfaces for the 30 mapped candle-with-momentum pairs and their modulators (ridge regression, 898 columns, penalties chosen inside the fit block).
- Arm B: a randomised-split tree of depth 4, bagged by day (10 bags of 70% of days), at least 60 distinct days a leaf.
- Verdict fixed in advance: an arm confirms the interaction if its strongest 5% of moments beat the additive arm's strongest 5% (weekly bootstrap, one-sided p at most 0.025 for each of the two arms) AND its own ranking holds (strongest 5% above the weakest half at p at most 0.05 and above zero in cents; strongest 2% above zero).
- **If neither arm beats the additive one, the plan stops here:** no stage 2, no gate, no confirmation read. I report it with the numbers and the next concrete test (section 9); whether the chart-tree line is then closed is the owner's decision, not Antigravity's or mine.

**Step 2: other markets as confirm or cancel.** Only where stage 1 is positive; stage 2 learns a multiplier between 0 and 2 from predictions stage 1 made on days it had not seen. A non-positive chart signal is never touched. One fixed number (the upper limit 2), no search.

**Step 3: null runs, then the gate.** Five full-pipeline shuffles (seeds 1001 to 1005), judged on the runs without the entry bar, each with at least 30 trades: average t within 1.0, at most one beyond 2.5, none beyond 3.5. Then the walk-forward gate on 2022, 2023, 2024 and 2025 to 19 Nov, with 2022 to 2024 and 2025 reported apart. All of: at least 120 trades and at least 15 in every year; mean above 9 cents; at least 3 of 4 years positive; after-cost total positive without the two best days; weekly bootstrap p at most 0.025 and day-permutation p at most 0.025; and the ranking checks.

**Step 4: the single confirmation.** Only if the gate passes, after Antigravity has audited the frozen models, the code and the dataset checks, and the owner says go. Dataset as in `SPEC_2026-12-03_confirmation-dataset-dec2025-nov2026_DRAFT_v1.md` with Antigravity's three additions (the 2026 daily files for VIX9D, VIX3M and the FOMC dates; no back-filling in the other-market builder; the no-hindsight test on every one of the 34 inputs).

## 6. Entry
One SPY position at a time, the first 20 sessions of a stretch scored but not traded. Enter when the score is in the top 2% of the previous 60 scored sessions AND above the larger of 6 cents and 9 cents times the day's volatility against normal (the real spread widens with volatility; a flat 9 cents starved calm years and under-charged panic days). Cost charged in the results: 9 cents; real option bid and ask at the confirmation.

## 7. Statistics (replacing "times 1.4")
Standard errors clustered by day with the small-sample correction; the decisions rest on a weekly bootstrap (10,000 sign flips of weekly sums) and on a permutation of day outcomes with the entry schedule held fixed (1,000 draws). No t value is multiplied by anything.

## 8. My reservations, to be settled before any code is written
1. **The fixed numbers have moved, not gone.** There are no yes / no cutoffs, but the summaries carry chosen constants (window lengths of 3, 4, 5 and 20 bars, clip ranges, the weights in the larger-frame side and in the credit-bond-volatility factor, spline knots at the 20th, 50th and 80th percentiles). None is searched, which is what matters, but the plan must list every one and freeze it.
2. **Step 1 fits on two years, one of them 2020.** If it fails, that can mean "no interaction" or "what 2019-2020 teaches does not carry to 2022-2024". The stop rule accepts that ambiguity; the owner should know it before agreeing to it.
3. **2022 to 2024 is the check block and is not untouched** (section 3). A pass there is weaker evidence than it sounds; the confirmation period is what counts.
4. **Arm A chooses two penalties from a grid of sixteen** inside the fit block. That is a search, though one that never sees the check block.
5. **Who codes and who audits.** Antigravity designed it. I propose that I write the code and Antigravity audits it line by line before the first run, as on N1; or the reverse. Not one agent for both.
6. **The honest odds, said before anything runs** (the owner's rule): Antigravity puts the chance of passing the gate at 10 to 15%, and of passing gate and confirmation at under 10%. I agree with the order of magnitude: every single check of these reads and the points score were at chance, and the chart-only tree found almost nothing above the cost. A pass would probably mean 30 to 60 trades a year at 10 to 20 cents, which by itself does not reach the goal. **Why run it anyway:** it is the first fair test of the owner's actual claim (the reads work together, not alone), it costs no reserved data unless it passes, and steps 0 and 1 are cheap and each ends in a clear answer.

## 9. The next concrete test if step 1 stops the plan (named now, not started)
A day-level model for the next-day option, built around the one lead that has survived every check (the dip-signal next-day call): a handful of inputs known at the close (the dip signal, breadth across the other markets, volatility level and change, position in the daily band), judged on next-day calls and puts at real quotes. Antigravity's two alternatives are on file beside it: one-second order flow at the intraday horizon, and 1 to 2 day swing setups.

## 10. What I need from the owner
1. Is this the design to code (yes / changes)?
2. Step 0, the 20-minute "which fault was it" check: run it first, or skip it?
3. Who codes and who audits?
4. Do you accept the stop rule of step 1 as written, knowing reservation 2?

## 11. Owner decisions (3 Dec 2026, "All accept approved") and step 0 as it will be run
1. This is the design to code. 2. Step 0 is run first. 3. Claude writes the code; Antigravity audits it line by line before the first run of step 1. 4. The stop rule of step 1 is accepted as written, with the ambiguity of reservation 2 known.

**Step 0, fixed before it runs** (`n6_step0_oof_strength_train2_v1.py`; descriptive; the N2 design, nothing new):
- Rows: the training rows of the N2 fold with test year 2025 (Dec 2018 to Jun 2024) and its stop block (Jul to Dec 2024). No row of 2025 enters any table.
- Five fits, each with one contiguous fifth of the training sessions held out and five sessions purged each side; every SPY row is then predicted by a model that did not see its day. One more fit on all training rows gives the "seen" tables beside them.
- Tables for the put-target action alone and for the best-of-eight choice: bands set causally (previous 60 scored sessions, first 20 unscored), real outcome in cents and in volatility units, errors clustered by day with the small-sample correction (and by week), the concentration by day of the strongest 2%.
- **Reading rule:** the top "holds" if the strongest 2% is above zero in volatility units and not more than 10 units below the 80th-95th band. Put target alone fails to hold: day-cluster memorising. Put target holds but best-of-eight fails: the action choice. Both hold: 2025 was a different year in its far tail.
- What it costs: the held-out tables include 2022, 2023 and the first half of 2024, pooled with 2019-2020, so this is one more aggregated look at the N2 design on years that step 1 uses as its check block. It is a look at N2, not at the new design.
- Antigravity has not audited this script before the run (it described the check; the audit rule the owner approved is for step 1 onward). It is asked to check it with the step-1 code.

## 12. Step 0 result (11:12 AEST 3 Dec 2026 by the server clock): by the rule, the fault was the choice among actions
Held-out days inside the training years (Dec 2018 to Jun 2024), real outcome in volatility units, plus or minus one day-clustered standard error:

| band | put target alone, held out | best of eight, held out | put target alone, seen | best of eight, seen |
|---|---|---|---|---|
| weakest half | -1.1 +- 1.5 | +3.7 +- 2.7 | -18.9 | +6.1 |
| 50-80 | -2.1 +- 1.5 | +3.6 +- 3.4 | +1.4 | +24.2 |
| 80-95 | +0.5 +- 2.6 | +7.3 +- 4.2 | +23.5 | +52.8 |
| strongest 5% | +6.7 +- 6.4 | -2.5 +- 6.0 | +80.3 | +94.6 |
| strongest 2% | +7.5 +- 7.9 | -7.3 +- 8.5 | +106.6 | +119.2 |
| strongest 0.5% | +22.7 +- 11.8 | -2.6 +- 15.4 | +144.0 | +157.0 |

- **Reading by the rule fixed before the run:** the put-target action alone holds on held-out days (strongest 2% above zero and not below the 80-95 band); the best-of-eight choice does not (strongest 2% below zero). So: ACTION CHOICE. Picking the highest of eight separately grown models favours whichever model over-reached, and the top of the ranking turns negative already inside the training years, without any 2025 row.
- **How firm:** not very. The two strongest-2% figures differ by about 15 units with an error of about 12 (1.3 standard errors). The rule gives a reading; it is not proof.
- **What is firm:** the gap between seen and held-out days is very large (strongest 2% of the put target: +107 seen, +7.5 held out). Almost everything the tree shows on the days it was fitted on does not carry to days it did not see, even inside the same years. And on held-out days nothing clears the 9-cent cost: the strongest 2% of the put target is +7.9 cents +- 10.1.
- **Day concentration is not the story:** the strongest 2% spreads over 216 to 246 days, the largest single day 3% of rows.
- **Consequence for this plan:** step 1 already scores a fixed pair of actions (the two target actions), not the best of eight. The gate, as designed, enters on the best of eight. That choice now needs a decision before part 2 of the code is frozen (question put to Antigravity in the audit prompt).
- The no-hindsight test of the new inputs: PASS, 0 of 200 rows and 0 of 40 other-market moments differ (largest difference 0). Other-market columns rebuilt without back-fill equal the A15 file on all 425,088 rows.

## 13. Antigravity's audit of the inputs and the step 1 code (3 Dec 2026): clear after three changes, all applied before the run
`AG_AUDIT_2026-12-03_n6-step1-code_v1.md`. Inputs, the build, the no-hindsight test and step 0: clean. Step 1: "NOT CLEAR" as sent, clear without a second round once these are applied:
1. **Blocker:** the ridge penalties were too weak. With every column standardised, a penalty of 100,000 still left the surfaces arm about 181 free parameters on 506 days (on scrambled outcomes it predicted four times the noise of the additive arm). The same 5-point and 16-point grids are now multiples of the number of fit rows (0.01 to 100 for the additive arm; 0.1 to 100 squared for the surfaces arm).
2. The penalties are chosen on the two target actions that step 1 scores, not on all eight (the runner's larger swings were choosing the target's penalty).
3. The strongest 2% must be above zero in cents as well as in volatility units.
Applied exactly as written in the audit (no other line changed), then the scrambled-outcome run is repeated, then step 1 is run once on real outcomes.
For part 2 the audit fixes the entry to the two target actions (call target, put target) and lists three corrections to the gate script; they are applied before part 2 goes back for its own audit.

## 14. STEP 1 RESULT (11:36 AEST 3 Dec 2026 by the server clock): the interaction is CONFIRMED on the surfaces arm; the plan continues
Script sha256 `a0b7a8d2bf83e7a1` (commit `cf346f0`, after the audit changes), run once. Fitted on Dec 2018 - Dec 2020 (145,728 rows, 506 sessions), scored on SPY 10 Jan 2022 - 31 Dec 2024 (53,856 rows). Better of the two target actions; real outcome in volatility units, plus or minus one day-clustered error (cents in brackets):

| band | Arm 0, additive | Arm A, surfaces | Arm B, random trees |
|---|---|---|---|
| weakest half | +3.5 +- 1.8 | +3.0 +- 1.0 | -0.8 +- 1.3 |
| 50-80 | +1.6 +- 1.5 | +0.8 +- 1.5 | +0.8 +- 1.8 |
| 80-95 | -3.1 +- 1.8 | +1.0 +- 2.0 | +3.1 +- 3.1 |
| strongest 5% | -2.8 +- 2.7 (-2.5 c) | **+8.7 +- 3.6 (+10.1 c +- 3.6)** | +3.3 +- 7.2 (+3.3 c) |
| strongest 2% | +0.3 +- 3.7 (+0.3 c) | **+13.6 +- 6.2 (+13.7 c +- 5.9)** | +5.6 +- 10.7 (+7.1 c) |

- **Arm A:** strongest 5% minus Arm 0's strongest 5% = +11.5 units, weekly bootstrap p 0.0032 (needs 0.025). R1: strongest 5% minus weakest half +5.7, p 0.029 (needs 0.05), and above zero in cents. R2: strongest 2% above zero in units and cents and above the 80-95 band. **CONFIRMED.**
- **Arm B:** +6.1 over Arm 0, p 0.22; R1 p 0.29. Not confirmed. All its picks are puts.
- **Decision by the rule: continue to stage 2 with Arm A.**

What this does and does not show:
1. Learnt on 2019-2020 only, the model that may combine candle and momentum ranks the moments of 2022-2024 better than the model that may only add them up, and the additive model's top is flat to negative. That is the owner's claim (the reads work together, not alone) passing its first fair test.
2. **It is a ranking result, not yet a money result.** The strongest 2% makes +13.7 cents +- 5.9 a moment before the 9-cent cost: +4.7 after cost, less than one standard error from zero. The strongest 5% is +10.1 +- 3.6, about +1 after cost. These are overlapping moments, not one-position trades. The gate decides the money question.
3. **The penalties sit at the top of their grids** (100 times the number of fit rows, for both the main part and the interactions; the held-out error inside 2019-2020 was still falling at the ceiling). The surfaces are therefore very heavily shrunk: predicted sizes are about 1 unit where the real outcome is 9 to 14. The ranking carries; the predicted size does not, which matters for an entry bar set in cents. Put to Antigravity for part 2.
4. Where Arm A's prediction comes from (share of its spread, overlapping): break-or-stall with trend (I3) 38%, the larger-frame / wall / time modulation (I5) 37%, volume and band-width modulation (I4) 6%, stretch with candle rejection (I1) 4%, velocity with persistence (I2) 2%, the additive part 4%.
5. 2022-2024 is not an untouched block (section 3), two arms were tried (allowed for in the p of 0.025), and the weakest half is positive in both linear arms, so part of every figure is the period's drift in the target actions.

## 15. Entry rule for the gate, decided by the owner (3 Dec 2026, "Yep"): rank only
Section 6 is amended. The surfaces arm is so heavily shrunk that it predicts about 1 unit where the outcome is 9 to 14, and a hurdle of 6 to 9 predicted cents blocked every trade in the scrambled-outcome run. Entry is therefore: one SPY position at a time; call target or put target only; score at or above the 98th percentile of the previous 60 scored sessions (volatility units); first 20 sessions unscored. No predicted-cents condition. The 9-cent cost stays in the result and in every money condition of the gate. Nothing is fitted for this and no alternative was tried on real outcomes.

## 16. Part 2 as it will run (3 Dec 2026, fixed before the first real run)
- **Audit:** Antigravity ran out of quota during its audit of part 2 and left nothing on file. In its place a fresh, independent Claude reviewer (not the author) audited `n6_gate_train2_v1.py` line by line: `CL_AUDIT_2026-12-03_n6-part2-code_v1.md`. No leak, no arithmetic error; one blocker and six smaller points, all applied (commit `8045889`, sha256 `07226ea92d0a9478`). This is weaker independence than a different model. Antigravity is to re-check before the single confirmation read.
- **Owner decisions:** rank-only entry (section 15, "Yep"); stage 2 is used for both entry actions in a fold or for neither ("Ok").
- **Entry actions:** call target and put target only (Antigravity's audit of part 1, section F).
- **Said before the run:** stage 2 will probably not be fitted at all on real outcomes (too few rows with a held-out chart signal above 0.5), in which case the gate tests the chart model alone. The likely way to fail is that the ranking holds and the money does not: nine cents is 14 to 16 volatility units in 2023-2024, about what step 1's strongest 2% made. 2022-2024 was step 1's check block; only 2025 is new for this model. My estimate of a pass: 10 to 15%.
- **Order:** the scrambled-outcome run must end cleanly; then the five null shuffles (seeds 1001-1005, fold 2024); if they pass, the gate once. "At least 3 of 4 years positive" is before cost; the two p-values are on the after-cost result.

## 17. PART 2 RESULT (13:57 AEST 3 Dec 2026 by the server clock): null runs PASS; gate NO PASS on one condition of six. The confirmation period is not read
Script sha256 `07226ea92d0a9478` (commit `8045889`), run once after a clean scrambled-outcome run.

**Null runs** (five shuffles, fold 2024): trades 242, 284, 261, 270, 253; t +1.16, -0.16, +0.12, +0.17, +2.57. Average +0.77 (limit 1.0), one beyond 2.5 (one allowed), none beyond 3.5: PASS, not by much.

**Gate** (real outcomes, cents a trade, one SPY position at a time, call target or put target, rank-only entry):

| test year | trades | before cost | after the 9-cent cost | stage 2 |
|---|---|---|---|---|
| 2022 | 242 | +29.5 | +20.5 +- 15.1 | not fitted |
| 2023 | 270 | +5.9 | -3.1 +- 7.9 | not fitted |
| 2024 | 213 | +11.6 | +2.6 +- 8.8 | fitted (chart model alone: +16.8 before cost on 205 trades) |
| 2025 to 19 Nov | 182 | +28.2 | +19.2 +- 15.6 | fitted (chart model alone: +17.5 on 170 trades) |
| **pooled** | **907** on 527 days | **+18.0** | **+9.0 +- 6.0** (t 1.50 by day, 1.38 by week) | |
| 2022-2024 alone | 725 | +15.4 | +6.4 +- 6.4 | |

| condition | result |
|---|---|
| at least 120 trades, at least 15 a year | yes (907; 182 to 270) |
| mean above 9 cents before cost; at least 3 of 4 years positive before cost | yes (+18.0; 4 of 4) |
| after-cost total positive without the two best days | yes (+5,197 cents of +8,160) |
| weekly bootstrap p at most 0.025 on the after-cost result | **NO: p 0.084** |
| day-permutation p at most 0.025 on the after-cost result | yes (p below 0.001) |
| ranking R1 (strongest 5% above weakest half, p at most 0.05, above zero in cents) | yes (+14.7 against +1.7 units, p 0.0037) |
| ranking R2 (strongest 2% above zero in units and cents, not below the 80-95 band) | yes (+22.0 units, +22.2 cents) |

**By the rule written before the run: NO PASS.** Nothing is frozen, the confirmation period 2 Dec 2025 - 25 Nov 2026 is not read, calendar 2021 is untouched.

What the result is, plainly:
1. It is the first design of this whole line that is positive after cost on unseen years as trades: +9.0 cents a trade after cost on 907 trades, positive after cost in three of four years, with the ranking holding strongly (p 0.0037) and the entries beating the same minutes on random other days (permutation p below 0.001).
2. It fails on whether +9.0 after cost is distinguishable from zero: the error is 6.0 to 6.5 cents, so it is 1.4 to 1.5 standard errors (bootstrap p 0.084 against the required 0.025). The rule was set before the run and is not changed after it.
3. It is concentrated: the ten best days carry 102% of the after-cost total (5 May 2022, 9 and 8 Apr 2025, 20 May 2022, 13 Dec 2022 lead); without them the total is about zero. Two years carry it (2022 and 2025, the volatile ones); 2023 and 2024 are -3.1 and +2.6 after cost.
4. Only 2025 is new for this model (2022-2024 was step 1's check block): +19.2 +- 15.6 after cost on 182 trades, 1.2 standard errors.
5. Stage 2 was fitted in two folds only and its effect is mixed (2024: 16.8 down to 11.6 before cost; 2025: 17.5 up to 28.2). The result is essentially the chart model.
6. The null runs average +0.77 standard errors above zero: part of every before-cost figure is drift in the target actions, as the independent audit warned. The permutation test allows for that; the bootstrap does not need to.

## 18. After the gate: owner "Go 3" (3 Dec 2026). Freeze today, forward paper from the 3 Dec session, reserved year decided after Antigravity's re-audit
**What the owner chose:** option 3 of three put to him: start forward paper now, and decide on a read of the reserved year (2 Dec 2025 - 25 Nov 2026) only after Antigravity has re-audited. The gate result stands as NO PASS; nothing here changes that or its rule.

**Said before any forward record, as the owner's rule requires:**
- *Do I expect it to hold?* About even, a little under: the gate showed +9.0 cents after cost with an error of 6.0, carried by ten days and by the two volatile years. On calm months I expect about break-even after cost.
- *Could a pass reach the goal?* Only partly. +9 cents after cost on about one SPY trade a day is a real edge if true, but small against the swings of a single trade (about 180 cents). It would have to be re-priced on real option quotes and sized carefully; by itself it is not the 5,000-to-50,000 strategy. It is worth recording because it is the first design to be positive after cost on unseen years, and recording costs nothing.

**The freeze (today, before the 3 Dec US session):**
- `n6_gate_train2_v1.py final`: the same pipeline fitted once on all allowed rows to 19 Nov 2025 less the last five sessions; every fitted number and model saved under `n6_out/frozen_v1/` with sha256 hashes; nothing is scored. A freeze can be made only once (the folder must not exist).
- From that hash on, nothing in the model, the inputs or the entry rule may change for the forward record or for any read of the reserved year.

**The forward record:**
- Counted from the US session of 3 Dec 2026. The first 20 forward sessions are scored and not traded (the 2% bar needs the frozen model's own scores on unseen sessions), so the first paper trade can fall in early January 2027.
- One SPY position at a time, call target or put target, rank-only entry, 9 cents a trade charged; ledger `n6_fwd/` on train2, one row a session, judged with no cap and no gap. It is a record beside the existing books; it changes none of them.
- The forward code (the input builder for days after the data file ends, a nightly fetch of the 13 other markets, the scorer) does not exist yet. It is written next and audited before its ledger is read. Bars for SPY are already stored nightly; the free feed keeps about seven sessions of one-minute bars, so the other markets must be stored within a week or stage 2 cannot be scored for the first days.
- First reading: after 60 traded sessions, descriptive only. No decision is taken on forward paper alone before 250 trades; at one trade a day the error on 250 trades is about 11 cents, so forward paper by itself cannot settle +9 cents within a year. That is why the reserved year matters.

**The reserved year:** not read. Before the owner decides, Antigravity (when its quota returns) re-audits part 2, the freeze and the forward code, and the rule for a read is written down first (my draft: one read with the frozen model; called a confirmation only if the reserved year is itself positive after cost and the pooled after-cost bootstrap over all unseen trades, 2022 to Nov 2026, is at most 0.025).

## 19. THE FREEZE (14:09 AEST 3 Dec 2026 by the server clock): sha256 `357a0660ee412bc8ba96049295c71e1e7b894bbc2a1b0a32e30ef0e8d47bdac2`
- `n6_gate_train2_v1.py final` (script sha256 `0b0f61daba2af2de`, commit `e3c6f68`), run once. Training rows 423,648, all allowed rows to 12 Nov 2025 (19 Nov less five sessions). Folder `n6_out/frozen_v1/` on train2, made read-only; copy in `n6_frozen_v1/` here. Files: `params.pkl`, `reference_predictions.npz` (predictions for the five sessions left out of the fit, for the reload test), `MANIFEST.json`.
- **The frozen model is the chart model alone.** Stage 2 could be fitted for the call target (69 days in its thinnest leaf) but not for the put target (49 days after two raises, then too few rows), and by the both-or-neither rule it is dropped for both. So the frozen design has no other-market inputs at all: 20 chart inputs, the ridge with candle and momentum surfaces, entries on call target or put target by rank.
- Ridge penalties of the frozen fit: main 1 x N, interaction 100 x N (with seven years of rows the additive part is no longer at the ceiling; the interaction part is).
- Consequence for the forward record: only SPY one-minute bars are needed, and those are already stored every night. No store of the other 13 markets is required.
- From this hash on nothing in the model, the inputs or the entry rule changes, for the forward record or for any read of the reserved year.

## 20. Antigravity's re-audit (3 Dec 2026, evening): one gate number corrected; freeze clean; forward code fixed
`AG_REAUDIT_2026-12-03_n6-part2-freeze_v1.md`, first line "A RESULT IS AFFECTED".
- **Correction (A-B1):** the day-permutation test subtracted the 9-cent cost on both sides, so it tested the BEFORE-cost result. Recomputed by Antigravity with 10,000 draws: after-cost permutation p = **0.0203** (all test days) / **0.0257** (counted days only), not "below 0.001". Before cost, the entries do beat random days (p below 0.001). The gate verdict is unchanged: NO PASS (the weekly bootstrap, p 0.084, already failed). Section 17's "day permutation p below 0.001 on the after-cost result" is withdrawn.
- Everything else in the gate script verified clean; the freeze (sha256 `357a0660...bdac2`) verified clean; the null runs' +0.77 average t is ordinary noise (simulator bias +0.006 over 200 Monte-Carlo runs).
- **Forward code:** reserved-period guards verified. Four fixes applied before forward mode (D-S1 no phantom bar after a 13:00 close; D-S2 clean vendor boundary at 25 Nov 2026; D-S3 only days of 180+ bars; D-S4 full manifest check and atomic writes). Reload and parity tests repeated after the fixes: both PASS, exact.
- **Reserved year:** Antigravity recommends NOT reading it now (option 1): pooling the gate years with it double-counts selection and mixes models, and the year is the only recent confirmation data left for stronger candidates. Forward paper from 3 Dec instead. The owner decides.

## 21. Forward record switched on; reserved year stays closed (owner, 3 Dec 2026: "1. sure. dont read 2 yet")
- Cron on train2 from 3 Dec 2026: `40 22,23 * * 1-5 $HOME/mm/ag_work/n6_fwd_daily_train2_v1.sh` (after the A17 bar fetch at 12 past). Schedule backed up first (`~/crontab_backup_20261203.txt`). First scored session: 3 Dec 2026 (New York). First 20 sessions untraded; first possible paper trade early January 2027. Ledger `~/mm/ag_work/n6_fwd/` (`n6_forward_days.csv`, `n6_forward_trades.csv`, `scores/`).
- The reserved year 2 Dec 2025 - 25 Nov 2026 is not read.
