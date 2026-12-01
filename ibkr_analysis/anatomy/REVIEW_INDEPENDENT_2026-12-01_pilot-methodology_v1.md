# Independent methodology review: the "way-of-trading" Transformer pilot (1 Dec 2026, 23:37 AEST, v1)

Reviewer: an agent that ran none of the tests and wrote none of the designs. Read only. Nothing was run except small arithmetic and one `git log` / `git status`. No file was changed. No owner trade file, desk answer, note or strategy text was opened; every figure below is a total taken from the log, a `.out` file, a results JSON or a script.

Read: `CYCLE_LOG_0dte_v1.md` (headings of all cycles; cycles 25-28, A8 and the three pilot sections in full), `PREREG_2026-12-01_ag-a8-selective-two-playbook_v1.md`, `ag_a8_results_v1.json`, `ag_a8_selective_two_playbook_v1.py` (the label and scoring code), `ag_NOTE_2026-12-01_imitation-bot-diagnosis_v1.md`, `ag_HANDOVER_CLAUDE_2026-12-01_v2_2309AEST.md`, `ROADMAP_0dte_v1.md`, `REVIEW_INDEPENDENT_2026-12-01_v1.md`, `cycle28_owner_entries_exit_v2.out`, `owner_real_trades_decompose_v3.out`, and the date lines of the two MB1 pre-registrations.

---

## Verdict: DO NOT RUN AS DESIGNED

Run a two-hour, zero-cost, no-upload test first (section 8). It answers the same question. If it fails, the pilot cannot pass. If it passes, the Transformer is still not needed.

## The five findings that matter most

1. **The Transformer cannot learn more than the code that labels its training data.** Steps 1-3 teach it to reproduce the coded rules. No profit information enters. The best possible result of steps 1-3 is the coded rules themselves, which already exist and run on real data in seconds. The only new information is step 4 (about 300 decisions), and cycle A8 already fitted a model to those same decisions: +3.0 cents at 15 minutes, t 0.39, no better than random minutes on the same days (49.1%). [`ag_a8_results_v1.json`]
2. **The "+17.3 cents" that justifies the pilot is not a measured edge.** It is the average over a set whose filters were chosen at 22:38 after looking at which subsets had won. It is not in any saved output: the A8 script stops at its gate (line 651) and the results JSON holds neither the +17.3 cents nor the copy scores (0.621 / 0.632 / 0.562). Nobody audited it; Antigravity went offline six minutes after writing it. About half the 307 "decisions" are replay-desk answers, not real trades.
3. **The headline "strongest styles" shrink to about break-even at a fixed exit, in the log's own numbers.** First trade of a session: +71.9 cents at his own exit in the replay tool, but +6.6 cents (replay) and +10.0 cents (real moomoo) at a fixed 15 minutes. Hold time (25-59 minutes, +105 cents) is known only after the trade is over. An honest figure for his way at a mechanical exit is about 7 to 9 cents. Break-even is 5.7. The target is 12.
4. **There is no clean real data for step 5, and the test as written cannot pass even a real effect.** The roadmap itself says no untouched SPY / SPX intraday history is left. Step 5 names no period, contract, exit, trade rate or expected t. With cycle A8's own measured noise, a true 12-cent lean on May - Oct 2026 gives t of about 0.9 against a bar of 2.5.
5. **Process rules written today were not followed for this pilot.** No "nearest earlier test" (there are at least seven failed copy / method bots, and MB1 already ran his written process as code on 2017-2026). No expected t. No audit of the lead before the owner was asked. The owner's "0.60 before any money test" rule has been moved from "predicts the market" to "copies him", which is a far easier target that A8 already met while earning 3 cents. And nothing since 29 Nov is committed to git: the whole cycle log is an untracked file.

