# Passarelli, "Trading Option Greeks" (1st ed., Bloomberg Press, 2008) - Part 1 notes

**Covers:** front matter, Introduction (pp. xiii-xix), Part I "The Basics of Option Greeks" = Chapters 1-8 (printed pp. 3-154),
the Part II opener and the first page of Chapter 9 "Vertical Spreads" (printed p. 157 only). Scan files p001-p180.
Printed page = file number minus 23 (checked: printed 3 = p026, printed 37 = p060). Chapters 9-17 are in the other reader's file.

Page numbers below are the printed ones. "My view" marks the note-writer's judgment, not the book's.
All examples in the book are illustrations chosen by the author (single stocks, 2006-2007 prices); none is a statistical test.
The book says itself that it is a "how-come" tutorial, not a trading system (pp. viii, xviii), and that its examples
may leave out commissions, fees, margin, interest and taxes (p. viii).

## Key rules and facts

1. A pricing model has six inputs (stock price, strike, time, rate, dividends, volatility). In practice the "theoretical value" is fitted to the market by adjusting the model inputs (the book says "the inputs"; that this is mostly volatility is my gloss); the Greeks are only as good as those inputs (pp. 24, 51-52).
2. Delta = option price change per $1 in the underlying = share equivalent (contracts x delta x 100). "Delta = chance of finishing in the money" is a rough trader's shortcut, not exact (pp. 25-28, 52).
3. More time or more volatility pulls every delta toward 0.50; less of either pushes ITM deltas to 1.00 and OTM deltas to 0. At expiry an option is "either stock or not" (pp. 29-31).
4. Gamma (delta change per $1) is highest at the money, in short-dated options, at LOW volatility. With 7 days left ATM gamma was about four times the 92-day figure while strikes about 7-9% away had none (pp. 35-37).
5. Price change over a move = average delta x move, about (delta + gamma / 2) per $1. Gamma makes a long option gain faster than it loses (pp. 32-34, 73, 97).
6. Theta in this book is the one-day decay on a seven-day week. It is highest at the money and accelerates: for a $70 stock's ATM call it was 0.075 with 10 days left, 0.118 at 4, 0.171 at 2, and 0.443 on the last day - the whole remaining value (pp. 38, 41-42).
7. Market makers "take the day out" during the session and price much of the weekend by Friday afternoon; small intraday cheapening is often this (pp. 38-39). Anecdote.
8. Vega = price change per 1 point of IV; the same for the call and the put of one strike; highest at the money; shrinks toward expiry (ATM: 0.094 at 12 weeks, 0.055 at 4, 0.028 at 1) (pp. 43-45).
9. Because short-dated vega is tiny, front options' IV jumps around: the same $0.10 price change is 1 IV point at 240 days, 3 points at 21 days, about 7 points at 7 days. IV noise across the bid-ask = spread / vega (pp. 63, 68-69).
10. Gamma and theta come together: long options = positive gamma, negative theta; short = the reverse; bigger gamma tends to mean bigger theta. He rates this the most important consideration for many strategies (p. 93).
11. Expected one-day move (1 standard deviation, about 68%) = IV / 16; for N trading days multiply by sqrt(N). IV 32% = 2% a day, 9.38% over 22 days (pp. 61-62).
12. IV usually moves opposite to price: it falls on rallies and jumps on declines. A winning long call gives a little back on vega; a short put is hit by delta and vega together (the "double whammy") (pp. 65-66, 75, 101-102).
13. IV tends to revert to its own range (measure it over 3-12 months), but the range itself can shift for years (SPX 10-13% in the second half of 2006, 20-30% in 1998-2003) (p. 64).
14. Term structure: front month below later months when volatility is declining, above them when volatility is rising. Strike skew: downside strikes carry higher IV than upside strikes (pp. 67-70).
15. Long ATM call, short hold: worry about delta first, theta second, vega third. If the stock stands still for three of the option's six weeks, about 30% of the premium is gone (pp. 73-75).
16. Long OTM call: cheap, low theta, but needs a large fast move through the strike; a 0.185 delta finishes below the strike more than four times in five at expiry, so the winners must pay well enough to cover the more frequent losers (his example winners: +150% and +420%) (pp. 77-81).
17. Long ITM call: mostly intrinsic value; only the time value (13% of the premium in his example) can be lost to time and IV; behaves like stock with a floor (pp. 81-83). Matches our stock-replacement result.
18. Option buyers: put the expected decay into the plan before entry, look at theta on the planned exit day, compute average daily theta = premium lost / days, leave before the last stretch, and act fast if the move does not come on time (pp. 85-86).
19. Apart from interest-rate strategies and perhaps some arbitrage trades, every option trade is a volatility trade. If volatility is priced efficiently neither buying nor selling options has a built-in edge; sellers win often and lose big, buyers the reverse (pp. 88-91). Agrees with our tests.
20. "Would I Do It Now?": if you would not open the position today at today's prices and information, close it (p. 97).
21. Turn an option-price stop into an underlying price: move = option price change / (delta + gamma / 2); measure from the side of the quote you must trade on, and allow for the spread (pp. 96-97).
22. For premium sellers the nearest at-the-money option has the highest daily theta even when its IV is the lowest; when a short option is nearly worthless, decide in plain dollars whether the last nickel is worth the wait (pp. 105, 107).
23. Put-call parity: Call + Strike - Interest + Dividend = Put + Stock. Four synthetics follow (long call = long put + long stock, etc.). Adding stock changes only delta; a call and put at one strike have about the same IV, gamma and vega; theta differs (pp. 112-117).
24. Conversions and reversals are flat in every Greek but rho; boxes and jelly rolls are nearly flat in rho as well; a box is worth the strike difference minus interest. Market makers are "among the only" traders who can trade them at a profit; pin risk appears when the stock sits on the strike at expiry (pp. 121-129).
25. Rho is negligible for short-dated options (0.015 at 22 days against 0.858 at 750 days). Dividends matter through early exercise: exercise an ITM American call the day before ex-date when Dividend - Interest > the same-strike put's bid (pp. 49, 139-140, 146).

## Chapter notes

### Front matter and Introduction (pp. viii-xix)
- Disclaimer (p. viii): educational; examples may or may not be based on real data; costs are left out of the sums.
- Foreword (pp. xi-xii, Brodsky, CBOE): retail portfolio margining started early 2007; VIX options launched 2006. Dated context.
- Introduction: option volume grew about 107% from 2000 to 2005 against 53% for NYSE stock volume (p. xiii). Penny Pilot
  (one-cent ticks) began 2007 (p. xiv). Author was a CBOE market maker from 1998 for seven years, then a CBOE Options Institute teacher (pp. xii, xiv).
- Core idea (pp. xiv-xvi): professionals trade four directions - up, down, sideways and volatile. Direction is only one tradable
  part of a forecast; time, volatility and interest rates can be traded too. The Greeks measure each.
- Warning (pp. xvii-xviii): the most confident traders fell "fastest and hardest"; good traders are wrong as often as right.
  The common complaint he heard as a teacher: "I was right, but my position lost money" - the wrong structure for the forecast (p. xviii).
- What matters in the end is the exposure: risk at expiry and the position Greeks, not the strategy's name (p. xviii).

### Chapter 1 - The Basics (pp. 3-22)
Review chapter. Useful facts only:
- Time value = option premium - intrinsic value (p. 8). An option with no time value trades at "parity"; time value is also called "premium over parity".
- Volume vs open interest (pp. 4-5): volume counts contracts traded in the day; open interest is the running total of contracts still open.
- SPY vs SPX (pp. 9-10): SPY options deliver 100 ETF shares and are American style; SPY is about one tenth of the S&P 500.
  SPX is cash settled (in-the-money amount x $100; index 1303.50, 1300 call pays $350), European style (no early exercise),
  and (then) a.m.-settled: last trading day Thursday, settlement from Friday's opening prices. DATED: today SPX also has
  p.m.-settled expiries every weekday; the 2008 text knows only monthly expiry (Saturday after the third Friday) and "Weeklys" on some indexes (p. 7).
