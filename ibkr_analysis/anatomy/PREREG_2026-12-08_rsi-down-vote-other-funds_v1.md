# PREREG: does the 1-hour RSI down vote in busy hours also work on DIA / QQQ / IWM? (v1)

Written 8 Dec 2026 15:10 AEST, before any number. Script `n2x_train2_v1.py`, ONE run, result `n2x_result_v1.json`.

## Why
The busy-hour RSI-down put (`PREREG_2026-12-08_busy-hour-rsi-down-puts_v1.md`) passed its bar, but the vote was picked after seeing SPY 2019-25.
The other funds were never looked at for this vote. If the same vote, with the same definition, is followed by a fall on them too, it is less likely to be a SPY accident.
Shares only, no option prices, no cost to the owner. 2021 and 20 Nov 2025 onward are refused by the script as always.

## Rule (fixed now)
- Funds DIA, QQQ, IWM; periods check (2019-20) and build (2022 - 19 Nov 2025), the same frame as `re_train2_v1.py` (each fund's own bars and votes; busy = the fund's own hour range above its own two-thirds cut on the screen days, per slot).
- Signal A: busy hour and the vote N2 (1-hour RSI turns low) is DOWN. Sell at the close of t+1, buy back at t+61. Result = minus the next-hour move, less 9c per $680 (the SPY cost; the other funds cost a little more, so this flatters them slightly).
- Signal B (card v3 SELL): signal A and none of G2, F4, N1, F3 is up.
- New rows = (day, slot) where SPY itself did not give signal A. All rows are reported beside them.

## Bar (per fund, on signal A, all rows; new rows reported beside)
- TOO FEW under 40 rows. CARRIES: 60+ rows, both periods positive after cost, day-unit score 2.0+. LEANS: both periods positive, score 1.0+. Otherwise NO.
- Reading as a whole: the vote "travels" if at least two of the three funds LEAN or CARRY. One or none: it does not travel, and the SPY put result keeps its caution label unchanged.
- This is a check of the vote, not a new trade: nothing here changes Model V1 or any forward record.

## Reported beside
Per period, per year, per slot, regime (200-day, VIX), signal B, the new rows only, every busy row sold (the base rate), and the SPY reference count (busy N2-down hours on all three periods; the diagnosis found 441 on its own frame; a gap over 5% is stated).

**Note before the run:** the first start stopped on a column-name error (the votes carry their full names) before any row was counted or printed; no result file was written. Only the two names were corrected; the rule is unchanged.
