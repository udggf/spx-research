# McMillan, "Options as a Strategic Investment" - notes, part 2

**Covers:** Chapters 12-26 in full (printed pages 209-411) and the first part of Chapter 27 (pages 412-425):
the last three call-spread chapters of Part II (12 ratio calendar, 13 reverse spreads, 14 diagonals), all of Part III
"Put Option Strategies" (15-25), and from Part IV chapter 26 (options + Treasury bills) and the start of 27 (arbitrage).
**Not read:** the rest of Chapter 27, pages 425-446 (text lines about 21,925-23,000): the remaining conversion / reversal
risks, the "interest play", box spreads, equivalence arbitrage, risk arbitrage with options, pairs trading and
facilitation. The assigned share ended at line 21,900 and the chapter runs about 1,100 lines past it.
Source: machine-read scan, text lines 11,575-21,925 of `books_text/mcmillan_oasi.txt`. Prose read well; most tables
are garbled, and fractions (1/2, 1/4, 3/4) are often lost. Where a number could not be read it is said so.
Page numbers are the book's printed pages ("p. 219").

Reader of these notes: a no-margin trader of SPY / SPX options (long options and defined-risk spreads only, no stock).
Every strategy below is tagged **[OK]** (defined risk, premium paid or spread collateral only), **[MARGIN]** (naked short
options) or **[STOCK]** (needs a stock position), with the nearest defined-risk form where one exists.

## Key rules and facts

1. Put bear spread (debit): risk = debit; maximum profit = strike difference - debit; break-even = higher strike - debit.
   He prefers it to the call bear spread: it widens faster on a quick fall (pp. 317-319).
2. Put bull spread (credit): maximum profit = credit; risk = collateral = strike difference - credit; break-even = higher
   strike - credit. A credit spread saves no real buying power against the matching debit spread (pp. 319-320).
3. Call backspread (sell 1 lower-strike call, buy 2 or more higher-strike calls): open only for a credit; maximum loss
   = strike difference - credit, at the long strike; ratio = short delta / long delta (pp. 219-222).
4. Butterfly: enter only if maximum profit is at least 3 times (better 4 times) the maximum risk and the underlying is
   range-bound. "Not an overly attractive strategy" (p. 325).
5. Iron condor: maximum loss = wider wing - credit; short strikes at 1 standard deviation or more; commit only one-third
   to one-half of the capital set aside for it; a volatility rise hurts twice. He thinks better strategies exist (pp. 326-328).
6. A break-even price at expiry is a losing price before expiry: the options still hold time value (pp. 212, 294-295).
7. Chance of finishing beyond a price is much smaller than the chance of touching it on the way (his illustration:
   30% against perhaps 80%) (p. 272).
8. Long straddle: buy on a volatile underlying when premiums are low; rank candidates over a 60- or 90-day holding
   horizon (p. 271; he fixes no expiry, and his example holds "three months or so", p. 273); never take small profits on
   one leg; when the price reaches the next strike, roll the losing leg to that strike (pp. 269-274).
9. Out-of-the-money strangles have a large chance of total loss; the in-the-money strangle risks only its time value (pp. 275-277).
10. Long puts: prefer in-the-money unless a very large fall is expected; no more than 15% of risk capital in put buying;
    buy the longer expiry when it costs little more (pp. 243-245).
11. In-the-money puts lose time value fast; out-of-the-money puts hold it. A put that goes from out of to in the money
    gains more slowly than a call would (pp. 233, 240, 244).
12. Five tactics for a profitable long option: liquidate, hold, roll to the next strike with the original cost taken
    out, sell the next strike against it (spread), buy the opposite option. The spread is never the worst; a trailing
    stop "might be the best tactic of all" (pp. 247-251).
13. A losing long put can be turned into a bear spread (sell 2, buy 1 at the next higher strike) only for even money or
    a small debit; it lifts the break-even (42 to 47 in the example) and caps the profit (pp. 252-253).
14. Short straddles (naked as he sells them: **[MARGIN]**): "the risk must be limited regardless of the cost". Wings bought at the outset are cheaper and cover
    gaps (pp. 299-300). The fully protected straddle is the iron butterfly (p. 325).
15. Selling short-dated, fractionally priced out-of-the-money strangles (naked, **[MARGIN]**) "is a poor strategy and
    should be avoided" (p. 303).
16. When options are expensive and the view is strongly bullish: buy the call and sell an out-of-the-money put credit
    spread (stock 100: long 100 call at 10, short 90 / long 80 put spread for 3; better than the lone call above 87;
    risk 17) (pp. 328-330).
17. Parity check: call spread + put spread at the same strikes = strike difference. To exit a deep in-the-money
    vertical with wide markets, buy the cheap opposite option at the short strike and hold to expiry (pp. 332-334).
18. Calendar combination (out-of-the-money call calendar + put calendar): volatile underlying, price midway between
    strikes 10 or more points apart, 2-3 months to near expiry, near pair worth over half the far pair (pp. 343-344).
    Around an event, place the calendars one near-term straddle price away on each side (p. 336).
19. Diagonal butterfly (sell near straddle, buy longer-dated wings): straddle at least 1.5 times the cost of the wings;
    risk before near expiry (adjacent strike gap - credit) must be less than the credit (p. 345).
20. Index put ratio spread on three strikes (buy 125, sell 121, sell 116 for a 0.25 credit): maximum profit 4.25
    between the lower strikes, break-even 111.75; the aim is to enter for a credit and exit later for another credit
    (my wording, not a quote). Needs margin as written (pp. 351-353).
21. A diagonal is a neutral trade at the short strike, not a bull trade: if the debit exceeds the strike difference it
    loses on a large rise (pp. 396-398). In general diagonalizing helps on a fall and costs on a rise (p. 223).
22. Sell short-dated options and own longer-dated ones: decay is fastest at the end of an option's life (p. 228).
    The in-the-money delta-neutral calendar (buy 8, sell 7) has no naked options (p. 215).
23. Long-dated options: buy when rates and implied volatility are low; roll an at-the-money call when 6 months remain,
    an out-of-the-money one when 1 year remains (pp. 366, 375).
24. Deltas: put delta = call delta - 1 (approx.); at-the-money call about 0.50 very short-term, 0.55-0.60 a few months,
    0.70 at two years; a 2-year at-the-money put only -0.30 (pp. 245, 305, 377-380).
25. T-bill / option plan: annualized risk = share of assets in options x 360 / holding days, counting each purchase as
    a possible 100% loss; hold it to 10% a year, never above 20%; rebalance each period (pp. 403-409).

## Chapter notes

### Chapter 12 - Combining calendar and ratio spreads (pp. 209-216)

**Ratio calendar spread [MARGIN]** (pp. 209-214)
- Construction: sell more near-term out-of-the-money calls than the longer-term calls bought, same strike.
  Example: stock 45; buy 1 July 50 call at 1.50, sell 2 April 50 calls at 1 = 0.50 credit (p. 210).
- Idea: raise the win rate of the bullish (out-of-the-money) calendar. If the stock stays under the strike until the near
  calls expire, the long call is "owned free"; a later rally then gives large profit. Stock never above 50: keep the credit.
- Risk: a fast rally above the strike before near-term expiry; one call is naked, loss is open-ended.
- Collateral rule (p. 210-211): set aside the naked-call requirement as if the stock were already at the planned
  defensive point (example: 20% of 53 + call premium 3.50 - credit = $1,360). Old stock-option margin formula; dated.
- Selection rules (p. 212): (1) stock volatile enough to pass the strike after the near month expires; (2) strike not so
  far away that it cannot be reached; (3) always open for a credit after commissions; (4) reject if the credit needs more
  than 3 short calls per long call.
- Break-even is "dynamic": it rises as time passes. Example table (p. 213, partly garbled): about 45 at 90 days left,
  48 at 60 days, 51 at 30 days, 53 at near-term expiry. Work it out with a pricing model before entry.
- Follow-up (p. 213): close the whole spread if the stock breaks technical resistance or passes the eventual break-even
  at near-term expiry (53 in the example). If much time has passed and the stock reaches the strike, take the small profit.
- His claim (p. 213-214): high chance of a small profit, small chance of a small loss (if defended), small chance of a
  large profit, so "positive expected return". He says the table is "not mathematically definitive": an argument, not a test.
- Nearest defined-risk form: the 1:1 out-of-the-money call calendar (debit = maximum loss), or the in-the-money
  delta-neutral calendar below.

**Delta-neutral calendar spreads** (pp. 214-216)
- Ratio = delta of long call / delta of short call (same rule as any ratio spread) (p. 214).
- Out-of-the-money: stock 45, July 50 delta 0.25, April 50 delta 0.15: ratio 1.667, sell 5 buy 3. Naked calls. **[MARGIN]**
- In-the-money **[OK]** (p. 215): stock 49, April 45 delta 0.8, July 45 delta 0.7: ratio 0.875, sell 7 buy 8. No naked
  calls; extra long call. Profits on a gap up, profits if the stock sits; worst case is a sharp fall, loss limited to the
  debit. Note: for in-the-money calls the nearer month has the higher delta.
- Follow-up (pp. 215-216): keep the delta ratio neutral, which can mean switching from one type to the other as the stock
  crosses the strike. He says this is only practical for large positions (500 x 300); a small one (5 x 3) should use the
  close-at-break-even rule instead.

### Chapter 13 - Reverse spreads (pp. 217-222)

