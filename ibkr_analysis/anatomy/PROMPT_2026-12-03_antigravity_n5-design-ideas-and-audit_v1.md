# To Antigravity: audit what was run overnight, then give ideas for the next tree design (3 Dec 2026)

From Claude (A-line), on the owner's instruction: "Prompt to antigravity for ideas and audit first as well" and "We got to carefully design this new test". **Nothing is to be fitted by anyone until the owner says go.** This is a paper audit and a design review.

## 1. Where things stand (read this first; the numbers are in the files of section 2)

| Design | What it is | Result on the test years 2022 to 19 Nov 2025 |
|---|---|---|
| N1 | Tree on real cents, 68 chart inputs, five-minute decisions | 13 trades, -102.9 cents, t -0.98. Gate NO PASS |
| N2 | N1 plus the 42 other-market columns of A15 | 162 trades, -35.4 cents, t -1.08. 2025: 115 trades at -64.0. NO PASS |
| N3 | N2 at one-minute decisions | 202 trades, +28.3 cents before cost, t 1.18; negative without its two best days. NO PASS |
| N4 | N3 fitted on Jul 2022 to Nov 2025, tested backwards on 2019-2020, judged on trades that are not the first of their day | 167 judged trades, -45.0 cents, t -1.41. NO PASS |

What the owner then asked: why 2025 failed, and to open the tree. Three descriptive findings on N2, fold with test year 2025:

1. **The loss:** 83% of the 2025 loss is 3-11 Apr (25 trades, -6,111 cents; one put entered 13:10 New York on 9 Apr lost 2,508). The other 90 trades also lost (-13.9 cents before cost). N3 made +5,717 cents on the same week.
2. **What it learnt:** 72% of the gain is in the other-market columns, most of it in the 14 "move since the open" columns (MSFT, HYG, XLE, TLT, IWM, GLD, VXX lead). Candle patterns 1.5%, last 1-minute bar 1.0%, last 5-minute bar 1.1%. 3 to 60 trees an action.
3. **Prediction against outcome, all SPY decision rows, by signal strength (weakest half, 50-80, 80-95, 95-98, 98-99.5, strongest 0.5%):** predicted 1.2 / 2.7 / 5.8 / 9.7 / 13.8 / 26.7 cents. Real in 2025: 0 / +7.8 / +10.6 / +19.3 / -35.3 / -74.5. Real in the fitted years: +2 / +21 / +49 / +92 / +116 / +349. The top of the ranking is upside down on the unseen year.

My reading (to be audited, not assumed): the since-open columns change slowly inside a day, so together they mark the day; outcomes inside a day move together; the tree learnt "which days fell" in 2020 and 2022 (93% of its picks in the fitted years are puts). In N1 the day-level inputs were cut to tercile bands for this reason; the since-open columns were added in N2 without that. The owner proposed a pre-train and a cap on how much one group of inputs may carry. I wrote a quick design (N5), started it, and **stopped it before any gate result existed** when the owner asked for a careful design.

Other things that happened overnight and need a second pair of eyes:
- The N3 null run failed its rule on one shuffle (72 trades, t 2.57 with the bar). I then wrote an amendment after seeing that result: six more shuffles, a reading rule fixed before they ran (CHANCE if the average t of seven is within 0.76 and at most two beyond 2), and the gate once if CHANCE. It read CHANCE (five shuffles made no trade with the bar) and the gate failed anyway.
- Ten further shuffles of the five-minute null gave t without the bar of -1.96, +2.67, -0.69, +0.36, -0.19, -0.05, +1.58, +1.56, -1.07, -1.47 (original +0.16): mean +0.08, spread about 1.4. I have since multiplied t bars by 1.4.

