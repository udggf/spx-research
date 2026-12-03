# Prompt for Gemini Deep Research: what predicts short-term price reversals on 1-, 5- and 15-minute charts

Copy everything below the line into Gemini Deep Research. It is self-contained: Gemini cannot see our files.

---

## Role and goal

You are a quantitative research assistant. I trade same-day and next-day options on the S&P 500 (SPY and SPX). I want to train a model to recognise **short-term reversals**: the moments when a sharp intraday move on the 1-minute, 5-minute or 15-minute chart is about to turn, rather than continue. Research, from published evidence, **which measurable features predict whether a short, sharp intraday push reverses or continues**, how strong that evidence is, and how each feature can be computed without hindsight.

I need evidence, not trading folklore. For every claim, say where it comes from and how strong the support is.

## Why this question (our own results, so you can aim the search)

1. We tested a model built from candle and momentum features of SPY on 1-, 5- and 15-minute bars, 2019 to 2025. Learning candle and momentum **together** beat using each alone on unseen years. After a 9-cent cost per trade it made about +9 cents per trade over 907 trades, about 1.5 standard errors from zero.
2. The model learned a **continuation** strategy: it buys into a strong short push at the edge of the Bollinger bands (strong candle bodies, new highs or lows over the last 15 minutes, extreme 5-minute RSI, above-normal volume) and expects a little more.
3. It **wins when the push continues and loses badly when the push snaps back**. At the moment of entry, its best and worst trades look the same. Its worst trades are violent reversals on news days (tariff headlines, Federal Reserve decision days) within minutes of entry.
4. So the missing information is: **at the extreme of a short push, what separates "continues" from "reverses"?**
5. Single candlestick patterns, tested one at a time on SPY with matched controls, were at chance level (36 checks). A points score that added several reversal signs did no better, and some combinations of "reversal signs" were followed by continuation, not reversal. So we need features **beyond the shape of the price bars themselves**, or proven ways of combining them.

## What I want researched (cover each area)

**A. Exhaustion versus continuation at an intraday extreme**
- What does the literature say determines whether a short, sharp intraday move in a liquid index (or index ETF / futures) reverses or continues over the next 5 to 60 minutes?
- Short-term reversal versus momentum at intraday horizons: which horizons show reversal and which show continuation, and under what conditions (volatility regime, time of day, news, liquidity)?
- Overreaction and liquidity-provision explanations (temporary price pressure, inventory effects), and how to measure them.

**B. Order flow and market microstructure features** (usually the strongest short-horizon predictors)
- Order-flow imbalance and signed volume (trade direction classified by the Lee-Ready, tick or bulk-volume methods), cumulative delta, and divergence between price and order flow.
- Quote-based features: bid-ask spread, quoted depth, imbalance at the best bid and offer, quote changes, and how they behave just before a reversal.
- Volume features: volume climaxes, volume relative to the same minute on previous days, volume at the extreme bar compared with the push bars, "effort versus result" (high volume with little price progress).
- VPIN and other order-flow toxicity measures.
- For each: which data level it needs (one-minute bars only, trades, top-of-book quotes, full depth).

**C. Volatility and range features**
- Realised volatility, range expansion and contraction, the size of the push relative to recent ranges or ATR, the speed of the push, jumps.
- Distance from VWAP and from anchored VWAPs, and VWAP reversion intraday.

**D. Options-market features for SPY / SPX** (we trade options)
- Dealer gamma exposure (positive gamma dampening moves versus negative gamma amplifying them), same-day (0DTE) option volume, put/call flow, changes in implied volatility (VIX, VIX1D, VIX9D) during a push, skew changes.
- Evidence that intraday option flow or gamma positioning predicts intraday reversals or continuation in the index.

**E. Cross-market and breadth features**
- Breadth (advancing versus declining stocks, NYSE TICK), leadership of futures versus ETF, divergence between SPY and QQQ / IWM / sector ETFs, credit (HYG) and bonds (TLT) during a push.
- Futures basis, ES versus SPY lead-lag.