- Four building blocks: buy call, sell call, buy put, sell put (p. 11). Worked at-expiry examples:
  - Long call (pp. 11-14): INTC 22.25, buy 2-month 22.50 call at 0.85. Break-even = strike + premium = 23.35. Max loss 0.85.
    At 27 the gain is (27 - 23.35) / 0.85 = 429%; below the strike the loss is 100%. Above the strike the call always
    under-performs the stock by the premium. About 26 calls cost the same as 100 shares.
  - Naked short call (pp. 14-15): TGT 58.42, sell 2-month 60 call at 1.45; break-even 61.45; unlimited risk; needs margin and top approval level.
    He calls it "not bullish" rather than bearish. NOT ALLOWED under the no-margin rule.
  - Covered call (pp. 16-17): buy TGT 58.42, sell the 60 call at 1.45; break-even 56.97; max profit 3.03 (1.58 + 1.45). Needs stock.
  - Short put (pp. 17-19): BA 89.77, sell 55-day 85 put at 1.20; break-even 83.80; cash-secured version holds $8,380 + $120 premium.
    "Not bearish" play. Cash-secured version is defined risk but ties up the full strike value - too large for a $5,000 account on SPY.
  - Long put (pp. 19-20): SPY 140.35, buy 84-day 139 put at 2.30; break-even 136.70; max loss 2.30.
  - Protective put (pp. 21-22): same put on 100 SPY shares; max loss 3.65 (1.35 + 2.30), break-even 142.65; cost is 1.6% of the holding.
- General rule stated (p. 21): traders buy options when they expect volatility to rise and sell them when they expect it to fall.
- At-expiry diagrams are not enough: per the Options Industry Council about 55% of options were closed before expiry in 2007 (p. 22). Hence the Greeks.

### Chapter 2 - Greek Philosophy (pp. 23-52)
**Pricing model (pp. 23-25).** Six inputs: stock price, strike, time to expiry, interest rate, dividends, volatility. Only the strike
is fixed. In practice the "theoretical value" is not an output: the trader sets it between the bid and the offer and adjusts the inputs
(mostly volatility) until the model matches the market (p. 24). Price is what trades; value is what the model says.

**Delta (pp. 25-31).** Four definitions (p. 25, box p. 50):
1. Change in option value per $1 change in the underlying. Stated as a percent or decimal (50 or 0.50). Calls positive, puts negative.
   Example (p. 26): stock 60 to 61, 0.50-delta call 3.00 to 3.50; -0.40-delta put 2.25 to 1.85.
2. The slope (first derivative) of the option-value-against-stock-price curve.
3. Share equivalent: 5 calls of 0.43 delta = long 215 shares ("long 215 deltas"); long 10 puts of 0.59 delta = short 590 deltas (p. 27).
4. The "trader's definition": rough chance of finishing in the money (0.75 delta = about 75%). He says twice that this is
   mathematically imprecise (p. 28, note 1 p. 52).
- Call delta + |put delta| at one strike is close to 1.00, but seldom exactly for American equity options (early exercise, dividends).
  Example chain RMBS 21.30, 70 days: 20 strike 0.66 / -0.34; 30 strike 0.14 / -0.89 (sum 1.03) (pp. 28-29).
- Moneyness (p. 29): ITM delta > 0.50, OTM < 0.50, ATM about 0.50. With time left, the ATM call usually has a higher delta than the ATM put (interest).
- Time (pp. 29-30, Fig. 2.3, 50-strike call): more time pulls every delta toward 0.50; less time pushes ITM toward 1.00 and OTM toward 0.
  One month out: stock 48 = 0.32, 50 = 0.53, 52 = 0.73, 54 = 0.87. Seven months out: 48 = 0.50, 50 = 0.59, 52 = 0.66, 54 = 0.73.
  At expiry: 0, 0.50, 1.00, 1.00. "It's either stock or not."
- Volatility (pp. 30-31, Fig. 2.4, 91 days, 50 strike): higher volatility acts like more time. Stock 58: delta 1.00 at 10% vol, 0.79 at 45%.
  Stock 42: 0 at 10%, 0.30 at 45%. ITM deltas shrink and OTM deltas grow as volatility rises.
- Stock price level (p. 31): $5 in the money on a $20 stock is a higher delta than $5 in the money on a $200 stock; compare by percent.

**Gamma (pp. 32-37).** Change in delta per $1 move in the underlying, in deltas per dollar. Second derivative of option value.
- Example (pp. 32-33): 0.50 delta, 0.04 gamma. Stock 60 to 61: delta 0.54, value 3.00 to about 3.52 (average delta 0.52); to 62: delta 0.58, value 4.08.
  Down: 59 gives delta 0.46, value 2.52; 58 gives 0.42, value 2.08. Rule: price change over a move = about the average delta over that move.
- Long options = positive gamma (gains speed up, losses slow down). Short options = negative gamma (the reverse). 10 options of 0.04 gamma = 0.4 gamma (p. 34).
- Gamma matters little for small moves, a lot for 5-, 10-, 20-point moves (p. 34).
- Moneyness (pp. 35-36): ATM gamma is high; far ITM and far OTM gamma is low. QQQQ at 44, 92 days, 19% vol: gamma 0.092-0.093 at the 44-45 strikes,
  0.007 at 36, 0.015 at 54. The peak sits at a strike slightly above the stock price.
- Time (pp. 36-37, Fig. 2.8): as expiry nears, ATM gamma rises and ITM / OTM gamma falls. Same QQQ calls at 7 days: ATM gamma near 0.35
  (about four times the 92-day figure), while strikes below 41 and above 48 show 0 gamma.
- Volatility (p. 37, Fig. 2.9): doubling volatility from 19% to 38% flattens the curve: ATM gamma falls (about 0.093 to about 0.046 by the chart),
  wings rise. Summary: short-dated ATM options with LOW volatility have the highest gamma.

**Theta (pp. 37-42).** Change in option price for one unit of time passing. The book uses a ONE-DAY theta on a SEVEN-day week (p. 38);
other vendors show seven-day thetas or business-day thetas - check which one a platform shows.
- "Taking the day out" (pp. 38-39): market makers roll their models to the next day during the session, usually around midday once the stock
  has settled; on Fridays (sometimes Thursdays) they take all or part of the weekend out, so by Friday afternoon options are often priced on Monday's day count.
  Small intraday cheapening of options is often just this. Anecdote from floor practice, no data.
- Sign (p. 39): long options negative theta, short options positive. Stock 82, 32-day 80 call worth 3.16: theta 0.03; the 80 put: 0.02.
  The call's theta is higher than the put's at the same strike when rates are above zero (the call carries more time value).
- Moneyness (pp. 39-40, Fig. 2.10, ADBE 41.30, 2 months): time value and theta peak at the money (40 strike call: time value 1.60, theta 0.019;
  30 strike: 0.25 and 0.004; 50 strike: 0.09 and 0.005). Only time value decays; intrinsic value does not.
- Volatility (p. 40): higher volatility = more time value = higher theta.
- Time (pp. 41-42): ATM options decay at an accelerating rate; ITM and OTM time value decays more steadily. Stock 70, 70-strike call, last ten days
  (Fig. 2.12), one-day theta by days left: 10 = 0.075, 9 = 0.079, 8 = 0.084, 7 = 0.089, 6 = 0.096, 5 = 0.106, 4 = 0.118, 3 = 0.137, 2 = 0.171, 1 = 0.443.
  With one day left the call is worth about 0.44, and the last day takes all of it.

**Vega (pp. 42-45).** Change in option value for a one percentage point change in implied volatility. Call 1.82, vega 0.06: IV 17% to 18% gives 1.88; to 16% gives 1.76 (p. 43).
- A call and put of the same strike and expiry have the same vega. Long options = long vega; short options = short vega (p. 43).
- Moneyness (pp. 43-44, Fig. 2.13, AA 30.04, 121 days, 25.5% IV): vega peaks at the money (0.068 at the 30 strike; 0.007 at 22.5; 0.029 at 37.5).
  Vega scales with the stock price: the same option on a $300 stock would have vega 0.677.
