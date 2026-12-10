# Brief: teaching a short-horizon SPY model to read candle wicks in context (design question)

## Data and rules we must keep
- 1-minute bars (open, high, low, close, volume, dollar turnover), regular hours, for SPY and 19 other liquid symbols (QQQ, IWM, DIA, SMH, XLF, XLE, XLK, NVDA, AAPL, MSFT, AMZN, GOOGL, META, TSLA, GLD, TLT, HYG, VXX, UVXY), Nov 2018 - 19 Nov 2025. Daily SPY from 1993. Real SPY / SPX option quotes for many days. Free data only.
- Calendar 2021 and 20 Nov 2025 - 2 Dec 2026 are RESERVED (not to be read now). Allowed design years: Nov 2018 - 2020 and 10 Jan 2022 - 19 Nov 2025, and every one of those years has already been used by earlier designs. New days are recorded forward from 3 Dec 2026.
- Every test is written down (definitions, pass rule) and committed before it runs; the author never audits their own code.
- The trade form: buying (never selling) at-the-money same-day or next-day SPY / SPX calls or puts, held minutes to a few hours; small account. Cost about 9 cents a share-equivalent round trip on the underlying move scale. A stall (price going sideways) loses money for an option buyer.

## The current model (N6, frozen)
- A ridge model on smooth spline curves of 20 inputs plus candle-with-momentum interaction terms, scored every 5 minutes; enters with the push when its score is in the top 2% of recent sessions.
- Candle inputs, computed on 1-minute bars: C1 rolling 5-minute body (close minus open of 5 minutes ago, over the 5-minute range); C2 mean of the last 3 one-minute bodies over ATR(20); C3 wick asymmetry ((lower tail minus upper tail) over range, mix of the rolling 5-minute bar and the last 3 one-minute bars); C4 last 3 ranges over ATR; C5 / C6 new highs / lows against bars 5-19 minutes back; C7 / C8 min / max of the 1-minute Bollinger z over 4 bars. Momentum: 1-, 5-, 15-minute band position, 5-minute RSI, slope of the 5-minute middle line, acceleration. Context: volume against the same minute of past days, band width, room to support / resistance, time of day, daily / 4-hour side.
- Weight in the score at its 907 past entries, with 5-minute RSI = 100: 15-minute band position 40, 5-minute band position 35, last-3-bar width 30, slope 25, 5-minute body 18, last-3 bodies 18, tails 9. There is no input for a SEQUENCE of candles.
- Result on its gate (2022 - Nov 2025): +9.0 +- 6.0 cents a trade after cost, bootstrap p 0.08 = NO PASS; as real options about break-even. It earns by going WITH the push; volatile days +39 +- 22 cents, calm days -2 +- 6 (most trades).

## What the experienced trader sees that the model misses
- Candles, especially wick size, are an inseparable part of momentum; RSI matters but less than the model thinks; the meaning of a wick depends on where it is (band, RSI zone, trend side, after how big a run) and on the candles around it.
- Worst trade 6 (call, 9 Apr 2025 13:36): four big green 5-minute bodies, then one long upper wick with a tiny body at and above the upper band, entry at the most stretched close; next candle red with another long upper wick; then an hour sideways until the middle band caught up. A STALL, not a reversal: -$5.30 on SPY, -66% of premium.
- Worst trade 3 (put, 15 Jun 2022 14:36, Fed press conference): a push down where almost every candle at and below the lower band had a long LOWER wick (selling absorbed); the entry candle too; then a huge green engulfing candle: -$11.95, -85%.
- But oversold alone does not separate winners: two of the best trades were puts at the same extreme RSI and band readings that kept falling (no absorption wicks, solid bodies).

## What has already failed (all after cost, on SPY)
- Reversal scorecards from bar shapes, Bulkowski patterns, vetoes from bars / cross-asset / option flow, quick exits, break-and-reclaim entries, timeframe divergence, daily turn signs, volume x down day, 1-minute drift bursts, 15-minute jump fades. Across scales, sharp moves tended to CONTINUE or stall rather than reverse.
- The trader's own definition (fast break through the 1-minute middle band within 5 bars with a strong body, then 5 closes beyond it) separates reversals from retraces in counting (38-44% vs 15-19%) but pays about nothing after cost.
- A blind chart read by an AI analyst using the trader's method on 40 of N6's entries (charts cut at the decision bar): its TAKE trades -50 cents, its SKIPs +44 (p 0.95); path accuracy 30% vs 35% "always continue". Labels from chart reading are therefore not trusted; labels must come from the price path.

## Plan so far (to challenge)
1. A descriptive "wick map" first (no fitting): band-edge push moments, grouped by wick against / with the push, wick and body size, sequence (one big wick vs repeated wicks in the last 4 candles, shrinking bodies), RSI zone, daily / 4-hour side, news / Fed day; outcomes continue / stall / reverse over 5 / 15 / 30 minutes plus what an option bought there would earn.
2. Then a learning design: code-computed per-candle and sequence inputs on 1m and 5m; a continue / stall / reverse target labelled from the path; pretraining on all 20 symbols; candles read first with RSI / bands / trend only as modifiers; then tuning on SPY with money outcomes.

## Questions
1. Design the wick map properly: moments, wick and sequence measures, context splits, outcome definitions and barrier sizes, how many cells and which comparisons are named in advance so it does not become data-dredging, minimum counts, symbols and years.
2. Explicit wick features vs a learned candle encoder (1-D conv / small transformer over the last 10-30 candles) vs both, given about 6 usable years of 1-minute data on 20 symbols. Which first, and why.
3. Pretraining target and labels free of look-ahead and of overlap leakage between neighbouring moments; is a 3-class continue / stall / reverse target right; barrier and horizon choices.
4. How to let the model learn candles-first with RSI as a modifier without hard-coding the answer.
5. Honest evaluation when every allowed past year is used: what screen on past data still informs (held-out symbols? held-out regimes?), what must wait for forward days or the reserved year.
6. Your own ideas we are missing (bar-internal order of high and low, volume at the wick, wick location against earlier highs / lows, anything else), and any reason the wick line is unlikely to pay that we should hear before spending more.

Answer in four sections (wick-map spec ready to preregister; learning design; your ideas; traps), plain words, under about 2,500 words.
