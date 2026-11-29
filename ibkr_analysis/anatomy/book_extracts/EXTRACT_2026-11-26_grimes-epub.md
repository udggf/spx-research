# Grimes, *The Art and Science of Technical Analysis* (Wiley 2012): complete extraction from the EPUB

**Source.** I copied the owner's EPUB (the double-spaced filename in Downloads; no other file opened) into my scratchpad, unzipped it and converted each chapter to text:
- Text folder: `C:\Users\ZHEZHE~1\AppData\Local\Temp\claude\42252260249539bd\5b0ef5ea-0ac0-4ee8-922c-17226942884d\scratchpad\grimes_epub\txt\`
- Images: `...\grimes_epub\x\images\`
- The EPUB is complete: Ch 1-12, Appendices A-C, glossary.

**How the work was split.** I read Ch 6 and Ch 7 in full myself and opened the Table 7.1 image. Three helper agents each read only their own chapter text files: Ch 3-5; Ch 8-9; Ch 10, Ch 12 and Appendix C. The last two opened the table images. Their findings are condensed below.

**Labels.**
- Locations are "Ch > SECTION > subheading"; the EPUB has no printed pages.
- [inferred] = a number Grimes does not give. [computed] = a helper's own arithmetic on his data.
- Everything is paraphrased, with no direct quotes.

---

## 0. Statistical tables in this book: headline finding

**The book has no conditional-return tables for stock indices.** I searched every chapter: there is nothing on returns after large moves, N-day ranges, day of week, Monday effects or MA tests. Those studies are not in this edition; they may be in his later work. This book's numbers are:

1. **Table 7.1** (Ch 7 > CHANNELS): excursion statistics for his 2.25-ATR modified Keltner channels, over 2,403,774 bars (Section 2.2).
2. **Bollinger claim** (Ch 7 > CHANNELS): across a large sample of markets, about **88%** of closes fall within 2 standard deviations of a 20-period average, not the textbook 96%.
3. **Tables 9.1-9.6** (Ch 9): synthetic Monte Carlo on position sizing (coin flip, +1.2R / −1R). No market data.
4. **Tables 12.1-12.2 plus Appendix C**: one trader's 68 real trades across 4 systems over 3 months, with t-tests.
5. **Ch 8 cross-section**: 500 active stocks on 1 Apr 2011 had an average daily range a little under 3%; some had 9% or more.
6. **Ch 4 arithmetic**: in a random walk a 10:1 reward:risk trade wins about 1/11 ≈ 9.09%, so expected value is zero.

**Claims stated with no numbers** (all testable on SPY):
- continuation out of pullbacks is reliable;
- several closes at the bar extreme mean exhaustion;
- most breakouts fail;
- support and resistance break about as often as they hold;
- MA support/resistance and MA slope fail quantitative tests;
- there is a slight edge to fading moves to the Keltner channel;
- momentum divergences fail about as often as they work;
- most equity gaps fill;
- a stock index tends to make a small reversal after a large up day;
- equities are the most mean-reverting asset class;
- intraday index products rarely trend beyond 3 legs.

**Indicator settings, exactly as given:**
- **Modified Keltner channel** (Ch 3 > TREND STRUCTURE > Using Indicators): 20-period **EMA ± 2.25 × ATR**. **The ATR length is never stated.** It is calibrated so the bands contain 85-90% of all bar ranges.
- **Modified MACD** (App B):
  - fast = SMA(3) − SMA(10);
  - slow = SMA(16) of fast;
  - no histogram; zero line plotted.
- **Fast-line "significant new extreme"** (Ch 7): judged against its own recent history. As a systematic starting point he suggests a percentile of a **40-bar** lookback, with entries after an excursion into the top or bottom decile.
- **Divergence reset** (Ch 7): price returns to the 20-period MA, OR the fast line crosses zero, OR 10+ bars elapse.
- **Weekly charts** use a 20-period EMA middle line (Ch 10).

---

## 1. Chapter 6: the trade templates (all, with exact setup / trigger / stop / target)

The chapter intro says eight patterns, but nine sections follow: failure test, two pullback entries, complex pullback, Anti, three breakout variants, failed breakouts. It runs from simplest to most complex. None has a statistic; all evidence is example charts.

### 1.1 FAILURE TEST (Ch 6 > FAILURE TEST)
- **Type:** support/resistance holding, or trend termination. Grimes ties it to the Wyckoff spring/upthrust and Sperandeo's "2B".
- **Setup:**
  - The market is overextended or primed for reversal.
  - The best cases come in mature, extended trends, usually with momentum divergence on the trading time frame.
  - Variant: an extended consolidation just under resistance. Traders expect a breakout, so a failed breakout traps them.
- **Trigger (short; long is symmetrical):**
  - Price trades above a clearly defined resistance, then reverses **on the same bar or the next bar** and **closes back below** resistance.
  - **Enter on the close** of the bar that closes back inside.
  - His examples: FOSL daily (long at A, short at B, both same-day failures); EURUSD daily (the day before closed above resistance, the failure came the next day).
- **Stop:**
  - A hard stop just beyond the most extreme point of the test.
  - If the extreme was set on the bar before the entry bar, the stop goes above that bar's high.
  - Never add to losers. Overnight gap risk can carry losses past the stop, so trade it smaller.
  - Ch 10 refinement: at, or a few ticks **inside**, the extreme. Slippage beyond obvious extremes costs more than the rare false stop-out. The stop is often under one average daily range.
- **Target:**
  - Partial at **1R**; the rest is discretionary.
  - Expect a complex correction rather than a full reversal.
  - Consolidation near the level, especially before 1R, is a bad sign. Example: if price spends 2-3 days back above the level, cut or close.
- **Failure signs:**
  - The trade should be profitable within **1-3 bars** of the trading time frame (price rejection).
  - Consolidation near the level points to the breakout continuing.
  - Ch 10: 1R should come within **3-4 bars**, often on bar 1. Otherwise cut part.
- **Re-entry:** if stopped out and the same bar or the next one falls back inside the level, re-enter. He calls this almost obligatory, so size both entries so combined risk stays near one normal trade.
- **Size:** about **half** the risk of with-trend trades (Ch 10).
- **SPY test:**
  - Levels: prior-day high/low, N-day high/low, range edges, prior pivots. Daily and intraday.
  - Event: high above the level, close back below it on the same or next bar.
  - Entry: that close. Stop: just inside or beyond the probe high. Exit: 1R partial, time stop of 3-4 bars.
  - Intraday or overnight/multi-day.

### 1.2 PULLBACK, BUYING SUPPORT OR SHORTING RESISTANCE (Ch 6)
- **Type:** trend continuation.
- **Setup:**
  - The market must be trending; most losses come from taking pullbacks in non-trends.
  - The setup leg should be at least as strong as earlier legs in that direction: it does not break the trend pattern and shows no momentum divergence.
  - A good pullback has smaller bar ranges and no strong countertrend momentum. Lower volume is common but not the defining feature.
  - No contrary conditions: no momentum divergence, no higher-time-frame overextension, no climax.
  - **Market note:** intraday index products rarely trend beyond **three legs**. Stocks with news, petroleum, grains, rates and FX trend further. Meats trend poorly.
- **Trigger (two ideal forms):**
  - **(a) Break-and-recover:** draw a trend line or parallel channel across the pullback. Price pierces the support line and **recovers back inside within a few bars**, usually a single-bar lower-time-frame climax with a long lower shadow (CAT example). Best location; needs skill.
  - **(b) Buy against support:** buy at the sloping support at the bottom of the pullback. Hard to do in real time.
  - **Avoid:** pullbacks that test support **3 or more times**, with lower highs into support.
- **Stop:**
  - He prefers a stop farther from the pattern, with a small random jitter beyond the obvious level.
  - He says a tight stop has a higher hit probability and is often a worse expected loss.
  - Risk is equalised by position size.
  - Stops may be tightened a few bars into the trade; a time stop is allowed.
  - Scratch the trade if the trend loses integrity.
- **Target, three options:**
  - (1) Conservative: the setup leg's pivot (the prior swing high for longs). Take partial profits there.
  - (2) Measured move objective (MMO): D = C + (B − A), treated as a zone; take profits if price stalls near it.
  - (3) R multiples, partials at 1R or 2R. Adjust to the structural target when 1R lies just beyond the prior swing.
- **SPY test:**
  - Trend filter: Dow swing state or 20-EMA side.
  - Pullback detector; trigger (a) as a pierce of the pullback's lower line and a close back above within ≤3 bars [inferred].
  - Targets: prior swing high, MMO, 1R/2R.
  - Daily (multi-day) and intraday.

### 1.3 PULLBACK, ENTERING LOWER TIME FRAME BREAKOUT (Ch 6)
- **Type:** trend continuation and breakout blend.
- **Setup:** the same as 1.2.
- **Trigger:**
  - A breakout of a structure inside the pullback, best seen on the lower time frame. Example: a 78-minute resistance break as the entry into a daily DNDN pullback.
  - Time-frame pairs: 1/5 min, 10/30 min, daily/weekly, weekly/monthly.
  - Simplified version: a break of the prior bar's high. He calls this hit or miss.
  - Better: when **2-3 bars share the same high**, buy the break through it.
  - Gaps: decide in advance whether to skip, enter partly, enter at the open, or wait for the opening range.
- **Stop:** use the trading-time-frame pattern's own geometry, not a tight lower-time-frame stop. He argues tight-stop and wide-stop traders have about the same expectancy over many trades, and repeated re-entries add costs.
- **Target:** the same as 1.2.
- **SPY test:** a daily pullback state, with entry on a 5-, 15-, 30- or 78-minute breakout of the pullback's internal high (78 minutes = 1/5 of the RTH session). Stop below the daily pullback low.

### 1.4 TRADING COMPLEX PULLBACKS (Ch 6)
- **Type:** trend continuation.
- **Setup:**
  - Two countertrend legs, a complete A-B-C-D: leg 1, a failed with-trend attempt, leg 2.
  - **Visible form:** three legs on the trading time frame.
  - **Hidden form:** one or two with-trend candles in the middle of what looks like a simple pullback (example: a daily pullback that is complex on 120-minute bars).
  - Complex pullbacks are allowed after a climax, where simple pullbacks should be skipped: the longer consolidation works off the overextension.
- **Trigger:**
  - Either pullback trigger (support or breakout).
  - Support entries are easier because the end of leg 2 is clear.
  - The two legs tend to be similar in length, so **AB = CD (MMO)** predicts where leg 2 ends. He says pullbacks respect this more than trends do.
- **Stop:** just beyond the consolidation extreme. That is fine here, unlike in simple pullbacks. Three or more legs are uncommon and less reliable.
- **Target:** the same as pullbacks, with a possibly stronger move, so take a smaller first partial. Example rule: one-third off at the previous swing.
- **Comments:** complex pullbacks often follow a loss on the simple-pullback attempt. Plan the second risk allocation in advance.
- **SPY test:** a two-leg pullback detector in a trend. Entry when leg 2 reaches ±x% of the MMO with a lower-time-frame reversal, or on a breakout. Stop beyond the leg-2 extreme.

### 1.5 THE ANTI (Ch 6)
- **Type:** trend termination. The name comes from Raschke; her version used stochastics.
- **Setup, two parts:**
  - (1) A reason to expect the trend could end: loss of momentum on successive thrusts, a very overextended higher time frame, a double top or bottom, or a failure test.
  - (2) A change of character: a countertrend swing much stronger than earlier ones, ideally a **new momentum extreme** on the indicator (MACD fast-line new low in an uptrend).
- **Trigger:**
  - The **first pullback** after that countertrend thrust.
  - Enter by a pullback breakout (he thinks it has a slightly better edge here) or at the pattern's support or resistance.
  - A third, sloppy option: enter anywhere in the pullback with a stop beyond the trend extreme.
- **Stop:**
  - Conservative: beyond the old trend extreme.
  - Aggressive: per pullback stop rules (beyond the bounce extreme).
  - Ch 10: never anywhere in between.
- **Target:**
  - Take **33-66%** off at the first target and hold the rest for a possible new trend.
  - The **MMO** is key: the first thrust after the pullback often exhausts at the MMO and then fails, turning into a complex consolidation of the old trend.
  - Breaking the MMO hints at a real reversal.
  - After the first profits, move the stop to breakeven.
- **Index example: sell Anti on 30-minute SPY (Fig 6.14):**
  - A: gap above the upper channel (climax warning).
  - B: a down leg longer in price and time than earlier up-swings, with a new MACD low at B1.
  - C: a weak, controlled pullback; short there.
  - D: the MMO, which gave minor support and was the first profit point; then stop to breakeven.
  - Indicator view: the slow line had rolled over and the fast line hooked up after B1, i.e. short-term momentum against longer-term momentum.
- **Comments:** he calls the Anti reliable on all time frames and especially strong intraday when combined with time-of-day effects. Time-of-day details are not given.
- **SPY test (5-minute, 30-minute and daily):**
  - Leg-length change of character: the countertrend swing is longer than the prior N same-direction swings and the fast line is at a 40-bar extreme.
  - Then the first pullback; enter on a pullback-low break.
  - Stop at the bounce high or the trend extreme; target the MMO.

### 1.6 BREAKOUTS, ENTERING IN THE PRECEDING BASE (Ch 6)
- **Type:** support/resistance breaking.
- **Setup:**
  - A significant, clearly visible level, tested cleanly several times. Earlier deep or long penetrations of the level drain the energy.
  - Best precursors:
    - a **breakout base**: a tight range near the top of a larger range (Ch 5 says under about **25%** of the larger range's height);
    - **higher lows into resistance**;
    - cup and handle.
  - Gap-and-go through the level is a strong sign; do not skip it.
- **Trigger, three options:**
  - (1) A bid near the bottom of the base. Best location, but risks no fill and adverse selection: limit-order traders get filled on every loser but miss some winners.
  - (2) Buy the close of a spring bar below the base's support.
  - (3) Just get the position anywhere in the base. His example: 10 points of upside, a 5-point range, a 1.5-point base, a 2-point stop.
- **Stop:**
  - Either below the base low, re-entering if stopped on a quick drop;
  - or a wider sizing stop with a discretionary exit if price consolidates below the base support (Fig 6.19, 5-minute EURUSD).
  - After the breakout, do **not** move the stop to the breakout level; good breakouts often retest or overshoot it.
- **Target:**
  - He does not favour fixed targets; ratio targets are too conservative after compressed volatility.
  - Partial at about 1R, hold the rest while the new trend holds.
  - After one successful pullback, manage it as a trend trade.
- **Comment:** he argues Turtle 20- and 55-day channel breakouts work through trend capture, not because those levels are real.
- **SPY test:**
  - Base: an m-bar range < 0.25 × the height of the larger N-bar range, sitting in the top fraction of the larger range.
  - Entry inside the base; stop below the base.
  - Compare against an unconditioned N-bar breakout.

### 1.7 BREAKOUTS, ENTERING ON FIRST PULLBACK FOLLOWING (Ch 6)
- **Type:** support/resistance breaking.
- **Setup:** a valid breakout with good activity beyond the level (volume, volatility, price action). The first thrust exhausts and a pullback starts.
- **Trigger:** any standard pullback trigger.
- **Stop:**
  - Standard pullback stops.
  - The breakout level is **not** a good stop.
  - The pre-breakout reference (base support, or the highest low before the break) is usable as a last-ditch exit.
  - A drop below the base's pivot low signals a failed breakout.
  - Restrict trading to **first** breakout attempts.
- **Target:** standard pullback targets. Trends from good breakouts are often exceptional, so hold a runner.
- **Context bonus:** a breakout that happens near the bottom of a higher-time-frame pullback acts as a higher-time-frame entry.

### 1.8 FAILED BREAKOUTS (Ch 6)
- **Type:** support/resistance holding. He states as fact that failed breakouts outnumber successful ones.
- **Setup:**
  - Weak momentum beyond the level, or a first reaction that is too strong. For an upside break, the first downswing retraces most of the thrust.
  - Failure shows up as a failed first pullback after the breakout.
  - Examples:
    - Crude oil: a breakdown, 3 small bars, then a sweep back above support.
    - GS: a weak breakout, a deep 4-candle pullback, then a failure test at the prior high.
- **Trigger:** execute it as a failed pullback (Ch 3 pullback-failure patterns).
- **Stop:** beyond the extreme of the initial pullback thrust. Obey it absolutely; he warns of real tail risk.
- **Target:**
  - Two outcomes: absorption into a larger range (longer-term commodities) or a meltdown through the base (more likely on short time frames).
  - First partial at 1R. He often exits more than half there on this trade.
  - Move targets slightly inside clear levels.
- **Comment:** the least well-defined setup; learn it last.

### 1.9 Chapter summary (Ch 6 > SUMMARY)
- **Primary trades:** pullback, failure test, breakout.
- **Derived trades:**
  - Anti = a pullback after a trend change;
  - buying support in a pullback = a failure test inside a pullback;
  - pullback breakout = a lower-time-frame breakout plus a trading-time-frame pullback;
  - base entry;
  - first-pullback breakout;
  - failed breakout = a larger failure test.
- **Trades he excludes as unprofitable over a large sample of his own trading:**
  - trades inside ranges (unless the range is a structure on another time frame);
  - simple buying at support or selling at resistance;
  - fading overextended markets. Instead, wait for a climax, then the Anti.
- **Full cycle:** spring buy → base entry → breakout → first pullback → trend pullbacks → complex pullbacks → failure test at the high → Anti at the high → upthrust sell → early breakdown entry.

---

## 2. Chapter 7: confirmation tools (all codeable rules)

### 2.1 Moving averages (Ch 7 > THE MOVING AVERAGE)
- **General:**
  - No MA length is special.
  - He says his tests find no average better than another, and no verifiable edge around MAs at all (no numbers given).
  - MA slope also "does not test out well".
- **Trend indicator:**
  - (a) price mostly on one side of the MA;
  - (b) MA slope, where length sets the horizon: 100 or more periods for long-term, under 10 for very short.
  - **Do not** filter trades by slope (lag: you miss the early winners and get green-lit for the late losers).
- **Avoid equilibrium:** a market chopping on both sides of an intermediate-term MA has no edge; skip it. A move away from the MA is necessary but not sufficient.
- **Pullback reference:**
  - Do not buy or short pullbacks that are **far** from the MA ("far" must be defined precisely [inferred: e.g. > k ATR]).
  - Fig 7.4: pullback entries at the MA.
  - Very strong trends may not pull back to it.
- **SPY test:**
  - Equilibrium flag: MA crosses in the last N bars, plus |close − EMA20| / ATR.
  - Distance-to-MA filter on pullback buys.

### 2.2 Channels (Ch 7 > CHANNELS: EMOTIONAL EXTREMES)
- **Purpose:** channels mark overextension. They are not barriers; treat a touch or excursion as an alert.
- **Bollinger** (default 2 SD around a 20-SMA): empirically about **88%** of closes lie inside, not 96%. He also says SD of price is a poor volatility measure.
- **Modified Keltner:**
  - close to STARC; uses true range, so it also works on close-only data;
  - set to contain **85-90% of all bar range**;
  - per Ch 3: 20-EMA ± 2.25 ATR.

**Table 7.1: excursion statistics for 2.25-ATR modified Keltner channels** (author's results; 2,403,774 bars).
- **Inside** = the share of total bar range inside the bands.
- **Free bars** = the share of bars entirely outside the bands (low above the upper band, or high below the lower band).
- Min and max are across individual instruments.

| Universe | Inside mean | Inside min | Inside max | Free bars mean | Free min | Free max |
|---|---|---|---|---|---|---|
| Large-cap stocks (496) | 87.7% | 67.0% | 100.0% | 3.4% | 0.0% | 11.7% |
| Small-cap stocks (500) | 85.4% | 36.0% | 96.2% | 4.3% | 0.2% | 21.2% |
| Futures (16) | 85.9% | 77.8% | 92.5% | 3.8% | 0.7% | 6.4% |
| Forex (9 pairs) | 89.8% | 87.8% | 92.0% | 2.3% | 1.5% | 3.7% |
| Randomly generated data (7 series) | 86.8% | 85.8% | 87.7% | 3.8% | 3.3% | 4.4% |

**Note:** random data gives the same free-bar rate (3.8%) as futures. Free bars are therefore not rare relative to a random walk; his "extreme imbalance" reading is not supported by this table on its own.

**Channel trade ideas (all from Ch 7):**
- **Fade a move outside the channel (Fig 7.8, "A"):**
  - He says many markets show a slight statistical edge (no numbers).
  - Only fade when price is beyond the band on the traded time frame.
  - Risk management is mandatory.
  - The example fades closes outside the Keltner channel.
- **Enter on a pullback from the bands (Fig 7.8, "B"):**
  - After a band touch, or in his example a **close outside** the band, wait for price to come back inside.
  - Enter in the original direction near the middle band (the EMA).
  - He calls both A and B reliable trades. They can be run mechanically or as a screen.
- **Slide along a band:**
  - Price pressing into one band and staying there means extreme one-sided pressure, often a higher-time-frame climax.
  - Best to be flat, managing existing positions only. Do not fade it.
- **Spike through both bands:**
  - A sharp move through one band immediately followed by one through the other.
  - Expect a triangle-type consolidation; avoid.

**SPY test (5-, 15-, 30-minute and daily):**
- 20-EMA ± 2.25 ATR, with the ATR length a search parameter (10/14/20 [inferred]).
- Events: a close outside the band (fade, holding 1-3 bars [inferred]); a close outside then a return to the EMA (with-trend entry); free bars; slide counts; two-sided spikes.
- First check SPY's own inside% and free-bar% against Table 7.1.

### 2.3 MACD (Ch 7 > INDICATORS: MACD), using the modified 3/10/16
- **General:** Grimes treats the indicator as a proxy for momentum. Momentum rules can use ROC or momentum indicators, not overbought/oversold indicators such as RSI or stochastics.
- **Fast line pop:**
  - Momentum precedes price: a significant new fast-line high (low) means the next pullback should see a higher (lower) price after consolidation.
  - Rule: after a new fast-line extreme, enter the **pullback**.
  - Systematic version: fast-line percentile within a **40-bar** window; after a top-decile (bottom-decile) excursion, buy (short) the retracement.
  - Examples: XLF weekly; **E-mini S&P 5-minute (Fig 7.12)**. In the latter, A was a new MACD low and prices kept sliding; the 11:00 action hinted at a selling climax; B was a dubious new high that failed (higher-time-frame weakness).
- **Fast line in a climax:**
  - After an outsized momentum move, a consolidation is **not** a high-probability continuation; reversal or a long range is more likely.
  - When the MACD rescales after a shock, disregard it. This applies intraday after large overnight gaps (Silver example).
- **Fast line divergence:**
  - Definition: a new price high without a new fast-line high, or the mirror for lows.
  - **Divergences fail about as often as they work.** Strong trends roll over several divergences (Fig 7.15 shows at least 4 failing).
  - Valid only between distinct swings; it needs a retracement between the two points.
  - Reset or fulfilled when any of these happens: price returns to the 20-period MA, the fast line crosses zero, or **10+ bars** elapse. Protect counter-trend profits then.
  - Refinement: compute the indicator from the bar midpoint or the typical price, or build separate high-based and low-based versions.
- **Overextended fast line:** do not buy when the fast line is extended high, nor short when it is extended low (no threshold given [inferred: top or bottom 40-bar decile]).
- **Drive and hold:** a fast line pegged at extremes during a strong trend is strength, not a fade. Look for divergence only **after the fast line has touched or come near zero**.
- **Fast line hook (FCX, Fig 7.18), an explicit rule set:**
  - Short on the close of the first bar whose close turns the fast line down,
  - after price has pierced **below the lower Keltner band**,
  - with no momentum divergence.
  - Longs are the mirror.
  - He warns: the example is chosen, and entries on the close can be near the low of a large bar.
- **Slow line slope:** a proxy for 10-20-bar momentum. Be wary of trades against the slope when the slow line was extended and has turned back toward zero (Macy's example); he treats this as a form of divergence.
- **Fast/slow spread (Lean Hogs, Fig 7.20):**
  - Long setup: slow line extended above zero while the fast line pulls back **below zero**; enter on a fast-line hook up.
  - Short: the mirror.
  - He says it could be built into a system.
- **SPY test:** all of the above are directly codeable on 1-, 5-, 15- and 30-minute bars and daily bars:
  - pop → pullback entry;
  - divergence with a zero-touch requirement and the 3 reset conditions;
  - hook after a band pierce;
  - fast < 0 while slow > 0, then a hook.
- **Gap issue:** on SPY intraday, exclude or reset after the opening gap.

### 2.4 Multiple time frames (Ch 7 > MULTIPLE TIME FRAME ANALYSIS)
- **Time-frame ratio:** neighbouring time frames are 3-5× apart.
- **Best single-time-frame trades:**
  - mean reversion after climaxes;
  - the pullback-to-trend-leg turn;
  - higher-time-frame drives to clear targets;
  - failure tests at range extremes.
- **Higher-time-frame mean reversion:**
  - When the higher time frame is beyond its Keltner band (exhaustion), skip with-trend lower-time-frame entries, or treat them as higher-risk.
  - Examples:
    - Wheat;
    - **broad US equities**: the weekly showed three pushes down with a MACD divergence, so a daily short was negated;
    - LULU: a short under a daily high-and-tight flag justified by weekly overextension;
    - 5- and 30-minute USDJPY.
- **Good pullback checklist (applies to any time frame):**
  - a good impulse;
  - not overextended;
  - **not the 3rd or later trend leg**;
  - no divergence;
  - no climax;
  - lower activity in the pullback.
- **Higher-time-frame pullback as context:**
  - Examples: crude oil daily inside a weekly bear flag; GS daily inside a weekly Anti.
  - A daily breakout against a weekly complex bear flag is suspect; consider shorting the failed breakout.
- **Higher-time-frame failure tests:** the cleanest lower-time-frame trends often start at higher-time-frame range edges (Gold, EURUSD).
- **Summary rules:**
  - Lower-time-frame patterns that agree with a trending higher time frame win more often and move more cleanly.
  - Counter-trend lower-time-frame moves abort and tend to end at ideal higher-time-frame entry points.
  - A ranging higher time frame means sharp lower-time-frame trends.
  - Breakouts at higher-time-frame tipping points are reinforced.
  - Lower-time-frame ranges are often higher-time-frame continuation patterns.
- **SPY test:** daily signals filtered by weekly band position and weekly swing state; 5-minute signals filtered by 30-minute state.

### 2.5 Relative strength (Ch 7)
- **Rule:** be long the strongest in uptrends and short the weakest in downtrends, but buy leaders **on pullbacks** (no new MACD momentum low in the pullback) and short laggards into bounces.
- **Measurement:**
  - rate of change anchored at a significant pivot of a broad index, reset about every other month;
  - or an average of several ROCs (O'Neil style).
- **Use for SPY research:** only as a cross-asset screen (e.g. SPY against QQQ, IWM or sectors).

---

## 3. Chapters 3-5: market structure (from a helper's full reading; no tables or statistics in these chapters)

### Ch 3, On Trends
- **3.1 Impulse-retracement-impulse (A-B-C-D):** the fractal base pattern (Ch 3 > THE FUNDAMENTAL PATTERN).
- **3.2 Momentum out of a range** (Ch 3 > TREND STRUCTURE > Impulse and Momentum):
  - after a long range, a sharp move pierces the Keltner channel and the fast line makes a new high or low against recent values;
  - read it as a new trend.
  - **Example: S&P 500 futures, 5-minute, 7 Dec 2010.** One large down-closing bar pierced the lower band with a significant MACD low; an extended intraday downtrend followed.
- **3.3** While legs keep similar momentum, buy the next pullback.
- **3.4** A pullback with very sharp countertrend momentum breaks the trend: no with-trend trades after it. Example: two large down-closing daily bars plus a new MACD low (Sugar).
- **3.5 Climax** (Ch 3 > Climaxes):
  - signs: acceleration; bar ranges much larger than before; **many free bars**; many closes at the bar extreme; volume often **4-5× average**;
  - usually after 2 or more legs, at a significant new high or low;
  - confirmed only by sharp countertrend momentum afterwards;
  - rules: do not buy pullbacks after it; lighten with-trend positions; never trade in the blow-off's direction;
  - a climax-like move out of a range usually continues;
  - examples: **DJIA Sept 2001 and 1929** (free bars below the band, closes on lows); the lows were later retested and failed.
- **3.6** Shallow pullbacks mean aggressive buyers; deep or complex ones mean hesitant buyers. Example: E-mini S&P, Dec 2009.
- **3.7 Simple vs complex pullbacks:** they alternate (rule of alternation). Four simple pullbacks in a five-leg trend are very unusual.
- **3.8 MMO:** D ≈ C + (B − A). Use it as a single-swing target and as the expected end of leg 2 in complex pullbacks. Targets must fit typical swing size.
- **3.9 Three pushes:**
  - three roughly evenly spaced drives after an extended trend;
  - best when the third overshoots the line through pushes 1 and 2;
  - pushes are spaced more closely than earlier highs (example: highs every 15 bars, then pushes 5 bars apart);
  - action: tighten stops; do not add risk on the next pullback.
- **3.10** A pullback against the higher-time-frame trend has a much lower success rate.
- **3.11 Take only pullbacks after a MACD fast-line new extreme; skip those after a divergence.** GS daily, Dec 2009, points A-F:
  - A: new MACD high; buy the pullback that began 6 bars later.
  - B: divergence; skip. Price chopped for about a month.
  - C: buy.
  - D: skip.
  - E: new MACD low; short the bounce.
  - F: divergence; do not short.
- **3.12 Leg count:** each later leg is more suspect; risk less on legs 4-5. Trends of up to 10 legs are rare.
- **3.13 Retracement depth:** pullbacks end around **50%** of the setup leg with a wide band of **25-75%**. Stronger trends make shallower pullbacks.
- **3.14** Trends that cannot pull back: stair-steps, or sliding along the upper band. Mostly intraday.
- **3.15** Good pullbacks are symmetrical, low-activity, with clear boundaries.
- **3.16 Failed pullbacks, three modes:**
  - (1) goes flat; exit, which should be obvious within **4-5 bars**;
  - (2) sharp countertrend momentum through the pullback;
  - (3) stalls near the prior pivot, or slightly beyond it then fails (the most treacherous case).
- **3.17 Failure to break down out of a pullback (with-trend entry):**
  - a complex consolidation in an uptrend;
  - a breakdown with 2 large candles closing well below it;
  - no follow-through;
  - back above the consolidation **within about 2 days**: buy.
  - **Example: E-mini S&P 500**, which added another leg over several weeks.
- **3.18** The first, most conservative pullback target is the setup leg's pivot.
- **3.19 Dow trend states:**
  - higher highs and higher lows = uptrend; lower lows and lower highs = downtrend; otherwise uncertain;
  - two change sequences: a failure to make a new high then a break of the last pivot low; or a higher high followed by a lower low, a lower high, then a break;
  - treat them as alerts, because complex pullbacks give false signals.
- **3.20 MA slope:** a 50-period SMA slope as the trend measure, with an optional flat dead band.
- **3.22 Length of swing:**
  - successively shorter up-swings warn of a top;
  - **the first down-swing longer than the preceding up-swing** (in price or time) is the key change-of-character signal.
- **3.23-3.24 Trend lines and parallel channels:**
  - at the parallel line, get defensive or take partials;
  - consolidation then a push through it means a faster trend;
  - **example: S&P 500 cash weekly**, a channel from mid-2010 with touches in 2011 as reduce or short points.
- **3.25 Two-day trend line (Drummond):**
  - up line from the low of 2 days ago through yesterday's high, extended to today; down line from the high of 2 days ago through yesterday's low;
  - today's intersection is a likely exhaustion or inflection point;
  - projected level [inferred]: 2·H(t−1) − L(t−2), or 2·L(t−1) − H(t−2).
- **3.26 Short trend line under a pullback, break-and-recover:**
  - buy on the recovery; stop under the break bar's low;
  - time-outside limits: weekly bars ≤ about 2 days; daily bars a few hours; 1-minute bars under 30 seconds.
- **3.27** Trend-line breaks often only reset the trend to a shallower slope (fans). Steepening lines signal approach to a climax (IWM intraday example).
- **3.28 Leg character:**
  - a swing **2-3× the average swing** after several swings means overextension;
  - very large bars at the end of a leg mean exhaustion;
  - closes below the bar midpoint in an uptrend show lower-time-frame disagreement;
  - several closes in a row at the bar high mean exhaustion (he calls this statistically verifiable; no data).

### Ch 4, On Trading Ranges
- **4.1** Support and resistance are zones; test with a tolerance band.
- **4.2 Random-line demonstration:** his BIDU intraday "levels" were random lines drawn with the bars hidden; random lines look like support and resistance. **SPY test:** candidate levels (prior-day high/low, pivots, round numbers) against matched random levels.
- **4.3** Plausibly real levels: obvious higher-time-frame pivots, levels tested many times, spike extremes, **the prior day's high and low**.
- **4.4 Random-walk benchmark:** P(target before stop) = stop / (stop + target). Every target/stop pair has zero expected value.
- **4.5** Sloppy levels stay sloppy; clean levels invite stop runs and reversals.
- **4.6 Stop placement:**
  - B: 1 tick beyond the zone (obvious, slippage);
  - **never 2-3 ticks beyond**;
  - C: an arbitrary distance farther out;
  - A: inside the zone, where a hit would very likely mean B also breaks (low slippage).
- **4.7** Clean levels carry real risk of at least **2×** intended; intraday losses of **5-10× intended** are possible. Breaks of these levels gap overnight and the gaps tend **not** to fill.
- **4.8** His own work could not confirm that volume matters for accumulation or distribution; it helps about as often as it hurts.
- **4.9** Spring and upthrust definitions (see 1.1).
- **4.10 Multiple tests:**
  - levels break about as often as they hold;
  - a holding level shows **price rejection**;
  - a spike into a level bounces better than a slow grind;
  - each test weakens it; **after 2 tests be suspicious; at 3 or more, a break is favoured**;
  - going dull at the level warns of a break;
  - RIMM 78-minute and GS 15-minute examples;
  - his reading aid: a 2- or 3-period MA on the lower time frame.
- **4.11 Ranges:**
  - near-random inside, so trade only the edges; the default is continuation of the prior trend;
  - **S&P 500 cash, 26 Apr 2010:** a short if the index closed back below the previous year-to-date high. It was the high for months, and he covered near the Flash Crash.
- **4.12** In box ranges, edge violations are short-lived. Diagonal ranges against the higher-time-frame trend are a common complex pullback.
- **4.13 Triangles:**
  - never fade the **first** breakout;
  - expect continuation, but he says this is not reliable enough for a system;
  - ascending triangles (higher lows into flat resistance) usually break up.
- **4.14** Expanding ranges: avoid.

### Ch 5, Interfaces
- **5.1** Most breakouts fail; indiscriminate N-bar breakouts lose after costs.
- **5.2 Pre-breakout patterns:** higher lows into resistance; a **tight range under 25% of the larger range's height** near its edge; springs or upthrusts at the edges.
- **5.3 Good breakouts:**
  - bar-range expansion, measured as the current range ÷ the range of the previous window (length not given [inferred: 10-20]);
  - positive slippage is a warning (example: filled at $49.98 when expecting $50.05-50.20);
  - immediate follow-through: within seconds intraday, a few days on weekly bars.
- **5.4** The first pullback after a breakout is both the best entry and the failure point. It may re-penetrate the level without failing. His proposed 500-trade split test was not run.
- **5.5** Stops cluster just outside the day's range and at pivots. Example: resistance at $80.00 with stops at $80.01-80.20.
- **5.6 Failure test of a breakout level:**
  - no more than **2-3 bars** outside the level, then strong reversing momentum;
  - best when the bar closes back inside;
  - price rejection within 2-3 bars;
  - variant: a weak reversal bar with reluctant lower-time-frame action.
- **5.7** A flat post-breakout consolidation outside the old range is constructive. Failures come as sharp momentum out of the wrong side, or at a second test of the extreme.
- **5.8 Failure pullback:** A breakout, B pullback, C sharp counter-leg, D first pullback after C. **Short at D.**
- **5.9 Trend to range:**
  - trends end through a failed pullback, usually after a divergence and 3 or more pushes;
  - three forms: a small range; a failure test at the extreme; a failure-pullback sequence where the second thrust often exhausts at the MMO.
- **5.10** Reversals into opposite trends are uncommon. If the higher time frame is in an uptrend and the trading-time-frame range holds near highs, do **not** short a break of the range low.
- **5.11 Best reversal setup:**
  - the daily is in a complex pullback in an uptrend near its MMO;
  - the intraday shows a **selling climax** (free bars below the band, expanding ranges, closes on lows);
  - go long on the intraday reversal.
  - Wheat 1996 parabolic example: free bars, then collapse.
- **5.12 After exhaustion:** large climaxes rarely continue; small ones lead to a two-leg consolidation then continuation. Two opposite impulses in a row lead to a triangle; avoid.
- **5.13 Last gasp:** after an extended run and a top formation or long consolidation, a probe just above the prior highs that falls back below; short (Disney example).
- **5.15 Change of character:** the first down-swing larger than the preceding up-swing.
- **5.16 Failed reversal:** a breakdown below a complex-pullback low that re-closes above leads to continuation.

---

## 4. Chapters 8-9: trade and risk management (from a helper's full reading)

### Chapter 8
- **Horizon rule:** a signal's edge horizon sets target and time-stop distance; stops sit outside the time frame's noise.
- **Initial stops:**
  - fixed % (10% or 20%) is poor;
  - volatility-based: N × average daily range or N × 1-day σ;
  - structure: below the nearest pivot low, or the penultimate one with smaller size;
  - **an initial stop is rarely under 2 ATR and sometimes over 4 ATR** (ATR period not given).
- **Scale-out plan:**
  - **25-33% at +1R** via a limit placed at entry, GTC, including pre- and post-market (stops are not active outside RTH);
  - **by +2R, reduced to 1/3-1/2 of the original size**.
- **Backtest fill rule:** a limit fills only if price trades **at least 1 tick through** it.
- **Targets:** place them slightly inside visible levels (session high/low, 52-week high/low, pivots).
- **Trailing stops:**
  - 20/50/100-period MA (he calls these poor);
  - trend-line break with confirmation;
  - Wilder SAR (default 0.02/0.20 [inferred]);
  - chandelier (k ATR from the extreme; 3 [inferred]);
  - price-action exits: first down close, the low of 3 days ago, 2 down closes, a daily ATR cap.
- **Testable claim:** in stocks, exiting after **3 consecutive down closes** is bad because a bounce is usually due.
- **Breakeven rules:** at +1R, move the stop to about entry. After the 2R target fills, put the remainder's stop at entry.
- **Parabolic run:** trail the stop under the **prior day's low** daily (Silver example).
- **Trend stops:**
  - below the highest pivot low (tight) or the second-highest (wide), on a **closing basis**;
  - re-enter if an intraday stop-out reverses by the close.
- **Ranges:** do not tighten stops inside them.
- **Never widen a stop** beyond the original 1R.
- **Gap through the stop:**
  - if price rallies from the open, set the stop under the day's low;
  - if it keeps falling or **breaks the opening range**, exit at once (an all-day downtrend is likely);
  - claims (no numbers): most equity gaps fill; the day's high or low forms early.
- **Time stop:** exit if the profit threshold is not reached within a window (window not given). Claim: the best trades work immediately.
- **Partial losses:** do not take them; exit fully instead.
- **Pyramids:** reverse pyramids are rejected; a proper pyramid uses decreasing units (20/16/12). Re-entry plan: unit 1, half off, unit 2, so 1.5× net, half off again.
- **Portfolio caps:**
  - correlated stocks: total risk ≤ **2-3X** (X = per-trade risk %);
  - correlated futures: **1.5-2X**;
  - all-stops-hit daily cap, e.g. **5X**.
- **Volatility spike indicator:** today's change ÷ σ of the last **20** daily changes; flag beyond ±3σ.
- **Intraday range-position indicator:**
  - close%range = (last − low) / (high − low);
  - open%range likewise;
  - red at ≤ 20%, green at ≥ 80%.
- **Execution:**
  - marketable limits; one side of each trade by limit;
  - cost example: a 0.10 target / 0.10 stop with 0.02 cost per side becomes +0.06 / −0.14.

### Chapter 9
- **Stop rule:** the stop is never closer than **one average bar range** of the traded time frame.
- **Kelly:** f = (Odds·P_win − P_loss) / Odds. For P = 0.5 and payoff 1.2:1, f = **8.333%**.
- **Fixed fractional:** under 1% is very conservative; 3% or more is extremely aggressive.
- **Drawdown recovery:** D / (1 − D). 20% needs 25%; 50% needs 100%.
- **Size:** size = dollar risk ÷ |entry − stop|. Example: $1,000 / $2.50 = 400 shares.
- **Monte Carlo setup (Tables 9.1-9.6):**
  - P(win) = 0.5, +1.2R / −1R, so EV = +0.1R;
  - 250 trades, 1,000 paths, $100k start;
  - common random numbers across columns; ruin at ≤ $0; flag for a 75% drawdown.

**Fixed-dollar risk per trade:**

| Risk per trade | $2k | $3k | $4k | $5k | $6k | $8k | $10k | $25k |
|---|---|---|---|---|---|---|---|---|
| Mean terminal | 149,259 | 173,854 | 198,286 | 221,894 | 243,140 | 281,387 | 314,822 | 463,980 |
| Median terminal | 152,000 | 178,000 | 204,000 | 230,000 | 242,800 | 290,400 | 338,000 | 310,000 |
| CV | 0.23 | 0.29 | 0.34 | 0.39 | 0.45 | 0.55 | 0.64 | 1.12 |
| Bankrupt | 0.0% | 0.1% | 0.7% | 2.2% | 5.0% | 11.0% | 17.6% | 47.7% |

**Fixed-fractional risk:**

| Risk per trade | 2% | 4% | 8.333% (Kelly) | 10% | 12% | 25% |
|---|---|---|---|---|---|---|
| Mean terminal | 163,033 | 263,545 | 711,375 | 1,014,163 | 1,508,351 | 5,280,790 |
| Median terminal | 158,317 | 222,225 | 307,825 | 300,832 | 262,485 | 5,630 |
| CV | 0.35 | 0.74 | 2.01 | 2.78 | 3.98 | 15.11 |
| Terminal drawdown ≥ 75% | 0.0% | 0.0% | 4.6% | 8.0% | 15.6% | 66.5% |

- At 2%: skew 0.95, kurtosis 4.3, lognormal.
- **Random sizing:** risk drawn from U[0, 8%] (mean 4%) underperforms a constant 4%. Means 262k / 257k / 254k against 263.5k; medians 187-198k against 222k.
- **Other limits:** try new markets at about 1% of normal risk ($50 instead of $5,000). Correlated positions add up: 4 × 3% = 12%.

---

## 5. Chapter 10: trade examples (from a helper's full reading, with images)

### House rules
- Fixed initial stop, never moved away; 1R = entry minus stop.
- **First target 1R; book 25-50% there** (20% when aggressive, 50% when worried).
- The same % risk within a trade class.
- Failure tests and post-climax Antis at about **half** risk.
- A wider-than-structural stop means a smaller size (ZAGG 11.25 against a structural 11.75; AMZN under 190 against 191.50).

### Index example: E-mini S&P 500 daily, Jan-Jul 2010 (Ch 10 > Trend Termination > Failure Test, Second-Day Entry; Figs 10.21-10.22)
- **Setup:**
  - a yearlong uptrend;
  - no strong down move first, but several lower-time-frame divergences;
  - bar A closes slightly above resistance (about 1,186 back-adjusted).
- **Entry:** the next day trades higher, then closes back below the old highs. **Short on that close** (≈ 26 Apr 2010 [inferred]).
- **Stop:** at that day's high, **slightly less than one average day's range** from entry. Risk reduced.
- **Outcome:** the next day exceeded 1R; then the 6 May 2010 Flash Crash. Cover part or all into windfall moves.

### Other examples, as codeable rules
- **Pullback breakout entry** (PAY, ZAGG): enter on a break of the prior bar's high or low, or the close of that bar, ideally after 1-2 small-range bars.
  - PAY: a short after a weekly buying climax with 2 weekly free bars.
  - ZAGG: entered despite a 5th leg and a divergence, because it was a relative-strength leader.
- **News gap to target:** take the partial anyway; gaps bring volatility, not a new trend.
- **Lower-time-frame climax entry** (Silver): after a 60-minute selling climax to the bottom of the daily range, 2 compression bars, then buy the breakout. Tight stop under the consolidation.
- **Do not buy pullbacks right after a buying climax.**
- **High and tight** (AMZN):
  - a strong 1-3-bar thrust, then about 2+ tight bars near the extreme; buy the breakout;
  - it should work fast; scratch if it goes flat;
  - accept gap fills.
- **Nested pullback** (Coffee): a small pause during a breakout drive; buy strength. The stop is a bit wider because volatility expands after contraction.
- **Complex pullback** (EURUSD, T-Notes):
  - tighter stop than for a simple pullback;
  - exit if a new countertrend swing starts;
  - entry: a press below the lower parallel line (small climax), then buy strength the next day;
  - trade location matters: entering on C's close left the target unreached.
- **Pullback failures:**
  - at the previous swing, choose one consistent rule: partials at resistance, a stop under A, or breakeven;
  - strong countertrend momentum: tighten after the 2nd close in favour;
  - goes flat: scratch (about 6-8 bars in the example [inferred]).
- **Failure test, other forms:**
  - entry only on the new-extreme bar or the next bar, best on the close;
  - after a consolidation **3-4× longer than the trend's usual 5-8-bar consolidations**, near the extreme;
  - after a climax (three pushes, parabolic, several free bars), wait for the first reversal, then the failure test.
- **Failure-test failures:**
  - 1R should come within **3-4 bars** (often bar 1);
  - re-enter on a second failure (LBTYA: B's high exceeded A's, short again on B's close);
  - trade at half size;
  - keep GTC profit orders working outside RTH.
- **Parabolic management** (Silver): trail the stop just under the **prior day's low, every day**; out the day after the top.
- **Climax checklist** (Cotton): mature trend, steeper legs, several thrusts above the channel, MACD divergence, many free bars, then a failure-test short. Many big moves offer no entry; do not invent one.
- **Anti** (AG, BIDU, EURUSD):
  - the setup thrust is out of character: a bar breaking the MA, a new MACD extreme, a leg longer in price and time;
  - then a slow, reluctant pullback; enter on a break of the prior bar's low (for a sell);
  - stop near (the bounce extreme) or far (the trend extreme), never in between;
  - a **2-bar setup leg is a warning** (YGE failure).
  - Remark under Anti 3: **a single stock or stock index is more prone to a small reversal after a large up day; FX is not.**
- **Support and resistance:**
  - spring entry with the stop beyond the spring low (VHC);
  - if an add fails, exit **more** than you added;
  - first pullback after a breakdown (JPM): the ideal exit is a failure test on the **3rd attempt** at new lows;
  - post-breakout pullbacks are rarely complex; use tight stops from the pullback's own shape (DFS).
- **Asset classes:** FX trends best, commodities in the middle, equities are the most mean-reverting.
- **Time of day:** no rules in this chapter.

---

## 6. Chapter 12 and Appendix C (from a helper; numbers transcribed and recomputed)

### Method
- Per system: N, Sum, Mean, SD, average win, average loss, win %, and a one-tailed t-test p.
- %R = P&L ÷ initial risk.
- Data: 68 trades, 4 systems (A-D), 3 months, $100k account.

### Table 12.1: net P&L ($)

| System | N | Sum | Mean | SD | Avg win | Avg loss | Win % | p |
|---|---|---|---|---|---|---|---|---|
| A | 29 | −2,531 | −87 | 616 | 456 | −528 | 44.8% | 0.226 |
| B | 17 | 5,109 | 301 | 515 | 557 | −314 | 70.6% | 0.014 |
| C | 16 | 1,109 | 69 | 653 | 361 | −1,194 | 81.3% | 0.339 |
| D | 6 | −529 | −88 | 479 | 468 | −366 | 33.3% | 0.336 |
| All | 68 | 3,158 | 46 | 600 | 456 | −538 | 58.8% | 0.263 |

**Note on A and D:** their printed p-values are for the observed (negative) side, not for mean > 0.

### Table 12.2: %R (multiples of initial risk)

| System | Sum | Mean | SD | Avg win | Avg loss | p |
|---|---|---|---|---|---|---|
| A | 2.9 | 0.1 | 0.8 | 0.8 | −0.5 | 0.249 |
| B | 13.5 | 0.8 | 0.8 | 1.2 | −0.3 | 0.001 |
| C | 6.7 | 0.4 | 0.7 | 0.7 | −0.8 | 0.013 |
| D | 0.1 | 0.0 | 0.6 | 0.6 | −0.3 | 0.463 |
| All | 23.2 | 0.3 | 0.8 | 0.9 | −0.4 | 0.000 |

### What the tables show
- Initial risk per trade varied from **$199 to $1,790** (0.2-1.8% of equity), which hid the edge in raw dollars.
- Pro forma at 1% fixed fractional: **$22,935** against the actual **$3,158**.
- Longest losing streak 8; longest winning streak 13 [computed].

### Control charts
- **SD control chart:** a 20-period lookback (10-50 useful) for the MA and SD of per-period P&L, **lagged one period**, with bands at ±2.5 SD (1.5-3.0 useful).
- **Range chart:** the 20-period rolling high and low.
- **Win-ratio chart:** a 20-period rolling win rate.

### Appendix C
- 68 rows with columns: ID, system, position value, initial risk, net liq, net P&L, %R, % of position value, pro forma.
- No dates, instruments or directions.
- A helper transcribed it fully and recomputed every figure in Tables 12.1 and 12.2 to within $1-2 rounding. The full transcription is available if wanted.

---

## 7. Recommended SPY / SPX tests, in priority order (all rules above, with Grimes's own numbers)

1. **Failure test at the prior-day high/low and at N-day highs/lows**, intraday and daily (1.1, 5.6, R6):
   - probe beyond the level, close back inside on the same or next bar;
   - enter on the close; stop at or just inside the extreme;
   - 1R partial; scratch if 1R is not reached in 3-4 bars;
   - re-enter on a second failure.
   - His only index trade example is the daily S&P second-day version.
2. **Keltner 20-EMA ± 2.25 ATR events:**
   - fade a close outside the band;
   - after a close outside, enter at the EMA in the band's direction;
   - fast-line hook after a lower-band pierce with no divergence;
   - free-bar clusters as climax flags.
   - First check SPY's inside% and free-bar% against Table 7.1, including the random-data row.
3. **MACD 3/10/16 rules:**
   - fast-line 40-bar decile pop, then a pullback entry;
   - divergence only after a zero touch, reset by a return to the 20-MA, a zero cross or 10 bars;
   - fast < 0 while slow > 0, then a hook up;
   - skip entries when the fast line is extended.
4. **Anti on 5- and 30-minute SPY** (his Fig 6.14 is 30-minute SPY):
   - change of character (a countertrend leg longer than the prior up-swings plus a MACD extreme);
   - first pullback entry; MMO target; near or far stop.
5. **Pullback quality filters:** not the 3rd or later leg (intraday index trends rarely exceed 3 legs), no divergence, no climax, retracement 25-75%, no 3 or more support tests, not far from the EMA.
6. **Breakout base:** sub-range under 25% of the larger range near its edge, against plain N-bar breakouts. The breakout-bar range ratio as a filter.
7. **Claims to test directly:**
   - small reversal in a stock index after a large up day;
   - several closes at the bar high mean exhaustion;
   - gap-fill rate and early timing of the day's high or low;
   - opening-range break after a gap down leads to a trend day;
   - a bounce after 3 down closes;
   - levels break about as often as they hold, with the break probability rising after the 2nd test;
   - prior-day high/low against random levels, scored on the stop/(stop + target) benchmark;
   - the two-day trend-line exhaustion level.

### Parameters Grimes never gives (need search ranges)
- ATR length for the Keltner channel and for the 2-4 ATR stops.
- The pivot/swing definition.
- The time-stop window.
- The opening-range length.
- The chandelier multiple and SAR factors.
- "Far from the MA".
- The 50-SMA slope dead band.
