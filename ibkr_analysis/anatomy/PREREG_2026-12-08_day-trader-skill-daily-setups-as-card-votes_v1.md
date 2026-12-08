# PREREG: the five daily setups of github.com/Jakeschincariol/day-trader-skill as votes on the hourly card (v1)

Written 8 Dec 2026 23:50 AEST, before any number, under `BRIEF_github-repo-assessment_v1.md` step 2b. Label: IDEA on seen years.
A VALID vote is a candidate for the card's next version, the owner's decision; the frozen card, Model V1 and the recorders do not change.

## Votes, fixed (source `trader-scanner/scan.py` `find_setups`, daily closes; long-only source, so up votes only)
On each decision day, from SPY's daily closes up to the PREVIOUS session (the scanner drops today's bar until the close):
- breakout_20d: the last close is above every one of the 20 closes before it.
- bull_flag: up more than 10% from 15 closes back to 5 closes back, and the last 5 closes within a 5% range.
- reclaim_ma20: the close before the last was under its 20-day average, the last close is above the 20-day average.
- oversold: Wilder RSI 14 under 30.
- oversold_bounce: RSI 14 was under 30 on the close before, and the last close is up.
The vote is +1 (up) on every card decision of that day, else no vote. Mirrors (down) are not in the source and are not tested.
Already covered: buying a close above the 20-day high as a next-day STRATEGY (Donchian daily T20, tonight: worse than holding); none of
the five as a card vote.

## Measure, reading, control: exactly as `PREREG_2026-12-08_williams-readings-as-card-votes-pool11_v1.md` and `wv11_train2_v2.py`
Five :35 decisions 10:35-14:35, SPY 2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025; in at the close of t+1, out t+61; move in excess of the
slot's period mean, signed by the vote, cents per US$680; score = svs8 day-clustered. Judged in busy hours (frozen cut), all hours beside.
VALID: score 2.5+ and right side in all but one counted year (20+ votes). ADDS: where the frozen card's net points do not already point up,
signed excess above zero with score 1.5+. CANDIDATE = VALID and ADDS. Control "NEW0 1-hour turns high" / "RSI 1-hour turns low" must come
out as in wv11 v2, or the run is void. 5 tries.

## Expected, written first
Few votes: bull_flag is rare on SPY (a 10% run in 10 sessions), so likely under 20 in busy hours; oversold / oversold_bounce are dip days
(similar to the RSI-down reading the card already has), so if one is VALID it will not ADD. Expect 0 CANDIDATE.

## Files
`dts_votes_train2_v1.py` (one run; refuses if `dts_votes_result_v1.json` exists; result read-only). Truncation check on the daily tags.

## RESULT (8 Dec 2026, one run): NOT VOID; 0 CANDIDATE, 0 VALID of 5
- Control as in wv11 v2: RSI 1-hour turns low VALID (score 4.18), NEW0 1-hour turns high all hours score 3.3: run stands.
- Days with a vote (2017-25, three periods): breakout_20d 450, reclaim_ma20 89, oversold 34, oversold_bounce 21, bull_flag 5.
- oversold (RSI 14 < 30 at yesterday's close): busy hours 150 votes, +70.8c (+0.10%), right in 4 of 4 counted years, score 1.24 (bar 2.5);
  where the card does not already point up: +14.3c, score 0.18: it is the same dip the card already reads. Closest to useful, still not.
- breakout_20d +12.8c, score 0.63 (2020 -18c on 70); reclaim_ma20 -25.8c, score -1.25 (wrong side); oversold_bounce +1.2c, score 0.02;
  bull_flag 14 busy votes (too few; SPY rarely runs 10% in 10 sessions).
- Closed: the five daily setups as card votes. With the opening-range result, the whole repository is closed.