- IV level (pp. 44-45, Fig. 2.14): ATM vega barely changes with IV (0.067 / 0.068 / 0.068 at 15% / 25.5% / 40%), but OTM and ITM vegas grow a lot
  as IV rises (37.5 strike: 0.005 / 0.029 / 0.051) and shrink as IV falls.
- Time (p. 45, Fig. 2.15, 50-strike ATM call, 25% IV): vega falls as expiry nears: 12 weeks 0.094, 8 weeks 0.077, 4 weeks 0.055, 2 weeks 0.039, 1 week 0.028.

**Rho and put-call parity (pp. 45-50).** Anecdote of the bond-room trader: "A put is a call; a call is a put" (p. 45).
- Basic parity (European, no dividend): c + PV(x) = p + s (p. 45).
- Trader's form (p. 46): Stock = Call + Strike - Put - Interest + Dividend. So Call = Stock + Put + Interest - Dividend - Strike, and
  Put = Call + Strike - Interest + Dividend - Stock. "Interest" is simple interest in dollars on the strike (note 2, p. 52).
- Worked (p. 48): stock 80, 5% rate, $0.25 dividend, 3-month 80 call 3.75, put 3.00. Interest = 80 x 0.05 x 90/360 = 1.00; 80 = 3.75 + 80 - 3.00 - 1 + 0.25.
- Rho = change in option value for a one percentage point change in the interest rate. Rates up: calls up, puts down. Call rho 0.12: a 25 bp rise adds 0.03 (p. 47).
  Intuition: a call is a cheaper stand-in for stock, and the cash saved earns interest (pp. 47-48).
- Time (p. 49, Fig. 2.16, PG 64.34, 65 calls): rho 0.015 at 22 days, 0.106 at 113 days, 0.414 at 386 days, 0.858 at 750 days.
  Rho is "fairly insignificant" for short-dated options; it matters for LEAPS.
- The deeper in the money, the higher the rho. For American puts, rho shrinks as early exercise gets likely (pp. 49-50).
- Arbitrageurs keep synthetic prices in line; retail can sometimes use the synthetic if it is priced better (pp. 46-47).

**Online Greeks (pp. 51-52).** Free Greeks are unreliable. Check that each option's theoretical value lies inside its bid-ask; if several lie outside,
an input (volatility, day count, rate) is stale. Professionals compute their own from their own inputs.

### Chapter 3 - Understanding Volatility (pp. 53-70)
Three meanings: historical, implied, expected (p. 53).
- **Historical volatility (HV)** (pp. 53-56): annualised standard deviation of daily returns, usually close-to-close over the last 20 trading days
  (weekends and holidays left out). About 68% of outcomes fall within 1 standard deviation, 95% within 2, 99.7% within 3. Stock 100, HV 10%: about 68%
  chance of 90-110 in a year. Models assume lognormal prices. For the S&P 500 a 1.5% day "may be considered" big (p. 56).
- **Implied volatility (IV)** (pp. 56-58): the volatility input that makes the model value equal the market price (mid is often used). Stock 44.22,
  60-day 45 call 1.10 at 18% IV, vega about 0.07: 19% gives 1.17, 20% gives 1.24. IV is set by supply and demand: "fear and greed".
  Rises before earnings, Fed meetings, news; falls after ("buy the rumor, sell the news"). Volatility traders quote in IV ("30 bid at 31 offer").
- **HV vs IV** (pp. 58-60): long options gain when either rises; short options gain when either falls. They usually move together but can diverge:
  before earnings HV can fall (stock waits) while IV rises; after the news they converge.
- **Expected stock volatility** (pp. 60-62): de-annualise IV. One-day expected standard deviation = IV / sqrt(256) = IV / 16. For N trading days:
  (IV / 16) x sqrt(N). Example: stock 100, IV 32% gives 2% a day (98-102, 68% chance); 22 trading days gives 9.38% (90.62-109.38).
  Two cautions: the market can be wrong, and IV is an annual figure (note p. 70: "only an estimation").
- **Expected IV** (pp. 62-64): more art than science. Bid-ask noise: IV difference across the spread = spread / vega (0.10 wide / 0.02 vega = 5 IV points),
  so last-trade IV can jump with no real change. Mean reversion: IV tends to return to its own range, which should be measured over 3 to 12 months,
  unless fundamentals changed. Example of a regime shift: SPX mean IV about 10-13% in late 2006 against 20-30% in 1998-2003. A pattern holding
  for the last fifteen earnings reports does not guarantee the next (p. 64).
- **VIX** (p. 65): IV of a hypothetical 30-day SPX option, from a weighted average of the two nearest months.
- **IV and direction** (pp. 65-66, Fig. 3.2 SPX vs VIX 2006): IV usually moves opposite to the underlying - falls as the market rises, jumps on declines.
- **Data quality** (pp. 66-67): compute IV yourself; a vendor's "current IV" may use bid, ask or a stale last trade.
- **Term structure** (pp. 67-69): IV differs by expiry. In quiet / falling-volatility times the front month trades at a lower IV than later months; when
  volatility is rising the front month trades higher. GM 31.96 (VIX 10.11): Feb 32.0%, Mar 32.7%, Jun 34.1%, Sep 34.6%. The front month's IV is the most
  sensitive because it is traded most and its vega is smallest: vegas 0.031 (21 days), 0.046 (51), 0.076 (142), 0.098 (240). A $0.10 price change is 1 IV point
  in the Sep call, 3 points in the Feb call, and about 7 points with seven days left (vega about 0.014).
- **Vertical (strike) skew** (pp. 69-70): downside strikes trade at higher IV than ATM, upside strikes lower. AAPL 86.70, 86 days: 65 strike 38.7%, 85 strike 36.5%,
  105 strike 35.8%; put side slope about 0.6 points per $5 strike, call side 0.1-0.2. Skew comes from demand for downside protection.

### Chapter 4 - Option-Specific Risk and Opportunity (pp. 71-91)
The most useful chapter in this half for a buyer of calls and puts. One stock (DIS 35.10), one forecast (a rise within three weeks),
March options with 44 days left, 19% IV, rate 5.25%, no dividend (p. 75). He compares three calls and one put.

**Greeks at entry (Fig. 4.10 p. 81, Fig. 4.13 p. 84).**

| Option | Price | Delta | Gamma | Theta (per day) | Vega | Rho |
|---|---|---|---|---|---|---|
| 32.50 call (ITM) | 3.00 (0.40 time value) | 0.862 | 0.079 | -0.010 | 0.026 | 0.033 |
| 35 call (ATM) | 1.10 (1.00 time value) | 0.570 | 0.166 | -0.013 | 0.048 | 0.023 |
| 37.50 call (OTM) | 0.20 | 0.185 | 0.119 | -0.007 | 0.032 | 0.007 |
| 35 put (ATM) | 0.80 | -0.444 | 0.174 | -0.009 | 0.048 | -0.015 |

**Long ATM call (pp. 71-77).**
- Order of concern for a short-term directional buyer: delta first, theta second, vega third, gamma only as a guide to what delta will become; rho of no concern (pp. 73-77).
- Value matrix (Fig. 4.3 p. 73) at 44 days: stock 34 = 0.57, 35 = 1.04, 36 = 1.66, 37 = 2.44. So +$1 gains 0.62, the next $1 gains 0.78; -$1 loses 0.47. That asymmetry is gamma.
- Theta (p. 74): if the stock sits at 35 for three weeks (44 to 23 days) the call falls from 1.04 to 0.73 - about 30% of the premium lost to time alone.
  With a big move theta stops mattering: at 39 with 23 days left only 0.12 of time value remains; at 33 only 0.10.
- If the expected move comes sooner than planned, less decay is paid (p. 73).
- Vega (pp. 75-76, Fig. 4.5): vega shrinks as time passes and as the option moves in or out of the money (0.048 at entry; 0.018 at stock 37 with 23 days).
  IV usually falls as the stock rises, so a winning call loses a little on vega; even a 5-point IV fall costs under 0.10 there (under 5% of the option value).
