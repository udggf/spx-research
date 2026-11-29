# Antigravity brief: peer review of the "copy the owner into a bot" work, and how to make the knowledge transfer more efficient

Written 27 Nov 2026 23:44 AEST by Claude for the owner.

This is research only. No orders, no broker connection, no paid data, no installs. Do not touch train2 jobs, cron, paper bots or the VPS.

Work in `D:\0dte\ibkr_analysis\anatomy`. New files only, prefixed `ag_kt_`. The owner reads on a phone, so use plain words and keep it short.

## The goal

The owner trades SPX same-day options by eye. He reads candles and momentum across D / 4h / 1h / 15m / 5m / 1m, with Bollinger 20/2, RSI 6 and his NEW0 indicator. He wants a bot that copies his read and then improves on it.

Over one evening we tried several ways to transfer his knowledge to a bot (listed below). You have two jobs:

- **A. Peer review:** is each step's method, data and conclusion right?
- **B. Efficiency:** design a better, cheaper way to get his knowledge into a bot.

His time is the scarce resource. He gets tired; one evening produced 120 + 30 + 30 labelled moments.

## What was done, and the results (verify; do not take on trust)

Read the PREREG / REPORT files named below. Each step lists its key numbers.

1. **Replay Desk: 120 hidden-date SPY moments.** He picked Buy / Hold / Sell and a holding time of 5 / 15 / 30 / 60 min.
   - Answers: `replay_desk_answers\data\users\me\m*.json`.
   - Script and output: `replay_desk_read120_v1.py`, `.out`.
   - Clean-data rerun: `replay_desk_read120_clean_v1.py`.
   - Result: 98 trades, right 61%. Before the 4h / D charts were added it was 56%; after, 68%. Random-direction placebo p ≈ 0.02 / 0.01. 5-min holds 42%, 60-min holds 72%.
