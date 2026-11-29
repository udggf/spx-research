# McMillan, "Options as a Strategic Investment" - notes, part 2b

**Covers:** the end of Chapter 27 "Arbitrage", printed pages 425-446: the rest of the conversion / reversal risks,
the summary of conversion arbitrage, the "interest play", the box spread, variations on equivalence arbitrage, the
effects of arbitrage, risk arbitrage using options (mergers, mergers with limits, tender offers), pairs trading, the
one-paragraph mention of facilitation, and the chapter summary. Chapter 28 starts right after (p. 447) and is in part 3.
This file fills the gap named at the top of `part2.md` (which covers Chapter 27 up to p. 425).
Source: machine-read scan, text lines 21,900-23,036 of `books_text/mcmillan_oasi.txt`, every line read. Prose read
well. Fractions are lost in places (noted where it matters) and the two small box-spread tables are scrambled, but
their numbers could be rebuilt from the surrounding prose. Page numbers are the book's printed pages.

Reader of these notes: a no-margin trader of SPY / SPX options (long options and defined-risk spreads only, no stock,
account about US$5,000). Tags used below:
**[OK]** defined risk, premium or spread collateral only. **[MARGIN]** needs naked short options or borrowed money.
**[STOCK]** needs a long or short stock position. **[SCALE]** only pays at arbitrage scale (exchange-member costs,
millions of dollars, pennies of edge).
**Almost everything in these pages is [STOCK] and [SCALE], so outside the owner's rules.** What is still useful is in
"What a small SPY / SPX trader can keep" under the chapter notes and in the testable-rules table.

## Key rules and facts

1. A box spread = a call bull spread plus a put bear spread at the same two strikes and expiry. At expiry it is worth
   exactly the strike difference wherever the underlying ends (pp. 430-431).
2. Buy the box when the two debit spreads together cost less than the strike difference after carrying cost.
   Sell the box when the two credit spreads together bring in more than the strike difference, counting interest earned
   (two-question test, p. 433).
3. His buy example: 50 / 60 box bought for 9.50 (call spread 5, put spread 4.50), worth 10, profit 0.50; carry at 6% for
   3 months = 0.06 x 9.50 x 3/12 = 0.14 (pp. 430-431).
4. His sell example: 70 / 80 box sold for 10.50 (call spread 5.50 credit, put spread 5 credit), bought back at 10,
   profit 0.50 plus interest on the credit (p. 432).
5. Because the seller earns interest, a box can be sold AT the strike difference (5 points for strikes 5 apart) and
   still make money (p. 433). So a box should trade a little BELOW the strike difference; the gap is the interest.
6. Market-maker check: add the four markets (call and put at the strike above the price, call and put at the strike
   below). For strikes 5 apart the sum should straddle 5, about 4.50 bid / 5.50 asked. If not, a quote is wrong (pp. 433-434).
7. Real box arbitrage is "not easy to find" and disappears as soon as it is done (p. 433).
8. Box risks: underlying closing at either strike at expiry (exercise dilemma), and early assignment: an assigned
   short put brings carrying cost on stock, an assigned short call comes just before an ex-dividend date (p. 433).
9. Put-call parity in his words: put price = strike + call price - underlying price - fixed cost, where fixed cost =
   carrying charge - dividends. At the money: put = call - fixed cost (p. 428).
10. So an at-the-money call costs more than the at-the-money put whenever carry exceeds dividends. He says this is
    cost of money, not supply and demand (p. 428).
11. Interest rates up means call prices up (and puts follow through parity): shown by the "interest play", short stock
    plus a deep in-the-money call bought slightly above parity (pp. 429-430).
12. Interest play numbers: short at 60, buy the 50 call at 10.25, one month, 1% a month: credit $4,975, interest $49.75,
    time value paid $25, profit $24.75 (p. 429).
13. "Effective rate" = the interest rate at which a reversal breaks even. Leave 2 to 3 points of room: with rates at
    12%, only open reversals that break even at 10%; conversions that break even at 14% (pp. 425, 427).
