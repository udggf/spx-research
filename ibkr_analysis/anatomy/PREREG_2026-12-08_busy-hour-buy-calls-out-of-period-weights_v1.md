# PREREG: the busy-hour buy as single SPY calls at real quotes, weights fitted without the traded period (written 8 Dec 2026 ~09:47 AEST, before any number)

Owner: "Do it if two point failed find out why and rectify ur".

## Rules
- Net score on each period from weights fitted on the other two periods only (as in `hbo_train2_v1.py`). Busy = frozen cutoffs.
- C1: buy a call when net >= 1 in a busy hour. C2: buy when net >= 2. Beside, said now because two-period weights are smaller by about
  0.82: C2s = net >= 1.64.
- The call: same-day SPY, strike 2 under the at-the-money strike (in the money), bought at the ask in minutes t+1..t+3, sold at the bid in
  t+61..t+64, commission both ways: `svs9_train2_v1.day`, unchanged. At-the-money beside. Quote days on file only (2018, 2019-20, 2022-23);
  nothing is bought.
- Known before the run: in shares C2 made +16.7c / +146.2c / +9.6c after cost by fold, C1 +24.4c / +72.7c / +64.9c. The earlier call test
  with the filed weights gave +7.14% (2 points) and +2.65% (1 point). A call needs roughly 60% up-hours to pay.

## Words (as in the first call test)
PASS: mean call return above zero in each of the three periods, at least 15 priced trades in each, day-unit score >= 2.0.
LEAN: above zero in each period and score >= 1.0. FAIL otherwise.

## If the 2-point rule fails
A breakdown is printed in the same run: by period, year, slot, SPY up against down hours, entry price and spread, and trades the
out-of-period weights added or removed against the filed weights. From it one rectified rule is written. Said now: a rule written after
this breakdown is fitted to these option days; it cannot be confirmed on them and goes to the forward paper record only.
