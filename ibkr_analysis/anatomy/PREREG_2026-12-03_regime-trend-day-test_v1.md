# PREREG: do the Reddit regime labels at 10:30 tell a trend day from a choppy one? (3 Dec 2026, before any run)

Owner: "You test that one, with independent agent research maybe". Claude (A-line). A web-research agent reviews the evidence separately. No model fitted; no reserved period.

**Label at 10:30 New York, SPY 5-minute bars** (prior days allowed as lookback):
- Volatility: ATR(9) / ATR(50) on 5-minute bars. High / expanding if at least 1.0.
- Trend: ADX(14) on 5-minute bars (Wilder). Trending if at least 25. (Hurst is left to the research report: it needs long windows to be stable.)
- Regimes: 1 low-vol trend, 2 low-vol chop, 3 high-vol trend, 4 high-vol chop. The post's "bullish" condition for regime 1 is dropped: direction is measured, not assumed.

**Outcome, 10:30 to 15:55:**
- Trend strength = |close 15:55 - close 10:30| / (high - low after 10:30).
- Continuation = the move 10:30 to 15:55 in the direction of the open-to-10:30 move, in cents of SPY scaled to $680.

**The post's claim, as a pass rule (all, on 2022-2024; 2019-2020 must show the same signs; 2025 reported apart):**
1. Trend strength is higher in trend regimes (1, 3) than in chop regimes (2, 4); weekly bootstrap one-sided p at most 0.05.
2. Continuation in regime 3 is above zero after 9 cents of cost, p at most 0.05.
3. Continuation in regime 4 is below continuation in regime 3.