14. Advice to the public: a conversion or reversal that seems to beat commissions will still return less than the
    short-term cost of money; compare it with a bank deposit before thinking it is a gift (p. 428).
15. Underlying exactly at the strike at expiry is "the most common" risk: the trader cannot know whether the short
    option will be assigned and can be left long or short stock on Monday morning (pp. 425-426).
16. His pinning claim: with no real buying or selling on expiry day, discount arbitrage pushes a stock that is near a
    strike "virtually right onto the strike" (p. 426). Stated, not measured.
17. Clues on assignment when the stock closes at the strike: late Friday news; and if the stock was below the strike
    most of the day, the puts are more likely to be assigned. If still unsure, exercise half the calls (p. 426).
18. Early assignment of short in-the-money puts happens mostly in bear markets and can turn a reversal into a loss;
    build reversals with the call in the money and the put out of the money (p. 425).
19. Risk arbitrage (mergers, tenders): buying options is preferred to selling them. Sold options cap the profit and do
    not limit the risk (pp. 436, 438).
20. An in-the-money put can replace the short sale of the acquiring stock; prefer in-the-money (little time value)
    to at- or out-of-the-money (pp. 436-437). If the stock is hard to borrow, the put price already includes that.
21. Two-tier partial tender: with stock at 52 and an expected after-price of 40, a 50-strike put sells for at least 10.
    The put is not cheap or dear; it prices the known drop (pp. 442-443).
22. Locked tender arbitrage: buy 200 shares at 52 and one 50 put at 10 (cost $11,400); tender 100 at 70, put 100 at 50
    (proceeds $12,000); profit $600 if half is accepted (p. 443).
23. Short tendering is illegal: you must be net long the shares you tender, after subtracting shares covered by calls
    you wrote with strikes below the tender price (p. 443).
24. Pairs trading with options: buy an in-the-money put on the dear stock and an in-the-money call on the cheap one.
    Loss is limited if a takeover hits the short side, and a big move by both stocks in one direction can pay even if
    the pair never converges (pp. 444-445).
25. Chapter summary: option arbitrage is for exchange members who pay little or no commission; always check that the
    underlying matches the option's contract terms, or the "riskless" position is not riskless (p. 446).

## Chapter notes

### Chapter 27, second half - Arbitrage (pp. 425-446)

#### Risks in conversions and reversals, continued (pp. 425-428) **[STOCK] [SCALE]**

The four reversal risks were listed on p. 424 (see `part2.md`). This part gives the detail for three of them.

- **Interest rates fall (p. 425).** A reversal (short stock, short put, long call) earns interest on its credit for
  3 to 6 months. Two defences:
  1. Leave room. At a 12% market rate, compute the profit at 10% and refuse any reversal that does not at least break
     even there. That break-even rate is the "effective rate". Keep one effective rate for each expiry group.
  2. Lock the rate: put the credit balance into paper (his example: 3-month certificates of deposit against $5 million
     of 3-month reversals) that matures with the reversals and pays more than the effective rate. The scan prints the
     CD rate as "114%" and the locked profit as "14%"; the fractions are lost (probably 11 1/2% and 1 1/2%, my reading).
     Not all arbitrageurs do this.
- **Early assignment on the short puts (p. 425).** The trader must buy stock, so the position stops earning interest.
  If it comes early enough, the whole reversal can lose. It happens in bear markets. What is left is a cheap,
  far out-of-the-money long call (0.25 or less). Defences: open reversals with the call in the money and the put out
  of the money, and demand a better return near the strike.
- **Stock exactly at the strike at expiry (pp. 425-427).** "The most common" risk.
  - If he exercises the calls and is also put, he is long double stock on Monday. If he does not exercise and is not
    put, he is short stock on Monday. A gap can wipe out the profit of many reversals.
  - He claims discounting forces a stock near the strike onto the strike when nothing else is moving it (p. 426).
  - Clues: news after the Friday close; where the stock traded during the day (below the strike most of the day
    means puts more likely assigned, because discounters bought puts and stock and will exercise).
  - Halfway measure: exercise half the calls.
  - Better: in the last few days, roll. Either to a later expiry (a four-leg order, only if it can be done at the
    effective rate or better; four bid / ask spreads make this unlikely), or to another strike in the same expiry
    for a credit equal to the strike move (his example: from the July 45 strike to the July 40 strike for 5 points).
    The legs of that example as printed in the scan do not add up to a hedged position; I could not resolve it.
