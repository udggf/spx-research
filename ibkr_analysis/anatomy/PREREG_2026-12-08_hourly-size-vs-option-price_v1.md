# Size of the next hour against the option's price (written 8 Dec 2026 ~01:16 AEST = 7 Dec 15:16 UTC, before any number)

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
