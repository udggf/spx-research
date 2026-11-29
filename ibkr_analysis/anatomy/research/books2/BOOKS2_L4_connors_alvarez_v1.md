# BOOKS2 L4 - Connors & Alvarez, *Short Term Trading Strategies That Work*

Source file read: `Short Term Trading Strategies That Work (Larry Connors, Cesar Alvarez).pdf` (144 PDF pages, text layer
extracted with pypdf, every page read; chart figures checked from the embedded page images where the text layer lost the numbers).
Edition: copyright 2009 (Connors Group / TradingMarkets); the research data in the book ends 31 Dec 2007. Cited as "(2008)" per the
request; the book itself carries a 2009 copyright.

Page convention: **book page** is the printed page number; the PDF skips some blank printed pages, so the offset varies:
PDF = book + 6 for chapters 1-9, + 4 for chapter 10, + 2 for chapters 11-14 (+ 3 for book p.115), + 0 for chapter 15.
Both are given as "p.X (PDF Y)".

Every performance number below is the **authors' claim, unverified**. None includes commissions or slippage (the authors say so
in ch.2, p.14). "Points" are S&P 500 index (SPX) points unless SPY points are stated; points from 1995-2007 are not comparable
with percent returns on SPY 2016-2023 and must be converted to percent per trade.

General conventions the book uses (stated or implied by its charts), applied below unless an entry says otherwise:
- **Moving average** = simple moving average of daily closes (the book writes "200-day simple moving average" in ch.8 and ch.12
  #4 and "10-day simple moving average" for the VIX in ch.5). Whether the current bar is included is not stated; TradeStation's
  default (used for all charts) includes today's close.
- **RSI** = Wilder's RSI on closes. The book's formula (p.54) is the generic RS = average up closes / average down closes and
  does not say which averaging; the charts are TradeStation `RSI(Close,2,...)`, which uses Wilder smoothing. Treat Wilder
  smoothing as the default and a simple-average (Cutler) RSI as a sensitivity check.
- **Entry and exit timing** = on the close of the signal day (all strategies say "buy on the close"); exits are tested on the
  close and filled at that close. No stop losses anywhere (see ch.6).
- One position at a time, no pyramiding: not stated, assumed.

---

## Index

| # | Method | Layer | Chapter | Book page (PDF) |
|---|---|---|---|---|
| M01 | Buy 10-day lows, exit on close above 10-day MA | 4 | 2 (Rule 1) | 12-14 (18-20) |
| M02 | Buy 10-day highs (breakouts), exit on close below 10-day MA (negative control) | 4 | 2 (Rule 1) | 11-13 (17-19) |
| M03 | Short 10-day highs, cover on close below 10-day MA | 4 | 2 (Rule 1) | 12-14 (18-20) |
| M04 | Buy after 3 consecutive down closes, hold 5 days | 4 | 3 (Rule 2) | 17-18 (23-24) |
| M05 | Avoid buying after 3 consecutive up closes (5-day forward loses) | 4 | 3 (Rule 2) | 18 (24) |
| M06 | 200-day MA trend filter (long only above it) | 4 | 4 (Rule 3) | 19-25 (25-31) |
| M07 | VIX 5% Rule, buy side (VIX >= 5% above its 10-day MA) | 4 | 5 (Rule 4) | 27-29 (33-35) |
| M08 | VIX 5% Rule, caution side (VIX >= 5% below its 10-day MA: do not buy / lock in / short) | 4 / 8 | 5 (Rule 4) | 28-29 (34-35) |
| M09 | "Stops hurt": no stop losses (percent-stop test table) | 6 | 6 (Rule 5) | 31-34 (37-40) |
| M10 | Hold overnight: close-to-open vs open-to-close | 5 | 7 (Rule 6) | 35-38 (41-44) |
| M11 | Momentum test: close at 10-day high above 200 MA, 5-day hold, plus buying further strength next day | 4 / 5 | 8 | 43-46 (49-52) |
| M12 | Pullback test: close at 10-day low above 200 MA, buy close, 5-day hold | 4 | 8 | 46 (52) |
| M13 | Intraday-drop limit entry: next-day limit 1-10% below prior close | 5 | 8 | 47-48 (53-54) |
| M14 | RSI(2) oversold / overbought forward-return study (and RSI(14) "no edge") | 4 | 9 | 53-58 (59-64) |
| M15 | RSI(2) under 5 on the S&P 500 (index strategy) | 4 / 5 / 8 | 9 | 61-65 (67-71) |
| M16 | Cumulative RSI strategy (sum of last X RSI(2) values below Y), ETFs / indices | 4 / 5 / 8 | 9 | 66-70 (72-76) |
| M17 | Cumulative RSI for individual stocks (below 10) | 4 | 9 | 71 (77) |
| M18 | Double 7's (and Double 5's-10's) | 4 / 5 / 8 | 10 | 75-80 (79-84) |
| M19 | End of month: day-of-month 5-day forward returns (baseline) | 4 | 11 | 83-85 (85-87) |
| M20 | End of month after 1+ or 2+ down closes | 4 | 11 | 86-89 (88-91) |
| M21 | VIX Stretches strategy (VIX >= 5% above 10-day MA for 3+ days) | 4 / 5 / 8 | 12 #1 | 93-95 (95-97) |
| M22 | VIX RSI strategy | 4 / 5 / 8 | 12 #2 | 96-98 (98-100) |
| M23 | TRIN strategy (TRIN > 1.00 three days running) | 4 / 5 / 8 | 12 #3 | 99-103 (101-105) |
| M24 | Cumulative RSI market timing (3-day / 45 version) | 4 / 5 / 8 | 12 #4 | 103-106 (105-108) |
| M25 | S&P Short Strategy (below 200 MA, 4+ up closes, short) | 4 / 5 / 8 | 12 #5 | 106-108 (108-110) |
| M26 | Fixed-time exit (N-day hold) | 8 | 13 | 112, 114 (114, 116) |
| M27 | First up close exit | 8 | 13 | 112 (114) |
| M28 | New-high exit (close at an N-day high, e.g. 7-day) | 8 | 13 (also 2, 10) | 112, 114 (114, 116) |
| M29 | Close above moving average exit (5-day, 10-day) | 8 | 13 | 113-114 (115-116) |
| M30 | RSI(2) exit (close above 65 / 70 / 75) | 8 | 13 | 113-114 (115-116) |
| M31 | Trailing stops (rejected) | 6 / 8 | 13 | 114-115 (116-118) |
| M32 | Pre-decided responses to trading situations (psychology; flatten erroneous positions at once) | 6 | 14 | 117-121 (119-123) |

Chapter 1 (introduction, p.1-7), chapter 14's interview (p.121-138) and chapter 15 (summary of "16 strategies", p.141-144) contain
no new computable rule; chapter 15's list maps onto M01-M32 (its Strategy 6 "hold overnight in times of concern" = M10, Strategy 14
"best exits are close above 5-period MA and RSI exits" = M29/M30, Strategies 15-16 = M32).

---

## Chapter 2 - Rule 1: Buy pullbacks, not breakouts

