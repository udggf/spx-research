# PREREG: first cross of a big round strike (US$5 multiples) during the day, traded with the cross (v1)

Written 9 Dec 2026 00:15 AEST, before any number. Own idea, tested while the owner sleeps (his word, 9 Dec: "feel free to test them").
Not in the cycle log (no entry for round numbers, strike pinning or expiry days). Label: IDEA / SCREEN on seen years. Free data only.

## Idea
The biggest open interest in SPY options sits on the US$5 and US$10 strikes, and since 2022 they expire every day. If hedging around
those strikes matters, the first time SPY crosses one in a day should be followed by more movement the same way (or a pull back to it) than
crossing a level with no meaning. The test has its own control: the same rule on levels shifted by US$2.50.

## Trade, fixed
SPY one-minute regular-session closes (unadjusted prices, checked: 2 Jan 2019 close 250.18), 2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025,
holdout guard on. Event: the day's FIRST one-minute close across level L (previous close on one side, this close on or past it), and it
falls between 10:00 and 15:00. One trade per level per day, in the direction of the cross, in at that close; out 30 minutes later,
60 minutes later, or at 15:55. Round levels: multiples of 5. Control levels: multiples of 5 plus 2.5. Also shown: multiples of 10 only.
Cents per US$680 share (68c = 0.1%), 9c cost a trade. The opposite trade (fade back to the strike) is the mirror less cost.

## Reading: 3 exits x (up-cross, down-cross, both) = 9 tries on the round levels
PASS: 60+ trades, after cost above zero in each period, day-unit score 2.5+, AND round minus control above zero by 2 standard errors.
LEAN: each period above zero, score 1.5+, round above control. Otherwise NO. The mirror (fade) is read the same way.
Expectation written first: round and control both near zero before cost, no difference between them.

## Files
`rst_train2_v1.py` (one run; refuses if `rst_result_v1.json` exists; result read-only).
