# McMillan, "Options as a Strategic Investment" - notes, part 4

**Covers:** Chapter 35 (Futures Option Strategies for Futures Spreads, printed pp. 654-678), the opening of Part VI
"Measuring and Trading Volatility" (pp. 680-682), Chapter 36 (The Basics of Volatility Trading, pp. 683-704),
Chapter 37 (How Volatility Affects Popular Strategies, pp. 705-738), Chapter 38 (The Distribution of Stock Prices,
pp. 739-766), Chapter 39 (Volatility Trading Techniques, pp. 767-799) and Chapter 40 (Advanced Concepts, pp. 800-861).
Source: machine-read scan, text lines about 33,450 to 43,650 of `mcmillan_oasi.txt`. Prose read well; most tables and
all charts were garbled or missing, and that is said wherever a number could not be read.
Not covered here: the end of Chapter 34 (pp. 633-653, text lines 32,400-33,450), left to the reader of the previous part;
Chapter 41 (Volatility Derivatives, from p. 862) belongs to the next part.

Reader for: one private trader of SPY / SPX options, about US$5,000, long options and defined-risk spreads only,
no margin, no stock or futures position. Every strategy below is marked for that.

Marks used: **[OK]** = fits long options / defined-risk spreads. **[MARGIN]** = needs naked short options or uncovered
ratio. **[STOCK]** = needs a stock position. **[FUTURES]** = needs futures. "Mine:" = this note-writer's judgment, not the book's.

## Key rules and facts

1. Implied volatility of almost any underlying moves in a range, so the core rule is: buy it when low, sell it "with
   caution" when high. Selling is the more dangerous side: a buyer's mistake costs some money, a seller's can be fatal (pp. 683-684, 703, 767).
2. **Cheap or dear = percentile of composite implied volatility over the last 600 trading days.** At or below the 10th
   percentile is cheap, at or above the 90th is expensive. This is his preferred screen (pp. 769-770).
3. A percentile only counts if the past range is wide. Test: would a move to the 50th percentile within a month at least
   pay for a month of decay? The range is wider for short-dated options than for long-dated (OEX: 14-40% near-term, 17-32% at 24 months) (pp. 690-692, 771).
4. Do not buy a falling implied volatility or sell a rising one. At an extreme, wait for the trend to turn (pp. 773-775).
5. Implied against historical is his second choice. If used: implied below 80% of each of the 10-, 20-, 50- and 100-day
   historical figures, percentile not high, and a convergence within a month must be profitable (pp. 771-773).
6. His opinion from a few charts: implied volatility is a poor forecast of what follows, and so is historical. But OEX
   index options were "consistently overpriced" against the volatility that followed (pp. 693-698). The second point is
   the index trader's fact; the tests here could not turn it into money with same-day or next-day iron butterflies.
7. Never sell volatility when it jumped for no public reason (sudden option volume or implied volatility spike). Sell only
   when the cause is known (market fall, news already out). For naked selling **[MARGIN]**, index options are best, futures next, stocks worst (pp. 700-703, 781).
8. Volatility input for any probability work: the lowest of the 10-, 20-, 50-, 100-day historical figures when buying
   options, the highest when selling; in abnormal periods the median over 600-1,000 days (pp. 754-757).
9. Use the chance of EVER touching a price, not the chance of finishing beyond it. Example: short OEX put 50 points out,
   30 days: 81% finish safe, but only 67% never touch. Fat tails add a little more (pp. 759-763).
10. Thresholds: buy volatility only if the chance of ever passing a break-even is above 80%; sell only if the chance of
    ever touching a loss price is below 25% (many naked sellers use 15%) (pp. 763, 782).
11. Last check before a straddle: how often did the underlying move the needed percentage in the same number of days, and
    does the histogram show many moves of 2-3 times that distance without gaps? A cluster just at break-even = do not buy (pp. 783-786).
12. His volatility buy is a straddle (or one-strike-wide strangle) with SEVERAL MONTHS to run, ratioed by delta (often
    2 calls to 3 puts), checked once a day (pp. 778-779, 798). It is not a short-dated trade. **[OK]**
13. Vega dies with time: 0.098 at 3 months, 0.058 at 1 month, 0.028 at 1 week, 0.010 at 1 day in his example. With a week
    left theta was 8 times larger than with two months left (pp. 708, 719-720). Volatility-level ideas do not apply to 0DTE;
    this agrees with the tests here (0DTE volatility buying loses at every hour).