```
Layer: 4 (setup)
Method name: M01 Buy 10-day lows, exit on close above the 10-day MA
Source: Connors & Alvarez, Short Term Trading Strategies That Work (2008), ch.2 "Rule 1 - Buy Pullbacks, Not Breakouts", p.12-14 (PDF 18-20)
What it claims to identify or do: A short-term pullback (new 10-day low) in a rising long-term market is a mean-reversion buy; the bounce back to the 10-day average captures the snap-back.
Exact rule:
  1. Market = S&P 500 index (daily).
  2. Signal: the market makes a new 10-period low (book does not say closing low vs intraday low; ch.8 uses "closes at a 10-period low" -> use close <= min(close over last 10 days, today included)).
  3. Entry: buy (timing not stated; book convention = on the close of the signal day).
  4. Exit: when the market closes above its 10-period simple moving average; exit on that close.
  5. No stop. No trend filter in this test.
Market / timeframe / period tested by the authors: S&P 500 index, daily, 1 Jan 1995 - 31 Dec 2007.
Inputs needed: daily close (and low, if testing the intraday-low version).
Parameters the authors leave open: closing vs intraday low; entry timing; whether a second 10-day low while in the trade adds; MA type (SMA assumed).
Authors' reported result (authors' claim, unverified): +1048.70 S&P points total; invested 28.81% of the time; 73.5% of trades profitable. (Number of trades not given.)
How it could be measured on SPY daily data 2016-2023: Compute on SPY adjusted close; signal close <= 10-day lowest close; buy at that close; exit first close > SMA10(close). Record % return per trade, win rate, days held, exposure. Choose window variants (closing vs intraday low; entry close vs next open) on 2016-2019, confirm the chosen one on 2020-2023.
Notes: Same skeleton as the ch.6 stop test and ch.8/13 stock tests (which add the 200-day filter). Results in points, not percent. Costs excluded.
```

```
Layer: 4 (setup)
Method name: M02 Buy 10-day highs (breakout), exit on close below the 10-day MA - negative control
Source: Connors & Alvarez (2008), ch.2, p.11-13 (PDF 17-19)
What it claims to identify or do: Shows that buying breakouts (new 10-day highs) in a rising market loses money; used as a "do not do this" rule.
Exact rule: S&P 500 index. Buy every new 10-period high; exit when price closes under its 10-period moving average (a trailing exit). Entry timing not stated (close assumed).
Market / timeframe / period tested by the authors: S&P 500 index, daily, 1 Jan 1995 - 31 Dec 2007 (index rose from 459.27 to above 1450).
Inputs needed: daily close (high, if intraday-high version).
Parameters the authors leave open: closing vs intraday high; entry timing.
Authors' reported result (authors' claim, unverified): lost nearly 100 S&P points over the period; 41.1% of trades profitable.
How it could be measured on SPY daily data 2016-2023: Mirror of M01 with close >= 10-day highest close; exit first close < SMA10. Use as a control: if M01 does not beat M02 on SPY, the pullback premise is not holding.
Notes: Not a tradeable long rule; its mirror is M03.
```

```
Layer: 4 (setup)
Method name: M03 Short new 10-day highs, cover on close below the 10-day MA
Source: Connors & Alvarez (2008), ch.2, p.12-14 (PDF 18-20)
What it claims to identify or do: Selling short into short-term strength earns the opposite of M02.
Exact rule: S&P 500 index. Sell short on a new 10-period high; cover when the market crosses (closes) under its 10-period moving average. Entry timing not stated (close assumed).
Market / timeframe / period tested by the authors: S&P 500 index, daily, 1995-2007.
Inputs needed: daily close.
Parameters the authors leave open: closing vs intraday high; entry timing; no stop.
Authors' reported result (authors' claim, unverified): made almost 100 S&P points; 59% of trades correct.
How it could be measured on SPY daily data 2016-2023: short SPY at close >= 10-day highest close, cover first close < SMA10; % per trade, win rate, max adverse excursion (no stop, so open-ended risk).
Notes: Exit rule for a short is the same "close below 10-MA" used by M02 as a long exit. Authors later (ch.12 #5) restrict shorting to below the 200-day MA; this test had no trend filter.
```

## Chapter 3 - Rule 2: Buy the market after it has dropped

```
Layer: 4 (setup)
Method name: M04 Buy after three consecutive down closes, hold five days
Source: Connors & Alvarez (2008), ch.3 "Rule 2 - Buy the Market After It's Dropped; Not After It's Risen", p.17-18 (PDF 23-24)
What it claims to identify or do: Multi-day declines are followed by above-average short-term gains.
Exact rule: S&P 500 index. Signal: three consecutive down closes (close < prior close on each of 3 days). Measure the change over the next five trading days (entry on the signal close implied; exit close 5 trading days later).
Market / timeframe / period tested by the authors: S&P 500 index, daily, 1995-2007.
Inputs needed: daily close.
Parameters the authors leave open: whether "three days" means exactly 3 or 3 or more; treatment of unchanged closes; entry timing.
Authors' reported result (authors' claim, unverified): average 5-day gain after 3 down days was more than 4 times the average weekly gain. No trade count or absolute numbers.
How it could be measured on SPY daily data 2016-2023: flag days where SPY closed down 3 days running (also >= 3 variant); forward 5-day close-to-close return vs the unconditional 5-day return; bootstrap or t-test the difference; add the 200-day filter as a variant.
Notes: Descriptive statistic, not a full strategy. Echoes How Markets Really Work (Connors 2004).
```

```
Layer: 4 (setup)
Method name: M05 Do not buy after three consecutive up closes
Source: Connors & Alvarez (2008), ch.3, p.18 (PDF 24)
What it claims to identify or do: After three up days the market has on average lost money over the next week; avoid new longs (or consider shorts).
Exact rule: S&P 500 index; three consecutive up closes (close > prior close each day); 5-trading-day forward return from that close.
Market / timeframe / period tested by the authors: S&P 500, 1995-2007.
Inputs needed: daily close.
Parameters the authors leave open: exactly 3 vs 3+; ties.
Authors' reported result (authors' claim, unverified): average 5-day forward return negative ("lost money"). No numbers given.
How it could be measured on SPY daily data 2016-2023: same as M04 with up closes; compare with unconditional 5-day return.
Notes: The short-side version with a trend filter is M25 (4+ up days below the 200-day MA).
```

## Chapter 4 - Rule 3: Buy above the 200-day moving average

```
Layer: 4 (setup)
Method name: M06 200-day moving average trend filter
Source: Connors & Alvarez (2008), ch.4 "Rule 3 - Buy Stocks Above Their 200-day Moving Average, Not Below", p.19-25 (PDF 25-31); Figure 4.1 p.20
What it claims to identify or do: Long trades work better when price is above its 200-day MA; most catastrophic declines happen below it. Used as the first rule of almost every long strategy in the book; its mirror (below the 200-day) gates the short strategy (M25).
Exact rule: Long setups are allowed only when close > SMA200(close). Below the 200-day MA: no new longs (shorts only, per ch.12 #5).
Market / timeframe / period tested by the authors: US stocks (over 8 million trades), 1995-2007; 5-day forward behaviour.
Inputs needed: daily close, 200 days of history.
Parameters the authors leave open: price vs index vs SPY for the filter (ch.12 says SPY or SPX give basically the same results); whether today's close is in the average.
Authors' reported result (authors' claim, unverified): average 5-day gain +0.25% when above the 200-day MA vs +0.18% when below (Figure 4.1). Chart examples (Bear Stearns, Washington Mutual, United Airlines, Citigroup, Countrywide) are anecdotes, no statistics.
How it could be measured on SPY daily data 2016-2023: split all SPY days (and all signals of each strategy) by close > SMA200; compare 5-day forward returns; for each strategy, run with and without the filter. Needs SPY from 2015 to seed the 200-day average.
Notes: Authors admit "not fool-proof". On SPY 2016-2023 the market was below its 200-day MA in late 2018, Mar-Jun 2020 and most of 2022 - that is where the filter matters.
```

## Chapter 5 - Rule 4: Use the VIX