- His warning (p. 427): the careless reversal trader uses effective rates too near market rates, opens reversals with
  the puts in the money, and accepts the at-the-strike risk. He "will probably sustain a large loss", and since many
  such traders have little capital or told backers it was riskless, that loss can end the business.
- **Conversion risks (pp. 427-428).** Same at-the-strike problem. A dividend cut hurts: avoid conversions where the
  dividend is most of the profit. Early assignment on the calls just before the ex-date loses the dividend. Rising
  rates raise the carry: at 12%, open only conversions that break even at 14%. Hedge by shorting paper of the same
  maturity (rates garbled in the scan: "122%" and "144%", probably 12 1/2% and 1 1/2%, my reading).

#### Summary of conversion arbitrage (p. 428)

- Conversion and reversal trading keeps puts and calls in line with the underlying.
- Formula with prices in line: **put = strike + call - underlying - fixed cost**; fixed cost = carry - dividends.
- At the money: **put = call - fixed cost**. Carry usually exceeds dividends, so the at-the-money call is dearer than
  the put, and calls carry more time value than puts. Only a big-dividend stock reverses this.
- He calls the supply-and-demand explanation of that gap a "fallacy".
- Public customers: such positions sometimes seem to clear commissions, but the return is below the short-term cost
  of money; if it were not, arbitrageurs would already have taken it.

#### The "interest play" (pp. 429-430) **[STOCK] [SCALE]**

- Structure: short the stock, buy an in-the-money call trading slightly over parity. No put. It is a reversal
  without the short put.
- What he can pay over parity = interest earned on the short-sale credit - dividends owed before expiry.
- Side benefit: a large fall in the stock pays, because he is short stock with a call as the cap on loss.
- Example 1 (p. 429): numbers in key rule 12.
- Example 2 (p. 429), a real case from early 1979: IBM at 300, April 240 calls at 63.50 with about six weeks left,
  no dividend due, 3.50 over parity, rate about 1% a month. Interest earned roughly equalled or slightly beat the
  $350 of time value. The scan's figures ($23,700 credit, $365.50 interest, "14 months") do not reconcile exactly:
  300 - 63.50 gives a $23,650 credit, and 1% a month for a month and a half on that is about $355. Treat the exact
  dollars as unreadable; the point stands.
- Lesson he draws (pp. 429-430): this is why higher rates lift call prices, and puts follow through the conversion
  relationship. Lower rates pull both down.

#### The box spread (pp. 430-434) **[SCALE]**; the short box is also a loan

- Idea: a reversal sells a listed put and buys a synthetic put; a conversion does the opposite. The box does the same
  with spreads: a bull spread can be built from calls or from puts, so buying one form and selling the other is an
  arbitrage if the prices allow (p. 430).
- **Buying the box** (pp. 430-431): stock 55; January 50 call 7, 50 put 1, 60 call 2, 60 put 5.50.
  Buy the 50 call, sell the 60 call: 5 debit. Buy the 60 put, sell the 50 put: 4.50 debit. Total 9.50.
  Value at expiry is 10 in all three cases: above 60 (call spread worth 10, puts dead), between 50 and 60 (long 50
  call plus long 60 put are worth 10 together), below 50 (put spread worth 10, calls dead).
  Carry for 3 months at 6% is 0.14, leaving about 0.36.
- He tells the arbitrageur not to think "bull" or "bear": just ask whether the whole box costs less than the strike
  difference after carrying costs (p. 431).
- **Selling the box** (p. 432): stock 75; April 70 call 8.50, 70 put 1, 80 call 3, 80 put 6.
  Sell the 70 call, buy the 80 call: 5.50 credit. Sell the 80 put, buy the 70 put: 5 credit. Total 10.50.
  It costs 10 to close in every case. Profit 0.50 plus interest on the credit while held (pp. 432-433).
