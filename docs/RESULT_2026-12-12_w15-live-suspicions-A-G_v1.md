# RESULT 2026-12-12 (~05:30 UTC) - the other session's suspicions A-G about live w15 losses, checked per live trade (owner: "send it all to Claude")

Per-trade table: `crypto_w15/w15_pertrade_v1.py` (train2 w15live/pertrade_v1.csv); backtest comparison `iw15_be_baseline_v1.py`; feed checks RESULT_2026-12-12_w15-feed-latency-checks_v1.md.
| | suspicion | finding | cause? |
|---|---|---|---|
| A | late Binance price | feed 122 ms, clock +0.3 ms, decision price = latest bar in 21/21; post-entry drift -1.3 bp/10 s = backtest (11 Dec -1.2) | no |
| B | too close to call | live |z| (D / remaining sd) losers 0.62, winners 0.80; backtest by |z|: <=0.3 +7.1c (82), 0.3-0.6 +1.5c (205), 0.6-1.0 +2.8c, >1 +4.3c - close entries were NOT worse in the backtest; live mean |z| ~0.7 vs backtest 0.69-0.79 | no |
| C | price-to-beat / settlement source | official (Chainlink, Gamma priceToBeat/finalPrice) vs Binance result agree 17/18; the one mismatch (SOL 03:15) went w15's way; basis drift 0.44 bp per window | no |
| D | shared cause with E2 | E2 +$7.45 today; its 10 Dec loss was the old S1-base model; different model, timing (pre-open) and inputs | no |
| E | weekend / quiet market | live 1 s vol median 0.49 bp (backtest 0.44-0.95); backtest by vol: quiet <=0.3 bp +5.3c (best band); Zenodo Sat +9.8c (10), Sun -2.2c (8) - tiny | no |
| F | informed selling into the dip | 11 Dec: 41/49 dips were requotes (+12.7c), 2 flow; 12 Dec runs tonight | no (so far) |
| G | fill worse than the decision ask | never worse: -3c, -1c, -1c, -2c better, rest equal | no |
Live w15 (filled + settled): 14, won 8 (57%); paused signals: BTC 04:30 won, SOL 04:45 lost. Every measured property of the live entries matches the backtest entries.
Remaining explanations: chance (14 trades, +-13 pts) or a difference in WHICH entries live takes vs the simulator - tonight's one-to-one live-vs-sim comparison (12 Dec job).