- Rho (pp. 76-77): 0.023 at 44 days, 0.011 at 23 days; ignore.
- "Tweaking greeks" (p. 77): the simplest way to change the Greek mix is to pick a different strike (or expiry).

**Long OTM call (pp. 77-81).**
- 37.50 call at 0.20; expiry break-even 37.70. Theta is half the ATM call's and vega two thirds, but delta is under one third (p. 78).
- Gamma is about 72% of the ATM call's for about half the theta - a better gamma-to-theta ratio on paper, though he says to take the cheap option's theta "with a grain of salt" (p. 78).
  The trade is about gamma, time and the size of the move, not just direction (p. 81).
- Gamma and theta both peak when the option is at the money. The buyer wants the stock to run THROUGH the strike quickly: through the high gamma and out the far side to low theta (pp. 78-79).
  At 23 days with the stock at 37 the gamma is 0.237, almost double the entry gamma (Fig. 4.7).
- Payoff (Fig. 4.9 p. 80), held three weeks to 23 days: stock 37 gives 0.50 (about +150%); stock 38 gives 1.04 (about +420% on an 8% stock move); stock 35 gives 0.05; stock 36 gives 0.19 (a small loss even though the stock rose $0.90).
- Odds (pp. 80-81): a 0.185 delta means roughly an 18.5% chance of expiring in the money, so more than four times in five it finishes below the strike.
  The buyer is "starting in the hole"; winners must be large to pay for the more frequent losers. More speculative than ATM or ITM.

**Long ITM call (pp. 81-83).**
- 32.50 call at 3.00 = 2.60 intrinsic + 0.40 time value. Delta 0.862; lower gamma and vega than the ATM call, theta between the other two (p. 81).
- Stock 35 to 36: call 2.91 to 3.81, +0.90 (about +30%). Stock 35 to 34: -0.80 (about -27%) (p. 82, Fig. 4.12).
- The most that time and volatility can ever take is the 0.40 of time value, about 13% of the premium; the rest is at risk only from direction (p. 82).
- Gamma gives little help on the way up and only starts cushioning after a large loss (p. 82). The deeper in the money, the more the call behaves like stock (p. 83).
- MATCHES OUR TESTS: this is the "stock-replacement call" - steadier, less return per dollar at risk. The book gives the reason (little time value to lose, little gamma).

**Long ATM put (pp. 83-86).** Mirror of the ATM call. Delta gets more negative as the stock falls and less negative as it rises - gamma always moves delta in the holder's favour (p. 85).
- Theta path at a constant stock price of 35.10 (Fig. 4.16 p. 86): days left 44 / 37 / 30 / 23 / 16 / 9 / 2 give theta -0.009 / -0.009 / -0.011 / -0.013 / -0.015 / -0.021 / -0.049 and value 0.80 / 0.73 / 0.66 / 0.57 / 0.48 / 0.35 / 0.15.
- Average daily theta = (premium at start - premium at end) / days passed. From 44 to 9 days: (0.80 - 0.35) / 35 = 0.0129 a day (p. 86).
- Rules for option buyers (pp. 85-86): build the expected time-decay cost into the plan before entry; look at the theta at the planned EXIT date, not only today's;
  leave before decay accelerates near expiry; if the forecast has not come true inside the planned time, or has changed, "act fast".
  "Cut your losses early" applies to theta as well as price. No fixed number of days is given.
- Other ways to cut theta (p. 87): buy more days (lower gamma, higher vega) or move the strike in or out of the money.
- Stock has delta 1.00, zero gamma, no theta, no vega. Even a deep ITM option differs from stock: its Greeks can come back to life if the stock returns to the strike, and it is leveraged (p. 87).

**"It's all about volatility" (pp. 87-89).**
- A long call or put is a bet on realised volatility in one direction; gamma makes a move the right way pay more and a move the wrong way cost less (p. 88).
- His two-column table (p. 88) sorts strategies into volatility-selling (short call, short put, covered call, covered put, short straddle / strangle, ratio call spread, calendar,
  and the butterfly / condor family as usually traded) and volatility-buying (long call, long put, long straddle / strangle, back spread). Vertical spreads, guts, calendars, butterflies, condors,
  diagonals and risk reversals appear in both columns: which side they are on depends on whether they were bought or sold and where the stock is against the strikes.
  Calendars can show both characters at once (p. 89).
- Direction-neutral (most selling strategies: best if the stock stays in a range), direction-biased (long call / put), direction-indifferent (long straddle etc.) (p. 89).
  If a big move is expected, buying strategies fit better.

**Buyer or seller? (pp. 89-91).**
- His answer: personal preference; neither is superior. Floor anecdote: "teenie buyers" (always bought back or bought far OTM options at 1/16) versus "teenie sellers" (pp. 89-90).
- Sellers (even limited-risk ones such as iron condors) win more often than not, but lose more when they lose than they make when they win. Buyers strike out often and need
  one winner to pay for a string of losers ("Babe Ruth-style") (p. 90).
- Fair-game argument (pp. 90-91): stocks have a long-run upward drift, but options are priced on implied volatility; if the market prices volatility efficiently
  there should be NO statistical edge in either buying or selling options as such. Dice example: fair price = probability x payout.
- My view: this is an argument, not evidence. It agrees with our quote tests (0DTE long volatility loses, short iron butterflies do not win after the spread):
  neither side has a free edge and the bid-ask spread decides. The book does not discuss a volatility risk premium in this half.

### Chapter 5 - An Introduction to Volatility-Selling Strategies (pp. 92-109)
All four positions here are naked or stock-backed. None fits a no-margin, no-stock, $5,000 account. Keep the chapter for its Greek reasoning and stop arithmetic.

- Premise (p. 92): the time value of every option goes to zero. To collect it a trader must be short gamma (hurt by movement) and short vega (hurt by rising IV).
  Profit seems to exist only where there is risk of loss.
- **Gamma-theta relationship (p. 93):** long options = positive gamma + negative theta; short options = negative gamma + positive theta. Bigger gamma (either sign) tends to come
  with bigger theta; smaller with smaller. He calls gamma-theta "the most important consideration" for many strategies and the measure with the greatest effect on the bottom line.
- Why sellers still need Greeks (pp. 93-94): held to expiry only the break-even matters, but Greeks let the trader decide what to do when conditions change before expiry.

**Naked call (pp. 94-98).** BAC 54.05 in a 51-55 channel since September; no trend on ADX / DMI; no news; earnings fall after April expiry.
Quotes: March 55 call 0.15-0.20, April 0.50-0.55, May 0.80-0.85. Len sells 10 April 55 calls at 0.50. Max profit $500; break-even 55.50; unlimited risk.
- Greeks per contract (Fig. 5.2): delta -0.341, gamma -0.155, theta +0.010, vega -0.082, rho -0.030.
- Stop: buy back if the calls are offered at 1.00 (he says 1.00 is arbitrary). Converting an option-price stop into a stock price:
  - delta only: change in option price / delta = 0.45 / 0.341 = $1.32 (stock 55.37) (p. 96);
  - with gamma: change in option price / (delta + gamma / 2) = 0.45 / (0.341 + 0.0775) = $1.08 (stock 55.13) (p. 97). The gamma-adjusted figure is the right one.
  - The 0.45 runs from the current OFFER (0.55) to the stop offer (1.00): measure from the side you will have to trade on.
- Slippage (p. 96): with a 0.05-0.10 spread there is room; with a 0.50-wide spread (0.50 bid, 1.00 offer) the stop could not be met after even a few cents of stock move.
- **"Would I Do It Now?" rule (p. 97):** if I did not already hold this position, would I open it now, at today's prices and with today's information? If no, exit.
  Example: a week later BAC 54.50, call 0.70 - would he sell at 0.70 now?
- Theta as the reward to weigh against delta and gamma risk (pp. 97-98, Fig. 5.3): theta per contract rises as the stock nears the strike and time passes
  (54.05 at 60 days +0.011; 55.00 at 11 days +0.022). At 54.50 he collects about $12 a day on ten contracts: is that worth the risk? As theta rises, so do delta and gamma.
- Vega is a smaller risk here; it brings the stop nearer if IV rises (p. 98).