- Interest matters because edges are small: the buyer pays carry, the seller earns it; boxes can be sold at exactly
  the strike difference and still pay (p. 433).
- Two-question test: key rule 2 (p. 433).
- Risks (p. 433): stock closing at either strike; early assignment (short put: carrying cost on stock; short call:
  just before the ex-date, costing the dividend).
- Real opportunities are few, mostly in volatile markets. The main effect is that market makers use the box to keep
  their own quotes consistent in fast markets: key rule 6 (pp. 433-434).

#### Variations on equivalence arbitrage (p. 434) **[STOCK] [SCALE]**

- Possible but "probably not worth the arbitrageur's time": call butterfly bought against put butterfly sold; listed
  straddle sold against a synthetic straddle (short stock + 2 long calls); listed straddle bought against a ratio
  write (long stock + 2 short calls). Only worth a look when some of the options have much bigger markets than others.

#### The effects of arbitrage (pp. 434-435)

- Arbitrageurs are the buyers of deep in-the-money and nearly expired options that the public only wants to sell.
  Without them there might be no bid at all.
- Reversals put a floor under cheap calls: a call that fails to rise with the stock gets bought by arbitrageurs.
- Effect on the stock near expiry: heavy call arbitrage shows up as stock selling on the exchange (the offsetting
  purchase is by exercise, off the exchange) and may hold the price down; put arbitrage the reverse. He says studies
  have proved nothing either way, and that arbitrage cannot overcome a real directional trend; at most it adds to
  inertia in a directionless stock.

#### Risk arbitrage using options (pp. 435-444) **[STOCK]** (some pieces are long options only)

**Mergers (pp. 436-438).**
- Base trade: XYZ at 50 offers 1 share for every 2 of LMN, so LMN is worth 25; LMN trades at about 22. Short 100 XYZ,
  buy 200 LMN. Profit = the 3-point gap if the deal closes. If the deal breaks, LMN falls and XYZ probably rises: a
  loss on both sides.
- Both stocks can move a lot together, so he prefers BUYING options here.
- In-the-money put instead of the short sale: buy the XYZ July 55 put at 5.50 (0.50 time value). If XYZ runs to 60 and
  LMN to 30, the stock version makes $600 ($1,600 on LMN less $1,000 on the short); the put version makes $1,050
  ($1,600 less $550). Below 55 the two are nearly the same.
- Cost of the put version: no short-sale credit, so no interest earned. Often not a real cost, because the acquiring
  stock is expensive or impossible to borrow; but a hard borrow is built into the put price.
- Synthetic short (buy the in-the-money put, sell the out-of-the-money call at the same strike) only when the stock
  cannot be borrowed. **[MARGIN]**
- In-the-money call instead of buying the target: protects if the deal breaks, but calls carry more time value than
  puts, so it is usually less attractive.
- Selling options is "generally" inferior. Short puts on the target stop earning once it passes the strike and miss a
  bidding war. (The scan prints "XYZ" where the sense needs LMN; a slip in the book or the scan.) **[MARGIN]**
- Selling a deep in-the-money, not-too-long call on the acquirer instead of shorting it helps when short sales are
  hard to execute. He ties this to the plus-tick rule, which no longer exists in that form (dated). **[MARGIN]**

**Mergers with limits, "hooks" (pp. 438-441).**
- Deal worth a fixed $25 a share while the acquirer is between 45 and 55. Share ratio = 25 / acquirer price, capped
  at 25 / 45 = 0.556 and floored at 25 / 55 = 0.455. At a closing price of 51 the ratio is 0.490196. Some deals use an
  average of closes (for example the last 10 days).
- Inside the range, do not short the acquirer early: its price does not change the $25. Buy the target and short
  only near the close, when the ratio is known.
- Danger: the acquirer falls below the lower hook, the trader shorts 0.556 shares per target share, and it rallies
  back above 45. The short loses and the target does not follow.
