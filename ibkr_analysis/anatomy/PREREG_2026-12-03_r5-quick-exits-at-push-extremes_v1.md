# PREREG R5: cut the snap-backs early? Quick exits on continuation trades at push extremes (3 Dec 2026, before any run)

Owner: "Go". Claude (A-line). Same SPY push extremes as R1. Entry: the push-direction target trade as in the dataset (entry at the next minute's close). No model fitted; no reserved period.

**Baseline:** the target-style exit of the dataset.
**Quick exits** (each added to the baseline: whichever comes first; exit at the next minute's close):
1. **Middle line:** a 1-minute close back through the 20-minute middle line against the trade.
2. **VWAP:** a 1-minute close back through the session VWAP against the trade.
3. **Failed breakout:** after entry, a 1-minute bar makes a new extreme beyond the 15 bars before it, closes back inside, wick at least half the range, body at most 0.3 (as in R3).

Result in cents of SPY scaled to $680, 9 cents cost a trade. **Pass, each rule separately:** on 2022-2024 the rule's result beats the baseline, paired by trade, weekly bootstrap one-sided p at most 0.017 (0.05 / 3), and it beats it in 2019-2020 too. 2025 reported apart.

## RESULT (19:55 AEST 3 Dec 2026): NO PASS for all three
- Baseline (push-continuation with the target exit, no model): 2019-2020 -1.8 +- 12.8 cents after cost; 2022-2024 +8.9 +- 8.3; 2025 -5.4 +- 20.9 (1,300 trades; rebuilt from bars, 0 mismatches with the dataset).
- Middle line: cuts 73-75% of trades and loses 15 cents a trade against the baseline (2019-2020 and 2022-2024).
- VWAP: cuts 13-17%; +1.7 in 2022-2024 (p 0.18), -4.4 and -1.8 in the other periods. The trades it cuts were already big losers (-153 to -225 under the baseline) and it cut them no earlier in money terms.
- Failed breakout: cuts about 40%, mostly winners; -1.8 in 2022-2024, -10.2 in 2019-2020.
- Reading: the target exit's own stop already takes the snap-backs about as early as these rules can; quick exits mostly cut trades that would have recovered.
