# Deep research prompt: factors that predict what an intraday trend does next, by trend type (v1, 9 Dec 2026)

Paste everything below into a deep research tool.

---

## Who this is for and why
I trade SPY same-day and next-day options. I need a long list of candidate FACTORS that are claimed, with evidence, to predict
what an intraday trend in US index markets (SPY, SPX, ES futures, QQQ) does next. I will test every factor myself on 2016-2025
minute data with held-out years and a shuffle check, so I need factors I can compute, not opinions. Breadth matters more than
depth: I am building a scorecard from many weak factors, not looking for one magic signal.

## The trend types (please organise everything by these)
On any intraday timeframe (1-minute, 5-minute, 15-minute, 1-hour bars):
- Uptrend that (1) continues cleanly, (2) pulls back then resumes, (3) stalls, (4) reverses down.
- Downtrend that (5) continues cleanly, (6) bounces but the bounce fails (dead-cat bounce, or a temporary support that then breaks),
  (7) finds support that holds for now, (8) reverses up.
- Sideways range that (9) holds, (10) breaks up, (11) breaks down.
I want to know, for each type, what measurable conditions at the decision moment make it MORE likely than its alternatives.
Example of the kind of answer I want: "a pullback in an uptrend is more likely to resume when volume on the pullback bars is below
volume on the trend bars and the pullback holds above the anchored VWAP from the day's low" - with the source and the evidence.

## Already tested on my data, found weak or useless (do not return these as new; a refinement with a clear reason is welcome)
Trend state or moving-average stack alone; the trend's own recent hit rate; "trending day" efficiency; RSI, MACD, EMA, Bollinger
signals alone; 1-hour breakouts and fast EWMAC (they identify a trend but do not predict continuation); option implied-vol fear at the
turn; put share of option volume at the turn (no buyer/seller side); classic candlestick reversal patterns with higher-timeframe
trend; opening-range breakout; machine-learned direction models on hundreds of chart inputs (about 0.51-0.55 AUC).

## What to search
Academic papers (market microstructure, intraday momentum and reversal, order flow, options and dealer hedging, volatility
regimes), practitioner research (CTA, market makers, exchange research such as CME and Cboe, sell-side intraday notes),
well-regarded trading books on trend structure (pullbacks, failed moves, auction / market profile, volume price analysis),
and serious public replications. Favour work with out-of-sample or multi-period evidence. Include factor families such as:
- How the move was made: bar size and overlap, pullback depth in ATR, speed, share of the move from a few large bars, wicks.
- Volume and order flow: volume on trend bars vs counter bars, aggressor side (buy vs sell initiated), trade size, cumulative delta.
- Options and dealers: dealer gamma position, 0DTE flow, put/call by buyer vs seller, skew changes, charm and vanna into the close.
- Levels and location: prior day high/low/close, overnight high/low, VWAP and anchored VWAP, round numbers, value area, gaps.
- Cross-market: ES vs SPY lead, QQQ / IWM / sector breadth, NYSE TICK and advance-decline, VIX and VIX futures moves, bonds, dollar.
- Time and calendar: time of day, day of week, option expiry, month end, macro releases, the last hour.
- Regime: volatility level and trend of volatility, above or below the 200-day average, trending vs mean-reverting days.

## What to return
1. A list of at least 60 candidate factors. For each one:
   - the trend type(s) it is said to predict (use the numbers 1-11 above) and the direction (more likely vs less likely);
   - the timeframe(s) it applies to, and whether it is claimed to work on several timeframes;
   - an exact, computable definition (formula or rule) from minute OHLCV, option quotes/volume, or index/futures data;
   - the data it needs, and whether that data is usually free or paid;
   - the claimed effect size and sample (market, years, number of cases), and whether it was tested out of sample;
   - the source (author, title, year, link), and a one-line rating of the evidence (strong / moderate / weak / anecdotal);
   - known reasons it may have decayed (crowding, the rise of 0DTE options after 2020, decimalisation, etc.).
2. A short section on factors with evidence of working across timeframes (the same rule on 1m, 5m, 15m and 1h).
3. A short section on conditions that make trend continuation more vs less predictable in general (regimes where any factor works
   better), with evidence.
4. Anything that contradicts a popular claim (evidence that a well-known factor does NOT work), with the source.
Keep it factual. Mark clearly where a claim has no data behind it. Do not give trading advice; I only need the factors and evidence.