14. For options with months to run, a rise in implied volatility can cancel weeks of decay (20% to 25.9% holds a 3-month
    call's price for a month); a fall can cancel a good price move (pp. 708-709, 714-718).
15. **A centred call bull spread has negative vega and hardly widens before expiration when volatility is high.** Stock
    +30% in 30 days at 80% volatility: the spread makes about 5 points, the call far more. His verdict: in most cases buy
    the call (or put) instead (pp. 723-727, 733-734, 765). Agrees with the tests here (debit spreads did worse than the single option).
16. **If the call is too dear, buy it and sell an out-of-the-money put credit spread** (example: 10-point call cut to a
    7 debit, risk 17, better than the call above 87 at expiration, stop on the whole position) (pp. 728-731). **[OK]**. Untested here; a candidate for dip-buy days with VIX >= 30.
17. Calendar spreads are long volatility. Never buy one when implied volatility is spiked: at the best point it may make
    nothing once volatility normalises (pp. 734-736). **[OK]**
18. Put credit spreads lose when volatility rises; in a fast fall they are hit by price and volatility together. A short
    in-the-money put can be assigned early (matters for SPY, not for European SPX) (pp. 721-722, 731-733).
19. Stock prices have fat tails: in 2.5 million stock-days (1993-2000) 30-day moves beyond 4 standard deviations happened
    12 times (down) and 20 times (up) as often as the normal curve says. Index moves of this kind are far rarer, but 1987
    was about 16 standard deviations (pp. 745-752). Stocks, bull market: weak evidence for SPY.
20. His simulated expected returns: a bull spread is inferior when options are fairly priced; positions with limited
    profit and large risk are inferior; option buying looks much better under fat tails (p. 765). No numbers shown.
21. Index options carry a permanent skew since 1987: out-of-the-money puts dearest, out-of-the-money calls cheapest
    (OEX example 22% at 30 points below, 16% at the money, 13% at 30 points above) (pp. 792-794).
22. Skew trades (buy the low-volatility strike, sell the high): put bear spread **[OK]**; put ratio spread when the
    percentile is high **[MARGIN]** (use a put butterfly); call backspread when the percentile is low **[OK]**. The skew
    stays until expiration, so model it as staying; take the profit if it flattens (pp. 794-798).
23. Delta-neutral is neutral only for small moves. 100 short straddles: delta -100 shares but gamma -600 a point,
    theta +$600 a day, vega -$3,600 a point. Quick 2-point loss = 2 x delta + gamma (pp. 825-831). Volatility is the seller's biggest risk. **[MARGIN]**
24. Long-gamma positions pay for it in theta; he says a gamma-long, vega-neutral position has a negative expected return
    over the long run (pp. 847-852). Agrees with the tests here.
25. To be neutral in two Greeks he sets the gamma (or vega) ratio first and fixes delta with stock; to cure negative
    gamma only buying options works (pp. 834, 845-846). **[MARGIN] [STOCK]**: not available to the owner; the usable
    lesson is to know delta, gamma, theta and vega of every position before entry.

## Chapter notes

### Chapter 35 - Futures option strategies for futures spreads (pp. 654-678) [FUTURES throughout]

Low value for this owner: the whole chapter trades futures or options on futures. Kept short.

- **Futures spreads (pp. 654-662).** Intramarket spread = long one month, short another month of the same commodity.
  Intermarket spread = long one market, short a related one (currency crosses, TED spread = T-bill futures against
  Eurodollar futures, the oil "crack" spread). The trader bets on the price difference, not on direction. Examples are
  hand-picked and dated (TED spread quoted in T-bill futures; margins of $400-$1,700 a contract are old).
- Crack spread formula (p. 661): Crack = ((unleaded gasoline + heating oil) x 42 - 2 x crude) / 2. Some traders leave out
  the divide by 2.
- **Calendar spread with futures options is a different thing (pp. 662-666).** The two options sit on two different futures
  contracts, so the trade spreads time AND the price gap between the two futures. It can lose more than the debit paid, and
  can lose with the near future unchanged. That never happens with stock or index options, where both options share one
  underlying (p. 664, p. 666). This is the one fact here that matters for an SPX trader reading about futures calendars
  (/ES options): do not carry stock-option calendar intuition over.
- **Long option combination in place of a futures spread (pp. 667-671).** Rules:
  1. Do not sell options in place of the futures legs: risk grows a lot (cattle example, p. 667-668).
  2. Do not buy at- or out-of-the-money options in place of the futures: time decay eats the spread profit (wheat example, p. 668-669).
  3. Buy moderately in-the-money calls on the long leg and in-the-money puts on the short leg. Little time value is paid
     and a large move in either direction can pay even if the spread itself goes the wrong way (TED example, p. 670-671).
  4. Test before using it: compare the total time value paid with the profit expected from the futures spread (p. 673).
- **Follow-up (pp. 671-676).** Work out the equivalent futures position (EFP = sum of delta x contracts). When one side
  has gone far in the money and the other is nearly worthless the position is no longer a spread. Conservative fix: sell
  futures of the in-the-money option's own underlying to bring the delta to zero. Aggressive fix: sell the other market's
  future. Take the hedge off again when the losing option is back in the money with a delta near 0.75 (p. 675).
- **Ratio for two unlike markets (p. 677):** contracts ratio = (v1 x p1 x u1 x delta1) / (v2 x p2 x u2 x delta2), where v = volatility,
  p = price of the underlying, u = dollars per point, delta = option delta. Example: crude call against XOI put gives 0.91, about 1 to 1.
  **[OK] in a no-margin account when both legs are long options** (a long call on one index, a long put on another); this
  is the only form of the chapter the owner could use. Evidence: one worked example.

### Part VI opening (pp. 680-682)

- McMillan's claim: volatility ties every option strategy together and is "the most important concept" in option trading (p. 680).
- Predicting has two parts: short-term direction and volatility. A price target needs both to be right (p. 680).
- His opinion (not evidence): direction is hard to predict with consistency; volatility is easier. If directional trading
  wears a trader down (stops, whipsaws), he should lean on volatility trading, preferably by buying straddles (p. 682).
  **Contradicted here for same-day options:** buying 0DTE straddles lost at every hour (SPY 2016-2023). His straddle
  buying is in options with "several months" to run (7-10 months in his example, pp. 778-779; see Chapter 39), a different trade.

### Chapter 36 - The basics of volatility trading (pp. 683-704)

**Argument.** Implied volatility of almost any stock, index or future moves in a range; it only leaves the range when the
fundamentals of the underlying change (takeover, big acquisition) (p. 683-684). So buy volatility near the bottom of its
range and sell it near the middle or top, without a view on price. A public customer cannot isolate volatility fully and
must still watch the price (p. 684).

**Definitions (pp. 684-690).**
- Historical (statistical) volatility: standard deviation of price changes, annualised. Usual lookbacks 10, 20, 50 and
  100 days; the 20-day figure is the most used (p. 685, p. 687). Broad market: usually 15-20%; a very volatile stock above 100% (p. 685).
- Pattern reading (p. 685-686): 10-day 20%, 20-day 23%, 50-day 35%, 100-day 45% = stock has gone quiet lately.
  10-day 80%, 20-day 75%, 50-day 60%, 100-day 55% = stock has become more volatile lately. Back-and-forth swings give a
  higher reading than a straight-line move.
- Historical volatility changes fast, so projections built on it should be "on the conservative side" (p. 687).
- GARCH: a forecast mixing historical and implied volatility with weights the user chooses. Best for short-term forecasts
  (currency dealers). McMillan doubts it beats a simple minimum / maximum approach for a position trader (p. 687-688).
- Moving averages: smooth the daily composite implied volatility with a 20- or 30-day average, exponential preferred (p. 688).
- Implied volatility: the volatility that makes the model price equal the market price; found by trial and error, no closed
  formula. Example: stock 52, April 50 call at 6, 36 days, 5% rate, no dividend gives 75.4% (p. 690).
- Composite implied volatility: one number per underlying per day, each option's implied volatility weighted by trading
  volume and by distance from the money (formula in Chapter 28, another notes file) (p. 688, p. 693).

**Percentile is not enough: look at the width of the range (pp. 690-692).**
- If past implied volatility ran only from 39% to 45%, a reading of 40% is in a low percentile but is not cheap in any
  useful way. If the past range was 35% to 90%, 40% really is cheap (p. 690-691).
- Rule: use the percentile AND the range it was taken from. Wide range + extreme percentile = truly cheap or dear.
- The range is wider for short-dated options than for long-dated. OEX over several years: near-term options about 14% to
  nearly 40%; options of 24 months or more about 17% to 32%; the 10th percentile of the composite was 17%, a level LEAPS
  rarely reach (p. 691-692). So long-dated options seldom look "cheap" on a percentile built from all expiries, and the
  range a position faces widens as time shrinks (p. 692).

**Is implied volatility a good forecast? (pp. 693-698).**
- Method: 20-day average of composite implied volatility set against the 20-day historical volatility measured 20 days
  later (also smoothed). Difference above zero = options were overpriced; below zero = underpriced (p. 693-694).
- OEX in 1999: implied was almost always above what followed; he calls OEX options "consistently overpriced" (p. 693-694).
  Stocks swing both ways around zero (p. 695-697).
- His conclusion, stated as "this author's firm opinion", from a few charts and not a study: implied volatility is a poor
  predictor of the volatility that follows; historical volatility is no better in the short term; all that can be said is
  that both stay in a range. Implied moves less than actual (p. 698).
- Mine: the OEX finding is the same fact later called the variance risk premium on SPX. It supports the sell side in
  principle, but the tests here found selling next-day and same-day iron butterflies flat to negative after the spread.

**Why volatility reaches extremes, and when not to sell it (pp. 699-703).**
- A seller's two warning signs that options are forecasting news: a sharp rise in option volume, or a sudden jump in
  implied volatility (p. 700).
- Insider-type buying: volume concentrated in the near-term at-the-money and next out-of-the-money strike, then spreading
  to other series, with the stock rising as market-makers hedge. Benign volume (covered writes, arbitrage, a fund's spread)
  does not spread to other series and the stock price languishes (p. 700-701).
- With illiquid options the price can jump with little volume; an implied volatility jump inside one day is warning enough (p. 701).
- Selling is more comfortable when the reason is public: bad earnings already out, or a falling market (crash of 1987,
  October 1989, October 1997, August-September 1998) (p. 702). Not applicable to stocks awaiting a known binary event (FDA result) (p. 703).
- Index and futures options cannot have a takeover or earnings gap, but economic data and crop reports can do the same job (p. 703).
- Cheap options: check that the low reading is not justified (company being taken over, merged, matured). If justified, skip (p. 702).
- Best trades: extremes produced only by public supply and demand, with no hidden reason (p. 703).
- Asymmetry: a buyer of volatility who misjudges loses some money; a seller who misjudges can be wiped out by a gap.
  Naked puts are not "safe" (falls from 80 to 15-20, and from 30 to 2, cited) (p. 703). **[MARGIN]** for the naked forms;
  the owner's version is a defined-risk credit spread or iron condor, whose loss is capped.

### Chapter 37 - How volatility affects popular strategies (pp. 705-738)

**Argument.** Price of the underlying and implied volatility are the two main drivers of an option position; time decay
only dominates near expiration. Most traders plan for price and ignore volatility; that is the mistake (p. 738).
All figures are Black-Scholes model values, not traded prices; he warns the bid-ask spread makes them hard to trade (p. 723).

**Vega (pp. 705-709).**
- Vega = change in option price for a one-point change in implied volatility (70% to 71%). Example: stock 50, 3-month
  50 call at 7.25, 70% volatility, vega 0.098 (about 0.10) (p. 706).
- A call and a put with the same terms have the same vega (follows from the conversion arbitrage) (p. 707).
- Vega falls as the stock falls below the strike and stays fairly level as it rises: strike 50, 3 months, 70%: vega 0.028,
  0.073, 0.098, 0.092, 0.091 for rising stock prices, 0.098 being at stock 50 (Table 37-1, p. 707; the stock-price column
  was garbled, probably 30 / 40 / 50 / 60 / 70).
- Vega falls with time (at-the-money, 70%): 1 year 0.182, 6 months 0.135, 3 months 0.098, 2 months 0.080, 1 month 0.058,
  2 weeks 0.039, 1 week 0.028, 1 day 0.010 (Table 37-2, p. 708). So a volatility change does little to a very short-dated option.
- Vega barely changes with the level of implied volatility: 0.097-0.099 from 10% to 70%, 0.096 at 100%, 0.093 at 150%,
  0.088 at 200% (Table 37-3, p. 709).
- A fall in implied volatility must be paid for by a price move: a 6-month at-the-money call bought at 170% volatility
  needs the stock up about 9 points (100 to 109) just to hold its value if volatility drops to 140% (p. 708-709).

**Implied volatility and delta (pp. 710-712).**
- At very high implied volatility delta hardly changes with price: at 170% it is 0.70 or more from stock 80 to 150
  (strike 100, 6 months). At 20% delta swings widely between 80 and 120 (p. 710).
- Delta-neutral straddle ratios depend on volatility. 6 months, stock = strike = 100: at 40% the call delta is 0.60, put
  -0.40, so neutral is 3 puts to 2 calls; at 110% the deltas are 0.67 and -0.33, so neutral is 2 puts to 1 call. Check
  with a model, and re-check when implied volatility changes (p. 711-712).
- Position vega = sum of (contracts x vega x 100). Rule: if the options were found cheap, the position must have positive
  vega; if dear, negative vega. A "cheap options" trade built with negative vega defeats itself (p. 713).

**Single options (pp. 713-718).**
- A rise in implied volatility can cancel weeks of time decay. 3-month at-the-money call at 20% volatility = 4.64 (stock 100).
  To still be worth 4.64 after one month volatility must be 25.9%; after two months 38.1%. Starting at 80% (call 16.45):
  99.4% after one month, 140.9% after two (Table 37-4, pp. 714-716). A 12-month option at 20% holds its value for 6 months
  if volatility rises to 27% (pp. 716-717).
- Crash table (Table 37-5, p. 717): the same 3-month 100 call keeps its 4.64 value if the stock falls to 95 with volatility
  33%, 90 with 44%, 85 with 55%, 80 with 67%, 75 with 78%, 70 with 89% (the 44% was garbled in the scan). He says that in the
  1987 crash some OEX call buyers broke even because volatility exploded (VIX "theoretically" 36% to 150% in a day) (p. 717). Anecdote.
- Buyer's rule: buy when implied volatility is "low"; a return to normal then helps. Seller's rule (covered or naked):
  sell only when it is "high"; a rise can swamp the decay collected (pp. 717-718, p. 723). Covered = **[STOCK]**, naked = **[MARGIN]**.
- **"Time value premium is a misnomer" (pp. 718-721).** The part of the price above intrinsic value ("excess value") is moved
  by five things: stock price, implied volatility, time, dividends, rates. Day to day the first two dominate. Example:
  stock 82, January 80 call at 8 in late November, volatility just over 50%: delta 0.60, vega 0.13, theta -0.06 a day.
  Same prices with one week left: volatility 155%, delta 0.59, vega 0.044, theta -0.51 a day (pp. 719-720).
  For an out-of-the-money call all of delta works on the excess value; for an in-the-money call only (1 - delta) does (p. 720).
- His claim (p. 721): sellers should not expect time alone to deliver profits, and buyers have a better chance than
  conventional wisdom says. Mine: this is about options with months to run. For 0DTE the tests here show the buyer of
  volatility losing at every hour; his own one-week example has theta 8 times larger and vega one third.

**Puts (pp. 721-722).** Time value of an in-the-money put = price of the same-strike call + dividends - carrying cost,
where carrying cost is the interest on about the strike price (equation 4, p. 721). So in-the-money puts lose their time
value fast, gain less than expected on a fall, and a short in-the-money put (American style) can be assigned as soon as
its time value is gone. Applies to SPY (American). SPX is European: no early assignment.

**Straddles and strangles (pp. 722-723).** A long straddle gains twice from a volatility rise (both legs). Bought when
implied volatility is low, it can win either by a move bigger than its cost or by a volatility rise that outruns the
decay. Short straddle / strangle is the reverse. Long = **[OK]**. Short = **[MARGIN]**; defined-risk form = iron butterfly / iron condor.

**Call bull spread (pp. 723-730) [OK].**
- A 90/110 call spread with the stock at 100 and 4 months left LOSES value when implied volatility rises:
  10.54 at 20%, 9.97 at 30%, 9.54 at 40%, 9.18 at 50%, 8.87 at 60%, 8.58 at 70%, 8.30 at 80%. Position vega -0.67 at 20%
  shrinking to -0.26 at 80% (Tables 37-6 and 37-7, p. 724).
- After 30 days at 20% volatility the spread behaves like its expiration picture. At 80% the profit line is nearly flat:
  on a volatile stock a 4-month spread barely widens in its first month even on a big move, and reaches full width only
  near expiration (pp. 725-726).
- Stock 100 to 130 in 30 days at 80% volatility: the at-the-money call makes a large profit, the 90/110 spread only about 5 points (p. 727).
- The spread and the outright call have opposite vega; they are not similar positions (p. 727).
- If a spread is used anyway to cut the cost of dear options: keep the strikes wide apart, and consider both strikes out of the money (p. 727).
- **His preferred fix for an expensive call (pp. 728-731): buy the call and sell an out-of-the-money put credit spread.**
  Example: stock 100, 2-month 100 call at 10 (59% implied, usual range 40-60%). Sell the 90 put at 5, buy the 80 put at 2.
  Net debit 7. Maximum loss 17 below 80. Loss equals the plain call's 10 at stock 87, so it is the better trade above 87 at
  expiration; after 30 days it beats the call above about 95. Capital needed $1,700 against $1,000. Use a "reasonably tight"
  stop on the whole position. **[OK] defined risk** (the account must hold the spread width less the credit). Mine: this fits
  the owner's dip-buy when VIX >= 30 (calls dear); testable as call + put credit spread against the call alone.
- Matches a test here: narrow debit spreads did worse than the single option. McMillan's reasons are negative vega and slow
  widening; the tests here add the two extra crossings.

**Put credit (bull) spread (pp. 731-733) [OK, with an assignment warning].**
- 90/110 put spread (short the in-the-money 110), stock 100, 4 months: credit grows with volatility: 9.15 at 30%, 10.46 at
  50%, 10.78 at 60%, 11.33 at 80% (the 20%, 40% and 70% rows were garbled; 40% is about 10.1 and 70% about 11.05). At 20%
  the short put is at parity and open to early assignment (Table 37-8, p. 731). So the seller loses when volatility rises.
- Trap: stock down and volatility down puts the short put at parity (after 30 days at 30% volatility, at stock 94 and below) (p. 732).
- Cash-settled index options with American exercise: early assignment leaves only the long leg, and the loss can
  exceed the "limited" risk if the index then reverses (p. 732). Dated for the owner: SPX is European-style (no early
  assignment); the warning still applies to SPY (American, share-settled) and to OEX.
- Rule (p. 733): if one option of a bull spread is at or in the money, use calls, not puts. And "in most cases" buy the
  call instead of either spread.
- Out-of-the-money put credit spreads: same effects, weaker. In a fast fall they are hit twice: volatility expands and the
  price nears the short strike (p. 733).

**Put bear spread (pp. 733-734) [OK].** A sudden volatility rise helps it a little (debit 9.15 at 30% widens to 11.33 at
80% in the table above), unlike the call bull spread. But in a fast fall volatility usually jumps, and at high volatility
the spread does not widen much, so the outright put is "probably superior". His line: spreading often complicates without need.

**Calendar spread (pp. 734-736) [OK].** It is a long-volatility position. Example, stock 100, 40% volatility: sell the
2-month call at 6.91 (vega 0.162), buy the 5-month call (price and vega garbled; they must be 11.22 and 0.251 to give his
spread value 4.31 and position vega +0.089). One week later at the same price the spread is worth 4.46 at 40%, 5.40 at 50%,
8.16 at 80% (other rows garbled: roughly 2.6 at 20%, 3.5 at 30%, 6.3 at 60%, 9.9 at 100%). Decay added only 0.15 in the week.
Trap: a calendar on a stock whose volatility has spiked to 80% looks rich (May / June spread 4.36), but if volatility returns
to 40% the June call is worth only 4.77 at May expiration with the stock on the strike: almost no profit at the best point (p. 736).
Rule: do not buy calendars when implied volatility is unusually high. A reverse calendar is short volatility.

**Ratio spreads and backspreads (pp. 736-738).** A call ratio spread = call bull spread + extra naked calls **[MARGIN]**;
both parts are hurt by a volatility rise, and a jump in price with a jump in volatility is its worst case. Same for put ratio
spreads in a crash. Check them with a probability calculator fed inflated volatility. A backspread is the opposite: helped
by a volatility rise, risk limited **[OK]** (the short option is covered by the extra longs).

### Chapter 38 - The distribution of stock prices (pp. 739-766)

**Argument.** Models assume prices are lognormal. Real prices have "fat tails": large moves happen far more often than
the model allows. So probability estimates built on the lognormal model are too conservative about movement. That is
dangerous for option sellers and a hidden help for option buyers.

**Evidence he gives (his own studies; stocks, not the index; mostly 1993-2000, a bull market).**
- Under a normal curve a move of 3 standard deviations has probability 0.0013; prices stay within 3 standard deviations
  99.74% of the time (p. 740).
- One day, 5 April 1999: 58 stocks moved more than 4 standard deviations; examples of -31, +8.6, -8.4, +8.0 (p. 740-741).
  Quietest day in VIX history to then, 25 July 1993 (date as printed; that day was a Sunday): 12 stocks moved more than 4 (p. 741). 8 October 1998: 33 stocks (p. 741).
  Standard deviations are measured with each stock's own 20-day historical volatility.
- 30 trading days, 22 Oct - 7 Dec 1999, 2,888 stocks: 648 (22%) moved 3 standard deviations or more at some point.
  Up: 309 / 116 / 44 / 47 at 3 / 4 / 5 / more than 6 (total 516); down: 69 / 29 / 15 / 19 (total 132) (Table 38-2, p. 742).
- 1 June - 18 July 1999, 2,447 stocks: 251 (10%). Up 104 / 28 / 13 / 12 = 157; down 54 / 19 / 7 / 14 = 94 (Table 38-3, p. 743).
- 1 July - 17 August 1993 (least volatile period in his data), 588 stocks: 61 (10%). Up 21, down 40 (Table 38-4, p. 743; two cells garbled).
- Main study: 2.5 million stock-days, September 1993 to April 2000, 30-calendar-day moves. Moves of -4 standard deviations
  or worse: nearly 2,500 against fewer than 200 expected (more than 12 times). Moves of +4 or more: about 2,000 against
  fewer than 100 (20 times). The normal curve is too high between -2.5 and +0.5 standard deviations and too low outside (pp. 745-748).
  He admits the sample is biased by a rising market (p. 745, p. 748, p. 750).
- 14 April 2000 (S&P 500 down 83 points): about 750 of 2,984 stocks fell 4 standard deviations or more in one day (p. 748).
- Because each move is scaled by the current 20-day volatility, a volatile era does not inflate the count; it raises the bar (p. 751).
- **Indices:** such moves are "far less frequent" than in stocks, but the Dow's 550-point fall in October 1997 was 7 standard
  deviations and the 1987 crash about 16 (p. 752).

**What he concludes for traders (pp. 744, 750-753).**
- "Volatility buyer's rule": stocks move farther and faster than expected, often with gaps. Think twice before selling
  stock options in any form; covered writing and vertical spreads also give up the big moves (p. 744).
- If selling: (1) allow for far larger moves than the lognormal curve gives; (2) sell only when implied volatility is
  high; (3) concentrate on indices (or some futures), which are much less volatile than stocks (p. 744).
- Buying options is "probably a lot more feasible" than conventional wisdom says; the idea that selling is best because
  options waste away daily is "false" in his view (pp. 750-751). It is not a licence to buy overpriced options (p. 752).
- Out-of-the-money options are probably slightly underpriced by lognormal models, but often not by enough to matter (p. 753).
  Commodity out-of-the-money calls trade at higher implied volatility, which he thinks is an over-correction (p. 753).
- Two ways to live with it: build another distribution (hard, and overstating big moves is as bad as understating), or keep
  the normal curve and either favour option buying when implied volatility looks low, or mentally mark up the risk when selling (p. 752).
- Mine: the stock evidence does not carry over directly to SPY / SPX. The index has fewer tail days, and index options
  already carry a put skew and a premium of implied over realised volatility (his own OEX chart, p. 693-694). Tests here:
  0DTE straddle buying lost every hour. So "buyers do better than believed" is unproven for the owner's market.

**Choosing the volatility input (pp. 753-758).** Every probability calculator needs a volatility guess and assumes it stays constant.
- Rule: bias the guess against yourself. Buying options (positive vega): use the LOWEST of the 10-, 20-, 50- and 100-day
  historical volatilities. Selling, or any negative-vega position: use the HIGHEST (pp. 754-755).
  Example: 22% / 20% / 28% / 33% for a straddle buyer gives 20%.
- When the last 100 days are abnormal: compute the 20-, 50- and 100-day historical volatility for every day of the last
  600-1,000 trading days, sort, and take the median (50th percentile). Example: current 130% / 100% / 80% against 1,000-day
  medians of 52% / 49% / 48% (10-day median 49%); the 100-day figure ranged 34% to 81% (pp. 755-757).
  A buyer would then use 48%; a seller using 130% is over-penalised but safe if the trade still shows a positive expected return.
- When recent and long-run figures differ this much, do not lean hard on any projection (p. 757).

**Probability calculators (pp. 758-764).**
- Endpoint formula (lognormal): P(below q at the end) = N( ln(q / p) / (v x sqrt(t)) ), p = price now, q = target, v = annual
  volatility, t = years; P(above) = 1 - P(below) (pp. 758-759; the printed formula was garbled, this is the standard form it describes).
- An option's delta is a quick estimate of the chance of finishing in the money; with a volatility skew (index options) the
  two will not agree exactly (p. 760).
- The endpoint figure understates trouble. Example: OEX 600, short 550 put, 30 days, 25% volatility: never below 550 67%;
  below at expiration 19%; below at some time but back above by expiration 14%. The endpoint calculator shows 81%
  "safe"; the real figure is 67% (pp. 759-760).
- "Ever" calculator: chance of touching the target at any time. Built from the distribution of the running maximum of a
  Brownian motion with ln(q / p) as the barrier; exact formula withheld as proprietary (p. 761). Mine: the standard
  reflection result is roughly P(touch) = 2 x P(beyond at the end) when drift is ignored, which fits his 10% against 20% example.
- Monte Carlo with fat tails: draw daily moves from the actual distribution (about 3.68% of 30-day moves unchanged, 0.1%
  at -4 standard deviations or worse), 100,000 runs, count touches (pp. 762-763). Example: stock 80, short 2-month 60 put:
  endpoint 10%, ever-lognormal 20%, ever-fat-tail 22% (p. 763).
- Rule of thumb he reports: many naked option sellers only sell options with 15% or less chance of becoming troublesome (p. 763).
- Credit-spread sellers: any defensive action on a far out-of-the-money put credit spread usually destroys most or all of
  the profit, so the "ever" probability is the one to check before entry (pp. 763-764).
- Buyers: use the "ever" probability of reaching the break-even, or of the option doubling (pp. 761-762).

**Expected return (pp. 764-765).** Expected profit = sum over prices of (profit at that price x probability of that price);
expected return = expected profit / investment. His fat-tail Monte Carlo findings, stated without numbers:
- a bull spread is an inferior strategy when options are fairly priced, under either distribution;
- covered writing looks better than stock under lognormal, about equal under fat tails;
- option buying does "much, much better" under fat tails;
- positions with limited profit and large or unlimited risk are inferior.
He warns that computer "expected returns" are often accepted on blind faith and may not be representative (p. 765).
Final rule (p. 766): use a fat-tail Monte Carlo if available, set very strict criteria for anti-volatility strategies, and
look at more than one distribution.

### Chapter 39 - Volatility trading techniques (pp. 767-799)

**Argument.** Volatility stays in a range over the long run, so: if implied volatility is low, buy it; if high, "sell it
with caution" (p. 767). Most underlyings are not at an extreme on a given day; the heavily traded large stocks rarely
are (pp. 767-768). The market's volatility forecast can be wrong in two ways: the level (too high or too low), or the
pattern across strikes (the skew) (p. 768). He calls the work "both an art and a science".

#### Part 1: trading the level of implied volatility

**Step 1 - find options that are out of line. Three main screens, use any one first (pp. 769-775, 790).**

1. **Percentile of implied volatility (his preferred method, p. 769).**
   - Use the daily composite implied volatility. Rank today's reading against the past 600 trading days (his choice;
     about 255 trading days a year, so two years = 510) (p. 770).
   - 10th percentile or lower = cheap. 90th percentile or higher = expensive (p. 770).
   - Check the width of the range too. Rule of thumb (p. 771): if implied volatility rose from today's low percentile to
     the 50th percentile in one month, would the option be worth the same or more than today, other things equal
     (volatility gain >= one month of decay)? If yes, the range is wide enough.
   - Percentile readings move together with the broad market: many stocks sit above the 90th in a slide, many below the
     10th in quiet times (1993, summer 2001) (p. 770).
   - Being long volatility when the public has pushed it down is sound; being short when it is very high is not the mirror
     image, because someone may know something (p. 771).
2. **Implied against historical volatility (he rates it below the percentile method, pp. 771-773).** Faults: no promise
   they converge in time; they can converge at the wrong level (implied 40%, historical 60%, meeting at 40% or 30% loses);
   implied may not be low in its own history. If used, require all of:
   - implied is less than 80% of EACH of the 10-, 20-, 50- and 100-day historical volatilities (for a buy; mirror for a sale);
   - the percentile is noted: do not buy if everything is in a very high percentile, nor sell in a very low one;
   - a profit test: if implied rose to meet the lowest historical figure within a month, would the straddle make money?
   - the absolute gap is wide enough: implied 10% against historical 13% is a 30% relative gap but only 3 points, probably
     not enough after costs (p. 773).
3. **Read the chart of implied volatility (pp. 773-775).** Do not buy into a falling trend or sell into a rising one. Note
   the extreme (1st or 100th percentile), then wait until the trend reverses: a "modest increase" before buying, a
   downturn before selling. Example: all-time low near 28% in June, but still falling; it reached nearly 20% six weeks later.
   Same lesson from the equity put-call ratio: in the 1990s it ranged about 30 to 55 and "buy above 50" worked, then it
   went to 70-75 and static buyers were buried (p. 775). Most useful for sellers: implied volatility usually does not fall
   until the news is out or buyers give up.
4. Lesser methods: historical against its own past (he calls it inferior: it says nothing about option prices and a stock's
   character can change; Rambus went from a 50-110% range to above 120% after February 2000) (pp. 775-777); or using only
   past price moves (pp. 786-787, below).

**Check the news (p. 778).** Cheap options on a stock under an all-cash tender offer: do not buy. Expensive options before
an FDA ruling or similar event: do not sell. No news explaining the extreme: go on.

**Step 2 - choose the strategy (pp. 778-781).** Keep it simple.
- **Volatility too low: buy a straddle [OK]** if the price is near a strike, or a **strangle [OK]** if it sits between
  strikes; strikes no more than one strike apart (5 points on a stock) (pp. 778-779).
- Expiration: "several months" for a position trader. No best length; let the probability calculator choose. The
  mid-range months usually come out best (in his December example the July or October straddle, 7-10 months) (pp. 778-779).
- Make it delta-neutral with the deltas. Example: stock 39.60, October 40 call 6 (delta 0.60), put 5 (delta -0.40): buy 2
  calls and 3 puts for 27 points. Break-evens: up = 40 + 27/2 = 53.50; down = 40 - 27/3 = 31.00 (p. 779).
- Table 39-1 (p. 780, partly garbled, rebuilt from the readable cells): call deltas 0.48 / 0.52 / 0.55 / 0.58 / 0.60 / 0.62
  for January / February / April / July / October / next-January LEAPS; neutral ratio about 1 to 1 for the first three and
  2 calls to 3 puts for the last three; debits 2.75 / 4.60 / 6.85 / 23.05 / 27.00 / 30.95; downside break-evens
  37.25 / 35.40 / 33.15 / 32.30 / 31.00 / 29.68; upside 42.75 / 44.60 / 46.85 / about 51.5 / 53.50 / 55.47.
- **Calendar spread [OK]** also has positive vega but limited profit; "only modestly used". Variant: buy a slightly
  out-of-the-money call calendar and put calendar; if nothing happens the short options expire and a cheap long strangle
  is left. Drawback: a quick move loses where a plain straddle would not (p. 780).
- **Volatility too high (pp. 780-781):**
  - Sell an out-of-the-money put and call (short strangle) **[MARGIN]**, strikes far enough that the chance of the price
    touching either is small, yet with enough premium to be worth it; he dislikes selling options for small fractions.
    Usually short-term options, but look at all months.
  - "Next best choice ... I suppose": the **credit spread [OK]**. Its fault: the protection bought is as dear as the option
    sold, and if volatility falls the profit is small, perhaps less than the commissions to close (p. 781, p. 787).
  - Ranking of underlyings for naked selling: index options best, futures next, stocks last, because of gaps (p. 781).
    Expensive stock or futures options point to the credit spread instead.

**Step 3 - probability calculator (pp. 782-783).** Historical volatility is the input (conservative choice, Chapter 38).
Compute the break-evens, then the chance of EVER trading there during the life of the position, best with a fat-tail Monte Carlo.
- **Buy volatility only if the chance of ever passing a break-even is above 80%.**
- **Sell volatility only if the chance of ever trading at a loss-making price is below 25%.**
- Even with good probabilities, do not buy volatility in a high percentile or sell it in a low percentile (p. 782).
- OEX example (index 650, about five weeks, Table 39-2, p. 783): strangle 500 / 800: call 0.20, put 0.40, chance of
  touching 4% / 1%. 550 / 750: 1.50 and 2.00, 17% / 11%. 570 / 730: 3.00 and about 3.70, 30% / 20%. 600 / 700: 8.80 and 8.50,
  44% / 40%. The last two fail the 25% rule; the first pays only $60. He picks 550 / 750: about $320 after commissions on
  a recommended margin of 15% of the higher strike ($11,250), about 2.8% for the month. He says such returns must not be
  annualised. **[MARGIN]** Dated: OEX, old margin rules. Defined-risk form: iron condor with the same short strikes.
- For a straddle also compute the chance of a 20% return, or of the price going 20% beyond a break-even (the point where
  he would take partial profits or adjust) (p. 783).

**Step 4 - past price moves (pp. 783-786).** Ask how often the underlying moved the needed PERCENTAGE (not points) within the
holding time. Example: October 40 straddle for 11 with the stock at 39.60 and 10 months left = 28%. It moved 11 points in
10 months 77% of the time ("okay, but not great") but 28% in 10 months over 90% of the time. Then draw a histogram of
all past 10-month moves in units of the break-even distance:
- good: nearly every case reaches 1 unit, many reach 2 or 3, and the bars are continuous;
- bad: a cluster between -1 and +1 (moves that only just reach break-even cannot be harvested): do not buy, whatever the
  other screens say;
- bad: most of the mass beyond 3 with gaps below (one freak round trip that will not repeat).
A candidate that appears on more than one Step 1 list is the best kind (p. 791).

**Selling volatility with limited risk (pp. 787-790).**
- Reverse calendar: sell the longer-term option, buy the nearer one at the same strike. Negative vega. Profit is small
  because the spread never shrinks to zero. **[MARGIN] in practice:** he says stock and index margin rules treat the short
  longer-term option as naked once the near one is the only cover (p. 790). Not available to the owner.
- **Volatility backspread (pp. 788-790):** sell one longer-term at-the-money option, buy more nearer-term out-of-the-money
  options, delta-neutral, negative vega. Example: stock 115 in early June, options very dear. July 130 call delta 0.26,
  vega 0.10 (price garbled; the 8-point credit implies 2.50); October 120 call 13, delta 0.53, vega 0.27. Buy 2 July 130,
  sell 1 October 120: credit 8, position vega -0.07 ($7 per volatility point). Large profit on a big rally, about the
  credit on a collapse, worst case the stock at 130 at July expiration. Rule: close before the near-term expiration; never
  let it reach the maximum-loss point. Do not use it when the longer-term option has a much lower implied volatility than
  the near one (so it rarely suits LEAPS). Consider the put version, or both (smaller maximum loss, wider losing zone).
  **[MARGIN]** for the same reason as the reverse calendar (long legs expire first). Nearest form for the owner: an
  iron condor or iron butterfly in one expiration.

#### Part 2: trading the volatility skew (pp. 791-798)

- Calls and puts at the same strike must have the same implied volatility (arbitrage). Different strikes need not, and
  no arbitrage removes the difference (p. 793).
- General pattern: out-of-the-money options a little higher than at-the-money; longer-term lower than short-term; many
  exceptions (p. 792). Stock example: 41% / 47% / 53% for the January 45 / 50 / 55 calls and 38% / 45% for February 45 / 50;
  buy the low, sell the high in a neutral ratio, after asking whether there is a reason (takeover rumour) (pp. 791-792).
- A "standard deviation of the implieds" reduces the spread of the readings to one number for screening (Chapter 40);
  on a given day perhaps 20 stocks and 10 futures qualify (p. 792).
- **Index skew ("reverse" or negative skew), permanent since the 1987 crash (pp. 792-794).** Out-of-the-money puts are the
  dearest, out-of-the-money calls the cheapest. Illustration, OEX 580, average 16%: strikes 550 / 560 / 570 / 580 / 590 /
  600 / 610 at 22% / 19% / 17% / 16% / 15% / 14% / 13%. Causes he gives: demand for protective puts after portfolio
  insurance failed, higher margin for naked index puts (less supply), and institutions selling out-of-the-money calls to
  pay for the puts (collars). He says all index options show this.
- His claim: the skew does not match the real distribution; it "says" a fall is likelier than a rise, and he says the
  opposite is true. So a position held to expiration that sells the high-volatility strike and buys the low-volatility
  strike has a positive expected return, because the skew must vanish at expiration (pp. 794-795, 798).
  Mine: this claim is not tested in the book and Chapter 38's own fat downside tail argues against it. Treat it as a hypothesis.
- **Three trades for the index skew (p. 794):**
  1. Put bear spread: buy the higher-strike put, sell the lower (example: buy 10 June 560 puts, sell 10 June 540). **[OK]**
     Directional: needs a fall; the skew alone will not pay before expiration.
  2. Put ratio spread: buy 10 June 560 puts, sell 20 June 550. **[MARGIN]** (naked extra puts; a severe decline causes
     severe losses). Use when implied volatility is in a HIGH percentile. Defined-risk form: add a further-out long put to
     make a put butterfly or broken-wing butterfly.
  3. Call backspread: sell 10 June 580 calls, buy 20 June 590. **[OK]** (short call covered by the longs; needs spread
     approval, risk = strike gap less credit). Use when implied volatility is in a LOW percentile. Can be set for a credit.
     Worst result at the long strike at expiration.
  A neutral trader picks 2 or 3 by percentile, not both, so that a move of implied volatility back to the 50th percentile also helps (p. 795).
- Sticky skew (pp. 795-796): assume the at-the-money strike keeps the average volatility as the index moves and the skew
  travels with it. Then a rise to 600 lifts the 600 calls from 14% to 16% and the 590 from 15% to 17%, which helps the 2-by-1
  backspread (twice as many longs, and vega is largest at the money). Project profits before expiration with the skew kept in place.
- **Forward (positive) skew** in gold, silver, sugar, soybeans, coffee: out-of-the-money calls dearest. Soybeans at 580:
  12% rising to 23% from the lowest to the 675 strike (lowest strikes garbled). Mirror trades: call bull spread **[OK]**,
  put backspread **[OK]** (low percentile), call ratio spread **[MARGIN]** (high percentile) (pp. 796-797). **[FUTURES]** markets.
- Exit: if the skew disappears while the trade is on, take the profit. Otherwise use the normal follow-up for the
  strategy: protective action on ratio spreads; partial profits and rolling the longs toward the money on backspreads (pp. 797-798).

**Chapter summary (pp. 798-799).** Most volatility traders prefer buying volatility: limited risk, large possible reward,
gaps help, and checking once a day is enough. He admits it is "not a 'lock'".

### Chapter 40 - Advanced concepts (pp. 800-861)

**Argument.** A position can be reduced to a few risk numbers (the "Greeks"). "Neutral" means being indifferent to at least
one of the things that move option prices. A neutral trade is built around a mispricing (one option cheap against
another) so that it can pay whichever way the price goes (pp. 800-801). Delta-neutral alone is not neutral.

**The Greeks (pp. 801-820).** All model values; example stock "XYZ" at 50 unless said.

| Greek | Meaning | How it behaves | Page |
|---|---|---|---|
| Delta | option move per 1 point in the underlying; also a rough chance of finishing in the money | Low volatility: in-the-money deltas higher, out-of-the-money lower. 3 months, strikes 40 / 45 / 50 / 55 / 60 / 65: low-volatility stock 100 / 93 / 51 / 11 / 1 / 0; high-volatility stock 94 / 78 / 58 / 29 / 13 / 5 (x 0.01). With more time, in-the-money deltas fall and out-of-the-money deltas rise: 1 year 92 / 79 / 61 / 41 / 25 / 14; 6 months 97 / 83 / 57 / 30 / 12 / 4; 3 months 99 / 90 / 59 (garbled) / 18 / 5 / 0. At-the-money delta drifts down toward 0.50 as weeks pass (0.566 at 20 weeks) | 802-806 |
| Position delta | option delta x shares per option x quantity; = equivalent stock position (ESP) | Example: short 4,500 shares, short 100 April 25 calls (0.89), long 50 April 30 calls (0.76), long 139 July 30 calls (0.74) = +686 shares | 804-807 |
| Gamma | change in delta per 1 point; always positive for a long option | Largest at the money, near zero deep in or out. At the money it explodes as expiration nears: 1 year 0.039, 6 months 0.058, 3 months 0.086, 2 months 0.108, 1 month 0.166, 1 week 0.288; with a day or two left a 2-point move takes delta from 0.50 to nearly 1.00 (gamma about 0.25). Out-of-the-money: more time = more gamma. Low volatility raises at-the-money gamma (0.097 at 20% against 0.066 at 30%) and lowers far out-of-the-money gamma. Very volatile stock: gamma about 0.02 at every strike | 807-812 |
| Position gamma | sum of gamma x 100 x quantity | Same position: +328, so delta goes to +1,014 one point up and +358 one point down. Long options = positive gamma (wants movement); short options = negative gamma (wants quiet) | 812-813 |
| Vega ("tau") | price change per 1 point of implied volatility; positive for long options | Largest at the money; grows with time: strikes 40 / 45 / 50 / 55 / 60 / 65 at 1 year 0.12 / 0.16 / 0.19 / 0.20 / 0.18 / 0.16; 3 months 0.02 / 0.06 / 0.09 / 0.08 / 0.05 / 0.02 (6-month row partly garbled). For long-dated or very volatile options the slightly out-of-the-money strike can have the top vega. A one-day option has almost none. Example position vega +$1,023 a point | 813-816 |
| Theta | price change per day; negative for long options | Near zero for long-dated, largest for short-dated at-the-money; larger on volatile stocks; decay is not linear, fastest at the end. 3 months: low volatility -0.004 to -0.008 a day, high volatility -0.013 to -0.016, nearly flat across strikes. Short options give positive position theta (example +$456 a day) | 816-818 |
| Rho | price change for a change in interest rates; calls positive, puts negative | Matters for long-dated and deep in-the-money options (LEAPS); nearly zero for short-dated. The least used | 818-819 |
| Gamma of gamma | change in gamma per 1 point | Sixth measure, for very volatile stocks | 819-820 |

Sign table (Table 40-8, p. 821, stock at the strike or midway between strikes; several cells were garbled, the text on
pp. 821-822 confirms these): call buy +delta, +gamma, -theta, +vega. Put buy -delta, +gamma, -theta, +vega. Straddle buy
0 delta, +gamma, -theta, +vega. Calendar spread 0 delta, -gamma, +theta, +vega. Bull spread +delta, -gamma, -theta, -vega.
Bear spread -delta, -gamma, -theta, -vega. Ratio spreads, naked sales, straddle sale: -gamma, +theta, -vega.
Mine: the bull / bear spread signs are for the stock midway between the strikes. Near the long strike gamma and vega turn
positive; near the short strike theta turns positive.

**Delta-neutral construction (pp. 822-825).**
- Ratio = delta of one option / delta of the other. Example: stock 50, January 50 call 3.00 (delta 0.55, model value 3.50,
  so 0.50 cheap), January 55 call (delta 0.35, value 1.48), February 50 put 3.50 (delta -0.40, value 3.44).
  - Ratio spread: 0.55 / 0.35 = buy 7 January 50, sell 11 January 55. Profit zone at expiration about 51 to 62. **[MARGIN]** (4 uncovered calls).
  - Or a straddle of sorts: buy 8 January 50 calls and 11 February 50 puts (0.55 / 0.40). **[OK]**
  - If the stock slips to 49 and the cheap call returns to fair value, the ratio spread earns 0.40 on each of the 11 short calls = $440.
- Both are delta-neutral and both exploit the same cheap call, yet one wants a small move and the other a big one. He
  admits the method leans on trusting the model's "theoretical value" - "a big assumption" (p. 822).
- **Delta-neutral is neutral only for small moves (pp. 824-827).** Example: stock 88, 3 months, 30% volatility, sell 100
  July 90 straddles (call 5, put 5). Delta only -100 shares, but gamma -600 shares per point: two points down the
  position is long 1,100 shares, two points up it is short 1,300. **[MARGIN]**

**Anatomy of a short straddle (pp. 825-832) [MARGIN].** Same example (100 straddles sold at 10, stock 88):
- Loss on a quick move: first point = position delta ($100); second point = delta + gamma ($700); two points = 2 x delta + gamma = $800 (p. 828).
- Price shortcut: option price after a 2-point move = old price + 2 x delta + gamma (call 5.00 + 2 x 0.505 + 0.03 = 6.04; put 5.00 - 2 x 0.495 + 0.03 = 4.04) (p. 829).
- Theta -0.03 a day per option: +$600 a day for the position. Vega 0.18 per option: -$3,600 per volatility point (p. 829-830).
- Only time decay is certain to help. Volatility is "the greatest risk": it can fall only so far, but can rise a lot, and when
  it rises the price is usually jumping too. Rule: sell straddles only when there is a reasonable case that volatility is
  high and will fall (p. 831). In two weeks a one-standard-deviation rise to 93 makes the position short about 3,300 shares (p. 827-828).
- "In almost every case" implied volatility of index options was quite low before a crash, so a seller watching vega would
  not have been selling then (p. 830). Stated from memory, no table. Do not use one strategy all the time (for example always selling puts).
- With time: gamma rises, theta rises, vega falls. At expiration the example profits between 80 and 100 (p. 831-832).
- Covered writing and naked put selling have the same negative gamma and vega plus positive delta: he calls that worse
  than the short straddle (p. 832).
- Ratio trap from the futures chapter: beans 583, buy 1 January 575 call at 19.50 (15% implied, delta about 0.55, gamma
  0.0100), sell 6 January 675 calls at 2.25 (23%, delta 0.09, gamma 0.0026). Delta-neutral on paper, but position gamma =
  0.01 - 6 x 0.0026 = -0.0056: it turns short fast in a rally. Neutralise gamma first, then delta (pp. 832-833). **[MARGIN] [FUTURES]**

**Neutral in more than one Greek (pp. 833-839).**
- Method: (1) set the ratio so the chosen Greek is zero (or at a chosen value); (2) remove the leftover delta with the
  underlying. Delta is always fixed last. **[STOCK]: every example shorts shares to finish; the owner cannot. A third
  option can take the place of the stock (three equations, three unknowns, p. 839), but with one short option per long the
  result is still an uncovered ratio in most cases.**
- Gamma-neutral ratio = gamma1 / gamma2. Example: stock 60, October 60 call (delta 0.60, gamma 0.050), October 70 call (0.25,
  0.025): buy 1, sell 2; leftover delta +10 shares per spread; short 1,000 shares against 100 x 200 (p. 834). **[MARGIN] [STOCK]**
- Selling volatility without price risk: stock 48, 3 months, 35%. April 50 call 2.50 (delta 0.47, gamma 0.045, vega 0.08),
  April 60 call 1.00 (0.17, 0.026, 0.06). Ratio 0.045 / 0.026 = 1.73: long 100, short 173, short about 1,759 shares.
  Position vega -$238 a point (pp. 835-836). **[MARGIN] [STOCK]**
- As equations (pp. 837-839): 0.045x + 0.026y = 0 (gamma) and 0.08x + 0.06y = -2.5 (vega of -$250). Solution x = 104.80,
  y = -181.45: buy 105, sell 181, short 1,858 shares. At least one equation must be non-zero or the answer is all zeros.
  Let a computer scan many pairs and prefer one with positive theta.
- A position neutral in everything has no profit left; only market-makers want that (p. 835).

**Projecting a position forward (pp. 839-846).**
- Price grid: future price = current price x e^(a x v x sqrt(t)), a = -2.0, -1.5, ... +2.0 standard deviations, t in years.
  Stock 60, 35% volatility, 7 days: 54.46 / 55.79 / 57.16 / 58.56 / 60.00 / 61.47 / 62.98 / 64.52 / 66.11. 14 days: 52.31 to 68.82.
  Do not test every date at the same prices; the grid must widen with time (p. 840).
- At each grid price compute profit, delta, gamma, theta, vega. Keep the current implied volatility structure (the skew)
  in the model, or a trade that sells dear options will look better than it is (p. 841).
- Example: long 100 January 60 calls (delta 0.565, gamma 0.0723, theta -0.020, vega 0.109), short 240 January 70 calls
  (0.204, 0.0298, 0.019, 0.080), short 800 shares. Delta -46, gamma +8, theta +$256 a day, vega -$830 a point (p. 841).
  Expected profit about $800 in 7 days, $2,600 in 14 days; upside break-even about 65 in 7 days, 67.50 in 14 days.
  Neutral only between about 57 and 63; above 63 gamma turns sharply negative (pp. 842-845; the tables were largely garbled). **[MARGIN] [STOCK]**
- Follow-up choices (pp. 845-846): (a) delta only: buy back the 800 shares at 64.50 if reached within a week, 65.50 within
  two weeks; does nothing for gamma. (b) Gamma first: negative gamma can be cured only by buying options, never with
  stock: cover 100 of the January 70 calls (gamma 0.07 each) when the position is 700 shares gamma-short, then re-short
  stock for delta. This costs theta and vega. (c) Close the trade if the volatility fall has already paid; use the point
  where negative gamma builds as the exit. (d) Accept the gamma knowingly. He says no adjustment is the one correct answer; it is partly an art (p. 846).
- Rule (p. 846): know at least delta, gamma, theta and vega of every position.

**Long gamma positions (pp. 847-855).**
- Simple long-gamma positions: long straddle, backspread, reverse calendar (buy near, sell far). They are usually long
  theta risk and vega as well (p. 847).
- Gamma-long, delta- and vega-neutral: stock 60, March 60 call 3.20 (delta 0.54, gamma 0.0510, theta 0.033, vega 0.089),
  June 60 call (0.57, 0.0306, 0.021, 0.147). Equations 0.0510x + 0.0306y = 10 and 0.089x + 0.147y = 0 give x = 308, y = -186:
  long 308 March, short 186 June, short 6,000 shares. Theta -$625 a day (pp. 847-848). **[MARGIN] [STOCK]**
  Result with the stock unchanged: -$4,975 after 7 days, -$10,141 after 14 days, -$78,907 at March expiration; and vega
  turns more and more negative as the long near options age (pp. 849-851).
  His verdict: statistically such a position has a "negative expected return" and loses over the long run; only for
  cases where the near options are about to overheat (takeover rumour). Get the move quickly or cut the loss (pp. 850, 852).
- Long gamma AND long vega (+$1,000 a point): long 243 March, short 80 June, short 8,500 shares; loses about $630 a day.
  "Overly risky" (pp. 853-854). **[MARGIN] [STOCK]**
- Long vega only (gamma- and delta-neutral): short 64 March, long 106 June, short 2,600 shares; loses only $11 a day;
  a calendar with extra longs. Downside risk because the short stock cannot cover the extra June calls. He rates it
  "probably the best of the three" (pp. 854-855). **[STOCK]**; without the stock it is a ratio calendar with extra long calls **[OK]** but bullish.
- Matches a test here: long gamma in same-day options (straddles, butterflies) lost at every hour. McMillan's own table shows
  why: theta is the price of gamma, and he calls the expected return negative.

**Numerical Greeks (pp. 855-856).** Delta = N(d1). Others by re-pricing: gamma = delta at (price + 1) - delta at price;
vega = price at (volatility + 1 point) - price; theta = price with one day less - price; rho = price at (rate + 1 point) - price.

**Gamma of gamma (pp. 856-859).** Near zero far out of the money; positive while approaching the strike (peak while still
out of the money); negative from about the money, most negative slightly in the money; near zero for long-dated options.
Example index call, 350 strike, 1 month: gamma about 0.031 at the money, 0.010 at 330, 0.0086 at 370. Position example: 22 shares per point.

**Implied deviation: one number for how far the strikes disagree (pp. 859-860).**
- Implied deviation = sqrt( sum of (each option's implied volatility - average)^2 / (number of options - 1) ).
- Percent deviation = implied deviation / average implied volatility.
- Example: nine calls (45 / 50 / 55 strikes, three months) at 21, 21, 23, 32, 30, 28, 40, 37, 34%: average 30.44, sum of squares
  389.26, deviation 6.98, percent deviation 23%.
- Rule: above 15% is "usually significant": look for neutral spreads. Refinement: weight by volume and distance from the strike.
- Mine: on SPX the skew is always there, so this number is always high; it only helps as a time series (is today's skew steep
  or flat against its own past?).

## Formulas and rules of thumb

| Item | Formula or rule | Page |
|---|---|---|
| Historical volatility | Annualised standard deviation of price changes; 10-, 20-, 50-, 100-day windows; 20-day is the usual one | 685, 687 |
| Implied volatility | Volatility that makes the model price equal the market price; found by iteration | 690 |
| Composite implied volatility | One number a day: each option's implied volatility weighted by volume and by closeness to the money; smooth with a 20-30 day (exponential) average | 688, 693, 770 |
| Implied volatility percentile | Rank today's composite against the last 600 trading days; at or below 10th = cheap, at or above 90th = expensive | 770 |
| Range-width test | Cheap only if a rise to the 50th percentile within a month would at least offset a month of decay | 771 |
| Implied against historical (buy) | Implied < 80% of each of the 10-, 20-, 50-, 100-day historical figures, AND not in a high percentile, AND convergence within a month would be profitable | 772-773 |
| Forecast-error chart | 20-day average implied minus the 20-day historical measured 20 days later; above 0 = options were overpriced | 693-694 |
| Trend filter | At a 1st / 100th percentile reading, wait for the implied volatility trend to reverse before trading | 773-775 |
| Seller's warning signs | Sudden jump in option volume or in implied volatility with no public reason: stand aside | 700-701 |
| Vega | Price change per 1 point of implied volatility; call = put at the same strike; largest at the money; falls with time (0.098 at 3 months, 0.010 at 1 day in his example) | 706-708, 816 |
| Position vega | Sum of contracts x vega x 100; positive when options are cheap, negative when dear | 713 |
| Volatility against decay | 3-month at-the-money call at 20%: needs 25.9% after 1 month, 38.1% after 2 months to hold its price | 714 |
| In-the-money put time value | = same-strike call price + dividends - carrying cost | 721 |
| Neutral straddle ratio | Puts : calls = call delta : put delta (3 : 2 at 40% volatility, 2 : 1 at 110%, 6 months) | 711-712 |
| Break-evens of an a-call, b-put straddle | Up = strike + cost / a; down = strike - cost / b (2 x 3 at 27 points: 53.50 and 31.00) | 779 |
| Volatility input | Buying: lowest of the 10-, 20-, 50-, 100-day historical. Selling: highest. Abnormal period: median over 600-1,000 days | 754-757 |
| Endpoint probability | P(below q) = N( ln(q / p) / (v x sqrt(t)) ); delta is about the same number | 758-760 |
| "Ever" probability | Chance of touching a price at any time; higher than the endpoint figure (10% endpoint = 20% ever, 22% with fat tails, in his example) | 760-763 |
| Volatility buy threshold | Chance of ever passing a break-even > 80% | 782 |
| Volatility sale threshold | Chance of ever touching a loss price < 25% (naked sellers often use 15%) | 763, 782 |
| Past-move test | Share of past windows (same length) with a move of at least (straddle cost / price) %; he liked over 90%, shrugged at 77%; check the histogram | 784-786 |
| Expected return | Sum of (profit at price x probability of price) / investment; use "ever" or fat-tail probabilities | 764-765 |
| Fat tails | 30-day moves beyond 4 standard deviations: 12 times (down) and 20 times (up) the normal-curve count in 2.5 million stock-days, 1993-2000 | 746 |
| Skew trades | Index (puts dear): put bear spread, put ratio spread (high percentile), call backspread (low percentile). Positive-skew futures: mirror | 794-797 |
| Implied / percent deviation | sqrt( sum (iv - mean)^2 / (n - 1) ) / mean; above 15% = look for spreads | 859-860 |
| Position delta (ESP) | Option delta x shares per option x quantity, summed | 804 |
| Loss on a quick 2-point move | 2 x position delta + position gamma | 828 |
| Option price after 2 points | Old price + 2 x delta + gamma | 829 |
| Delta-neutral ratio | Delta of option A / delta of option B | 822 |
| Gamma-neutral ratio | Gamma of A / gamma of B; then fix delta with the underlying | 834 |
| Two-Greek design | Solve gamma_A x + gamma_B y = G and vega_A x + vega_B y = V; fix delta last | 837-839, 847 |
| Price grid | Future price = price x e^(a x v x sqrt(t)), a from -2 to +2 in steps of 0.5 | 840 |
| Numerical Greeks | Re-price with price + 1, volatility + 1 point, one day less, rate + 1 point | 855-856 |
| Unlike-market ratio | (v1 x p1 x u1 x delta1) / (v2 x p2 x u2 x delta2) | 677 |
| Crack spread | ((gasoline + heating oil) x 42 - 2 x crude) / 2 | 661 |
| Margin he quotes for naked index options | At least 10% of the index; he recommends reserving 15% of the strike. Dated | 783 |

## Strategy cards

| Name | Structure | When the author uses it | Risk (defined? needs margin?) | Adjustments / exit | Page |
|---|---|---|---|---|---|
| Long straddle (volatility buy) | Buy call and put, same strike, several months out (he favours the mid-range months, about 7-10 months in his example); ratio set by deltas (often 2 calls : 3 puts) | Implied volatility at or below the 10th percentile of 600 days, range wide, trend turned up, no news reason, chance of ever reaching a break-even above 80%, past moves confirm | Defined (premium). No margin. **[OK]** | Take partial profits or adjust once the price is about 20% past a break-even; gains also from implied volatility returning to the 50th percentile. Check once a day | 778-786, 798 |
| Long strangle | Buy call one strike above and put one strike below the price | Same, when the price sits between strikes | Defined. **[OK]** | As straddle | 778-779 |
| Calendar spread | Sell near month, buy later month, same strike | Low implied volatility when no quick rise is expected; never when volatility is spiked | Defined (debit). **[OK]** | Positive vega; if the short leg expires worthless a cheap long option is left; a quick move loses | 734-736, 780 |
| Double calendar into strangle | Out-of-the-money call calendar plus out-of-the-money put calendar | Cheap options, no catalyst in sight | Defined. **[OK]** | Hold through the near expiration, keep the long strangle | 780 |
| Short strangle | Sell out-of-the-money call and put | Implied volatility at or above the 90th percentile and turned down, public reason known, chance of touching either strike below 25%, index preferred | Unlimited. **[MARGIN]**. Defined-risk form: iron condor | Roll down and out, or close, if a strike is touched (p. 759); he would not sell for small fractions | 759, 780-783 |
| Credit spread / iron condor | Short strangle with further-out longs | "Next best choice" for those who will not go naked; dear stock or futures options | Defined. **[OK]** | Small profit if volatility falls (may not cover costs); defensive action usually destroys the profit, so check the "ever" probability first | 763-764, 781, 787 |
| Short straddle | Sell call and put at the same strike | Only when volatility is high and expected to fall | Unlimited. **[MARGIN]**. Defined form: iron butterfly | Watch gamma and vega, not delta | 825-832 |
| Reverse calendar | Sell later month, buy near month, same strike | Dear options, wants limited-risk short volatility | Treated as naked by margin rules. **[MARGIN]** | Small profit; close before the near expiration (not verified against the scan: on these pages that exit rule is stated for the volatility backspread) | 787-788, 790 |
| Volatility backspread | Sell 1 longer-term at-the-money, buy 2 or more nearer-term out-of-the-money, delta-neutral, negative vega | Options very dear; not when the far month's implied volatility is much lower than the near | **[MARGIN]** (long legs expire first). Nearest defined form: single-expiry iron condor | Close before the near expiration; worst point = long strike at near expiration | 788-790 |
| Call + put credit spread | Buy the call; sell an out-of-the-money put, buy a further-out put | Bullish but calls are dear (implied near the top of its range) | Defined, but larger than the call alone (17 against 10 in the example). **[OK]** | "Reasonably tight" stop on the whole position; better than the call above 87 at expiration in the example | 728-731 |
| Call bull spread | Buy lower call, sell higher call | He mostly argues against it; if used, wide strikes or both out of the money | Defined. **[OK]** | Negative vega when centred; widens fully only near expiration | 723-727, 765 |
| Put credit (bull) spread | Sell higher put, buy lower put | Not when a strike is at or in the money (use calls) | Defined. **[OK]**; early assignment on American options (SPY) | Hurt by rising volatility and a fall together | 731-733 |
| Put bear spread | Buy higher put, sell lower put | Bearish view, or to lean on the index skew | Defined. **[OK]** | Small help from a volatility rise; slow to widen when volatility is high; outright put often better | 733-734, 794 |
| Put ratio spread (skew) | Buy 1 put, sell 2 lower puts | Index skew with implied volatility in a HIGH percentile; moderately bearish | Large downside. **[MARGIN]**. Defined form: put butterfly / broken-wing butterfly | Protective action if the index falls toward the short strike; take profit if the skew flattens | 794-798 |
| Call backspread (skew) | Sell 1 call, buy 2 higher calls (delta 0.40 against 0.20 in the example) | Index skew with implied volatility in a LOW percentile; bullish or neutral | Defined (strike gap less credit). **[OK]** | Worst at the long strike at expiration; take partial profits and roll the longs toward the money | 794-798 |
| Delta-neutral ratio spread | Buy the cheap option, sell more of a dearer further-out option (7 : 11 in the example) | One option cheap against another | **[MARGIN]** | Close when the mispricing disappears | 822-824 |
| Delta-neutral "straddle" | Buy the cheap call and enough puts (8 : 11) | Same mispricing, wants movement | Defined. **[OK]** | As long straddle | 823-825 |
| Negative-vega ratio spread, gamma- and delta-neutral | Long 100 lower calls, short 173-240 higher calls, short stock | Sell volatility without price exposure | **[MARGIN] [STOCK]** | Re-neutralise gamma first by buying back short calls, then delta with stock; or exit when gamma turns negative | 835-846 |
| Long-gamma reverse ratio calendar | Long 308 near calls, short 186 far calls, short stock | Expects an explosion in the near options | **[MARGIN] [STOCK]**. Negative expected return by his own words | Needs the move fast; cut losses | 847-852 |
| Long-vega ratio calendar | Short 64 near calls, long 106 far calls, short stock | Expects implied volatility to rise | As he builds it (short 2,600 shares): **[STOCK]**. Without the stock: defined, bullish. **[OK]** without stock | Downside risk; best of his three | 854-855 |
| In-the-money option pair for a spread view | Buy in-the-money call on market A, in-the-money put on market B, sized by the unlike-market ratio | Relative-value view on two markets, wants a second way to win from a big move | Defined when both are long options. **[OK]** (his examples are **[FUTURES]**) | Hedge with the underlying when one leg dominates; lift the hedge when the weak leg's delta is back near 0.75 | 667-677 |
| Futures-option calendar | Options on two different futures months | Alternative to an intramarket futures spread | Can lose more than the debit. **[FUTURES]** | Judge by the futures spread | 662-666 |

## Testable rules for SPY / SPX

| Rule precise enough to code | Fits the no-margin rule (else nearest defined-risk version) | Matches something already tested? | Data needed |
|---|---|---|---|
| R1. Each day rank SPX composite implied volatility (or VIX as a stand-in) against the prior 600 trading days. At or below the 10th percentile, and after the first day the 5-day trend turns up, buy a delta-neutral straddle 3 to 7 months out. Exit at +20% beyond a break-even, or when the percentile is back to 50, or with 1 month left (pp. 770-783). Mine: the 5-day trend, the 3-7 month window and the three exits are coding choices; the book says only "several months" (7-10 months in its example, p. 779), a "modest increase" in implied volatility before buying (p. 774), and partial profits or an adjustment at 20% past a break-even (p. 783) | Yes (long options) | Not tested in this form. The 0DTE straddle test (loses every hour) is a different horizon; his own Table 37-2 says vega is near zero at 1 day | VIX or SPX chain daily from about 2 years before the test start; 3-7 month option quotes |
| R2. Range-width filter for R1: only trade if re-pricing the straddle one month later at the 50th-percentile volatility gives at least today's price (p. 771) | Yes | No | Same |
| R3. Buy screen: implied < 0.8 x each of the 10-, 20-, 50-, 100-day historical volatilities, and percentile not high (p. 772). Count how often it fires on SPY | Yes | No. Expectation (mine): rarely fires on the index, because index implied sits above realised most of the time (pp. 693-694) | SPY daily closes, at-the-money implied volatility |
| R4. Forecast error: 20-day average implied minus 20-day realised measured 20 days later, daily series; share of days above zero (pp. 693-694) | Diagnostic only | Related: selling same-day and next-day iron butterflies was flat to negative after costs, so a positive gap alone was not payable there | VIX or at-the-money implied, SPY closes |
| R5. Probability gate for long volatility: Monte Carlo (lognormal and bootstrapped real SPY returns) with volatility = lowest of the 10-, 20-, 50-, 100-day figures; trade only if P(touch either break-even before expiration) > 80% (pp. 754, 782) | Yes | No | SPY daily closes |
| R6. Probability gate for short volatility: iron condor only if P(touch either short strike before expiration) < 25% (test 15% too) using the highest historical volatility, AND percentile at or above 90 and falling (pp. 755, 763, 782) | Iron condor instead of his naked strangle | Partly: iron butterflies (at-the-money shorts, P(touch) near 100%) failed; far out-of-the-money condors with these gates were not tested | SPX or SPY chain with bid / ask, daily closes |
| R7. Past-move test: for a straddle costing c% of the price with T days left, compute the share of all past T-day windows in which SPY moved at least c% at some point, and how many reached 2c% and 3c%; require over 90% and a spread-out histogram (pp. 784-786) | Yes | No | SPY daily history |
| R8. On dip-buy signal days with VIX at or above 30: compare (a) call alone, (b) call + out-of-the-money put credit spread (short put about 10% below, long put about 20% below, same expiry, as in his example; also test delta-based strikes), (c) call debit spread. Report by account risk (pp. 723-731) | Yes, all three defined | (a) and (c) tested: the spread earned less. (b) not tested | Existing dip-buy day list, chain quotes |
| R9. Debit spread drag: on days when implied volatility is in the top quintile, measure 5-day profit of a centred call spread against the at-the-money call for the same SPY move (pp. 725-727) | Yes | Yes, agrees: spreads earned less than the single option | Chain quotes |
| R10. Calendar: buy an at-the-money calendar (short about 2 months, long about 5 months) only when the percentile is at or below 10; never at or above 90. Mark daily; attribute profit to vega against decay (pp. 734-736, 780) | Yes | No | Chain quotes, two expiries |
| R11. Skew, low volatility: percentile at or below 10: sell 1 call near delta 0.40, buy 2 calls near delta 0.20, same expiry, hold to expiration (pp. 794-796) | Yes (defined: strike gap less credit) | No | Chain quotes |
| R12. Skew, high volatility: percentile at or above 90: his put ratio spread (buy 1, sell 2 lower) | No. Use a put butterfly or broken-wing butterfly (add a long put below) | Loosely: short iron butterflies failed; put butterflies as a skew trade not tested | Chain quotes |
| R13. Skew claim check: does a put bear spread bought at the skewed prices and held to expiration have positive expected value, as he says (pp. 794, 798)? Compute average payoff minus cost over all days | Yes | No. Mine: expect negative; index put skew has been a persistent premium | Chain quotes, settlements |
| R14. Touch against endpoint: for strikes at delta 0.10, 0.15, 0.25, measure how often SPX touched the strike before expiration against how often it finished beyond it (his 14-point gap example, pp. 759-760) | Diagnostic for credit spreads | No | SPX intraday or daily high / low, chain |
| R15. Fat tails on the index: count 1-day and 30-calendar-day SPY moves beyond 3 and 4 standard deviations (scaled by the 20-day historical volatility at the start) against the normal-curve count (pp. 741-747) | Diagnostic | No | SPY daily closes |
| R16. Seller's veto: no new short-premium position when the implied volatility percentile is below 50; test whether this filter removes the worst losses (p. 830 claim that volatility was low before crashes) | Applies to iron condors / credit spreads | No | VIX, chain quotes |
| R17. Percent deviation of implied volatilities across strikes (one expiry), tracked daily as its own percentile; test R11 / R13 only when it is extreme (pp. 859-860) | Diagnostic | No | Chain implied volatilities |

## Cautions

- **Stocks, not the index.** The fat-tail studies (Chapter 38) count single stocks in 1993-2000, a strong bull market, with
  overlapping 30-day windows and no significance test. He admits the bias. He also says index moves of this kind are far
  less frequent. Do not carry "option buyers do better than believed" over to SPY / SPX without the tests above.
- **Horizon.** His volatility buying uses options with several months to run. His own tables show vega of about 0.01 and
  theta several times larger for options with days left. Nothing in these chapters supports buying volatility in same-day or
  next-day options, and the tests here found it loses.
- **Model prices.** Almost every table is a Black-Scholes value with no bid-ask spread, no commissions and constant
  volatility. He says so in places (p. 723). Real results after the spread will be worse, as the butterfly tests here showed.
- **Opinion against evidence.** "Implied volatility is a poor predictor" (p. 698), "buyers have a much better chance"
  (p. 721, p. 750), "the skew is wrong and gives a positive expected return" (pp. 794, 798), "volatility was low before
  almost every crash" (p. 830): all are his judgment from charts or memory, none is a counted study. The expected-return
  findings on p. 765 are reported without numbers.
- **The skew claim conflicts with his own data.** He says the index skew overstates the chance of a fall, yet Chapter 38
  shows a fat downside tail and he cites 7- and 16-standard-deviation index falls.
- **Dated products and rules.** OEX (American-style, then the main index option) is used throughout; today the owner
  trades SPX (European, cash-settled, no early assignment) and SPY (American, shares). Monthly expirations only; no
  weekly or daily expiries. Margin figures (10-15% of the index for naked options, $400-$1,700 futures margins), commissions
  as a reason to avoid four-leg spreads, and the "naked" treatment of reverse calendars are old. Examples run to 1987-2001,
  with a few later edits (2006 RBOB contract).
- **Margin, stock and futures.** Short strangles and straddles, ratio spreads, reverse calendars, the volatility
  backspread, and every "gamma-neutral" construction need margin; all the multi-Greek examples also short stock.
  Chapter 35 is futures throughout. For the owner the usable forms are: long straddle / strangle, calendar, debit and
  credit spreads, iron condor / butterfly, call backspread, put butterfly, call + put credit spread.
- **Scale.** His examples trade 100 to 300 contracts. Greek-neutral ratios such as 105 : 181 cannot be approximated in a
  US$5,000 account; one or two contracts cannot be gamma- and vega-neutral at once.
- **Percentile on an index moves with the market.** He notes percentiles of many stocks move together with the broad
  market (p. 770). For SPX the composite percentile is in effect the VIX percentile; a low reading can stay low for many
  months (his own chart example fell from 28% to 20% after an "all-time low").
- **Selling the author's tools.** The "ever" probability formula is withheld and offered through his firm's software and
  website (pp. 759, 761, 770). Treat the stress on needing such a calculator with that in mind; a Monte Carlo is easy to write.
- **Scan quality.** Tables 37-1, 37-8, 38-4, 39-1, 39-2, 40-1 to 40-12, the P&L projections on pp. 842 and 849-850, and
  every chart were partly or wholly garbled. Numbers given above were read directly or rebuilt from the surrounding text
  and arithmetic; where rebuilt, that is said. The gamma formula on p. 855 and the endpoint formula on p. 758 were unreadable as printed.

