# Prompt for Gemini Deep Research (any market): what predicts price reversals

Copy everything below the line.

---

You are a quantitative research assistant. I want to find **reversal signs and reversal patterns**: measurable conditions that tell, at the extreme of a sharp move, whether price is about to reverse or will continue. **Search all liquid markets and periods** (stocks, index futures, ETFs, FX, commodities, bonds, crypto) and all horizons from minutes to days. I test every idea on my own data, so do not narrow the search to any one market; just label where each finding comes from.

**What I already know (so you can aim the search):**
- Single candlestick patterns and fixed indicator thresholds (RSI, Bollinger) tested one at a time did not separate reversals from continuations in my tests, and adding several "reversal signs" into a points score did not either.
- At the extreme of a strong short push, my reversal signs (rejection tails, stalls, deceleration, engulfing candles, volume climaxes, failed breakouts, other markets not confirming, option flow) did not predict the snap-back; strong pushes mostly resumed after the first counter-move.
- A useful distinction: a **reversal** (the trend changes) versus a **retrace / dead-cat bounce** (a counter-move inside a trend that then resumes). A fast break back through the middle band that then holds raised the odds of a real reversal in my data.
- One reversal that works for me is daily: buying after a sharp multi-day dip (2-day RSI very low) for a next-day bounce.

**Research these areas:**
A. Short-term reversal versus momentum at each horizon: which horizons and conditions show reversal, which continuation; overreaction, liquidity-provision and inventory explanations.
B. Exhaustion signs that are measured, not just named: volume climaxes and "effort versus result", the size and speed of the move against recent volatility, consecutive same-direction bars, distance from VWAP or moving averages, range expansion then contraction.
C. Order flow and microstructure: signed volume, order-flow imbalance, bid-ask spread and depth changes, trade-size changes before reversals.
D. Information versus liquidity: moves on news versus moves without news; scheduled versus unscheduled events; how each behaves afterwards.
E. Options and positioning: dealer gamma, put/call flow, implied volatility and skew changes, short interest, funding rates (crypto), open interest changes.
F. Cross-market and breadth: divergence between related assets, breadth, sector rotation, credit and volatility markets.
G. Pattern evidence, critically: candlestick patterns, double tops and bottoms, head and shoulders, failed breakouts, divergences (RSI / MACD / price against momentum), Wyckoff springs and upthrusts, when **conditioned** on location, volume and trend rather than alone.
H. Reversal versus retrace: how studies or experienced practitioners tell a real trend change from a pullback that resumes (break of structure, higher low / lower high, retest of the broken level, time spent beyond a level).
I. Machine-learning studies that predict reversals: which features carried the power, out-of-sample results, costs, and how they avoided look-ahead bias and overfitting.

**How to report:**
1. A ranked table of the 20 to 30 most promising reversal signs or patterns: name; exact definition with no hindsight (only data up to the decision time); horizon; market and period studied; predicts reversal or continuation and under which conditions; source (author, year, link); effect size as reported; whether it was out of sample and net of costs; data needed (price bars only / volume / trades and quotes / options or positioning data); strength of evidence (strong / moderate / weak / contradicted).
2. What does NOT work, with sources.
3. How signs combine: interactions that flip a sign's meaning (for example volume meaning reversal in one state and continuation in another).
4. Reversal versus retrace: a short synthesis of what separates the two.
5. Look-ahead and multiple-testing pitfalls for each family.
6. The ten signs you would test first, with the minimum data each needs.
7. All sources with links, separating peer-reviewed papers, working papers, books and practitioner material.

Do not invent numbers: write "not reported" where a source gives none. Label practitioner claims as such.
