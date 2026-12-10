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

## RESULT (8 Dec 2026 ~09:47 AEST; one run; `hbq_result_v1.json`, trades on train2 `hbq_trades_v1.csv`; every signal priced, none missing)

**Neither bar is a PASS as a call with out-of-period weights. Both are LEAN: above zero in every period, score under 2.0.**
- C1 (1 point): 200 calls on 125 days, +2.80% a trade, win 58%, score 1.10. Periods +6.91% (48) / +0.21% (77) / +2.82% (75). At the money +5.12%.
- C2 (2 points): 91 calls on 49 days, +4.09%, win 63%, score 1.16, about +$10.9 a contract on $256. Periods +2.36% (24) / +16.07% (17) /
  +0.84% (50). At the money +5.46%.
- C2s (1.64 points, beside): 112 calls, +5.23%, score 1.62. Periods +2.36% / +11.19% / +3.46%.

## Why the 2-point call did not pass (the breakdown the rule asked for)
1. **The direction is not the problem.** SPY rose in 69% of the 91 hours and the same trades made +63.6c a share after cost.
2. **The option's payoff is lopsided.** A winning hour pays +22.4%, a losing hour costs -37.1%, so the call needs about 62% up-hours to
   break even. It had 69% overall but 56% wins in 2022-23, where half the trades are (2022: 41 calls, -0.9%).
3. **Two slots lose as options while being right as direction.** 10:35 and 14:35 together: 34 calls, -3.24%, although SPY rose in 68% of
   them. At 14:35 a loser costs -49.6% against -20 to -31% at the middle slots (the last 90 minutes of a same-day option: its time value
   runs out and a small move against it takes half the premium). At 10:35 only 43% of calls won.
   The middle slots 11:35 / 12:35 / 13:35: 57 calls, +8.47%, win 67%, positive in each period (+9.35% / +14.35% / +6.06%); at the money +12.15%.
4. **Dear options pay less.** Cheaper half of entry prices +6.27%, dearer half +1.76% (same for C1: +5.23% against +0.32%).
5. The refit itself changed little: 85 of the 91 trades are the filed-weight trades; the 6 it added lost (-4.56%).

## Rectified rule (FITTED to these option days, as said before the run: forward paper only)
**Busy-hour buy v2: the card at 2 points in a busy hour, decisions at 11:35, 12:35 and 13:35 only; single same-day SPY call; the
in-the-money strike as main, at the money beside.** No 10:35 (direction unreliable as an option) and no 14:35 (decay into the close).
- No code change: the frozen forward record stores every slot, so v2 is read from the same rows (slots 695, 755, 815 of the U2 lines).
  First look at 15 v2 trades, as for v1.
- Not done, and why: a next-day-expiry call would cut the decay, but only 53 days of those quotes are on file (2022), too few to test.
- The dear-option finding is not made into a filter yet: it needs a cutoff, and a cutoff picked here would be fitted twice.
