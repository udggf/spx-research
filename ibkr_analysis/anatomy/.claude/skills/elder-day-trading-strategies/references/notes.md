# Notes: Andrew Elder, "Day Trading Strategies (Book 2)" (e-book, copyright 2020)

Source text: `D:\0dte\ibkr_analysis\anatomy\books_text\elder_day_trading.txt` (read in full, 25 Nov 2026).
Author: "Andrew Elder". This is NOT Dr Alexander Elder ("Trading for a Living").

**Citations.** The e-book text has no printed page numbers. Every rule below is cited by chapter number and
section heading ("Intro" = the unnumbered opening sections before Chapter 1).

**Reader's verdict (my judgment).** A low-quality compilation. The voice, market and currency change from chapter to
chapter (US stock day trader, forex trader quoting "pence", a European futures scalper quoting euros, a 2018 crypto
chartist), several chapters do not match their titles, and some passages read as machine-rewritten ("File Fund" for
index fund, "average accurate range" for average true range). Not one claim is backed by data, a back-test or a
source table. A few chapters contain usable beginner-level rules of thumb (risk limits, event blackout, scale-out,
momentum stock filter, a fixed dollar profit goal for long options). There is no rule for SPY / SPX options that is
both exact and evidenced. Treat every strategy here as an untested idea.

---

## Key rules and facts

1. Quality: general advice, no data, several factual and arithmetic errors (see Cautions). (whole book)
2. ABCD pattern: after a surge A -> new high B, wait for a pullback low C that holds above A; buy near C; stop just
   under C; sell half near D (the next push up; the text never defines D), move the stop to break-even, sell the
   rest at target or when momentum fades. (Intro, "ABCD Pattern")
3. Scale-out template: 800 shares -> sell 400 at target 1 and move stop to break-even -> sell 200 at target 2 ->
   hold 200 until stopped. Beginners keep size under 1,000 shares. (Intro, "Managing Your Day Trades")
4. Scaling in is not for beginners; it differs from averaging down a loser, which "can wipe out" a small account.
   (Intro, "Managing Your Day Trades")
5. Risk per trade: at most 1% of capital (Ch 1, "Trading on the Stock Market" and "FOREX Markets"); Chapter 3 says
   2% is too high for beginners and sets 0.25% or less (Ch 3, "Average Risk Percentage"). The book contradicts itself.
6. Position risk = shares x (entry - stop). Example 500 x ($20 - $19) = $500. (Ch 1, "Trading on the Stock Market")
7. Drawdown limits: monthly about 2-3% of the account, weekly about 1%, daily = a set number of losses, not a
   percentage. Stop trading for the period when a limit is hit. (Ch 3, "Risk Limits")
8. Gain protection: after two or more winners or a session gain above about 0.5%, stop for the day if the gain falls
   back under 0.25% or after two more losses. (Ch 4, "Trading Plans", Risk Limits)
9. Aim for a payout ratio (average win / average loss) of 2; a lower payout needs a high hit rate; hit rate can be
   raised by cutting the payout. (Ch 4, "Trading Plans", Technical System)
10. Event blackout: for scheduled events (earnings, elections / special events, interest-rate announcements, nonfarm
    payrolls) a beginner stops trading 1 hour before and resumes 1 hour after. Open trade near its target: take the smaller profit
    before the event. Near its stop: close it before. In the middle: hold through. (Ch 4, "Trading Plans", Events)
11. Journal fields: date, instrument, entry, stop level, stop distance, size, entry reasons, exit reasons, exit date,
    P/L, mental state at entry and exit, plus screenshots incl. the higher time frame. Review after a 30-minute
    break at the end of each session. (Ch 4, "Journals")
12. Moving averages: a 9-period EMA crossing above the 20-period EMA is read as the start of an uptrend, below as a
    downtrend (one hand-picked Apple daily chart). (Ch 5, "Moving Averages")