```
Layer: 4 (setup)
Method name: M07 VIX 5% Rule - buy side
Source: Connors & Alvarez (2008), ch.5 "Rule 4 - Use the VIX to Your Advantage", p.27-29 (PDF 33-35)
What it claims to identify or do: VIX well above its own recent average = fear = oversold market; buying then beats the average week.
Exact rule: Condition: VIX close >= 1.05 x SMA10(VIX close). Then the S&P 500 return over the next 5 trading days is measured (buy on the close implied, exit 5 trading days later). Authors insist the VIX must be read relative to its 10-day average, never as a fixed level.
Market / timeframe / period tested by the authors: S&P 500 vs CBOE VIX, daily, 1995-2007.
Inputs needed: VIX daily close; S&P/SPY daily close.
Parameters the authors leave open: whether the 10-day average includes today; holding period beyond 5 days; whether a trend filter applies (none here).
Authors' reported result (authors' claim, unverified): S&P 500 returns more than 2-to-1 versus the average weekly return of all weeks. No trade counts.
How it could be measured on SPY daily data 2016-2023: flag days with VIX >= 5% above SMA10; SPY 5-day forward close-to-close return vs unconditional; also as an entry filter for M15/M16/M18.
Notes: Developed into M21 (3+ days above) in ch.12. Static VIX levels (e.g. buy above 30, short below 20) are explicitly rejected in ch.12 p.91-92.
```

```
Layer: 4 (setup) / 8 (exit)
Method name: M08 VIX 5% Rule - caution side
Source: Connors & Alvarez (2008), ch.5, p.28-29 (PDF 34-35)
What it claims to identify or do: VIX well below its 10-day average = complacency; do not buy, lock in gains, or short.
Exact rule: Condition: VIX close <= 0.95 x SMA10(VIX close). Action: no new long entries; take profits on existing longs; aggressive traders may short. Measured over the next 5 trading days.
Market / timeframe / period tested by the authors: S&P 500 / VIX, 1995-2007.
Inputs needed: VIX daily close, SPY close.
Parameters the authors leave open: what "lock in gains" means operationally (exit on close of the condition day assumed); short exit rule not given.
Authors' reported result (authors' claim, unverified): the S&P 500 "lost" money on a net basis over the 5 trading days after these days, despite rising over 200% since 1995. No numbers.
How it could be measured on SPY daily data 2016-2023: SPY 5-day forward return on these days vs unconditional; as an exit overlay (close an open long when the condition appears) compare with each strategy's own exit.
Notes: In 2017 the VIX sat far below long averages for months; the 10-day relative definition still fires often - expect many signals.
```

## Chapter 6 - Rule 5: Stops hurt

```
Layer: 6 (risk)
Method name: M09 No stop losses ("stops hurt")
Source: Connors & Alvarez (2008), ch.6 "Rule 5 - Stops Hurt", p.31-34 (PDF 37-40); table p.32, Figure 6.1 p.33
What it claims to identify or do: For stocks and equity indices traded with mean-reversion entries, any fixed percent stop lowered average profit per trade; the tighter, the worse. The authors dropped stops from 2005 on (they still allow them for psychological comfort and say futures/options/forex were not tested).
Exact rule (the test): Stock above its 200-day MA closes at a 10-day low -> buy (on the close). Exit on a close above its 10-day MA, or when a stop x% below the entry price is hit.
Market / timeframe / period tested by the authors: US stocks, 1995-2007 (implied by "standard" period).
Inputs needed: daily OHLC (stop is touched intraday - fill price convention not stated).
Parameters the authors leave open: stop fill price (stop level vs open on a gap); re-entry rules after a stop (more trades with tight stops implies re-entry was allowed).
Authors' reported result (authors' claim, unverified) - stop % : trades / average P&L per trade / average bars held / % winners:
  none: 236,237 / +0.58% / 7.74 / 69.81%
  1%:   394,480 / +0.19% / 2.89 / 26.89%
  3%:   321,824 / +0.20% / 4.11 / 47.31%
  5%:   286,991 / +0.20% / 5.01 / 57.54%
  7%:   268,410 / +0.22% / 5.65 / 62.72%
  10%:  253,863 / +0.27% / 6.31 / 66.55%
  20%:  239,605 / +0.39% / 7.26 / 69.35%
  50%:  236,337 / +0.56% / 7.70 / 69.81%
How it could be measured on SPY daily data 2016-2023: run every chosen entry (M01, M15, M16, M18, M21-M24) with no stop and with 1/2/3/5/10% stops (fill at stop or at open if gapped through); compare average % per trade, win rate, worst trade, max drawdown. Note per-trade average is the authors' metric; also report total return and drawdown, since stops may lower average but cap tail losses (e.g. Feb-Mar 2020).
Notes: Average-per-trade comparisons with different trade counts are not like-for-like. Repeated in ch.13 for trailing stops (M31).
```

## Chapter 7 - Rule 6: Hold overnight

```
Layer: 5 (trade plan)
Method name: M10 Hold positions overnight (close-to-open vs open-to-close)
Source: Connors & Alvarez (2008), ch.7 "Rule 6 - It Pays to Hold Positions Overnight", p.35-38 (PDF 41-44); Figures 7.1, 7.2
What it claims to identify or do: All of the index's gain came from the overnight session; the intraday session lost money. Holding through the close is rewarded; day-trading the long side is not.
Exact rule: Overnight = buy SPY at the close, sell at the next day's open, every day. Day = buy SPY at the open, sell at the same day's close, every day. Sum points.
Market / timeframe / period tested by the authors: SPY 1995-2007; QQQQ 1999-2007.
Inputs needed: daily open and close.
Parameters the authors leave open: dividends (SPY ex-dividend gaps fall in the overnight leg); costs.
Authors' reported result (authors' claim, unverified): SPY overnight +171.40 points, intraday -70.88 points (1995-2007). QQQQ overnight +99.44 points, intraday -58.33 points (1999-2007).
How it could be measured on SPY daily data 2016-2023: sum and average of log(open_t / close_t-1) vs log(close_t / open_t) on unadjusted SPY; separate dividend gaps; yearly split. Use as the timing convention check: the book's strategies enter at the close and so earn the overnight leg.
Notes: Consistent with the project's finding that intraday setups fail on SPY. Not a stand-alone strategy; supports close entries.
```

## Chapter 8 - Trading with intraday drops

```
Layer: 4 (setup) / 5 (trade plan)
Method name: M11 Momentum test: 10-day closing high above the 200-day MA, and buying further strength next day (negative control)
Source: Connors & Alvarez (2008), ch.8 "Trading with Intra-day Drops", Test 1, p.43-46 (PDF 49-52)
What it claims to identify or do: Buying strong stocks has almost no edge, and buying them on further intraday strength loses money.
Exact rule:
  1. Stock closes at a 10-period high and is above its 200-day SMA.
  2. Average volume over the past 100 days >= 250,000 shares; price > $5.
  3a. Baseline: buy on the close, exit on the close 5 trading days later.
  3b. Variant: next day place a buy limit at prior close x (1 + k), k = 1%, 3%, 5%, 7%, 10%; filled if the next day's high reaches it; exit 5 trading days later (on the close).
Market / timeframe / period tested by the authors: US stocks, 1995-2007.
Inputs needed: daily OHLCV.
Parameters the authors leave open: the 5-day exit count for limit entries starts from the fill day (assumed); fill price when the stock opens above the limit (fill at open vs at limit not stated).
Authors' reported result (authors' claim, unverified) - entry : trades / % correct / average per trade (5 days):
  close: 1,264,571 / 50% / +0.06%
  limit +1%: 597,063 / 49% / +0.02%
  limit +3%: 201,156 / 47% / -0.18%
  limit +5%: 87,606 / 45% / -0.42%
  limit +7%: 44,131 / 43% / -0.62% (text says -0.65%)
  limit +10%: 18,784 / 42% / -0.90%
How it could be measured on SPY daily data 2016-2023: SPY close at 10-day high above SMA200; 5-day forward return; next-day "buy stop" at +0.25/0.5/1% (SPY rarely moves 3%+ intraday). Control for M12/M13.
Notes: Text/table mismatch at +7% (-0.62 vs -0.65). Stock universe filters irrelevant for SPY.
```

