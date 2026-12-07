# Handover: hourly scorecard, step 4 ("a bigger edge per trade") - written 7 Dec 2026 ~23:45 AEST

Paste this file's path to a new session: "Read `D:\0dte\ibkr_analysis\anatomy\HANDOVER_2026-12-07_hourly-card-step4_v1.md` and do the task in it."

## The hourly scorecard in one paragraph
At 10:35, 11:35, 12:35, 13:35 and 14:35 New York time, nine votes read from SPY's own bars are added up with fixed points. Up points: NEW0 1h turns
high 3.3, short stretch on the daily far side 3.0, contraction-day breakout 2.6, solid candle 1.4, hourly candle turn 1.1, heavy volume 0.5. Down
points: RSI 1h turns low 3.3, daily Bollinger turns low 1.9, breakout 1.8, bigger chart stretched low 1.5, hourly candle turn 0.7. Net 3.0 or more
= buy at the close of the next minute, sell 60 minutes later. Frozen rule: `PREREG_2026-12-07_hourly-card-forward-paper_v1.md`.

## State (7 Dec 2026)
- Frozen and recorded forward on paper from 8 Dec 2026 on train2: shares `hc_fwd_record_train2_v1.py` (cron 45 22,23 UTC Mon-Fri), option book
  `hc_fwd_options_train2_v1.py` (cron 35 12,14 UTC; cap US$0.10, friend2 Databento key). Results in `~/mm/ag_work/hc_fwd/` (`hc_summary.json`,
  `hc_options_summary.json`). First look at 30 trades, verdict at 90. Do not edit any of it.
- Past data: shares +14 / +10 / +9 cents a trade after cost (2022-25 / 2019-20 / 2017-18), about 78-94 trades a year; in-the-money SPY call about
  +1.4% a trade; on SPX quotes 2024 - 19 Nov 2025 +2.18% on 131 trades; 4-point bar +2.5 / +8.0 / +4.2 / +9.0% in the four option periods.
- It adds about 41 trading days a year beyond Trading Model V1 (about 26), almost no overlap.
- Step 4 done so far, all filed with results: other markets (`PREREG_2026-12-07_hourly-outside-votes_v1.md`), the option market's own hour
  (`PREREG_2026-12-07_hourly-option-hour-votes_v1.md`), the call on 2024-25 and the "dearer" rule
  (`PREREG_2026-12-07_hourly-call-2024-25-and-dearer-rule_v1.md`): no new vote, no option-side filter. Do not re-test those.

## The task: the entry test
The card buys at the close of minute t+1. The owner buys while the 1-minute chart is still dropping. Test whether a resting bid a little under the
decision price during the first few minutes (filled on a dip, skipped otherwise) beats buying at once: shares first (9 cents per $680), then the
in-the-money call; build (to 19 Nov 2025), 2019-20, 2017-18; skipped trades counted honestly (money a year, not only mean per trade). Two or three
variants, named in advance.

## Method (fixed)
- Prereg file with the exact rule, pass bars and expected odds, COMMITTED before any number. One run (script asserts the result file is absent;
  result chmod 444). RESULT appended with the mechanism (where it won and lost). `CYCLE_LOG_0dte_v1.md` line. Name the next test.
- Build on `svs8_train2_v1.py` (hourly rows, `load`, `score`), `svs9_train2_v1.py` (SPY call), `hox_train2_v1.py` (SPX call). New files only.
- train2: `cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore <script>`; the laptop has no Python. Check `ssh train2 date -u`
  before writing a time label (AEST = UTC+10).
- Commit only your own files, ending `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`. Never stash, reset or switch branches.

## Hard rules
Never read calendar 2021 (23 Dec 2020 - 7 Jan 2022) or anything from 20 Nov 2025 on, and never plan a read of them. Single bought options only.
Paper only. No paid pulls without the owner's yes to an amount. Never print or open key files. Do not touch Model V1 files, reviewed scripts, the
recorders, the crontab or the weather bot. No "without the best N trades" bars. Short plain replies, bullets, no tables.

## Paid data: owner's approval (7 Dec 2026 ~23:58 AEST)
Owner: "If data no tezort daya bento limit 50 approved", confirmed as **US$50**. This replaces "no paid pulls" above for tonight's hourly tests only:
- Only when a test needs data that is NOT on train2 (check first; say in the prereg what is missing and why it is needed).
- Friend 2's Databento account only (`~/mm/gex/friend2_db_key_v1.py`; the key is never printed or opened). Total across all of these tests: US$50,
  tracked in a new ledger `~/mm/ag_work/hourly_pull_spend.json` (cost checked free with `metadata.get_cost` first, written to the ledger BEFORE the
  request is sent, one copy at a time with a file lock, as `hc_fwd_options_train2_v1.py` does). Also add each pull to `~/mm/gex/friend2_spend.json`.
- State the quoted cost of every pull in the prereg before sending it; no single pull over US$15 without a line saying what it buys.
- Never pull calendar 2021 or anything from 20 Nov 2025 on. Pulls for the held-out years (2017-18, 2024 - 19 Nov 2025) may be downloaded but not read
  by a screen.
- The hourly record's own option book keeps its separate US$0.10 cap; do not touch `hc_fwd/spend.json`.

## Entry test: fill rule (from the cost research filed in `RESEARCH_2026-12-07_next-hour-predictors_claims_v1.md`)
A resting bid is filled only when a later 1-minute bar trades strictly BELOW the bid price; a touch is not a fill. Report the trades missed (and what
they would have paid) beside the trades filled, and judge on money a year including the missed ones as zero, not on mean per filled trade.

## Owner, 8 Dec 2026 ~00:08 AEST: "You are in charge approvals granted databento dowbload 60 dollar approved"
- The Databento limit for tonight's hourly tests is now **US$60** in all (was 50), friend 2's account only, same ledger and rules as above.
- "In charge" for this night means: choose, order and run the queued tests without asking. It does NOT lift the standing rules: calendar 2021 and
  20 Nov 2025 onward stay closed; the held-out years (2017-18, 2 Jan 2024 - 19 Nov 2025) are not read to check a pass; paper only, no orders;
  the frozen record, recorders, crontab, Model V1 files and the weather bot are not touched; prereg before every number.

## Owner, 8 Dec 2026 ~00:10 AEST: "If anything fails understand why then queue later improvements"
For every test tonight that fails or only leans:
1. Run the breakdown BEFORE writing the result: by period and year, by decision slot, by SPY up-hour against down-hour, by day type (trend / quiet,
   VIX level known the day before), and where the idea won against where it lost. Write the mechanism in the RESULT, never just "no edge".
2. From that breakdown, write at most TWO concrete improvements, each with the reason it should fix the failure, into
   `IMPROVEMENT_QUEUE_2026-12-08_hourly_v1.md` (create it; one entry per idea: test it came from, what failed and why, the change, the data needed,
   the years it may use). An improvement is a NEW pre-written test, never a re-run with a bar moved after seeing the result.
3. Improvements are run only after the first pass through tonight's queue is filed, in the order written, each with its own prereg; they use the
   same screening years (2019-20, 10 Jan 2022 - 29 Dec 2023) and the same held-out years. Say in each prereg that it is a second look at seen days
   and how many variants of that idea have now been tried.
4. Anything not reached stays in the queue file for the next night; the morning summary lists it.