- Option fix: when the acquirer is below the lower hook, buy puts struck at about the hook instead of shorting.
  Example: XYZ at 40, August 45 puts at 5.50 (0.50 time value); 10,000 LMN with 56 puts, or 1,000 LMN with 6 puts.

**Tender offers (pp. 441-444).**
- Cash offer for all shares ("any and all"): buy the target stock and, if the fall on a broken deal would be large,
  puts on it. Skip the puts if they are dear, far out of the money, or the stock would not fall much.
- Selling options into such a deal looks like easy money and is not: out-of-the-money short puts explode if the deal
  breaks; naked calls above the offer price explode if a higher bid arrives. **[MARGIN]**
- Two-tier partial tender (p. 442): the company offers 70 for half its shares; the rest is expected to trade at 40;
  blended value 55; the stock trades at 52-53 before expiry of the offer.
  - Plain trade: buy at 52, tender, sell the remainder at about 40: about $3 a share, or $4 if slightly more than half
    is accepted (average 56). Risk: the remainder opens well below 40.
  - Shorting the stock for the drop cannot be done: no shares to borrow, and late short sellers can be bought in or
    made to pay the tender value. Selling in-the-money calls instead gets assigned the next day: same problem.
  - Puts are the only safe way to play the drop, and they already price it (key rule 21). Buying them alone pays only
    if the stock falls below 40.
  - The arbitrage: stock plus put, key rule 22. A higher acceptance rate, or leftover time value in the put, adds profit.
- Short-tender rule: key rule 23.
- A partial tender where the remainder is bought at about the same price behaves like "any and all"; the stock-plus-put
  trade does not apply (p. 444).

**Profitability (p. 444).** Risk arbitrage gaps can be 3 or 4 points a share, large enough to survive public
commissions, unlike the riskless kinds.

#### Pairs trading (pp. 444-445) **[STOCK]**; the option version is long options only

- Long one stock, short another whose price has moved with it historically; enter when one is dear against the other,
  exit when the relation returns. Hedged, but "not bona fide arbitrage". Programs find the pairs.
- Interest on the short sale offsets the carry on the long; the only running cost is the dividend difference.
- The main danger: the shorted stock jumps (a takeover) and the long one does not.
- Option version: in-the-money put instead of the short, in-the-money call instead of the long. Little time value is
  paid, so the profit is close to the stock version, less that time value; both legs are bought, so there is a debit
  and a carrying cost.
- Two extra benefits he names: the put limits the takeover loss; and if both stocks make a large move the same way,
  one option dies while the other keeps gaining, so the position can profit even when the pair does not converge.
- More detail is promised in Chapter 31 (index spreading) and Chapter 35 (futures spreads): see `part3.md`.

#### Facilitation and chapter summary (pp. 445-446)

- Facilitation (block positioning) is only named here and deferred to Chapter 28.
- Summary: the near-riskless forms (discount, dividend, conversion, reversal, interest play, box, equivalence) are
  for members with tiny costs; their remaining risk is small (underlying at the strike). Merger and tender arbitrage
  carry real risk and more profit. Always confirm the underlying matches the option's terms.

#### What a small SPY / SPX trader can keep (my notes, not the book's)

- **The box ties every vertical spread to its twin.** At the same two strikes and expiry:
  call debit spread price + put debit spread price = strike difference, less interest to expiry. The put bull
  (credit) spread is the put bear spread seen from the other side, so its credit = discounted strike difference -
  call bull spread cost, and its maximum loss (strike difference - credit) is about the call spread's debit. So a
  call debit spread and a put credit spread at the same strikes are the same trade before costs. Pick between them on fill quality, commissions and assignment
  exposure, not on "debit versus credit". This agrees with part 2's note (pp. 319-320) that a credit spread saves no
  real buying power.
- **A spread price that breaks the box is a bad quote.** If the two debit spreads at the asks cost less than the
  strike difference, or the two credit spreads at the bids bring in more, the data is stale, crossed or mismatched in
  time. p. 433 says real cases are rare even for market makers. Use it as a data filter in back-tests.
