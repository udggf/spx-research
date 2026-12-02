# Plan: what must be addressed before any new tree or model, who does it, and the two reserved years

**Written:** Claude, A-line, 2 Dec 2026, about 22:20 AEST. Revised before its first commit to take in Antigravity's audit of the autopsy (pasted by the owner at about 22:05) and the owner's second reservation.
**Owner's decisions (2 Dec 2026):**
1. "we only start new tree or model after addressing those" (the mitigation table of `TREE_AUTOPSY_2026-12-02_v1.md`, section 7).
2. "highest impact, split between you and Antigravity."
3. "I want a whole year out of sample this time": "B, no one year wait", then "can we reserve 1 year from today as well ... for 2". I first read the second as the year AHEAD; the owner corrected it the same evening: "no not 2 dec, 2 dec 2025 to 2026 dec 2 reserved". So two years are reserved: calendar 2021, and the year BACK from today, 2 Dec 2025 to 2 Dec 2026.
4. "dont test the new tree yet ... talk to me first." The diagnostic re-fits (TD1) were stopped before any finished and are not resumed.

## 1. The standing rule
**No tree or model is fitted, tuned or re-fitted, as a design, a variant or a diagnostic, until every item in section 4 is ADDRESSED and the owner says go.** Allowed meanwhile: checks of his reads on market data (no model), reading the saved model's structure, feature code and its no-hindsight tests, written specifications, audits. The running books keep recording; nothing in them changes.

## 2. The two reserved years
Enforced by `holdout_2021.py`: new A-line scripts drop these rows or stop.
**(a) Calendar 2021, read once as soon as the next design is frozen.**
- No check, description, feature study, fit or tuning uses a row dated in 2021 from this commit on. A margin (23 Dec 2020 to 7 Jan 2022) is also kept out of training.
- Why 2021: the only full year on which no A-line model was ever tested. The old tree's result is known for every year from 2022, and the mitigations were drawn from those years.
- What it is not: untouched. A11-A17 were trained on it; TF1 and NB-A (2 Dec) pooled it into their "2019-2021" half; step zero and cycle 31 included it in larger blocks. No figure for 2021 alone was ever printed. It is also one kind of market (a steady rise, low volatility).
**(b) The year back from today, 2 Dec 2025 to 2 Dec 2026, read once as soon as the next design is frozen** (corrected 2 Dec, about 20:45 AEST by the server clock; the first version of this section reserved the year ahead, which was my misreading).
- No check, description, feature study, fit or tuning uses a row dated 2 Dec 2025 to 2 Dec 2026 from this correction on. A margin before it (20 Nov to 1 Dec 2025) is also kept out of training.
- Why it is worth having: it is the most recent year, so it is the market the design would trade in, and no wait is needed.
- What it is not: unseen. The OLD models results on it are known and the mitigations were drawn partly from them: the A16 walk-forward covered Dec 2025 to Apr 2026 (and the forward models were early-stopped and had their entry bar set on Nov 2025 to Apr 2026); the sealed read covered May to Oct 2026; the autopsy, the opened-tree write-up and the chart page describe the trees trades in these months (including the VIX reversal); TF1, NB-A, CS1 and K1 used its market data; Nov 2026 is the warm-up of the nightly ledgers. So a NEW design has never been run on it, and from now nothing is chosen on it, but a pass here is easier than on truly new days because the lessons came partly from this period. Of the two reserved years 2021 is the less examined; this one is the more relevant.
- **New days (3 Dec 2026 on) are not reserved by the owner, and stay clean at no cost:** nothing is designed on them (`keep` drops them), the books already running keep recording, and they are a free third check that grows night by night. Their ledgers are looked at for row counts and mismatch logs; results only when the owner asks or a plan calls for it.
**What one year can show (so the bars are set honestly):** about 250 sessions; at 1.5 trades a day and a trade swinging about 170 cents the standard error is about 9 cents. A true +10 cents shows a t of about 1.1. One year confirms about +18 cents or more, or a smaller edge only if the design trades more often or its trades swing less. Two reserved years together give about 500 sessions and a standard error near 6 cents. "Unclear" is a possible outcome and the bar will be written with these numbers.
**Training data for the next design:** Dec 2018 to 22 Dec 2020, and 10 Jan 2022 to 19 Nov 2025. The cost of this reservation: the design is trained without the most recent year.

