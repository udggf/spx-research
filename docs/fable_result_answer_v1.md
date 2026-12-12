First, two corrections to my earlier advice: I guessed the stamps were block time (wrong, as you measured), and the cell I suggested is the one that failed.

**1. Reading**

Mostly right, but state it more narrowly: "no slow information beyond the in-window price; what remains is a seconds-scale Binance lead that a 150 ms-held taker cannot keep." The Nov P&L alone is weak evidence (CI [-3.8, +1.1], and the proxy is biased), but the verdict does not rest on it:

- **Information term:** b is about 0 in both months, and it does not depend on h.
- **Delay decay:** the edge falls monotonically from d2 to d20, so it is latency, not information.
- **History:** six earlier in-window failures point the same way.

The fill proxy is pessimistic. A later same-side taker buy means the price was already moving your way, so you are charged the post-move price. But the unfilled figure (+3.8/+5.8c) is optimistic, because the last print + h is often a quote that has already repriced. The truth lies between them.

To bound the bias:

- **Upper bound, free:** price all Nov signals, filled and unfilled, at last print + h, at d2 and d5. If the pooled figure is below about +2c, the cell is dead under any fill model.
- **Diagnosis:** compare filled and unfilled win rates at the same reference price. Equal win rates mean the gap is pure price drift (latency); different ones mean selection.
- **Direct measure, no outcomes needed:** on the recordings, take the real ask at s + 150 ms minus the proxy fill for every signal, plus the share of signals where the quote survives the hold. A few hundred signals give the bias to roughly ±0.3c; shift the Nov result by it.

My prior that the corrected figure clears +1c at d5 is about 5-10%.

**2. Next**

Stop the in-window taker models. If one in-window test is run, make it E2 persistence, since E2 is the only information the market has demonstrably failed to price:

- **Signal:** E2 chance frozen at the open, shifted by logit(P_fair) for in-window drift.
- **Cell:** s in [0, 60], markets E2 did not fill pre-open, existing rule (chance - 0.0475 >= ask, ask <= 0.60).
- **First step:** measure the decay curve of E2's edge at real asks at s = 0, 10, 30, 60 on the recordings, for E2 picks and near-misses.
- **Development:** Oct prints only.

If the 10c is absorbed within seconds of the open, close the in-window line for good.

I would put more effort into E2 capacity, all judged at real asks:

- sizing against displayed depth;
- resting bids pre-open instead of crossing, which saves spread and fee so more markets qualify;
- relaxing the margin and ask cap;
- other horizons on the same coins, if listed.

Your results show takers paying 1-3c in-window, so only the maker side of that is worth studying. That is a separate project needing a small live test.