**Most likely outcome if run as designed (about 95%):** the Transformer matches the coded rules on generated sessions at 90%+ (this will look like success), copies his held-out decisions at 0.55 to 0.66 (not distinguishable from A8's 0.62), and either stops there or scores 0 to 6 cents with |t| under 1 on real minutes. **Chance of a genuine pass: about 1-3%.** A false pass by luck is about as likely as a real one, so a PASS alone could not be believed.

---

## 1. Circularity: what can the Transformer learn?

- **Steps 1-3.** The label at every generated moment is `teacher(chart so far)`. A learner trained on that converges to the teacher. More generated sessions make it a closer copy of the code; they cannot make it better than the code, because no outcome is in the labels. Unlimited data buys nothing that `teacher.py` does not already give exactly.
- **What "the way" is, in this design, is whatever the coder wrote.** Earlier coded versions of his method did not match him and did not pay: the must-haves bot called Buy / Sell on 95 of 96 moments; MB1 searched 629,856 rule sets built from his written process and 0 of the top 50 confirmed; MB1.1's chosen reversal rule made −0.023% a trade on 2025-26. [`ag_NOTE...diagnosis_v1.md`; MB1 pre-registrations]
- **Step 4 is the only place new information enters.** About 300 decisions, to adjust a Transformer. Cycle A8 was exactly "features plus a small model fitted on these decisions" and reached side 0.62, timing 0.56, 3 cents. A Transformer pre-trained on rule labels and nudged by 300 examples will land at the rules plus noise.
- **One fair argument for the design:** pre-training on rules, then fine-tuning on his decisions, could capture what he does that the rules miss. That only matters if (a) his real decisions beat the coded rules' decisions, and (b) the difference can be learned from about 150 real examples. Neither has been shown, and (b) cannot be measured at that sample size (section 5).
- **Is the Transformer needed?** No. Run the coded teacher directly on real minutes. That is the upper limit of steps 1-3. Section 8 gives the exact test.

## 2. Leakage: which real periods may feed the generator, and is anything unused?

**Is any real data truly unused? No.**
- `PREREG_2026-11-29_method-bot-mb1_v1.md` line 9: "Every SPY day 2016-2026 has been used by earlier research."
- Roadmap v1.1: "'May - Oct 2026 unread' is true only per frozen rule ... No untouched SPY or SPX intraday quote history is left; forward paper is the only fully clean confirmation."
- May - Oct 2026 has been read by: 37 looks before this log (line 11); the Z-series; the 26 Nov order-book and option-implied tests; cycle 9c's one read; the A4 cost map (249 days); the A3 calendar re-check (248 day pairs); cycle 23 (CD45 on Nov 2025 - Oct 2026); cycle 26 (247 sessions, run at 21:07 tonight).
- The owner traded those months live (his records run to Sep 2026) and wrote his clarifications in late Nov 2026. Any code written from them was formed with those months known.
- **New tonight:** the A8 amendment's replay statistics (130 trades, +71.9 cents first trade, +105 cents for 25-59 minute holds) were computed over all replay sessions. "45 of 66 Playback sessions sit in 2026", and the A8 script has a branch that scores replay events dated on or after 1 May 2026, so some of those outcomes come from the "sealed" months. The teacher's filters were therefore shaped partly by outcomes on May - Oct 2026 days. I could not count how many without opening private files.

**Rules for the generator, if it is ever built:**
1. Use real segments from **31 Dec 2023 or earlier only**. That is before his records start (Aug 2024), before A8's window, and before any plausible test window.
2. Never use a segment from the step-5 test window or from May - Oct 2026.
3. **Every label must depend only on bars up to that minute.** A8's training labels did not: positives were doubled in weight if the trade then moved 15 cents or more, and re-labelled "Wait" if it lost [script lines 474-482]. That is acceptable inside one model's training set. It is not acceptable in a "teacher", because it teaches "trades that worked", which no rule can know in advance. If such labels are generated from test-period segments, future returns leak straight into the learner.
4. Splicing breaks the higher-timeframe context his method depends on (4-hour and daily candles, 20-bar averages spanning the join). Sessions joined from unrelated pieces produce contexts that never occur. The learner will be accurate on generated charts and less accurate on real ones; real-chart accuracy must be reported separately.

## 3. The "strongest styles" numbers: selection, look-ahead, honest size

| Claim in the log | n | Problem |
|---|---:|---|
| First trade of a session +71.9 cents (70.2% right) | 47 | Subset found by splitting after the outcomes were known. Measured at his own exit. At a fixed 15 minutes the same group is +6.6 cents (replay) and +10.0 cents (real moomoo first-of-session, n about 101). |
| Calls with 4h / daily on screen and horizon 15 min or more: +99.9 cents (79.3%) | 29 | Two filters chosen together after seeing that the other 55 calls made +7.3 cents. Noise alone at n = 29 is about ±35 cents (95%). At a fixed 15 minutes: +45.6 cents. |
| Holds of 25-59 minutes +105 cents; 0-9 minutes −18.1 cents | not given | **Look-ahead.** Hold time is decided by how the trade went: losers are cut, winners held. It cannot be used as an entry rule. A8 proved it: the mechanical runner turned +17.3 cents into +0.9 cents. |
| Filtered teacher +17.3 cents at 15 minutes | 307 | Not outcome-filtered trade by trade, but the **set** is defined by outcome-informed choices: drop IBKR (because it lost), keep 4h/D + horizon (because it won), 45-minute "fresh" rule, 13 of 66 replay sessions excluded as "tilt" (who flagged them, and when, is not stated). |

**How much is selection?**
- Two post-hoc subsets (`replay_htf` and `mm_fresh`, about 81 of about 340 acts, 24%) supply about 53% of the total cents (my arithmetic from the per-source figures in the A8 result).
- Without those two, the rest averages about **8.6 cents**.
- All his real US-hours entries, no filter: **+0.010% at 15 minutes = 6.8 cents at $680**, and a random side does as well in 21% of runs. moomoo alone: 7.5 cents, 23%. [`owner_real_trades_decompose_v3.out`] So the unfiltered 15-minute figure is **not statistically different from zero**.
- First-of-session, replay and real together: about 8.9 cents on about 148 trades, noise about ±16 cents (95%).
- About half the 307 acts are simulated: replay / playback / desk answers on historical charts, with no money, no fill, no spread, on days he may have traded live.

**Honest estimate of "his way" at a mechanical 15-minute exit: 7 to 9 cents before costs, uncertain by ±10 or more.** That is 1 to 3 cents over break-even, about +0.5% to +1.5% of premium, before any loss from imperfect copying. The goal needs +3%.

**How to test it blind.** Write the style definitions now with a fixed 15-minute exit and one-minute delay, commit them, and score only decisions made after the commit. The only clean source is forward: his real first-of-session entries from 2 Dec 2026, logged by Trade Guard, priced on live quotes. To show a 12-cent lean against zero at t 2.5 needs roughly 400 such entries (to separate 12 cents from the 5.7 break-even needs about 1,400). That is slow, and it is the true cost of this claim. The 35 unopened desk answers (s045-s079) are too few (noise ±32 cents).

## 4. Consistency: cycle 28 (−0.2%) against A8 (+17.3 cents)

Both can be true, because they are different sets. They do not support each other.
- Cycle 28: all 633 real entries with quotes. Options −1.8% at +5 minutes (t −2.20), −0.2% with his reversal exit (t −0.10). [`cycle28_owner_entries_exit_v2.out`]
- The index figure for the same real entries is 6.8 cents at 15 minutes. Minus the 5.7 break-even leaves about 1 cent, about +0.5% of premium. Cycle 28 measured −0.2% with noise of about 2%. **These agree.** His real entries, taken as a whole, sit at break-even on options.
- A8's +17.3 cents drops about 400 real re-entries, drops IBKR, and adds about 150 simulated decisions. It has never been priced on option quotes.

**What it implies.** A faithful copy of all his entries earns about zero after costs; cycle 28 already measured that with the real thing, which no copy can beat. To clear 12 cents a copy must take only a subset twice as good as his average, and pick it in advance from the chart. A8 tried precisely that with his own filters and got 3 cents. And his real profit came from somewhere a 15-minute entry copier does not look: his exits (+0.025% at his exits against +0.013% with holding times shuffled) and his size.

## 5. Step 4: correcting with about 300 decisions

- **Overfitting.** About 300 examples against a Transformer. Anything can be fitted. "Close variants" make it worse if variants of one decision fall on both sides of a split.
- **How to hold out honestly:** split by calendar date, in time order, **before** variants are made; last 30% of dates held out; never the same date on both sides (replay charts and real trades can share a date); score against his raw decisions, not outcome-filtered ones; report real-money decisions and desk answers separately.
- **The stop rule "no better than A8 (side 0.62)" is neither fair nor sufficient.**
  1. *Unverified benchmark.* 0.62 is not in A8's saved outputs and was not audited.
  2. *Too noisy to gate on.* On 307 acts, 0.62 has a 95% range of about 0.56 to 0.68. On a 30% holdout (about 90 acts) the range is about ±0.12. "Better than 0.62" will be decided by luck.
  3. *No simple baseline.* A one-line rule ("buy below the 20-bar average, sell above") may score 0.60 for a reversal trader. Unknown, because it was never run.
  4. *Side is the easy half.* When to act is what decides money: A8's timing score was 0.56, against hand-picked near-miss waits, not the real 1-2% action rate.
  5. *Fidelity is not profit.* A8 raised the copy score from 0.48 to 0.62 and earned 3 cents. Cycle 28 is the 100%-fidelity case and earned −0.2%.
  6. *The owner's rule has been moved.* His standing rule is "no money test unless out-of-sample AUC is 0.60 or more" for predicting the market. Here 0.60 is applied to copying him, which A8 already passed without any edge.

## 6. Step 5: the money test

- **Not clean.** If it runs on data before May 2026, that is the data A8 used to build the features, the Wait gate, the filters and the +17.3 figure. If it runs on May - Oct 2026, see section 2. Either way it is "one frozen-rule read", not unseen data.
- **Under-specified.** No period. No contract (A8's code takes the better of same-day and next-day options, a hidden second try). No exit (A8 reported four). No trade rate (A8 tried two). "12 cents after costs" is ambiguous: 12 cents before costs is the roadmap target; 12 cents after costs means 17.7 before. The option bar lost its t requirement between A8 (t ≥ 2.0) and the pilot ("> 0").
- **Cannot pass a real effect.** A8's own run gives a standard error of 7.8 cents on 420 trades over 438 days. On May - Oct 2026 (about 127 days, one trade a day) that is about 14 cents: a true 12-cent lean gives t 0.9, a true 17.3-cent lean t 1.2. On the 438 pre-May days: t 1.5 and 2.2. The roadmap's own rule says a test with expected t under 2 is a measurement, never a pass / fail.
- **Multiple-testing burden.** About 40 numbered cycles in this log in one day (0-28 with 2b / 5b / 9b / 9c, and A1, A3-A8), on top of about 90 earlier families counted by the 14:45 review. The copy / method family alone: Bot Check, TP1, TP2, must-haves, MB1 (629,856 rule sets), MB1.1, v3 one-shot, v4 (27 looks on Pool D), A8. The roadmap allows a family two rescue variants. At t ≥ 2.5 a no-edge rule passes about 0.6% of the time per try; across 40 tries that is about a 20% chance of at least one false pass, before counting the exits, rates and contracts inside each cycle.
- **Adequate bars would be:** one named window, one contract, one exit, one rate, all committed first; 12 cents before costs with t ≥ 3; options > 0 with t ≥ 2; then 20 fixed trading days of forward paper before the word PASS is used.

## 7. Statements to the owner that were overstated, wrong, or missing a caveat

1. **A8 result, point 2: "Filtered teacher 15m edge was real (+17.3c), NOT 6c."** Not shown to be real: no t, set chosen after outcomes, not in any saved output, half simulated, compared with a different set (the 6 cents is all 633 real entries). "(unfiltered by outcome)" is true per trade and false for the set.
2. **A8 result, point 1: "Two-playbook routing DID fix cloning (0.480 -> 0.632) ... solved the linear cancellation bug."** The scores are not in `ag_a8_results_v1.json` and the saved script does not compute them before it exits. TP2's 0.48 came from a forward test on later days; A8's from block cross-validation that trains on later blocks: not like for like. Four things changed at once, so "solved" is an inference. Repeated in the handover.
3. **A8 result, point 3: "0.62-0.63 cloning fidelity × +17.3c ... captures +3.0c ... positive, unlike TP2."** +3.0 cents has t 0.39. The model beat random timing in 49.1% of draws; random minutes averaged +2.07 cents against the model's +1.75. The honest reading is that nothing was captured. "About 20% retained" is arithmetic fitted afterwards.
4. **A8 amendment (22:38): "53 clean blind sessions ... +71.9c ... +105.0c ... +99.9c".** No warning that these are after-the-fact subsets, that hold time is hindsight, that n is 29 and 47, or that outcomes from sessions dated after 1 May 2026 are inside them.
5. **A8 result: "keeping the May-Oct 2026 holdout 100% unspent."** False at programme level (the 14:45 review and roadmap v1.1 both say so), and see item 4.
6. **Pilot design, step 4: "his ~300 real decisions."** About 150 are real trades; the rest are replay and desk answers.
7. **Pilot design, limit: "his strongest styles about +17 cents at 15 minutes, unverified."** "Unverified" is right and welcome. But +17.3 is the whole filtered set, not the strongest styles; the strongest-style headlines are +6.6 to +10 cents at 15 minutes.
8. **Pilot design, limit: "this can make a better copy of his way."** Not established. A learner trained on coded labels can at best equal the code.
9. **Pilot design, step 5: "One test, on REAL data only ... holdout sealed."** Reads as clean. It is not (section 6), and the owner was not told the test cannot reach its own bar.
10. **Pilot stops: "no better than cycle A8 (side 0.62)" and "no money test under 0.60."** An unaudited number used as a gate, and the owner's market-prediction rule re-applied to copy fidelity without saying so.
11. **Cycle 28 "Why it failed": "His measured entry edge is real but tiny."** At 15 minutes a random side matches it 21% of the time; only the 5-minute figure reaches about 5%, with no allowance for the several horizons tried. "Small and not established" is accurate.
12. **Cycle 28 "What it means": "The wait-or-act imitation bot is NOT earned."** Nine minutes later A8 (an imitation bot) was designed; 70 minutes later this pilot (another) was agreed. The owner chose that, but nobody recorded that the condition written at 21:45 had just failed.
13. **Owner decision 23:21: "pilot only if A and B both fail."** B's test (cycle 26) had already returned "nothing can be read" (2 signal days) at 21:07. No rule says what counts as B failing, or A. The trigger is undefined.
14. **Every "fixed BEFORE any of its numbers exist" line on 1 Dec.** `git status` shows `CYCLE_LOG_0dte_v1.md`, the A8 pre-registration, script and results all untracked; the last commit is 29 Nov 17:59. The 14:45 review asked for pre-registration by commit. It was not done. I see no sign of bad faith, and there is no proof of order either (the log admits guessed times at 22:14).
15. **Missing from the pilot entry altogether:** nearest earlier test, expected t, which real periods feed the generator, and an audit of A8's diagnosis by the other agent before the owner was asked.

**Was the earlier review respected?** Partly. Followed: commission and a one-minute delay in every figure; the day-level track was run (cycles 23, 25, 26); cross-audits continued (cycle 28, direction A). Not followed for this pilot: commit-based pre-registration; "nearest earlier test"; expected t; "forward paper is the only clean confirmation"; two rescue variants per family; audit before the owner approves.

## 8. Recommendation

**DO NOT RUN AS DESIGNED.** The pilot spends days, the Modal budget and an upload of his method to learn something that a short CPU job answers. Do these instead, in order. Each is a 0DTE / 1DTE test toward the owner's goal.

1. **Tonight, free: commit the log, the A8 files and this review to git.** From now on a design counts as "before" only with a commit id.
2. **Step-zero test: run the coded teacher itself on real minutes** (train2 CPU, minutes, no GPU, no upload).
   - Freeze `teacher.py`: his clarifications, the Wait gate, the two playbooks. Labels use bars up to the decision minute only. No outcome weights, no hold-time conditions. Commit it.
   - Score: signed SPY move, entry one minute late, fixed 15-minute exit, one position at a time, day-clustered t, random-minute control on the same days and sides. Two blocks: (a) 2017 to Jul 2024, before his records; (b) Aug 2024 to Apr 2026.
   - Expected t, written now: about 2,000 trades in (a), standard error about 3.5 cents; a true 12-cent lean gives t about 3.4. This test can see the effect. The pilot's step 5 cannot.
   - Bars: (a) at least 12 cents before costs with t ≥ 3, and (b) at least 5.7 cents. **If (a) is under 5.7 cents, the Transformer pilot is closed: a learner cannot beat its teacher.**
   - Caveat, stated: block (a) is not untouched (MB1 searched it). It is the best available.
3. **Copy check of the code against his decisions** (laptop, seconds, totals only): side score and timing lift of `teacher.py` on the 307 acts, real and desk separately, beside two one-line baselines, saved to JSON and audited by the other agent. If the plain code scores about 0.62, a Transformer adds nothing. This becomes the benchmark, replacing the unsaved 0.62.
4. **Upper-bound money check on files already priced** (cycle 28's 633 trades, laptop, seconds): option return after commission for first-of-session and 45-minute-fresh moomoo entries under the +5 minute, +10 minute and reversal exits. Label it descriptive, because the subset was picked after outcomes: it is a best case. If the best case is at or under zero on real quotes, the "strongest styles" line is closed.
5. **Start the only clean test there is:** from 2 Dec 2026, log each real first-of-session entry (Trade Guard already records entries) and price a fixed 15-minute exit on live quotes. Fix the count now (first 100 entries for a first read, 400 for a verdict).
6. **Only if step 2 passes:** put the frozen code on forward paper for 20 trading days. Still no Transformer. A learner is worth building only if step 3 shows the code misses him badly **and** his held-out real entries beat the code's entries on money.
7. **If the owner still wants the Transformer run,** the minimum changes: generator from data to end 2023 only; causal labels; date-ordered split before variants; baselines; a timing gate at the true action rate; one named test window, contract, exit and rate; expected t written; "12 cents before costs" spelled out; PASS only after 20 days of forward paper.

Meanwhile the legs whose lean is larger than their cost stay the productive line and should not wait on this: direction A (dip-buy calls on QQQ / DIA, pull running) and the fear-dip morning call on forward paper (+419 cents on the session after, against a 14 to 21 cent cost, cycle 25).

### How the 1-3% was reached
- Chance the coded teacher plus correction has a true lean of 12 cents or more on real minutes it was not built on: **about 5%**. Evidence: his unfiltered real entries 6.8 cents (not significant); A8's model 3 cents; 0 of 9 copy / method attempts reached break-even on later data; about 40 separate measurements of 15 to 60 minute direction found 4 cents at most.
- Chance the Transformer route keeps it (the copy only loses): about 60%.
- Chance step 5 then shows t ≥ 2.5 and options above zero: 25-35%, from the power arithmetic in section 6.
- 0.05 × 0.6 × 0.3 is about 1%. Allowing for my own error, 1-3%.
- A no-edge rule passing by luck across the unstated choices of contract, exit and rate: about 1-3% as well.

### What would change my mind
- Step 2 block (a) at 12 cents or more with t ≥ 3 and block (b) above 5.7: then his coded way has an edge, I am wrong about finding 3, and forward paper should start the same day.
- Step 4 clearly positive on real option quotes with t ≥ 2 for a subset defined before looking: then the "strongest styles" deserve the forward test at higher priority.
- Nothing about a Transformer's accuracy on generated sessions would change it. That number measures how well a network copies a file.

---

Unsure, and said so: the exact count of replay sessions dated after 1 May 2026 inside the amendment's statistics (I did not open private files); who set the 13 "excluded" flags and when; the split of the 307 acts by source before May 2026 (I used the all-date source counts in the A8 result, so my weighted figures are approximate to a cent or two); whether a Nov 2026 quote file exists.
