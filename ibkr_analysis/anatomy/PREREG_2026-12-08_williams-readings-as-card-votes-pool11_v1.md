# PREREG: four Bill Williams readings as votes on the hourly card (pool 11, v1)

Written 8 Dec 2026 23:23 AEST, before any number. Owner: "Go do it if not pass test four as scores". Step 2 of the strategy was PARTLY.
Label: IDEA on seen years. A VALID vote is a candidate for the card's next version, the owner's decision; the frozen card, Model V1 and the
recorders do not change.

## Votes, fixed (15-minute regular-session bars, last bar closed at or before the decision; engine as in bwf_train2_v1.py)
A fractal: side of the most recent fractal break. B balance: close above / below the balance line (13-bar smoothed, read 8 bars back).
C momentum: above zero and rising = up; below zero and falling = down; else no vote. D five: all five dimensions up = up; all five down = down.

## Measure (the card's own)
Five :35 decisions 10:35-14:35, SPY 2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025. In at the close of t+1, out t+61. Move in excess of that
slot's mean in the period, signed by the vote, cents per US$680. Score = mean over its day-clustered error (svs8). Busy hours by the frozen cut.

## Reading (8 tries: 4 votes x up / down, judged in busy hours; all hours reported beside)
VALID: score 2.5+ and right side in all but one counted year (20+ votes). ADDS: on decisions where the frozen card's net points do not
already point the vote's way, signed excess above zero with score 1.5+. A vote needs VALID and ADDS to be a candidate (weight 0.25-1 by score).
Control: the card's own "NEW0 1-hour turns high" (up) and "RSI 1-hour turns low" (down) must come out VALID through the same code, or the run is void.
Expectation written first: A and D valid on one side at most; none ADDS.

## Files
`wv11_train2_v1.py` (one run; refuses if `wv11_result_v1.json` exists; result read-only).

## RESULT v1 (8 Dec 23:24 AEST): VOID by its own letter (control mis-set) and "D five up" never fired (code fault). See ERRATUM_2026-12-08_williams-engine-dimension-count_v2.md for v2.
