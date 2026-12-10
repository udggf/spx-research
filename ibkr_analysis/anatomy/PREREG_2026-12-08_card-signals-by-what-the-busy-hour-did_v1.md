# Card signals split by what the busy hour itself did (written 8 Dec 2026, 20:59 AEST, before any run)

Owner, 8 Dec 2026 evening: "testit". The test named three times tonight. Where does the card's money sit: after a busy hour that rose, fell, or went both ways?
IDEA, seen years (2017-2020, 2022 - 19 Nov 2025), shares, 9c. Nothing frozen is edited.

## Rule (`bhd_train2_v1.py`, one run)
- Busy hours as filed. The hour's own shape: net = SPY's log move over the 60 minutes to the decision minute, divided by the hour's realised swing (root of summed squared one-minute moves; the busy measure itself).
  ROSE: above +0.5. FELL: below -0.5. BOTH WAYS: between. (For a walk with no drift those are about a third each.)
- Signals: card v3 BUY (an up vote of the four, none of the three down votes) and card v3 SELL (RSI vote down, no up vote). Next hour after cost, signed the trade's way.
- Per signal side: trades, mean, right %, by shape; and for each shape the gap to the other two pooled, with 10,000 shuffles of shape within calendar year (p) and the gap by year (8 or more trades each side to count).
- Written reading, tonight's lesson built in: a shape MATTERS only if its gap is 30c or more in size, p is at or under 0.017 (0.05 over three shapes), and the gap has the same sign in all counted years but at most one, with 4 or more counted.
  Otherwise NO SHAPE MATTERS for that side: the card's signal is the same trade whatever the hour did.

## RESULT (8 Dec 2026, 21:00 AEST, one run, `bhd_result_v1.json`): NO SHAPE MATTERS, on either side.

- **BUY (268, +76.1c after cost).** After an hour that rose +66.9c (110, 62% right) | fell +54.1c (65, 66%) | both ways +102.3c (93, 67%). Largest gap 40c (both ways), p = 0.33, and its sign
  flips by year (2018 -79c, 2020 +109c, 2025 -4c).
- **SELL (398, +64.7c).** Rose +80.2c (70) | fell +56.8c (184) | both ways +67.4c (144). Gaps under 19c, p 0.66 to 0.90.
  One small regularity: a sell after an hour that already fell is weaker in all seven years (-1 to -72c), about 15c pooled: too small to act on.
- Reading: the card's signal is the same trade whatever the busy hour did. It is positive after cost in all three shapes on both sides. That is a robustness finding, not a new edge:
  the votes carry the information and the hour's direction adds none.
- What tonight adds up to: no filter, weight, outside market, option-size vote, upkeep window or hour shape improves the yes / no card beyond noise, except one candidate veto (big tech lagging, shares).

**LABEL (owner asked, 8 Dec 2026, 21:04 AEST): "HOUR SHAPE: CLOSED, NO EFFECT".** Short name for the log and summaries: **hour-shape split**.
- Status under the draft protocol: not an idea, candidate or lead; a closed question. The busy hour's own direction is not to be re-proposed as a filter or a vote.
- What it is kept for: a ROBUSTNESS note on the card (signals positive after cost in all three shapes, both sides), seen data.
