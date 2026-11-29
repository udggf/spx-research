# McMillan, "Options as a Strategic Investment" - reference notes, part 3

**Covers:** Chapter 28 (Mathematical Applications, printed pp. 447-481), Chapter 29 (Introduction to Index Option
Products and Futures, pp. 485-512), Chapter 30 (Stock Index Hedging Strategies, pp. 513-558), Chapter 31 (Index
Spreading, pp. 559-566), Chapter 32 (Structured Products, pp. 567-599), Chapter 33 (Mathematical Considerations for
Index Products, pp. 600-610) and Chapter 34 (Futures and Futures Options, pp. 611-653).
Source: machine-read scan, text lines 23,037 to about 33,460 of `mcmillan_oasi.txt`. Chapter 27 (ends p. 446) is in part 2;
Chapter 35 onward is in part 4.

Reader's note: page numbers are the printed pages shown in the scan's running heads. Where a table or formula was
garbled by the scan this is said in place; numbers were not guessed. "My judgment" marks the note-taker's view, not McMillan's.
"Owner" = the trader these notes serve: SPY / SPX options, about US$5,000, long options and defined-risk spreads only,
no margin, no stock position.

Coverage note: the assigned text range ended at line 32,400 (p. 632, inside Chapter 34). Chapter 34 was read to its end
(p. 653) so that no pages fall between this file and part 4.

## Key rules and facts

1. Index options settle in cash: (settlement value - strike) x $100 for a call, the reverse for a put; nothing is
   delivered and no position remains (p. 493).
2. SPX (and DJX) options are European - exercisable only at expiration; OEX and all stock options are American (p. 494).
   A short European option cannot be assigned early, so an SPX vertical keeps its defined risk until expiry.
3. In American cash-settled index options a "limited-risk" spread can lose more than the strike difference: the
   short leg is assigned at tonight's close and the long leg rides unhedged to tomorrow (his example: $624 lost on a
   spread with a $300 "maximum") (p. 496).
4. Assignment warnings on American options: the short option bid below parity near the close (pp. 495, 508), or
   0.10 or less of time value left (p. 477). If assigned, hedge immediately; never sit unhedged (p. 509).
5. A.M. settlement: quarterly S&P futures, their options and the standard index options stop trading Thursday; the
   settlement value comes from each stock's Friday opening trade and is unknown until all have opened (pp. 501, 539, 620).
   Some index products instead settle on the closing prices (p. 539).
6. Deep in-the-money European puts trade below intrinsic value, by about the cost of carrying the strike to expiry
   (for a less deep put, that cost times the absolute delta); the gap widens as rates rise (pp. 494, 606). After a crash, long-dated European puts
   under-deliver until expiry (p. 494).
7. Price index options with Black-Scholes on the index minus the present worth of its dividends (p. 604); if you lack
   dividend data, back the dividend out of a call / put pair at one strike (pp. 605-606).
8. The market's own forward: synthetic index = strike + call - put (pp. 518, 639). Futures fair value = index x
   (1 + rate x time) - present worth of dividends (p. 516). Use the forward, not the last index print, when a
   component is halted or the index is stale (pp. 489, 639).
9. Call change minus put change at one strike must equal the underlying's change; if not, a last sale is stale (p. 634).
10. Probability that the underlying ends below q: N( ln(q/p) / (v sqrt(t)) ). It is an end-of-period figure; it says
    nothing about touching q on the way (pp. 461-462).
11. A one-standard-deviation move in one direction has about a 16% chance; 0.7 SD about 25%. Rank option purchases
    on a 0.7 SD move, not 1 SD (pp. 467, 469).
12. Ranking long options by percent profit favours at- or slightly out-of-the-money strikes; ranking by reward / risk
    favours in-the-money strikes (p. 467).
13. Expected return = sum(probability x result) / investment; it swings widely with the assumed probabilities (50% to
    25% in his example) and assumes volatility stays put (pp. 460, 473).
14. Historical volatility: standard deviation of daily log changes x sqrt(260); a 10-day figure needs 11 closes (p. 453).
    Keep 10-, 20-, 50-day figures and compare them.
15. Composite implied volatility weights each option by volume and nearness to the money; smooth it (20-30 day
    average, or 5% today + 95% yesterday); keep daily history to read percentiles (pp. 454-458).
16. Skew factor = standard deviation of the individual implied volatilities / composite implied volatility (pp. 457-458).
17. Do not re-hedge a ratio or neutral position continuously; pick review prices in advance, and when adjusting sell
    time premium (out-of-the-money) or buy intrinsic value (in-the-money) (pp. 476-477).
18. If a position's open profit already exceeds its expected profit over the next 30 days, consider closing it (p. 480).
19. Index options can be overpriced by skew - index puts especially since 1987; a package of stock puts may be the
    better bearish buy (p. 507).
20. Selling index options: gaps are rarer than in stocks (no takeovers, no single earnings shock), but 1987 and 2008
    happened and every severe gap he had seen was down; he says it cannot be assumed to be low-risk, only less
    risky than naked writing on stocks (pp. 507-509). Needs margin.
21. The morning after a large down day, puts are "notoriously overpriced"; do not buy puts in the opening rotation
    then, and be very careful with any market order in an opening rotation (p. 509).
22. Put-call ratio is a contrary indicator; act on turns of its moving average (10-, 20-, 50-day), not on fixed
    levels, and ignore it when the ratio and the market rise together (pp. 510-512). Typical levels: equity-only
    about 0.50, index about 2.00 (p. 511).
23. Expiration and arbitrage move the market for minutes at a time: rich futures pull stocks up, cheap futures (while
    long-stock hedges exist) push them down; a large surplus of expiring in-the-money index calls over puts points to
    buying at the settlement, the reverse to selling (pp. 541-542, 545-546). Anecdotal.
24. A bull (debit) spread does not reach its maximum value while much time remains unless the underlying is far
    beyond the upper strike (p. 587).
25. When options at different strikes carry different implied volatilities, buy the cheap ones and sell the dear
    ones; the put backspread version has limited risk, the call ratio version has naked calls; avoid big ratios and
    far-out strikes; the skew moves with the price (pp. 644-652).

## Chapter notes

### Chapter 28 - Mathematical Applications (pp. 447-481)

**Argument.** Two tools do nearly all the work: a pricing model (Black-Scholes) and the probability that the
underlying ends above or below a price. Delta ("hedge ratio") and expected return are built from those two. Every
result depends on the volatility estimate, and implied volatility is his preferred estimate (p. 481).

**Black-Scholes (pp. 447-450).**
- Call value = p N(d1) - s e^(-rt) N(d2); d1 = [ln(p/s) + (r + v^2/2) t] / (v sqrt(t)); d2 = d1 - v sqrt(t).
  p = stock price, s = strike, t = time in years, r = risk-free rate, v = annual standard deviation (p. 448).
- Delta = N(d1) (p. 448).
- Normal-curve approximation he gives for programmers (p. 448): y = 1 / (1 + 0.2316419 |x|);
  z = 0.3989423 e^(-x^2/2); N = 1 - z (1.330274 y^5 - 1.821256 y^4 + 1.781478 y^3 - 0.356538 y^2 + 0.3193815 y) for
  x > 0, and 1 minus that for x < 0. (The scan garbles the exponents; these are the standard coefficients and they
  reproduce his example.)
- Check example (pp. 449-450): stock 45, July 50 call, 60 days (t = 0.16438), volatility 30%, rate 10%:
  d1 = -0.67025, d2 = -0.79189, N(d1) = 0.25134, N(d2) = 0.21421, value about 0.77 ("slightly over 3/4"), delta about 0.25.
- Higher rates raise call values and lower put values (p. 450).
- Dividends are not in the model. Fisher Black's fix (p. 450): (1) subtract the present worth of dividends due before
  expiry from the stock price and price the call; (2) price it again as if it expired just before the last ex-dividend
  date; use the higher of the two.
- The model assumes lognormal prices. Critics say it overprices in-the-money calls and underprices out-of-the-money
  calls; he says that matters little when the decision rests on other factors (p. 451).

**Historical volatility (pp. 451-453).**
- Use log changes: X_i = ln(P_i / P_(i-1)); v = sqrt( sum (X_i - mean)^2 / (n - 1) ); annualise by multiplying by
  sqrt(260) (he uses 260 trading days). A 10-day volatility needs 11 closes. Worked example: daily 0.022249 -> 35.87% a year (p. 453).
- He suggests keeping 10-, 20-, 50-day and annual figures and comparing them (p. 453).
- Volatility changes over time; a one-year figure is too long a window, and weighting recent days more is possible but
  adds its own error (p. 452).

**Composite implied volatility (pp. 454-457).**
- Solve each option's implied volatility by iteration, then average them weighted by (a) that option's share of the
  day's volume and (b) a distance factor that falls off (parabolically) with the percent distance between stock and
  strike and is zero beyond a chosen limit a (his example a = 25%). The exact distance formula is garbled in the scan;
  the form that fits his table is (a - x)^2 / a^2 for x < a, else 0 - treat as my reconstruction.
- Composite IV = sum(volume factor x distance factor x IV) / sum(volume factor x distance factor). Example result 29.8% (pp. 455-456).
- Smoothing: a 20- or 30-day moving average, or "5% of today's + 95% of yesterday's" (p. 457).
- Option's theoretical value at the composite IV minus its market price = how over- or under-priced it is relative
  to the other options on the same underlying (p. 457).

**Skew factor (pp. 457-458).** Standard deviation of the individual implied volatilities (unweighted, leaving out
options with almost no time value) divided by the composite IV. Example: 6.25 / 75.0 = 8.3%. Rank underlyings by it.
An upcoming event gives a "horizontal" skew (the expiry just after the event is dearest); a bearish market gives a
"vertical" skew (lower strikes dearer). Keep a daily database so percentiles of IV and skew can be read (p. 458).

