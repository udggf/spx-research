# PREREG: busy-hour buys (U2, U1) as single SPY calls at real quotes (written 8 Dec 2026 ~07:47 AEST, before any number)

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

## RESULT (8 Dec 2026 ~07:48 AEST, one run, `hbc_result_v1.json`, trades in train2 `hbc_trades_v1.csv`): U2 PASS, U1 LEAN
In-the-money SPY call held one hour, real ask in / real bid out, commission included, % of price paid:
- U2 (busy hour, net >= 2): 111 calls on 62 days, +7.14% a trade, 66% winners, median +11.4%, score 2.25. About $251 a contract, +$18.5 a
  contract a trade, spread 2.2%. Periods: 2017-18 +4.67% (18), 2019-20 +15.71% (27), 2022-23 +4.30% (66).
  Years: 2018 +4.7, 2019 +14.7, 2020 +16.1, 2022 +2.5, 2023 +11.5%. Slots: 10:35 +3.8, 11:35 +8.9, 12:35 +12.1, 13:35 +10.6, 14:35 -1.3%.
  SPY up in the hour: +25.0% (79 trades); SPY down: -36.9% (32). Worst -94%, best +79%. No exit quote was missing.
  At-the-money call beside it: +10.48%.
- U1 (busy hour, net >= 1): 290 calls on 182 days, +2.65%, 56% winners, median +4.4%, score 1.17. Periods +6.59% (41), +1.42% (79), +2.27% (170).
  2019 loses (-0.8%, 16); 2022 about flat (+1.0%, 136); 14:35 loses (-3.5%, 68).
- Where it wins and loses: the win rate (66%) and the size of the hour's move after a busy hour carry it; the loss is the 14:35 slot in both
  forms (the option has under 90 minutes left and decays fastest) and 2022, the year with most trades and the smallest edge.
- Size, said plainly: about 28 U2 trades a year on quote days (18 / 22 / 40 by period). At one contract that is about $520 a year. It is a
  real per-trade edge at real quotes, not yet a $50k business.
- Next (as written): a forward paper record for U2 in its own files; U1 recorded beside it. Design questions the record cannot answer yet,
  each needing its own prereg: dropping 14:35, and the at-the-money strike (+10.5% beside, seen).