2. **His calls priced on real same-day options** (`PREREG_2026-11-27_owner-calls-real-options_v1.md`, `owner_calls_options\`).
   - 74 priced. Mean +2.2% a trade, placebo 11%: **FAIL**.
   - Post-hoc only: with 4h / D charts +12.1%; 60 min +11.2%; 5 min −8%.
3. **Teach-back round 1**: Claude's hand-written rules (`paper_bots\teachback_data_v1..v3.py`) on 30 new moments, graded by him (`teachback_answers\`).
   - Grades: call Right 20 / Partly 7 / Wrong 3.
   - Fixed 60-min trades: 10/21 right, 0.00%.
   - His notes: the holding time is dynamic, entries need a confirmation candle, a range is not a trend, and more (see `OWNER_PROCESS_2026-11-27_from-replay-notes_v1.md`).
4. **Teach-back round 2**, v2 rules (`paper_bots\teachback_r2_data_v1.py`). Built but not graded.
   - The v2 exit rule: 7/20 in profit, −0.02%.
5. **Copy model v1**: logistic on 64 chart inputs, trained on his 120 calls (`owner_copy_model_v1.py`, `REPORT_2026-11-27_owner-copy-model_v1.md`).
   - Leave-one-out: Buy vs Sell 70% (baseline 60%); Buy / Hold / Sell 53-56%.
   - On options: −3.2% (his +2.2%).
6. **Copy bot scaled to 63,000 moments plus a 12-setting optimisation** (`PREREG_2026-11-27_copy-bot-optimise_v1.md`, `copy_bot_scale_v1.py`, `copy_bot_grid_v1.py`).
   - Confirm 54.5% (bar 55%), +0.009% an hour: **FAIL**.
7. **His real trades split into skills** (`owner_real_trades_decompose_v1.py`, `.out`).
   - 562 IBKR + moomoo positions.
   - Direction at fixed holding times: coin flip.
   - Exit timing beat shuffled holding times: 98% on moomoo, 80% on IBKR.
   - moomoo +$17k, IBKR −$16k.
8. **Exit bot** trained on moomoo, tested on IBKR (`PREREG_2026-11-27_exit-bot_v1.md`, `exit_bot_v1.py`, `exit_bot_v1_diag.py`): **FAIL**.
   - The inputs barely predict when he exits.
9. **Blind independent agent**: learns from his notes on m000-m059 plus the teach-back, then calls 30 of m060-m119 blind (`PREREG_2026-11-27_blind-agent-trade_v1.md`, `agent_blind_trade\`, `blind_agent_score_v1.py`).
   - It may still be running when you start.
   - Do NOT write anything in `agent_blind_trade\`.
   - Read `agent_calls.json` only once it exists.
10. **Data audit** (`DATA_AUDIT_2026-11-27_v1.md`).
    - The hf SPY 1-minute file had bad high / low prints, now repaired in `hf_spy_stock_1m_clean.parquet`.
    - moomoo 1m needs `spy_clean_wicks_v1.clean`.
    - All reruns were unchanged.

## Part A: peer review (do this first)

For each of steps 1-9:

1. Re-run or recompute the key number from the files. Report "reproduced" or the difference.
2. Look for:
   - look-ahead: a feature or chart using a bar at or after the decision; for 4h / D the forming candle is allowed, a completed future candle is not;
   - leakage: in the copy model, the scaled run and the blind agent folder;
   - wrong time-stamp conventions: moomoo `time_key` = bar END; OPRA cbbo rows = quote at the stamp; fills at t+1;
   - double-counting of trades (IBKR rows are fill pairs; positions are grouped by open time + contract);
   - statistics that over-claim: multiple tests, post-hoc splits, placebo design.
3. Say whether each conclusion stands, is too strong, or is wrong. One line each, plus the evidence.

Specific doubts to check:

- **Step 7.** Does the "shuffle the holding times" placebo really isolate exit skill? Consider the optional-stopping argument: on a martingale, any exit rule averages zero. Is +0.055% on 288 moomoo trades significant once you allow for the ~15 comparisons made in that script?
- **Step 8.** The threshold search did not match his median holding time (bot median 3 min vs his 12). Is the FAIL still valid, or would a correct calibration change it? Re-run with a fixed calibration only as a diagnostic, and label it so.
- **Step 2.** The 1-minute entry delay (ask at t+1) and SPY used as the stand-in for SPX options before 2024. Do they bias the 5-min results against him?
- **Step 6.** The core model was fitted on calls spread over 2018-2025, so build / confirm are not independent of it. How much does that matter?

## Part B: making the knowledge transfer efficient

Design, do not build, a better method. It must be a short written proposal with numbers.

What we learned about the owner:

- He decides in about 30-120 s per moment.
- He writes short notes, and only sometimes.
- A per-timeframe trend grid was too slow; he asked for it to be removed.
- He prefers grading over producing.
- His real trades and his desk calls disagree on holding time: quick exits made money live, but held calls did better on the desk.

Investigate and compare at least these options. For each, give his minutes per useful bit of information, and what it can and cannot reveal:

1. **Active learning.** Show him only the moments where the copy model is most uncertain, or where it disagrees with his past calls, instead of random ones. How many labels would it need to reach 75% leave-one-out agreement? Estimate this from a learning curve on the existing 120.
2. **Contrast pairs.** Two nearly identical charts that differ in one timeframe; he says which is the better buy. This isolates which input matters with very few labels.
3. **Counterfactual edits.** Take one of his past calls, change one feature (e.g. remove the 1h lower wick, flip the daily slope) and ask "would you still buy?"
4. **Grade-only loops** (teach-back), but with the bot's uncertainty shown and only 2 buttons.
5. **Mining his real trades** (562 positions, local only): entries and exits as implicit labels. Account for the obvious bias: he only shows up when he wants to trade.
6. **Think-aloud capture** (voice note per moment, transcribed).
7. **Anything better you find in the literature** on capturing expert tacit knowledge, such as cognitive task analysis and behavioural cloning from small samples. Cite primary sources and mark claims you could not verify.

Also answer these:

- Is the bottleneck really his labels, or the inputs? The copy model sees 64 summary numbers. Would a different input (the whole chart image, the shape of the last 30 candles on each timeframe) let a model learn more from the same labels? How would you test that cheaply on the existing 120 + 30 + 30?
- What sample size is honestly needed before any "copy" can be judged on real option prices? Use the measured spread of option returns: sd ≈ 57% of premium a trade on his later calls.

## Rules of work

- Pre-register any new computation before running it, with the clock time. Read the clock with Python: `py -3.14 -I -c "import datetime,zoneinfo;print(datetime.datetime.now(zoneinfo.ZoneInfo('Australia/Brisbane')))"`. Times are AEST.
- Python: `py -3.14 -I -X utf8`. Use numpy / pandas / pyarrow / matplotlib only; install nothing.
- His trade records (`owner_ibkr_positions_v1.csv`, `owner_real_trades_decompose_v1.csv`, `spx_trades_all.csv`, `moomoo_records\`) stay on this laptop. Never copy or upload them anywhere.
- Do not open these files:
  - `trading_strategy_v1.txt`
  - `STRATEGY_V3_SPX_2026-11-27.md`
  - `paper_bots\spx_v3_bots.py`
  - `agent_blind_trade_MAPPING_do_not_share.json` (the blind test's answer key). You may open it only after `agent_blind_trade\agent_calls.json` exists, and only to re-score.
- Use the clean SPY files only:
  - `D:\0dte\market_data\hf_spy_stock_1m_clean.parquet`
  - moomoo 1m through `spy_clean_wicks_v1.clean`
- If a result looks too good, assume a bug and check 5 cases by hand.

## What to hand back

1. `ag_kt_review_v1.md`: the Part A table (step / reproduced? / issues found / does the conclusion stand?). At most 2 pages.
2. `ag_kt_proposal_v1.md`: the Part B proposal. Give a ranked list of methods with his minutes, the expected information, a concrete next step, and its pre-registered pass rule. At most 2 pages.
3. Any scripts, prefixed `ag_kt_`.

## What I (Claude) would have done

1. **Part A first, and fast.** Recompute steps 2, 7 and 8 by hand: their conclusions drive everything after.
   - Step 7's exit "skill" is the shakiest claim. I suspect it is a multiple-testing artefact plus the moomoo period being a good market for quick longs.
   - Step 8's calibration bug should be fixed and re-checked before anyone relies on the FAIL.
2. **Then the learning curve.** Refit the copy model on 30 / 60 / 90 / 120 of his calls and plot leave-one-out agreement. If the curve is flat, more labels of the same kind will not help. The inputs are then the bottleneck, and contrast pairs or counterfactual edits are the way forward. If it is still rising, active learning is the cheapest win.
3. **My bet for Part B:** counterfactual edits on his own past calls, with 2 buttons, about 15 s each. They target exactly what the 64-number copy misses (which candle detail made him act). Combine them with active learning to pick which calls to edit.
4. **Skip** big new desks, per-timeframe labelling grids, and anything that needs more than about 30 minutes of his time per round.
5. **Stop and ask the owner** before:
   - anything that would show him a moment from the blind test;
   - any paid data;
   - any proposal that needs his real money.