```
Layer: 4 (setup)
Method name: M12 Pullback test: 10-day closing low above the 200-day MA, buy close, hold 5 days
Source: Connors & Alvarez (2008), ch.8, Test 2 baseline, p.46 (PDF 52)
What it claims to identify or do: Buying a short-term low inside a long-term uptrend has a clear 5-day edge, ten times the momentum case.
Exact rule: Stock closes at a 10-period low (close = lowest close of last 10 days) and is above its 200-day SMA; average 100-day volume >= 250,000 shares; price > $5. Buy on the close. Exit on the close 5 trading days later.
Market / timeframe / period tested by the authors: US stocks, 1995-2007.
Inputs needed: daily close, volume.
Parameters the authors leave open: none material besides closing-low definition.
Authors' reported result (authors' claim, unverified): 661,570 trades; 54% correct; +0.61% average per trade (vs +0.06% for 10-day highs).
How it could be measured on SPY daily data 2016-2023: SPY close <= min of last 10 closes and close > SMA200; buy close, exit close after 5 trading days; compare with M01 (exit on 10-MA) and with exits M26-M30.
Notes: Same setup as M09 and the ch.13 exit table.
```

```
Layer: 5 (trade plan)
Method name: M13 Intraday-drop limit entry (buy the next day on a limit below the prior close)
Source: Connors & Alvarez (2008), ch.8, Test 2 limit variants, p.47-48 (PDF 53-54); ch.13 table uses the 5% version
What it claims to identify or do: After a pullback setup, waiting for a further intraday drop before buying increases the edge; the deeper the drop, the bigger the edge.
Exact rule: Setup M12 (10-day closing low, above 200-day SMA, volume/price filters). Next trading day place a buy limit at prior close x (1 - k), k = 1%, 3%, 5%, 7%, 10%. Filled if the day's low <= limit (fill at the limit, or at the open if it opens below - not stated). Exit on the close 5 trading days later. Order valid for that one day only (implied).
Market / timeframe / period tested by the authors: US stocks, 1995-2007.
Inputs needed: daily OHLC.
Parameters the authors leave open: fill price on a gap below the limit; day count start; k for an index (stock values far too large for SPY).
Authors' reported result (authors' claim, unverified) - limit below prior close : trades / % correct / average per trade (5 days):
  -1%: 342,091 / 55% / +0.62%
  -3%: 134,436 / 57% / +1.17%
  -5%: 63,154 / 59% / +1.97%
  -7%: 33,831 / 62% / +2.95%
  -10%: 14,939 / 63% / +4.35% (text says 4.33%; text also says these were higher 63% of the time)
How it could be measured on SPY daily data 2016-2023: after a SPY setup day (M12, M15, M16, M18), next-day buy limit at close x (1 - k) with k in {0.25, 0.5, 0.75, 1.0}%; fill if low <= limit, fill price = min(open, limit); exits per M26-M30. Compare fill rate and average return per filled trade against buying the setup close; count missed trades.
Notes: The book's 5%-limit entry is the base of the ch.13 exit table (M26-M30). Fill-at-limit on daily bars is optimistic (adverse selection).
```

## Chapter 9 - The 2-period RSI

```
Layer: 4 (setup)
Method name: M14 RSI(2) oversold / overbought forward-return study (RSI(14) rejected)
Source: Connors & Alvarez (2008), ch.9 "The 2-period RSI", p.53-58 (PDF 59-64); Table 9.1 p.55; Figure 9.1 p.58
What it claims to identify or do: Extreme 2-period RSI readings predict 1-day to 1-week returns: the lower the RSI(2), the better the forward return; the higher, the worse. The standard 14-period RSI showed no edge (no numbers given).
Exact rule: Universe = stocks above their 200-day MA. RSI(2) on daily closes (Wilder, see conventions). Buckets: RSI(2) < 10, < 5, < 2, < 1 (oversold); > 90, > 95, > 98, > 99 (overbought). Forward return from the signal close over 1, 2 and 5 trading days.
Market / timeframe / period tested by the authors: US stocks above the 200-day MA, 1 Jan 1995 - 31 Dec 2007 (over 8 million trades).
Inputs needed: daily close.
Parameters the authors leave open: RSI smoothing; whether the 1-day return is close-to-close from the signal close.
Authors' reported result (authors' claim, unverified) - average return 1 day / 2 days / 1 week:
  benchmark (all stocks above 200 MA): 0.05% / 0.10% / 0.25%
  RSI(2) < 10: +0.07% / +0.21% / +0.49%
  RSI(2) < 5:  +0.13% / +0.13% / +0.62%
  RSI(2) < 2:  +0.21% / +0.47% / +0.79%
  RSI(2) < 1:  +0.25% / +0.56% / +0.93%
  RSI(2) > 90: 1 day not given / 0.00% / -0.07%
  RSI(2) > 95: 1 day not given / -0.03% / -0.07%
  RSI(2) > 98: -0.04% / -0.14% / -0.19%
  RSI(2) > 99: -0.09% / -0.23% / -0.29%
How it could be measured on SPY daily data 2016-2023: compute RSI(2) and RSI(14) on SPY; for each bucket (fewer cut-offs for one series, e.g. < 5, < 10, < 20, > 90, > 95) report 1/2/5-day forward returns vs unconditional, conditioned on close > SMA200; sign test / bootstrap.
Notes: The "< 5" 2-day figure (+0.13%) breaks the monotone pattern the authors claim; probably a typo. Authors add that results improve further with next-day pullback entries (M13) and with the vendor's "PowerRatings" (proprietary, not testable). Universe numbers are stocks, not SPY.
```

```
Layer: 4 (setup) / 5 (trade plan) / 8 (exit)
Method name: M15 RSI(2) under 5 on the S&P 500
Source: Connors & Alvarez (2008), ch.9, p.61-65 (PDF 67-71); 2007 examples p.62-65
What it claims to identify or do: Short, sharp sell-offs inside an uptrend (index RSI(2) < 5) reliably bounce within days.
Exact rule:
  1. S&P 500 index close > its 200-day SMA.
  2. RSI(2) of the S&P 500 closes below 5.
  3. Buy on that close.
  4. Exit on the first close above the 5-period SMA (exit at that close). No stop.
Market / timeframe / period tested by the authors: S&P 500 index (for SPY and e-mini traders), daily, 1995-2007.
Inputs needed: daily close.
Parameters the authors leave open: RSI smoothing; whether a new signal while in a trade is ignored (assumed); whether the 200-day test is on the index or SPY.
Authors' reported result (authors' claim, unverified): 49 signals; 83.6% correct; 522.92 S&P points total; average hold three trading days. 2007 examples: 7 Jun-13 Jun 2007 +1.67% (24.95 points), 27 Jul-2 Aug 2007 +0.91% (13.25), 19 Oct-25 Oct 2007 +0.92% (13.77).
How it could be measured on SPY daily data 2016-2023: SPY (or SPX) close > SMA200 and RSI2 < 5 -> buy close; exit first close > SMA5. Report trades, win rate, average %, days held, exposure, worst trade, by year. Sweep threshold {2, 5, 10} and exit {SMA5, RSI2>65/70} on 2016-2019 only. Expect few trades (authors: about 4 a year).
Notes: The three 2007 example trades let you check an implementation on SPX. Same exit as M25 (mirrored).
```

