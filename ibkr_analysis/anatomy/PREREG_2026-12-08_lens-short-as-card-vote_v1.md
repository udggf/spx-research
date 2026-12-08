# PREREG: the AI Agent Lens short as a down vote on the hourly card (v1)

Written 8 Dec 2026 23:55 AEST (VPS clock), before any number. Owner: "Go" (the next test named after step 2,
`PREREG_2026-12-08_roan-maverick-step2_v1.md`: the Lens short 60m same-day survived, p 0.002, but 96 of 173 trades sat on RSI-down days).
Label: IDEA on seen years. A CANDIDATE is for the card's next version, the owner's decision; the frozen card, Model V1 and the recorders
do not change.

## Vote, fixed
On 60-minute regular-session bars, the Lens engine of step 1 (`rm_train2_v1.py` sig_B / engine_B, same-day form: score 70, stop 1.5 ATR,
target 3R, no entry after 15:30, flat at the close). At each card decision, the state after the last 60-minute bar that CLOSED at or before
the decision: vote DOWN while a short opened by a Lens short setup is still open; else no vote. (Shown beside, not judged: the narrower
"a short setup fired on that very bar".)

## Measure, reading, control: exactly as `PREREG_2026-12-08_williams-readings-as-card-votes-pool11_v1.md` / `wv11_train2_v2.py`
Five :35 decisions 10:35-14:35, SPY 2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025; in at the close of t+1, out t+61; excess over the slot's
period mean, signed by the vote, cents per US$680; svs8 day-clustered score; busy hours by the frozen cut, all hours beside.
VALID: score 2.5+ and right side in all but one counted year (20+ votes). ADDS: on decisions where the frozen card's net points do not
already point down, signed excess above zero with score 1.5+. CANDIDATE = VALID and ADDS. Controls as wv11 v2 or the run is void. 1 try.

## Expected, written first
The short is open on about 1 day in 12, mostly dip days; VALID likely (it is the RSI-down kind of day), ADDS unlikely (+25c on non-RSI-down
days in step 2, about a third of the money). Expect VALID, DOES NOT ADD.

## Files
`lensvote_train2_v1.py` (one run; refuses if `lensvote_result_v1.json` exists; result read-only).

## RESULT (9 Dec 2026, one run): NOT VOID; VALID, DOES NOT ADD (as expected)
- Controls as in wv11 v2 (RSI 1-hour turns low VALID 4.18; NEW0 up all hours 3.3): run stands. Vote on 141 days.
- **Lens short open, busy hours: 262 votes, +61.5c (+0.09%), score 2.57, right in 4 of 4 counted years: VALID.**
- **Where the card does not already point down: 55 votes, +30.7c, score 0.78: does NOT add.** The card already points down on 207 of
  the 262 (its own readings, not only RSI-down).
- Split against the RSI-down reading at the decision itself: with it 131 votes +60.9c (2.19); without it 131 votes +62.1c (1.74):
  at the hour level the Lens short is not just RSI-down, but the card's other down readings cover those hours too.
- Shown: "short setup fired on that very bar" +109.5c, score 3.32 in busy hours, but only 19 votes where the card does not agree.
- Closed: the Lens short as a card vote. The repository is fully closed.
