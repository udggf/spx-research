# Hourly card: the entry test - a resting bid on a dip against buying at once (written 8 Dec 2026 ~00:07 AEST = 7 Dec 14:07 UTC, before any number)

Owner: "Run the entry test after 12am"; "You are in charge approvals granted". Handover: `HANDOVER_2026-12-07_hourly-card-step4_v1.md`.
The frozen forward record is NOT touched.

## Question
The frozen card buys at the close of the minute after the decision (t+1) and sells at the close of t+61. The owner buys while the 1-minute chart is
still dropping. Does a resting bid under the market in the first minutes (filled on a dip, skipped otherwise) beat buying at once?

## Trades
The frozen card's 3-point trades (addition 7, `svs8_train2_v1.load`, weights of `svs8_result_v1.json`), three periods: build 10 Jan 2022 - 19 Nov
2025, check 2019-20, early 2017-18. Parity first: trade counts equal the filed card (shares) and the filed option run (quote days).

## Three variants (named now; nothing else is tried)
A resting buy order placed at the decision, price = the decision bar's close times (1 - x), alive for bars t+1 .. t+N:
- **A:** x = 0 (at the signal price), N = 3.
- **B:** x = 0.03% (about 20 cents on $680), N = 5.
- **C:** x = 0.06% (about 40 cents), N = 10.
**Fill rule:** filled only when a bar's LOW is strictly below the bid price (a touch is not a fill); filled at the bid price, in the first such bar.
Not filled = no trade (counted as zero). Exit unchanged: close of t+61. Cost unchanged: 9 cents per $680 round trip.

## The call
SPY same-day quote days only (as addition 8: 10 Jan 2022 - 29 Dec 2023, 2019-20, 2017-18; half days out). Strike as the frozen rule (level at t,
2 strikes in the money). When the share bid fills in bar m, the call is bought at the first valid ask in stamps m .. m+2 (the frozen rule's stamps
t+1 .. t+3 moved to the fill bar) and sold at the bid of the first quote in t+61 .. t+64; $1.30 a contract. Frozen comparison = the filed
`svs9_trades_*_v1.csv`.

## Reading (per variant)
- **PASS:** in ALL three periods (1) shares money a year, missed trades as zero, is not below the frozen entry's, and (2) the call's summed return
  a year, missed trades as zero, is not below the frozen call's, and (3) the call's mean per filled trade is above the frozen call's mean.
- Otherwise **FAIL**. Overall: **ENTRY ON A DIP WINS** if any variant passes, else **BUY AT ONCE STAYS**.

## Beside the verdict (description)
For each variant and period: share of trades filled; what the MISSED trades paid under the frozen entry (the winners that ran away) against what the
FILLED ones paid under the frozen entry (selection) and under the dip entry (price improvement); the same for the call; by SPY up-hour / down-hour.

## One run
`hen_train2_v1.py` on train2, result `hen_result_v1.json` (read-only, refuses a second run).

## Expected (before the run)
Any variant PASS 10%. The card's signal is a turn already under way; trades that never dip are likely the best ones, so a resting bid should keep
the losers and miss winners (the outside cost research filed 8 Dec says the same). Mean per filled trade may rise; money a year likely falls.

## What follows
PASS: the passing variant is recorded forward beside the frozen record in its own file, on the owner's word. FAIL: the breakdown says whether a
different entry (e.g. buy at once but skip when the first minute falls hard) is worth one pre-written test; it goes to
`IMPROVEMENT_QUEUE_2026-12-08_hourly_v1.md`. Next in tonight's queue either way: the wide screen of the earlier input sets.

## RESULT (8 Dec 2026 ~00:09 AEST = 7 Dec 14:09 UTC, one run, `hen_result_v1.json`): BUY AT ONCE STAYS (A, B, C all FAIL)

Parity held (301 / 186 / 171 share trades; 143 / 111 / 78 call trades). Periods: 2022-25 / 2019-20 / 2017-18.
- **Frozen (buy at once):** shares +14.1 / +9.6 / +9.1c a trade, 1,096 / 903 / 785 cents a year; call +1.47 / +1.33 / +1.47%, summed 129 / 122 / 117 a year.
- **A (bid at the signal price, 3 min):** fills 96 / 97 / 91%; shares 900 / 536 / 694 a year (all lower); call sum 138 / 111 / 101. FAIL.
- **B (bid 0.03% under, 5 min):** fills 50 / 44 / 36%; filled trades +19.8 / +20.7 / +23.6c each (against +11.1 / +14.7 / +7.2 for the same trades
  bought at once), but money a year 773 / 861 / 725 (all lower); call +4.71 / +0.12 / +1.19%, sum 246 / 5 / 35. FAIL.
- **C (bid 0.06% under, 10 min):** fills 37 / 30 / 22%; filled +13.2 / +34.8 / +33.5c; money a year 376 / 971 / 640; call +0.49 / +4.17 / +1.66%,
  sum 18 / 100 / 29. FAIL.

**Why (mechanism).** The dip bid does what it should on price: a filled trade is bought 9-25 cents better than the same trade bought at once. It
fails on what it leaves out. Half to three quarters of the card's trades never dip that far, and those missed trades were good ones under the
frozen entry (B: +17.1 / +5.5 / +10.2c each, 663 / 290 / 565 cents a year left on the table; C: +32.0 / +7.6 / +12.3c). The bid also fills a little
more often in hours SPY then falls (B 54 / 45 / 40% of down hours against 48 / 43 / 33% of up hours): it selects the weaker trades, as the cost
research warned. As a call the better price does not repeat across periods (B +4.7% in 2022-23, about zero in 2019-20). Variant A shows one small
fact: the minute after the signal is slightly lower on average, so buying at the close of t+1 (the frozen rule) is already a little better than
the signal price.

**What it means.** The frozen entry stays. The owner's habit (buying while the 1-minute chart still drops) gets a better price when it fills; as a
rule that SKIPS the trade when there is no dip, it loses money a year.

**Queued improvement (one, `IMPROVEMENT_QUEUE_2026-12-08_hourly_v1.md`):** keep every trade and take the better price when offered: bid 0.03%
under for 5 minutes, and if not filled buy at the close of t+6. It is a second look at the same days (4th entry form tried).

**Next in tonight's queue:** the wide screen of the earlier input sets (2019-20 and 2022-23 only).
