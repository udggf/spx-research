# Strategy v3 books backtested on REAL SPX same-day option quotes, Jan 2024 - Oct 2025 (filed 2026-11-27 01:11 AEST, clock-read, BEFORE any quote is bought)
Owner 27 Nov: "How does my strategy work in reality on SPX" -> "Do the backtest". Spend: free estimate ~$0.87 (461 days, ~32 contracts a
day), inside the $2-5 the owner allowed for the SPX quote test; hard cap $1.20 on the owner's Databento key (train2, never printed).
Privacy: train2 downloads EVERY SPXW same-day call and put from the day's low - 10 to high + 10 (5-point grid), 09:30-16:00, cbbo-1m, for
every day; no strategy information goes to train2. The quotes come to the laptop; the strategy runs only on the laptop.
Rules = the paper bots exactly (PREREG_2026-11-27_spx-v3-paper-bots_v1.md, spx_v3_bots.py indicator and signal functions): books A, B,
C, D, R; signals on SPY regular-hours candles (1m / 15m / 1h, built from local 1-minute bars, closed bars only); contract = the SPXW same-day
option of that type at the strike nearest the S&P 500 level (SPY x the previous day's ^GSPC / SPY close ratio; a 0.50-delta stand-in, since
the quotes carry no delta); entry at the ask of the quote row of the minute that starts at the decision time; every later minute marked at
the bid; take / cut / 15-minute / 15:55 exits; 1 contract; 2 a day; none after a loss that day; weekly loss limit; entries 09:45-15:30.
Reported per book and half-year: trades, winners, mean % of premium at bid (and at mid), total $ for 1 contract, worst trade.
Reading: a book "works in reality" only if its mean at ask / bid is > 0 in both 2024 and Jan-Oct 2025 AND above book R by >= 5 points.

## RESULT (2026-11-27 01:58 AEST, clock-read; `backtest_real_spx_v1.py` -> `backtest_real_spx_v1_trades.csv`; quotes cost $0.958 of the $1.20 cap): NO BOOK WORKS
Real SPXW same-day quotes, 2 Jan 2024 - 30 Oct 2025, 1 contract, ask in / bid out (mid in brackets), % of premium a trade:
| Book | Trades | Winners | 2024 | 2025 Jan-Oct | All | Total $ |
|---|---|---|---|---|---|---|
| A v3 as written | 97 | 41% | -3.0% | -1.0% | -2.2% (-0.3%) | -$765 |
| B looser V1 | 386 | 40% | -2.7% | -4.2% | -3.4% (-1.5%) | -$16,015 |
| C v3 no take-profit | 92 | 25% | -3.4% | +2.8% | -1.0% (+1.1%) | +$6,595 |
| D 1-minute style | 266 | 50% | -1.6% | +0.5% | -0.7% (+1.2%) | -$120 |
| R random control | 517 | 43% | -4.2% | -1.8% | -3.2% (-1.1%) | -$12,680 |
- Fixed rule (> 0 in BOTH periods AND >= 5 points above R): no book passes. A, C, D are 1.0-2.5 points better than random, B no better.
- C's +$6,595 rests on 3 trades (+$10,410; 7 Apr 2025 alone +$7,340 in the tariff crash): without them -$3,815. A without its best 3: -$3,885; D: -$1,980.
- At mid prices C and D are slightly positive (+1.1% / +1.2%): the bid / ask spread is the difference between about break-even and a loss.
- Reading: in reality on SPX the V1 / v3 entries are close to random; the paper bots continue as filed (forward test), nothing changed.

> **Clock correction (2026-11-27 12:29 AEST, from Python zoneinfo):** times written "AEST, clock-read" in this file on 26-27 Nov 2026 by Claude came from `TZ=Australia/Brisbane date` in Git Bash, which ignored the zone and printed UTC. Add 10 hours to each of them (e.g. "02:14 AEST" = 12:14 AEST). The order of filings and results is unchanged.
