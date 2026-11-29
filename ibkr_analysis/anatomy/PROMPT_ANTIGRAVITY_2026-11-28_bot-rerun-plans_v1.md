# Antigravity brief, TASK 3: re-train the copy bot with the owner's clarifications 5-7 (plans, reversal exit, notes outrank the button)

Written 28 Nov 2026 ~21:30 AEST by Claude for the owner. His words: "prompt antigravity, it will also do the same and might be better at
training as well." Claude is running its own version of this test in parallel. Work independently: do not open Claude's results files
(`bot_rerun_clarif5_7_v1.out` / `.csv`) until your own results file is written.

## Rules (same as Task 2)
- **Research only.** No orders, no broker connection, no paid data, no installs. Do not touch train2, cron, the paper bots or the VPS.
- **Files.** New files only, prefixed `ag_bot_`, in `D:\0dte\ibkr_analysis\anatomy`. Plain words; the owner reads on a phone.
- **Do not open:**
  - his real-trade records: `spx_trades_all.csv`, `owner_ibkr_positions_v1.csv`, `owner_real_trades_decompose_v1.csv`, `moomoo_records\`;
  - `trading_strategy_v1.txt`, `STRATEGY_V3_SPX_2026-11-27.md`, `paper_bots\spx_v3_bots.py`;
  - the blind-test key.
  - Note that `candle_shape_copy_v1.py`'s "examples" section reads a real-trade file: reuse only the part above `# ---- examples`.
- **Clock and Python.**
  - Clock: `py -3.14 -I -c "import datetime,zoneinfo;print(datetime.datetime.now(zoneinfo.ZoneInfo('Australia/Brisbane')))"`.
  - Python: `py -3.14 -I -X utf8`, with numpy / pandas / pyarrow / matplotlib only.
- **No look-ahead.** Pre-register before results. If something looks too good, check 5 moments by hand.
- **Never show the owner moments he has not yet answered on the SPX desk** (s045-s079).

## What changed: three new owner clarifications
They are clarifications 5-7 in `OWNER_PROCESS_2026-11-27_from-replay-notes_v1.md`. Read them first.

- **5. Exit = hold until it reverses, not a clock.** The 5 / 15 / 30 / 60 boxes are a forced stand-in. His reversal sign (clarification 2,
  mirrored): for a call, 1m loses its Bollinger middle line and can't recover it, or the 1h candle turns down from a high.
- **6. Every call is a plan with branches:**
  - the side;
  - what confirms it: one 1m confirmation candle, or 2-3 one-minute rejections at a level;
  - what he does if it goes the other way: exit or flip.
  - "It has to be versatile like professional traders, not dead stuck rules."
- **7. His typed note outranks the button.** He holds when the trend is unclear or still running with no reversal sign. A Buy / Sell whose
  note says "waiting for confirmation" or "could also hold" is a conditional entry: enter only if 1m / 5m confirm.

## Labels (full screen only)
- **Replay Desk m069-m119** (51): `replay_desk_answers\data\users\me\`, key `paper_bots\replay_desk_key_v1.json`.
- **SPX desk s000-s044: the MAIN sample.** The owner's words: "give it the 40 trades." He did these today with clarifications 5-7 in mind,
  and wrote a note on nearly every one. Read every note.
  - 45 answered so far, all full screen: `spx_desk_answers\data\users\me\s*.json` (fields under `data`).
  - Key: `paper_bots\spx_desk_key_LOCAL_ONLY.json`.
  - Some calls were edited by him after he saw the outcome: s014, s016, s022, s024, s040, s041. Report results with and without them.
- **Teach-back round 1** (30, `own` + notes): training only, if you use it.

## Market data
- **Candles:** the unified clean 1m source at the top of `candle_shape_copy_v1.py` (functions `bars`, `feats64`, `SPEC`).
- **Option quotes, ATM same-day, minutes t-1 .. 16:00:**
  - `owner_calls_options\extract_quotes_v2.parquet` (Replay Desk);
  - `owner_calls_options\extract_quotes_spxdesk_v1.parquet` (SPX desk; all SPXW).
  - Pricing as `owner_calls_options\price_owner_calls_v1.py`: ATM at t+1, ask in, bid out.

## The task
1. **Replicate Claude's pre-registered test** (`PREREG_2026-11-28_bot-rerun-clarif5-7_v1.md`, Tests 1-4) from the written rules only. Write
   your own code. Report where your numbers differ from Claude's and why, after both are written.
2. **Then train a better bot, your design,** shaped by clarification 6: it outputs a plan, not one label. At least:
   - side or wait, read from the chart;
   - entry now, or entry only on 1m / 5m confirmation (and which confirmation);
   - the exit trigger (which reversal sign, or which rejection count).
   - Learn the plan from his notes plus his buttons. Turn the notes into labels with a written, pre-registered parsing rule (no model
     installs). Compare at least two families, nearest-neighbour included.
   - Judge it on:
     - (a) agreement with his plan, part by part, with kappa and bootstrap 90% intervals;
     - (b) money on real option quotes, with nested leave-one-out for every choice that is fitted, against his own calls, fixed 60, and
       random direction under the same plan (10,000 runs).
3. **Keep it honest at this size.** About 96 moments and 60-70 priced trades, against the 140-200 needed. Any pass is a lead for the
   remaining 35 SPX desk moments, which are your fresh out-of-sample set once he answers them. Pre-register what you will test on them.

## What to hand back
1. `ag_bot_prereg_v1.md`, written before results, with the note-parsing rule and every setting.
2. `ag_bot_results_v1.md`, at most 2 pages:
   - the replication table against Claude's;
   - the plan-bot scores;
   - money;
   - what it learned, in plain words;
   - the exact rule to freeze for s045-s079.
3. Scripts, prefixed `ag_bot_`.

## What I (Claude) would have done
1. **Test the exit first.** Clarification 5 is the biggest change, and it needs no new labels. Use his calls with the reversal exit
   against his own holds and fixed 60.
   - My worry: a 1m middle-line cross is very frequent, so the rule may get out within a few minutes on most trades. That is the same
     short-hold trap that cost money before. Report the minutes held.
   - Try requiring the cross to come after the trade has first moved in its favour, or using the 5m middle line instead. Pre-register both.
2. **For entry,** test "conditional = wait for one 1m candle closing beyond the previous candle's high (low) and its middle line, within
   15 min" against entering at once.
3. **For the plan bot,** start with nearest-neighbour on his full-screen moments: "the 5 most similar moments, and the plan he wrote
   there". With about 96 labels, it is the most honest copy, and it can show him why.
4. **Freeze one plan-bot rule before he answers s045-s079,** so those moments are a clean test.
5. **Stop and ask the owner** before:
   - anything needing his time;
   - paid data;
   - touching his real-trade records.
