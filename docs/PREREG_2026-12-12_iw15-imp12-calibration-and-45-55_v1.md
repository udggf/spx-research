# PREREG 2026-12-12 (~05:30 UTC) - IMPROVEMENT 12: is the model too optimistic vs the market? and the dip rule at asks 0.45-0.55 - diagnostics, v1

Owner: "what was the issue it keeps losing money, is model prediction too optimistic compared to market? or should we cap ask from 45-55c and do the edge part".
## A. Calibration (no rule change)
All dip-rule fills (PMData spent, Zenodo OOS, 11 Dec OOS; 705) and the live w15 fills: mean model chance of our side q, mean price paid, realised win rate; by price band.
"Model too optimistic" = q - won > 0 with q - won larger than price - won (the market's own error), pooled.
## B. Dip rule with the ask band 0.45-0.55 (everything else as v1.3: side ahead, q >= ask + fee + 0.03, dip, d2)
Same three sets, `iw15_imp6_origin_v1.py` with IW15_ORIGIN=market and IW15_BAND=0.45,0.55. "Worth a fresh-week test" only if c/share > 0 on BOTH out-of-sample sets
AND pooled > +2c. (Item 3 already showed cell A at 0.45-0.60 lost -0.9 / -1.4c on the PMData days.) Nothing changes live from this.

## RESULT (12 Dec ~05:35 UTC)
A. Calibration, 705 dip fills: model q 0.717, price paid 0.662, won 0.701 -> model 1.6 pts optimistic, market price 3.8 pts PESSIMISTIC (the rule buys cheap).
   By band: 55-65 q .652 / price .595 / won .629; 65-72 .741/.686/.731; 72-80 .813/.762/.803. 11 Dec OOS: q .705, price .649, won .776. Not over-optimistic on past data.
   Live w15 (12 fills): q ~0.74, price ~0.68, won 7 of 12 (58%) - below both, but 12 trades (+-14 pts).
B. Dip rule at asks 0.45-0.55: PMData -0.22c (450 fills, won 50.2% at 0.500); Zenodo +15.95c (31); 11 Dec +13.11c (28); pooled +1.5c.
   Both OOS > 0 YES, pooled > +2c NO -> not worth a fresh-week test by the rule; the large set (450) is flat.