13. Bollinger bands = simple moving average +/- 2 standard deviations; suggested use: put sellers pick strikes from
    the band values (selling puts outright is outside the owner's no-margin rule). (Ch 5, "Bollinger Bands")
14. Flags and pennants sit mid-trend, last about two weeks on average and come with falling volume; if volume does
    not fall, suspect a reversal. (Ch 6, "Flags and pennants")
15. Breakouts: trade only with the trend, near structure (support / resistance), and after a "buildup" (tight
    congestion at the level). Do not trade them against the trend or far from structure (no place for the stop).
    (Ch 12, opening)
16. Trend health: more and stronger counter-trend bars = weaker trend; a "turning point" is a major swing level
    defended several times; keep the bias until that level breaks decisively, then flip. With a doubtful trend use
    no option beyond the near month. (Ch 14, "Counter Trend Participation", "Turning Points")
17. Options allocation: no more than 15% of the total portfolio in options. (Ch 13, "How to avoid costly mistakes")
18. Long straddle / strangle break-evens: call strike + both premiums on the upside, put strike - both premiums on
    the downside. Worked 30-day straddle example on a $100 stock costs $686. (Ch 15, "Strangles", "Straddles")
19. Momentum stock filter: float under 100 million shares, relative volume at least 2x average, price above its
    moving average on the daily chart, ideally a catalyst. (Ch 24, "Momentum stock anatomy")
20. Momentum exits: set a profit target before entry and take it; if the trend proves stronger than expected, sell
    half instead and set a new target for the rest; before the target, the first
    candle that closes red = exit; after half is sold, hold through the first red candle unless the stop is hit; a
    sudden "extension bar" = take profit at once. (Ch 24, "Exit indicators to watch")
21. Options rule 7: if a long option position is up 100%, sell it. (Ch 27, "Rule for Success #7")
22. Long call selection: slightly out of the money (strike $1-2 above the share price) with "reasonable" time left,
    or in the money for a cushion. (Ch 28, "Buying Calls")
23. Profit goal for long options: a fixed dollar amount per contract; the author uses $50, conservative $30, and
    advises against holding for $100. Pick one number and always take it. (Ch 28, "Setting Profit Goals")
24. News: buy the option the day before a scheduled release (jobs report, GDP) rather than chase after it; index
    products such as DIA are suggested. The author admits the guess can be wrong. (Ch 28, "Market Awareness")
25. Pattern day trader: with under $25,000 make no more than 3 day trades per 5 trading days. (Ch 28, "Day
    Trading?"; Ch 1, "Trading on the Stock Market")

---

## Chapter notes

### Intro (unnumbered sections)
- Argument: a day trader needs chart patterns, indicators (VWAP and moving averages are named, never specified) and
  price action; ignores fundamentals except the "catalyst" for a big move. Claims over 60% of volume is algorithmic
  and that retail traders should hunt heavily traded gappers. No source.
- "Managing Your Day Trades": scale-out template (key rule 3); scaling in 400/400 or 100/200/500; warning on
  averaging down. Claim that two traders on opposite sides of a stock "more often than not" both profit: anecdote.
- "ABCD Pattern": steps as in key rule 2. Example OPTT 2016: $7.70 (A) to $9.40 (B) on a $50 million deal, then C
  held and volume spiked near D. One hand-picked example. The author says it works because many traders watch it
  (self-fulfilling), no numbers.
- "Bull Flag Momentum": pole of large candles, then small sideways candles; buy in the quiet phase, sell in the
  wild phase; do not chase. No entry trigger, stop or target is given (the section stops).

### Ch 1 Know the Market
- Losing streaks are normal even for experienced traders; hence capital rules.
- US stock day trading: $25,000 minimum, $30,000 suggested as a buffer; four day trades in a week makes one a day
  trader; max risk 1% per trade; leverage about 4:1.
- Futures: start with $1,000-2,500; daily range "10-40 points". Forex: about $500; $2,000 account -> risk $20.
- "Why Day Trade Options": low cost, large percentage gains, no need to exercise; downsides named: time value limits
  short-term moves, lower liquidity, wider bid / ask spreads.
- Option indicators listed without rules: put / call ratio (high = bearish), money flow index, open interest, RSI,
  Bollinger bands.

### Ch 2 Risk management; stop loss and take profit
- Despite the title there is nothing on stops or targets. It is generic corporate risk management (identify,
  analyse, control: transfer, avoid, retain) and a psychology passage on greed, fear and regret.
- Only usable rule: fix in advance the amount you may win or lose in a day and stop when it is reached.

### Ch 3 Quantitative and qualitative risk
- Track hit rate, payout ratio, average risk %, drawdown, max drawdown, recovery period.
- Risk 0.25% or less per trade as a beginner; ten losses = 2.5% down.
- Claim: a 35% hit-rate strategy has a 91% chance of ten losses in a row. No number of trades is stated. My check:
  the chance of one given run of ten is 0.65^10 = 1.3%; a run somewhere reaches about 91% only over about 500 trades
  (19% over 50, 37% over 100, 62% over 200).
- Claims: an account down more than 10% is "99% unlikely" to recover; funds that lose 10% are shut; monthly
  drawdown limits 2% (fund managers) and 4% (prop traders). No source. The 99% figure is false as stated.
- Limits: key rule 7. A recovery period shorter than the drawdown period is the sign of a robust strategy.
- Qualitative: exercise (finish hours before trading), light meals, enough sleep, no alcohol, entries must be an
  automatic go / no-go decided by preparation.

### Ch 4 Trading plan, journals, training
- Plan contents: instruments (start with one), session times (open = most liquid and most volatile; midday slow;
  activity returns late), capital and risk per trade, limits and gain protection (key rule 8), technical system,
  events (key rule 10), review, practice.
- Beginners: no partial exits (contradicts the Intro's scale-out); payout target 2.
- Avoid stocks whose price moves on a chief executive's tweets.
- Journal and review: key rule 11. "Training" section is one paragraph and breaks off.

### Ch 5 Technical analysis
- Trend line through the lows; support / resistance: buy at support, stop slightly below, sell near resistance.
- Candles; a large opposite candle on above-average volume after a long move hints at a turn; engulfing = larger
  candle of the opposite colour, "usually" a reversal.
- 9 / 20 EMA cross (key rule 12); Bollinger bands (key rule 13); Apple example values: mean $194.38, upper
  $206.05, lower $182.71.
- The chapter ends by saying technical analysis is of doubtful use to long-term investors: it was written for a
  stock-investing book, not a day-trading one.

### Ch 6 Chart patterns
- Flags / pennants (key rule 14); head and shoulders (bearish; the garbled text expects a steep drop once price
  reaches the right shoulder, and gives no neckline-break rule);
  inverse head and shoulders; cup with handle (buy as the handle forms); ascending triangle (bullish continuation);
  descending triangle (bearish); symmetrical "bullish triangle" (break of the upper line); triple bottom (reversal
  after the third low).
- Gann angles: 1x2 = one price unit per two time units, 1x1 = equal (45 degrees on a square-scaled chart), 2x1 =
  two price units per time unit; also 1x4, 1x8, 4x1, 8x1; clusters of angles mark support / resistance.
- No entry price, stop, target or success rate for any pattern.

### Ch 7 Fundamental analysis (forex)
- Forex only: establish a currency's baseline, identify boom / bust phase (boom = low volatility, high liquidity),
  watch central-bank rates, compare with history, prefer smaller leverage near a phase change. Nothing for index
  options.

### Ch 8 Range or channel trading
- Opens by calling the range strategy the "average accurate range (ATR)". This is wrong: ATR is average true range,
  a volatility measure, not a range strategy.
- ATR ideas given: ATR says nothing about direction; volatility cycles low -> high -> low; a multi-year low in ATR
  suggests an expansion (breakout) is near; trail stops by a multiple of ATR (no multiple given); once price has
  travelled its usual range for the period (example 300 pips over three weeks) expect exhaustion.
- Range trade: buy at established support, sell before resistance, take the limited profit and repeat; ranges end
  in a breakout. No stop distance or confirmation rule.

### Ch 9 News trading and "other strategies"
- News: act early in the session; insider trading and talking a stock up or down are illegal.
- Scalping is described as profiting from the bid / ask spread being wider or narrower than usual, with the
  supply / demand logic reversed. Not usable.
- Momentum: confirm the move exceeds normal swings, "wait for a gap", enter, place the stop at once, hold most of
  the day. Pivot points: here just buying at the chart's lows and selling at its highs (no pivot formula).

### Ch 10 "Pairs Trading"
- Actually currency-pair basics (base / quoted currency, long / short). Shares of forex turnover: EUR/USD 28%,
  USD/JPY 14% (no date or source). Major, minor (no USD), exotic pairs. Short note on asset classes.

### Ch 11 Intraday scalping
- Mostly intraday vs multiday holding. Intraday rules give thousands of historical trades to study versus 20-50 for
  position rules, so results are easier to tell from luck (a sound point). Close multiday trades before the Friday
  close to avoid weekend gaps. The author mentions his "quantitative analyses" and courses; none are shown.

### Ch 12 Breakout and other strategies
- Breakout conditions (key rule 15). "Breakout strategy": place an order above the recent high (or around the low)
  when the market is trending; it fails in ranges.
- Retracement: sell rallies and re-buy dips inside a trend "until no longer sure". Pivot points: buy the low, sell
  the high. Pairs trading: long one stock and short another in a sector; the book says this lets you "turn a profit
  regardless", which is wrong. Contrarian: buy what has fallen, sell what has risen; low P/E names.
- No numbers anywhere in the chapter.

### Ch 13 Options market
- Lists of magazines, newspapers and newsletters. Mistakes to avoid: over-investing (max 15% of portfolio in
  options), no research, not adapting to conditions, no exit plan (price targets both ways plus a time limit).

### Ch 14 Market mood: trends and ranges
- Best-argued chapter. Trends start with one-sided order flow and few counter-trend bars; later, pullbacks get
  deeper and stronger; equal two-way flow means the trend is over or pausing: stop using trend strategies.
- Turning point: a major swing support / resistance level defended repeatedly (FTSE example zone 6427-6349). A
  decisive break flips the bias; the level then acts as resistance. Wicks on the candles testing a level show the
  defenders' strength. Do not change bias before the break.
- Options use: near-month options only when a turn is likely; trend-duration estimate matters for calendar
  ("horizontal") spreads; bullish structures near a channel's bottom with the channel top as the target. The text
  calls one of these a "collar", which is the wrong name (a collar needs stock).
- Discretionary; nothing codable without defining "strong bar" and "decisive break".

### Ch 15 Options strategies
- Opens by saying it now leaves "the world of selling options": refers to a chapter this book does not contain.
- Strangle: buy a call and a put, same expiry, different strikes; break-evens in key rule 18.
- Straddle example: stock $100, 30-day at-the-money call $344 + put $342 = $686. Ten days later at $107: call $766,
  put $65, sell for $831, profit $145. At $92: call $39, put $837, sell for $876, profit $190. Risk named: the move
  may be too small while both options lose time value. Note the example needs a 7-8% move in ten days.
- LEAPS (said to expire two years out): Apple $195-strike two-year call $28.28 ($2,828) vs $19,422 for 100 shares.
  Buy an in-the-money LEAPS call and sell shorter calls against it. Second example ($190 strike for $3,479, stock
  $194 -> $200, "saving $10 a share" by exercising) ignores the $34.79 premium paid; misleading.
- Married put: 100 Apple shares at $191 plus a $190 put for $4.10; if the stock falls to $170 the loss is $5.10 a
  share instead of $21.
- Spreads (stated as overview only, "level 3"): put credit spread when neutral to bullish, call credit spread when
  neutral to bearish (max profit = net credit, loss capped); bull call spread for a small rise; bear put spread;
  iron condor = put spread + call spread, four strikes, same expiry.
- Errors: iron butterfly is described as a bear call spread plus a "bear put spread" (it is a bear call spread plus
  a bull put spread sharing the middle strike); the "diagonal" described (buy the nearer, higher-strike call, sell
  the longer, lower-strike call for a credit) is a short diagonal that leaves a short call uncovered after the
  near one expires. No entry, strike-selection, exit or adjustment rules for any spread.

### Ch 16 Futures market
- Margin example: S&P 500 at 1400, contract value $350,000 (the old $250 multiplier), initial margin $21,875. At
  1500 the gain is $25,000; at 1390 the loss is $2,500. The book then says a fall to 1300 loses $50,000: the correct
  figure is $25,000.
- Corn: buy at $2.40, 5,000 bushels, $500 margin; at $3.40 the profit is $5,000 (printed as "$17000 - $14000";
  should read $12,000). Soybeans short $5.00 -> $3.50: $7,500 on $1,000 margin.
- Basis, calendar-spread and hedge trades defined. Claims it is "impossible to imagine" one event hitting all
  commodity markets at once: false (2008).

### Ch 17 Market and broker (European scalper)
- Scalps mini-DAX and e-mini Dow futures; prefers exchange-traded futures to CFDs (broker is the counterparty,
  spreads widen, slippage). Costs: an extra half point at 1 euro a point over 600-800 trades a month = 300-400
  euros. Data fees about 20 + 25 euros a month. Needs at least 12,000 euros to scalp two mini lots; under 5,000
  euros use tiny CFD size. Keep two brokers and a phone as backup; trade no more than two markets.

### Ch 18-19 Stock market basics
- Beginner investing text, partly garbled by rewriting. Says a crash is a fall of 10% or more (Ch 18) and later that
  a correction is a 10% drop (Ch 19); bear market = 20% fall. Says the bull market began in the "first quarter of
  2019" (should be 2009). October 1987: 23% one-day fall. S&P 500 about 7% a year: $1,000 -> about $7,600 in 30
  years. Ned Davis: a bear market about every 3.5 years, lasting about 15 months. Suggested mix: 90% index fund, 10%
  individual stocks. Current ratio below 1 and debt ratio above 1 as warning signs.

### Ch 20-22 Forex platforms, commodities, crypto
- Forex: platform choice (MetaTrader 4 / 5, NinjaTrader, TradeStation) and account opening. Nothing tradable.
- Commodities: fundamentals are slow and the data late; one crude-oil contract moves $1,000 per $1; shorting oil at
  $100 in 2008 meant about a $50,000 drawdown before being right.
- Crypto: chart commentary dated May 2018 (bitcoin about 7,000, target zones 5,500-5,600 and 12,600; Ethereum
  mid-channel about 300). Stale forecasts, not rules.

### Ch 23 Tools
- Screeners, auto-trading (says over 70% of trading was automated in 2014; the Intro says over 60%), streaming
  quotes, news feeds. Stops: just below the prior support level, or just below a moving average (no period given).
  Penny stocks = under $5 (SEC); thin and illiquid; Level 2 shows market-maker orders.

### Ch 24 Momentum trading
- Filter (key rule 19) and exits (key rule 20).
- Screens: "steady volatility" = moved at least 5% every day for the last 50 days (75 or 100 better), monthly
  volume above 4 million shares, leveraged ETFs excluded; nightly list = biggest movers of the day with average
  volume above 1 million; avoid names with news due before the next session until the news is out.
- Screener prices quoted (StockFetcher $8.95 a month, Chartmill credits, Stock Rover $250 a year): dated.
- Claims momentum is the only way to "reliably guarantee" a profit and that a 30% mover can be found each day:
  hype, no evidence. Small-float stocks only; does not apply to SPY.

### Ch 25 Common mistakes
- Over-trading (novices: one or two trades a day), no plan, expecting too much too soon, changing strategy often,
  not reviewing trades, ignoring correlations (two positively correlated positions on opposite sides), greed.
  Program stops and targets into the platform.

### Ch 26 Diversification
- Hold 25-30 securities across asset classes, regions and currencies; correlations rise in crises; rebalance.
  Says security selection and timing explain only about 6% of the variation in results (an unsourced echo of the
  asset-allocation studies). Says a diversified portfolio leaves "only" profitable outcomes: false. Irrelevant to
  a single-product options account.

### Ch 27 Options day-trading rules
- Promises 11 rules; only 9 are printed: (1) realistic expectations, (2) start small after paper trading, (3) do
  not over-trade, (4) sleep 7-9 hours, eat, exercise, (5) pre-market checklist: support / resistance, overnight
  news, volume, planned exits for losers, seasonality by weekday and month, (6) daily performance review, (7) take
  a 100% gain, (8) watch volatility: straddles and strangles for volatile markets; historical volatility loosely
  defined as the last 12 months, (9) use the Greeks (named, not explained).
- Claims the best options traders win about 80% of trades: no source.

### Ch 28 Trading with the trend (long calls and puts)
- Buy a call when a rise is expected; strike choice as key rule 22. Says options "magnify" stock moves by 100
  (sloppy: the multiplier is 100 but the option moves by delta).
- Market awareness: news drives trends; best case is buying the option the day before a scheduled release; says a
  good jobs report "is going to" lift the Dow and S&P 500 by large amounts (not reliable); buying after the release
  is hard because prices move too fast. Candles and moving averages can give false exit signals.
- Profit goal: key rule 23. No stop-loss rule and no time stop are given for the option.
- Pattern day trader: key rule 25. The book suggests buying slightly different strikes to avoid the day-trade
  count; my judgment: wrong, each contract opened and closed the same day is its own day trade.
- Puts: the same, for down-trends.

### Conclusion
- Lists strategies the book never describes (reversal trading, moving-average trading, opening-range breakouts,
  "one stock in play", "fallen angel"). Further sign the text was assembled from other material.

---

## Formulas and rules of thumb

| Item | Formula / number | Where |
|---|---|---|
| Position risk | shares x (entry - stop); 500 x $1 = $500 | Ch 1, Trading on the Stock Market |
| Max risk per trade | 1% of capital (Ch 1); 0.25% or less for beginners (Ch 3) | Ch 1; Ch 3 |
| Ten losses at 0.25% | 2.5% drawdown (at 2%: 20%) | Ch 3, Average Risk Percentage |
| Drawdown limits | month 2-3%, week about 1%, day = number of losses | Ch 3, Risk Limits |
| Gain protection | up 0.5% or 2+ winners -> stop if gain falls under 0.25% or after 2 more losses | Ch 4, Trading Plans |
| Payout ratio target | average win / average loss = 2 | Ch 4, Trading Plans |
| Event blackout | no trading from 1 h before to 1 h after scheduled events | Ch 4, Trading Plans |
| Scale-out | 1/2 at target 1 (stop to break-even), 1/4 at target 2, 1/4 runs | Intro, Managing Your Day Trades |
| EMA trend signal | 9 EMA above 20 EMA = up, below = down | Ch 5, Moving Averages |
| Bollinger bands | SMA +/- 2 standard deviations | Ch 5, Bollinger Bands |
| Flag / pennant | about 2 weeks, falling volume | Ch 6 |
| Gann angles | 1x2, 1x1 (45 degrees), 2x1; also 1x4, 1x8, 4x1, 8x1 | Ch 6, Gann |
| ATR | low multi-year ATR -> expect expansion; trail stop = multiple of ATR (unspecified) | Ch 8 |
| Options share of portfolio | 15% at most | Ch 13 |
| Strangle / straddle break-even | call strike + total premium; put strike - total premium | Ch 15 |
| Futures P/L | (price change) x multiplier; S&P example $250 a point; crude $1,000 per $1; grains 5,000 bushels | Ch 16; Ch 21 |
| Scalping cost | 0.5 point x 1 euro x 600-800 trades = 300-400 euros a month | Ch 17 |
| Market definitions | correction 10%, bear market 20% | Ch 18-19 |
| Momentum filter | float < 100 million, relative volume >= 2, above moving average | Ch 24 |
| Volatility screen | >= 5% move daily for 50+ days, volume > 4 million a month, average volume > 1 million | Ch 24 |
| Take-profit on long options | +100% (rule 7) or a fixed $50 ($30) per contract | Ch 27; Ch 28 |
| Call strike | $1-2 out of the money, or in the money | Ch 28, Buying Calls |
| Day-trade count | at most 3 per 5 trading days under $25,000 | Ch 28, Day Trading? |

---

## Strategy cards

| Name | Structure | When the author uses it | Risk (defined? margin?) | Adjustments / exit | Where |
|---|---|---|---|---|---|
| ABCD pattern | Long stock near C after A-B surge and higher low | Intraday, stock in play with a catalyst | Stop under C; stock trade (outside the owner's options-only rule), no option version given | Half off near D, stop to break-even, rest at target or on fading momentum | Intro |
| Bull flag | Long stock in the quiet flag after a pole | Intraday momentum | Not specified; stock trade (outside the owner's rule) | Not specified | Intro |
| Range trade | Buy support, sell resistance | Sideways market | Stop "slightly below" support; stock trade as written (outside the owner's rule) | Take the limited profit, repeat; quit on breakout | Ch 5; Ch 8 |
| Breakout | Entry order above a high (or, as printed, "slightly above the low") after a buildup | With the trend, near structure | Stop inside the range (implied); stock / forex trade as written (outside the owner's rule) | None given | Ch 12 |
| Momentum stock | Long small-float, high relative-volume stock | Catalyst days | Stop placed at entry (level not given); stock trade (outside the owner's rule) | Take the pre-set target (sell only half and re-target if the trend is stronger than expected); exit on first red close before target; take profit on extension bar | Ch 9; Ch 24 |
| Pivot / contrarian | Buy lows, sell highs | Stocks the trader knows well | Not specified; stock trade (outside the owner's rule) | Not specified | Ch 9; Ch 12 |
| Long call / long put | One option, slightly OTM ($1-2) or ITM | Expected trend; day before scheduled news | Defined (premium); no margin | Sell at +$50 a contract (or +100%); no stop given | Ch 27; Ch 28 |
| Long straddle | Call + put, same strike and expiry (30-day example) | Expecting a large move either way | Defined (both premiums); no margin | Example sells both after 10 days; no rule | Ch 15 |
| Long strangle | Call + put, different strikes | Same | Defined; no margin | None | Ch 15 |
| LEAPS covered call | Long ITM 2-year call, short nearer call | Income without owning shares | Defined if short strike is above the long strike and expires first | None | Ch 15 |
| Married put | 100 shares + put | Protect a stock holding | Defined; needs the stock (outside the owner's rule) | Exercise if stock collapses | Ch 15 |
| Put / call credit spread | Short option + further OTM long option | Neutral to bullish (puts) / bearish (calls) | Defined; spread margin = width | "Buy back" before assignment | Ch 15 |
| Bull call / bear put spread | Long nearer strike, short further strike | Small expected move | Defined; no margin | None | Ch 15 |
| Iron condor / iron butterfly | Short call spread + short put spread | "Steady income" | Defined (described wrongly for the butterfly) | None | Ch 15 |
| Channel play with options | Bullish structure near channel bottom, target channel top; near-month only | Late, weakening trend | Depends on structure (the "collar" named needs stock: outside the owner's rule) | Flip bias when the turning point breaks | Ch 14 |
| Futures scalping | Mini-DAX / e-mini Dow, 1-2 lots | Liquid, wide-range index futures | Leveraged; margin; not for this account | Bracket orders; two brokers | Ch 17 |

---

## Testable rules for SPY / SPX

| Rule precise enough to code | Fits the no-margin rule? | Matches something already tested? | Data needed |
|---|---|---|---|
| Buy a call $1-2 OTM (SPY) on an up-trend signal (9 EMA above 20 EMA on 5-minute or daily bars); sell at +$50 a contract; no stop (the book gives none, so a stop or time exit must be added and declared) | Yes, long option | Same-day version: intraday direction signals gave no usable edge on 0DTE options. Multi-day version: untested as written | SPY bars; option quotes 1-minute bid / ask |
| Same, but exit at +100% (rule 7) | Yes | Not tested as an exit rule | Same |
| Apply "+$50 a contract" or "+100%" as the take-profit on the dip-buy calls (2-day RSI low, 1-5 day hold) | Yes | Percent targets tested (Part AJ of `PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md`): +25 / +50 / +100% did not beat the plain exit, 1 of 20 option-exit cells passed. The fixed "+$50 a contract" target is untested | Dip-buy trade list; daily and intraday option quotes |
| ITM call instead of slightly OTM call on the same signal | Yes | Matches stock-replacement finding: steadier, lower return per dollar at risk | Same |
| Buy an at-the-money straddle the day before nonfarm payrolls / FOMC / CPI, sell after the release | Yes | Related: buying same-day volatility loses at every hour (SPY 2016-2023). The event-eve entry is not broken out in that result | Event calendar; SPY / SPX option quotes at close and next day |
| Buy a call the day before a jobs report with a "good" forecast | Yes | Untested; needs a codable forecast definition (consensus vs prior) | Calendar, consensus numbers, option quotes |
| 30-day at-the-money straddle held 10 days (the book's example) | Yes | Untested here at 30 days; 0DTE version loses | SPY 30-day option quotes |
| No new trades from 1 h before to 1 h after scheduled releases; close trades near stop or near target before the release | Yes (a filter) | Untested as a filter | Event calendar; trade list |
| Daily loss limit as a count of losses; weekly 1%; monthly 2-3%; stop for the period when hit | Yes | Not a signal; can be replayed on any trade list | Trade list |
| Breakout above the prior range high only when price is above the 20 EMA and the last N bars form a tight buildup (N and tightness must be chosen: the book gives none) | Yes with a long option | Opening-range breaks: no usable edge on same-day options | SPY 1-minute bars; option quotes |
| Buy at intraday support / lower Bollinger band, sell at resistance | Yes with a long option | Bollinger + RSI intraday reversal: no usable edge on same-day options | Same |
| Short iron condor / iron butterfly for "steady income" | Yes, defined risk | Same-day $2 iron butterfly: negative to break-even after the spread, late-day failed on SPX; next-day iron butterfly: flat at mid, -$13 after costs, 0 of 12 months positive | Already held |
| Put credit spread when neutral to bullish | Yes, defined risk | On dip-buy days, credit spreads earned less than the long call | Already held |
| Bull call spread for a small expected rise | Yes | Narrow debit spreads on same-day signals: worse than the single option | Already held |
| Low ATR (multi-year low of daily ATR) -> buy volatility | Yes (straddle) | Untested at multi-day horizon; 0DTE long volatility loses | SPY daily bars; option quotes |
| LEAPS call + short nearer call (diagonal) | Yes if the short strike is above the long strike | Untested here | Long-dated SPY option quotes |
| Married put | No: needs a standing stock position. Nearest: a long call (same payoff shape) | n/a | n/a |
| Short diagonal as described in Ch 15 | No: leaves an uncovered short call. Nearest: a call credit spread with one expiry | Credit spreads earn less than long calls on tested days | n/a |

None of these come with evidence from the book. Each needs a written test plan before any data is touched.

---

## Cautions

- **No evidence.** No back-test, sample size, win rate or table anywhere. "Proven", "guarantee", "80% winners",
  "99% unlikely to recover" are assertions. Examples (OPTT, Apple charts, FTSE zone) are hand-picked single cases.
- **Compiled text.** Several authors' voices; chapters that do not match their titles (Ch 2, Ch 8 opening, Ch 10);
  references to missing material (Ch 15 opening, Conclusion, rules 10-11 of Ch 27); the Intro's ABCD / bull-flag
  material resembles well-known day-trading primers (my judgment). The author name invites confusion with
  Alexander Elder; none of his methods (triple screen, impulse system, 2% / 6% rules) are in this book.
- **Errors found.** ATR misnamed and misdescribed (Ch 8); scalping logic reversed (Ch 9); pairs trading said to
  profit "regardless" (Ch 12); iron butterfly legs wrong and the diagonal leaves a naked short call (Ch 15); LEAPS
  exercise example ignores the premium (Ch 15); futures loss of $25,000 printed as $50,000 and corn subtraction
  misprinted (Ch 16); crash defined as 10% and bull market dated from 2019 (Ch 18-19); "all commodity markets
  cannot fall together" (Ch 16); diversification leaves only profits (Ch 26); different strikes to dodge the
  day-trade count (Ch 28); losing-streak 91% quoted without the roughly 500 trades it needs (Ch 3); the "$25,000
  government minimum" is a broker-regulator rule for pattern day traders in margin accounts, not a law on all
  day trading (Ch 1).
- **Internal contradictions.** Risk 1% (Ch 1) vs 0.25% or less (Ch 3); scale out (Intro) vs no partial exits
  (Ch 4); ignore fundamentals (Intro) vs do not neglect them (Ch 23).
- **Dated.** S&P 500 at 1400 with the $250 contract (Ch 16); crypto levels of May 2018 (Ch 22); screener prices and
  broker lists (Ch 1, Ch 24); automated-trading shares for 2014; pattern-day-trader rule as it stood in 2020
  (check the current rule and the account type before relying on it; my note).
- **Does not carry over to daily-expiry index options.** Float, relative-volume and catalyst filters are for small
  stocks. Share-count scale-outs need a multi-contract position. The options chapters assume monthly expiries
  ("near month", 30-day examples, two-year LEAPS); nothing addresses 0DTE decay, index cash settlement, or
  bid / ask cost. A flat $50-a-contract target ignores the option's price and spread.
- **Conflicts with our own tests.** The book recommends straddles / strangles for volatile markets and iron
  condors / butterflies for steady income; on real quotes same-day long volatility lost at every hour and the
  short iron butterflies were negative to break-even after costs. Its indicator and breakout entries match signal
  families that showed no usable edge on same-day options.
- **Not for this account.** Futures (Ch 16) and futures / CFD scalping (Ch 17), forex and crypto chapters, short
  diagonal, married put, pairs trading with a short stock leg (Ch 12), selling puts outright (Ch 5), and the stock
  day trades as written (Intro, Ch 9, Ch 12, Ch 24).
