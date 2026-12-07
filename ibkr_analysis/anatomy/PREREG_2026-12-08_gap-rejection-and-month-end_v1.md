# Research reply 3, ideas D and E: gap rejection at 10:00 and month-end rebalancing (written 8 Dec 2026 ~01:12 AEST = 7 Dec 15:12 UTC, before any number)

Source: `RESEARCH_2026-12-07_next-hour-predictors_claims_v1.md`. Not hourly-card slots, so these are their own small test. Frozen record NOT touched.

## Years
Screened: 2 Jan 2019 - 22 Dec 2020 and 10 Jan 2022 - 29 Dec 2023 only. Held out unread: 2017-2018, 2 Jan 2024 - 19 Nov 2025. Closed: 2021, 20 Nov
2025 on. Month-to-date needs the last close of the month before, so January 2019 and January 2022 are left out of E (their base lies in a year not
read), and December 2020's last three days lie in the closed window.

## D. Overnight gap that the first half hour rejects
- Decision 10:00. Gap = today's open against yesterday's close; only gaps in the larger half by size (cut from the screened days).
- Rejected = at 10:00 the price is on the other side of the open from the gap (gap up and price below the open; gap down and price above).
- Claim: the gap keeps fading. Trade: in at the close of 10:01, out at the close of 11:01. Gap up rejected -> down; gap down rejected -> up.
- Outcome: cents per $680, excess over the mean 10:01-11:01 move of all days in the period. 2 tries.

## E. Month-end: stocks against bonds
- The last three trading days of a month, decisions 13:35 and 14:35, 60-minute hold as the card.
- Measure at the decision: SPY month-to-date minus TLT month-to-date (TLT stands in for the bond index).
- Claim: stocks ahead -> stocks sold (down); stocks behind -> bought (up). 2 tries (sign only). Excess over the period's slot mean of all days.
- Described only: the same for gaps between the two larger than the median size.

## Bars
PASS: claimed direction, positive in both periods, score 3.3 or more (day as the unit), 40 rows in each period. LEAN: 2.5. Four tries: about
0.002 passes and 0.03 leans by chance.

## Reading
**PASSES** if any try passes, else **NOTHING**. A pass is a lead only; held-out years on the owner's word.

## Beside the verdict
By year; for D also the gaps NOT rejected (does the gap direction continue), for E by slot.

## One run
`hde_train2_v1.py`, `hde_result_v1.json` (read-only, refuses a second run).

## Expected
A PASS 4%, a LEAN 12%. Few cases (D about 50-60 per side and period; E about 60-70).
