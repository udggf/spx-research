# Hourly card: wide screen of the earlier input sets (written 8 Dec 2026 ~01:06 AEST = 7 Dec 15:06 UTC, before any number)

Owner, 7 Dec: "Yes do that screen those but leave out some years so we reserve for outsample later". Frozen forward record NOT touched.

## Question
Does any input from the earlier stages, not yet seen by the hourly card, say something about SPY's move over the next 60 minutes at 10:35, 11:35,
12:35, 13:35, 14:35 NY?

## Inputs
The per-minute layer tables on train2 `~/mm/out/full/{base,L1,L2,L3a,L3b,L3c,L4,L4s}/<year>.parquet` (about 900 columns: trend states, levels,
volume against normal, candles, indicator states and ages, VIX context, anchored-VWAP states; built in November as "known at that minute") plus
`~/mm/antigravity_replay/wave1b_v1` and `wave1b_extra_v1` where year files exist. These are the tables the "all TA when working" study and the
69-input map drew from.
- **Timing:** the tables label a bar by its FIRST minute; our decision minute t is the END of a bar. The row used is table minute t-1 (the bar that
  ends at t). Parity before anything is scored: the table's `B_close` at t-1 must equal the bar file's close at t on at least 99% of rows (within
  2 cents); otherwise stop.
- **Not tried (said now):** columns in `LEARNER_EXCLUDE_LEVEL_COLUMNS_v1.csv` (raw price levels), any column whose name holds target / fwd /
  future / next / outcome / o30 / o60, non-numeric columns, and the A100 event features (`a100_features_v2.py`: built per signal event, not per
  minute; their ingredients are in the layers). The tables come from the 2016-2023 SPY minute file, which has some bad wicks: candle columns may
  carry that noise.

## Years
**Screened: 2 Jan 2019 - 22 Dec 2020 and 10 Jan 2022 - 29 Dec 2023 only.** The year files 2016, 2017, 2018 and 2021 are never opened; no row after
29 Dec 2023 exists in the tables or is loaded from the bar files. **Held out, unread, for whatever passes: 2017-2018 and 2 Jan 2024 - 19 Nov 2025**
(the tables end in 2023, so a pass must be rebuilt from bars before 2024-25 can check it). Calendar 2021 and 20 Nov 2025 on stay closed.

## Outcome and score
As addition 7: in at the close of t+1, out at the close of t+61, cents per $680; excess = the move minus the period's mean for that slot. Rows =
every session in the bar files with both prices, five slots. Score = pooled mean excess over its noise with the day as the unit
(`svs8_train2_v1.score`).

## Tries
Each column: HIGH / LOW = beyond the upper / lower third cut for that slot (cuts from the screened rows of both periods together); a column with
six or fewer distinct values is tried as ON (value above zero) only. Forms "is" and "turns" (in the state now, not at the previous hourly decision
of the same day). A try needs 40 rows in each period. About 3,000-3,500 tries.

## Bars (stricter than the 3.3 used on 58 inputs)
- **PASS:** same sign in both periods and score 4.5 or more in size. Chance alone gives about 0.02 such tries in 3,500.
- **LEAN:** same sign and 4.0 or more (about 0.2 by chance). A lean is a lead only.
Many columns are near-copies of one another, so passes are also listed by family; one family passing in several forms counts as one finding.

## Reading
**WIDE SCREEN FINDS A VOTE** if at least one PASS; else **NOTHING NEW**. A pass is NOT added to the card tonight and is NOT checked on the held-out
years tonight: that check needs the owner's word and a rebuilt input.

## Beside the verdict
The 30 largest scores with their means and counts per period; scores by family (largest, and how many above 3.3); the breakdown by slot for any
pass or lean.

## One run
`hws_train2_v1.py`, result `hws_result_v1.json` (read-only, refuses a second run).

## Expected (before the run)
At least one PASS 15%; at least one LEAN 35%. The 58 inputs of the first hourly screen were the pick of these families and found nothing new.