```
Layer: 4 (setup) / 5 (trade plan) / 8 (exit)
Method name: M16 Cumulative RSI strategy (indices / ETFs)
Source: Connors & Alvarez (2008), ch.9 "The Cumulative RSIs Strategy", p.66-70 (PDF 72-76)
What it claims to identify or do: Several consecutive low RSI(2) readings (a running sum) flag a washed-out market more robustly than one reading; the authors call it robust across indices, ETFs, world indices and stocks, entry thresholds and exits.
Exact rule:
  1. Security close > its 200-day SMA.
  2. Compute RSI(2) on daily closes.
  3. CumRSI = sum of the last X daily RSI(2) values (X = 2: today + yesterday).
  4. Buy on the close if CumRSI < Y.
  5. Exit when RSI(2) closes above 65 (exit on that close); any exit from ch.13 may be used instead.
  Tested: X = 2, Y = 35; X = 2, Y = 50; other indices/ETFs X = 2, Y = 40.
Market / timeframe / period tested by the authors: SPY from inception (mid/late Jan 1993) to 31 Dec 2007 (almost 15 years); other US indices, a basket of US ETFs, over a dozen world indices (some from the 1980s).
Inputs needed: daily close.
Parameters the authors leave open: X and Y (results "for different numbers"); RSI smoothing; exit choice.
Authors' reported result (authors' claim, unverified):
  SPY X=2, Y=35: 50 signals; 88% correct; 65.53 SPY points; +1.26% average per trade; 3.7 trading days average hold.
  SPY X=2, Y=50: 105 signals; 85.47% correct; 105.95 SPY points; +1.05% average per trade; 3.57 days average hold; captured about all SPY gains of 15 years while in the market under 20% of the time.
  Other indices / ETFs with X=2, Y=40: majority correct better than 75% of the time (no other numbers).
How it could be measured on SPY daily data 2016-2023: SPY close > SMA200; buy close when RSI2_t + RSI2_t-1 < Y; exit first close with RSI2 > 65. Grid Y in {35, 40, 50}, X in {2, 3} and exits {RSI2>65/70/75, close>SMA5} on 2016-2019; freeze; confirm on 2020-2023.
Notes: This is the one rule in the book tested directly on SPY with % per trade. M24 is a variant (3-day / 45).
```

```
Layer: 4 (setup)
Method name: M17 Cumulative RSI for individual stocks (below 10)
Source: Connors & Alvarez (2008), ch.9, p.71 (PDF 77)
What it claims to identify or do: Stocks carry company risk (can go to zero), so they need a much lower cumulative RSI than indices.
Exact rule: Stock: CumRSI < 10 (X not stated; X = 2 presumed from context), average daily volume >= 250,000 shares, price > $5 (200-day rule from M16 presumably); exit when RSI(2) closes above 65.
Market / timeframe / period tested by the authors: US stocks, 1995-2007.
Inputs needed: daily close, volume.
Parameters the authors leave open: X; whether the 200-day filter applies.
Authors' reported result (authors' claim, unverified): 77,068 trades; 69% profitable; average gain nearly four times the average gain of all stocks over the same holding period.
How it could be measured on SPY daily data 2016-2023: not applicable to SPY directly; on SPY CumRSI < 10 would be a very rare extreme-washout variant of M16 (include Y = 10-20 in the sweep only as a sensitivity check).
Notes: Stock-specific; recorded for completeness.
```

## Chapter 10 - Double 7's

```
Layer: 4 (setup) / 5 (trade plan) / 8 (exit)
Method name: M18 Double 7's (and Double 5's to Double 10's)
Source: Connors & Alvarez (2008), ch.10 "Double 7's Strategy", p.75-80 (PDF 79-84)
What it claims to identify or do: A three-rule pullback system: buy a 7-day closing low in an uptrend, sell a 7-day closing high.
Exact rule:
  1. SPY close > its 200-day SMA.
  2. If SPY closes at a 7-day low (close <= lowest close of the last 7 days, today included), buy on the close.
  3. If SPY closes at a 7-day high (close >= highest close of the last 7 days), sell the long on the close.
  No stop; the 200-day condition is an entry condition only (no exit if it breaks).
  Variants: N = 5, 6, 8, 9, 10 for both the low and the high ("Double 5's" etc.).
Market / timeframe / period tested by the authors: SPY from 29 Jan 1993 (inception) to end-2007; QQQQ from 10 Mar 1999; FXI from 8 Oct 2004; EWZ from 14 Jul 2000; all through end-2007.
Inputs needed: daily close.
Parameters the authors leave open: N (5-10 said to "hold up well"); closing vs intraday extremes (charts label them "7-day closing low/high", so closes).
Authors' reported result (authors' claim, unverified) - symbol: trades / average % P&L / % correct / net points:
  SPY: 153 / +0.85% / 80.4% / 122.36 (captured all SPY gains since 1993, in the market less than 25% of the time)
  QQQQ: 68 / +0.93% / 79.4% / 31.30
  FXI: 26 / +1.41% / 76.9% / 33.20
  EWZ: 63 / +1.82% / 81.0% / 52.75
  Double 5's-10's and most equity ETFs (as of 2008): "hold up well", no numbers.
How it could be measured on SPY daily data 2016-2023: as stated on SPY adjusted closes; sweep N in {5, 6, 7, 8, 10} (entry and exit N equal, plus unequal pairs as a sensitivity) on 2016-2019; freeze; confirm 2020-2023. Report trades, win rate, average %, worst trade, exposure, max drawdown (open-ended because no stop - check Feb-Mar 2020).
Notes: The exit is the "new high exit" (M28). Authors stress few rules ("If brief, good").
```

## Chapter 11 - End of the month

```
Layer: 4 (setup)
Method name: M19 End-of-month seasonality (day-of-month 5-day forward returns, baseline)
Source: Connors & Alvarez (2008), ch.11 "The End of the Month Strategy", Table 1, p.83-85 (PDF 85-87)
What it claims to identify or do: Stocks rise more in the five trading days that start on the last week of the month (fund inflows), and lose on average when bought on days 3-8 of the month.
Exact rule: Universe = stocks above their 200-day MA with average daily volume >= 250,000 shares. For each calendar day of the month d (1-31), buy every such stock on the close of that day and hold 5 trading days (exit on the 5th close).
Market / timeframe / period tested by the authors: US stocks, Jan 1995 - Dec 2007 (5,219,667 trades).
Inputs needed: daily close, calendar date.
Parameters the authors leave open: calendar day vs trading-day-of-month (the table is by calendar day 1-31; weekends have no entries); which days to trade (the authors bold days whose gain is at least double the 0.25% average: days 1, 24-30).
Authors' reported result (authors' claim, unverified) - day: average 5-day gain / % higher (trade counts 102,070-179,729 per day):
  1: 0.57% / 52.67   2: 0.15 / 49.92   3: -0.04 / 48.44   4: -0.28 / 44.87   5: -0.31 / 47.09
  6: -0.26 / 46.55   7: -0.29 / 47.82   8: -0.18 / 48.98   9: 0.34 / 53.54   10: 0.19 / 53.18
  11: 0.21 / 51.47   12: 0.04 / 48.71   13: 0.15 / 51.20   14: 0.25 / 51.03   15: 0.27 / 50.14
  16: 0.08 / 48.65   17: -0.08 / 47.89  18: 0.14 / 49.67   19: 0.21 / 51.48   20: 0.04 / 49.74
  21: 0.02 / 49.20   22: 0.36 / 52.17   23: 0.45 / 53.61   24: 0.84 / 57.94   25: 1.23 / 61.03
  26: 0.81 / 57.32   27: 0.79 / 57.56   28: 0.69 / 56.52   29: 0.69 / 56.83   30: 0.79 / 56.05
  31: 0.18 / 49.51   all days: 0.25 / 51.60
How it could be measured on SPY daily data 2016-2023: SPY bought on the close of calendar day d (or the first trading day on/after d), held 5 trading days; average by d and by trading-day-before-month-end (TDM -5 ... +3); candidate rule: buy close of the first trading day with calendar day >= 23 (or 24/25), sell close 5 trading days later; optional 200-day filter.
Notes: Stocks, not an index; equal weighting of stocks differs from SPY. Turn-of-month effect is widely published since 2008 (decay risk).
```