- **How the box prices interest.** Box price = strike difference / (1 + r x t). Read the other way, the rate the
  option market is using = (strike difference / box price - 1) / t. In his buy example 10 / 9.50 over 3 months is
  about 21% a year against a 6% carry, which is why it was an arbitrage. For same-day and next-day index options the
  interest is far below one tick (at an assumed 5% a year, a 5-point box for one day is 0.0007 points), so the box
  should equal the strike difference to the cent and any gap is bid / ask width.
- **SPX is the clean case.** SPX options are European and cash-settled: no early assignment and no at-the-strike
  exercise dilemma, so the box is the discounted strike difference. SPY options are American, physically settled and
  pay dividends: the early-assignment and pin problems of pp. 425-427 and 433 apply to any SPY spread with a short
  in-the-money leg held to expiry. `part3.md` (pp. 602-603) has McMillan's own note that American cash-settled boxes
  trade above the strike difference.
- **Buying a box is lending; selling a box is borrowing.** A long box is paid in full and has defined risk, so it does
  not break the no-margin rule, but it is a deposit, not a trade: four commissions and four bid / ask spreads against
  an interest gain of cents. A short box is a loan and belongs with margin: outside the owner's rules.
- **Parity at one strike.** call - put = underlying - strike + carry on the strike - dividends. For 0DTE the carry is
  about zero, so at the strike equal to the price the call and put should cost the same; a persistent gap means the
  "price" used (for example SPY standing in for SPX, or a stale index print) is off.
- **Deep in-the-money call time value is mostly interest.** The interest play shows the floor: time value of a deep
  in-the-money call is about strike x r x t - dividends (plus the small value of the matching put). So the "cost" of a
  stock-replacement call is a financing charge, not overpricing. This fits the earlier result here that
  stock-replacement calls are steadier with a lower return per dollar at risk.
- **Pin risk for SPY spreads.** If SPY is near a short strike late on expiry day, the holder of that option can
  exercise or not after the close, and the spread can turn into a stock position overnight. McMillan's only clean
  cures are to roll or close before expiry. SPX has no such problem.
- **An option that looks expensive before a known event is pricing the event** (the 50 put at 10 before the tender
  drop, p. 443). The same reading applies to index options before scheduled news: the premium is the expected move,
  not a mispricing.

## Formulas and rules of thumb

| Item | Formula or rule | Page |
|---|---|---|
| Box value at expiry | higher strike - lower strike, for any final price | 431 |
| Buy-box test | call debit spread + put debit spread < strike difference - carry on the debit | 431, 433 |
| Sell-box test | call credit spread + put credit spread + interest earned > strike difference | 432-433 |
| Box carry | rate x box cost x time; example 0.06 x 9.50 x 3/12 = 0.14 | 431 |
| Rate implied by a box (my restatement) | (strike difference / box price - 1) / time in years | from 431-433 |
| Four-market check | sum of the four option markets at two adjacent strikes should straddle the strike difference (4.50 bid / 5.50 asked for 5 points) | 434 |
| Put-call parity | put = strike + call - underlying - fixed cost | 428 |
| Fixed cost | carrying charge - dividends | 428 |
| At-the-money gap | put = call - fixed cost | 428 |
| Interest play, maximum premium over parity | interest on the short-sale credit - dividends before expiry | 429 |
| Interest play profit | interest on credit - time value paid - dividends | 429 |
| Effective rate | rate at which a reversal (or conversion) breaks even; set 2-3 points away from the market rate (10% vs 12% for reversals, 14% vs 12% for conversions) | 425, 427 |
| At-the-strike doubt | exercise half the long options | 426 |
| Merger with limits: share ratio | stated price / acquirer price, between stated price / upper hook and stated price / lower hook (0.455 to 0.556 for 25 with hooks 55 and 45) | 439 |
| Hook hedge size | puts on the acquirer = target shares x maximum ratio / 100 (10,000 x 0.556 = 56 puts) | 441 |
| Two-tier tender value | accepted share x tender price + rest x after-price (0.5 x 70 + 0.5 x 40 = 55) | 442 |
| Put price before a known drop | at least strike - expected after-price (50 - 40 = 10) | 442-443 |
| Tender stock + put | buy 2 lots of stock and 1 put per lot expected back; $11,400 in, $12,000 out | 443 |
| Risk-arbitrage edge | 3 or 4 points a share; enough to cover public commissions | 444 |

