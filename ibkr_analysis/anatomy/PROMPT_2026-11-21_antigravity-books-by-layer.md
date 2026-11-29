# Brief for Antigravity: read trading books and turn them into measurable rules, layer by layer (21 Nov 2026)

## What we are building
We are building an automated intraday trading bot for the S&P 500 (SPY, with SPX options or MES micro futures as possible
instruments). It runs on paper first; real money is the owner's decision only.

Instead of one big model, the bot copies the steps a human trader goes through. Each step is a separate **layer**.
Each layer must be:
1. **defined exactly**, so a computer can compute it from price and volume data with no judgement calls;
2. **measured**: checked against data to see whether it really identifies what it claims to identify;
3. **frozen** once it is the best version we can find.

Only when every layer is ready will an optimiser (an A100 GPU run) tune the parameters of the owner's strategies (reversal,
up-trend, down-trend and others) on top of the layers.

**Your job:** read the trading books the owner gives you. For each layer below, extract every method the books describe
**as exact rules**. Then hand them to Claude (the analyst), who will code them, test them on the data and show charts to the owner.

## The 10 layers and where each stands

| # | Layer | Question it answers | Status |
|---|---|---|---|
| 0 | Data & clock | What data do we have, and what is known at each minute (no peeking at the future)? | SPY 1-minute OHLCV Jan 2022 - Oct 2025; SPY bid/ask quotes Nov 2025 - Jul 2026; ES futures, QQQ, IWM, DIA, megacaps and leveraged ETFs 1-minute to Oct 2025; options order flow (call/put volume at bid vs ask) 5-minute; VIX family daily |
| 1 | Market structure / regime | Is each timeframe trending up, trending down, or sideways right now? How big are moves right now? | **FROZEN.** Swing highs/lows on 1m, 15m, 1h, 4h, daily (a swing high = bar higher than N bars each side; N = 5/5/4/3/3). Two rules combined: higher-high + higher-low (confirmed trend) and break of the last swing high/low (new trend), giving four states: confirmed up, new up, new down, confirmed down. Volatility: last 60-minute realized move adjusted for time of day. |
| 2 | Levels (support / resistance) | Where are the prices the market is likely to react to? | **IN PROGRESS.** Swing levels per timeframe, prior day/week/month high/low/close, opening range, volume profile (POC, value area). Owner is checking them by eye on charts. |
| 3 | Momentum & volume | How strong is the current move, and is volume confirming it? | Paused, waiting for book research. Owner especially wants **volume read together with the candle** (e.g. big volume on a red candle = heavy selling / change of hands), on 1m, 15m, 1h, 4h and daily, and volume from several markets at once. |
| 4 | Setup / playbook | Which named patterns (reversal, pullback in trend, breakout, double top/bottom, divergence, ...) are present now? | Not started |
| 5 | Trade plan | Exact trigger to enter, where the stop goes, where the target goes, which instrument | Not started |
| 6 | Risk governor | Position size, daily loss limit, max trades, stop after losses | Owner's six discipline rules exist (from the owner's own trading record); needs book input |
| 7 | Execution | Order type (limit vs market), timing, slippage | Not started |
| 8 | Trade management & exit | Trailing stops, partial exits, time exits, when to get out | Not started |
| 9 | Journal & review | What gets recorded about each trade and how it is reviewed | Weekly automatic check exists |

## How every rule will be measured (so please write rules this way)
A rule we cannot compute or measure is not usable. For each layer, the yardstick is set in advance:

- **Identification layers (1, 2, 3, 4):** does the rule mark what it says it marks? Two checks:
  - **(a) By eye.** Charts with the rule drawn on them, which the owner judges.
  - **(b) By numbers.** For example:
    - a support level must make price react more often than a random price level;
    - a "strong momentum" reading must be followed by a continued move more often than at random times;
    - a pattern must appear as described.
  - Every result is compared with a random baseline and checked separately in 2022 and 2023. Later years stay locked for the final test.
- **Decision layers (5, 6, 7, 8):** for each rule, what does it change: win rate, average win vs loss, drawdown, cost?
  These are measured on the same trades with and without the rule.
- **Nothing is judged on one lucky year.** A rule counts only if it holds in more than one period.

## What to deliver: one file per layer
For EVERY method you find, use exactly this template:

```
Layer: <0-9>
Method name: <e.g. "Wyckoff selling climax", "Opening range breakout", "Volume dry-up on pullback">
Source: <book title, author, edition, chapter, page>
What it claims to identify or do: <one sentence>
Exact rule: <step by step, computable; every number given: bar size, lookback, threshold, what counts as "large volume" or "near a level", e.g. "volume > 2 x the 20-bar average at the same time of day">
Timeframes it applies to: <1m / 5m / 15m / 1h / 4h / daily>
Inputs needed: <open, high, low, close, volume, VWAP, other markets, options data ...>
Parameters the author leaves open: <list them, with the range the author suggests>
How the author says to confirm it: <e.g. "needs a close above the level", "needs higher timeframe in agreement">
Author's claimed result, if any: <win rate, examples; mark as "author's claim, unverified">
How it could be measured: <your suggestion: what should happen if the rule is right, and what it should be compared with>
Conflicts: <where another book defines the same thing differently>
```

## Rules for you
1. **Exact, not vague.** If the book says "high volume", write down what the book means numerically. If the book never
   says, write "not specified" and suggest a measurable definition, clearly marked as your suggestion.
2. **No invented numbers or results.** Every rule must point to a book and page. Mark your own additions as "suggestion".
3. **Summarise, do not copy.** Rules and definitions in your own words; no long quotations.
4. **Keep the layers separate.** A breakout rule has parts in layer 2 (the level), layer 4 (the setup), layer 5 (entry
   trigger, stop, target) and layer 8 (exit). Split it and cross-reference.
5. **Include what the books say does NOT work** or when a method fails (market conditions, timeframes).
6. **Priority order:**
   - first: layer 3 (momentum, and volume read together with candles, across timeframes);
   - then layer 2 (support/resistance), layer 4 (setups) and layer 8 (exits);
   - then layers 5, 6 and 7.
7. **Do not change anything in the project folders** and do not run tests; deliver the files only. The analyst will code
   and test them, and the owner will check results by eye before anything is frozen.

## Where to put the files
Save one Markdown file per layer as `BOOKS_L<n>_<topic>.md`, plus `BOOKS_INDEX.md` listing the books read, in:
D:\0dte\ibkr_analysis\anatomy\research\books\