```
Layer: 4 (setup)
Method name: M20 End of month after one or two down closes
Source: Connors & Alvarez (2008), ch.11, Tables 2 and 3, p.86-89 (PDF 88-91)
What it claims to identify or do: Stocks that fell into the month-end window gain even more over the next five days; fund managers buy cheap near month-end.
Exact rule: As M19 plus: Table 2 - the stock closed down the previous day ("one or more down closes": close < prior close on the entry day or the day before - wording "drops the previous day" is ambiguous); Table 3 - two or more consecutive down closes. Buy on the close of calendar day d, exit 5 trading days later.
Market / timeframe / period tested by the authors: US stocks above 200-day MA, volume >= 250,000, 1995-2007.
Inputs needed: daily close, calendar date.
Parameters the authors leave open: whether the "down close" is the entry day itself (most likely: the stock is down on the day it is bought) or the prior day.
Authors' reported result (authors' claim, unverified) - day: average 5-day gain / % winners:
  Table 2 (1+ down closes; 2,348,182 trades; all days 0.32% / 52.49%):
  1: 0.58 / 53.39  2: -0.05 / 49.14  3: -0.06 / 49.08  4: -0.22 / 45.45  5: -0.31 / 47.38  6: -0.27 / 46.31
  7: -0.19 / 49.16  8: -0.21 / 48.33  9: 0.41 / 54.86  10: 0.02 / 52.94  11: 0.25 / 52.53  12: 0.17 / 50.11
  13: 0.06 / 50.91  14: 0.26 / 51.09  15: 0.38 / 51.04  16: 0.19 / 49.92  17: 0.04 / 49.43  18: 0.20 / 50.82
  19: 0.40 / 53.35  20: 0.22 / 51.13  21: 0.13 / 50.87  22: 0.52 / 54.10  23: UNREADABLE (garbled scan)
  24: 0.89 / 58.34  25: 1.42 / 62.77  26: 0.99 / 58.76  27: 0.94 / 58.78  28: 0.82 / 58.08  29: 0.55 / 56.13
  30: 1.18 / 59.52  31: 0.68 / 52.23
  Table 3 (2+ down closes; 1,042,506 trades; all days 0.47% / 53.62%):
  1: 0.93 / 55.89  2: 0.23 / 51.90  3: -0.25 / 47.55  4: -0.09 / 46.72  5: -0.08 / 49.24  6: -0.37 / 45.40
  7: 0.06 / 51.48  8: -0.01 / 50.62  9: 0.40 / 54.16  10: 0.29 / 54.55  11: 0.09 / 51.73  12: 0.29 / 51.43
  13: 0.20 / 51.75  14: 0.33 / 51.49  15: 0.58 / 52.40  16: 0.34 / 50.51  17: 0.28 / 50.79  18: 0.50 / 54.07
  19: 0.57 / 54.84  20: 0.36 / 52.10  21: 0.33 / 51.65  22: 0.77 / 55.58  23: 0.81 / 56.55  24: 1.09 / 59.65
  25: 1.53 / 63.53  26: 1.22 / 60.65  27: 1.11 / 59.63  28: 0.97 / 59.00  29: 0.63 / 56.66  30: 1.24 / 59.16
  31: 1.16 / 54.11
How it could be measured on SPY daily data 2016-2023: on the M19 window (e.g. calendar day >= 23 or last 5-6 trading days), require SPY close < prior close (and 2 down closes) on the entry day; buy close, hold 5 trading days; compare with M19 and unconditional.
Notes: Day-23 row of Table 2 is illegible in the PDF text layer. The sentence after Table 3 (p.89) is partly garbled; it lists further ideas (short selling, pairs trading, intraday drops, PowerRatings) without rules.
```

## Chapter 12 - Five strategies to time the market

All five: 1995-2007, signals on SPY or SPX (the authors say SPY and SPX give basically the same results), results in SPX points.

```
Layer: 4 (setup) / 5 (trade plan) / 8 (exit)
Method name: M21 VIX Stretches strategy
Source: Connors & Alvarez (2008), ch.12 #1 "VIX Stretches Strategy", p.93-95 (PDF 95-97)
What it claims to identify or do: The longer and further the VIX stays above its 10-day average, the likelier a rally.
Exact rule:
  1. SPY (or SPX) close > its 200-day SMA.
  2. VIX close >= 1.05 x SMA10(VIX close) on each of the last 3 or more consecutive days (today included).
  3. Buy on the close.
  4. Exit when SPY's RSI(2) closes above 65 ("65 or more").
Market / timeframe / period tested by the authors: SPY/SPX + VIX, daily, 1995-2007.
Inputs needed: VIX daily close; SPY daily close.
Parameters the authors leave open: stretch size and number of days (authors invite variation); re-entry while the condition persists (one position assumed: first day the condition is met).
Authors' reported result (authors' claim, unverified): 33 trades; 84.85% correct; 363.90 SPX points; average hold under five days.
How it could be measured on SPY daily data 2016-2023: as stated; sweep stretch {3, 5, 7, 10}% and days {2, 3, 4} on 2016-2019; freeze; confirm. Expect a handful of trades per year.
Notes: Extension of M07. Exit "above 65" vs "65 or more" - use > 65 (difference negligible).
```

```
Layer: 4 (setup) / 5 (trade plan) / 8 (exit)
Method name: M22 VIX RSI strategy
Source: Connors & Alvarez (2008), ch.12 #2 "VIX RSI Strategy", p.96-98 (PDF 98-100)
What it claims to identify or do: An overstretched VIX (RSI(2) of VIX high, gap-up open) with an oversold SPY marks panic that reverses.
Exact rule:
  1. SPY close > its 200-day SMA.
  2. RSI(2) of the VIX (on VIX closes) > 90.
  3. Today's VIX open > yesterday's VIX close.
  4. RSI(2) of SPY < 30.
  5. Buy SPY on the close.
  6. Exit when SPY's RSI(2) closes above 65.
Market / timeframe / period tested by the authors: SPY / VIX, daily, 1995-2007.
Inputs needed: VIX daily open and close; SPY daily close.
Parameters the authors leave open: RSI smoothing; thresholds (90, 30, 65) are given, not optimised in the text.
Authors' reported result (authors' claim, unverified): 92 trades; 79.35% correct; 879.46 SPX points; average hold under five days.
How it could be measured on SPY daily data 2016-2023: as stated with CBOE VIX OHLC (VIX open is the 9:30 calculated value; check data source consistency). Sweep VIX RSI {85, 90, 95} and SPY RSI {20, 30, 40} on 2016-2019 only.
Notes: The richest signal count among the timing rules (about 7 a year in 1995-2007).
```

```
Layer: 4 (setup) / 5 (trade plan) / 8 (exit)
Method name: M23 TRIN strategy
Source: Connors & Alvarez (2008), ch.12 #3 "The TRIN", p.99-103 (PDF 101-105)
What it claims to identify or do: Persistent selling pressure in NYSE breadth (TRIN above 1 three days running) in an uptrend precedes rallies. The TRIN alone is not to be used daily as a stand-alone indicator.
Exact rule:
  TRIN (Arms Index) = (NYSE advancing issues / declining issues) / (NYSE advancing volume / declining volume); daily close value.
  1. SPY close > its 200-day SMA.
  2. RSI(2) of the market (SPY) < 50.
  3. TRIN closes above 1.00 on each of the last three consecutive days.
  4. Buy on the close when 1-3 hold.
  5. Exit on the close when SPY's RSI(2) > 65.
Market / timeframe / period tested by the authors: SPY/SPX + NYSE TRIN, daily, 1995-2007.
Inputs needed: daily NYSE TRIN close (or NYSE advancing/declining issues and volumes); SPY close.
Parameters the authors leave open: "the market" for rule 2 (SPY assumed); TRIN source.
Authors' reported result (authors' claim, unverified): 90 trades; 558.30 S&P points; 75.56% correct; average hold under four trading days; profitable every year except 2002 (-5.11 S&P points); over 40 SPX points gained 2000-2002 because the 200-day rule kept it mostly in cash.
How it could be measured on SPY daily data 2016-2023: needs a daily NYSE TRIN series 2015-2023 (e.g. ^TRIN / $TRIN from a vendor, or compute from NYSE breadth data); then as stated.
Notes: Data availability is the main obstacle; TRIN definitions differ between vendors (NYSE composite vs NYSE-listed only).
```