## 3. What Antigravity's audit changed (accepted)
Its report is the owner's paste of 2 Dec, filed in the log entry "Antigravity's audit of the autopsy". All 70 input names match. The three headline findings hold, each with a limit. Accepted corrections:
1. **A cause the autopsy missed, inside the exit rule.** The quick-target exit takes profit as soon as the 5-minute band is stretched 0.85 in the trade's favour with a small profit (0.30 of a 15-minute range) and a stalling bar (`ag_a16_prep_symbol_train2_v1.py` line 148). A trade entered at the band's edge starts with that shortcut already armed: a tiny take-profit and a far stop. The +79 / -153 shape is partly built into the exit, not only learned.
2. **The Huber loss, not the -150 floor, is what hides large losses.** Under Huber with a width of 75, a -150 loss and a -450 loss push the fit equally. On a payoff of 67% at +70 and 33% at -162 a squared-error fit sees about -7; Huber 75 sees about +33. Removing the floor alone would change nothing.
3. **"Nothing it was given separates winners from losers" was too strong.** It was checked on 8 of the 70 raw inputs. True for the tree's own score; unproven for the inputs it ignores.
4. **The score-against-result table mixes actions** (low scores are mostly midline-hold and runner, the top is all quick target). The runner actions had the best rank agreement with reality (0.08 to 0.10) and never traded because their forecasts sit lower.
5. **"A quarter of it memorises days" is an inference.** The real risk is structural: four symbols x 72 decisions is 288 rows a day against a minimum leaf of 200, so one leaf can isolate one to three dates. The clean check is to count distinct days per leaf.
6. **Two inputs are exact duplicates** (price vs 5-minute band appears twice; the 30-minute band twice).
7. **In the write-ups:** the "candle and bar shape, 2%" family wrongly included the hourly candle scores (1.6 of the 1.8); the one- and five-minute candle inputs carry about 0.2%. The cost-of-waiting figure in TF1 (a median 83 cents) is conditional on the short timeframes later agreeing and ignores the half of cases where waiting avoided a loss. NB-A's one supported read (the hourly candle turning up) used an unfair base and must be re-checked against "prior hour down, no turn". The chart page had no mark at the decision minute.

## 4. The work, by impact, and who does it
Ranking follows the audit where it had evidence. Each item is ADDRESSED when its deliverable exists and the other agent has checked it.

| # | Item | Why it ranks here | Claude | Antigravity | Owner |
|---|---|---|---|---|---|
| 1 | **Fix what it is scored on AND the exit shortcut, together** | These two are measured causes of "many small wins, a few large losses". Fixing one without the other re-teaches the same trap | Specify the training target: real cents, squared error or a loss chosen on purpose, wide or no clipping, and the "no built-in answer" check on it | Remove the 0.85 shortcut from the exit code or make it an explicit, separate exit style; show by the frozen-future test that outcomes do not look ahead | ANSWERED 2 Dec: "it is allowed; quick scalp might exist for a sudden rebound or drop within a minute, from low to high or vice versa, and quick exits". So the scalp becomes its own named exit (`SPEC_2026-12-02_next-design-target-exits-hygiene-bar_v1.md`, section 2) |
| 2 | **Data and day-memory hygiene** | Extreme rows were never inspected; a leaf can memorise single days | Specify day-level inputs as coarse bands or drop them; a minimum of distinct days per leaf; remove the two duplicate inputs | Find the -3,600 to -4,300 cent rows (symbol, date, minute; crash or bad print); count distinct days per leaf in the saved model (reading it, no fitting); say whether the 5-minute band should stop rolling across the overnight gap | - |
| 3 | **A fixed entry bar** | The old bar was picked on a t of 0.75 among four candidates | Specify one trade rate in advance | Audit | - |
| 4 | **His reads, one at a time** | New information is the only thing that can separate winners from losers, and nothing is built on a read until it passes alone | Batch B and Batch C on market data with both reserved years excluded; re-check the hourly-candle read against a fair base; correct the TF1 wording | Audit each batch; propose on paper how a PASSED read would be encoded (events with memory, named levels) | Wording where a read is ambiguous (the range read; which swing is "the" level) |
| 5 | **The reserved-year plan** | The read must have its bar written first, with its power | Write the plan for the 2021 read and the Dec 2025 - Dec 2026 read | Audit before any read | Approves the bar |

**Gated, not started:** "wait for the pullback, then enter" and "a second kind of evidence before entry". TF1 and NB-A found that waiting and confirmation, as coded so far, add nothing after the wait. They are built only if a specific read passes its own test in item 4. The owner's definitions are still welcome, because a better definition is how such a read could pass.
**Dropped on the audit's evidence:** raising the 400-tree limit (the sequence tree had it raised to 2,000 and still lost); an ensemble by era (it thins the training data without touching the objective or the inputs); a tighter stop as a model fix (it limits the worst trade, which stays an account-level risk rule, but creates no edge).

