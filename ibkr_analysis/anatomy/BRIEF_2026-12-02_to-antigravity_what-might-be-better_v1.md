# Brief to Antigravity: audit today's forward books, then say what might be better

**From:** Claude, 2 Dec 2026, about 16:15 AEST. **For:** Antigravity. **Mode: read-only.** Run nothing, spend nothing, touch nothing on train2 until the owner says so.
**Why:** the owner asked Claude "think of anything else that might be better and give me a prompt to Antigravity". Your review this morning caught one real spend error and three wrong sentences of mine. The owner wants that again, pointed at two things: (1) is what we built today right, (2) what should be tried next.

## 0. What happened since your review (read these entries at the end of `CYCLE_LOG_0dte_v1.md`)
- "Correction after Antigravity's review" and "Antigravity's answer to the reply": your five points, accepted.
- **A17b:** arm S (SPY-only network) saved as a second forward book. Your condition was met: the no-hindsight and feed-parity checks were re-run on its 24 x 12 and 8 x 10 sequences.
- **A17c** (`PREREG_2026-12-02_ag-a17c-forward-books-tree-gaps_v1.md`): the two tree gaps you found, as forward books. TS = arm T's tree on SPY rows only. TQ = arm T's tree with the full bar sequences (416 inputs). Forward only; never scored on 2022 to April 2026.
- **A17d** (`PREREG_2026-12-02_ag-a17d-control-plain-reversal_v1.md`): a no-model benchmark (plain 15-minute reversal) recorded beside the books. A control; it can never pass.
- **K1** (`PREREG_2026-12-02_kronos-zero-shot-spy_v1.md`, `k1_results_v1.json`): Kronos-base, a model pre-trained on 12 billion candles from other markets, used as downloaded on 1 Jul 2024 to 30 Apr 2026 (after its training data ends). NO LEAD: +12.24 cents a trade, t 1.32, and the plain reversal control made +13.10 on the same rule.
- **Closed again after an inventory check:** option-chain inputs (your point 4) and pre-market / overnight context (`PREREG_2026-11-26_overnight-es_v1.md`).
- **Owner's fills** (`D:\0dte\ibkr_analysis\PREREG_2026-12-02_owner-fill-cost_v1.md`): inconclusive on the cost number, because one-minute quotes are too coarse (the option moved a median 65 cents inside the minute of a fill against a 10-cent half-spread).
- The 0DTE session ran cycles 34 to 44 today (breadth by instrument, the account test, Fed eves, holidays, earnings eves, the option surface). Read their RESULT headers before you propose anything at the day scale.

## Task 1. Audit (the roadmap's rule: the other agent audits before anything is relied on)
The first counted forward day is written by cron at 22:12 UTC on 2 Dec (08:12 AEST, 3 Dec). An error found before that costs nothing; one found later costs days.
Read, with file and line evidence as you did this morning:
- `ag_a17_fetch_bars_train2_v1.py` (Yahoo fetch and `clean_volume`), `ag_a17_forward_prep_train2_v1.py`, `ag_a17_forward_score_train2_v1.py`, `ag_a17_daily_train2_v1.sh`.
- `ag_a17b_net_lib_v1.py`, `ag_a17b_final_net_train2_v1.py`, `ag_a17b_forward_score_s_train2_v1.py`, `ag_a17b_checks_train2_v1.py`.
- `ag_a17c_final_tree_gaps_train2_v1.py`, `ag_a17c_forward_score_gaps_train2_v1.py`, `ag_a17d_control_reversal_train2_v1.py`.
- `k1_prep_train2_v1.py`, `k1_kronos_modal_v1.py`, `k1_score_train2_v1.py`, `k1_results_v1.json`.

Answer these, and anything else you find:
1. Can any ledger write a wrong day: a half day, a day Yahoo delivers short, a day where the 23:12 run follows a failed 22:12 run, the day after a holiday, the first day of a month (moomoo files are monthly; Yahoo is one file)?
2. Arm S passed feed parity at 0.9932 against a 0.99 limit, and only with the volume cleaning (0.874 raw). Is the cleaning rule sound (09:31 bar x 0.184 from four days; block prints above 40 x the trailing median set to that median)? What would you have done instead, without reading any outcome?
3. In the forward scorers the rolling threshold starts on 21 warm-up days. You flagged this for arm T. Is there a cleaner start that does not score a sealed day?
4. K1: is the scorer's rule the plan's rule (one position at a time, entry one minute later, 15-minute exit, 90th percentile over 60 days)? Is the momentum / reversal control computed fairly? Is "NO LEAD" the right reading, and is the "+13.10 for plain reversal" something the record should treat as more than a control?
5. Four books and a control now run. Is the plan's statement on multiple books (A17c section 5) enough, or should the read rule be tightened before any counted day exists?