```
Layer: 4 (setup) / 5 (trade plan) / 8 (exit)
Method name: M24 Cumulative RSI market timing (3-day / 45 version)
Source: Connors & Alvarez (2008), ch.12 #4 "One More Market Timing Strategy with Cumulative RSIs", p.103-106 (PDF 105-108)
What it claims to identify or do: Several days of low RSI above the 200-day average mark a washed-out market.
Exact rule (as printed, with an internal conflict):
  1. SPY close > its 200-day SMA.
  2. Printed rule: "sum of the past 2 days' 3-period RSI below 45" -> buy on the close. Surrounding text and the chart caption: "3-day cumulative RSI under 45" (i.e. sum of the last 3 days of RSI(2) < 45).
  3. Exit when the 2-period RSI (of SPY) closes above 65.
Market / timeframe / period tested by the authors: SPX/SPY, 1995-2007.
Inputs needed: daily close.
Parameters the authors leave open: which reading of rule 2 is correct (2 x RSI(3) or 3 x RSI(2)).
Authors' reported result (authors' claim, unverified): 78 trades; 79.49% correct; 779.51 S&P points; average hold under five days.
How it could be measured on SPY daily data 2016-2023: run both readings: (a) RSI2_t + RSI2_t-1 + RSI2_t-2 < 45; (b) RSI3_t + RSI3_t-1 < 45; same exit. Pick one on 2016-2019 only.
Notes: Variant of M16. The text/rule conflict is the book's, not an extraction error.
```

```
Layer: 4 (setup) / 5 (trade plan) / 8 (exit)
Method name: M25 S&P Short Strategy
Source: Connors & Alvarez (2008), ch.12 #5 "Trading on the Short Side", p.106-108 (PDF 108-110)
What it claims to identify or do: In a downtrend (below the 200-day MA), a run of up days is a mean-reversion short.
Exact rule:
  1. SPY (or SPX) close < its 200-day SMA.
  2. The market has closed up 4 or more days in a row (close > prior close on each of the last >= 4 days).
  3. Sell short on the close.
  4. Cover when SPY closes under its 5-period SMA (on that close).
Market / timeframe / period tested by the authors: SPY/SPX, 1995-2007.
Inputs needed: daily close.
Parameters the authors leave open: no stop; signal again on a 5th up day while short (ignore, assumed).
Authors' reported result (authors' claim, unverified): 16 trades; 68.75% correct; 169.91 S&P points; average hold under five days.
How it could be measured on SPY daily data 2016-2023: as stated; signals only in sub-200-day periods (late 2018, 2020, 2022) - sample will be tiny; include borrow cost/dividend on short.
Notes: Mirror of M15 (exit on close crossing the 5-period SMA).
```

## Chapter 13 - Exit strategies

