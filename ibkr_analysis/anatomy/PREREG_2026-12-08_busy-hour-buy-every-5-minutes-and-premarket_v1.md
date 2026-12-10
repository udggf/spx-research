# PREREG: the busy-hour buy read every 5 minutes, and before 10:30 with pre-market bars (v1)

Written 8 Dec 2026 21:35 AEST (11:35 UTC), before any number. Owner, 8 Dec: "why did we cherry pick thsoe times" / "test other times every 5 min and
also why not use pre market candle we got quote no".

## Questions
A. Part 4 reads the card at 10:35 .. 14:35. Is that grid special, or does the same rule pay when read at any 5-minute time? Do other times add trades?
B. Before 10:30 there is no full hour of regular-session bars for the busy measure. Filling the 60-minute window with pre-market 1-minute bars,
   does the rule pay at 09:45 .. 10:25?

## Data
SPY shares, moomoo 1-minute bars. Periods 2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025; no 2021, nothing from 20 Nov 2025 on (guard in the script).
Decision rows exist every 5 minutes from 09:45. Checked before writing (no returns read): pre-market bars 08:31-09:30 are complete in the main
files (60 a day) and ABSENT in the 2017-18 files, so B is read on 2019-20 and 2022-25 only.
Trade as part 4: in at the close of the minute after the decision, out 60 minutes later, cents per $680, 9c cost.

## Rule, fixed (nothing refitted on the new times)
- Votes and vote cuts: as filed (`svs8_train2_v1.py`). Points: leave-one-period-out, fitted on the 10:35 .. 14:35 rows only (as the half-hour test).
- Signal: busy and net >= 1 point (part 4's bar). Beside: card v3 yes / no (an up vote of breakout / short stretch / NEW0 / solid candle, no down
  vote of RSI / bigger chart / Bollinger), which uses no points.
- Busy, A: last-60-minute movement above the slot's cut. 10:35 .. 14:35 keep the frozen cuts; every other slot gets its cut by the frozen recipe
  (2/3 quantile at that slot on 2 Jan 2019 - 22 Dec 2020 and 10 Jan 2022 - 29 Dec 2023; no returns used).
- Busy, B: the same measure over the last 60 one-minute bars INCLUDING pre-market bars (the 09:30 -> 09:31 step counts), at least 50 of the 60
  bars present, cut by the same recipe per slot.
- A times: 10:30 .. 14:55 every 5 minutes (54 times; earlier has no full regular-session hour, later cannot hold 60 minutes). B times: 09:45 .. 10:25 (9 times).

## Readings
A1, the grid. The 54 times split into 12 phases (:00, :05, .. :55), each a non-overlapping hourly grid; :35 is the filed one. On the other 11,
pooled after cost: ROBUST = at least 9 positive AND their median >= half of the :35 figure. GRID-SPECIFIC = 5 or fewer positive, or median <= 0.
MIXED otherwise. The phases overlap heavily (the same moves read minutes apart): this is a description, not 11 independent tests.
A2, more trades, hourly first: a signal at another time is taken only if no :35 signal is within 60 minutes either side and no earlier taken
signal within 60 minutes. ADDS: after cost > 0 in each period, >= 60 trades, day-unit score >= 2.0. LEANS: > 0 in each period, score >= 1.0.
TOO FEW: under 40. NO otherwise.
B, first signal of the day in 09:45 .. 10:25: ADDS / LEANS / TOO FEW / NO by the same bars on the two periods.
An ADDS or LEANS is a screen on used data: it goes to a forward record beside part 4, not into the frozen rule.

## Also reported
Each of the 54 times; "earliest first" (one position, any time, the :35 grid not protected) beside the filed rule; near / stand-alone split; new
days a year; by year; baselines (every busy slot without the card); B by slot and split by whether 10:35 also signals; the recipe cut against the
frozen cut at the :35 slots.

## Files
`ft5_train2_v1.py` (one run; refuses if `ft5_result_v1.json` exists; result read-only).

---

## RESULT (run once, 8 Dec 2026 21:37 AEST / 11:37 UTC; `ft5_result_v1.json`, read-only on train2)

**A1, the grid: ROBUST at 1 point (card v3: MIXED by a hair).** All 11 other hourly grids are positive after cost. 1 point: :35 = +58.2c (380 trades,
score 3.40); the others run +21.7c (:00) to +60.1c (:20), median +39.3c. Card v3: :35 = +76.1c; others +16.5c to +82.3c (:05), median +36.7c
(half of 76.1 is 38.1, missed by 1.4c). The sign does not depend on the grid. The SIZE does: :35 is second best of 12 on both forms, so its figure
flatters; a typical grid pays about +37 to +39c. That matches the no-hindsight size found earlier tonight (+41 to +49c).

**A2, more trades from other times: NO.** Hourly first, 450 extra trades (57 a year) at -35.5c (2017-18 -58.9c, 2019-20 -76.7c, 2022-25 -6.7c);
card v3 430 at -3.0c. Extra trades on new days: 292 at -7.6c.
"Earliest first" beside: 876 trades at +24.1c, US$2,681 a year per share-unit against US$2,814 for the filed 380 trades: twice the trades, the same money.

**B, before 10:30 with pre-market bars: LEANS (both forms), carried by 2019-20.** First signal of the day 09:45-10:25, 1 point: 206 trades (35 a
year), +37.6c, score 1.17; 2019-20 +74.5c (97), 2022-25 +4.8c (109). Card v3: 178, +53.1c, score 1.58; +143.4c / +11.6c. By year (1 point):
2019 +135c, 2020 +56c, 2022 +1c (70 trades), 2023 -110c (9), 2024 +172c (9), 2025 -5c (21). Pre-market coverage complete (13,221 of 13,221 rows).

**Why (mechanism).**
- A signal read at another time that sits within an hour of a :35 signal pays the same as the :35 trade (+68.3c on 2,614 readings): it is the same
  move. A signal that shows at another time with NO :35 signal within an hour loses (-30.5c on 1,003). The card pays when its reading LASTS long
  enough to be seen on any grid; a reading that flickers on and off between grid times does not pay. Same finding as the half-hour test, now on 54 times.
- B splits the same way: early signals on days when 10:35 also signals +211.3c (61); on days when it does not, -35.5c (145). The early window
  pays only as the first leg of a move part 4 already trades, and at 09:45 one cannot know which kind it is. In 2022-25 the split nets to about zero.
- Baselines: every busy slot without the card -9.9c (26,574); every busy early slot +6.4c (3,580).
- Recipe cut = frozen cut at all five :35 slots (exact), so the busy measure is the same object at every time.

**Status.** The :35 times were not chosen on results, and the rule's sign holds on every grid; quote part 4 at about +39c a trade, not +58c.
Other times add no paying trades. The early window is a LEAN on used data that fades in 2022-25: by the filed rule it is due a forward record
beside part 4, not a rule change. New lead: a persistence condition (a reading already on at the previous 5-minute reads) as a filter on part 4.
