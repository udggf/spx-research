# HANDOVER: reserved-year reads of the put candidate (9 Dec 2026, about 09:35 AEST)

From the crypto session, which started this on the owner's word and was then told to pass it to the 0DTE session. Nothing below is running.

## The owner's words, 9 Dec 2026 (in the crypto session's chat)
- "Use one of the reserve years 3 month first" (he chose: the put; Nov 2025 - Feb 2026).
- "All the tested candidate shd pass 25/26 year".
- "All approved queue them up you have permission to use full year 2021".
- "why you running again pass to the new session not the crypto one".
Confirm with him before any further reserved read; a note from another session is not his word.

## Done (all committed, cycle log has both lines)
1. **Put candidate on the kept-back slice 20 Nov 2025 - 19 Feb 2026: CONTRADICTS.** 18 puts on 8 days, -23.65% of premium, 28% winners;
   SPY fell in 7 of 18 hours. `PREREG_2026-12-09_put-candidate-kept-back-slice1_v1.md`, `p5s_train2_v1.py`, `p5s_result_v1.json`,
   `p5s_trades_v1.csv`. The slice is SPENT for this rule. Quotes: the owner's SPY chain on train2 (free).
2. **Put only below the 200-day average, open puts of 2024-25: HOLDS by the letter only** (16 at +16.8% against 73 at +11.7%).
   `PREREG_2026-12-09_put-below-200-day-open-2024-25_v1.md`, `pb2_train2_v1.py`, `pb2_result_v1.json`.

## Ready, NOT run: the put on calendar 2021 (plain and below the 200-day average)
- `PREREG_2026-12-09_put-candidate-calendar-2021_v1.md` and `p5t_train2_v1.py` are committed (3c990c0). No number of 2021 exists.
- Rehearsal PASSED on train2 (`~/mm/ag_work/p5t_rehearsal_v1.json`): 2020, 70 of 70 filed rows and returns exact; trend label identical.
- **Still owed before the read: an independent read of `p5t_train2_v1.py`** (the prereg requires it; you are not its author, so you can do it).
  The questions I had put to a reviewer: any bar / close / quote after 31 Dec 2021 reaching a vote, label or price; half-day handling
  (26 Nov 2021; the constant HALF21 is unused); `PP.C.FILES` for the filed loader; the words against the prereg; empty below-200-day group;
  the start marker is written before `run()`.
- If the script changes, re-run `rehearse` (the read checks the checksum). The read, once:
  `cd ~/mm/ag_work && HOLDOUT_READ=1 nice -n 10 ~/mm/venv/bin/python -I -B -W ignore p5t_train2_v1.py read`
  then copy `p5t_result_v1.json` / `p5t_trades_v1.csv` back, append RESULT with mechanism to the prereg, one cycle-log line, commit.

## Queue after that (the owner approved the idea; each read still needs its own rules, rehearsal, independent read)
For every candidate first write down whether 2021 and the kept-back year are still unread for it:
2021 is spent for setup 1 and part 3; the kept-back year is spent for the buy-side cards (part 4) and, for 20 Nov 2025 - 19 Feb 2026, the put.

## Facts worth keeping
- `sft_train2_v1.py` refuses to import with HOLDOUT_READ=1 set: pop it from the environment before the imports (as p5s / p5t do).
- `ag_a12_dataset.npz` holds input rows for 2021 and to 30 Apr 2026, so the frozen card can be run on reserved days without a new prep.
- gcq_spy files are named by signal day; their close / morning parts hold next-day quotes.

## Owner, 9 Dec 2026 (0DTE session)
"I dont think its best to do that now? Improve first": the 2021 read is ON HOLD. Not run; no 2021 number exists. The independent read of p5t was started and stopped unfinished (the rule may change).
