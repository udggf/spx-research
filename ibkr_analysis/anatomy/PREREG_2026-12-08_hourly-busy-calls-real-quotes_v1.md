# PREREG: busy-hour buys (U2, U1) as single SPY calls at real quotes (written 8 Dec 2026 ~07:50 AEST, before any number)

Owner, 8 Dec 2026: "Go". Follows the two busy-hour results (U2 PASS and U1 LEAN on the kept-back years, shares).

## Rule, fixed now
- Signals: busy hour (rv60 above the frozen cutoff, `hbz_cuts_v1.json`) and the card's net score >= 2 (U2) or >= 1 (U1). Buy side only.
- Option: single SPY call expiring the same day, priced exactly as the card's reviewed call test (`svs9_train2_v1.day`): level by put-call
  parity at the decision minute; strike = nearest to the level, minus $2 (in the money); buy at the first valid ask in t+1..t+3; sell at the
  first bid in t+61..t+64 (missing or zero bid = $0 is reported beside); commission `C.COMM` each way as in that test. The at-the-money
  call is reported beside, no bar.
- Days: quote days on file, three periods: 2017-18, 2019-20, 10 Jan 2022 - 29 Dec 2023, half days dropped (`S5.HALF`). 2021 closed.
  2024-25 has no quotes on file and is not priced.

## Bars (per form, on the in-the-money call, % of price paid)
- PASS: mean > 0 in each of the three periods with at least 15 priced trades in each; pooled day-unit score >= 2.0.
- LEAN: mean > 0 in each period; pooled score >= 1.0.
- FAIL: anything else.
Beside it: each year, each slot, percent winners, median, price paid, spread, exits missing counted at zero, dollars a contract.

## Said now
- The 3-point busy trades' calls are already seen (+16.8% / 12, +4.4% / 36, +2.1% / 9); U2 and U1 contain them.
- 2017 and 2018 have quotes on only part of the days (103 and 148).
- A median well below the mean will mean a few large winners carry it; that is reported, not penalised.

## What follows
- PASS: a frozen forward paper record for that form in its own files (the card's frozen recorder is not edited), and the size question.
- LEAN / FAIL: where it won and lost (by slot, year, move size), then the next design from that.
