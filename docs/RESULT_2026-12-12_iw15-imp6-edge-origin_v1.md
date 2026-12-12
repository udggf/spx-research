# RESULT 2026-12-12 - 15m in-window IMPROVEMENT 6: edge origin (diagnostic, spent PMData days) - Fable's prediction REJECTED; model-led rule NOT taken to the judge

PREREG: amendment 1 (`PREREG_2026-12-12_iw15-imp-amend1-after-fable_v1.md`, commit 214d0ee, before running). Program `iw15_imp6_origin_v1.py`; log `train2_results/imp6_pmd6_v1.log`.
Input: improvement-1 WF-M grid + trades (cell A, d2, 1,166 fills), PMData compact books. Origin at the entry second n, W = 30 s:
model-led dq >= 0.10 and dm >= -0.02; market-led dm <= -0.05 and dq < 0.05 (dm as written in the PREREG: logit move of our side's mid; see note); other = rest.

| month | market-led n / c | model-led n / c | other n / c |
|---|---|---|---|
| Sep | 109 / +4.94 | 201 / +4.36 | 64 / +11.05 |
| Oct | 122 / +7.79 | 212 / **-2.93** | 79 / +3.96 |
| Nov | 137 / +1.73 | 171 / **-5.88** | 71 / -6.72 |
| all | 368 / **+4.69** (won 70.1% at 0.650, b 0.71) | 584 / **-1.29** (64.2% at 0.650, b -0.08) | 214 / +2.54 |

Rule simulation "cell A, model-led only" (entry requires model-led at n): 834 fills, +1.21c (Sep +7.34, Oct -0.97, Nov -3.18).

## Verdict (rule fixed before running)
Model-led Nov = -5.88c (n 171) -> "model-led also negative in November": the model-moving-first trades are where the loss is. Per amendment 1 this is read as
makers having closed the Binance lag: when our Binance-based model jumps and the Polymarket price does not follow within 30 s, the market is usually right.
"Cell A, model-led only" does NOT go to the 19 Dec judge.

## Note on the label "market-led"
In the PREREG text, market-led = dm <= -0.05 where dm is the move of OUR side's mid, i.e. our side got CHEAPER while the model did not move: the entry buys a side
whose price just fell while the model held its view. These fills earned +4.69c and were positive in every month. This was found by looking (post hoc) at spent data:
it is a HYPOTHESIS, pre-registered separately as improvement 7 for the 19 Dec judge, not a result.