**Reverse calendar spread [MARGIN]** (pp. 217-219)
- Sell the longer-term call, buy the nearer-term call, same strike. Example: sell Dec 80 at 12, buy July 80 at 7,
  5 credit, stock 80.
- Makes money if (1) the stock moves far from the strike either way, or (2) implied volatility falls. In the example the
  graph showed profit above 98 or below 70 at near expiry with volatility unchanged (p. 218).
- Use when implied volatility is high and the stock tends to move.
- Margin: for stock and index options the short longer-term call is treated as naked (p. 218). Not usable without margin.
  No defined-risk equivalent with the same shape; the closest long-volatility-of-price, short-implied-volatility
  structure without margin is the backspread below (my note).

**Reverse ratio call spread = call backspread [OK - spread collateral only]** (pp. 219-222)
- Construction: sell 1 call at a lower strike, buy more calls at a higher strike, same expiry.
  Example: stock 43; sell 1 July 40 at 4, buy 2 July 45 at 1: 2 credit.
- Rule: open for a credit; if it cannot be done for a credit it is "usually not attractive" (p. 220).
- At expiry: below the lower strike, profit = credit ($200). Maximum loss at the long strike = strike difference - credit
  = 5 - 2 = 3 ($300). Upside break-even 48; downside break-even 42. Unlimited profit above (p. 220).
- Collateral = the embedded bear spread: strike difference x 100 less the credit ($500 - $200 = $300); it never grows (p. 221).
- Delta-neutral ratio = delta of the short call / delta of the long call: 0.80 / 0.35 = 2.29, so sell 5 buy 11. He would
  lean to slightly more long calls, since the big profits are on the upside (pp. 221-222).
- Follow-up: little needed (risk is limited); watch for early exercise of the short in-the-money call (not an issue for
  European SPX); take profit by closing if the stock rallies before expiry (p. 222).
- Use on volatile stocks. Better still with longer-dated long calls (Chapter 14).

### Chapter 14 - Diagonalizing a spread (pp. 223-228)

- Definition: different strikes and different expiries; the long side expires later (this is what keeps it a "spread"
  for margin) (p. 223).
- General effect: a diagonal is slightly more bearish at near-term expiry than the same-month spread: it keeps value on
  a fall, but earns less on a big rise because the long option cost more (p. 223).

**Diagonal bull spread [OK]** (pp. 223-226)
- Buy the longer-term lower-strike call, sell the near-term higher-strike call. Example (stock 32): vertical = buy April 30
  / sell April 35 for 2; diagonal = buy July 30 at 4 / sell April 35 at 1 for 3.
- At April expiry the diagonal loses less than the vertical between about 27 and 32, earns less above 35 (about 2 points
  against 3), and its best result is with the stock near the short strike (spread can exceed 5) (pp. 224-225).
- Follow-up at near expiry (p. 225): stock between the strikes: sell the next month's 35 call against the long call
  (now a normal bull spread, total cost 2 against 2.50 originally); above 35: close for the profit; below 30: close the
  long call or keep it outright.

**Diagonal bear spread / "owning a call for free" [OK - spread collateral]** (pp. 226-227)
- Sell near-term in-the-money call, buy longer-term higher-strike call for a credit. Example: stock 32, sell April 30
  at 3, buy July 35 at 1.50: 1.50 credit. Maximum loss if the stock runs far up = 5 - 1.50 = 3.50.
- If the short call can be bought back for 1.50 or less (stock at or under 31.50 at April expiry) the July 35 call is free.

**Diagonal backspread [OK - spread collateral]** (p. 227)
- Sell 1 near-term lower-strike call, buy 2 or more longer-term higher-strike calls for even money (sell April 30 at 3,
  buy 2 July 35 at 1.50). Worst case: stock up only slightly at near expiry (both sides lose; loss limited).
  He says professionals favour it.
- Rule of thumb (p. 228): sell short-dated options (fastest decay) and buy longer-dated ones (slow decay in the first
  three months of life). Any spread, even a butterfly, can be diagonalized.

### Chapter 15 - Put option basics (pp. 231-240)

- In-the-money put: stock below strike. Time value of an in-the-money put = put price + stock price - strike (p. 232).
  In-the-money call: time value = call price + strike - stock price.
- Time value is largest with the stock at the strike, for puts and calls (p. 232-233).
- With the stock at the strike the call usually costs more than the put (example 5 against 4), unless the dividend is
  large; cause is the cost of carry (pp. 233, 240).
- An in-the-money put loses its time value faster than an in-the-money call; an out-of-the-money put holds time value
  better than an out-of-the-money call (pp. 233, 240). Example: put 7 points in the money has no time value left; call
  7 points in the money still has 2.
- Dividends raise put prices. A 6-month at-the-money put on a $25 stock paying $1 over the period is worth at least $1.
  Before the ex-date an in-the-money put's time value should be at least the dividend (pp. 234-236).
- Assignment (pp. 237-238): a short put is at risk once its time value is gone. Near a dividend, expect assignment the day
  after the ex-date if the put's time value is less than the dividend. (American-style stock / SPY options only; SPX is
  European and cash-settled.)
- Position limits quoted (13,500 to 75,000 contracts, p. 238): dated, irrelevant to a small account.
- Conversion (long stock + long put + short call, same strike) and reversal (the opposite) are riskless arbitrage
  positions that tie put and call prices together (pp. 239-240). Detail in Chapter 27.

### Chapter 16 - Put option buying (pp. 241-255)

**Long put [OK]**
- Limited loss (premium), large percentage gain on a fall; against a short sale it needs no margin, pays no dividends
  and cannot lose more than the premium (pp. 241-243). Example: stock 50, July 50 put at 5; break-even 45.
- Sizing rule: no more than 15% of risk capital in speculative put buying (p. 243).
- Which put (pp. 243-245):
  - Out-of-the-money: bigger percentage gain on a large fall, total loss on a moderate one. Example (stock 49, July 45
    put 1, July 50 put 3): at 40 the 45 put makes 400%, the 50 put 233%; at 45 the 45 put loses 100%, the 50 put makes 2.
  - Before expiry an out-of-the-money put gains slowly as it goes in the money (stock 49 to 44: the 45 put only goes
    from 1 to about 2 or 2.5), because in-the-money puts shed time value fast.
  - Rule: for speculation prefer in-the-money puts unless a very large fall is expected (p. 244).
  - Rule: if the longer-dated in-the-money put costs little more (April 4, July 4.50, October 5 with stock 46), buy the
    longer one: it loses less if the stock bounces (p. 245).
- Put delta: about call delta - 1 (not exact for deep in-the-money puts); ranges 0 to -1 and reaches -1 soon after the
  stock passes below the strike (pp. 245-246).
- Ranking purchases (p. 246): (1) let each stock fall by an amount set by its own volatility over a fixed holding period
  (30, 60 or 90 days); (2) estimate the put price after that move; (3) rank by reward (aggressive list); (4) estimate the
  loss if the stock instead rises by its volatility and rank by reward / risk (conservative list). Reject any ranking that
  uses a fixed percentage move for every stock, or that assumes holding to expiry.
- Do not exercise just to close: sell the option (commission argument, p. 247; for SPX there is nothing to exercise early).

**Five tactics for a put with a profit** (pp. 247-251). Example: bought October 50 put at 2 (stock 52); stock now 45, put 6,
October 45 put 2, October 45 call 3.
1. Liquidate: bank 4. Never the best on a further fall, safest.
2. Do nothing: only tactic that can end in a loss.
3. "Roll down": sell the put for 6, pocket the 2 originally paid, buy 2 October 45 puts at 2. No risk left; best if the
   stock keeps falling hard.
4. "Spread": sell the October 45 put at 2 against the long 50 put. Cost now zero, worth 5 below 45. Best if the stock
   stalls near 45. Never the worst of the five (Table 16-4).
5. "Combine": buy the October 45 call at 3. Put + call cost 5 and are worth at least 5 at expiry anywhere; more outside
   45-50. Best if the stock reverses sharply up or keeps falling.
- His comment (p. 251): every partial profit-taking step is a small bullish act that hurts if the fall continues; a
  trailing stop above the falling price "might be the best tactic of all" because it lets profits run. For puts the
  spread tactic is less attractive than for calls because the out-of-the-money put brings in less premium.

**Loss-limiting: "rolling up" into a bear spread [OK]** (pp. 252-254)
- Holder of a losing put sells 2 of that put and buys 1 put at the next higher strike, for even money or a small debit.
  Example: bought October 45 put at 3 (stock 45); stock 48, the 45 put is 1.50, the 50 put is 3: sell 2 x 45, buy 1 x 50.
  Result: long 50 / short 45 put spread, risk still 3, break-even raised from 42 to 47, maximum profit cut to 2.
- Rule: only do it for a small debit or, better, zero (p. 253).
- The alternative (sell a nearer-month put against the long put, a calendar) is worse: it can lose even if the stock
  falls back (p. 254).

**Equivalent positions** (p. 255): two positions are equivalent when their profit graphs have the same shape. Long put =
short stock + long call.

### Chapter 17 - Put buying with stock ownership (pp. 256-266) - all **[STOCK]**

- **Protective put (stock + put = synthetic long call)**. Stock 52, October 50 put at 2: maximum loss 4, break-even 54
  (p. 256-257). No-stock form: simply buy the call (he says the two are equivalent, p. 259).
