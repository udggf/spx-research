# Connors & Alvarez rules on SPY daily (written 22 Nov 2026 BEFORE running; owner asked to test the book)
Rules: research\books2\BOOKS2_L4_connors_alvarez_v1.md. Key rules spot-checked against the PDF by Claude: M15, M16, M18, M21
match the book text.

## Data, execution and costs
- SPY daily (ext\spy_daily.csv, unadjusted; the book uses dividend-adjusted closes - a small bias AGAINST longs, stated).
- VIX daily (open, close).
- Entry and exit at the signal day's close, as in the book.
- One position at a time per rule. No stops (the book's position).
- Cost: SPY shares, 2 x ($0.0035 + $0.001) per share round trip.

## The nine fixed book rules (no parameters chosen - each is the book's own default)
- R1 M15: close > SMA200 and RSI2 < 5 -> buy; exit at the first close > SMA5.
- R2 M16: close > SMA200 and RSI2(t) + RSI2(t-1) < 35 -> buy; exit at the first close with RSI2 > 65.
- R3 M18 Double 7's: close > SMA200 and close = lowest close of 7 days -> buy; exit at a close = highest close of 7 days.
- R4 M21 VIX stretch: close > SMA200 and VIX close >= 1.05 x SMA10(VIX) for 3+ days in a row -> buy; exit at RSI2 > 65.
- R5 M22 VIX RSI: close > SMA200, RSI2(VIX) > 90, VIX open > prior VIX close, RSI2(SPY) < 30 -> buy; exit at RSI2 > 65.
- R6 M12: close > SMA200 and close <= lowest close of 10 days -> buy; sell 5 days later.
- R7 M20: first trading day with calendar day >= 23 AND a down close -> buy; sell 5 trading days later.
- R8 M25 short: close < SMA200 and 4+ up closes in a row -> short; cover at the first close < SMA5.
- R9 M01: close <= lowest close of 10 days -> buy; exit at the first close > SMA10.
RSI = Wilder smoothing on closes (the book does not state it; noted by the extraction).

## Test (each rule is one fixed hypothesis)
- Measure: return per day held vs SPY's average daily return over the same years (excess over drift), net of cost.
- Trade-level statistics are also reported: number of trades, win rate, average per trade, profit factor, maximum drawdown.
- PASS needs all of:
  - excess > 0 in BOTH 2016-2019 and 2020-2023;
  - pooled 2016-2023 excess t >= 2.54 (one-sided 0.05 / 9 rules);
  - positive in >= 5 of the 8 years.
- 2024-2025 stays locked (would be the final check).

## Corrections made after the first run, before any result was shown to the owner (22 Nov)
1. Bug: the first run's baseline subtracted SPY's ACTUAL return over the trade's own days (= the trade itself), so every rule showed
   about minus its cost. Fixed to SPY's AVERAGE daily return of the entry year, as written above.
2. Measure: "return per day held" was first coded as the mean over trades of (trade return / days held). That gives a 1-day winner the
   same weight as a 10-day loser: R4 lost money overall (-8.2%, PF 0.83) yet showed +17 bp/day. The gate now uses the literal daily
   series: every day in the market, the rule's SPY return minus that year's average SPY day (cost on the exit day); t over those days.
   The per-trade figure is still printed as [info]. With measure 1 four rules "passed"; with the daily series none does.
3. Added as information only (not part of the gate): the same rules executed at the NEXT morning's open.
