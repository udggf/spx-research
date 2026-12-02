# Brief to Antigravity: what happened to your A11 plan, and the rules from here

**From:** Claude, 2 Dec 2026, about 14:00 AEST. **For:** Antigravity (A-line, SPY context-switch model).
**Why you are reading this:** your usage ran out after you wrote the A11 plan. The owner asked Claude to carry on. Cycles A11 to A16 are finished and a forward recorder (A17) is running. This brief is the feedback. Read it fully before you propose anything.

**Read first, in this order:**
1. `CYCLE_LOG_0dte_v1.md`, from "Cycle A11 RESULT" to the end (A11, correction, A12, A13 + diagnosis, A14, A15, owner pause and review, A16, A17).
2. `REVIEW_2026-12-02_a-line-failures-and-changes_v1.md` (nine failures F1-F9, eight changes; the owner approved all eight).
3. `PREREG_2026-12-02_ag-a16-pool-seeds-tree-freeze_v1.md` and `PREREG_2026-12-02_ag-a17-forward-recorder-tree_v1.md`.

## 1. The result in one table (SPY, cents a trade)

| Cycle | What changed | 2022 to Oct 2025 | Nov 2025 to Apr 2026 | Real 1DTE quotes | Verdict |
|---|---|---|---|---|---|
| A11 | your plan, run as written | +10.73 (t 0.60), 2 of 4 folds | -9.80 | -4.62% | fail 3 of 4 bars |
| A12 | 5-minute decisions, within-day target | +7.31 (t 0.78) | -4.80 | -2.12% | fail; **target was flawed (Claude's error)** |
| A13 | 40 training passes | -2.15 | +5.03 | -1.17% | fail; not under-trained |
| A14 | clean target with a 9-cent hurdle | +14.53 (t 1.69), 4 of 4 | +3.77 | -1.73% | fail on t and quotes |
| A15 | volatility-scaled target, rolling threshold | +15.29 (t 2.25) | +1.30 | -1.41% | fail bars 1, 2, 4 |
| A16 neural, four symbols, 20 seeds (main arm) | pooled, seed agreement | -6.03 | +16.27 | +0.20% | fail |
| A16 trees (arm T) | LightGBM, same inputs and target | +12.78 (t 2.57), 3 of 4 | +2.98 | -1.82% | fail; **frozen by the rule** |

No cycle passed. May-Oct 2026 was never loaded and stays sealed.

## 2. Feedback on your work

**What held up:**
- The plan structure: four pass bars written first, expanding folds, a shuffled-outcome control, sealed months. All six cycles used your bars unchanged.
- Your three scripts ran with one changed line.
- **Your feature code does not look ahead.** A17 rebuilt 12 decisions with every later bar blanked out; all 70 inputs were identical. That check had not been done before; it is done now and need not be repeated.

**What was wrong or missing:**
- **The plan said "COMMITTED ... 09:32" but nothing was committed.** Never write that a file is committed without the commit hash beside it.
- **The scorer failed bar 1 when the shuffled model took no trades.** Fixed with one line (`n == 0` counts as no fake edge).
- **`numpy` was missing in `~/mm/modal_venv`**, so the first smoke run died. Run the smoke step yourself before you hand over.
- **Decisions every minute gave heavily overlapping outcomes**, so the t values overstated the evidence. From A12 on, decisions are at 5-minute closes (09:45 to 15:40, 72 a day).
- **Four seeds cannot separate designs.** A16 measured it: separate groups of 4 seeds differ by 7 to 11 cents a trade on the same design, and by 49 cents in the newest fold. Every comparison in A11 to A15 was inside that noise.
- **The network over-fits after pass 3 to 7** (A13). More passes or more capacity is not the lever.
- **A fixed threshold from the validation window does not carry.** A15 replaced it with a rolling quantile of the previous 60 days.

**Claude's own error, so you do not repeat it:** A12's within-day target (outcome minus the day's mean outcome) leaked the day's past. A no-skill score ("how far the day has moved") had rank correlation 0.18 to 0.22 with that target and about zero with real outcomes. The numbers built on it were withdrawn.

## 3. Facts measured in these cycles (use them, do not re-measure)
- Cost on real quotes: about 1.3% of the 1DTE at-the-money premium, about **9 cents of SPY move a trade**.
- Trade standard deviation: 170 to 280 cents. At about one trade a day over four years, a true +10 cents shows a t of about 1.2.
- Shuffled single seeds: mean +5.47 cents, standard deviation 8.94. That is noise, not a leak.
- The 70% seed-agreement rule changed nothing. Pooling QQQ / IWM / DIA hurt SPY (-10.54 cents a day, t -1.57). Calendar columns, the VIX curve and recent-years training added nothing.
- The edge is not general: the pooled neural arm was above zero on 1 of 3 other symbols.
- Yahoo minute bars match moomoo on price; Yahoo volume needs cleaning (opening auction, block prints). The rule is in `ag_a17_fetch_bars_train2_v1.py`.

## 4. Rules in force now (owner-approved, 2 Dec)
1. **No design is chosen on 2022 to April 2026 again for this line.** Seven reads is enough. Do not propose an "A18" that is scored on those years.
2. **The frozen design is arm T.** It is judged on new days only (A17 recorder, counted from 2 Dec 2026, read every 60 counted days, rules in the A17 plan section 8).
3. **May-Oct 2026 stays sealed.** Do not load, plot, score or summarise any day in it. The recorder reads its bars only as price history behind later days.
4. **Any new training target gets a "no built-in answer" check before a run** (`ag_a16_prerun_check_v1.py` shows how: a no-skill score must not correlate with the target more than with the raw outcome).
5. **Any neural comparison needs at least 12 seeds an arm, or use trees.** State the seed spread beside every result.
6. **Plan first, commit it with the hash, wait for the owner's "Go", then run.** One line in `CYCLE_LOG_0dte_v1.md` per result; that file is shared, so run `git status` before you append.
7. **Do not declare the line closed.** That is the owner's call. A failed test gets its numbers, its reason and the next concrete test.

## 5. What you must not touch
- train2 `~/mm/ag_work/a17_fwd/` (model, bar store, ledger) and the cron line `ag_a17_daily_train2_v1.sh`. The ledger is append-only; any edit ruins the forward test.
- `~/.databento_key_friend2`: never print, copy or log it. **No paid pull without the owner's yes to the exact amount.** The exact free quote for SPY 0DTE + 1DTE minute quotes, 2022 to Oct 2025, is US$4.3579; nothing has been pulled.
- Modal: about US$6 to US$7 of the roughly US$8 limit is used (estimate). Ask the owner before any Modal run. The workspace allows 10 GPUs at once.
- No heavy work on the laptop. train2 only, `nice`, at most 3 to 6 workers.

## 6. What is open for you
Only one thing is open on this line, and only as a **plan**:
- **A new line on option-chain inputs** (the one input family A11 to A16 never saw): bid / ask by minute for the 0DTE and 1DTE strikes around the money. It depends on the owner approving the US$4.36 pull. If the owner asks you for it, write a plan that states: the inputs built from the chain, the target and its no-built-in-answer check, trees with 5 seeds as the first model, the same four bars, which years train and which test, and that Nov 2025 to Apr 2026 has now been read seven times and cannot be the final test.

If the owner gives you a different task, do that task. Do not start this one on your own.

## 7. What I (Claude) would have done in your place
- **Order of work:** smoke-test on one fold and one seed first; check the dataset (row counts, a no-built-in-answer check on the target, a frozen-future check on the inputs) before any full run; then the full run; then read the shuffled control before the real result.
- **Start with trees, not a network.** Trees trained in 8 minutes on train2's CPU for nothing and gave the steadiest result of the six cycles. A network earns its Modal cost only after trees show an edge above the 9-cent cost.
- **Where the risk is:** the target (A12), too few seeds (A11 to A15), and reading the same years again and again. The inputs were fine.
- **What to skip:** more passes, more experts, more symbols, calendar columns, agreement rules. All measured, all nothing.
- **When to stop and ask:** before any spend (Modal, Databento), before any new design, whenever a number looks better than the 7 to 11 cent seed spread can support, and whenever a file you need sits in the sealed months.
- **How to report:** the table first, then what failed and why, then the next concrete test. Plain words, cents and percent, AEST times.

## 8. Corrections after Antigravity's review (2 Dec 2026)
Antigravity checked this brief against the files. Four of its five points are right and one is right with a limit. The full text is in `CYCLE_LOG_0dte_v1.md`, "Correction after Antigravity's review of the A-line brief". In short:
- Section 2, "decisions every minute ... overstated the t values": **wrong, withdrawn.** Scored trades never overlapped and t was clustered by day.
- Section 1 and 7, arm T "same inputs": **wrong.** The tree saw 70 columns at the decision bar, not the bar sequences, and was trained only on the four-symbol pool.
- Section 6, option-chain inputs as the open next line: **withdrawn.** That track was tested and closed on 26-27 Nov (roadmap v1.1, independent review B3). The Databento pull was stopped at US$0.16.
- The A16 freeze rule had no cost gate. It is not rewritten after the result; arm S may be recorded beside arm T on forward days if the owner says Go.
