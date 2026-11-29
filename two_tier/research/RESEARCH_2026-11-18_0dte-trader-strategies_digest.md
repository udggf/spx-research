# Deep Research report 2 (owner, 18 Nov 2026): strategies used by known 0DTE traders. Digest, claim status, and our own tests

The owner pasted the full report into the session on 18 Nov 2026 (in the transcript; this is my digest). Much of it cites vendor blogs, forum
posts and items dated after my own knowledge; those are leads only.

## Main points of the report
- Almost every well-documented 0DTE practitioner strategy is on the SELL side (naked far-out-of-the-money options, credit spreads, iron condors)
  and needs a margin account and from about $2,500 to $500,000 of collateral. None fits a $1,000 cash account.
- Workable for one contract in a cash account: single long calls / puts, occasionally a long straddle, on SPY or XSP.
- Retail evidence: 93% of retail 0DTE trades start with a purchase, median hold 30 minutes, average result -4.7% a trade (broker-verified sample,
  2020-2022); only about 20% of platform users with more than 100 trades were profitable.
- Stated buy-side rules with precise parameters: 5-minute opening-range breakout (ATM, +100% / -50%, out by 15:30, Mon/Wed/Fri; the source
  backtest used mid prices with NO costs); 30-minute range + VWAP + 5-day average; a 1-minute multi-factor scalper (needs NYSE TICK); post-FOMC
  continuation at 14:15.
- Practicalities: cash accounts settle T+1, so the money can be used once a day (matches our one-trade-a-day rule); brokers force-close expiring
  SPY options from about 15:30 ET; XSP is cash-settled but has wider spreads; the pattern-day-trader rule was reportedly replaced in 2026
  (UNVERIFIED BY ME).

## Our own test of the stated rules (ml/orb_rules.py, 2018-2023, one contract, real commissions, 1 cent slippage; rules as stated, no tuning)
| Rule | Trades | Win | Mean per trade | t | After May 2022 |
|---|---|---|---|---|---|
| 5-minute opening-range breakout, Mon/Wed/Fri as stated | 870 | 32% | -$8.02 | -2.53 | -$13.34 (n 239) |
| Same, every day | 1,019 | 32% | -$7.52 | -2.58 | -$9.11 (n 359) |
| 30-minute range + VWAP + 5-day average, Tue/Wed/Fri as stated | 383 | 36% | -$2.86 | -0.72 | -$6.67 (n 143) |
| Same, every day | 574 | 36% | -$2.91 | -0.92 | -$8.03 (n 218) |
| Post-FOMC continuation at 14:15 | 20 | 5% | -$47.45 | -3.80 | n 4 |
The source's +59% for the 5-minute rule came from Feb 2024 - Mar 2026 at mid prices with no costs; on 2018-2023 with costs it loses in five of six
years. The 1-minute scalper was not tested (no NYSE TICK data).

## Status of other claims
- "Costs, not direction, drive most retail losses": consistent with everything we measured (blind buying loses about the cost of trading).
- "Buying before FOMC loses to the volatility crush; the first move continues 69% of the time": the continuation rule lost on our 20 FOMC days (the
  option kept decaying after 14:15); small sample.
- Day-of-week filters (skip Tue / Thu): did not help on our data.
- Sell-side results and track records: SELF-REPORTED, not testable by us at one contract without margin.