## 5. Order
1. Now, in parallel. Claude: Batch B and Batch C, the R3 re-check, the target specification. Antigravity: the extreme rows, the leaf day-count, the exit shortcut.
2. Each audits the other's deliverable.
3. When items 1 to 5 are ADDRESSED: Claude writes the plan for the new design and for the reads of the two reserved years; Antigravity audits it; the owner says go. Only then is anything fitted.

## 6. Readiness (2 Dec 2026, about 22:50 AEST by the train2 clock)
| # | Item | State | Where |
|---|---|---|---|
| 1 | Scoring and the exit shortcut | ADDRESSED on paper: target, loss, four checks specified; the owner allowed the scalp; Antigravity measured the shortcut (43% of exits on stretched entries, no money added) and wrote the diff for four exit styles; its four tightenings are in | `SPEC_...target-exits-hygiene-bar_v1.md` sections 1-3, 8; `~/mm/ag_work/ag_next_design/t3_results_v1.json` |
| 2 | Data and day-memory hygiene | ADDRESSED on paper: no bad prints (all 2,373 extreme cells are real moves); day inputs in three bands; 30 distinct days a leaf; duplicates out; the band restarts each day | SPEC section 4; `t1_summary_v1.json`, `t2_results_v1.json` |
| 3 | A fixed entry bar | ADDRESSED on paper: top 2% and above the 9-cent cost; audited | SPEC section 5 |
| 4 | His reads one at a time | ADDRESSED: 29 checks, chance level; Batches B and C audited (hold); no read goes in as new information; the two best are already inputs | the three NB preregs; SPEC section 6 |
| 5 | The reserved-year plan | WRITTEN; waits for Antigravity audit and the owner approval of the bar | `PREREG_2026-12-02_reserved-year-reads_v1.md` |

**Not yet done, each behind its own go from the owner:** (a) rebuild the dataset to the specification and run checks A to D (no model); (b) the design plan (model family and settings), then the fit; (c) the one read of the reserved years.

## 7. Owner go (2 Dec 2026, about 23:00 AEST): "all approved split work work together"
Approved: the bar of the reserved-year read, and the dataset rebuild with checks A to D. **Not asked and not approved: fitting.** That stays behind the design plan and its own go.

**Split of the rebuild:**

| Step | Who | Deliverable |
|---|---|---|
| R1 | Antigravity | The new prep (a copy of its own `ag_a16_prep_symbol_train2_v1.py`): four exit styles (`sim_4_exit_styles`), the shortcut out of the target exit, the 100-minute band restarted each day, all four symbols; the frozen-future test on the eight outcomes and on the changed inputs; the dataset `ag_n1_dataset.npz` |
| R2 | Claude | Checks A to D on the new dataset (`n1_checks_abcd_train2_v1.py`, already written and tried on the old outcomes); the input step (68 inputs, day-level inputs in three bands with terciles from allowed rows); audit of the new prep |
| R3 | Claude writes, Antigravity audits | The design plan: model family, settings, the leaf audit, the stopping months inside the allowed rows, what is frozen and hashed |
| R4 | Owner | Go on fitting |

## 8. R4: the owner's go on fitting (2 Dec 2026, "yes")
Asked: "Reply yes to both" (the amendment to checks B and C, and the go on fitting). Answer: "yes". So: checks A to D count as passed on `ag_n1_dataset.npz`; design N1 may be fitted in the order of its plan: Stage 0 (null run), Stage 1 (gate G), Stage 2 (final models) only if G passes. **The read of the reserved years is NOT covered by this go.**
Order kept: the null run starts at once (it only exercises the code on shuffled outcomes); the gate waits for Antigravity's read of `n1_fit_train2_v1.py`.

## 9. Outcome of design N1 (2 Dec 2026, 22:28 AEST)
Null run PASS. Gate G NO PASS: 13 trades in four test years (0, 2, 7, 4), mean -102.9 cents (t -0.98). No final models. **The reserved years were not read and stay reserved.** Full result: `PREREG_2026-12-02_design-n1-tree-real-cents_v1.md` section 13.

## 10. One reserved year used (2 Dec 2026, 22:56 AEST)
On the owner's word ("Just do them"), the frozen scorecard S3 was read once on 2 Dec 2025 to 25 Nov 2026: FAIL (-8.6 cents for two or more agreeing votes, t -1.2; +17.5 on its build years). `PREREG_2026-12-02_scorecard-s3-recent-era-reserved-read_v1.md`. **Calendar 2021 is still reserved and untouched.** `holdout_2021.py` is unchanged: the 2025-2026 window stays blocked for ordinary scripts, so nothing drifts onto it by accident.
