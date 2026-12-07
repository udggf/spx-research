# Size of the next hour against the option's price (written 8 Dec 2026 ~01:14 AEST = 7 Dec 15:14 UTC, before any number)

Improvement queue item 3a. Found tonight: the SIZE of SPY's next hour is predictable from the last hour's movement (rank correlation 0.51 / 0.39;
mean size 72c -> 280c per $680 from the quiet third to the busy third), direction is not. Question (owner's mispricing interest, 6 Dec): do
same-day options already charge for that, or are they cheap after a busy hour? Frozen record NOT touched. No trade is proposed here: we buy single
options only; this measures price against outcome so the card's own call can be judged by hour type later.

## Rows and years
Every decision 10:35 .. 14:35 on days with SPY same-day-expiry quotes on file (`~/mm/in/opra_0dte`), **2 Jan 2019 - 22 Dec 2020 and 10 Jan 2022 -
29 Dec 2023 only**, half days out. 2017-18 quote days and everything from 2024 stay unread; 2021 closed.

## Measure
Last 60 minutes' realised movement (root of summed squared 1-minute moves), thirds with cuts per slot from all screened days (as
`hri_train2_v1.py`).

## Pricing (the reviewed fill rule)
Strike nearest the level (within $1) that has both a call and a put. Each bought at the first valid ask in t+1 .. t+3, sold at the bid of the
first quote in t+61 .. t+64 (no bid = 0), $1.30 a contract each way. **Pair return** = both sold minus both bought, over both bought, in %.

## Verdict (one try)
In the BUSY third: pair return positive in both periods with score 3.3 or more (day as the unit) = **OPTIONS CHEAP AFTER A BUSY HOUR**. 2.5 =
LEAN. Otherwise **OPTIONS PRICE IT**.

## Beside the verdict
Pair, call alone and put alone by thirds, by period, by slot and by year; the price paid for the pair as % of the level against the size of the
move that followed, by thirds (what was charged against what happened).

## One run
`hsz_train2_v1.py`, `hsz_result_v1.json` (read-only, refuses a second run).

## Expected
CHEAP 7%, LEAN 12%. Our earlier work found buying both sides loses on average (the premium belongs to sellers), and the quote spread on two
options is about 1.5-2% of the price paid. The open point is whether the busy third is the exception.

---
# RESULT (8 Dec 2026 ~01:17 AEST = 7 Dec 15:17 UTC; one run, `hsz_result_v1.json`, rows in `hsz_rows_v1.csv` on train2)

**OPTIONS PRICE IT.** Busy third: pair return -8.86% (2019-20, 411 rows) and -4.42% (2022-23, 738 rows), score -9.1. 306 + 412 option days, 3,588
rows, last day 29 Dec 2023.

Pair return after costs by the last hour's movement, 2019-20 / 2022-23:
- QUIET: -13.98% / -7.86% (wins 14% / 21% of the time)
- MID: -11.21% / -9.25% (18% / 21%)
- BUSY: -8.86% / -4.42% (22% / 27%)
Call alone and put alone lose in every bucket too (busy: call -9.7 / -5.6%, put -8.5 / -3.5%).

## Why
The price moves in step with the movement. Paid for the pair, % of the index level: quiet 0.30 / 0.34, mid 0.46 / 0.45, busy 1.02 / 0.68. Size of
the move that followed: quiet 0.10 / 0.14, mid 0.19 / 0.18, busy 0.39 / 0.34. So the next hour's move is about 0.35-0.5 of what the pair costs in
every bucket: the market sees the busy hour as well as we do and charges for it. The pair also pays for the rest of the day; one hour's move
cannot earn that back, and an hour of time decay plus two quote spreads comes off. The busy third is the least bad (move over price 0.38 / 0.50
against 0.34 / 0.41 when quiet), not cheap. By year the busy third lost in all four years (-10.1, -8.5, -4.6, -3.9%); by slot in all five.

## What it means for the card
A direction-free option buy has about -5% to -14% an hour to overcome. The frozen card's in-the-money call made about +1.3 to +2.2% in four
periods, so its direction is worth roughly 7-15 points an hour against buying blind. Hours where blind buying loses least (busy hours) are where a
directional call starts from the smallest handicap.

## Queued
One description: the frozen card's own trades (shares and in-the-money call) split by quiet / mid / busy hour.