Common test for M26-M30 (book p.114, PDF 116): stocks above their 200-day MA, close at a 10-day low, entry next day on a 5% limit below the prior close (M13), 1995-2007, 63,101 trades in every row. Results (authors' claim, unverified) - exit: average % P&L / % correct:
- 1-day hold: 0.61% / 56%
- 3-day hold: 1.76% / 60%
- 5-day hold: 1.97% / 59%
- 7-day high: 2.05% / 58%
- close > MA5: 2.65% / 70%
- close > MA10: 2.80% / 69%
- RSI(2) > 65: 2.76% / 70%
- RSI(2) > 70: 2.83% / 70%
- RSI(2) > 75: 2.93% / 69%

The authors say these are five exits "in order of my preference" but their stated favourites (p.113, p.143) are the close above the 5-period MA and the RSI exits; the fixed-time exit is the one they dislike.

```
Layer: 8 (exit)
Method name: M26 Fixed-time exit
Source: Connors & Alvarez (2008), ch.13, p.112 and table p.114 (PDF 114, 116)
What it claims to identify or do: Exit after a fixed number of days. Useful for research (measuring behaviour) but not "selling into strength"; the authors do not trade it.
Exact rule: exit on the close N trading days after entry (N = 1, 3, 5 tested).
Market / timeframe / period tested by the authors: see common test above.
Inputs needed: daily close.
Parameters the authors leave open: N.
Authors' reported result (authors' claim, unverified): 1-day 0.61% / 56%; 3-day 1.76% / 60%; 5-day 1.97% / 59%.
How it could be measured on SPY daily data 2016-2023: apply to every chosen entry with N = 1..5; serves as the baseline for M27-M30.
Notes: Used as the exit in chapters 3, 4, 5, 8, 9 and 11 studies.
```

```
Layer: 8 (exit)
Method name: M27 First up close exit
Source: Connors & Alvarez (2008), ch.13, p.112 (PDF 114); credited to Larry Williams
What it claims to identify or do: Exit on the first close higher than the previous close; the authors were surprised how well it did.
Exact rule: after entry, exit on the close of the first day whose close > prior day's close.
Market / timeframe / period tested by the authors: not stated (not in the table).
Inputs needed: daily close.
Parameters the authors leave open: whether the entry day itself can trigger (no: earliest is the day after entry, assumed).
Authors' reported result (authors' claim, unverified): none given (praised only).
How it could be measured on SPY daily data 2016-2023: apply to entries M12/M15/M16/M18/M21-M24 and compare with M29/M30.
Notes: Not in the 63,101-trade exit table.
```

```
Layer: 8 (exit)
Method name: M28 New-high exit
Source: Connors & Alvarez (2008), ch.13, p.112 and table p.114 (PDF 114, 116); also the exit of Double 7's (ch.10); ch.2 advice to lock in gains as markets make new highs
What it claims to identify or do: Sell into strength when the position closes at an N-day high.
Exact rule: exit on the close when close >= highest close of the last N days (N = 7 tested).
Market / timeframe / period tested by the authors: see common test.
Inputs needed: daily close.
Parameters the authors leave open: N.
Authors' reported result (authors' claim, unverified): 7-day high 2.05% / 58% correct.
How it could be measured on SPY daily data 2016-2023: as stated, N in {5, 7, 10}.
Notes: Slightly better than fixed-time exits, below MA and RSI exits in the table.
```

```
Layer: 8 (exit)
Method name: M29 Close above moving average exit
Source: Connors & Alvarez (2008), ch.13, p.113-114 (PDF 115-116); used in M01, M15
What it claims to identify or do: Dynamic exit adjusting to recent prices; the 5-day version is the authors' top preference because it exits sooner.
Exact rule: exit on the first close > SMA_N(close), N = 5 or 10.
Market / timeframe / period tested by the authors: see common test.
Inputs needed: daily close.
Parameters the authors leave open: N (5 preferred).
Authors' reported result (authors' claim, unverified): close > MA5 2.65% / 70%; close > MA10 2.80% / 69%.
How it could be measured on SPY daily data 2016-2023: as stated, also note what happens on the entry day (an entry at a 10-day low can already be above SMA5 only in rare cases).
Notes: Ch.15 lists it as one of the best exits.
```

```
Layer: 8 (exit)
Method name: M30 RSI(2) exit
Source: Connors & Alvarez (2008), ch.13, p.113-114 (PDF 115-116); used in M16, M21-M24
What it claims to identify or do: Exit when the 2-period RSI shows short-term overbought.
Exact rule: exit on the first close with RSI(2) > 65 (also 70, 75).
Market / timeframe / period tested by the authors: see common test.
Inputs needed: daily close.
Parameters the authors leave open: threshold 65/70/75.
Authors' reported result (authors' claim, unverified): > 65: 2.76% / 70%; > 70: 2.83% / 70%; > 75: 2.93% / 69%.
How it could be measured on SPY daily data 2016-2023: as stated; pick one threshold on 2016-2019.
Notes: Ch.14 question 6 warns against moving the exit after a few trades that "left money on the table": choose one exit and keep it.
```

```
Layer: 6 (risk) / 8 (exit)
Method name: M31 Trailing stops (rejected)
Source: Connors & Alvarez (2008), ch.13 "What about Using Trailing Stops?", p.114-115 (PDF 116-118)
What it claims to identify or do: In hundreds of tests few if any stop strategies, trailing included, consistently improved results.
Exact rule: none specified (no trailing distance or method given).
Market / timeframe / period tested by the authors: not specified.
Inputs needed: n/a.
Parameters the authors leave open: everything.
Authors' reported result (authors' claim, unverified): no numbers; anecdote from a software demo where adding trailing stops kept worsening the model.
How it could be measured on SPY daily data 2016-2023: optional: ATR or percent trailing stop on the chosen strategies vs no stop (same as M09 design).
Notes: Same conclusion as M09.
```

## Chapter 14 - The mind

```
Layer: 6 (risk)
Method name: M32 Pre-decided responses to trading situations (psychology)
Source: Connors & Alvarez (2008), ch.14 "The Mind", p.117-121 (PDF 119-123); interview p.121-138 (PDF 123-140)
What it claims to identify or do: Trading results depend on decisions made in advance. Ten situations are listed (a new strategy losing at once; a new strategy winning at once; eight losing days in a row while long in a falling market; a bad month; an order error that doubled a losing position; exits that kept leaving money on the table; a TV guru's tip; earnings announcements; scaling into deeper oversold signals; switching to a fashionable market such as forex).
Exact rule: Only one is answered: after an order error (position opened by mistake), get out immediately, no trading around it. The rest: have a written answer before trading. Choose one exit and keep it (ch.13). The interview (Navy SEAL R. Machowicz) adds no trading rule.
Market / timeframe / period tested by the authors: n/a.
Inputs needed: n/a.
Parameters the authors leave open: all answers except the order-error rule.
Authors' reported result: none.
How it could be measured on SPY daily data 2016-2023: not testable; translate into the project's pre-registration: rules, parameters and exit chosen on 2016-2019, frozen before 2020-2023.
Notes: Also relevant: scaling in (question 9) and earnings (question 8) are raised but not answered.
```

---

## Points to settle before testing (book is silent or inconsistent)

1. RSI smoothing not stated; Wilder (TradeStation default) assumed; check Cutler/simple RSI as sensitivity.
2. "N-day low/high": closing value vs bar extreme not always stated; ch.8, ch.10 charts and ch.13 use closing lows/highs.
3. Whether today's bar is inside each moving average (assume yes).
4. Entry on the signal close assumes the signal can be computed and filled at the close; a realistic variant is a signal at about 15:55 or entry at the next open (M10 shows the next-open entry gives up the overnight leg).
5. M24's printed rule conflicts with its text (2 x RSI(3) vs 3 x RSI(2)).
6. M20: whether the down close is on the entry day; Table 2 day-23 row unreadable.
7. Text vs table mismatches: M11 (+7% limit: -0.62 vs -0.65), M13 (-10% limit: 4.35 vs 4.33), M14 (RSI < 5 2-day figure breaks monotonicity).
8. Results are in SPX/SPY points over a 459-1500 index range; convert to % per trade for SPY 2016-2023 (SPY about 200-480).
9. No costs, no slippage, no dividends treatment stated.
10. Small samples: SPY timing rules had 16-153 trades over 13-15 years, so each 4-year half may hold only 5-40 trades.

---

## Rules ready to test on SPY daily

All on SPY daily closes (dividend-adjusted for signals and returns); SMA = simple moving average; RSI = Wilder RSI on closes; buy/sell on the signal close unless stated; no stops; one position at a time. Choose parameters on 2016-2019, confirm frozen rules on 2020-2023.

1. **M01 10-day low / 10-MA exit:** buy when close <= lowest close of last 10 days; sell first close > SMA10.
2. **M02 control (breakout):** buy when close >= highest close of last 10 days; sell first close < SMA10 (expected to lose).
3. **M03 short 10-day high:** short when close >= 10-day highest close; cover first close < SMA10.
4. **M04 / M05 3-day runs:** 5-day forward return after 3 consecutive down closes (long) vs after 3 consecutive up closes (avoid).
5. **M06 200-day filter:** gate every long rule with close > SMA200 (and M25 with close < SMA200); report each rule with and without it.
6. **M07 / M08 VIX 5% rule:** VIX close >= 1.05 x SMA10(VIX) -> SPY 5-day forward return (buy); VIX close <= 0.95 x SMA10(VIX) -> no new longs / exit longs.
7. **M09 stops:** rerun chosen rules with 1/2/3/5/10% stops vs none.
8. **M10 overnight:** compare sum of close-to-open vs open-to-close SPY returns.
9. **M12 pullback 5-day:** close > SMA200 and close <= 10-day lowest close -> buy close, sell close 5 days later.
10. **M13 next-day limit:** after a setup, buy next day at limit close x (1 - k), k in {0.25, 0.5, 0.75, 1}%, fill = min(open, limit) if low <= limit; same exit as base rule.
11. **M14 RSI(2) buckets:** 1/2/5-day forward returns for RSI2 < 5/10 and > 90/95 above SMA200; RSI14 for comparison.
12. **M15 RSI(2) < 5:** close > SMA200 and RSI2 < 5 -> buy close; sell first close > SMA5.
13. **M16 Cumulative RSI:** close > SMA200 and RSI2_t + RSI2_t-1 < Y (Y = 35, 40, 50) -> buy close; sell first close with RSI2 > 65.
14. **M18 Double 7's:** close > SMA200 and close = lowest close of last 7 days -> buy close; sell close = highest close of last 7 days (N 5-10 variants).
15. **M19 end of month:** buy close on the first trading day with calendar day >= 23 (or 24, 25); sell close 5 trading days later.
16. **M20 end of month + down close:** as M19 but only if SPY closed down that day (1+ down) or two days running (2+ down).
17. **M21 VIX stretch:** close > SMA200 and VIX close >= 1.05 x SMA10(VIX) for 3+ consecutive days -> buy close; sell first close with RSI2 > 65.
18. **M22 VIX RSI:** close > SMA200, RSI2(VIX) > 90, VIX open > prior VIX close, RSI2(SPY) < 30 -> buy close; sell first close with RSI2(SPY) > 65.
19. **M23 TRIN:** close > SMA200, RSI2(SPY) < 50, NYSE TRIN close > 1.00 three days running -> buy close; sell first close with RSI2 > 65 (needs TRIN data).
20. **M24 Cumulative RSI 3-day:** close > SMA200 and (a) RSI2 summed over 3 days < 45 or (b) RSI3 summed over 2 days < 45 -> buy close; sell first close with RSI2 > 65.
21. **M25 S&P short:** close < SMA200 and 4+ consecutive up closes -> short close; cover first close < SMA5.
22. **Exit grid (M26-M30) on every entry:** N-day hold (1, 3, 5); first up close; close at 7-day high; close > SMA5 / SMA10; RSI2 > 65 / 70 / 75.