**Expected return (pp. 458-464).**
- Expected profit = sum over prices of (probability of that price x result at that price); expected return = that / investment.
- Example (pp. 459-460): 30/35 call bull spread for a 2 debit, stock 33; with his assumed probabilities (20% below 30,
  10% each at 31-34, 40% above 35) expected profit is $100 = 50%. Moving the tails to 30% / 30% cuts it to 25%: the
  answer is very sensitive to the assumed probabilities (p. 460).
- Probability formula (p. 462): volatility for the period v_t = v sqrt(t); P(below q at the end) = N( ln(q/p) / v_t );
  P(above) = 1 - P(below). A 3-month volatility is half the annual one.
- This is an end-of-period probability only; it says nothing about touching the price on the way (p. 461).
- Build the distribution in small steps (he uses 0.10) between the strikes: P(at x) = P(below x) - P(below x - step) (pp. 462-463).
- Data warning (p. 464): closing prices can be "bad" (option last traded at a different time from the stock); screen
  by minimum volume or use closing bid / ask data.
- Run on everything, he expects such a ranking to throw up a few option buys, some bull spreads, some naked writes
  and ratio calendars, fewer straddles and ratio writes, a few covered writes (p. 464). Opinion, no data shown.

**Covered-write ranking (pp. 465-466).** Keep writes with at least a minimum annualised return (his example 12%), then
rank by the probability of ending above the downside break-even. Example: stock 43, break-even 36, volatility 25%,
6 months -> P(below 36) = 15.8%. He prefers a probability threshold (e.g. at least 60% chance of profit) to arbitrary
rules such as "premium of 1 point or more". NEEDS STOCK - not usable by the owner; the defined-risk cousin is a put
credit spread or a call debit spread ranked the same way.

**Ranking option purchases (pp. 466-469).** Eleven steps:
1. Fix the move in standard deviations (a). 2. Fix the holding period (30, 60, 90 days).
3. Upside price q = p e^(a v_t). 4. Price the option at q with the model, time reduced. 5. Percent profit after costs.
6. Repeat for each option. 7. Downside price q = p e^(-a v_t). 8-9. Price the option there, percent loss.
10. Reward / risk = percent profit / percent loss. 11. Repeat and rank.
- Example (pp. 467-469): stock 41, volatility 30%, 6-month 40 call at 4, 90-day hold, a = 1: v_t = 0.15, up price 47.64,
  call about 8.10 = +103%; down price 35.39, call about 1.10 = -73%; reward / risk 1.41.
- Ranking by profit alone favours at- or slightly out-of-the-money options; ranking by reward / risk favours
  in-the-money options (p. 467).
- A full 1 SD move happens only about 16% of the time in one direction; he recommends ranking on 0.7 SD (about a 25%
  chance) instead (p. 469).
- Puts are ranked the same way, with put prices from the arbitrage relation (p. 470).

**Put price from the call (p. 470).** Put = call + strike - stock - carrying cost + dividends, with carrying cost =
rate x strike x time. Example: 4 + 40 - 41 - (0.10 x 40 x 0.5) + 0.50 = 1.50. Good for comparing strategies; not exact.