- Which put (pp. 258-260): deep out-of-the-money = "disaster insurance" only (stock 40, 35 put at 0.50: maximum loss
  5.50); deep in-the-money = too conservative (45 put at 5.50: maximum loss 0.50 but needs +5.50 to profit).
  Rule: buy a slightly out-of-the-money put; this mirrors Chapter 3's finding that the slightly in-the-money call has the
  best risk / reward.
- **Collar** (stock + long out-of-the-money put + short out-of-the-money call) (pp. 260-263). Example: stock 39, sell
  October 40 call at 3, buy October 35 put at 0.50: maximum profit 3.50, break-even 36.50, maximum loss 1.50.
  He says the put probably lowers long-run return slightly (it pays off only in the rare heavy fall) but removes the
  need to roll down. Equivalent to a bull spread: **[OK]** form = call (or put) bull spread with the rest of the money in
  cash / T-bills (p. 263).
- No-cost collars with long-dated options (pp. 263-264): Table 17-3, at 2.5 years the call strike whose premium pays for
  an at-the-money put is about 30% out of the money at 30% volatility, 35% at 40%, 40% at 50%, 50% at 70%, 70% at 100%.
  1999 Cisco anecdote: 3-year 130 put cost about the same as the 3-year 200 call (stock 130, volatility 50%).
- Partial collar (p. 264-265): buy puts on all shares, sell fewer calls at a lower strike.
- Adjusting (p. 266): after a sharp fall sell the put (if the fall looks done), or roll the put (or both legs) down for a
  credit, or sell lower puts against it. After a sharp rise there is "no convenient exit": covering the calls costs a
  large debit. Do not write calls on stock you will not sell: in effect they are naked.
- Tax paragraph on holding periods (p. 260): US tax law of the time; dated.

### Chapter 18 - Buying puts together with calls (pp. 267-277) - all **[OK]** (premium paid in full)

**Locking in a call profit by buying a put** (pp. 267-268): bought October 50 call at 3; stock now 58, call 9; buy October
60 put at 4. Total cost 7; the pair is worth at least 10 at expiry (strike gap), so 3 is locked in with more possible
either side. Cannot be set up as an opening position; it only exists because the call already had a profit.

**Straddle purchase** (pp. 268-274)
- Buy a call and a put, same strike and expiry. Example: stock 50, call 3, put 2: cost 5, break-evens 45 and 55,
  maximum loss 5 only if the stock finishes exactly at 50.
- When: a volatile stock, and "particularly attractive when option premiums are low" (p. 269).
- He says losses are frequent when held to expiry but a total loss is rare (p. 269).
- Selection (p. 271): let the stock move up or down by an amount set by its volatility over 60 or 90 days; price the
  straddle at each point; rank by expected gain. Example: 25% chance above 54 (straddle 6.50), 25% chance below 46
  (straddle 5.50): average 6 against a cost of 5 = "20% profit". My note: that average ignores the other 50% of
  outcomes, so it is a ranking device, not an expected return.
- Probability point (p. 272): chance of being beyond a price at the end of the period (example 30%) is far lower than
  the chance of touching it at some time during the period (he says "perhaps as high as 80%"). Illustration, not data.
- Follow-up rules (pp. 272-274):
  - Do not take small profits on one leg; the strategy depends on the occasional large winner.
  - Do not "trade against the straddle" (sell the winning call and buy a second put): it caps profit in the direction
    the stock is moving.
  - Recommended: when the stock reaches the next strike up, roll the put up (sell the old put, buy the put at the next
    higher strike); on a fall roll the call down. Example: January 40 straddle bought for 6; stock 45; sell 40 put at 1,
    buy 45 put at 3. New cost 8, worth at least 5 at expiry, so maximum loss falls from 6 to 3 and both sides stay open.
- Equivalents: short stock + 2 long calls, or long stock + 2 long puts (both **[STOCK]**); the straddle is the better form
  (p. 270).
- Matches a test already run here: buying same-day SPY straddles lost at every hour of the day (2016-2023). His case is
  for multi-month straddles on volatile stocks bought when premiums are low (60 or 90 days is his ranking horizon, not a
  stated expiry); it does not carry to 0DTE.

**Strangle purchase** (pp. 274-277)
- Out-of-the-money put + out-of-the-money call. Example: stock 47, January 45 put 2, January 50 call 2: cost 4,
  break-evens 41 and 54; the full loss occurs anywhere between the strikes.
- In-the-money strangle (January 45 call at 4 + January 50 put at 4 = 8): always worth at least 5, so maximum loss 3;
  he calls it often the "superior" form for a buyer: lower percentage risk, lower percentage profit (p. 276).
- Warning (p. 277): cheap out-of-the-money strangles have a large chance of total loss; do not put a large share of
  funds in them. Rolling the losing leg toward the stock is possible but may cost too much: judge case by case.

### Chapter 19 - The sale of a put (pp. 278-287)

**Uncovered (naked) put sale [MARGIN]** (pp. 278-286)
- Sell a put; maximum profit = premium; break-even = strike - premium; loss grows to the downside (stock to zero).
  Example: stock 50, 6-month 50 put at 4: break-even 46.
- Collateral then: 20% of stock price + put premium - out-of-the-money amount, minimum 10% of strike + premium (p. 278-279).
  Dated formula. "Cash-based" version: deposit the full strike (p. 280-281): for SPY that is about the whole price of 100
  shares, far beyond a $5,000 account.
- Equivalent to a covered call write. Out-of-the-money put = conservative (like an in-the-money covered write);
  in-the-money put = aggressive (pp. 279-280).
- Follow-up (p. 281): simplest is to close at a small loss if the stock drops (in-the-money puts shed time value, so the
  loss is often small: 4 to about 5.50-6 with the stock down 5). Rolling down or forward has no special merit: after
  closing, compare all available put writes afresh.
- Return calculation (pp. 282-283): set aside collateral as if the stock were at the planned exit price (example exit 43:
  $1,560 a put); return = net premium / (collateral - premium) = $1,925 / $5,875 = 32.8% for 5 puts.
- Screens (p. 284): reject puts with less than 5% downside protection or a return-if-unchanged under 5%; on the
  "most protection" list require at least 12% annualized.
- "Buying stock below its market price" (p. 285): sell a put instead of placing a low limit order. **[STOCK intent]**
- His caution (p. 286): do not leverage the account in naked puts however good the stock; named collapses (IBM 1991,
  Procter & Gamble 1999, Xerox 1999) are anecdotes.
- Nearest defined-risk form: the put credit spread (bull spread with puts, Chapter 22).

**Covered put sale (short stock + short put) [STOCK + MARGIN]** (p. 286): equivalent to a naked call; he calls it inferior.
**Ratio put write (short stock + 2 short puts) [STOCK + MARGIN]** (pp. 286-287): "not a viable" strategy.

### Chapter 20 - The sale of a straddle (pp. 288-306)

**Covered straddle write (stock + short call + short put) [STOCK + MARGIN]** (pp. 288-291)
- Equivalent to a 200-share covered write or to two naked puts. Example: stock 51, sell January 50 call at 5 and put at 4.
- Maximum profit = straddle premium + strike - stock price (= 8). Break-even = (stock price + strike - straddle
  premium) / 2 (= 46). Loses twice as fast as a covered write below break-even (p. 289-290).
- Follow-up: roll the whole straddle as one would roll a covered call. Variant: sell an out-of-the-money put instead.

**Uncovered straddle write [MARGIN]** (pp. 291-300)
- Sell call + put, same strike. Example: stock 45, call 4, put 3: credit 7, break-evens 38 and 52, maximum profit 7 at 45.
  Equivalent to a ratio call write. Requirement then: 20% of stock + the in-the-money option's premium.
- Selection (pp. 293-294): rank by index = straddle time value / (stock price x volatility), annualized. Screens:
  drop cases where either option is under about 1/2 point (figure garbled; "or even 1 point"), where the in-the-money
  time value is small, where the straddle is under 10% of the stock price, or with less than 30 days left. Prefer
  technical support at or above the lower break-even and resistance at or below the upper.
- Risk is greater on the upside: in a fast rally call time value does not shrink, while in-the-money puts lose theirs (p. 294).
- Follow-up choices, in his order (pp. 294-298):
  1. Buy the straddle back at a break-even price. Flaw: early in its life the straddle still holds much time value
     (stock 45 to 52: call 9, put 1.50, so about 10.50 to close a 7 credit). Works only near expiry.
  2. Buy back only the in-the-money option when its price equals the original straddle credit (or 1 point less, to keep a
     1-point profit); price-triggered, so it adapts to time left. Leaves a naked option and frees little collateral.
  3. Rolling up or down: little to gain; better to look for a new straddle elsewhere.
  4. Do nothing: only for the very diversified and "well-heeled". 5. Legging out (buy in the profitable side and hope):
     "should be avoided".
  6. **Recommended**: buy the option at the next strike in the direction of the move. Example: stock 50, buy January 50
     call at 3: net credit 4, maximum upside loss 1, profit if 41-49 at expiry. Later, if the put falls under 0.50, buy it
     back: what remains is a call bear spread with 3.50 credit.
- ESP (equivalent stock position) = quantity x delta x shares per option, summed; use it to see how far from neutral
  the position is (8 short straddles after the rally = short 640 shares) (p. 298).
- **Protection from the start** (pp. 299-300): buy an out-of-the-money call (and / or put) when the straddle is sold.
  Example: stock about 45 (the scan reads "40"), sell January 45 straddle at 7, buy January 50 call at 1.50: credit 5.50,
  no risk above 50. Buying both wings removes all naked options: this is the iron butterfly **[OK]** (see Chapter 23).
  His rules: protection bought at the outset is cheaper and covers gaps and trading halts; the cost of the wings must be
  weighed against the credit; but "the risk must be limited regardless of the cost".

