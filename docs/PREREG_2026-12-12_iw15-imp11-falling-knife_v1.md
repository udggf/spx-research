# PREREG 2026-12-12 (~05:20 UTC) - IMPROVEMENT 11: is w15 buying falling knives? dip fills split by the model's own move dq - diagnostic, v1

Owner: "we need to find out what's wrong" (live w15: 12 settled). Live view (seen first, so this test is prompted by it): the 5 live losers had mean dq -0.36
(model chance of our side ALSO falling over the 30 s), the 7 winners -0.15. The v1.3 rule allows any dq < +0.05, so "both falling" entries are included.
## Split (fixed now): dq = logit(q_n) - logit(q_{n-30}) of our side (model chance with the d2 delay, as in the simulator)
- FLAT: dq >= -0.10 (Binance roughly flat: the intended "market-only dip")
- KNIFE: dq < -0.10 (model falling too)
## Data
Dip-rule fills: PMData (spent, where the rule was found; WF-M grid), Zenodo Aug (OOS, coarse), 11 Dec recordings (OOS). Program `iw15_imp11_knife_v1.py`.
## Reading
"Candidate fix" (require dq >= -0.10, i.e. a true market-only dip) only if KNIFE c/share < FLAT c/share in ALL THREE sets AND pooled KNIFE c/share < 0.
Then: offered to the owner as v1.5 (live = owner's decision), confirmed on 12 Dec tonight and 19-25 Dec. Otherwise: not the cause; next suspect named.

## RESULT (12 Dec ~04:31 UTC): NOT the cause (by the pre-set rule)
| set | FLAT (dq >= -0.10) | KNIFE (dq < -0.10) |
|---|---|---|
| 11 Dec (OOS) | 15 fills, +4.78c | 34 fills, **+15.60c** (82.4% won) |
| PMData (spent) | 133, +4.84c | 488, +1.99c |
| Zenodo Aug (OOS) | 8, +17.72c | 27, -0.51c |
| pooled | 156, +5.50c | 549, +2.71c |
KNIFE was worse on 2 of 3 sets but BETTER on 11 Dec and positive pooled -> rule not met. The live pattern (losers dq -0.36) is 12 trades. Not changed.
w15 PAUSED by the owner at 04:32 UTC (HALT file in data/w15_live). Investigation continues.