**F. Context and timing**
- Time of day (open, lunch, last hour), scheduled news (Fed, CPI, jobs), headline shocks, day of the week, overnight gap, distance from the previous day's high, low and close, round numbers.
- Whether reversals cluster after a certain number of consecutive bars in one direction, or after a certain distance from a moving average or band.

**G. Candlestick and chart-pattern evidence, critically**
- What rigorous studies (with out-of-sample tests, transaction costs and multiple-testing control) say about candlestick reversal patterns on intraday index data: engulfing, hammer / shooting star, long wicks, doji after a push, failed breakouts, double tops and bottoms.
- How these patterns perform when **conditioned** on volume, location (band extreme, VWAP, prior high/low) and trend, rather than alone.
- My own reversal reading, to be checked against the evidence: a big engulfing candle against the move, followed by two or three candles continuing in the new direction, a break of the middle band within five candles with no reclaim, on significant volume ("hands changing"). Also: price stretched outside the Bollinger band with a 6-period RSI extreme, then a turn.

**H. Machine-learning studies of intraday reversal prediction**
- Papers or credible reports that predicted intraday reversals or short-horizon direction with machine learning on liquid index products: which features carried the predictive power, what accuracy or profit was achieved out of sample, and after which costs.
- How they avoided look-ahead bias and overfitting (time-series splits, purging, embargo, many-tests corrections).

## Data I have (rank features by what I can compute)

- One-minute OHLCV bars: SPY, QQQ, IWM, DIA and ten other ETFs and large stocks, 2018 to 2026.
- SPY top-of-book quotes at one-second intervals for parts of 2026 only.
- SPY same-day option trades with best bid and ask, 2016 to 2023; one-minute SPY option trade bars by contract, 2022 to 2025.
- VIX daily history. No paid data subscriptions (a paid source is possible only if it is clearly worth it; say what it would cost).

For each feature, say whether it can be built from **one-minute bars alone**, needs **quotes or trades**, or needs **options data**.

## How to report

1. **A ranked table** of the 15 to 25 most promising features, with columns:
   - feature name;
   - exact definition and formula, computable with no look-ahead (using only data up to the decision minute);
   - timeframe (1, 5 or 15 minutes; prediction horizon);
   - predicts reversal or continuation, and under which conditions;
   - evidence: source(s) with author, year and link; market and period studied;
   - effect size as reported (accuracy, return, information coefficient, t-statistic);
   - whether the result was out of sample and net of costs;
   - data needed (bars / quotes / trades / options);
   - strength of evidence: **strong** (peer-reviewed or replicated, out of sample, costs included), **moderate**, **weak** (single study, in-sample, or practitioner claim), **contradicted**.
2. **What does NOT work**, or works worse than believed, with sources: especially for candlestick patterns and indicator thresholds.
3. **Interactions:** evidence on combinations (for example a reversal candle at a band extreme on climax volume against a quiet one), and how studies combined features.
4. **Exhaustion versus continuation:** a short synthesis of what the evidence says separates the two at an intraday extreme, specifically for a liquid US index.
5. **Pitfalls:** look-ahead traps for each family (for example volume normalised with full-day data, bar-close timing, quote timestamps), and multiple-testing risk.
6. **The five features you would test first** for my problem, with reasons, and the minimum data needed.
7. A full list of sources with links. Separate peer-reviewed papers, working papers, books, and practitioner material.

## Rules for the research

- Prefer peer-reviewed papers, well-known working papers (SSRN, arXiv), exchange or regulator research, and replicated results. Practitioner books and blogs may be listed but must be labelled as such.
- Do not invent numbers. If a source gives no effect size, say "not reported".
- Distinguish daily or weekly reversal evidence from **intraday** evidence; I care about intraday (minutes to an hour).
- Prefer evidence on US index futures, SPY, SPX or large liquid stocks, from 2010 onward (the market structure changed after 2008, and again with same-day options from 2022).
- Flag any finding that might have weakened since publication (crowding, rising same-day option volume).