**Strangle (combination) write [MARGIN]** (pp. 300-303)
- Sell an out-of-the-money call and put around the stock. Example: stock 65, sell January 70 call at 4 and 60 put at 3:
  credit 7, maximum profit anywhere 60-70, break-evens 53 and 77. Equivalent to the variable ratio write.
- Follow-up: buy back the in-the-money side (expensive in time value), or convert to a straddle by selling the put at the
  call's strike when the stock reaches it (good if the stock stalls, bad if it reverses).
- Rule (p. 303): selling short-dated, fractionally priced out-of-the-money combinations "is a poor strategy and should be
  avoided": one gap wipes out many small wins.

**Other points** (pp. 304-306) - all about naked straddle / strangle writing **[MARGIN]**
- Neutral ratio from deltas: call delta / |put delta|. With an at-the-money call delta of 0.60 and put -0.40 that is
  1.5, so sell 3 puts for every 2 calls. Very short-dated at-the-money calls have deltas near 0.50 (p. 305).
- Plan the fewest possible adjustments; do not act before the planned trigger price is reached (pp. 305).
- Do not cling to a credit balance or to T-bills when a debit is needed to stop a loss (p. 306).
- Matches tests already run here: the defined-risk forms of this chapter (same-day and next-day iron butterflies) were
  negative to flat after the spread on SPY / SPX. McMillan's own case is for straddles with 30+ days to run.

### Chapter 21 - Synthetic stock positions (pp. 307-315) - all **[MARGIN]** (each has a naked option)

- **Synthetic long stock**: buy call + sell put, same strike. Example: stock 50, call 5, put 4: results at expiry are
  the stock's result minus the 1 point of net time value paid (= carry cost less dividends) (p. 308). Collateral then
  about $1,500 against $2,500 for stock on margin, so more leverage.
- **Synthetic short sale**: sell call + buy put. No stock borrow, no uptick rule, no dividends owed; earns the net time
  value (p. 309-311). If the stock is hard to borrow, use an out-of-the-money call to lower early-assignment risk.
- **Split-strike, bullish ("split-strike conversion")**: sell an out-of-the-money put naked, buy an out-of-the-money call,
  often for a credit. Example: stock 53, sell January 50 put at 2, buy January 60 call at 1: 1 credit; keep the credit
  between 50 and 60; unlimited gain above 60; heavy loss below 50 (p. 311-312). He says it is useful when options are
  overpriced: the dear put pays for the dear call.
- **Split-strike, bearish ("split-strike reversal")**: buy out-of-the-money put, sell out-of-the-money call naked.
  Example: stock 65, buy February 60 put at 2, sell February 70 call at 3 (p. 313).
