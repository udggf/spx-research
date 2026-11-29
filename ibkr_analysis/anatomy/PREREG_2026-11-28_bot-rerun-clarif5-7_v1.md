# PREREG 2026-11-28: re-run the copy bot with clarifications 5-7 (reversal exit, plans, notes outrank the button) (v1)

Filed 2026-11-28 ~21:20 AEST, before any result. Owner: "run the bot again see if it improves anything". Laptop + train2 (dates / minutes only).

## Data
- Replay Desk full-screen m069-m119 (51) and SPX desk s000-s044 (45 answered so far, all full-screen). Labels: `dir`, `horizon`, `note`.
- Candles: the unified clean source of `candle_shape_copy_v1.py`. Options: Replay Desk `extract_quotes_v2.parquet`; SPX desk a new train2 cut
  `extract_quotes_spxdesk_v1.parquet` (same-day SPXW from friend_spx / friend2_spx, strikes within 1.5%, minutes t-1 .. 16:00; dates and
  minutes only are sent). Pricing as `price_owner_calls_v1.py`: ATM at t+1, ask in, bid out (latest quote <= exit minute).

## Note rule (clarification 7), fixed now; case-insensitive substring match on the note
CONDITIONAL if the note contains any of: "wait", "confirm", "also hold", "can hold", "could hold", "or hold", "maybe hold",
"hold is reasonable", "hold as well", "no clear sign", "unclear", "hard to say", "not sure", "??".
A Buy / Sell with a CONDITIONAL note = "enter only on 1m confirmation". Holds stay holds.

## The bot's exit (clarifications 2 + 5), fixed now
Watch finished 1m candles from the decision minute t. For a buy (mirror for a sell / put):
(a) a 1m close crosses below its 20-candle middle line (previous close was above) and the next 1m close is still below ("loses the middle
line and can't recover"); or (b) the 1h candle so far (hours from 9:30) is down and its high is the highest of the last 20 hourly highs.
Exit at the first quote minute after the confirming candle finishes. Cap 60 min (main); 120 min and 15:55 reported beside it.

## 1m confirmation entry (clarification 7), fixed now
For a CONDITIONAL buy: enter at the first finished 1m candle within 15 min of t that closes above the previous candle's high AND above its
20-candle middle line (mirror for a sell); no confirmation in 15 min = no trade. Then the reversal exit, cap 60 from entry.

## Tests (each: mean option return a trade, trim 2, n; full-screen Replay Desk and SPX desk separately and pooled)
1. **Exit:** his Buy / Sell calls with the reversal exit vs his own chosen holds vs fixed 60. **Lead:** pooled reversal-exit mean beats both
   by >= 3 points AND its trim beats both trims.
2. **Entry:** CONDITIONAL calls entered on 1m confirmation (+ reversal exit) vs entered at once (+ reversal exit). **Lead:** better by >= 3
   points pooled (counting skipped trades as 0). Report how many get skipped.
3. **Copy bot:** the v1 logistic + clarified-rule inputs (as `copy_model_v2_rules.py`), 3-class leave-one-out on the 96 pooled moments,
   labels (i) as clicked and (ii) note-adjusted (CONDITIONAL Buy / Sell -> Hold). Kappa reported for both. **Lead:** kappa (ii) >= kappa (i) + 0.10.
4. **Bot money:** the bot's leave-one-out Buy / Sell calls on (ii), priced with the reversal exit vs fixed 60.

## Limits stated now
About 60-70 priced trades in all; 140-200 are needed to judge a 10-point edge. Any lead goes to forward paper / more desk moments, nothing else.

## RESULT (2026-11-28 ~21:40 AEST; `bot_rerun_clarif5_7_v1.py` -> `.out`, `.csv`)
- Test 1 (64 priced calls): his own holds +10.0% (trim +6.2) | fixed 60 +4.2 | reversal exit +2.5 (trim +2.1; median 18 min held; 11 of 64
  out within 5 min). **No lead.** Without the 6 calls he edited after seeing the outcome (62 calls): own +7.9 | fixed 60 +4.5 | reversal +2.3.
  SPX desk alone without edits (26): own +1.8 | fixed 60 -2.8 | reversal +0.1.
- Test 2: only 5 conditional calls by the note rule; entering on 1m confirmation -8.1 vs at once +12.3. **No lead** (5 trades: nothing to read).
- Test 3: copy bot kappa as clicked +0.238 (exact 53.1%) | note-adjusted +0.187 (46.9%). **No lead.**
- Test 4: the bot's own 79 priced calls lose either way: fixed 60 -2.7 | reversal exit -0.8.
Antigravity Task 3 (`PROMPT_ANTIGRAVITY_2026-11-28_bot-rerun-plans_v1.md`) runs the same test independently plus a plan-bot design.

## CORRECTION - NaN-bid fix (28 Nov ~22:15 AEST, bug found by Antigravity: a missing bid now counts as $0; old outputs kept as *.pre_nanfix.out):
Pooled 64: his own holds +10.0 -> +8.3% (trim +5.0), fixed 60 +4.2 -> +2.6% (trim -1.1); reversal exit unchanged +2.5%. SPX desk: own +7.2 -> +3.3, fixed 60 -3.0 -> -6.5.
Test 4 bot fixed 60 -2.7 -> -5.2%. All four verdicts unchanged (no lead).
