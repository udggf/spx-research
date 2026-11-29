# Gemini Deep Research prompts, one per topic (21 Nov 2026). Run in order; paste each report back.

## 1 - Intraday momentum and breakouts (next layer)

I am building an automated intraday trading bot for the S&P 500 (SPY / SPX, possibly MES micro futures). On SPY 2022-2023 we found that mean-reversion signals (Bollinger Bands + RSI extremes) do not predict direction, but the most-watched levels (opening range high/low, prior week / month high/low) break more often than random levels and the breaks tend to follow through.

Research the EVIDENCE on intraday momentum and breakouts in US equity index markets (SPY, ES, SPX), preferably 2015 onward:
- "Market intraday momentum" (first half-hour return predicting the last half-hour) and its later replications.
- SPY intraday momentum strategies using VWAP or "noise area" bands, and opening-range breakout studies on index ETFs / futures.
- Breakouts of prior-day / prior-week highs and lows: entry rules, stop placement, holding time.
- The role of dealer gamma hedging and leveraged-ETF rebalancing in late-day momentum.
- Whether these effects have decayed since 2020, including the growth of 0-DTE options.
- How momentum is best MEASURED intraday (return window, volume-weighted, vs opening range, vs VWAP, acceleration, divergence).
For each method give: exact definition with formulas and parameters, source, market / period / data frequency, whether it was tested out of sample and after transaction costs, and the reported effect size. Mark broker / vendor marketing claims as unverified. End with the 5 most testable rules (exact) ranked by evidence strength, and a list of ideas shown NOT to work. Full references with links.

## 2 - Regime detection that actually helps intraday trading

I am building an automated intraday S&P 500 trading bot. On SPY 2022-2023, trend regime labels (swing structure higher-highs / higher-lows, moving-average alignment, ADX) were stable states but gave no direction edge that held in both years, while the volatility regime (prior-day VIX, ATR percentile) strongly predicted the SIZE of the next hour's move (VIX < 15: ~12 bp, > 25: ~37 bp) but not its direction.

Research the EVIDENCE on regime detection that improves intraday or short-horizon index strategies: volatility-regime switching, trend vs range classifiers, Hidden Markov models, variance ratio tests, realized-volatility percentiles, VIX term structure (contango / backwardation), dealer gamma (positive / negative GEX) regimes, and day-type classification (trend day vs range day early in the session). Which regime variables change whether momentum or mean-reversion works intraday, with evidence? For each: exact definition and parameters, source, market / period / frequency, out of sample and after costs?, reported effect. Mark marketing claims as unverified. End with the 5 most testable regime definitions ranked by evidence. Full references with links.

## 3 - Exits and trade management

I am building an automated intraday S&P 500 trading bot. In our tests the same entries made very different results depending on the exit: holding 0-DTE options about 60 minutes with a +50% target / -25% stop did far better than 20 minutes or 5 minutes.

Research the EVIDENCE on exits for short-horizon directional index trades (SPY / ES / SPX options): time stops vs fixed price targets vs trailing stops vs volatility-scaled (ATR-multiple) stops; using maximum favourable / adverse excursion (MFE / MAE) analysis to set exits; partial profit-taking and break-even stops; exits for long options specifically (percentage of premium vs underlying-price based, the effect of time decay through the day); and how professional systematic traders choose and validate exits without overfitting. For each: exact rule and parameters, source, market / period, out of sample and after costs?, reported effect. Mark marketing claims as unverified. End with 5 exit rules worth testing, ranked by evidence. Full references with links.

## 4 - Instrument choice and execution costs

I am building an automated intraday S&P 500 trading bot. Our directional signals produce moves of roughly 5-10 basis points over 20-60 minutes; 0-DTE option costs (bid-ask spread plus time decay) seem to eat moves of that size.

Research the EVIDENCE on: (a) when 0-DTE SPX / SPY / XSP options beat MES micro futures or SPY shares for short-horizon directional trades after spreads, commissions and time decay; (b) the typical break-even underlying move for buying at-the-money 0-DTE options by time of day; (c) studies on 0-DTE returns for option buyers vs sellers since 2022; (d) typical bid-ask spreads and slippage by time of day for SPX / SPY / XSP 0-DTE options and MES futures; (e) limit vs marketable orders, mid-price fills, and best practice for automated bracket (entry + stop + target) orders at Interactive Brokers. Give numbers with sources and dates. Mark marketing claims as unverified. End with a clear rule of thumb for choosing the instrument given the expected move size and holding time. Full references with links.

## 5 - Risk governor and evidence-based setups

Research the EVIDENCE on risk management and intraday setups for US equity index markets (SPY, ES, SPX): (a) position sizing for intraday strategies (fixed fractional, volatility targeting, fractional Kelly) and how it changes drawdowns; (b) daily loss limits, trade-count limits and "stop after N losses" rules - do they improve results or just reduce variance?; (c) evidence-based intraday setups for US index markets that survived out-of-sample testing after costs, with exact rules, especially those conditioned on time of day or regime (e.g. opening-range breakout, VWAP trend days, gap fills, end-of-day momentum). For each: exact rule and parameters, source, market / period, out of sample and after costs?, reported effect. Mark marketing claims as unverified. End with a short "risk governor" rule set and 5 setups worth testing, ranked by evidence. Full references with links.