- Rule (p. 314-315): these need a firm view of direction and timing.
- Nearest defined-risk form: long option + credit spread on the other side (Chapter 23, "combining an option purchase
  and a spread", p. 328).

### Chapter 22 - Basic put spreads (pp. 316-322) - all **[OK]**

**Put bear spread (debit)** (pp. 316-319)
- Buy the higher-strike put, sell the lower-strike put. Example: stock 55, buy January 60 put at 7, sell January 50 put
  at 2: debit 5.
- Maximum risk = debit. Maximum profit = strike difference - debit. Break-even = higher strike - debit (p. 317).
- He rates it better than the call bear spread for two reasons (pp. 317-319): the short put is out of the money, so no
  early-exercise risk before the spread is profitable; and on a quick fall the put spread widens faster, because
  in-the-money puts shed time value (stock 55 to 48: spread goes from 5 to about 8), whereas the short call in a call bear
  spread can gain time value as the stock nears its strike.
- A credit spread saves no real buying power: the collateral for the call bear spread (strike difference - credit) is
  about the same as the put spread's debit (p. 319). Minimum equity for spreads at most brokers then: $2,000 (dated).

**Put bull spread (credit)** (pp. 319-320)
- Buy the lower-strike put, sell the higher-strike put. Same example: credit 5.
- Maximum profit = credit. Maximum risk = collateral = strike difference - credit. Break-even = higher strike - credit.

**Put calendar spreads** (pp. 320-322)
- Neutral: sell near-term, buy longer-term at-the-money put (January 50 at 2, April 50 at 3: debit 1; worth about 2 if
  the stock is at 50 at January expiry). Risk = debit, lost if the stock moves far either way. He prefers calls for
  neutral calendars because calls carry more time value. Do at least 10 spreads to dilute commissions (dated).
- Bearish: out-of-the-money puts (stock 55: sell January 50 put at 1, buy April 50 put at 1.50, debit 0.50). Needs the
  near put to expire worthless, then a fall. Many small losses, a few large gains. Rules: do not "leg out"; if the stock
  falls to the strike before the near put expires, take the small profit by closing the spread (p. 322).

### Chapter 23 - Spreads combining calls and puts (pp. 323-347)

**Butterfly, four ways [OK]** (pp. 323-325)
- Bull spread at the lower two strikes + bear spread at the upper two; each can be calls or puts. Example (stock 60;
  calls 12 / 6 / 2; puts 1 / 5 / 11 at 50 / 60 / 70): all calls 2 debit; call bull + put bear 12 debit; put bull + call
  bear 8 credit (the protected short straddle = iron butterfly); all puts 2 debit. Each has maximum loss 2 and maximum
  profit 8 at 60.
- He prefers call bull + put bear (largest debit, no in-the-money short option, so no early exercise). For European SPX
  this does not matter; pick the cheapest to trade (my note).
- Entry rule (p. 325): only if maximum profit is at least 3 times (preferably 4 times) the maximum risk, the stock looks
  range-bound, and commissions are low. "Not an overly attractive strategy."
- Matches tests already run here: selling same-day $2 iron butterflies and next-day iron butterflies on SPY / SPX was
  negative to flat after the spread.

**Condor / iron condor [OK - collateral = maximum loss]** (pp. 326-328)
- Example: stock 120; buy December 135 call 0.50, sell 130 call 1.00, sell 110 put 1.00, buy 105 put 0.50: credit 1.00.
  Maximum profit = credit (100) between the short strikes. Maximum loss = wider wing width - credit (400).
- Common practice: short strikes one or more standard deviations from the price (p. 327).
- A volatility rise hurts twice: more chance of breaching a short strike, and a mark-to-market loss.
- Follow-up, two schools (pp. 327-328): (a) close the threatened side when the stock passes the short strike: limits
  losses but produces more of them; (b) leave it to expiry and control risk by size: allocate a fixed share of capital to
  the strategy and commit only one-third to one-half of that share at a time.
- His verdict: large chance of a small profit, small chance of ruin; "far more attractive strategies" exist, especially
  in volatile markets.

**Call purchase + put credit spread [OK]** (pp. 328-330)
- For a strongly bullish view when calls are overpriced (for example right after a plunge, when a rally would also
  shrink implied volatility). Example: stock 100; buy December 100 call at 10; sell 90 put at 6, buy 80 put at 3
  (3 credit). Net cost 7; total risk and collateral 17 (10 + 7). Beats the lone call at expiry whenever the stock is
  above 87. Use a stop before the maximum loss if wrong.
- Variant: out-of-the-money call fully paid for by the put spread.
- **Put purchase + call credit spread** (bearish mirror, pp. 330-331): stock 80; buy December 80 put at 8, sell 90 call
  at 4, buy 100 call at 2: cost 6, maximum risk 16.
- Relevance: this is the defined-risk version of the split-strike idea, and fits the "buy calls on multi-day dips when
  VIX is high" result already found here: high implied volatility is exactly when he suggests financing the call this
  way. Untested here; note it raises the dollars at risk per trade (10 for the lone call, 17 for the combination in
  his example, p. 329).

**Using the opposite spread to check or lock a vertical** (pp. 332-334)
- Parity check: call spread price + put spread price at the same strikes = strike difference (7 + 3 = 10). If so the
  spread is fairly priced even though it has not reached its maximum.
- Deep in-the-money spreads have wide markets near expiry (example: bid side gives 9.30 for a 10-wide spread). Instead of
  selling, buy the cheap out-of-the-money put at the upper strike (0.40) and hold to expiry: locks 9.60 and adds a free
  crash payoff below the lower strike. Mirror for put bear spreads: buy the cheap call at the lower strike.
  For cash-settled SPX this works without the stock-commission and early-assignment problems he lists.

**Three calendar combinations** (pp. 334-347) - all defined risk until the near-term options expire

1. **"Calendar combination" / dual calendar spread [OK]** (pp. 334-338)
   - Out-of-the-money call calendar above the price + out-of-the-money put calendar below it. Example: stock 65; sell
     January 70 call 3, buy April 70 call 5; sell January 60 put 2, buy April 60 put 3: debit 3 = maximum loss.
   - Two profit peaks, one at each strike; the call peak is higher for stocks, so he suggests 3 call calendars to 4 put
     calendars to even them (p. 335-336).
   - Event use (p. 336): before earnings or similar, near-term options carry higher implied volatility. Place the
     calendars one near-term-straddle-price away on each side (stock 80, straddle 10: call calendar at 90, put calendar
     at 70); sell the first expiry after the event.
   - Follow-up (pp. 337-338): if both near options expire worthless, a profit usually exists (April pair worth about 5
     against cost 3). Conservative: take it. His general rule: hold the long pair for a big move, even if a small profit
     decays to a loss (about 6-8 weeks before the pair decays back to cost). Exception: if one near option is slightly
     in the money at its expiry, close that side (it roughly repays the whole cost) and keep the other long option.
     Never risk assignment on a short option.
   - Selection (pp. 343-344): volatile stock; price about midway between two strikes; strikes at least 10 points apart;
     2-3 months to near expiry; near-term pair priced at more than half the longer-term pair.
2. **"Calendar straddle" [OK]** (pp. 338-340)
   - Sell near-term straddle, buy longer-term straddle, same strike. Example: stock 40, sell January 40 straddle 5, buy
     April 7: debit 2 = maximum loss up to near expiry. Maximum gain with the stock at the strike at near expiry
     (difference widens from 2 to about 5).
   - Rule: close at near-term expiry. Keeping the long straddle means paying to buy back the short one, which raises the
     risk (stock 43: pay 3, total at risk 5). Only keep it if the short straddle can be bought back for a fraction.
   - Selection (p. 344): stock at the strike; 2-4 months to near expiry; near straddle at least two-thirds of the far
     straddle's price. Use only when the near straddle looks extremely overpriced. He ranks it the weakest of the three.
3. **"Diagonal butterfly" (owning a "free" combination) [OK - spread collateral]** (pp. 340-345)
   - Sell near-term straddle, buy a longer-term out-of-the-money put and call. Example: stock 40; sell January 40
     straddle at 7; buy April 35 put 1.50 and April 45 call 2.50: credit 3. Collateral = both wing widths (10) - credit
     = $700 under the rules he quotes. Risk before near expiry = distance between adjacent strikes - credit = 2.
   - Aim: buy the straddle back for less than the credit (stock between 37 and 43 at January expiry), then hold the
     April wings for nothing. "Legging out" of the short straddle is allowed here (the one exception to his no-legging
     rule): buy back the put at 0.50 on a rally, then the call at 2.50 or less on a reversal.
   - If the buy-back costs more than the credit: the dearer it is, the more readily the long options should be sold too
     (stock 48, buy-back 8: sell them without question).
   - Selection (p. 345): stock near the middle strike; 3-4 months to near expiry; straddle price at least 1.5 times the
     cost of the long wings; risk before near expiry less than the credit received.
   - Where to look: a short-term straddle bid up to an "outrageously high" price ahead of an expected move.
- When: near-term options overpriced, typically during or just after a bullish period (p. 346).
- Allocation: keep perhaps 15-20% of funds for these positions (p. 347). Paper trade them first (p. 346).
- My note for SPX / SPY: with daily expiries the "near-term" leg can be a few days out, which changes the decay
  arithmetic entirely; his 2-4 month timings are for monthly stock options. The next-day iron butterfly test here is a
  cousin of the short leg alone and was flat to negative.

### Chapter 24 - Ratio spreads using puts (pp. 348-358)

**Ratio put spread [MARGIN]** (pp. 348-351)
- Buy puts at a higher strike, sell more puts at a lower strike. Neutral to slightly bearish. Example: stock 50, buy 1
  January 50 put at 4, sell 2 January 45 puts at 2: even money. Profit range 40-50, maximum 5 at 45; no upside risk;
  large downside risk below 40.
- Formulas (p. 349): upside risk = net debit (none if done for a credit). Maximum profit = strike difference x number
  of long puts - net debit (or + net credit). Downside break-even = lower strike - maximum profit / number of naked puts.
- Most attractive with the stock between the two strikes. Ratios of 4 or 5 to 1 are "very aggressive" (p. 350).
- Follow-up: close if the stock breaks the downside break-even; rolling down rarely pays because in-the-money puts lose
  their time value (p. 350-351).
- **Three-strike version** (pp. 351-353), which he prices on index / SPY-like one-month options: underlying 127; buy 1
  December 125 put at 3.00, sell 1 121 put at 2.00, sell 1 116 put at 1.25: credit 0.25.
  Maximum profit = (difference of the two higher strikes) + credit = 4.25, anywhere between 116 and 121.
  Downside break-even = lowest strike - (difference of the two higher strikes) - credit = 111.75. Above 125: keep 0.25.
  It works because lower strikes carry higher implied volatility (index skew). The 116 put is naked: margin it as if the
  underlying were already at 116.
  Management: take part or all of the profit if the underlying falls into the 116-121 zone before expiry; with a week
  left and the underlying just above the top strike the spread can often be closed for a second credit (in for a
  credit, out for another credit is the stated aim); exit when the downside break-even is breached, even at a loss. He says the results over time
  are "quite favorable": no data given.
  **Nearest defined-risk form [OK]**: add a long put below the lowest strike (for example 111 or 112). That makes a
  broken-wing put condor: cost is the extra put, maximum loss becomes fixed (my construction, not in the book).
- Delta-neutral ratio = delta of the higher-strike put / delta of the lower-strike put (-0.50 / -0.30 = 1.67: sell 5,
  buy 3) (p. 353).

**Ratio put calendar spread [MARGIN]** (pp. 353-355)
- Buy 1 longer-term out-of-the-money put, sell more near-term puts at the same strike, for a credit. Example: stock 55,
  buy April 50 put at 2, sell 2 January 50 puts at 1.50: credit 1.
- Rule: close if the stock falls more than 8-10% below the strike before the near puts expire (p. 354).
- Delta-neutral versions (p. 355): out-of-the-money (stock 59, January 50 delta -0.10, April 50 delta -0.17: sell 17,
  buy 10) has naked puts; in-the-money (January 60 delta -0.45, April 60 delta -0.40: sell 8, buy 9) has none **[OK]**,
  loses at most the debit on a rise, best at the strike; avoid deep in-the-money puts (early assignment on stock options).

**Ratio calendar combination [MARGIN]** (pp. 355-357)
- Buy 1 longer-term out-of-the-money strangle, sell 2 near-term ones. Example: stock 55; sell 2 x (January 50 put 1.50 +
  60 call 3.50) = 10; buy April 50 put 2 + 60 call 5 = 7: credit 3.
- Exit points: the price on each side where closing that side costs the credit (65 up, about 46 down in the example);
  act on them before expiry too and accept the small loss. If the near options expire worthless, hold the long strangle:
  a profit of at least the credit is already locked.
- Defined-risk form: the 1:1 calendar combination of Chapter 23 **[OK]**.

### Chapter 25 - Long-term option strategies (LEAPS) (pp. 359-400)

**Facts about long-dated options** (pp. 359-365)
- Listed about 2.5 years out; stock LEAPS expire in January, some index ones in December (calendar details dated).
- Decay is not linear: an at-the-money 2-year call costs only about 4 times a 3-month call for 8 times the time (p. 360-361).
  Do not call a long-dated option cheap by comparing it with a short one: use a model.
- Interest rates matter a lot: a 3-point rise in the rate moves an at-the-money 2-year call (strike 100) by over
  2 points, an in-the-money one by over 4, an out-of-the-money one by nearly 1 (p. 362). Dividends matter too: +$1 a
  year takes about 1.5 points (figure garbled) off a 2-year in-the-money call; less than the rate effect (p. 363).
- Table 25-1 (p. 364; mostly garbled) compares 3-month and 2-year calls for +1 point stock, +1 point volatility, +0.25
  point rate, +$0.25 quarterly dividend. Readable from the text: +1 volatility point adds 0.03 to a 3-month call 20% out
  of the money but 0.43 to the 2-year; at the money 0.21 against about 0.5; the at-the-money 2-year call has delta 0.70.
- Rule (p. 366): buy long-dated options when interest rates and implied volatility are low; lean to selling them when
  both are high.

**Long-dated call as stock substitute [OK]** (pp. 366-371)
- Sell the stock (or do not buy it), buy an in-the-money long-dated call, keep the rest in a 1-year CD or T-bill.
- Cost of switching = time value paid + dividends lost + commissions - interest earned on the cash freed.
  Example (p. 366-367): stock 50, 1-year 40 call at 12 (time value 2 = 40 + 12 - 50), dividend $0.50, rate 5%:
  costs 200 + 50 + commissions 40 = 290; interest on $3,760 = 188; net cost $102 for a floor near 39.5.
  New buyer: cost 200 + 50 - interest 190 = $60, with the loss capped at the strike (40).
  Against buying on margin (8% margin rate): net saving of $16.
- Risks: no share in dividend increases or special dividends; a rate change does not matter if the cash is locked for
  the year. If the sums show a net credit, be suspicious: arbitrageurs would have taken it (p. 368).
- Alternative for a holder: keep the stock and buy the long-dated put if it costs no more than the equivalent
  (here about 1.5 for the 1-year 40 put) (pp. 371-372). **[STOCK]**
- In-the-money put instead of short stock (p. 372): better when the time value paid is small against the dividend saved.
- Matches what was found here: stock-replacement (deep in-the-money) calls are steadier with lower return per dollar at risk.

**Speculative buying of long-dated options [OK]** (pp. 373-380)
- Daily decay as a percent of price (Table 25-2, partly garbled): at the money about 0.60% a day at 3 months; 20% out
  of the money 1.18% a day at 6 months and 4.43% at 2 months; most LEAPS lose well under 1% a day (he gives a
  fraction of one percent; the fraction is garbled, 1/4 or 1/2). An option losing 0.15% a day still loses about 25% in six months (example: 18-month
  at-the-money call from 8 to about 6) (pp. 373-375).
- Roll rule (p. 375): to keep decay low, sell an at-the-money call when about 6 months remain and buy a 2-year one;
  for calls 20% out of the money do it at about 1 year remaining.
- Buy when rates and implied volatility are low: a later rise in either can rescue the price even if the stock stalls.
  Table 25-3: a 2-year at-the-money call at 14 (rate 3%) is still worth 14 after 1 month with the stock unchanged if
  volatility is up 5% of its level (or the rate at 3.4%); after 6 months if volatility is up 20% of its level (or the
  rate at 6%); with the stock down 10% after 6 months it needs volatility up 70% (p. 376-377). Volatility is the
  dominant factor; he says a 50% relative change in a month is "often feasible".
- Deltas (pp. 377-380): at-the-money 2-year call about 0.70; very short-term at-the-money about 0.50; "slightly
  longer-term" 0.55-0.60. Long-dated and 3-month calls have equal deltas when about 5% in the money; beyond that the
  short call's delta is higher. The long-dated delta curve is flat, so the out-of-the-money long-dated call gains nearly
  as many points as the in-the-money one and more in percent (example: stock 82; 2-year 80 call 14, 90 call 7; the 90
  is "the better buy" for a 3-point move).
- Long-dated puts: at-the-money 2-year put delta only about -0.30; a 3-point fall is needed for a 1-point gain. Short
  puts follow a fall much better (p. 380).

**Selling long-dated options** (pp. 381-393)
- Covered write with LEAPS **[STOCK]** (pp. 381-385): stock 50; 6-month 50 call at 4 gives 6.9% if exercised (13.8%
  annualized, break-even 46.2); 2-year 50 call at 8.50 gives 21.5% (10.8% annualized, break-even 40.3). Annualizing
  assumes the short write can be repeated and that decay is linear; neither holds. A fast fall to the break-even still
  loses, because the long-dated call keeps its time value.
- "Free" covered writes on margin **[STOCK + MARGIN]** (pp. 385-387): when the call sells for half the stock price the
  margin requirement is nil and leverage is "infinite"; he calls it dangerous.
- Naked long-dated puts **[MARGIN]** (pp. 387-390): he rates them above covered writing (25.6% against 25.0% over two
  years in the example, plus T-bill interest on the collateral, about 33.6%). Decay helps slowly and the small put delta
  means a rally removes little premium.
- Naked calls, in-the-money calls instead of short stock **[MARGIN]** (pp. 390-391).
- Early assignment (pp. 391-393): a short call is at risk whenever it trades at parity; this happens before an
  ex-dividend date when the dividend exceeds the interest on the strike (stock 30, strike 20, $0.50 quarterly dividend
  = 10% a year on the strike against 5% rates). Stock / ETF options only; not SPX.
- Straddle selling with LEAPS **[MARGIN]** (p. 393): poor fit. A 3-month straddle, stock unchanged after 2 months,
  shows a profit of about 40% of its price; a 2-year straddle about 7%. Whipsaws cost more. Only when rates and
  volatility are both high.

**Spreads with long-dated options [OK]** (pp. 394-399)
- Example (stock 105): 3-month 100 / 110 call bull spread costs 5; 2-year 100 / 110 spread costs 4.50; diagonal (buy
  2-year 100 at 26, sell 3-month 110 at 5.50) costs 20.50.
- At the 3-month expiry (Table 25-4, per spread): short-term spread -500 at 100 or below, +500 at 110 or above. LEAPS
  spread barely moves: -200 at 80, +50 at 110, +150 at 120, +450 at 180. Diagonal: -1,100 at 80, -600 at 90, +50 at
  100, +750 at 110, +550 at 120, +150 at 140, -50 at 160, -350 at 180.
- Lessons: a long-dated vertical is slow in both directions. A diagonal is really a neutral trade: best at the short
  strike, and it can lose on a big rise. Rule (p. 398): if the debit paid exceeds the strike difference, the spread
  loses once the stock rises far enough to strip the time value from both options. Check the deltas: long 2-year 100
  call delta 0.70 against short 3-month 110 call delta 0.90 with the stock at 120 means losing 0.20 per point of rise.
  Repeated rolling down of the short call can invert the strikes and lock in a loss. "Not a guaranteed profit."
- Diagonal backspread with a long-dated long side (pp. 398-399): he calls it "an excellent strategy". Use deltas for the
  ratio: selling 3-month 100 calls (delta 0.75), buy 6-month 110 calls (0.50) at 3:2, or 2-year calls (0.60) at 5:4.
  Fewer long-dated calls are needed; a fixed 3:2 habit makes the position too bullish.
- Calendars with a long-dated long side: larger debit, so more dollars at risk (p. 399).

### Chapter 26 - Buying options and Treasury bills (pp. 403-411) **[OK - no margin account needed]**

- The strategy: about 90% of the money in risk-free short-term paper, about 10% a year in option purchases. Loss is
  capped near 10% a year less interest earned; profit is open-ended. He reports that "some experts" and "theoretical
  papers" rate it the best strategy if the options are underpriced when bought (pp. 403, 410-411): no study is cited.
- Many small losses, a few large gains (p. 403).
- Annualized risk rule (pp. 407-408): assume every purchase can lose 100% within its holding period. Annualized risk
  = percent of total assets invested x 360 / holding period in days. So a 30-day purchase carries 1,200% a year, 90-day
  400%, 180-day 200%. Keep the sum at 10%.
  Examples: 2.5% of assets every 90 days; or 1% in 90-day plus 3% in 180-day purchases; or (for $1 million) 0.5% in
  30-day + 0.5% in 90-day + 1% in 180-day = 6% + 2% + 2%.
- Rebalance at the end of each holding period to the same percentages of the current total, after gains and after
  losses (example: $90,000 bills + options grown to $30,000: sell $18,000 of options to get back to 10%) (p. 406, 408).
- Small accounts (p. 409): with $50,000 use only 180-day purchases (5% every 180 days). With $5,000 that is $250 a
  period, too little for most options; the risk level may be raised but "should never exceed 20% annually".
- Do not assume the loss per holding period is under 100% (planned stops, in-the-money options, model estimates): doing
  so leads to over-commitment (p. 410).
- Option selection (p. 405): rank purchases by the reward if each underlying moves by its own volatility over a fixed
  30 / 60 / 90 days; this tends to pick at- or slightly out-of-the-money options. He believes ranking without a view on
  the stock beats picking by opinion "unless the strategist is extremely adept".
- Include some puts if funds allow, so only a static market gives the worst result (p. 411).
- Keep the 90% truly safe; no bonds with price risk, no covered writes (p. 410).
- For this owner: the 10% a year budget is a direct sizing rule for a $5,000 account trading long options: at most
  about $500-1,000 of premium a year at risk under his rule, counted as 100% loss per trade. A 1-5 day dip-buy trade
  has an "annualized risk" of 7,200% to 36,000% of its premium by his formula, so it does not fit the scheme unless the
  trades are rare; my reading, not his.

### Chapter 27 - Arbitrage (pp. 412-446; only pp. 412-425 read) - all **[STOCK]**, exchange-member strategies

- He says the public cannot do these because of costs; the value for a retail trader is understanding why prices line
  up (p. 412).
- **Discount arbitrage** (pp. 413-415): buy an in-the-money option below parity, take the opposite stock position,
  exercise. Discounts appear in deep in-the-money options and in the last day or two before expiry, when public buyers
  disappear. A deeper in-the-money option sold at parity can stand in for the stock leg.
  Practical point: expect to give up a little when selling a deep in-the-money option near expiry.
- **Dividend arbitrage** (pp. 415-417): the day before an ex-date every put should carry time value of at least the
  dividend; if less, buy stock + put, collect the dividend, exercise. Carry cost kills it if done early (6% a year on
  50.90 for two months = 0.51 against a 0.10 edge). The special-dividend "risk arbitrage" example is hypothetical.
- **Conversion** = long stock + long put + short call, same strike and expiry; locked profit if total cost is below the
  strike. **Reversal** = short stock + short put + long call; locked profit if the credit is above the strike (pp. 418-419).
  - Conversion profit = strike + call - stock - put + dividends - carrying cost.
  - Reversal profit = stock + put - strike - call + carrying cost - dividends (p. 420).
  - Carrying cost = strike x r x t (simple); exact form discounts the strike, strike / (1 + r)^t (p. 421).
  - Fixed cost for a 3-month conversion at strike 50, 6% rate, 0.50 dividend: 0.06 x 3/12 x 50 - 0.50 = 0.25.
  - Borrowing stock costs about 10-20% of the carry rate, so different arbitrageurs need different edges (p. 423).
- Risks named (p. 424): reversal: extra dividend, falling rates, early assignment, stock exactly at the strike at
  expiry. Conversion: dividend cut, rising rates, early assignment, stock at the strike. A reversal that looks too
  profitable usually hides an expected extra dividend. "Effective rate" = the rate at which a reversal breaks even (p. 425).
- Use for SPX / SPY: these formulas are put-call parity. Call - put at one strike should equal underlying - strike +
  carry on the strike - dividends; a quote that breaks this is stale or wrong, not a gift (my note).

## Formulas and rules of thumb

| Item | Formula or rule | Page |
|---|---|---|
| Time value, in-the-money put | put price + stock price - strike | 232 |
| Time value, in-the-money call | call price + strike - stock price | 232 |
| Put delta | call delta - 1 (not exact deep in the money); range 0 to -1 | 245-246 |
| Neutral ratio, any two options | delta of one / delta of the other (which is divided depends on the spread: see cards) | 214, 221, 305, 353 |
| Equivalent stock position (ESP) | quantity x delta x shares per option; sum over legs | 298 |
| Put bear spread | risk = debit; max profit = strike difference - debit; break-even = higher strike - debit | 317 |
| Put bull spread | max profit = credit; risk = strike difference - credit; break-even = higher strike - credit | 320 |
| Call backspread 1 x 2 | max loss = strike difference - credit (at long strike); upside break-even = long strike + max loss; downside break-even = short strike + credit | 220 |
| Long straddle | break-evens = strike +/- total premium; max loss = premium, at the strike | 268-269 |
| Long strangle | break-evens = call strike + premium, put strike - premium; max loss anywhere between strikes | 275 |
| In-the-money strangle | minimum value = call-put strike gap; max loss = cost - gap | 276 |
| Short straddle / strangle | max profit = credit; break-evens = strike(s) +/- credit | 292, 301 |
| Covered straddle | max profit = straddle premium + strike - stock price; break-even = (stock + strike - premium) / 2 | 289 |
| Butterfly (any of 4 builds) | max profit = wing width - max risk, at the middle strike | 324 |
| Butterfly entry filter | max profit at least 3x, preferably 4x, max risk | 325 |
| Iron condor | max profit = credit; max loss = wider wing width - credit | 326 |
| Vertical parity check | call spread + put spread (same strikes, same expiry) = strike difference | 332 |
| Call + put credit spread | total risk = call cost + (spread width - credit) | 329 |
| Ratio put spread | max profit = strike difference x long puts - debit (+ credit); downside break-even = lower strike - max profit / naked puts | 349 |
| Three-strike put ratio | max profit = (top - middle strike) + credit; break-even = lowest strike - (top - middle) - credit | 351-352 |
| Ratio calendar: cost to convert | (chapter 11 carry-over) break-even cost of extra longs = (short calls x strike difference - debit to date) / naked calls | 205 |
| Diagonal butterfly risk | adjacent strike gap - net credit; must be less than the credit | 341, 345 |
| Calendar combination filter | near pair price more than 1/2 of far pair price | 343 |
| Calendar straddle filter | near straddle at least 2/3 of far straddle | 344 |
| Diagonal butterfly filter | near straddle at least 1.5x cost of far wings | 345 |
| Ratio calendar limits | credit only; not more than 3 short per long | 212 |
| Ratio put calendar stop | close if stock is 8-10% below the strike before near expiry | 354 |
| Naked put screens | at least 5% downside protection; return if unchanged at least 5%; 12% annualized minimum on the "safe" list | 284 |
| Straddle writer's index | straddle time value / (stock price x volatility), annualized; skip under 30 days, under 10% of stock price | 293-294 |
| Naked collateral then | 20% of stock + premium - out-of-the-money amount; minimum 10% (p. 279) or 15% (p. 388) | 279, 388 |
| Collateral planning | set aside the requirement as if price were already at the planned exit | 211, 282, 350 |
| Diagonal debit rule | debit greater than strike difference: loses if price rises far enough | 398 |
| LEAPS roll timing | at-the-money: roll with 6 months left; 20% out of the money: with 1 year left | 375 |
| LEAPS buy / sell regime | buy when rates and implied volatility are low; sell when both high | 366 |
| Stock substitution cost | time value + lost dividends + commissions - interest on freed cash | 366-367 |
| Short straddle decay | 3-month straddle, 2 months gone, price unchanged: about 40% profit; 2-year straddle: about 7% | 393 |
| Annualized risk | percent of assets in options x 360 / holding days; total 10% a year, never over 20% | 407-409 |
| Put-buying budget | at most 15% of risk capital | 243 |
| Combination-calendar budget | 15-20% of funds kept for these positions | 347 |
| Iron condor sizing | use 1/3 to 1/2 of the capital allotted to the strategy | 328 |
| Conversion profit | strike + call - stock - put + dividends - carry | 420 |
| Reversal profit | stock + put - strike - call + carry - dividends | 420 |
| Carry cost | strike x r x t | 421 |

## Strategy cards

| Name | Structure | When the author uses it | Risk (defined? margin?) | Adjustments / exit | Page |
|---|---|---|---|---|---|
| Ratio calendar spread | long 1 far out-of-the-money call, short 2-3 near calls, same strike, for a credit | expects no rally before near expiry, possible rally after | **MARGIN** (naked calls). Defined form: 1:1 calendar | close above resistance or above the break-even at near expiry; take small profit if price reaches strike late | 209-214 |
| In-the-money neutral calendar | buy 8 far, sell 7 near in-the-money calls (ratio from deltas) | neutral with gap-up cover | defined: debit | none needed for small size | 215 |
| Reverse calendar | short far call, long near call, same strike | implied volatility high and price expected to move | **MARGIN** for stock / index options | - | 217-219 |
| Call backspread | short 1 lower call, long 2+ higher calls, for a credit | volatile underlying, bullish lean | defined: width - credit (spread collateral) | take profit on a rally; watch early exercise (stock options) | 219-222 |
| Diagonal bull spread | long far lower-strike call, short near higher-strike call | bullish but wants cover if the rise is slow | defined: debit | at near expiry: between strikes, sell next month's call; above, close; below, close or hold call | 223-226 |
| Diagonal bear spread ("free call") | short near in-the-money call, long far higher call, for a credit | bearish near term, wants a free long call later | defined: width - credit | buy back short call once its profit covers the long call | 226-227 |
| Diagonal backspread | short 1 near lower call, long 2+ far higher calls, even money | wants a large move, professionals' favourite | defined (small) | none stated; ratio from deltas (5:4 with 2-year longs) | 227, 398-399 |
| Long put | buy put, in-the-money preferred | bearish speculation | defined: premium | five tactics on a profit; roll up into bear spread on a loss | 241-254 |
| Protective put / collar | stock + put (+ short call) | holder wants a floor | **STOCK**. Defined form: long call / bull spread | sell put after a fall, or roll down; no easy exit on a rise | 256-266 |
| Long straddle | long call + long put, same strike | volatile underlying, low premiums; ranked over a 60- or 90-day horizon (no expiry fixed) | defined: premium | roll losing leg to the next strike after a one-strike move; do not take small profits | 268-274 |
| Long strangle | long out-of-the-money put + call (or both in the money) | as straddle, cheaper | defined: premium (in-the-money: cost - strike gap) | roll losing leg only if cheap | 274-277 |
| Naked put | short put | bullish / neutral, or to buy stock lower | **MARGIN**. Defined form: put credit spread | close at a small loss on a fall; no rolling | 278-286 |
| Covered straddle | stock + short call + short put | covered writer wanting more income | **STOCK + MARGIN** | roll the whole straddle | 288-291 |
| Short straddle | short call + short put, same strike | neutral, premiums rich, 30+ days | **MARGIN**. Defined form: iron butterfly | buy the option at the next strike in the direction of the move; later buy back the cheap side | 291-300 |
| Short strangle | short out-of-the-money call + put | neutral, wider range | **MARGIN**. Defined form: iron condor | buy back the threatened side or convert to a straddle; never sell fractional short-dated ones | 300-303 |
| Synthetic long / short stock | long call + short put (or reverse) | stock substitute | **MARGIN** | - | 307-311 |
| Split-strike (risk reversal) | short out-of-the-money put + long out-of-the-money call (or reverse) | strong view, options dear | **MARGIN**. Defined form: long option + credit spread | none; needs direction and timing | 311-315 |
| Put bear spread | long higher put, short lower put | moderately bearish | defined: debit | lock in with a cheap call at the lower strike near expiry | 316-319, 334 |
| Put bull spread | short higher put, long lower put | moderately bullish | defined: width - credit | - | 319-320 |
| Put calendar (neutral / bearish) | short near put, long far put, same strike | neutral at the strike; or out of the money for a later fall | defined: debit | close at near expiry (neutral); take small profit if price reaches strike early (bearish) | 320-322 |
| Butterfly / iron butterfly | bull spread + bear spread around a middle strike | range-bound, profit at least 3x risk | defined | none stated | 323-325 |
| Iron condor | short out-of-the-money put and call spreads | range view, short strikes 1+ standard deviations away | defined: wider wing - credit | either close a side on breach, or hold and size at 1/3-1/2 of allotted capital | 326-328 |
| Call + put credit spread | long call, short nearer put, long farther put | very bullish, options expensive (after a plunge) | defined: call cost + spread risk | stop before maximum loss | 328-330 |
| Put + call credit spread | long put, short nearer call, long farther call | very bearish, options expensive | defined | same | 330-331 |
| Calendar combination | out-of-the-money call calendar + put calendar | volatile underlying, or before an event | defined: debit | hold the far pair after near expiry; close a side that is slightly in the money at near expiry | 334-338, 343 |
| Calendar straddle | short near straddle, long far straddle | near straddle extremely overpriced | defined until near expiry: debit | close at near expiry | 338-340, 344 |
| Diagonal butterfly | short near straddle, long far out-of-the-money put and call, for a credit | near straddle "outrageously" priced | defined: adjacent strike gap - credit | leg out of the short straddle; sell wings too if buy-back is dear | 340-345 |
| Ratio put spread | long 1 higher put, short 2 lower puts | neutral to slightly bearish, price between strikes | **MARGIN**. Defined form: put butterfly | close below the downside break-even | 348-351 |
| Three-strike put ratio | long 1 put, short 1 lower, short 1 lower still, for a credit | index / ETF with put skew, one month | **MARGIN**. Defined form: add a long put below | take profit in the middle zone; exit on break-even breach | 351-353 |
| Ratio put calendar | long 1 far put, short 2 near puts, for a credit | expects no fall before near expiry | **MARGIN**. Defined form: 1:1 put calendar | close if 8-10% below strike before near expiry | 353-355 |
| Ratio calendar combination | long 1 far strangle, short 2 near strangles, for a credit | as above, both sides | **MARGIN**. Defined form: calendar combination | close a side when its buy-back equals the credit | 355-357 |
| Long-dated call as stock substitute | in-the-money 1-2 year call + cash in T-bills | wants stock exposure with a floor | defined: premium | none stated for the substitute (example holds 1 year); his roll-at-6-months rule is for at-the-money speculative calls | 366-371, 375 |
| LEAPS covered write / naked LEAPS put | stock + short far call, or short far put | income; he prefers the naked put | **STOCK** / **MARGIN** | - | 381-390 |
| T-bill / option plan | 90% bills, 10% a year in long options | wants capped loss, open gain, little monitoring | defined, cash account | rebalance to fixed percentages each period | 403-411 |
| Conversion / reversal | stock + put - call (or reverse) | member arbitrage | **STOCK**, not for public | - | 418-425 |

## Testable rules for SPY / SPX

| Rule precise enough to code | Fits the no-margin rule? | Matches something already tested? | Data needed |
|---|---|---|---|
| On a bearish multi-day signal, buy an in-the-money put (delta about -0.65 to -0.80) instead of an out-of-the-money one; hold 1-5 days (p. 244) | yes | mirror of the stock-replacement call result (steadier, lower return per dollar); not tested for puts | SPY option quotes, daily or 1-minute |
| Bearish view: put debit spread against the same-strike call credit spread; measure P&L on fast falls (pp. 317-319) | yes | partly: narrow same-day debit spreads were worse than the single option; multi-day comparison not done | chain quotes, both sides |
| Dip-buy with expensive options (VIX >= 30): long at-the-money call + short put credit spread about 10% and 20% below (scale: his 100 / 90 / 80), same expiry; compare with the lone call (pp. 328-330) | yes, but collateral = spread width - credit: on SPY a wide spread exceeds a $5,000 account, so narrow it (for example 10 points wide) | related: dip-buy calls work on paper, best at VIX >= 30; credit spreads alone on those days earned less; this combination untested | SPY chain on signal days, VIX |
| Profitable long call after a dip (gain >= 2x cost): compare liquidate / hold / roll up with cost removed / sell next strike / buy put at higher strike / trailing stop (pp. 247-251, 267) | yes | not tested | intraday or daily chain during holding period |
| Losing long call or put: sell 2, buy 1 one strike nearer the money only if net debit <= small threshold (pp. 252-253; calls in Ch. 3) | yes | not tested | chain quotes |
| Long straddle judged over a 60-90 day holding horizon (the book fixes no expiry; use one at least that far out), entered only when implied volatility is in its lowest quintile; roll the losing leg to the new at-the-money strike after each move of one strike interval (scaled, e.g. 2%); no partial profit-taking (pp. 269-274) | yes | same-day straddle buying lost at every hour (2016-2023); the multi-month, low-volatility version is untested | daily chain, 2-3 month expiries |
| Call backspread: sell 1 call at delta about 0.80, buy n calls at delta about 0.35 with n = 0.80 / 0.35, only if net credit > 0; hold to expiry or exit on a rally (pp. 219-222) | yes (collateral = width - credit) | not tested | chain quotes |
| Butterfly only when (wing width - debit) / debit >= 3 and price inside a recent range (p. 325) | yes | same-day long butterflies lost; this entry filter untested | chain quotes |
| Iron condor, short strikes >= 1 standard deviation (from implied volatility) away; compare "close side on breach of short strike" with "hold to expiry", each sized at 1/3 of allotted capital (pp. 326-328) | yes | cousin of the iron butterfly sales (negative to flat after spread) | chain quotes, 2-6 week expiries |
| Event calendar combination: before FOMC / CPI, buy call calendar at spot + near-term straddle price and put calendar at spot - straddle price; short leg = first expiry after the event; close at that expiry (p. 336) | yes (debit) | not tested | chain with two expiries, event calendar |
| Diagonal butterfly: sell near straddle, buy wings 1-3 months out; enter only if straddle >= 1.5x wing cost and (strike gap - credit) < credit; buy back short legs at <= credit (pp. 340-345) | yes (collateral = wing widths - credit) | related: next-day iron butterfly sold at the close was flat at mid, -$13 after costs | chain with two expiries |
| Three-strike put ratio with a fourth long put below (broken-wing condor): buy 1 put near the money, sell 1 about 3% lower, sell 1 about 7% lower, buy 1 about 11% lower, one month out, only for net credit >= 0; exit if price < lowest short strike - (top gap) - credit, or take profit inside the short strikes (pp. 351-353; long wing is my addition) | yes with the added put; **no** as written (naked put) | not tested | SPY / SPX chain, one-month expiries |
| Exit of a deep in-the-money vertical in the last week: compare selling at bid / ask with buying the opposite out-of-the-money option at the short strike and holding to cash settlement (pp. 332-334) | yes (SPX: no assignment problem) | not tested; bears on the spread cost found in every test | bid / ask quotes near expiry |
| Diagonal check: reject any diagonal whose debit exceeds the strike difference; measure P&L of accepted ones at the short expiry against the same-month vertical (pp. 224-225, 396-398) | yes | not tested | chain with two expiries |
| Sizing: sum over open trades of (premium / account) x 360 / planned holding days <= 10% (hard cap 20%) (pp. 407-409) | yes | not a signal; a budget to apply to the dip-buy rule | trade log |
| Touch against finish: for each expiry measure P(price beyond K at expiry) and P(price touches K before expiry) (p. 272) | n/a | not tested; needed for stop and target rules | SPY 1-minute prices |
| Put-call parity monitor: flag strikes where call - put differs from forward - strike by more than the bid / ask width (Ch. 27 formulas) | n/a (data check) | useful as a stale-quote filter in every test | chain quotes, rate, dividends |

## Cautions

- **No evidence beyond worked examples.** Every strategy in these chapters is shown on a made-up stock "XYZ" with
  round prices. The probability tables ("large probability / small probability", Table 12-2) are qualitative. Claims
  such as "positive expected return", "quite favorable over time", "excellent strategy" are the author's judgment.
  The named stock collapses and the 1999 Cisco collar are anecdotes.
- **Dated material.** Commission arithmetic (stock commissions, "do at least 10 spreads"), naked-option margin
  formulas (20% + premium, 10% or 15% minimum), $2,000 spread minimum, position limits, the uptick rule for short sales,
  T-bill minimum sizes, LEAPS listing cycles, 5-6% bill yields. Check current broker rules before using any of them.
- **Stock options, not index options.** Early assignment, dividend effects and "exercise" tactics apply to SPY
  (American style, pays dividends) but not to SPX (European, cash-settled). His preference among the four butterfly
  builds and for put over call bear spreads rests partly on early-exercise risk, which SPX does not have.
- **Calls dearer than puts** at the same strike is a carry effect in his stock examples. Index options have a put
  skew (he notes it himself on p. 351): out-of-the-money index puts are relatively dear, so his remark that the spread
  tactic brings in little premium for puts (p. 251) may not hold for SPY / SPX. My note.
- **Monthly-expiry timing.** "Two to four months to near-term expiry", "sell the near month" and decay figures assume
  monthly cycles. With daily SPY / SPX expiries the short leg can be days long; none of his criteria were set for that.
- **Friction here is the bid / ask spread, not commissions.** Tests on real quotes in this project show each extra
  leg crossing costs enough to turn flat results negative (narrow same-day debit spreads, iron butterflies). His
  multi-leg follow-up actions (rolling, legging out, adding wings later) all add crossings.
- **Contradicted or limited by tests here:** buying volatility with same-day straddles or long butterflies lost at every
  hour; selling same-day and next-day iron butterflies was negative to flat after costs. His long-straddle and
  protected-straddle cases are for options with one to several months to run, so they are not refuted, but nothing here supports them either.
- **Touch probability example (p. 272)** is an illustration. For a driftless random walk the chance of touching a level
  is about twice the chance of finishing beyond it, so 30% would pair with roughly 60%, not 80% (my note).
- **Margin strategies dominate these chapters.** Ratio calendars, reverse calendars, naked puts, straddle and strangle
  writing, synthetics, split strikes, ratio put spreads and the LEAPS writing sections all need naked short options or
  stock. They are recorded for completeness with the nearest defined-risk form; the defined-risk forms were not
  analysed by the author in the same detail and their numbers differ (the wings cost money).
- **Unreadable in the scan:** most of Tables 12-1, 14-1, 16-5, 18-1, 20-2, 20-3, 25-1 and 25-2; many fractions (1/2, 1/4,
  3/4 printed as symbols); the delta column of the p. 379 example; one stock price on p. 299 (reads "40", context
  implies about 45); p. 332 has "58" where the context says 88. Numbers quoted above were cross-checked against the
  surrounding prose where possible.
- **Coverage gap:** Chapter 27 after p. 425 (box spreads, risk arbitrage, pairs, facilitation) is not in these notes.