**Naked put (pp. 98-102).** Nell is bullish on BAC through 55. Quotes: March 52.50 put 0.20-0.25, March 55 put 1.50-1.60, April 52.50 put 0.45-0.50, April 55 put 1.65-1.75.
She sells 10 April 55 puts (ITM, 0.70 time value) at 1.65. Break-even 53.35; max profit $1,650.
- Greeks per contract (Fig. 5.5): delta +0.734, gamma -0.187, theta +0.003, vega -0.082. Ten contracts = long 734 deltas.
- Estimating P&L from a move (p. 100): (delta + gamma / 2) x move = (0.734 - 0.0935) x 0.95 = about 0.60 if BAC rises 0.95 to 55. After a 0.10-wide spread she can
  expect to buy back at about 1.15, a 0.50 gain (about 30%) in a week. She applies Would-I-Do-It-Now and likely takes the profit.
- Loss plan (p. 101): exit if BAC bounces off 54 resistance in the next couple of weeks; willing to lose 1.00 a contract, which without theta or vega is a stock price near 52.95.
- **"Double whammy" (pp. 101-102):** a falling stock usually brings rising IV, so a short put loses on delta and vega together. Example: BAC gaps to 52.50, vega 0.037, IV up 5 points
  (11% to 16%): 0.185 a contract, $185 on ten, on top of the delta loss. Rising IV on a decline makes the position behave as if its delta were bigger; falling IV on a rally as if smaller.
  A gap can jump straight over the stop.
- IV as information (p. 102): higher-than-normal IV means the market sees more risk; the question is whether the extra premium pays for it. Higher volatility also means more whipsaws
  (stopped out, then the market reverses).
- Cash-secured put (pp. 102-103): deposit $53,350 for ten puts; effective purchase price 53.35. Still a volatility sale.

**Covered call (pp. 103-107).** Same theta, gamma and vega as the naked call; adding stock changes only delta (stock: delta 1, all other Greeks 0) (p. 103).
- HOG 69 on 23 February. Call quotes (Fig. 5.7 p. 104):

| Call | Bid-ask | Delta | Theta |
|---|---|---|---|
| March 70 (22 days) | 0.85-0.95 | 0.412 | 0.032 |
| March 75 | 0-0.10 | 0.049 | 0.008 |
| April 70 (57 days) | 2.20-2.30 | 0.483 | 0.026 |
| April 75 | 0.60-0.70 | 0.204 | 0.017 |
| May 70 (85 days) | 2.80-2.95 | 0.503 | 0.022 |
| May 75 | 0.95-1.00 | 0.249 | 0.015 |

- Compare expiries by theta and IV, not by premium (p. 105): the nearest ATM option has the highest daily theta (0.032 against 0.026 and 0.022) even though its IV is lowest
  (19.2% against 23.3% and 23%). He would sell March and roll month by month to keep collecting the fastest decay. He says the higher theta "can outweigh" selling the lower IV.
- Static return sum (p. 104): May 70 call 2.80 / 69 = 4% over 85 days, about 17% a year. Simple annualising; assumes the stock does not move.
- Chosen trade: buy 1,000 HOG at 69, sell 10 March 70 calls at 0.85. Greeks per contract (Fig. 5.9): delta 0.591 (the text also says 0.588 = 1 - 0.412), gamma -0.121, theta +0.032, vega -0.066.
  Break-even 68.15, max profit 1.85, "indifference point" 70.85 (strike + premium: above it plain stock would have done better) (pp. 105-106).
- Exit and roll (p. 107): plan the exit price in advance; if legging out, close the call first; a rising IV on a stock decline brings the stop sooner.
  When a short option is near expiry and offered near zero (0.05-0.15), the Greeks and the model stop mattering: decide in plain dollars whether waiting for the last nickel is worth it.
  If much time remains, buy it back and sell the next month (the roll, done as one order, is a calendar spread).

**Covered put (pp. 108-109).** Short stock + short put; synthetically a naked call; unlimited upside risk. Libby sells 10 HOG March 70 puts at 1.85 (0.85 over parity) against 1,000 short shares at 69.
Greeks per contract: delta -0.419, gamma -0.106, theta +0.031, vega -0.066. Plan: close in two weeks with 8 days left. Fig. 5.11: with 8 days left and HOG at 68 the put is 2.12 = 0.12 over parity,
so 0.73 of the 0.85 time value has been earned ($730 on ten). Below the strike only the premium over parity matters, because intrinsic losses are offset by the stock.

### Chapter 6 - Put-Call Parity and Synthetics (pp. 110-131)
**Argument.** A long call and a married put (long stock + long put, same strike and month) have the same shape at expiry. The married put ties up cash below the strike,
so it costs interest the call does not; the call misses dividends the stock receives. Arbitrage forces prices to the point where neither is cheaper (pp. 110-112).

**Formulas (European options; dividend term added for dividend payers).**
- c + PV(x) = p + s (p. 112).
- Call + Strike - Interest + Dividend = Put + Stock (p. 112), with Interest = Strike x rate x days / 365, simple interest (p. 112 and note p. 131; Chapter 2 used days / 360).
- Call = Put + Stock - Strike + Interest - Dividend. Put = Call - Stock + Strike - Interest + Dividend (p. 113). Interest and dividend together are "the basis".
- Stock = Call - Put + Strike - Interest + Dividend (p. 117).

**The four synthetics (p. 115).** Long call = long put + long stock. Short call = short put + short stock. Long put = long call + short stock. Short put = short call + long stock.
Long options have long-option synthetics; short options have short-option synthetics.
- Delta check (pp. 113-114): 50 call 0.55 and 50 put -0.45. Long call + short 100 shares = 0.55 - 1.00 = -0.45, the put's delta. Short call + long stock = +0.45, the short put's delta.
- A call and its same-strike put should trade at about the same IV and have similar gamma and vega; adding stock to make a synthetic changes ONLY delta (pp. 116-117).
- American options bend the rules a little (pp. 116-117, Fig. 6.5): stock 50, 66 days, 50 strike: call delta 0.554, gamma 0.075, theta 0.020, vega 0.084; put delta 0.457 (absolute), gamma 0.078,
  theta 0.013, vega 0.084. Deltas sum to 1.011. Synthetic put delta = 0.554 - 1 = -0.446 against the real put's -0.457. At stock 54: put -0.205 against synthetic -0.201.
  The call's theta is higher because its time value includes the interest. Deep ITM American puts can sit at parity while the call still has time value; the same happens to ITM calls just before an ex-dividend date.

**Synthetic stock ("combo") (pp. 117-121).** Long call + short put at one strike = long stock at an effective price of strike + call - put.
Example: buy the 50 call at 3.50, sell the 50 put at 1.50: stock is owned synthetically at 52, whichever option ends in the money. Stock 51.54, 71 days, 26.35% IV, 5% rate:
interest = 50 x 0.05 x 71 / 365 = 0.486, close to the 0.46 gap (52 - 51.54); the rest is rounding and the American put's early-exercise value. Short stock is the mirror: sell the call, buy the put.

**Conversion (pp. 121-125).** Long stock + short call + long put (same strike and month). Example: sell 71-day 50 call 3.50, buy 50 put 1.50, buy stock 51.54: stock is sold synthetically at 52, 0.46 over.
Greeks (Fig. 6.8): delta -0.008, gamma +0.002, theta +0.007, vega 0, rho -0.090. The only real exposure is the interest rate: a 25 bp move is $2.25 a spread ($11,250 on 5,000 spreads).
The slight negative delta exists because a falling stock lets the American put be exercised early, saving interest. Market makers leg in for about 0.05 of edge;
he says they are "among the only traders" who can trade these profitably, because they buy the bid and sell the offer (pp. 124-125).

**Reversal (p. 125).** The opposite: short stock + long call + short put. Rho +0.090. Risk: early assignment of the short put ends the interest income.

**Pin risk (pp. 125-127).** If the stock closes exactly on the strike at expiry, the holder of a conversion or reversal cannot know whether the short option will be assigned,
so cannot know whether to exercise the long one; he may wake up long or short stock. Market makers close such positions before expiry.
My view: the same applies to any spread with a short American leg near the money at expiry (SPY); cash-settled SPX has no pin risk of this kind, only settlement-price risk.

