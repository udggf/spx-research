# Deep Research request: WHEN do intraday reversals happen, and can the conditions be seen in real time?

Please research, across any liquid market (stock index futures and index ETFs first, then large single stocks, FX, commodities, crypto), when intraday price moves reverse rather than continue, at horizons from 5 minutes to the end of the session. Academic papers first, then serious practitioner research; say which is which. For every claim give the source with a link, the market and sample years, the bar size and horizon, the exact definition, the number of events, and the effect size as reported (write "not reported" when missing). Do not invent numbers. Where evidence is weak, mixed or absent, say so plainly.

## Background (prior observations to confirm or refute)
From our own testing on liquid index products with 1-minute bars:
- After sharp pushes at 1- to 15-minute scale, price more often continued or stalled than reversed; fading pushes was about break-even after costs.
- Single-bar shapes, indicator levels, divergences and simple "reversal sign" scores did not separate reversals from continuations.
- A definition that did separate them in counting (a fast break back through a short-term moving average with a strong candle, then holding beyond it) still paid about nothing after costs.
- Multi-day reversals (buying after several down days, especially in high volatility) worked far better than intraday ones.
- Literature we already know: liquidity-exhaustion reversals, no-news vs news moves, scheduled flows (fixings, auctions, month-end), dealer gamma, drift bursts, and a recent intraday study where a breakout that re-enters the prior range with a dominant wick loses continuation.

## Questions
1. **Day type.** Can "range days" (where intraday reversals pay) be told apart from "trend days" (where they lose) early enough to act, e.g. from the opening range, the first 30 - 60 minutes, the overnight gap, prior-day range, implied volatility or volume? What is the hit rate and how much of the day remains when the call is possible?
2. **Time of day.** Are intraday reversals more frequent or larger at particular times (first 30 minutes, late morning, lunch, the last hour, around the close or scheduled releases)? Effect sizes by time bucket.
3. **Watched levels.** Do reversals cluster at prior-day high / low / close, the opening range high / low, the overnight high / low, session VWAP, round numbers or option strikes? Distinguish a level touched and rejected from a level broken; what fraction of tests hold, and what follows a failed break (break then back inside)?
4. **Volatility and liquidity regime.** Do intraday reversals pay more in high-volatility regimes, after volatility spikes, on low-liquidity days, or the opposite? Interaction with the volatility index level and its term structure.
5. **Move characteristics.** Which properties of the move itself predict reversal vs continuation when measured in real time: speed, size relative to recent range, volume relative to normal, number of legs, distance from the session open or VWAP, whether it broke a level, whether it was news-driven.
6. **Order flow proxies available from bars.** What can be inferred about exhaustion from 1-minute OHLCV alone (volume climax, range expansion then contraction, failure to make a new extreme on higher volume), and how much is lost compared with order-book data?
7. **Profitability.** For the conditions that do separate reversals, what is known about returns after realistic costs, the trade frequency, and decay after publication? Which setups are known to have stopped working?
8. **Testing honestly.** How have studies avoided look-ahead when labelling "the day type" or "the level", and how did they handle the many possible levels and times (multiple testing)?

## Output
- An executive summary of at most 10 bullets.
- One section per question, each ending with a verdict: supported / mixed / not supported / not studied.
- A ranked list of the 10 most promising real-time, look-ahead-free reversal conditions to test on 1-minute index data, each with an exact definition, horizon, strongest source and expected frequency.
- A short list of reversal setups that were tested and failed, with sources.
- A source list split into peer-reviewed papers, working papers, books and practitioner material, with links.
