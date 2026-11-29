# Pre-registration: the owner's findings as rules on SPY 0 DTE options (21 Nov 2026, before any result)

Owner 21 Nov 2026: "test those findings can we put those on spy and backtest anything" (free data only).
Data: SPY option 1-minute consolidated bid/ask (Databento OPRA cbbo-1m) and SPY 1-second bid/ask, local files dated
2025-11-03 .. 2026-07-09 (173 days; sealed days from 2026-07-10 not opened).

## Findings turned into rules (from the owner's IBKR record, SUMMARY_2026-11-21.md)
- Fast exits worked (SPX < 15 min); losers were held too long; positions carried overnight lost the most.
- Few trades a day worked; trading after a loss, adding to losers and bigger size after wins lost.

## Backtest
- Instrument: SPY 0 DTE option, strike nearest the SPY mid at the signal, 1 contract. Bought at the ASK of the minute
  after the signal; sold at the BID. Commission $0.54 a contract a side (owner's actual SPY rate). All entries 10:00-15:00
  New York; everything closed by 15:55.
- Entries (only these three):
  E0 random: one entry a day at a random minute, random call/put (shows what exits do with no entry skill).
  E1 opening-range breakout: after 10:00, SPY mid above the 09:30-10:00 high -> call; below the low -> put.
  E2 20-minute breakout: after 10:00, SPY mid above the high of the last 20 minutes -> call; below the low -> put.
- Exits: 5, 15, 30, 60 min; end of day (15:55); stop -30% / target +30% within 60 min else at 60 min.
- Discipline: "plain" (every signal, one position at a time) vs "owner rules" (one position at a time, at most 2 trades
  a day, no new trade after a losing one that day).
- **Primary, named now: E1 + 15-min exit + owner rules.**
- PASS for the primary only if: total > 0 in BOTH halves (2025-11-03..2026-03-31 and 2026-04-01..2026-07-09), day-level
  bootstrap P(mean > 0) >= 0.90 over all days, and still > 0 with one extra cent of slippage on each side.
- Everything else is reported as a description (36 combinations: a lucky winner among them proves nothing).

## Amendment 1 (21 Nov 2026, BEFORE any backtest result; the extraction was still running)
The owner supplied the strategy behind all his trades (Trading Strategy V1.docx, confidential, kept local): a REVERSAL rule.
Added entries, and the primary is moved to the first of them:
- E3 owner's reversal, 1-minute bars: buy a PUT when the SPY 1-minute close is above the upper Bollinger Band (20, 2)
  and RSI(6) > 80; buy a CALL when the close is below the lower band and RSI(6) < 25. A signal fires when the
  condition becomes true (not on every bar it stays true). RSI(6) uses Wilder smoothing (alpha 1/6), as in moomoo / tdx.
- E4 the same rule on 15-minute bars (indicators carried across days, regular hours only).
- The owner's third condition, moomoo's NEW0 "看顶 / 看底" indicator, cannot be reproduced (formula not available),
  so E3 / E4 test Bollinger + RSI only.
- **Primary is now: E3 + 15-min exit + owner rules.** Same PASS bar as above. E1 / E2 stay as reported descriptions.
- The owner's next request (multi-timeframe confirmation, new indicators) is NOT part of this test; it comes after, with
  its own pre-registration and a held-back period.

## RESULT (21 Nov 2026; 170 days 2025-11-03 .. 2026-07-09; table in backtest_report.txt, trades in trades.csv)
**PRIMARY FAIL.** E3 owner's reversal (Bollinger 20/2 + RSI6 on SPY 1-minute bars) + 15-min exit + owner rules:
238 trades, -$68 in total (-$0.3 a trade, 41% wins), Nov-Mar +$605, Apr-Jul -$673, P(mean > 0) 0.46, with one cent of
slippage each side -$564. About the same as random entries with the same exit (E0: +$1.6 a trade, P 0.64).
Descriptions (not tests): the owner rules (max 2 a day, stop after a loss) cut losses sharply in every entry type
(e.g. E2 5-min exit: -$10,258 plain vs -$186), by trading far less; holding to the close was the worst exit for every
entry (-$26 to -$29 a trade); the same reversal rule on 15-minute bars lost $15-30 a trade (buying puts into a rising
market). Not tested: the NEW0 indicator (formula unknown). SPY 0 DTE at-the-money, 1 contract, real bid / ask.
