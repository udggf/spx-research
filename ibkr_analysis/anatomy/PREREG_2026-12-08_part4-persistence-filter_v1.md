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

---

## RESULT (run once, 8 Dec 2026 21:44 AEST; `ppf_result_v1.json`, read-only on train2): NO FILTER

- Part 4, all 380 trades: +58.2c after cost. LASTING (on at t-5 and t-10): 243 trades, +41.1c, score 2.00. The other 137 (fresh): +88.5c, score 2.81.
  Gap -47.4c, p = 0.93 for "lasting is better". The fresh trades paid MORE, not less.
- By period (lasting / other): 2017-18 +52.5c / -14.7c; 2019-20 +38.9c / +168.9c; 2022-25 +36.7c / +102.7c. Lasting is better in one period of three.
- Money a year: lasting alone US$1,271 against US$2,814 for all trades: the filter would cut the take by more than half.
- Run length at :35: 0 earlier reads +85.8c (103); 1-2 +71.7c (46); 3-5 -4.6c (56); 6 or more +58.5c (175). No order to it.
- All 54 times (description): lasting +49.2c (2,417), fresh +32.2c (1,580): a mild gap, nothing like the +68c / -31c split.

**Why (mechanism).** The +68c / -31c split of the 5-minute test was made by what happened AFTER the reading: a stand-alone reading is one that had
switched off again by the next :35, and a reading that switches off is a move that stopped. That is hindsight. What came before the reading
(how long it had been on) says nothing useful: a reading that has just turned on is the start of the move and pays at least as well as an old one.

**Status.** Persistence-before as a filter on part 4: closed. Part 4 stays as filed, quoted at about +39c a trade (typical grid).
