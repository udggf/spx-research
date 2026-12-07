# PREREG: candidate votes, pool 5: the too-rare flags pooled by family (written 8 Dec 2026 ~09:12 AEST, before any number)

Owner: "Go all approved". Plan: `PLAN_2026-12-08_candidate-votes-two-step_v1.md`.

## What the pool is
The wide screen dropped 1,130 tries for having under 40 rows in a period. Most of those are the "turns" form of states already tried.
The rare on / off flags themselves are 72 columns (`cv5_names_train2_v1.py`, names and row counts only, no outcome read). Pooled by name,
fixed now:
1. named-level touch = +1: any of L2_{PDH, PDL, PDC, ORH, ORL, PWH, PWL, PMH, PML, POC, VAH, VAL, wPOC, wVAH, wVAL}_touch
2. named-level touch = -1 (the wide screen never tried the -1 side)
3. swing-level touch = +1: any of L2_sw{15m, 1h, 4h, daily}_touch
4. swing-level touch = -1
5. fresh swing touch: any L2_sw*_touch_fresh on
6-13. a pending pattern of one kind on any timeframe (L3c_<kind>_<tf>_pend): SV, TV, ST or STx, DT or DTx, SOTmh, SOTml, SOTph, SOTpl
14. EE1 or EE2 direction = +1    15. EE1 or EE2 direction = -1
Left out: the `_cA` columns (on for one whole period and off for the other: a data artefact, not a rare flag), half day, `dn1_kind`,
the single Dalton flag.

## Step 1, screening years (2019-20, 10 Jan 2022 - 29 Dec 2023), five slots 10:35 .. 14:35, the card's outcome
- 15 tries. Direction = the sign of the pooled mean (I do not assume what +1 / -1 or each pattern code means).
- Goes on: at least 40 rows in each period, same sign in both, |score| >= 2.5. Said now: 15 tries, well under one expected by chance.

## Step 2, 2017-18, survivors only, direction fixed
PASS = right direction, score >= 2.0, at least 30 rows. LEAN = score >= 1.5. 2024 - 19 Nov 2025 is not read.

## What follows
A PASS goes on the card v2 candidate list. All fail: the candidate-vote pools are finished and the next tests are the lift tests on the
busy-hour buy itself (drop the 14:35 slot; at-the-money strike), each with its own rule.
