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