**Calendar spreads (pp. 471-472).** Compute: maximum profit (near option expires worthless, stock at the strike),
profit if unchanged, the two break-evens at near-term expiry (by stepping the stock price 0.10 at a time from the strike
until the spread's liquidating value equals its cost), and the spread's theoretical value at the composite IV. Buy
calendars whose theoretical differential exceeds the market differential ("cheap" calendars). Rank by return if unchanged.

**Ratio and straddle-writing analysis (pp. 473-474).** NEEDS MARGIN (naked options). He computes maximum profit, return
if unchanged, break-evens, the probability of ending beyond each break-even, and expected return, then re-computes
expected return as the stock moves and adjusts when it turns negative. Warning that applies to all of this analysis:
it assumes volatility stays the same. If volatility falls, a calendar's real break-evens are closer than projected;
if it rises, a ratio position's expected return drops (p. 473). Nearest defined-risk form for the owner: iron butterfly /
iron condor (wings bought), analysed with the same probability formula.

**Neutral ratio and delta follow-up (pp. 474-477).**
- Neutral ratio between two options = delta of one / delta of the other (0.50 / 0.25 = 2:1). Against stock: shares / delta.
- Do not re-adjust constantly ("whipsaw" losses); choose review prices in advance (spread put on at 30: review at 33 or 27) (p. 476).
- If your ratio is below the neutral ratio you are bullish; above it, bearish (p. 477).
- Adjustment rule of thumb: adjust by selling time premium or buying intrinsic value - sell out-of-the-money, buy
  in-the-money (p. 477).

**Monitoring (pp. 477-480).**
- Flag short options with 0.10 or less of time value (assignment risk), positions with under a month left, and
  ex-dividend dates (pp. 477-478).
- Equivalent stock position (ESP) = contracts x 100 x delta, summed over the position (p. 478).
- Expected profit over the next 30 days (or to expiry if sooner), evaluated at -1.5 to +1.5 SD. Rule: if the open
  profit already exceeds the expected profit of holding, consider closing (p. 480).
- Dated: his advice on programming languages and calculators (p. 480).

### Chapter 29 - Introduction to Index Option Products and Futures (pp. 485-512)

**Argument.** Index-option strategies are the stock-option strategies again; what differs is how the options are
priced, settled, exercised and margined, and those differences are where the traps are (p. 485, p. 506).

**How indices are built (pp. 486-492).**
- Capitalisation-weighted: sum(price x float) / divisor. "Shares of a stock in the index" = float / divisor; a
  1-point move in that stock moves the index by that many points. S&P 500, S&P 100 (OEX), NYSE index are of this type (p. 490).
- Price-weighted: sum(prices) / divisor; every stock has 1 / divisor "shares". Dow-Jones indices (p. 491).
- Divisor changes: cap-weighted on share issuance, not on splits; price-weighted on splits, not on issuance (pp. 487, 490).
- Halted-stock rule (p. 489): if a component is halted and indicated d points lower, price the index options as if the
  index had already moved d x (its shares in the index).
- A handful of very large stocks can be over 30% of a cap-weighted index of 100 names (p. 492).
- Sector ("narrow-based") indices: usually 20-30 stocks; their naked-option margin is the stock-option rate (pp. 492, 497).

**Cash settlement (pp. 493-494).**
- Exercise or assignment moves cash only: (index closing value - strike) x $100 for a call, the reverse for a put.
  Example: 160 call, index closes 175.24 -> $1,524; short 165 put assigned with the close at 157.58 -> $742 debit.
- Nothing is delivered; after exercise the holder has no position.

**European versus American exercise (pp. 494-495).**
- American = exercisable any day; European = only at expiration. SPX and DJX options are European; OEX is American (p. 494).
- In-the-money European puts are cheaper than American ones; deep in-the-money European puts trade below parity, and
  the discount grows with interest rates, because nobody can exercise them to close an arbitrage early (p. 494).
- Consequence he stresses: after a crash, long-dated European puts bought as protection will be worth less than their
  intrinsic value until expiry (p. 494).
- American cash-settled options: deep in-the-money options often trade at a discount during the day (the scan garbles
  the size; it reads as a fraction of a point) and near parity at the close. A holder exercises to get the close
  instead of selling at a discount - but then carries the rest of the day's market risk (pp. 494-495).
- A holder of a cash-settled call who turns bearish should exercise (it closes the position at tonight's close).
  Exercise notices are accepted only until 5 minutes after the options stop trading (p. 495).
- Writers: a short option trading at a discount to parity is the warning of assignment. With no dividend, the only
  test for a cash-settled put is whether it trades below parity (p. 495).

**Why a "limited-risk" spread is not limited in American cash-settled options (p. 496).**
- Example: bear call spread, short 155 call at 3, long 160 call at 1 (credit 2, "maximum" loss $300). Index runs to
  175.24 and the short call is assigned at that close: $2,024 debit. The long 160 call is now unhedged; the index
  opens at 172 next morning and the long is sold at 12 ($1,200). Net debit $824; loss $624, over twice the "limit".
- Exercising the long after the notice does not fix it: the long would settle at the next night's close.
- This cannot happen with European options (SPX). It CAN happen with SPY options (American, share-settled) in a
  different form: assignment delivers shares, not cash - see Cautions.

**Naked margin (pp. 496-497).** NEEDS MARGIN - not for the owner. Broad-based index: 15% of the index + premium - any
out-of-the-money amount; minimum 10% of the index (calls) or 10% of the strike (puts), plus premium. Narrow-based: 20%,
minimum 15%. Example: index 168, 170 call at 6 -> $2,920; 170 put at 5 -> $3,020; naked straddle = the larger of the
two. Spread margin works as for stock options. Dated rates; check current broker rules.

**Index futures (pp. 497-502).**
- E-mini S&P 500: $50 a point, tick 0.25, quarterly (March, June, September, December); the "big" contract $250 a point (p. 499).
- Marked to market daily; margin small relative to contract value (his example $30,000 on $351,250, about 12 to 1) (pp. 500-501).
- Futures trade above the index by the carrying cost less dividends; later contracts carry a larger premium (p. 499).
- **A.M. settlement (p. 501):** quarterly S&P futures, their options (and the monthly SPX options, see ch. 30) stop
  trading at Thursday's close before the third Friday; the settlement value is built from each stock's opening trade
  on Friday. It is not known until every stock has opened and can differ sharply from Thursday's close or Friday's first
  index print.
- Circuit breakers (p. 502): downside only; a first short halt (about 10 minutes), then longer halts at roughly 10%
  and 20% declines. He says the details change. Dated - check current rules.

**Options on index futures (pp. 502-506).**
- The underlying is the futures contract of that month, not the index. Exercise gives a futures position; when option
  and future expire together the result is cash (pp. 503-504).
- Paid for in full when bought. Multiplier equals the future's. S&P futures-option strikes 5 points apart (p. 505).
- "Double premium": a longer-dated option sits on a longer-dated future that itself trades above the index, so
  calendar spreads between months can look inverted (example: March 165 put at 3 with March future 163.50; June 165 put
  cheaper with June future 167.50) (pp. 504-505).
- Margin by SPAN (p. 505). Month codes F G H J K M N Q U V X Z (p. 505).

**Using the standard strategies on indices (pp. 506-510).**
- Buying index options: the draw is diversification plus leverage and limited risk; "right on the market" pays
  directly, unlike a stock call on a stock that does not follow (pp. 506, 510).
- But index options can be overpriced by skew. When index puts are dear (as after 1987), a bearish trader may do
  better buying a package of puts on individual stocks, possibly financed by selling the overpriced out-of-the-money
  index puts (p. 507). The short index puts NEED MARGIN; defined-risk form: an index put debit spread (buy the nearer
  strike, sell the dear far strike).
- Selling index options: an index cannot be taken over and one bad earnings report cannot gap it, so naked writing is
  less risky than on stocks - but not low risk: 1987 opened the major indices down over 20 points, and 2008 is his other
  example (pp. 507-508). NEEDS MARGIN.
- Ask each time whether the cash index option, the futures option or the future itself is the best-priced vehicle (p. 510).

**Handling early assignment of American cash-settled options (pp. 508-509).**
1. Warning sign: in-the-money option bid below parity after the close (example: index 357, 340 calls 16.50-17.00
   after 4 p.m. with parity 17).
2. Pre-emptive exercise of the long side is possible but can leave you outright short if the assignment does not come.
3. After a notice: do not sit unhedged ("not recommended"). Hedge at once - sell futures if assigned on calls, buy
   futures if assigned on puts - then unwind during the day.
4. Be very careful with market orders in the opening option rotation, and do not buy puts in it the morning after
   a big down day: puts are "notoriously overpriced" then. Every severe gap and mispricing he had seen was on the downside.

**Put-call ratio (pp. 510-512).**
- Ratio = put volume / call volume (or open interest). Weighted version = dollars spent on puts / dollars spent on calls.
- Contrary indicator: high = too many put buyers = bullish; low = bearish.
- Typical levels: equity-only about 0.50 on an average day, about 0.30 when call buying is rampant, 1.00 or more on
  very bearish days; index ratios far higher (about 2.00 on an average day) because institutions buy index puts as
  protection (p. 511).
- Do not trade fixed levels (his example of what not to rely on: "10-day average of the equity ratio over 0.60 = buy").
  Use turning points: a buy when a rising moving average peaks and rolls over; a sell when a falling one bottoms and
  turns up. Smooth with 10-, 20- or 50-day averages (p. 512).
- Ignore signals when the ratio and the market rise together: that is hedging by owners of stock, not bearish opinion (p. 512).
- Evidence: described, not tested, in this chapter.

### Chapter 30 - Stock Index Hedging Strategies (pp. 513-558)

**Argument.** Index futures and options let a holder of stocks remove "the market" from a portfolio, and let
arbitrageurs trade baskets of stock against mispriced futures. Almost the whole chapter NEEDS A STOCK POSITION AND / OR
FUTURES MARGIN, so it is background for the owner, with three parts that matter to an index-option trader: futures
fair value, how expiration settlement works, and how arbitrage and expiration unwinding move the market.

**Futures fair value (pp. 514-518).**
- Simple: fair value = index x [1 + time x (rate - yield)]. Example: 160 x [1 + 0.25 x (0.10 - 0.05)] = 162.00 (pp. 514-515).
- Exact: fair value = index x (1 + time x rate) - present worth of the dividends actually paid before expiry.
  Example: 160 x 1.025 - 1.89 = 162.11 (p. 516). Dividends come in lumps, so yield is only an approximation.
- Present worth = amount / (1 + rate)^time; $1.00 in 35 days at 10% = 0.9908 (p. 517). For a cap-weighted index weight
  each dividend by float / divisor (p. 518).
- The fair premium rises with index level, rate and time, and falls as dividends rise (pp. 515-516).
- The same test works with options: synthetic index = strike + call - put. Example: 365 + 4.60 - 2.50 = 367.10, to
  be compared with the theoretical future (p. 518). For the owner this is the quick check of where SPX options are
  "pricing" the index (the implied forward) - my note.
- S&P 500 futures lead; when they get rich or cheap the other index derivatives follow, and only the stocks
  themselves are "fairly priced" (p. 514).

**Hedging a stock portfolio (pp. 519-528).** NEEDS STOCK.
- Program trading = futures against any stock portfolio; index arbitrage = futures against the exact index (p. 519).
- Beta shortcut: adjusted volatility = stock volatility / market volatility (36% / 15% = 2.40). Fails for stocks that
  do not move with the market (gold, oil) (p. 520).
- Four steps (p. 521): adjusted volatility per stock; x shares x price = adjusted capitalisation; add them up; divide
  by (index price x futures multiplier) = futures to sell. Example: actual value $465,000 hedges as $720,000 (p. 522).
- Always size with the index price, never the futures price (p. 522).
- With options instead of futures: sell calls and buy puts at one strike (same number as "index shares" / 100).
  Choose the strike whose calls are out-of-the-money (least chance of early assignment); prefer futures unless the
  option synthetic is richer - his example needed 0.65 of edge to accept assignment risk (pp. 523-524).
- Hedging with puts only (pp. 524-527): (1) disaster insurance - out-of-the-money puts, number = adjusted
  capitalisation / (strike x 100); example 42 puts at 1 = $4,200 to insure $714,000 below 170 with the index at 178;
  (2) full current hedge - at- or in-the-money puts, number = adjusted capitalisation / (strike x 100) / |delta|;
  example 67 puts at 4.50 = $30,150.
- A put hedge behaves like a long straddle and is adjusted like one: after a rally roll the puts up (or add puts);
  after a fall sell some puts to take profit (rolling down is the "less desirable" choice) (pp. 526-527).
- Hedging with short index calls = like a short straddle; inferior for protection (upside loss, more complicated
  adjustments). If you expect the market to go flat, use futures rather than puts (pp. 527-528).

**Index arbitrage mechanics (pp. 528-541).** Institutional; not usable by the owner.
- Shares to buy per stock: price-weighted = (1 / divisor) x multiplier x contracts; cap-weighted = (float / divisor) x
  multiplier x contracts (pp. 529-533).
- Profit = futures price - fair value - costs. Example: 188.50 - 187.00 - 0.27 = 1.23, i.e. 3.99% a year over the
  money-market rate for two months (pp. 534-535). Dated commission figures (3 cents a share, $10 a future).
- The quoted index is built from last sales; buying every stock at the offer cost about 0.50 index point more in his
  example (index near 165 and 415), which can erase the apparent edge (pp. 535-536, 539).
- Rolling: compare the market spread between two futures months with the difference of their fair values (example
  market 4.00 against fair 2.90: roll the short forward) (p. 538).
- Risks: execution, a rise in rates (use a cushion of 1 point on the rate), dividend changes, exiting early at the
  bids, and tracking error for partial baskets (pp. 540-541).

**Settlement at expiration (pp. 539, 544-545) - important.**
- For the S&P 500 and many other indices the final settlement value of futures and options is calculated from the
  opening price of each stock on the last day ("a.m." settlement); other indices use the closing prices ("p.m.") (p. 539).
- An arbitrageur who sells the whole basket at the opening on that day gets exactly the settlement value - he
  "creates" the last sale himself - which is why baskets are unwound at that moment (pp. 539, 545).
- A.M. settlement, European exercise and published order imbalances have reduced, not removed, the expiration effect (pp. 544-545).

**Impact on the market (pp. 541-546).**
- Rich futures -> arbitrageurs buy stocks at the offer and sell futures -> the market jumps in minutes. Cheap futures
  while long-stock hedges exist -> hedges are unwound at the bids -> the market drops in minutes. Once those hedges are
  gone, cheap futures only put a "lid" on the market (short sales needed) (pp. 541-542).
- Do not explain every market move by futures mispricing; stocks can fall with rich futures and rise with cheap ones (p. 543).
- Circuit breakers as of about 2011 (pp. 542-543): NYSE at 10%, 20%, 30% of the Dow (1200 / 2400 / 3600 points in
  Q2 2011) with halts of 1 hour / 30 minutes / none for the first level depending on the time (before 2:00, 2:00-2:30,
  later), 2 hours / 1 hour / rest of day for the second (before 1:00, 1:00-2:00, after 2:00), rest of day for the third.
  S&P futures limits at 5%, 10%, 20%, 30%; the 5% limit also applies overnight (hit on 21 Jan 2008). Program-trading
  curbs (2% Dow move) were removed in November 2007. DATED: the rules have changed since; look up the current ones.
- Portfolio insurance (pp. 543-544): selling more futures as the market fell failed in October 1987 because futures
  went to a discount and could not be sold at the planned prices (like trying to buy fire insurance on a house already on fire).
  Today it is done by buying puts, often over the counter; the worry has moved to the put writers' hedging in a crash.
- Expiration clue (pp. 545-546): arbitrageurs hold in-the-money OEX options against stock. Many more expiring
  in-the-money OEX calls than puts -> short stock must be bought at expiration (buying pressure); many more
  in-the-money puts -> stock must be sold (selling pressure). After a month-long uptrend expect the call case, after a
  decline the put case. He says OEX is now much less liquid and the clue weaker. Anecdotal; no statistics given.

**Simulating an index with a few stocks (pp. 546-554).** NEEDS STOCK. Five steps: each stock's percent of the index;
rescale to 100% of the mini-basket; total dollars = index x multiplier x contracts; dollars per stock; shares.
Recalculate at least weekly. The top 30 OEX stocks were over 70% of that index; the top 50 S&P 500 stocks under 40%, so
use at least 200 stocks for the S&P 500. A 2% a year tracking error on the S&P at 415 is 2.33 points a quarter - as
large as the arbitrage profit itself (pp. 551-552).

**Trading the tracking error (pp. 555-557).** NEEDS STOCK AND FUTURES. Buy a group expected to outperform (his example:
five oil drillers, $100,000 each), sell futures sized by adjusted volatility (example 14 futures for $1.24 million of
adjusted capitalisation). Do not put it on with underpriced futures (long stocks / short futures) or overpriced ones
(short stocks / long futures). There is no defined-risk form of this inside SPY / SPX alone; the nearest
is the inter-index long-option pair of ch. 31 (p. 563), which needs options on a second index or ETF.

**Collateral (p. 557).** No margin offset between the stocks and the index hedge: puts paid in full, short calls
margined as naked, futures margined normally.

### Chapter 31 - Index Spreading (pp. 559-566)

**Argument.** Trade one index against another to bet on their relationship rather than on market direction, or to
capture a mispricing between the two indices' futures or options. With futures this NEEDS MARGIN; with bought options
on each side it is defined-risk.

- When to do it (p. 560): compare the price difference of the two futures with the difference of the two cash indices;
  if they differ "substantially", sell the dearer future and buy the cheaper. Or do it on a view (example: small caps to
  beat large caps: long the small-cap index, short the S&P 500) (p. 559).
- Ratio (pp. 560-562): one-for-one works when prices and volatilities are alike (example: buy at a 45-point difference,
  sell at 50 = 5 x $500 = $2,500 whichever way the market went). Otherwise use
  ratio = (v1 x p1 x u1) / (v2 x p2 x u2), v = volatility, p = index price, u = dollars per point.
  The result is the number of index-2 contracts per index-1 contract.
  Example: index A 175, 15%, $250; index B 225, 25%, $500 -> (25 x 225 x 500) / (15 x 175 x 250) = 4.286, so about
  4 A futures per 1 B future (the scan garbles the printed arithmetic; this form reproduces his 4.286).
- **Options as a substitute, defined risk (pp. 562-563).** Buy an in-the-money call on the index you want long and an
  in-the-money put on the index you want short. Example: indices 175 and 150; buy the 185 put on the first at 10 1/2
  (time value 1/2) and the 140 call on the second at 11 (time value 1); total 21 1/2. While both stay in the money it
  behaves like the futures spread less the time value paid. Bonus: after a big move either way one leg dies and the
  other keeps gaining - in his example both indices rally (to 200 and 170), the cash spread moves AGAINST the trade
  (25 -> 30) and the pair is still worth 30 against a cost of 21 1/2. It is a long strangle across two indices.
  Owner fit: yes in form (two long options, loss limited to the debit), e.g. SPY against QQQ or IWM; no margin.
- With options nearer the money, include delta: option ratio = (v1 x p1 x u1 x d1) / (v2 x p2 x u2 x d2). His example
  gives about 7 calls on one index per put on the other; the scan garbles one volatility so the arithmetic cannot be
  re-checked (p. 564). This version carries much more time value.
- Volatility differential (p. 565): OEX and SPX options normally trade at about the same implied volatility; he wants
  the implied volatilities at least 2 (percentage points) apart before spreading one against the other.
- Equivalent strikes on two indices (p. 565): strike B = strike A x (index B / index A). Example 270 x 175 / 250 = 189 -> use 190.
  Useful for mapping SPX strikes to SPY (divide by about 10) - my note; the SPY / SPX ratio is not exactly 10 because of
  dividends and the forward.
- Evidence: illustrative arithmetic only; no track record.

### Chapter 32 - Structured Products (pp. 567-599)

**Argument.** A listed structured note is a zero-coupon bond plus an index call (or a covered-write equivalent) sold as
one security. Low relevance to the owner (long-term buy-and-hold products, issuer credit risk); kept short. The useful
parts are the way he prices an embedded option and the remarks on ETFs and ETF options.

- Construction (pp. 568-570): issued at $10, matures in about 7 years, pays the greater of $10 or $10 x index
  appreciation. The bank buys zero-coupon bonds (example 60 cents on the dollar) and spends the rest on at-the-money
  index calls. It is debt of the issuer: the "guarantee" is only as good as the issuer's credit (pp. 569, 580).
- Cash value = guarantee + guarantee x participation rate x (final index / strike - 1) (p. 572).
- Cost of the embedded call = interest forgone: $10 x e^(rt). At 5% for 7 years = 14.19, so the call "costs" 4.19 =
  implied volatility 28.1%, well above normal S&P option levels; that gap is the underwriter's profit (pp. 572-573).
- Actual cases (anecdotes with real prices): SIS on the S&P MidCap 400 (1993-2000, strike 166.10, 115% participation,
  embedded call about 4.09 = 26% implied volatility when listed MID options were about 14%; ended above $30)
  (pp. 574-576); JEM on the Nikkei (1997, strike 20,351, 140% participation; index fell to 13,300 and the note traded
  at 8.75) (p. 579).
- The notes usually trade at a discount to cash value that shrinks to zero at maturity; SIS traded over 2 points
  below it in 1995 and at 8.75 (below the $10 guarantee) in February 1995 - the buyer was in effect being paid to
  own a call (pp. 573-579).
- Adjustment factor (pp. 580-585): a yearly haircut on the final index value (example 1.25% x 7 years = 8.75%).
  Break-even final index = strike / (1 - adjustment) = 1,100 / 0.9125 = 1,205.48, i.e. the index must rise 9.59% before
  anything is paid; index doubles -> note 18.25, not 20; triples -> 27.375, not 30. He calls it "onerous". (The scan
  shows one figure as 83.5% where the worked number is 82.5%.)
- Capped / callable notes are bull spreads and trade well below the cap until near maturity (example: cap 25, index
  40% above the upper strike with 3 years left -> theoretical 20.80 before carry) (pp. 586-591). The general lesson he
  states: a bull spread does not reach its maximum value while much time remains unless the underlying is far above the
  upper strike (p. 587). That lesson applies to any debit spread the owner holds.
- Listed options against a note (pp. 591-596): multiplier = strike / base price (700 / 10 = 70 note shares per SPX
  "share"); 15,000 shares = 214 SPX shares = 2 SPX calls. Selling calls against the note NEEDS MARGIN (margined naked,
  p. 593). Rolling the strike up with a vertical: buy two 1,200 calls, sell two 700 calls, take in 340 of the 500-point
  difference (the time value of the vertical is given up) (p. 595).
- ETFs (pp. 597-599): SPY is the S&P 500 divided by 10; QQQ, DIA likewise track their indices. Options on ETFs are a
  cheap substitute for options on high-priced indices: his example is a 3-month at-the-money call costing about 135
  points ($13,500) on a 1,000-level index against 13.50 ($1,350) on the matching $100 ETF, same implied volatility
  (pp. 598-599). Liquidity moves: OEX once traded a million contracts a day and now trades about one-thirtieth of that (p. 598).
- Tax remark (pp. 570-571): US "phantom interest" on the zero-coupon part. US tax law, not checked, not relevant to an
  Australian owner.

### Chapter 33 - Mathematical Considerations for Index Products (pp. 600-610)

**Argument.** No new model is needed for index options: use Black-Scholes with the index price reduced by the present
worth of the dividends; use the Black model for futures options; allow for European exercise (p. 610).

**Discounting (pp. 600-601).** American-style cash-settled options only. Buy an in-the-money option below parity
late in the day and exercise it at the close. Example: OEX 673.53, 690 put offered at 16, parity 16.47, discount 0.47.
Enough only with a few minutes left and no sign of large market-on-close buy orders; with hours left even a full point
is not enough without a hedge. His conversions (1 OEX point about 15 Dow points, 1 SPX point about 7.5) are dated.
Arbitrageur's trade, not the owner's; the useful point is that a below-parity bid on an American index option near the
close is normal, not an error.

**Conversions and reversals with futures options (pp. 601-602).** NEEDS A FUTURES POSITION (margin account) - not
the owner's trade; kept for the pricing relation.
- The future needs no cash, so the position trades at a net price about equal to the strike: the out-of-the-money
  option's price equals the time value of the in-the-money option at that strike. Example: future 179, 180 call 5.00 ->
  180 put about 6.00.
- The options do cost cash, so deep in-the-money pairs carry interest: 190 call 1.00, 190 put 11.85 (time value 0.85,
  not 1.00) because the 10.85 debit costs 10.85 x 10% x 50/365 = 0.15 to carry.
- Cash-settled: no risk of the underlying finishing at the strike (no exercise decision to make) (p. 602).

**Box spreads (pp. 602-603).** A box = a bull vertical in calls plus a bear vertical in puts at the same two strikes;
worth the strike difference at expiry. In American cash-settled index options boxes often trade ABOVE the strike
difference (10-point box at 10.50) because the seller carries early-assignment risk. Four commissions: "not normally
a retail strategy". For the owner: an iron butterfly / iron condor and its matching debit structure are the two
halves of a box; in European SPX options the box should be worth the discounted strike difference - my note.

**Pricing cash-settled index options (pp. 603-605).**
1. Present worth of the index's dividends to expiry (each stock's dividend, discounted, weighted by float / divisor).
2. Subtract it from the index price (example 175.63 - 0.8667 = 174.7633) and run Black-Scholes with the ordinary
   risk-free rate. The stock-option trick of shortening the option's life to the ex-date cannot be used (many ex-dates).
3. Puts from the arbitrage relation (ch. 28) with the same dividend figure.

**Implied dividend (pp. 605-606).** Without dividend data, back it out of the option prices: start at dividend 0;
find the call's implied volatility; price the put with that volatility and dividend; if it is not the market put price,
raise the dividend by a small step (0.10) and repeat. Implied volatility comes out at the same time. His example: SPX
1400, 30 days, rate 10%, 1400 call 38, 1400 put 30 -> a dividend "on the order of" 2.50. (My arithmetic with plain
put-call parity on those inputs gives about 3.5; treat the example as an illustration of the method, not a number.)

**European exercise (p. 606).** Drop the rule that an in-the-money put is worth at least its intrinsic value. A deep
in-the-money European put trades below intrinsic by the cost of carrying the strike price to expiration (the formula is
garbled in the scan; in substance strike x rate x time, or its exponential form). For a put that is less deep, multiply
that discount by the absolute value of its delta.

**Black model for futures options (pp. 606-607).** Call = e^(-rt) x [Black-Scholes call with r = 0, futures price as
the underlying]. Call = put + e^(-rt) x (futures - strike). Example: future 177, strike 185, 80 days, volatility 15%,
rate 6%: 2.05 before discounting, 2.02 after. The discount matters for long-dated or deep in-the-money options.

**Follow-up for inter-index spreads: "sliding scale" tables (pp. 608-610).** A spread across two indices depends on
both the market level and the gap between the indices. Example: long one 180 put on index A (at 178) for 3.00, short
one 175 put on index B (at 175) for 3.00, $500 a point. If the 3-point gap holds: +$1,000 with B from 165 to 175,
0 with B at 180 or higher. If B ends 5 below A: zero everywhere, even in a collapse. If B catches up to A: +$2,500 everywhere. So a "bearish"
spread can fail in a falling market. The short put on a different index NEEDS MARGIN (not a covered spread).

### Chapter 34 - Futures and Futures Options (pp. 611-653)

**Argument.** A futures option is an ordinary option whose underlying is a futures contract. The strategies are the
same; the contract details differ for every commodity, and two things are special: options still trade when the
future is locked at its daily limit, and commodity options show a persistent skew that favours put backspreads and
call ratio spreads. He says to think of a future as "stock with an expiration date" (p. 612). The owner trades no
futures, so most of this is background; the pricing identities and the skew logic carry over.

**Futures basics (pp. 612-618).** NEEDS MARGIN - not for the owner.
- Hedgers lock a price; speculators come for leverage. Cotton example: 50,000 lb at 60 cents = $30,000 on $1,500
  margin; a 3-cent move doubles or wipes out the margin (p. 614).
- Marked to market daily; gains can be withdrawn, losses must be paid in (p. 615).
- Terms differ by contract: months, last trading day, hours, tick, margin, position limits (pp. 615-616). He lists the
  S&P 500 future's tick here as 0.10 and in ch. 29 as 0.25 - dated either way; check the exchange.
- Daily price limits: the future can be "limit bid" or "limit offered" with no trading for days while the cash price
  runs on - "disastrous" for those on the wrong side (p. 617). CBOT raises limits 50% after three limit days.
- Physical delivery: first notice day; delivery is at the seller's choice, so only longs get surprised (pp. 617-618).

**Options on futures (pp. 619-625).**
- One option = one future. Exercise gives a futures position (p. 619). Automatic exercise even if one tick in the money (p. 621).
- Cash-settled futures (S&P 500, Eurodollar): option and future expire together; the quarterly S&P ones settle on the
  next morning's opening (p. 620). Options on physical futures expire before first notice day, usually the month before
  the named month (soybean rule, p. 620).
- Serial options (pp. 622-623): months with no future of their own exercise into the next future. For the S&P 500
  (quarterly futures) the two months in between are serial. Break-even must be worked on the FUTURE, not the index:
  April 1415 call at 5 breaks even with the June future at 1420; with a fair premium of 3.50 left at April expiry that
  is the cash index at 1416.50 (index now 1410.50, June future 1415).
- Flat commissions hurt low-multiplier contracts: $30 a round turn is 0.60 point on corn ($50 a point) and 0.12 on
  S&P options ($250 a point) (p. 625). The same arithmetic applies to the owner: a fixed fee per contract is a bigger
  share of a cheap SPY option than of an SPX option covering ten times the notional - my note.
- Quotes: bid / ask for futures options were hard to get from vendors (p. 624). Dated.

**SPAN margin (pp. 625-630).** NEEDS MARGIN - background only. The exchange publishes a 16-line "risk array" per
contract: seven futures prices (unchanged, up / down one-third, two-thirds, three-thirds of the margin range) each with
volatility up and down, plus an extreme up and an extreme down move. Add the arrays across the portfolio; the requirement is
the worst line. Example: S&P future maintenance $10,000; long December 1400 call worst case $3,990; covered write
(long future, short call) $6,620 against $13,000 under the old "customer margin" rule. Long options can free margin
under SPAN.

**Currency options; futures-based ETFs (pp. 630-632).**
- Physical currency options: contract terms differ by currency; delivery in the home country (pp. 630-632). The scan
  shows the yen unit as both 62,500 and 125,000 - unreadable / inconsistent. Not relevant to the owner.
- ETFs that hold futures (USO, UNG, VXX) lag the cash price when later months cost more than near months: each roll
  buys dear and converges down. Example: buy the next month at 76.50 with cash at 75; a month later cash is still 75 and
  the fund has lost 1.50, then repeats (p. 632). GLD holds the metal and does not have this drag.

**Pricing identities (pp. 633-637).**
- Near-month futures options: call = put + futures - strike. Checked on actual crude-oil settlements (future 18.74;
  strikes 17 to 20) (p. 633). Exact form: call = put + e^(-rt) (futures - strike); the difference only matters 20-30
  points in or out of the money or for long dates (p. 636).
- Future exactly at a strike -> that call and put trade at the same price (p. 634).
- For any put and call at one strike - stock and index options too - net change of call minus net change of put =
  net change of the underlying. If last sales break this, one of them is stale (p. 634).
- At-the-money futures call delta is slightly above 0.50 (upward bias of the price distribution), more so with more
  time; for stock and index options it is above 0.50 also because of carrying cost. |put delta| = 1 - call delta.
  Equivalent futures position = delta x number of options (pp. 634-635).

**Using options when the future is locked limit (pp. 637-642).**
- Implied futures price = strike + call - put, using only options that have not themselves moved the limit. Example:
  beans locked limit down at 620 (limit 30); 625 call 19, 625 put 31 -> 613 (pp. 638-639).
- A trapped long can exit synthetically: buy the put, sell the call at one strike = short future at 613; the result is
  a conversion, which carries no futures margin (pp. 640-641). The short call is covered by the long future, so this is
  not a naked sale - but it needs a futures account.
- The same identity gives the owner a live "where is the index really" reading from SPX options when the cash index is
  stale (at the open, in a halt) - my note, by analogy with p. 489 and p. 639.

**The commodity skew and the two spreads built on it (pp. 642-653).**
- Pattern he calls common in soybeans, sugar, coffee, gold, silver: out-of-the-money puts too cheap, out-of-the-money
  calls too dear (implied volatility rises with strike). His example, beans at 583: implied volatility 12% at the 525
  strike rising about 2 points per strike to 23% at 675 (p. 643). Stocks show it only around takeover rumours (p. 642).
  NOTE: this is the opposite of the usual S&P 500 index skew (out-of-the-money puts dear); see Cautions.
- Two ways to buy the cheap and sell the dear (p. 644): (1) buy out-of-the-money puts, sell at-the-money puts;
  (2) buy at-the-money calls, sell out-of-the-money calls. One-for-one (a put bear spread or a call bull spread) is
  allowed, but he prefers delta-neutral ratios: a put backspread or a call ratio spread.
- **Put backspread (pp. 644-646).** Defined risk (long puts outnumber short); no naked option. Example: buy 4 of the
  550 puts at 3 1/4 (13), sell 1 of the 600 puts at 28: credit 15. Ratio from deltas (0.16 x 4 against 0.63).
  Maximum upside profit = the credit (15). Maximum risk = credit - strike difference x puts sold = 15 - 50 = -35, at
  the long strike (550). Downside break-even = long strike - risk / excess puts = 550 - 35/3 = 538.3. (Upside
  break-even 585 = short strike - credit; my arithmetic.) Worst case is a moderate decline by expiry. Use in
  downtrends and in volatile, rumour-driven markets - even when the market is exploding upward.
- **Call ratio spread (pp. 646-648).** NEEDS MARGIN (naked calls). Example: buy 2 of the 600 calls at 11 (22), sell 5
  of the 650 calls at 3 1/2 (17 1/2): debit 4 1/2. Maximum downside loss = the debit. Maximum profit = strike
  difference x calls owned - debit = 100 - 4.5 = 95.5 at 650. Upside break-even = 650 + 95.5 / 3 naked calls = 681.8.
  Use only in a smooth, slow uptrend. Nearest defined-risk forms: the 1x1 call bull spread he mentions (p. 644), or
  the ratio with the extra calls bought back further out (a broken-wing butterfly / condor) - the second is my suggestion.
- His three "don'ts" for the ratio spread (p. 649): not in volatile, rumour-driven markets; not with strikes so far
  out the future has no realistic chance of reaching them; not with very large ratios. Example of the last: buy 1 of the
  575 calls at 19 1/2, sell 6 of the 675 calls at 2 1/4 (debit 6): maximum profit 94 at 675 but break-even only 693.8 -
  too close to act on. The missing measure is gamma (he points to his "advanced concepts" chapter, ch. 40 in this edition).
- Follow-up (pp. 650-651): ratio spread - cut the loss; neutralise by buying futures or calls; buy-stop on the future
  near the upside break-even. Backspread - protect profit; after a fall neutralise by buying futures or selling some puts.
- The skew travels with the price (pp. 651-652): at-the-money options stay near the average implied volatility and the
  tilt re-forms around the new price. So when the future falls to the backspread's long strike those puts gain implied
  volatility (from 13% toward 16-17%), which helps; in the call ratio the short calls lose implied volatility as the
  future rises toward them, which also helps.
- Analyse everything in points and convert to dollars last ($50 a point for beans, $100 for stock and index options) (p. 646, p. 653).
- Evidence: one stylised soybean table with "fair values" asserted from "historic patterns"; no trade record.

### Cross-chapter summary: how index options differ from stock options (the part that matters most here)

| Topic | What McMillan says | Page |
|---|---|---|
| Settlement | Cash only: (settlement value - strike) x $100 for calls, reverse for puts; nothing delivered, no position left | 493 |
| Exercise style | SPX and DJX European (expiry only); OEX American; stock options American. "Most index options are European" | 494, 508, 600 |
| European put pricing | In-the-money European puts cost less than American; deep ones trade below intrinsic by about the carry on the strike x abs(delta); worse at high rates | 494, 606 |
| Protection gap | After a crash, long-dated European puts are worth less than intrinsic until expiry | 494 |
| A.M. settlement | S&P 500 futures and options: last trading day is the Thursday; final value built from Friday's opening trade in each stock; unknown until all 500 have opened | 501, 539, 620 |
| P.M. settlement | Some indices settle on the closing prices of the last day | 539, 545 |
| Early assignment (American cash-settled) | Assigned at tonight's close; the long leg is then unhedged overnight; loss can exceed the strike difference (example $624 against a "limit" of $300) | 496 |
| Warning sign | Short option bid below parity near or after the close | 495, 508 |
| What to do if assigned | Hedge at once with futures, unwind in the day; never sit unhedged | 509 |
| Exercise cut-off | Notices accepted until 5 minutes after the options close (American cash-settled) | 495 |
| Holder turning bearish | Exercising a cash-settled call closes the position at the close | 495 |
| Dividends | No dividend effect on assignment of cash-settled puts; in pricing, subtract present worth of index dividends from the index | 495, 604 |
| True underlying | Options price off the future / implied forward: forward = strike + call - put; futures fair value = index x (1 + rt) - dividends | 516, 518, 639 |
| Halted / stale components | Adjust the index by indicated change x shares in index before pricing options | 489 |
| Gaps | An index cannot be taken over; gaps are rarer than in stocks, but 1987 and 2008 happened; every severe gap he saw was down | 507-509 |
| Opening after a big down day | Puts "notoriously overpriced"; do not buy puts in the opening rotation; care with market orders there | 509 |
| Skew | Index puts can be dear relative to stock puts (since 1987) | 507 |
| Boxes | American cash-settled boxes trade above the strike difference (assignment risk) | 603 |
| Margin | Broad-based naked: 15% of index + premium - out-of-the-money amount, minimums 10%; spreads as for stocks | 496-497 |
| Put-call ratio levels | Index ratios run near 2.0, equity-only near 0.5 | 511 |
| Expiration effects | Basket unwinding at the settlement print; reduced by a.m. settlement, European exercise and published imbalances | 544-545 |
| ETF options | SPY = index / 10; ETF options make index exposure affordable; (American, share-settled - not stated in these chapters) | 597-599 |

## Formulas and rules of thumb

| Item | Formula or rule | Page |
|---|---|---|
| Black-Scholes call | p N(d1) - s e^(-rt) N(d2); d1 = [ln(p/s) + (r + v^2/2) t] / (v sqrt(t)); d2 = d1 - v sqrt(t) | 448 |
| Delta (hedge ratio) | N(d1) | 448 |
| Dividend fix (stock) | Higher of: price on (stock - PV dividends); price as if expiring just before last ex-date | 450 |
| Historical volatility | sqrt( sum (ln(P_i/P_(i-1)) - mean)^2 / (n-1) ) x sqrt(260) | 452-453 |
| Volatility for a period | v_t = v sqrt(t); 3-month = half the annual | 462 |
| Composite implied volatility | sum(volume factor x distance factor x IV) / sum(volume factor x distance factor) | 455 |
| Distance factor | (a - x)^2 / a^2 for x < a, else 0; x = percent distance stock to strike, a = cut-off (25% in his example). Reconstructed; reproduces his table (0.41, 0.57, 0.02) | 454-456 |
| Smoothing | 20-30 day average, or 0.05 x today + 0.95 x yesterday | 456-457 |
| Skew factor | stdev(individual IVs) / composite IV | 457-458 |
| P(below q at end) | N( ln(q/p) / v_t ); P(above) = 1 - P(below) | 462 |
| Expected return | sum(P(price) x profit at price) / investment | 459-463 |
| Price after an a-SD move | up: p e^(a v_t); down: p e^(-a v_t) | 467-469 |
| Chance of a move | 1 SD one way about 16%; 0.7 SD about 25% | 467, 469 |
| Reward / risk of a purchase | percent gain at +a SD / percent loss at -a SD (same holding period) | 467 |
| Put from call (arbitrage) | put = call + strike - stock - (rate x strike x time) + dividends | 470 |
| Neutral ratio | delta of option A / delta of option B; versus stock: shares / delta | 474-475 |
| Equivalent stock position | contracts x 100 x delta (futures options: delta x contracts) | 478, 635 |
| Close-out test | open profit > expected profit over next 30 days -> consider closing | 480 |
| Assignment flag | short option time value <= 0.10; bid below parity | 477, 495 |
| Cap-weighted index | sum(price x float) / divisor; shares of a stock in index = float / divisor | 486-489 |
| Price-weighted index | sum(prices) / divisor; shares of each = 1 / divisor | 490-491 |
| Halted component | index adjustment = indicated change x shares in index | 489 |
| Cash settlement | (index settlement - strike) x $100 (call); (strike - index) x $100 (put) | 493-494 |
| Naked index margin (broad) | 15% index + premium - OTM amount; min 10% of index (calls) / of strike (puts) + premium. Narrow: 20%, min 15%. Dated | 496-497 |
| Put-call ratio | put volume / call volume; weighted: sum(put price x volume) / sum(call price x volume) | 510 |
| Futures fair value (simple) | index x [1 + time x (rate - yield)] | 514 |
| Futures fair value (exact) | index x (1 + time x rate) - PV(dividends to expiry) | 516 |
| Present worth | amount / (1 + rate)^time | 517 |
| Synthetic index / implied future | strike + call - put | 518, 639 |
| Beta shortcut | stock volatility / market volatility | 520 |
| Futures to hedge a portfolio | sum(shares x price x adjusted volatility) / (index price x multiplier) | 521 |
| Puts for disaster insurance | adjusted capitalisation / (strike x 100) | 525 |
| Puts for a full hedge now | adjusted capitalisation / (strike x 100) / abs(delta) | 526 |
| Arbitrage profit | futures price - fair value - costs; annualised / index = incremental return | 535 |
| Commission in index points | per-share commission x index / average share price | 534 |
| Inter-index ratio | (v1 x p1 x u1) / (v2 x p2 x u2); with options multiply each side by its delta | 561, 564 |
| Equivalent strike on another index | strike x (index B / index A) | 565 |
| IV gap worth spreading (OEX vs SPX) | at least 2 points | 565 |
| Structured note cash value | guarantee + guarantee x participation x (final / strike - 1) | 572 |
| Embedded call cost | guarantee x e^(rt) - guarantee (interest forgone) | 572 |
| Adjustment-factor break-even | strike / (1 - total adjustment) | 582 |
| Note shares per index "share" | strike / base price | 592 |
| Deep ITM European put | intrinsic - carry on the strike to expiry x abs(delta) (formula garbled; substance only) | 606 |
| Index option model | Black-Scholes on (index - PV dividends), normal rate | 604 |
| Black model (futures options) | e^(-rt) x Black-Scholes call with r = 0 and the futures price | 606, 635 |
| Futures put-call relation | call = put + futures - strike (near months); exact: call = put + e^(-rt)(futures - strike) | 633, 636 |
| Net-change check | change in call - change in put = change in underlying (same strike) | 634 |
| Put delta | abs(put delta) = 1 - call delta | 635 |
| Futures conversion carry | option debit x rate x days / 365 comes off the in-the-money option's time value | 602 |
| Put backspread | max upside profit = credit; max risk = credit - strike difference x puts sold (at long strike); downside break-even = long strike - risk / excess puts | 646 |
| Call ratio spread | max downside loss = debit; max profit = strike difference x calls owned - debit (at short strike); upside break-even = short strike + max profit / naked calls | 647-648 |
| SPAN | requirement = worst of 16 scenarios (7 prices x 2 volatilities + 2 extremes) summed over the portfolio | 626-629 |
| Review points for a neutral spread | set in advance (his example: entered at 30, review at 33 or 27) | 476 |
| Hedge sizing | always use the index price, not the futures price | 522 |
| Rate cushion in arbitrage | compute fair value at current rate + 1 point | 540-541 |
| Mini-basket for the S&P 500 | at least 200 stocks; top 30 of OEX covered over 70% | 551 |

## Strategy cards

"Margin" = needs naked-option or futures margin; "Stock" = needs a share position. Both are outside the owner's rules;
the nearest defined-risk form is given.

| Name | Structure | When the author uses it | Risk (defined? margin?) | Adjustments / exit | Page |
|---|---|---|---|---|---|
| Long index call or put | Buy one option on a broad index (or its ETF) | A view on the market rather than a stock; wants leverage with limited loss | Defined (premium). Fits the owner | Check first whether skew makes the index option dear; compare cash option, futures option, future | 506-507, 510 |
| Ranked option purchase | Buy the option with the best percent gain (aggressive) or best reward / risk (conservative) at a 0.7 SD move over 30 / 60 / 90 days | Choosing which strike and month to buy | Defined. Fits | Re-rank as price and volatility change | 466-469 |
| Bull call spread by expected return | Buy lower call, sell higher call; max profit = width - debit, max loss = debit, break-even = lower strike + debit | When the probability-weighted return is positive (his example 50%) | Defined. Fits | Does not reach full value early (p. 587) | 459-463 |
| Neutral calendar spread | Sell near month, buy later month, same strike near the money | Theoretical differential above the market differential; rank by return if unchanged | Defined (debit) when the long leg expires later. Fits in form | Close at near-term expiry; break-evens shrink if volatility falls | 471-473 |
| Ratio / delta-neutral spread | Buy n options, sell more further out, ratio = delta / delta | Neutral view, wants to sell more time value than bought | MARGIN (naked). Defined-risk form: butterfly or broken-wing butterfly | Review at preset prices; sell out-of-the-money or buy in-the-money to re-balance | 475-477 |
| Naked straddle / ratio writing on an index | Short call and put (or ratio write) | "Mathematically attractive"; index gaps are rarer | MARGIN, unlimited risk. Defined-risk form: iron butterfly / iron condor | Recompute expected return as the index moves; adjust when negative | 473-474, 507-508 |
| Covered-write ranking | Long stock, short call; rank by chance of ending above break-even | Conservative income | STOCK. Defined-risk cousin: put credit spread or call debit spread ranked the same way | - | 465-466 |
| Bear call credit spread (cash-settled) | Sell lower call, buy higher call | Mildly bearish | Defined only with European options; in American cash-settled options loss can exceed the width | Watch for short leg below parity; hedge at once if assigned | 496, 508-509 |
| Stock-put package instead of index puts | Buy puts on several stocks; optionally sell rich out-of-the-money index puts | Bearish when index puts are overpriced by skew | Long puts defined; the short index puts need MARGIN. Defined-risk form: index put debit spread | - | 507 |
| Portfolio hedge with futures | Short futures = adjusted capitalisation / (index x multiplier) | Holder turns bearish, wants to avoid selling stocks | STOCK + futures MARGIN | Roll when the next month is rich; expect tracking error | 519-522, 538 |
| Synthetic short index against stocks | Sell calls + buy puts, same strike | Same, when the option synthetic is richer than the future | STOCK; short calls margined naked | Use the strike whose calls are out-of-the-money | 522-524 |
| Disaster-insurance puts | Out-of-the-money index puts, number = adjusted capitalisation / (strike x 100) | Protect a portfolio against a collapse only | STOCK (the puts themselves are defined cost) | Roll up after a rally | 525 |
| Full put hedge | At- / in-the-money puts, number divided by abs(delta) | Wants no further loss now | STOCK | Adjust like a long straddle: roll up after a rally, sell some after a fall | 526-527 |
| Ratio write with index calls | Short calls = adjusted capitalisation / (strike x 100) / delta | Alternative hedge; he rates it inferior | STOCK + MARGIN | Buy calls on a rally; roll down on a fall | 527-528 |
| Index arbitrage | Long all index stocks, short rich futures (or the reverse) | Futures away from fair value by more than costs | Institutional; STOCK + MARGIN | Unwind at the settlement print, roll, or exit early when futures go cheap | 528-541 |
| Mini-index basket | A few top-weight stocks against futures or options | Cannot buy the whole index | STOCK + MARGIN; tracking error | Recalculate at least weekly | 546-554 |
| Tracking-error trade | Long a stock group, short futures sized by volatility | Expects the group to beat the market | STOCK + MARGIN | Exit on profit or change in the group's story; never start with mispriced futures against you | 555-557 |
| Dynamic portfolio insurance | Sell more futures as the market falls | 1980s method | STOCK + futures MARGIN. Failed in October 1987; replaced by buying puts | - | 543-544 |
| Inter-index futures spread | Long one index future, short another, ratio by price x volatility x multiplier | Futures gap differs from cash gap, or a relative view | MARGIN | Sliding-scale tables | 559-562, 608-610 |
| Inter-index long-option pair | Long in-the-money call on index A + long in-the-money put on index B | Same view, with a bonus if both indices move far | Defined (total debit). Fits in form (needs options on a second index or ETF) | Either leg can pay alone after a big move | 562-563 |
| Delta-weighted inter-index option pair | Near-the-money options, ratio includes deltas | Same; more leverage, more time value | Defined if both legs are bought | - | 564 |
| Volatility-differential spread | Sell options on the index with higher IV, buy on the other | Two indices that normally share an IV are 2+ points apart | Short leg on a different index: MARGIN | - | 565 |
| Structured note | Zero-coupon bond + index call in one listed security | Long-term index exposure with a floor | Issuer credit risk; not an options trade | Buy at a discount to cash value; beware adjustment factors and caps | 567-591 |
| Note + listed options | Sell SPX calls against the note, or roll the embedded strike with a vertical | Lock in gains on a note | Short calls margined naked: MARGIN | - | 591-596 |
| ETF options as a substitute | Options on SPY / QQQ / sector ETFs instead of the big index | Index option too expensive in dollars | Defined if bought. Fits | - | 598-599 |
| Discounting | Buy an in-the-money American index option below parity late, exercise | Arbitrageurs, minutes before the close | Unhedged market risk to the close | Hedge if hours remain | 600-601 |
| Futures conversion / reversal; box | Future + put - call at one strike; or bull call vertical + bear put vertical | Floor arbitrage for 0.05-0.10 | Riskless in theory; cash-settled boxes carry assignment risk if American. The conversion / reversal needs a futures position (futures MARGIN account): outside the owner's rules; the box alone is defined-risk | - | 601-603 |
| Inter-index put spread | Long put on index A, short put on index B | View on the gap between the indices | MARGIN (short put not covered by the same index) | Sliding-scale tables | 608-610 |
| Synthetic exit from a limit-locked future | Buy put + sell call at one strike | Long futures trapped at limit down | Becomes a conversion (margin for it is zero in the futures market). Needs a futures position and a futures account: outside the owner's rules | - | 640-641 |
| Put backspread | Sell 1 near-the-money put, buy several lower puts, delta-neutral (example 1 x 4 for a 15 credit) | Out-of-the-money puts cheap in IV terms; downtrend or volatile market | Defined: max loss at the long strike (35 points in the example). Fits in form | After a fall: sell some puts or buy futures to lock profit | 644-646, 651 |
| Call ratio spread | Buy calls, sell more higher calls (example 2 x 5 for a 4 1/2 debit) | Out-of-the-money calls dear; smooth, slow uptrend only | MARGIN (naked calls). Defined-risk form: 1 x 1 bull call spread, or buy back the extra calls further out | Buy futures or calls as it rallies; stop at the upside break-even; avoid big ratios | 646-651 |
| Put-call ratio timing | Go with the turn of the ratio's moving average | Contrary market timing | Depends on the vehicle; with a long option or debit spread it fits | Ignore when ratio and market rise together | 510-512 |

## Testable rules for SPY / SPX

| Rule precise enough to code | Fits the no-margin rule? (else nearest defined-risk version) | Matches something already tested? | Data needed |
|---|---|---|---|
| Reward / risk ranking (pp. 466-469): for each call with expiry beyond the hold, v_t = IV x sqrt(days/365); price it with Black-Scholes at p e^(+0.7 v_t) and p e^(-0.7 v_t) after the hold; buy the strike with the highest gain% / loss% | Yes (long option) | Related to the paper dip-buy calls (2-day RSI low, 1-5 day hold). He predicts this ranking picks in-the-money strikes, which matches "stock-replacement calls: steadier, lower return per dollar". Strike choice by this exact ranking: not tested | SPY chain quotes with IV (owner's Databento chain), dip-signal dates |
| Same ranking by percent gain only (aggressive list): expect at- or slightly out-of-the-money strikes (p. 467) | Yes | The tests found time decay eats half the directional gain; that cost is largest at these strikes. Not tested as a ranking | Same |
| Expected return screen (pp. 459-463): P(below q) = N(ln(q/p)/v_t) in 0.10 steps; take a vertical only if sum(P x payoff at bid/ask) > 0 | Yes (debit or covered credit spread) | With probabilities from the option's own IV the answer is about zero before costs and negative after (my reasoning); the tests found narrow same-day debit spreads worse than the single option. Version with probabilities from 10/20/50-day historical volatility: not tested | Chain quotes; daily closes for historical volatility |
| IV rich / cheap filter (pp. 453, 458): composite IV percentile over a look-back, and composite IV minus 20-day historical volatility; buy options only below a percentile, prefer spreads above it | Yes | Partly contradicts what worked: dip-buy calls were best when VIX >= 30 (IV high). Worth testing as a strike / structure switch, not an entry filter | Daily composite IV history (or VIX), closes |
| Skew factor (pp. 457-458): stdev of strike IVs / composite IV, daily percentile; when high, trade the vertical that buys the low-IV strike and sells the high-IV strike | Yes as a 1 x 1 vertical | On dip days spreads earned less than plain calls; skew-conditioned version not tested | Per-strike IV by expiry |
| Backspread on skew (pp. 644-646), transposed to the index (index skew is the reverse of his soybean case): sell 1 at-the-money call, buy n out-of-the-money calls delta-neutral when upside IV is low | Yes (longs exceed shorts; loss capped at the long strike) | Long-volatility structure: same-day long volatility (straddles, long butterflies) lost at every hour 2016-2023. Multi-day version not tested; transposition is mine, not McMillan's | Chain quotes, deltas |
| Call ratio spread (pp. 646-648) | No - naked calls. Use 1 x 1 bull call spread or a broken-wing call butterfly | Credit / butterfly selling same-day and next-day: negative to flat after costs | Chain quotes |
| Put-call ratio turn (pp. 510-512): 10-, 20- or 50-day average of the equity-only ratio; buy signal the day the average turns down from a local high (only if the market fell while it rose); sell signal on a turn up from a local low; ignore when ratio and SPX rose together | Yes if expressed with a long call / put or debit spread | Not among the tests listed (those were intraday signals). A multi-day sentiment signal could be checked against the dip-buy dates | Daily CBOE put and call volumes (equity-only, index, total); for the weighted ratio, volume x price per option |
| Morning-after rule (p. 509): after a down day of X% or more, do not buy puts in the first minutes; compare put IV and cost at 9:30-9:35 with 10:00 and later | Yes (it restricts long-put entries) | Not tested directly. Consistent in spirit with the finding that buying calls on multi-day dips works on paper; says nothing about calls | 1-minute SPY / SPX option quotes around the open; daily returns |
| A.M.-settlement gap (pp. 501, 539): distribution of (settlement value - Thursday close) and (settlement value - Friday's first index print); risk rule: close standard third-Friday SPX positions by Thursday's close unless the spread width covers the tail | Yes (risk rule) | Not tested | History of SPX opening settlement values, SPX closes |
| Expiration imbalance (pp. 545-546): if SPX rose over the prior ~20 trading days (expiring in-the-money calls far exceed puts) expect buying into the monthly settlement; if it fell, selling. Sign of prior-month return -> direction of Thursday close to Friday settlement | Yes via a long option or debit spread held into settlement - but the settlement risk is the trade | Not tested. He says the clue has weakened; daily expiries dilute it further (my view) | Open interest by strike for expiring index options, settlement values |
| Futures premium impulse (pp. 541-542): when (ES - fair value) exceeds a threshold, SPX moves up over the next minutes; when it is below by a threshold, down | Yes via long options, but horizon is minutes | Minute-data direction models and same-day signals showed no usable edge on 0DTE options; expect the same | ES and SPX minute data, rates, dividend schedule |
| Implied forward and dividend (pp. 518, 605-606, 639): forward = strike + call - put at the nearest strike; use it as the underlying for IV and delta; flag quotes where call change - put change differs from the forward's change (p. 634) | Data hygiene, not a trade | Supports every option test (stale index prints at the open distort 0DTE IV) | Chain quotes |
| European deep-put discount (pp. 494, 606): expected mark of a deep in-the-money SPX put = intrinsic - strike x r x t x abs(delta) | Yes (valuation rule for long puts and put spreads) | Not tested; small at short maturities | SPX chain, rates |
| Assignment flag for SPY (American) spreads (pp. 477, 495, 508): close or roll when the short leg's time value <= 0.10 or its bid is below parity | Yes (risk rule) | Not tested | SPY chain quotes, ex-dividend dates |
| Profit-take test (p. 480): close when open profit > probability-weighted profit of holding (next 30 days or to expiry, grid -1.5 to +1.5 SD) | Yes | Not tested; compare with the fixed 1-5 day exits of the dip-buy rule | Chain quotes, model |
| Preset review points (p. 476): re-balance a spread only when the underlying reaches levels fixed at entry (his example +/-10%) rather than continuously | Yes | Not tested | Underlying prices |
| Debit spread before expiry (p. 587): a vertical's value with time left stays well below its width unless the underlying is far through the short strike; measure value / width against days left and moneyness to set realistic targets | Yes | Consistent with "spreads earn less than the single option on the same days" | Chain quotes |
| Inter-index long-option pair (pp. 562-563): long in-the-money SPY call + long in-the-money put on another index ETF (or the reverse), sized by price x volatility | Yes (two long options) - but leaves SPY / SPX only | Not tested | Chains for both ETFs |

## Cautions

**Dated material**
- Margin percentages for naked index options (15% / 10%, 20% / 15%) (pp. 496-497), futures margin examples, and
  "customer margin" against SPAN (pp. 625-630): check current rules. None applies to a no-margin account.
- Circuit breakers are described twice, as rough 10% / 20% halts (p. 502) and as the 2011 Dow-based 10 / 20 / 30%
  rules with S&P futures limits of 5 / 10 / 20 / 30% (pp. 542-543). These have since been replaced (my general
  knowledge, not from the book: market-wide halts are now keyed to S&P 500 declines of 7%, 13% and 20%; verify).
- Commissions (3 cents a share, $10-$30 a futures round turn, commissions on exercise), tick sizes (S&P future given
  as both 0.25 and 0.10), trading hours, the remark that futures-option bid / ask quotes are hard to get, the gold
  strike table ("gold has never traded above $1,000"), and the advice on programming languages are all old.
- Interest-rate examples use 6-10%. Carry effects (futures premium, European put discount, conversion carry) scale
  with the rate and with time; at a few days to expiry they are cents.
- The index chapters are written around monthly expirations, the third Friday, a.m. settlement and the OEX. These
  chapters say nothing about weekly or daily expirations. From general knowledge, not from these pages (verify with the
  exchange): the daily and weekly SPX series are p.m.-settled on the closing index value, European and cash-settled;
  the standard third-Friday SPX series is still a.m.-settled; SPY options are American, settle in shares, and SPY
  pays a quarterly dividend.
- Internal cross-references to "Chapter 36 on advanced concepts" (pp. 642, 648) use old numbering; in this edition
  that material (gamma, skew) is Chapter 40, covered in part 4.
- 260 trading days a year is his convention; 252 is the usual figure now.

**What does not carry over to daily-expiry SPY / SPX options**
- His early-assignment warning (p. 496) is about American CASH-settled options (OEX). SPX cannot be assigned early. SPY
  can, and there the result is a share position (long or short 100 SPY per contract) that a small no-margin account
  cannot carry - a different and, for this owner, larger problem than the one he describes. Short SPY calls are most
  at risk just before the ex-dividend date; in-the-money short legs can also be exercised after the close on expiry
  day (general knowledge; not in these chapters).
- The a.m.-settlement mechanics (pp. 501, 539) apply only to the standard third-Friday SPX series, not to the daily series.
- The expiration-pressure clue from OEX open interest (pp. 545-546) dates from when OEX was the main index option and
  expiry was monthly. He already calls it weakened; with expirations every day the positioning is spread out.
- Index arbitrage and program-trading descriptions (pp. 528-543) describe a 1980s-2000s market; the direction of the
  logic is still right, the sizes and speeds are not.
- Black-Scholes with a single volatility, close-to-close historical volatility and end-of-period probabilities
  (ch. 28) were built for options with weeks or months to run. At hours to expiry the inputs (time in years, intraday
  volatility pattern, jumps at data releases) dominate the answer; treat same-day model values as rough.
- The commodity skew of ch. 34 (cheap out-of-the-money puts, dear out-of-the-money calls) is the reverse of the S&P
  index pattern he himself mentions on p. 507 (dear index puts). Do not copy "put backspread / call ratio spread" to
  SPX as written; the principle (buy low IV, sell high IV, keep ratios small) is what transfers.

**Weak evidence**
- Nearly every example is constructed (XYZ, ZYX, UVX with round numbers). Real-price material is limited to: the crude
  oil settlement table (p. 633), two structured notes (SIS, JEM; pp. 574-579), 1987 / 1997 / 2008 market events, and
  the 2011 circuit-breaker levels.
- No performance record is given for: the put-call ratio signals (pp. 510-512), the expiration clue (pp. 545-546), the
  skew spreads (pp. 642-653), expected-return ranking (pp. 458-464), or the claim that index naked writing is attractive (p. 507).
  These are a practitioner's reasoning, not tested results.
- The expected-return method is circular if the probabilities come from the same implied volatility that prices the
  options: fair-priced options then show zero edge before costs. Any positive figure comes from the user's own
  probability estimate (p. 460 shows how sensitive it is). My judgment.
- His view that selling premium on an index is mathematically / statistically attractive (pp. 507, 527; my
  paraphrase, not his words) is not supported by the owner's own tests
  in defined-risk form: same-day $2 iron butterflies were negative to break-even after the spread, and next-day iron
  butterflies were flat at mid and -$13 each after costs (0 of 12 months positive).
- Long-volatility structures (backspreads, the inter-index long-option pair) depend on large moves; the owner's tests
  found buying same-day volatility lost at every hour of the day (SPY 2016-2023).
- His own warning applies to all the ch. 28 analysis: projections assume volatility stays the same, and it does not (p. 473).

**Scan problems in this range (numbers not guessed)**
- Black-Scholes and normal-approximation formulas (pp. 448-449): exponents and signs garbled; restored from the
  standard forms and checked against his worked example.
- Distance-weighting formula (p. 454) and Tables 28-1 to 28-4, 28-7: partly garbled; the composite result 29.8% is clear.
- The size of a "deep discount" on in-the-money index options (p. 494): fraction unreadable.
- Option prices in the futures-versus-options hedging table (p. 523) and the 180-strike prices: unreadable; only the
  conclusions (future 0.15 under fair value, option synthetic 0.50 over) are clear.
- Inter-index option-ratio example (p. 564): one volatility and the arithmetic line unreadable; result "nearly 7" is clear.
- European put carry formula (p. 606): unreadable.
- Soybean option table (pp. 642-643): fractions partly lost; prices used above (550 put 3 1/4, 600 put 28, 600 call 11,
  650 call 3 1/2, 575 call 19 1/2, 675 call 2 1/4) are confirmed by the worked spreads. The 550 put's theoretical
  value is unreadable.
- SPAN tables (pp. 627-629): column alignment lost; the three requirement figures ($10,000, $3,990, $6,620) are clear.
- Yen contract size (pp. 631): shown as both 62,500 and 125,000.
- All figures (28-1, 32-1 to 32-5, 34-1 to 34-3) are missing; only their captions and the surrounding text were read.