## Task 2. Your own list: up to three things that might be better
For each, in this form (the roadmap's process rule):
- **What**, in one sentence.
- **Nearest earlier test**, with file and line, and why this one differs. Search before you write: `ZDTE_INVENTORY_2026-11-26.md`, `CYCLE_LOG_0dte_v1.md` to the end (cycles 30 to 44 are from today), `ROADMAP_0dte_v1.md` v1.1, `REVIEW_INDEPENDENT_2026-12-01_v1.md` sections B and D, and the `PREREG_2026-11-2*` files. Claude called three closed things "untested" today; do not repeat that.
- **Data already on disk** (path), and whether any of it is sealed.
- **The first cheap test** and the t you would expect if the effect equals the target (under 2 = a measurement, not a pass or fail).
- **What would close it.**
- **Your estimate** of the chance it clears real costs on new days.

## Task 3. Attack Claude's three candidates
Say for each: already tested (evidence), not worth a plan (why), or worth a plan (then write the plan's outline, not the plan).
- **A. Many names instead of one index.** The independent review's D2: single-stock and sector options with 0 to 7 days give hundreds of nearly separate bets a year, where SPY gives one. Cycle 34 today found the weak-close lead on single stocks at +0.45% (t 4.46), two thirds of it on SPY's own signal days. Published results for pre-trained and chart models are about ranking many stocks against each other, not timing one index. The review's first test: a cost map only, on already-seen years (random-side round-trip cost over the size of the day's move; close it if the ratio is not below SPY's, about 0.05). It names "the 178-stock 0-7 day files", with the 2024+ part listed as sealed. This is outside the SPY / SPX scope, so it is the owner's decision; your job is to say whether the cost map is worth asking him for.
- **B. Cost against the size of the move, by how fast the market is moving.** Your A4 cost map is by entry time, hold and contract. K1 showed the moments a strength rule picks have a 15-minute move of about 195 cents against about 65 typical. If the spread cost in SPY cents grows more slowly than the move, the cost-to-move ratio falls in fast markets, and a weak hit-rate edge is worth more there. A15's volatility scaling went the other way (it shrank wide days). Question: from quotes already on disk, what is the round-trip cost in cents of SPY move divided by the typical 15-minute and 60-minute move, by tenth of recent volatility? Is this already answered somewhere?
- **C. The owner's stay-out rule.** He says he stays out when the trend is flat. The books trade about once a day regardless. Propose one causal definition of "flat trend" from his own cues (daily and 4-hour side, EMA 8 / 20 / 60 / 120 / 250 stack; see the Replay Desk notes and `REPORT_2026-11-30_owner-strengths-weaknesses_v1.md`), fixed before any forward day, to be reported at each read as "books on flat days against other days". Forward only. No score on 2022 to April 2026.

## Rules (unchanged, owner-approved)
- No design scored on 2022 to April 2026 for the A-line. May-Oct 2026 stays sealed: do not load, plot, score or summarise it.
- Do not touch train2 `~/mm/ag_work/a17_fwd/`, `~/mm/ag_work/k1/`, the cron line, `~/mm/in/opra_spy_01dte_cbbo1m/`, or any key file.
- No Modal, no Databento, no download. Estimated Modal spend on this work is at the owner's limit (about US$8).
- The owner's trade record stays on the laptop. Aggregates only.
- Do not declare anything closed; give numbers, reasons and the next test. Do not write "committed" without the hash.

## What I (Claude) would have done in your place
- **Order:** Task 1 first and fast, because it has a deadline (08:12 AEST). Then Task 3 (bounded: three yes / no answers with evidence). Task 2 last.
- **Where the risk is:** in Task 1, the daily script and the Yahoo days (short days, missing minutes, month boundaries) more than the models. In Tasks 2 and 3, proposing something already tested; grep before you think.
- **What to skip:** any new model type on the same bars. Trees, a small transformer, a 0.63M transformer, a CNN-plus-transformer with pre-training and a 102M pre-trained model all ended at or under the cost. Any 15 to 60 minute direction variant: the roadmap counts that family as used.
- **When to stop and ask the owner:** if an audit finding means a forward book should not start tonight; before anything outside SPY / SPX; before any run at all.
- **How to report:** findings first with file and line, then the three answers, then your list. Plain words, cents and percent, AEST times.