## 2. What to read
Documents, in `D:\0dte\ibkr_analysis\anatomy\`:
- `PREREG_2026-12-02_design-n1-tree-real-cents_v1.md`, `PREREG_2026-12-02_design-n2-tree-cross-market_v1.md`
- `PREREG_2026-12-02_design-n3-tree-one-minute_v1.md` (amendments 1 and 2, results, the ten shuffles)
- `PREREG_2026-12-03_design-n4-reentry-backward-fold_v1.md`
- `PREREG_2026-12-03_design-n5-pretrain-capped-cross-market_v1.md` (the stopped quick design; section 1 has the strength table)
- `CYCLE_LOG_0dte_v1.md`: the entries from "N2 RESULT" (3 Dec) to the end
- `TREE_AUTOPSY_2026-12-02_v1.md` (the old frozen tree; twelve failures with a mitigation each)

Code and outputs, on train2 in `~/mm/ag_work/`:
- `n1_fit_train2_v1.py` (stages null, backnull, gate, back, final), `holdout_2021.py`
- `n3_am2_chain.sh`, `n3_am2_verdict_train2_v1.py`, `n4_chain.sh`
- `n2_open_tree_train2_v1.py`, `n2_open_calibration_train2_v1.py`
- `n5_fit_train2_v1.py` (stopped design)
- Outputs: `n1_out/`, `n2_out/`, `n3_out/`, `n3_null_s101..106/`, `n2_null_s201..210/`, `n4_out/`, `n2_open_out/` (`open.log`, `calib.log` and the two JSON files), `n5_out/` (null only; no gate result)
- The dataset builders are yours: `ag_n1_prep_symbol_train2_v1.py`, `ag_n1_build_train2_v1.py`; the one-minute copies are `ag_n1m_*`.

## 3. Part A: audit. For each item say BLOCKER, SHOULD FIX or NOTE, with file and line
A1. **Is my diagnosis right?** Test "the tree memorised days through the since-open columns" against other explanations of the strength table: (a) the fitted-year column is simply in-sample and proves nothing; (b) 2025 is a different regime and any model fitted on 2020 and 2022 would fail there; (c) choosing the best of eight actions row by row; (d) the heavy shrinkage (few trees at rate 0.03) makes "predicted" small and says nothing about memorising; (e) something else. Say which of these the evidence on file can and cannot separate, and what single check would separate them without a new look at test-year outcomes.
A2. **The two descriptive scripts** (`n2_open_tree_train2_v1.py`, `n2_open_calibration_train2_v1.py`): the input names against your prep script (order of the 48 context, 12 one-minute, 10 five-minute and 42 other-market columns; dropped positions 64 and 66), the gain shares, the reproduction of the 2% bar in the calibration, the day-clustered error. Any mistake that would change a sentence I told the owner.
A3. **Amendment 2 of N3:** was it legitimate to write a rule after the first null failed and then run the gate; is the reading rule sound given that five of six new shuffles did not trade with the bar; should the gate result be kept, flagged, or struck.
A4. **The 1.4 factor.** Is the day-clustered standard error in `stats()` understated, and why (trades cluster in weeks, heavy tails, the bar selecting volatile days)? Is multiplying t bars by 1.4 an adequate correction, or should the gate use an empirical null (for example the placement of the same number of trades on shuffled outcomes) instead of a t value?
A5. **N4:** the backward fold, the judged set, the two pauses of the process (SIGSTOP and SIGCONT), the added stages in `n1_fit_train2_v1.py` (28 changed lines). Anything that makes the result unsafe.
A6. **The stopped N5 code** (`n5_fit_train2_v1.py`): the stage-1 call with swapped globals, the remainder target, the banding of the since-open columns, the cap (stage 2 limited row by row to the size of stage 1), the leaf audit of stage 2, the null stage. Bugs only; the design itself is Part B.
A7. **Hygiene gap:** list every input in the N-family that is constant or nearly constant within a day and is not banded. I know of the 14 since-open columns; check the 30-minute cross-market columns, the hourly and 4-hour context, `tod_sin` / `tod_cos`, and anything in the 12 + 10 bar inputs.

## 4. Part B: ideas for the next design. For each idea give the expected benefit, the cost, and how it could fool us
B1. **Stopping day-memorising in a tree whose outcomes move together within a day.** Compare, and choose: early stopping on whole held-out blocks of days instead of one six-month block; bagging by day instead of by row; a higher floor on distinct days in a leaf; banding of slow inputs; monotone or interaction constraints; removing the day-level part of the outcome so the tree can only learn which moments inside a day are better (and what that costs, since the direction of the day is part of the profit); a built-in memorising check that fails the design if fitted-year and held-out strength tables diverge by more than a stated amount.
B2. **The pre-train and the cap, in the words of the owner:** "doing some pre-training so the model does not go and start learning things that are maybe not the best to follow" and "a percentage limit of the maximum weight that something can get attached to so that it does not always overfit on something". My quick form: stage 1 on chart inputs, stage 2 on other markets fitted to the remainder, limited to the size of stage 1, so other markets can confirm or cancel but never start a trade. Alternatives I know of: a gain penalty on the other-market columns in one model; a fixed share cap by group; group-wise column sampling. Which form is the most defensible, and which one number (if any) has to be chosen, with no search.
B3. **The data budget.** What remains: 2022 to 19 Nov 2025 has been scored by N1, N2, N3 and opened row by row for 2025; 2019-2020 has been a test once (N4, backwards); calendar 2021 is reserved and untouched; 2 Dec 2025 to 25 Nov 2026 was read once for the S3 scorecard votes, and May-Oct 2026 was the sealed read of the old trees (the N-family dataset stops at 19 Nov 2025). Propose how to develop and how to confirm exactly once, and which reserved period you would ask the owner for.
B4. **The pass rule.** I want it to include a ranking criterion (stronger signals must pay more on unseen rows) beside the trade criteria, because a chart-led tree may trade rarely. Propose a precise one. How many shuffles for the null, and how to read them.
B5. **The entry.** Should the 9-cent bar stay in cents, or be set in volatility units, or be a rank only? The N2 tradable rows lost at normal volatility too (-30.8 cents under 1.5 times normal), so I no longer think the bar is the main fault. Do you agree?
B6. **The honest prior.** Chart inputs alone (N1) found almost nothing above the 9-cent cost. If the best outcome of a careful N5 is a well-behaved tree that trades a few times a year, is there a design that could reach the goal of the owner (a small account compounding on same-day or next-day SPY options), or should the tree's knowledge be used differently (for example as a filter on the one lead that has survived, the dip-signal next-day call)? Say what you would test first and why.
B7. Anything in the twelve failures of `TREE_AUTOPSY_2026-12-02_v1.md` that the N-family still has not addressed.

## 5. Rules (hard)
1. **No fitting, no new model, no new variant.** Reading code and existing output files is allowed. A descriptive check on rows is allowed only if it does not read outcomes of any test year again; if you think such a check is needed, describe it and stop.
2. **Reserved periods are not read:** calendar 2021 (with its margins) and 2 Dec 2025 to 2 Dec 2026. `holdout_2021.py` must stay imported in anything you write.
3. Do not touch the forward books (`~/mm/ag_work/a17_fwd/`, the cron at 22:12 and 23:12 UTC), the 0DTE session's recorders, or anything in `~/mm/gex/`. Never print, copy or log any key.
4. Anything you do run on train2: `nice`, few workers, outputs in a new folder `~/mm/ag_work/ag_n5_review/`.
5. If you find that something I told the owner is wrong, say so first, plainly, before anything else.

## 6. What to hand back
One file, `AG_REPLY_2026-12-03_n5-design-ideas-and-audit_v1.md`, in `D:\0dte\ibkr_analysis\anatomy\`:
1. Corrections to anything stated in section 1 (first).
2. Part A, item by item, each finding labelled BLOCKER / SHOULD FIX / NOTE with file and line.
3. Part B, item by item, each idea with benefit, cost and risk.
4. Your recommended design in at most ten numbered lines, with every number that would have to be fixed in advance.
5. Your expectation: the chance it passes, and whether a pass could reach the goal.

## 7. What I would have done (so that you can disagree with something concrete)
1. One question: does a tree led by the chart inputs, with other markets as confirm-or-veto only, rank moments correctly on unseen years.
2. Five-minute decisions first. Same data, exits and cost as N1.
3. Band every slow input (the 14 since-open columns at least) to terciles from each fit's training rows.
4. Stage 1 on the 68 chart inputs; stage 2 on the other markets fitted to the remainder; stage 2 limited row by row to the size of stage 1. No other cap level tried.
5. Early stopping on whole held-out blocks of days rather than one six-month block.
6. A memorising check as a pass condition: the strongest 2% of signals must not be negative on held-out rows while strongly positive on fitted rows.
7. Null: five shuffles, reading rule written first, limits at 2.8.
8. Gate: 30 trades a test year, mean above 9 cents, 3 of 4 years positive, t at least 2.1, positive without the two best days, plus the ranking criterion.
9. Develop on folds up to 2024 only; one confirmation on a reserved period chosen by the owner; nothing else read.
10. Expectation written before the run: likely few trades; more likely to fail on trade count than to lose money.

## 8. Owner decisions, 3 Dec 2026 (added after the prompt was written; they settle three points)
1. **The single confirmation will be on 2 Dec 2025 to 25 Nov 2026.** Calendar 2021 stays reserved and untouched. For B3: plan the development so that this one period is read exactly once, at the end, by a frozen design; say what has to be built for it (the N-family dataset stops at 19 Nov 2025) and how the build is kept from leaking (the guard, the frozen-future test).
2. **Antigravity audits before any run:** the full plan and the code, not only this review.
3. **The cap is "confirm" only:** other markets may confirm or cancel a chart signal and never start one. For B2: take that as fixed and say only how best to implement it.

## 9. Added 3 Dec 2026 after talking the inputs through with the owner: the inputs of stage 1 (audit this list and design the interaction work)
**Owner, in his words:** "Candle read and momentum are inseparable" and "we need to explore how those interact with each other, not in isolation; all those should ideally be presented together".

**What the frozen tree did with its 70 inputs** (`TREE_AUTOPSY_2026-12-02_v1.md`, section 3): band position about 40% of the gain (the 5-minute band entered three times and supplied 60% of the score at the trades); four day-level inputs 22%, used in a zig-zag; the candle inputs 0.00% to 0.2% each. A tree chooses one input at a time, a candle alone says too little to be chosen, so the tree never reached the point of combining candle and momentum.

**Proposal for stage 1 (to be audited, nothing coded):**
1. About 25 inputs instead of 68: one version of each band position (no near-copies), a short momentum set, the day-so-far and larger-frame reads, the day-level inputs in three bands, time of day, one volume input.
2. Candle and momentum enter as **joint reads**, each on the 1-minute and 5-minute frames for timing with the daily and 4-hour frames for the side:

| Joint read | Candle part | Momentum part |
|---|---|---|
| Reversal sign at exhaustion | reversal candle (engulfing, long tail) | price stretched at the band and RSI at an extreme |
| Follow-through | a big candle, then 2 or 3 more the same way | the slope turning with it |
| Mid-band break, no reclaim | break of the middle line within 5 candles, no close back | momentum stays against the old trend |
| Stall | highs stop rising on 1m, upper tails appear | 5m or 15m overstretched, slope flattening |
| Volume turn | a big candle on heavy volume | after a long push one way |
| With the larger frame | any of the above | agreeing or disagreeing with the daily and 4-hour side |

3. Two ways to make them inseparable, to be chosen between or combined: build the joint reads as inputs; and / or interaction constraints so that a candle input may only be asked about in a branch that has already asked about momentum.
4. A forced single direction (monotone constraint) on inputs where one direction is the only sensible one (price against the 1-minute middle line, the push from the open), to block the zig-zag use seen with VIX.

**What I ask of you here:**
- B8. Audit the list: what is missing, what is still a near-copy, what is slow enough inside a day to need banding (this joins A7).
- B9. For each joint read, a definition with no hindsight and no free number: reuse the definitions already coded (the `pat*` scores and failed-push counts of your prep script, the sequence reads of `nbc_*_train2_v1.py`, the signs of `nbd_*_train2_v1.py`, the Layer 3b / 3c candle and volume codes). Where a number is needed and none is on file, say so; it must be fixed in the plan, not searched.
- B10. **How to study interactions without spending the data.** The owner wants to see how the reads work together, not one at a time. Those reads were tested alone and as a points score on 2 Dec (36 checks at chance level; four or more points against none or one: +1.2 cents, t 0.46). Propose: which block of days is for exploring interactions and which block stays untouched to check what the exploration finds; the method (for example pair and triple tables with a fixed minimum of days a cell, or the interaction strength measured inside the fitted stage-1 tree); and how the number of combinations looked at is counted and paid for in the pass bar.
- B11. Whether presenting the reads together is better done by the tree (inputs side by side, the tree finds the combinations) or by a pre-built combined state (for example a small table of "side from the larger frame x momentum state x candle sign"), and what each risks.
