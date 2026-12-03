# PREREG R5: cut the snap-backs early? Quick exits on continuation trades at push extremes (3 Dec 2026, before any run)

Owner: "Go". Claude (A-line). Same SPY push extremes as R1. Entry: the push-direction target trade as in the dataset (entry at the next minute's close). No model fitted; no reserved period.

**Baseline:** the target-style exit of the dataset.
**Quick exits** (each added to the baseline: whichever comes first; exit at the next minute's close):
1. **Middle line:** a 1-minute close back through the 20-minute middle line against the trade.
2. **VWAP:** a 1-minute close back through the session VWAP against the trade.
3. **Failed breakout:** after entry, a 1-minute bar makes a new extreme beyond the 15 bars before it, closes back inside, wick at least half the range, body at most 0.3 (as in R3).

Result in cents of SPY scaled to $680, 9 cents cost a trade. **Pass, each rule separately:** on 2022-2024 the rule's result beats the baseline, paired by trade, weekly bootstrap one-sided p at most 0.017 (0.05 / 3), and it beats it in 2019-2020 too. 2025 reported apart.
