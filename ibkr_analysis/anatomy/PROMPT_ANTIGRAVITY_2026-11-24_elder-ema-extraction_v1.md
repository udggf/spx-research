# Brief for Antigravity: extract Alexander Elder's EMA methods as exact, testable rules (24 Nov 2026)

## 1. What we are doing
We are researching SPY (the S&P 500 ETF) trading rules for the owner. The owner trades **SPY options**, usually short holds, and is
fine with holding a trade overnight or for a few days. Everything is research on past data; nothing is traded from this work.

Every rule goes through the same process:
1. it is written down **exactly** (computable from open / high / low / close / volume, no judgement calls);
2. Claude (the analyst) writes the test plan **before** looking at results, then tests it on SPY daily data 1994 - Nov 2026, with
   the owner's main window being **2020 to now**;
3. a rule counts only if it holds in more than one period and beats a fair baseline.

The owner's working structure is **layers 0-9**: 0 data, 1 trend / market structure, 2 levels (support / resistance), 3 momentum and
volume, 4 setup, 5 trade plan (trigger, stop, target, instrument), 6 risk and size, 7 execution, 8 exit and trade management,
9 review. Every method you extract must say which layer(s) it belongs to.

## 2. Why this book, and what we already know
The owner's idea: **EMAs act as moving support and resistance, read with the candle bodies.**
- When price pulls back to an EMA, the wick touches it, the candle bodies stay above it and stop stepping lower, support has held:
  expect a bounce.
- When price is below an EMA and rallies up into it, and the body closes back below (rejection): expect the fall to continue.

What our tests on SPY daily candles found tonight (for your context only; do not tune anything to these numbers):
- Across EMA 8, 20, 60, 120 and 250, price reacts at an EMA about as often as at nearby prices that are not EMAs. Selling a trade
  when price closes through an EMA cost more money than it saved.
- The one exception is the **EMA60**: after a support hold there, SPY did better than normal over the next 5 days, and after a
  rejection there, clearly worse than normal (both in 1994-2019 and 2020-2026, small samples since 2020).
- Two books we already have: **Nison** (*Japanese Candlestick Charting Techniques*, ch. 13) says a moving-average touch needs a
  confirming candle and a close, broken support turns into resistance, and uses a 65-day average for the intermediate trend.
  **Grimes** (*The Art and Science of Technical Analysis*, ch. 7 and app. B) says moving averages are not real support or
  resistance and are poor stops, but are useful for trend, for avoiding choppy markets, and for pullbacks after an impulse
  (20-EMA with 2.25 x ATR bands).

Elder is the author who builds most around EMAs ("value", the Impulse system, Triple Screen, channels). We need his rules exactly.

## 3. The book
**Alexander Elder, *The New Trading for a Living* (Wiley, 2014).**
File: `C:\Users\ZheZheng Xin\Downloads\The new trading for a living  psychology, discipline, trading tools and systems, risk control, trade management (Elder, Alexander, 1950- author etc.) (z-library.sk, 1lib.sk, z-lib.sk).pdf`
Read the whole book, but put your effort where EMAs and moving averages are used. As a guide (find the exact chapters and pages
yourself):
- moving averages and EMAs: which kind, which lengths, why; EMA vs simple average;
- "value" and the "value zone" between a fast and a slow EMA; buying below value / selling above value; what happens when price
  is far from value;
- channels and envelopes around an EMA (including any self-adjusting "autoenvelope"): how they are set, how they are used for
  entries, targets and for grading trades;
- MACD lines and MACD-Histogram: settings, slopes, divergences, how they combine with the EMA;
- the Impulse system (EMA slope + MACD-Histogram slope): exact colours / states and what is allowed or forbidden in each;
- the Triple Screen system: which timeframe sets the trend, which oscillator finds the pullback, which trigger enters;
- Force Index and any other EMA-smoothed indicator;
- stops (including any "SafeZone" style stop) and exits tied to EMAs or channels;
- anything he says about a pullback to an EMA failing, price closing through an EMA, a rally failing at a falling EMA, or false
  breakouts / "kangaroo tails" at EMAs or channel lines (this is the owner's rejection idea);
- anything he says does NOT work.

## 4. What to deliver
One file: `D:\0dte\ibkr_analysis\anatomy\research\books2\BOOKS2_ELDER_ema_v1.md`. Create only this file; change nothing else.

Start the file with the source line (title, edition, PDF page count), a page convention (printed page vs PDF page, both given as
"p.X (PDF Y)"), and the book's general conventions (which price the EMAs use, bar timeframes, whether his examples are daily or
weekly, how he defines a "bar" or "candle").

Then an index table (method number, name, layer(s), chapter, page), then every method in exactly this template:

```
Method E##: <name>
Layer(s): <0-9>
Source: <chapter, p.X (PDF Y)>
What it claims to identify or do: <one sentence>
Exact rule: <step by step, computable: EMA type and length, timeframe, price used, thresholds, what counts as "near", "touch",
             "close above", "slope up"; entry trigger, stop, target, time limit if any>
Timeframes: <weekly / daily / intraday as the book says>
Inputs needed: <OHLC, volume, other markets>
Parameters the author leaves open: <with the range he suggests>
How the author says to confirm it: <e.g. "needs a close above", "weekly trend must agree">
What the author says makes it fail / when not to use it:
Author's claimed result, if any: <mark "author's claim, unverified">
How it could be measured on SPY: <your suggestion; see section 5>
Fit to the owner's idea: <support hold / rejection / neither, one line>
Conflicts: <with Nison ch. 13, Grimes ch. 7, or Connors & Alvarez (research\books2\BOOKS2_L4_connors_alvarez_v1.md)>
```

End the file with:
1. **The five most testable EMA rules**, ranked by how directly they test the owner's support-hold and rejection idea, each in one
   paragraph with the exact rule.
2. **A map of Triple Screen and the Impulse system onto layers 1-8** (which part is trend, setup, trigger, stop, exit).
3. **Open questions**: every place where the book is not exact enough to code, with your suggested definition clearly marked
   "suggestion, not from the book".

## 5. How rules will be measured (so write them to be measurable)
- Daily SPY bars, adjusted for dividends; decisions judged on the close unless the book says otherwise.
- **Level / signal rules** (support hold, rejection, value zone): compared with (a) ordinary days on the same side of the EMA and
  (b) the same candle shape at nearby prices that are not EMAs (1-4% away). A rule passes only if it beats both, in 1994-2019 and
  in 2020-2026.
- **Trade rules** (entry, stop, target): run with costs, one position at a time, against the same trades without the rule; judged
  on profit beyond SPY's normal rise, worst trade and largest drop, in each period.
- Weekly-timeframe parts (Triple Screen's first screen) can be computed from daily data; say so if the book needs anything else
  (for example intraday bars or market breadth).

## 6. Rules for you
1. **Exact, not vague.** If Elder says "near the EMA" or "a strong trend", write what he means in numbers. If he never says, write
   "not specified" and give your suggestion, clearly marked.
2. **No invented numbers or results.** Every rule points to a page. Settings you are not sure of are marked "check".
3. **Summarise in your own words; no long quotations** (at most a few words when the exact wording matters).
4. **Split rules across layers**: a Triple Screen trade has a trend part (layer 1), a setup (4), a trigger and stop (5), an exit (8).
5. **Include what he says fails** and the market conditions he warns about.
6. **Do not run tests and do not change any other file.** Claude will write the test plan, run it, and show the owner the results.