## Strategy cards

| Name | Structure | When the author uses it | Risk (defined? margin?) | Adjustments / exit | Page |
|---|---|---|---|---|---|
| Long box | buy call bull spread + buy put bear spread, same strikes and expiry | total debit below strike difference after carry | Defined, paid in full, no margin; **[SCALE]**: cents of edge, four legs. For the owner it is a deposit, not a trade | hold to expiry; watch close at a strike and early assignment (not on SPX) | 430-431, 433 |
| Short box | sell call bear spread + sell put bull spread, same strikes | total credit plus interest above strike difference | A loan against spread collateral: **[MARGIN]** in my reading, outside the owner's rules | buy back at the strike difference at expiry | 432-433 |
| Interest play | short stock + long deep in-the-money call slightly over parity | high interest rates, no dividend before expiry | **[STOCK] [SCALE]** | exercise the call at expiry; big fall in the stock is a bonus | 429-430 |
| Reversal, rate-hedged | short stock + short put + long call, credit placed in matching paper | to lock the effective rate | **[STOCK] [MARGIN] [SCALE]** | roll to a later expiry or another strike if the stock nears the strike late | 425-427 |
| Butterfly / straddle equivalence arbitrage | call butterfly vs put butterfly; listed straddle vs synthetic straddle | only when some options have much larger markets | **[STOCK] [SCALE]**; not worth the time by his own account | - | 434 |
| Merger arbitrage, stock | long target, short acquirer in the deal ratio | believes the deal will close | **[STOCK]**; loses on both sides if the deal breaks | - | 436 |
| Merger arbitrage, put for the short | long target stock + long in-the-money put on the acquirer | acquirer hard to borrow or may rally | **[STOCK]** for the long leg; put leg is premium only | - | 436-437 |
| Merger with hooks | long target; short acquirer only near closing; or puts struck at the lower hook once the acquirer is below it | fixed-dollar deals with share-ratio limits | **[STOCK]** | ratio 0.556 puts per target share in his example | 438-441 |
| Any-and-all tender with protection | long target stock + long puts on it | large fall expected if the deal breaks | **[STOCK]** | skip puts if dear or far out of the money | 441 |
| Selling options into a tender | short out-of-the-money puts, or naked calls above the offer price | he warns against it | **[MARGIN]**, undefined | - | 441 |
| Two-tier tender stock + put | long 200 shares + 1 long put struck near the price | partial tender far above the after-price | **[STOCK]**; locked if the tender completes | exercise the put on the returned shares, or sell stock and put separately if the put keeps time value | 442-444 |
| Pairs trade, stock | long cheap stock, short dear stock of a related pair | relation stretched against history | **[STOCK]**; open-ended loss on a takeover of the short | exit on return to the norm | 444-445 |
| Pairs trade, options | long in-the-money call on the cheap one + long in-the-money put on the dear one | same, when both have in-the-money options | **[OK]** by structure (premium only), but two deep in-the-money options are a large outlay for a $5,000 account | exit on convergence; a big joint move can also pay | 445 |

## Testable rules for SPY / SPX

