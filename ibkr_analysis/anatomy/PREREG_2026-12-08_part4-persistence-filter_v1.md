# PREREG: does a card reading that was already on at the previous 5-minute reads pay more? (part 4 persistence filter, v1)

Written 8 Dec 2026 21:43 AEST, before any number. Lead from tonight's 5-minute test: readings at other times near a :35 signal +68c, stand-alone
readings -31c ("lasting readings pay, flickers do not"). That split used readings BEFORE AND AFTER; a filter may use only what came before.
Caution written first: every :35 signal is by definition "near a :35 signal", so the lead does not by itself say fresh :35 signals lose.
Expectation: NO FILTER is more likely than not; a modest gap at best.

## Data and trade
SPY shares, 2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025 (no 2021, nothing later). The filed part-4 trades: busy hour and net >= 1 point at
10:35 .. 14:35, leave-one-period-out points fitted on those rows (as `ft5_train2_v1.py`), in at t+1, out 60 minutes later, 9c cost, cents per $680.

## Forms (fixed)
The card's net at the earlier 5-minute reads of the same day, same points. No busy condition on the earlier reads.
- **LASTING (main):** net >= 1 at t-5 AND at t-10.
- Beside: on at t-5 only; the run length (consecutive earlier reads with net >= 1: 0, 1-2, 3-5, 6 or more).

## Reading
FILTER HELPS: LASTING trades after cost above the other trades in each of the three periods, AND p <= 0.05 for the gap (10,000 shuffles of the
label within year, seed 8), AND the LASTING trades alone make at least as much money a year as all trades. Otherwise NO FILTER.
A FILTER HELPS is a screen on used data: it becomes a reading beside part 4's forward record, not a rule change.

## Also reported
The same split on all signals at the 54 five-minute times (description); by year.

## Files
`ppf_train2_v1.py` (one run; refuses if `ppf_result_v1.json` exists; result read-only).