**Box (pp. 127-129).** Synthetic long stock at one strike + synthetic short stock at another, same month. 60-70 box Greeks (Fig. 6.9): delta -0.022, gamma +0.002, theta +0.001, vega 0, rho +0.006: flat.
Value = strike difference minus interest on it: a $10 box with 90 days at 6% is worth 10 - 10 x 0.06 x 90 / 360 = 9.85. Buying a box lends money; selling one borrows.
(The book's heading says "October 50-60 box" but lists 60 and 70 strikes: a misprint.)
My view, not in this half of the book: a box is a call vertical plus a put vertical on the same strikes, so a call debit spread and the put credit spread at the same two strikes are the same position
apart from the box's interest. On European SPX options that identity is exact, which makes it a clean check on quotes and a way to pick the cheaper side.

**Jelly roll (pp. 129-130).** Synthetic long stock in one month + synthetic short in another at the same strike. Used to move a conversion or reversal out a month (and dodge pin risk), or to take a view on rates between two dates.

**Which interest rate? (pp. 130-131).** Personal: price with your borrowing rate if the position makes you buy stock, with your short-stock rebate rate if it makes you short stock.

### Chapter 7 - Rho (pp. 132-140)
- Calls have positive rho, puts negative; unit = price change per one percentage point of rate (p. 133). The interest term depends on strike, rate and days: Interest = Strike x rate x days / 365.
- For exactly at-the-money options the call's time value minus the put's time value equals the interest on the strike (p. 134). Example: stock 50, 43 days, 5%: call 1.92, put 1.63, difference 0.29.
  At 6%: call about 1.95, put 1.60, so rho is +0.03 for the call and -0.03 for the put.
- Rho grows with time (pp. 134-135): $120 stock, 5.5% rate, ATM calls: 38 days 0.068, 130 days 0.226, 221 days 0.385. A 25 bp change moves them 0.017, 0.057, 0.096.
- Short-dated call against a LEAPS call (pp. 135-136, Fig. 7.1): stock 59.95, 60 strike.

| | 44-day call (1.60) | 639-day call (7.60) |
|---|---|---|
| Delta | 0.55 | 0.71 |
| Gamma | 0.11 | 0.03 |
| Theta | 0.02 | 0.01 |
| Vega | 0.08 | 0.27 |
| Rho | 0.039 | 0.638 |

  The long-dated call has half the daily theta, more than three times the vega, about a quarter of the gamma. After a $2 rise the short call's delta (about 0.78) has caught up with the LEAPS (about 0.77).
  LEAPS rho 0.638 is about 8.5% of its value per rate point. Rho itself decays: 0.638 at 639 days, 0.46 six months later, 0.26 six months after that (p. 137).
- Rate expectations get priced in (pp. 137-138): if later expiries only line up at mid-market with a higher rate input (8%, 8.25%, 8.5%, 8.75% in his example), the market is pricing rate rises. Back the rate out by trial and error.
- Trading rho outright is not practical (pp. 139-140). Two-year 70-strike call on a $70 stock at 8% and 20% IV: value 13.60, delta 0.760, gamma 0.016, theta -0.013, vega 0.308, rho 0.793 (5.8% of value; 5-8% is typical for long-dated options).
  A 25 bp rise earns 0.20 (1.5% of the price). A $0.60 fall in the stock costs 0.46; six weeks of theta costs 0.55; a 1.5-point IV fall wipes it out; and the bid-ask on LEAPS is often wider than 0.40.
  Conclusion: rho is "important to understand but not practical to trade".

### Chapter 8 - Dividends and Option Pricing (pp. 141-154)
- No Greek measures dividend sensitivity, but dividends move option prices (p. 141). Four dates: declaration, ex-dividend, record, payable. The ex-date is what matters; the stock opens lower by the dividend that morning (pp. 142-143).
  DATED: the book puts the ex-date two days before the record date (three-day settlement). US settlement is now one day and the ex-date is normally the record date.
- A conversion held across the ex-date neither gains nor loses (pp. 143-144): before, synthetic minus stock = interest - dividend (0.14 in his example); after, = interest alone (0.39).
- Early exercise of calls (pp. 144-147). Before an ex-date, ITM American calls often trade at parity whatever the time left. Worked case: stock 70, dividend 0.40, 24 days, 5%, 60 strike (interest about 0.20), call 10.00, put 0.05.
  After the ex-date the call would be worth 0.05 + 69.60 - 60 + 0.20 = 9.85, i.e. 0.25 over parity, but the unexercised holder (short stock in a reversal) owes the 0.40 dividend: net -0.15. So exercise the day before.
  **Rule (p. 146): exercise if Dividend - Interest > the put's bid price; do not if it is less; indifferent if about equal.** Exercising is like selling the same-strike put at (Dividend - Interest). Exercise rather than leg out (slippage).
  The other side: holders of short ITM calls gain when the longs forget to exercise.
- Dividend plays (pp. 147-148): the heavy option volume on the day before an ex-date is professionals trading ITM call spreads hoping some short calls are not assigned. Needs very low costs. Not for a small account.
- Strange deltas (p. 148): just before an ex-date, call and put deltas can sum to 1.07-1.08 in absolute value; treat model output with care.
- Getting the inputs right (pp. 148-152): enter the expected dividend stream with dates (GE history used as the example). A wrong ex-date gives wrong values: 30-day 75 call, stock 76, 20% vol, 5.25%: 2.30 the day before;
  2.43 on the ex-date with the dividend correctly removed; 2.27 if the model still holds the 0.25 dividend. With vega 0.08 that 0.16 gap looks like two IV points that are not there.
- Dividend size (pp. 152-153): Microsoft's $3 special dividend (2004) hurt long calls and short puts. Hypothetical: stock 61, 528-day 60 strike, 25.5% vol, 5%: raising the quarterly dividend from 0.10 to 0.50 (six payments)
  cuts the call from 9.65 to 8.13 (-1.52) and lifts the put from 5.42 to 6.08 (+0.66). Long-dated options are the most exposed.
- My view for this trader: SPX options are European and cash settled - no early exercise, and dividends enter only through the forward price. SPY options are American and SPY pays a quarterly dividend,
  so a spread with a short in-the-money SPY call can be assigned the day before the ex-date; apply the rule above to any short ITM call leg.

### Part II opener and Chapter 9, first page only (p. 157)
Risk is the centre of trading. The basic positions of Chapters 4 and 5 each carry risks that serve no purpose for the forecast (he singles out the covered call: owning stock on a merely neutral-to-mildly-bullish view is "often unwise").
A vertical spread is often the better tool because it limits directional risk. The rest of Chapter 9 is in the other reader's file.

## Formulas and rules of thumb

| Item | Formula / number | Page | Note |
|---|---|---|---|
| Time value | premium - intrinsic value | 8 | "parity" = no time value |
| Break-even at expiry | long call: strike + premium; long put: strike - premium; short call / put the same points | 12, 15, 18, 20 | ignores costs |
| Position delta | contracts x delta x 100 shares | 27 | 5 calls x 0.43 = long 215 deltas |
| Delta as probability | delta about = chance of expiring in the money | 28, 52 | author: imprecise shortcut |
| Put-call delta pair | call delta + abs(put delta) about 1.00 | 28, 113 | 1.01-1.08 for American options, near dividends |
| Option price after a move | old price + average delta x move; average delta about delta + gamma / 2 per $1 | 32, 100 | My note: exact second-order form is delta x m + 0.5 x gamma x m^2; the book's shortcut is for moves near $1 |
| Stock move that hits an option-price stop | option price change / (delta + gamma / 2) | 96-97 | 0.45 / (0.341 + 0.0775) = 1.08; same caveat |
| Theta unit | one day, seven-day week | 38 | check what the platform shows |
| ATM theta, last 10 days ($70 stock) | 0.075, 0.079, 0.084, 0.089, 0.096, 0.106, 0.118, 0.137, 0.171, 0.443 (10 days to 1 day) | 42 | last day = all remaining value (0.44) |
| Average daily theta | (premium now - premium at later date, stock unchanged) / days | 86 | (0.80 - 0.35) / 35 = 0.0129 |
| Vega unit | price change per 1 percentage point of IV; call and put equal | 43 | |
| ATM vega by time ($50 stock, 25% IV) | 12 wk 0.094; 8 wk 0.077; 4 wk 0.055; 2 wk 0.039; 1 wk 0.028 | 45 | my note: roughly proportional to sqrt(time) |
| Vega and stock price | ten times the stock price = ten times the vega (0.068 to 0.677) | 44 | |
| ATM gamma by time (QQQQ 44, 19% vol) | 92 days about 0.093; 7 days about 0.35 | 35-37 | strikes below 41 / above 48 had zero at 7 days |
| Gamma and volatility | doubling vol roughly halves ATM gamma and raises wing gamma | 37 | read from a chart |
| One-day expected move (1 sd) | IV / sqrt(256) = IV / 16 | 61 | IV 32% = 2% |
| N-day expected move | (IV / 16) x sqrt(N trading days) | 61-62 | 22 days at 32% = 9.38% |
| Standard deviation coverage | 68% / 95% / 99.7% within 1 / 2 / 3 sd | 56 | normal assumption |
| IV noise from the spread | bid-ask width / vega = IV points | 63 | 0.10 / 0.02 = 5 points |
| IV range for mean reversion | measure over 3 to 12 months | 64 | |
| Put-call parity | Call + Strike - Interest + Dividend = Put + Stock | 112 | European; approximate for American |
| Interest | Strike x rate x days / 365 (simple) | 112, 120 | p. 48 uses 90/360 |
| Synthetic stock price | Strike + call price - put price | 119 | buy call 3.50, sell put 1.50, strike 50 = 52 |
| ATM call minus ATM put | = interest on the strike (no dividend) | 134 | |
| Box value | strike difference - interest on it | 129 | 10 - 0.15 = 9.85 |
| Rho unit | price change per 1 percentage point of rate | 47, 133 | 25 bp = rho x 0.25 |
| Rho by time (ATM call) | 22 days 0.015; 113 days 0.106; 386 days 0.414; 750 days 0.858 | 49 | long-dated: 5-8% of option value (p. 139) |
| Early exercise before ex-date | exercise ITM call if Dividend - Interest > same-strike put bid | 146 | American options only |
| Covered-call static return | premium / stock price x 365 / days | 104 | 2.80 / 69 over 85 days = about 17% a year |
| Covered-call indifference point | strike + premium | 105 | above it plain stock wins |
| Fair price of a bet | sum of probability x payout | 91 | his case for "no edge to buyers or sellers" |
| Share of options closed before expiry | about 55% (2007, OIC) | 22 | dated |

## Strategy cards

| Name | Structure | When the author uses it | Risk (defined? margin?) | Adjustments / exit | Page |
|---|---|---|---|---|---|
| Long ATM call | Buy 1 call near the money (delta about 0.55), 44 days in his example | Bullish, short horizon (about 3 weeks), wants limited risk | Defined (premium). No margin | Greeks: +delta, +gamma, -theta, +vega. Exit at the planned time; decay costs about 30% in 3 weeks if flat; leave early if the forecast fails | 71-77 |
| Long OTM call | Buy 1 call above the market (delta about 0.19) | Expects a large, fast rise; wants small outlay | Defined. No margin. Loses most of the time | Small delta, good gamma for the theta. Needs the stock to run through the strike soon; +150% to +420% on 5-8% moves, near zero otherwise | 77-81 |
| Long ITM call | Buy 1 call below the market (delta about 0.86, little time value) | Wants the most direction and the least time / IV risk | Defined, but the premium is large; no margin | Low gamma, vega; only the time value (13%) can decay. Acts like stock; gamma cushions only after a big loss | 81-83 |
| Long ATM put | Buy 1 put near the money | Bearish over a few weeks | Defined. No margin | Mirror of the ATM call. Track theta at the exit date and average daily theta; act fast if late | 83-87 |
| Long call / long put at expiry (basic) | INTC 22.50 call at 0.85; SPY 139 put at 2.30 | Leverage with limited loss | Defined | Break-even strike +/- premium | 11-14, 19-20 |
| Protective / married put | Long stock + long put | Bullish holder worried about volatility for a period | Defined below the strike; needs a stock position: outside the owner's rule (the long call is the same shape) | Sell the put when the risk has passed, or hold to expiry. Same as a long call (synthetic) | 21-22, 110-112 |
| Naked call | Sell call, no stock | Range-bound stock near resistance, no trend, no event before expiry | UNLIMITED; margin; highest approval. Not allowed here. Nearest defined-risk form: bear call spread (Ch. 9) | -delta, -gamma, +theta, -vega. Pre-set buy-back price (he uses double the premium as an example only); convert to a stock price with delta + gamma / 2; Would-I-Do-It-Now | 14-15, 94-98 |
| Naked put | Sell put, no hedge | Neutral-to-bullish; sold ITM to get delta and more time value | Large (to zero); margin. Not allowed here. Nearest: bull put spread (Ch. 9) | +delta, -gamma, +theta, -vega. Take the bulk of the profit early; exit if resistance holds; beware delta + vega together on a fall and gaps | 17-19, 98-102 |
| Cash-secured put | Sell put, hold strike value in cash | Wants to buy the stock lower; higher IV = bigger discount | Defined but needs the full strike value in cash - far beyond a $5,000 account on SPY | Assigned = buy at strike - premium | 19, 102-103 |
| Covered call | Long stock + short call | Neutral to slightly bullish stock holder; income | Stock risk to zero; needs stock. Not for this account | Sell the nearest ATM month for the highest theta, roll monthly; plan the exit price; if legging out close the call first; buy back near-worthless calls to roll | 16-17, 103-107 |
| Covered put | Short stock + short put | Holder of short stock turning neutral | UNLIMITED upside; margin. Not allowed | Same as a naked call synthetically; watch premium over parity; mental stop above the strike | 108-109 |
| Synthetic long / short stock (combo) | Long call + short put, same strike (short: reverse) | To hold stock exposure with less cash | Contains a naked short option: margin. Not allowed | Effective price = strike + call - put | 117-121 |
| Conversion | Long stock + short call + long put | Market-maker arbitrage; isolates the rate | Flat Greeks, rho negative; capital heavy; pin risk. Needs a stock position: outside the owner's rule | Close before expiry | 121-125 |
| Reversal | Short stock + long call + short put | Market-maker arbitrage | Flat Greeks, rho positive; early-assignment and pin risk. Needs short stock and margin: outside the owner's rule | Close before expiry | 125-127 |
| Box | Long call + short put at one strike, short call + long put at another | To flatten strikes, remove pin risk, borrow or lend | Defined (it is two vertical spreads); worth strike difference - interest | None; a financing trade. Four spreads to cross | 127-129 |
| Jelly roll | Synthetic long in one month + synthetic short in another, same strike | Roll a conversion / reversal; rate view between dates | Flat Greeks. My note: the short option in the later month is not covered by the nearer-month long, so it needs margin: outside the owner's rule | - | 129-130 |
| LEAPS call | Buy a call 1-2+ years out | Long-horizon bullish view; expects IV to rise from a yearly low; wants low theta | Defined; wide bid-ask (often over 0.40) | Low theta and gamma, high vega and rho; rate cuts hurt | 135-140 |
| Dividend play | ITM call spread the afternoon before ex-date | Professionals hoping short calls are not exercised | Needs near-zero costs; not for retail | Exercise own long calls when Dividend - Interest > put bid | 147-148 |

## Testable rules for SPY / SPX

| Rule precise enough to code | Fits the no-margin rule? | Matches something already tested? | Data needed |
|---|---|---|---|
| Strike choice on the dip-buy signal: on each signal day buy (a) the 0.85-delta call, (b) the 0.55-delta call, (c) the 0.20-delta call, same expiry, hold 1-5 days. Compare return per dollar at risk, win rate, and the share of the gross gain lost to time (pp. 71-83) | Yes (long calls) | Partly: stock-replacement calls were steadier with lower return per dollar. OTM leg not yet reported | SPY daily option chains with bid / ask and deltas |
| Decay budget: before entry compute value(planned exit day, price unchanged, IV unchanged) - value(today). Skip or pick a later expiry if that is more than X% of the premium (book example: 30% over 3 weeks flat) (pp. 74, 86) | Yes | Yes: time decay took about half of the dip-buy calls' directional gain | Chain quotes + a pricing model |
| Expiry choice: require at least N days left on the planned EXIT day; scan N = 2, 5, 10, 20, 40. Book's numbers: ATM theta is 0.075 at 10 days, 0.137 at 3, 0.443 at 1 (p. 42) | Yes | Related: buying 0DTE volatility (straddles, long butterflies) loses at every hour | Chains across expiries |
| Expected-move filter: one-day sd = IV / 16, N-day = x sqrt(N). Enter a long option only if the signal's historical average move over the hold exceeds the break-even distance, or exceeds k x the expected move (pp. 61-62) | Yes | Related to the dip-buy result being best at VIX >= 30 (bigger realised rebounds) | SPY prices, option IV or VIX / VIX9D |
| Time stop: if the option has not reached +X% within the planned hold (1-5 days), close it at the next open ("act fast", p. 86) | Yes | Part of the existing dip-buy rule (1-5 day hold) | Same as dip-buy test |
| Would-I-Do-It-Now: each day re-evaluate the entry signal on current prices; exit when the entry condition is no longer true (p. 97) | Yes | Not tested as such | Signal series |
| Stop on the underlying, not the option quote: set the option loss limit L, convert to an underlying level with L / (delta + gamma / 2), exit when the underlying trades there (pp. 96-97). Compare with stops triggered on option bid | Yes | Not tested | Minute data for SPY + option quotes |
| P&L split: for every tested long-call trade, split P&L into delta-gamma, theta and vega parts. Check that vega is negative on winning rebounds (IV falls as price rises, pp. 65-66, 75) and larger at high VIX | Yes | Explains two results: decay cost, and spreads earning less (they cut vega and theta but also gamma) | Daily IV per option |
| Friday decay: measure the change in ATM straddle price (or IV with a fixed calendar-day count) from 12:00 to 16:00 on Fridays against Monday-Thursday; and Friday close to Monday open against three days of model decay (pp. 38-39) | Research only; any trade from it must be a defined-risk spread | Related: selling a next-day iron butterfly at the close was flat at mid, negative after costs - my reading: overnight decay is already priced (that test was not split by weekday, so it says nothing direct about weekends) | 1-minute SPY / SPX option quotes |
| Spread-noise filter: skip an option when (ask - bid) / vega exceeds X IV points, or when (ask - bid) / premium exceeds Y% (p. 63) | Yes | Yes: narrow debit spreads and 0DTE structures lost to extra crossings | Quotes + vega |
| Parity check on SPX (European): for each strike pair, call debit spread price + put debit spread price (the box) should equal width - interest (p. 129). Flag deviations beyond the spread; when taking a vertical, price both the call-debit and the put-credit form and take the better net | Yes (verticals are defined risk) | Not tested | SPX chain quotes, rate |
| IV level against its own range: rank today's ATM IV (or VIX) in its trailing 3-12 month range; test long-option trades by rank bucket (p. 64) | Yes | The dip-buy test found HIGH VIX (>= 30) best, which is the opposite of "buy options when IV is low"; direction mattered more than vega there | VIX history |
| Term-structure regime: front IV above back IV = rising-volatility regime (p. 68). Use VIX9D / VIX (or front / second expiry ATM IV) as a filter on any signal | Yes | Not tested here as far as this brief says | VIX9D, VIX or chain IVs |
| Delta calibration: bucket SPX options by delta at entry and compare with the realised share finishing in the money (p. 28) | Research only | Not tested | Chains + settlement prices |
| Volatility selling (naked call / put, pp. 94-102): defined-risk versions are the bear call spread, bull put spread, iron condor, iron butterfly | Only the spread versions | Yes: same-day and next-day iron butterflies were negative to flat after the spread; credit spreads on dip days earned less than calls | Chain quotes |
| Ex-dividend guard for SPY: on the day before a SPY ex-date, for every short ITM call leg check Dividend - Interest > put bid at that strike; if true, close or roll the leg (p. 146) | Yes (risk rule) | Not tested; a rule, not an edge | SPY dividend dates and amounts, quotes |
| Fair-game check (pp. 90-91): for any option structure, the mid-price P&L should average about zero and the result after the spread should be negative unless a real signal is present | - | Yes: this is what the 0DTE and next-day tests showed | - |

## Cautions

- **Evidence is thin by design.** Every example is a single hand-built case on one stock (DIS, BAC, HOG, GM, AAPL, PG, hypothetical XYZ / ABC). There are no backtests, sample sizes or win rates in Chapters 1-8.
  The floor stories (teenie buyers and sellers, "a put is a call", taking the day out) are anecdotes. The "fair game" claim that neither buying nor selling has an edge is an argument from efficiency, not a measurement.
- **Costs are left out** of nearly every sum (p. viii). Only pp. 96, 100 and 140 allow for the bid-ask spread, and no example includes commissions. Our own tests show the spread decides most short-dated results.
- **Dated market structure (2008):** monthly expiry on the Saturday after the third Friday; a.m.-settled SPX with Thursday last trade; "Weeklys" only on some indexes (pp. 7, 9-10); QQQQ ticker; HOLDRs (gone); two-letter option symbol codes (p. 10);
  strike spacing rules (p. 7); Penny Pilot as news; 50% stock margin (p. xvii); ex-date two days before record date (p. 142); 2007 volume figures; websites listed on pp. x, 51. Interest rates of 5-8% in the examples make rho and call-over-put differences look bigger than at low rates.
  VIX 10-13 as "normal" is one period only (p. 64).
- **Nothing here is about same-day or next-day expiries.** The shortest cases are 7 days (gamma, p. 36), the last ten days (theta, p. 42) and 8 days (covered put, p. 109). The direction of each effect carries over
  (ATM gamma and theta explode, vega vanishes, deltas snap to 0 or 1), but the numbers do not. A one-day theta on a seven-day week says nothing about decay inside the last session.
- **"Delta = probability"** is flagged by the author himself as inexact (p. 52); do not use it for pricing spreads without checking it on SPX data.
- **The delta + gamma / 2 shortcut** (pp. 97, 100) treats the move as $1. For other move sizes use delta x move + 0.5 x gamma x move^2. With SPY near expiry gamma is large and changes fast, so even that is rough.
- **Half of this half is about positions the trader cannot hold:** naked calls and puts, covered calls and puts, cash-secured puts at SPY size, synthetic stock, conversions and reversals all need margin, stock, or far more cash than US$5,000.
  They are kept for the Greek reasoning. The defined-risk versions are in Chapters 9-11 (other file).
- **American-exercise material** (early exercise, dividend plays, strange deltas, pin risk, deltas not summing to 1) applies to SPY options, not to SPX, which is European and cash settled.
- **Rho and dividend chapters** matter for LEAPS and stock options; for options of a few days on an index they are close to irrelevant, apart from the SPY ex-dividend guard above.
- **Scan quality:** the page images were clear and all tables were readable. Two values were read off charts rather than tables (7-day ATM gamma "approaching 0.35"; ATM gamma at 38% volatility about 0.046).
  Misprints in the book noted: p. 116 gives the call delta with a minus sign; p. 128 heads a 60-70 box as "50-60"; p. 105 says 0.588 where Fig. 5.9 shows 0.591.
- **My view on what to take from this half:** the DIS strike comparison (pp. 71-83), the theta and vega tables by time (pp. 42, 45, 86), the IV / 16 rule (p. 61), the spread / vega noise rule (p. 63), the gamma-theta trade-off (p. 93),
  the stop conversion (p. 97) and the "Would I Do It Now?" rule (p. 97) are the parts a small long-option and spread trader can use directly.