| Rule precise enough to code | Fits the no-margin rule? | Matches something already tested? | Data needed |
|---|---|---|---|
| Box filter: for strikes K1 < K2, same expiry, same timestamp, flag the quotes if (ask C(K1) - bid C(K2)) + (ask P(K2) - bid P(K1)) < (K2 - K1) x discount, or the bid-side sum exceeds it (p. 433) | yes: a data check, no trade | not a trade test. Worth running on any stand-in data set (SPY quotes used for SPX), since the late-day butterfly result here failed once real SPX quotes were used | 1-minute SPX / SPY chain quotes, both sides, a rate |
| Count real box arbitrage: minutes when the long box is executable below the discounted strike difference (pp. 431, 433) | long box yes (paid in full); short box no | not tested; expect about zero, as he says | SPX 1-minute chain |
| Twin spreads: on each signal day, price the call debit spread and the put credit spread at the same strikes at executable prices; take the one with the better net price; the box says mid prices must agree (pp. 430-433) | yes | the tests here found spreads and credit spreads earn less than the single call on dip days; the box says debit and credit versions at the same strikes cannot differ before costs, so any gap in a test is costs or quotes | chain quotes on signal days |
| Parity forward: for each expiry compute strike + call mid - put mid at the strike nearest the price; use it as the underlying price for that expiry; flag when it differs from the index print by more than the half spreads (p. 428) | yes: a data check | not tested as such | chain quotes, index price |
| Deep in-the-money call floor: time value of a call with delta >= 0.90 should be about strike x r x t - dividends + put value; skip the stock-replacement call when it costs clearly more (pp. 428-430) | yes | consistent with the stock-replacement result (steadier, lower return per dollar); the floor itself is not tested | SPY chain, rate, dividend dates |
| Pin risk: for a SPY spread, close by a fixed time on expiry day if the price is within a set distance of a short strike; no rule needed on SPX (pp. 425-427, 433) | yes | not tested; it is a risk rule, not an edge | SPY intraday prices, strikes |
| Pinning claim: on expiry days the close sits nearer a strike than chance when the day's range is small (p. 426) | yes if traded with long butterflies; but see next column | long same-day butterflies lose at every hour and dealer-gamma regimes gave no usable edge, so a pass here would still need to beat those results | SPY / SPX closes, strike grid, daily range |
| Index pair with long options: when the SPY / QQQ (or SPY / IWM) ratio is stretched against its history, buy an in-the-money call on the cheap one and an in-the-money put on the dear one; exit on return (p. 445) | yes by structure; capital-heavy for $5,000 (two deep in-the-money options), so narrow it or use smaller contracts | not tested; pays two time decays and two spreads, which was the main cost in the dip-buy tests | daily ETF prices, both chains |

## Cautions

- **Scope.** Nearly all of this section needs a stock position, short selling, exchange-member costs or millions in
  capital. McMillan says so himself (pp. 428, 446). None of it is a trade for a $5,000 no-margin options account; the
  value is in the pricing relationships.
- **Evidence.** Every example uses invented XYZ / LMN prices chosen to work, except one real anecdote (IBM, early
  1979, p. 429). No counts, no success rates. The pinning claim (p. 426) and the effect of arbitrage on stock prices
  (p. 435) are opinion; he says the studies proved nothing.
- **Dated.** Interest rates of 12% a year and 1% a month, 6% elsewhere; certificates of deposit as the hedge; Friday
  expiry with a Monday-morning stock problem; the plus-tick rule for short sales (p. 438); floor "spread orders" and
  "specialists". Today's daily expiries, penny-wide electronic quotes and near-zero commissions change the costs but
  not the identities.
- **American versus European.** The book's boxes are American stock options: early assignment and closing at a strike
  are real risks. SPX removes both. SPY keeps both, plus dividends.
- **"Riskless" is conditional.** His own list: extra or cut dividends, rate changes, early assignment, the close at
  the strike, and contract terms that do not match the underlying (p. 446).
- **Call-over-put gap.** His statement that at-the-money calls cost more than puts for carry reasons alone (p. 428)
  is about one strike and is parity. It does not explain the index skew between strikes (out-of-the-money puts dearer
  than out-of-the-money calls), which is a demand effect in implied volatility. My note.
- **Short tendering and tender mechanics** (p. 443) are legal rules as he describes them for his time; not checked
  against current regulation and not relevant to index options.
- **Scan problems.** Lost fractions in the CD and short-paper rates (pp. 425, 427-428), the IBM dollars (p. 429), one
  garbled share ratio (p. 441, clearly 0.556), the scrambled box tables (pp. 430-432, rebuilt from the prose), and the
  roll-to-another-strike example (p. 427), whose legs as printed do not form a hedged position.
- **Facilitation** is not covered here: the book defers it to Chapter 28 (p. 445).
