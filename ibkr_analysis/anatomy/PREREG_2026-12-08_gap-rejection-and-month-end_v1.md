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

---
# RESULT (8 Dec 2026 ~01:13 AEST = 7 Dec 15:13 UTC; one run, `hde_result_v1.json`)

**NOTHING. 0 PASS, 0 LEAN in 4 tries.** 499 + 496 days, last day read 29 Dec 2023. Gap cut 0.39%; 264 month-end rows.

- D gap up rejected -> down: +22.6c (2019-20 +14.1 on 76 days, 2022-23 +34.2 on 56), score 0.62.
- D gap down rejected -> up: +28.3c (+47.6 on 45, +13.3 on 58), score 0.77.
- E stocks ahead of bonds -> down: -18.0c (wrong way: -28.4 / -7.1), score -1.23.
- E stocks behind bonds -> up: -8.5c (-49.9 / +29.5), score -0.27.

## Why
- **D has the right sign on both sides and both periods but cannot be told from noise.** The hour after 10:00 on a big-gap day moves about 300
  cents either way, so +25c on about 120 days scores under 1. By year it also flips: gap-up fade +91c in 2022, -23c in 2023; gap-down fade -21c in
  2022, +69c in 2023. And the opposite case pays as much: a gap up that is NOT rejected goes on up +29.8c (score 1.44). So "rejected" is not what
  matters; after a big gap the 10:00 direction, whichever it is, tends to carry a little. That is the day-continuation effect again, in its
  weakest hour. About 60 cases a year in all: too few to ever reach the bar on four years.
- **E is the wrong way round on our years.** With stocks ahead of bonds month-to-date, stocks kept rising in the last three afternoons (2020:
  +64c against the claim, 40 rows); with stocks behind they kept falling in 2020 (-96c) and rose in 2022 (+49c). The claimed pension selling is
  not visible at 13:35-15:35; if it exists it sits in the closing auction, which a 60-minute hold from 14:35 does not reach.

## Queued
Nothing from these two. D's "10:00 direction carries after a big gap" is the same continuation effect as ideas 1 and A (see queue item 3b).
