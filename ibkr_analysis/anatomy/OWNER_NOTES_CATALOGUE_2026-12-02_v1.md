# Every read in the owner's notes: what it says, how the models see it now, what has been tested

**Written:** Claude, 2 Dec 2026, about 18:30 AEST. **Owner:** "Yes please test everything I have in the notes. Maybe the raw notes provided to the networks or tree as hard code is too rough and it needs more fleshing; we may have to figure out how to best present this to the models."
**Sources:** `OWNER_PROCESS_2026-11-27_from-replay-notes_v1.md` (120 Replay Desk decisions, 37 notes, teach-back, his 11 clarifications of 28 Nov), his words logged in cycle 31 (2 Dec), step zero (1 Dec), TF1 (2 Dec). No raw note file was re-read for this list; it is built from the write-ups of them, so a read that never reached those write-ups is missing here. Section 5 says how that gap is closed.
**Status words:** TESTED ALONE = checked on its own against market data. TESTED FUSED = only as one gate inside a rule set. INPUT ONLY = the models get a number for it but it was never checked. NOT CODED = nothing represents it.

## 1. The reads

| # | His read (short) | How the models see it today | Tested? Result | Status |
|---|---|---|---|---|
| R1 | Higher timeframes (D, 4h, 1h) set the side: where price sits in the Bollinger band | Band position on 15m, 30m, 1h, 4h, D (5 numbers); count of frames stretched up / down | Step zero: the SIDE his rules pick costs about 4 cents against the same sides at random minutes. Cycle 31: daily / 4h thesis events did not carry over | TESTED FUSED; negative |
| R2 | The 4h / D side comes from the forming candle's SHAPE: small body with a long lower tail, or opened lower and pushing up = buyers | Forming daily and 4h candle: push from the open, lower-tail share, upper-tail share (6 numbers) | Never on market data. On his own 96 desk moments: long lower tail went with 9 buys / 2 sells | INPUT ONLY |
| R3 | 1h candle changing colour from a high / low = the turn | One number: hourly flip (+1 / -1 / 0) | Never alone | INPUT ONLY |
| R4 | NEW0 oversold / overbought, on 1h and above, only with momentum and trend | NEW0 level on 1h and 4h (2 numbers) | His Bollinger + RSI + NEW0 reversal rule was tested as a trading rule on options (234 versions, inventory row 52) and did not pay; NEW0 "with momentum and trend" as a read was never checked | INPUT ONLY for his version |
| R5 | Reversal: higher frames stretched and 1m / 5m turn | Band positions + 1m / 5m slopes; nothing ties them together | Step zero playbook R: reversal calls 0.0 then +16.9 cents, reversal puts +2.7 then -5.6 (no cell holds). MB1: +0.07% then -0.02% | TESTED FUSED; not held |
| R6 | Pullback in a trend: daily up, short dip, middle line holds, buy | Daily EMA stack, hourly slope, 1m / 5m midline hold | Step zero playbook T: pullback calls -2.6 / -2.1 cents. TF1: short frames against the hour, move with the hour +3.9 to +8.6 cents (not firm) | TESTED; weak |
| R7 | Wait for the 1m / 5m to confirm before entering | Slopes and midline holds on 1m and 5m | TF1: NOT SHOWN; the wait costs a median 83 cents of the move. Step zero: wait-and-confirm beats random minutes on the same side by about 5 cents. Layers 5 / 7 / 8: confirmation finds turns 71-76% against 55% but enters 1.7 ATR late | TESTED ALONE; mixed: it picks better moments than random, but not better than entering at once |
| R8 | Short frames turn first against the longer ones = reversal setup | Same numbers; no "short against long" flag | TF1: hour flat: weak early hint (12% against 7%; +3 to +6 cents, not firm). Hour trending against it: fails (-6 to -14 cents) | TESTED ALONE; weak / negative |
| R9 | A confirming candle must be SOLID; a star does not confirm | 1m candle body, upper and lower wick shares; a 1m "reversal score" | Fused in step zero (solid up candle gate). Never alone | TESTED FUSED |
| R10 | 1m loses the middle line and cannot recover it = sell / get out | 1m midline hold (+1 / -1 / 0), failed pushes in the last 15 bars (count up to 4) | Cycle 31 `mid_fail2`: +0.9 and -0.8 cents. Antigravity A10: as an EXIT it turned every block from negative to positive | TESTED as entry (nothing); as exit (helped, t about 1) |
| R11 | Holds the middle line after a dip = stay / buy | Same | Cycle 31 `mid_hold`: -5.0 and -2.2 cents | TESTED ALONE; negative |
| R12 | Never enter into a stretch (1m / 5m at the band); if already in, hold through it | 1m and 5m band position | Fused in step zero ("not chasing"). Cycle 31 `stretch_no_turn` | TESTED FUSED |
| R13 | If ALL timeframes are stretched, do not enter | Count of stretched higher frames | Fused in step zero | TESTED FUSED |
| R14 | Take profit when the short frames stretch in your favour; come back if the trend is intact | Band positions; one of the three exit styles ("quick target") | Cycle 31: take-profit exit +0.34 / -0.33 cents against a plain hold; come-back entry -11.7 and -0.6 | TESTED ALONE; nothing |
| R15 | Oversold and still breaking down: wait until the lower lows stop | Nothing explicit ("lower lows stopped" is not a column) | Fused in step zero | NOT CODED for the models |
| R16 | The level that counts is a significant earlier swing low / high (yesterday's long-wick low), not the latest small pivot | Distance to nearest support / resistance from 15m pivots, yesterday's high / low, the day's earlier extremes | Layer 2: 23 kinds of level did not differ from random prices. His specific "long-wick swing low" was not one of them | INPUT ONLY (roughly) |
| R17 | Continue if it breaks the earlier intraday high; if it fails there, get out within 5-30 minutes | Distance to resistance only; no "broke it and held" | Never | NOT CODED |
| R18 | 2-3 one-minute candles rejected at the same level = reversal confirmed | Failed-push count over 15 bars (close to this, not the same) | Never as he states it | NOT CODED exactly |
| R19 | A range is not a trend: a dip inside a range is not a sell | Band width against its own median (one number); slopes | Never | INPUT ONLY |
| R20 | Caution after a gap up; big gap = hold | Gap size (one number) | Gap fade failed (inventory row 22); his "caution" version never | INPUT ONLY |
| R21 | Holding time is dynamic: 5-30 minutes, extend only if the move breaks on | Three exit styles (quick target, midline hold, runner) | A10: his exits beat a simple stop by about 10 cents a trade in the newest block (t under 1) | TESTED; helped, not firm |
| R22 | Stay in past 30 minutes when 1m / 5m are stretched your way and the daily is low in its band | Band positions | Never | NOT CODED as a rule |
| R23 | A call is a plan with branches: what confirms it, what reverses it, what to do in each case | A "wait" output; nothing about branches | Never. Not testable from price alone | NOT CODED |
| R24 | Stay out when the trend is flat / unclear | Slopes; band width | CS1 today: slow markets need about 58% right to break even against 53% in fast ones. His desk record: "no difference that survives size" | TESTED (cost side); supported |
| R25 | Candle patterns: engulfing on 1m and 1h, double top on 1m, hammer | Candle reversal score on 1m, 15m, 1h | Layer 4 (Nison patterns in context): identification passes for some, none tradeable. Cycle 31 `hammer_band1`, `hammer15`, `engulf15`: no carry-over | TESTED ALONE; identification yes, money no |
| R26 | His best money: quick re-entry after a failed call; a third call loses | Nothing | From his own trades only (not market data) | NOT CODED |

## 2. What the list says
- **7 reads were tested alone** (R7, R8, R10 as entry, R11, R14, R24, R25). **6 only as gates inside one fused rule set** (R1, R5, R9, R12, R13, and R6 partly), which cannot say which gate helped. **6 are inputs nobody checked** (R2, R3, R4, R16, R19, R20). **6 are not represented at all, or only loosely** (R15, R17, R18, R22, R23, R26).
- **Two things in his method have positive evidence:** choosing the MOMENT (wait-and-confirm beats random minutes on the same side by about 5 cents) and his EXITS (they beat a simple stop). **One has negative evidence:** choosing the SIDE from the higher-frame band position (about -4 cents). That is why R2 (candle shape, his own correction to "4h / D sets the side") is the most important untested read.

## 3. Why the present encoding is too rough
1. **His reads are sequences with memory; the models get snapshots.** "Lost the middle line and could not recover it", "lower lows stopped", "broke the 10:15 high and held", "rejected two or three times at the same level" each describe what happened over the last several bars. The tree books see one number at one instant. The network sees 24 bars but no levels and no event counts.
2. **His reads are conditional; the inputs are flat.** "Higher frames stretched AND the short frames turn AND the candle is solid" reaches the model as separate numbers it has to combine itself, with about 130,000 rows to learn it from.
3. **His levels are specific; the inputs are generic.** He uses a significant earlier swing with a long wick; the model gets "distance to the nearest pivot".
4. **His action set includes waiting for a confirmation and a plan with branches; the training target is "enter now, which of 6".**
5. **Several reads have one coarse number** where he looks at a shape (the hourly candle is one flip flag; a range is one width ratio).

## 4. Proposed order of work
**Step 1. Test every read alone, as identification (is the read right?).** Free, train2 CPU, market data to 30 Apr 2026 split into 2019-2021 and 2022-Apr 2026, every figure against a matched base with a day-clustered error over all rows (the statistic corrected in TF1). No model, no book touched. Batches:
- **Batch A, the six unchecked inputs:** R2 forming 4h / D candle shape and the side of the rest of the session; R3 hourly colour change; R4 NEW0 with trend; R16 long-wick swing levels; R19 range against trend; R20 gaps.
- **Batch B, the fused gates one at a time:** R9 solid against star; R12 entering into a stretch; R13 all frames stretched; R15 lower lows stopped; R5 stretched frames with a short-frame turn.
- **Batch C, the sequence reads, coded as he states them:** R10 lost the midline and failed to recover (as an exit and as an entry); R17 broke the earlier high and held / failed; R18 two or three rejections at one level; R22 the stay-longer rule.
- R23 (the plan) and R26 (re-entry) cannot be tested from price alone; R26 can be described from his own trades.

**Step 2. Re-present the reads that pass Step 1.** For each read shown to be right, build it the way he states it: as an event with memory ("minutes since", "times rejected", "broke and held"), as an explicit combination ("short against long, confirmed by a solid candle"), and with his levels. Reads that fail Step 1 are not dressed up.

**Step 3. Judge the re-presented inputs.** This is where the freeze matters, and it is the owner's decision:
- **Under the freeze as it stands:** a book with the new inputs can only be judged on new days, like the four running now. Clean, slow.
- **If the owner allows one more read of 2022 to April 2026 for a NEW line:** the new inputs are built and fitted on 2019-2021 only, and read once on 2022 to April 2026. That window has been read seven times by models with the old inputs, so a pass there would be weaker evidence than it looks; the plan would have to say so and set a higher bar.

## 5. To close the gap in this list
- The 83 Replay Desk decisions without a note, the 45 SPX desk answers, the 66 Playback Desk trades with their "why in / why out" fields and the chat messages (135 KB) were summarised on 27-28 Nov and 1 Dec, not re-read today. Before Batch A runs, the "why in / why out" fields and the notes are read once more against this table, and any read not in it is added as R27 onward. The raw files stay on the laptop.

## 6. Added after re-reading the raw notes (2 Dec 2026, about 21:35 AEST)
All 175 typed notes in the desk files were read against the table (120 Replay Desk, 45 SPX desk, 30 teach-back, 40 bot-check and 66 Playback answers; the raw files stayed on the laptop). Most notes are instances of R1 to R26. Six reads were missing or only half captured:

| # | His read, in his words | How the models see it today | Tested? | Status |
|---|---|---|---|---|
| R2b | The forming higher-timeframe candle "opened lower then pushed higher" (s004, s009, s039), or "opened higher, now lower" (s018, s040, b027) | Gap and the day's push from the open, as two separate numbers | Batch A coded R2 by the TAILS only, so this half of his read was not tested | INPUT ONLY; goes into Batch B |
| R27 | A daily moving average holding as support: "daily level MA 60 seem to be holding" (b019), "MA support on daily level, potential reversal on 1m" (b024) | Only the ORDER of the daily EMAs (the stack); nothing says price is sitting on one | Never | NOT CODED; Batch C |
| R28 | Volume on the hourly bars: "volume on hourly 11 and 10 are huge, suggesting many swapped hands, now pumping" (s016); "not much volume" (t015) | 1-minute and 5-minute volume only, and the tree does not use them (0.00%) | Never | NOT CODED; Batch C |
| R29 | A failed retest of a named earlier swing: "950 high was not reached when it tried recovering on 5m" (b034); "see how 1m goes if it breaks the previous high made at 1403" (s024); "may break lower from the previous low set 930" (s017) | Distance to the nearest pivot | Never as he states it | NOT CODED; Batch C (with R17) |
| R30 | A failed breakdown: "1m attempted to drop at 1226 but regained the lower band" (t016); "attempt to claim mid band but getting squashed down" (s012, s020, the mirror) | Failed-push counts, loosely | Never as he states it | NOT CODED; Batch C (with R18) |
| R31 | The last few daily candles as a sequence: "daily trend from the look of three candles looks good, rose from the lower band" (b014); "one up candle on the day chart could be the beginning of a good trend" (t000) | Daily band position and RSI; no candle sequence | Never | NOT CODED; Batch C |

**What the re-read confirms about his method:**
- **He holds far more often than the desk buttons show.** A large share of the notes end in "hold", "wait one more candle", "no clear sign yet", "can also hold". The catalogue's R7 and R23 (waiting, and a plan with branches) are the core of how he trades, not an add-on.
- **Almost every note names two or three timeframes and what each is doing.** The unit of his read is "long frames say X, short frames say Y", which no single input in the models expresses.
- **Named price levels with a time attached** ("the 10:15 high", "the low made at 13:08") recur. He remembers specific swings; the models get one "distance to the nearest pivot".
