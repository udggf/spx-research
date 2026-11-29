# McMillan, "Options as a Strategic Investment" (5th ed.) - notes, part 5

**Covers:** Chapter 41 "Volatility Derivatives" (pp. 862-948), Chapter 42 "Taxes" (pp. 949-972, short summary only),
Chapter 43 "The Best Strategy?" (pp. 973-978), Postscript (pp. 979-980), Appendices A-F (pp. 983-1007: strategy
summary, equivalent positions, formulae, graphs, qualified covered calls, portfolio margin), Glossary (pp. 1009-1030,
skimmed) and Index (pp. 1031-1048, skimmed). Source lines 43,613-53,243 of `mcmillan_oasi.txt`.

**Not covered here:** the end of Chapter 40 (pp. 847-861, lines 42,900-43,612) belongs to the part before this one.
The detailed derivations of Black-Scholes, the Greeks (vega, theta), implied-volatility percentiles, probability and
expected return are in Chapters 28 and 36-40 (earlier parts). In this part those appear only as the Appendix C
formula list (badly garbled in the scan; see section 3) and one-line Glossary entries.

**Reader for:** a US$5,000 account, long options and defined-risk spreads only, no margin, no futures, no stock.
Tags used below: NEEDS MARGIN, NEEDS FUTURES, NEEDS STOCK, DEFINED RISK. "My note" marks my judgment, not the book.

## Key rules and facts

1. VIX options are priced off the same-month VIX future, not off VIX; VIX itself is "irrelevant" to their price until
   settlement (pp. 889-892). Greeks or implied volatility computed from spot VIX are wrong (p. 892).
2. A VIX option calendar spread is not a limited-risk spread: the two months have different underlyings. A 0.40 debit
   spread lost 18.30 points in Sep-Oct 2008 (pp. 892-893).
3. Only the front VIX future (and its options) follows a VIX spike; the 2009 months moved only +24% to +37% while VIX rose
   +226% in Sep-Oct 2008 (pp. 875-877). Stay in the near month and roll; never buy long-dated VIX options (p. 926).
4. Front premium = future minus VIX. Measure it "blended": weight front and second month by days left
   (0.95 / 0.05 the day after expiry, moving 5% a day in a 20-day cycle, 4% a day in a 25-day cycle) (pp. 870-871, 907-908).
5. Term structure slopes up in bull markets or with VIX low, down in bear markets with VIX high (pp. 871-873). A
   downward slope that persists through a rally marks a bear-market rally (p. 908). A slope that is too steep either
   way tends to flatten, with a market reversal (p. 873).
6. A VIX spike peak (fast rise in a falling market, then a quick reversal down) is an intermediate-term buy signal for
   stocks, whatever the level of the peak (p. 899). It is stronger when every VIX future is below VIX (pp. 875, 880).
   **Matches what worked on paper here** (SPY calls on multi-day dips, best with VIX >= 30).
7. Futures at a discount without a VIX peak is only a warning (10 Oct 2008: the peak came later) (pp. 877-878). Not
   every low has a spike: March 2009 had none (p. 880).
8. A very large front discount that starts to shrink sharply = market ready to rally (25 points Oct 2008, 10 points
   May 2010, 16 points Aug 2011) (p. 906).
9. A front premium above about 3-4 points was a sell signal in the 2007-08 bear market (4.63 on 21 Dec 2007, then
   -230 SPX points in a month). **He says it stopped working after March 2009**: in bull markets large premiums are
   normal and mean nothing (pp. 904-906).
10. Confirmation: market down with VIX rising = bearish phase; market down with VIX flat = probably temporary;
    market up with VIX falling = bullish; market up with VIX rising = suspect (p. 900).
11. "Too low" set-up: VXO closes below 10 and VIX below 10.30; in nine cases 1993-2007 SPX fell about 1% (once 3.3%)
    within about 1-8 trading days; take profits on the first sharp down day (pp. 902-903).
12. VIX / SPY hedge: when the front future is 2.0 or more points from VIX, buy calls on both (future at a discount)
    or puts on both (future at a premium); VIX options per SPY option = (SPY price x SPY 20-day HV) /
    (VIX future x its 20-day HV), usually about 2 (pp. 936-939). DEFINED RISK.
13. In that hedge, convergence gives small profits and violent moves give the large ones; take partial profits and
    re-centre when one side builds a big delta; the whole debit is at risk (pp. 940-941).
14. Buying one-month VIX calls three strikes out of the money every month and holding to the last day made about
    +$2,000 per contract Feb 2006 - Aug 2011 after a -$1,300 low in Aug 2008; do it "without fail", do not time it
    (pp. 915-917). DEFINED RISK. One sample that contains 2008.
15. There is no "fair value" of an option and no reliable "cheap" level of VIX: cheap or dear is only relative to past
    readings, and a high reading is usually justified by an event (pp. 864, 917).
16. VIX's own 100-day volatility has a median near 90% (range 60-150%) (p. 894). VIX options carry a forward
    (positive) strike skew, the mirror image of SPX's negative skew (pp. 897-898, 942).
17. With VIX at or above 30 and a fall more likely than a further rise, his skew-friendly trade is a put backspread
    (buy 2 at-the-money puts, sell 1 in-the-money put for a credit) (pp. 945-947). DEFINED RISK. The call ratio spread
    (buy 1, sell 2 higher) NEEDS MARGIN.
18. Defined-risk substitute for a futures calendar spread: in-the-money call in the month you want long plus
    in-the-money put in the month you want short (pp. 934-935).
19. SPX puts 10% out of the money, 3 months, rolled quarterly, cost about 1.4% of the index a year over 1997-2010
    (worst running total -32%); the usual quote is 2-3% a year (pp. 919, 922-923). He rejects put spreads as
    protection because the protection is capped (p. 919).
20. As a portfolio hedge he prefers one-month VIX calls three strikes out of the money: 0.35 x (percentage hedged)
    calls per $100,000 of volatility-adjusted stock, percentage 10 to 20 (so 3.5 to 7 calls) (pp. 925-927). NEEDS STOCK
    to make sense.
21. Seasonal shape of VXO 1989-2010: low near 1 July, rise into October, fall into year end (pp. 866-867).
22. Chapter 43: there is no single best strategy; suitability (can you live with the worst case?) decides (pp. 973-978).
23. His mathematical ranking: (1) strategies that collect much time premium - ratio writes, ratio spreads, straddle
    writes, naked calls rolled for credits - all NEED MARGIN; (2) limited risk with an occasional large profit - T-bill
    plus options, calendar and diagonal combinations; (3) limited profit with a fair chance - covered writes (NEED STOCK), deep
    in-the-money debit spreads, neutral calendars, butterflies; (4) last, speculative option buying and spreading
    (pp. 976-977).
24. Within buying, in-the-money purchases outrank out-of-the-money ones; time decay dominates the long run; keep
    speculative option buying to 15-20% of assets (pp. 975, 977). **Matches the tests here** (decay eats half of the
    dip-buy gain; deep in-the-money calls are steadier).
25. Appendix C fixes the working formulas: Black-Scholes call, delta = N(d1), gamma, probability of finishing below a
    price = N(ln(q/x) / v_t) with v_t = v x sqrt(t), neutral ratio = delta long / delta short (pp. 989-996). The
    probability and v_t formula images are garbled in the scan (not verified against the scan).

## Chapter notes

### Chapter 41 - Volatility Derivatives (pp. 862-948)

**Argument.** Since 2004 (VIX futures) and 2006 (VIX options) volatility can be traded directly. McMillan's view:
(a) VIX and its futures give market-timing information, (b) VIX options are priced off the futures, not off VIX, and
this breaks the usual calendar-spread logic, (c) out-of-the-money one-month VIX calls are the best crash hedge for a
stock portfolio, (d) a "VIX/SPY hedge" (same-type long options on both) is his preferred way to trade a large gap
between VIX and its front future. Evidence throughout is charts, a handful of dated episodes (Feb 2007, Aug 2007,
Oct 2008, May 2010, Aug 2011) and a few simple simulations; no significance tests.

**Definitions and facts**
- Historical volatility = standard deviation of daily percentage price changes; variance = volatility squared (p. 863).
- Implied volatility has no closed formula; it is found by iteration (p. 863). There is no single "fair value": it
  depends on the volatility estimate (p. 864).
- Daily, volatility moves opposite to the underlying about 75% of the time (p. 863); VIX moves opposite to the
  market about 75-80% of days (p. 900).
- VIX history: 1993 original (4 OEX series; now called VXO); 2003 new VIX from the "strips" of SPX options in the two
  front months, all strikes with a bid and offer; both are 30-day measures (pp. 864-865).
- Seasonality (VXO 1989-2010 average by trading day, Figure 41-1): slight rise in January, peak in March, yearly low
  near 1 July, strong rise through late summer into October, then a fall back almost to the July low by year end.
  He says it is not a strategy by itself but that buying volatility in late spring / early summer and selling it in
  the fall is "plausible" (pp. 866-867). Dated; an average of 22 years.
- VIX futures: $1,000 a point; exchange minimum margin then $4,000; expire on the Wednesday that is 30 days before
  the next month's SPX expiry; settle in cash to a special opening calculation (symbol VRO) using only the SPX strip
  that expires 30 days later (pp. 868-869). Settlement can jump far from the prior close, so close positions before
  expiry (p. 870). NEEDS FUTURES + MARGIN.
- Premium / discount = future minus VIX. Use a **blended** front premium so it does not jump at expiry:
  weight on front month = days left / days between the two expiries; e.g. 20 trading days between expiries, first day
  after expiry: 0.95 x front premium + 0.05 x second premium; weights move 5% a day (4% a day with 25 days)
  (pp. 870-871, 907-908). Printed check: 0.95 x 28.00 + 0.05 x 30.75 = 28.14; minus VIX 24.38 = 3.76 (p. 908).
  (The first worked example on p. 871 prints 2.125 for 0.95 x 1.95 + 0.05 x 4.45; my arithmetic gives 2.075.)
- Term structure: upward slope (futures above VIX, each month higher) in bull markets or when VIX is low;
  downward slope in bear markets with VIX high (pp. 871-873, 908). A slope that is "too steep" either way tends to
  flatten, with the stock market reversing at least for a while (p. 873).
- Why futures lag VIX in a spike: VIX uses the two nearest SPX strips; each future uses only the strip 30 days past
  its own expiry. 8 Aug 2011: VIX 48, Aug future 36.55, Sep future 30.20 (pp. 873-874).
- Only the front contract tracks a VIX spike. Feb 2007: VIX +79%, front +28%, far months +0.3 to +7%. Jul-Aug 2007:
  VIX +98%, front +83%, later months about +30%. 3 Sep - 10 Oct 2008: VIX +226%, rolled front +186%, Oct +146%,
  Mar-09 +24% (Tables 41-2 to 41-4, pp. 874-877). Rule: to mimic VIX stay in the near month and keep rolling.
- Variance futures: settle to 90-day realised SPX variance, $50 a point, illiquid, "a great disappointment"
  (pp. 880-881). Not usable.
- Volatility ETNs: VXX (two front futures, rolled daily), VXZ (months 4-7), XIV (inverse), TVIX (2x). With an upward
  term structure the daily roll loses money, so VXX falls behind VIX; with a downward slope it gains
  (pp. 884-888). His rule: be long VXX only when futures are at a discount to VIX, long XIV when at a premium;
  for plain speculation the futures are better than VXX (pp. 888-889). DATED: XIV was terminated in Feb 2018 and
  TVIX delisted later (my note, not in the book).
- VIX options: cash settled to VRO, same Wednesday expiry, European (exercise style is not stated on these pages;
  not verified against the scan). **They are priced off the same-month VIX
  future**, so VIX itself is "irrelevant" until the last moment (pp. 889-892). Example 24 Feb 2006: VIX 11.46, the
  15-strike puts Mar 3.00 / Apr 2.55 / May 2.00 look below parity against VIX but are normal against futures
  12.10 / 12.76 / 13.86. 10 Oct 2008: VIX 69.96; 25-strike calls Oct 31.60, Nov 13.70, Dec 10.00 against futures
  56.71 / 38.30 / 33.78.
- Most broker platforms computed VIX option Greeks and implied volatility from VIX, which is wrong (p. 892).
- Volatility of VIX: 100-day historical volatility median about 90% (range 60-150%); 20-day 40-270% (pp. 893-894).
  Futures are less volatile and each later month less so (20-day HV on 22 Jul 2010: VIX 100%, Aug 56%, Sep 45%,
  Oct 41%, Nov 39%, Dec 37%, Jan 36%, Feb 35%; Table 41-9, p. 897).
- Skews in VIX options: a permanent horizontal skew (near months higher implied volatility: not an edge because the
  months have different underlyings) and a **forward (positive) vertical skew** (higher strikes have higher implied
  volatility), the mirror of SPX's negative skew (pp. 896-898, 941-942).

**Directional signals from VIX (pp. 898-908)**
- A spike peak in VIX (fast rise during a sharp market fall, then a quick reversal down) is an intermediate-term buy
  signal for stocks. The level of the peak does not matter (the 1994 peak was near 20) (p. 899).
- It is "even more conclusive" when all VIX futures trade at a discount to VIX at the peak (pp. 875, 880). But
  futures all at a discount is only a warning that a buy signal is near, not the signal itself: on 10 Oct 2008 VIX did
  not peak until later (pp. 877-878). Not every low has a spike (March 2009 did not) (p. 880).
- Rallies after the peaks of Aug 2007, Nov 2007, Jan 2008, Mar 2008, Jul 2008 were each at least 100 SPX points
  (p. 879). Anecdotal list.
- Trend confirmation: market down + VIX rising = bearish phase to respect; market down + VIX not rising = decline
  probably temporary; market up + VIX falling = bullish confirmation; market up + VIX rising = suspect (p. 900).
  He adds a counter-case: Aug 2011, VIX stayed low early in the fall and then doubled (p. 901).
- VIX makes "rounding bottoms and spike tops"; SPX the opposite. VIX rarely goes below 10; range roughly 10-50
  (pp. 899, 902).
- Extremely low volatility = buy volatility (straddles, or VIX calls / SPX puts as protection), but it can stay low a
  long time (pp. 901-902).
- "Too low" system: VXO closes below 10 and VIX below 10.30. Nine occurrences 1993-2007 (Table 41-10, partly
  garbled): a sharp SPX fall of about 1% within roughly 1-8 trading days each time (largest 50.3 points / 3.3% after
  14 Feb 2007), small drawdowns while waiting. Exit: take profits on the first big down day or use a tight trailing
  stop (pp. 902-903). Nine cases, all read after the fact.
- Front-future premium as a sell signal: with VIX not low, a front premium above about 3-4 points is unusual
  (Dec 2007: 4.63 on 21 Dec, above 3.00 from 20 to 26 Dec; SPX then fell 230 points in under a month; similar in
  May 2008). **He states it stopped working in the bull market after March 2009**: large premiums are normal in bull
  markets and mean nothing; treat them as sell signals only inside a bear market (pp. 904-906).
- Extreme front discount that starts to shrink sharply = market ready to rally (discount 25 points Oct 2008, 10 points
  May 2010, 16 points Aug 2011) (p. 906).
- He does not trust chart indicators (Bollinger Bands, MACD, put-call ratios) applied to VIX itself (p. 915).

**Strategies**
1. *VIX futures calendar spread as a market bet* (pp. 908-912). Bullish: buy second month, sell front. Bearish: buy
   front, sell second. He says the spread follows the market "more than 75% of the time". Margin then $625 a spread
   ($1,000 a point). Example 17-24 Sep 2007: bought Nov 22.83 / sold Oct 24.33 (-1.50), closed at +0.21, gain 1.71
   points = $1,710. NEEDS FUTURES + MARGIN; unlimited risk (Sep-Oct 2008 the Nov-Oct spread moved 18.65 points
   = $18,650 against, p. 935).
2. *Spread when a large discount / premium exists near expiry* (pp. 912-915). If the front month is within about a
   week or two of expiry, VIX pulls the second month as well, so trade second vs third month (10 Oct 2008: buy Nov /
   sell Dec at 4.52, widened to 8.62 by October expiry and to 14.00 later; 11 Oct 2010: buy Dec / sell Nov at 1.95,
   reached 2.50-2.90). With three weeks or more left the pull is mostly on the front month. Two examples.
   NEEDS FUTURES + MARGIN.
3. *Perpetual out-of-the-money VIX call buying* (pp. 915-917). Buy one-month VIX calls three strikes out of the
   money (a strike = 2.5 points when VIX is below 30, 5 points above 30, measured from the same-month future), hold
   to the last trading day, roll. From Feb 2006 to Aug 2011 one contract a month made about +$2,000 before
   commissions, after a worst loss of about -$1,300 by Aug 2008. He warns it may not hold over 10-12 years. Do not
   try to time it by "cheap" VIX (Sep 2008: VIX 36 looked dear and then went to 69-80). Same test on IBM calls and
   puts over 10 years lost. DEFINED RISK (long options). One 5.5-year sample that contains 2008.
4. *VIX option calendar spread - the trap* (pp. 892-893). 8 Sep 2008: buy Nov 25 call 2.15 / sell Oct 25 call 1.75
   for 0.40. 10 Oct 2008: Oct 31.60, Nov 13.70: spread at -17.90, loss $1,830 on a $40 "risk". The two legs have
   different underlyings. Brokers now ask naked margin for the short leg. NOT DEFINED RISK. Avoid.
5. *VIX calendar combination* (pp. 934-935). Defined-risk substitute for the futures spread: buy an in-the-money
   call in the month you want long and an in-the-money put in the month you want short. 8 Sep 2008: Nov 20 call 5.00
   + Oct 27.5 put 4.30 = 9.30 ($930 maximum risk). 10 Oct 2008: call 17.70, put 0: +$840 (90%) while the futures
   spread lost $18,650. Profits either from the spread moving as planned or from a large move of both months.
   DEFINED RISK.
6. *VIX / SPY hedged position* (pp. 935-941). Entry: front VIX future differs from VIX by 2.0 points or more in calm
   times (much larger gaps in panics are better). Future at a **discount**: buy calls on both VIX and SPY. Future at
   a **premium**: buy puts on both. Use front-month, slightly in-the-money options with similar deltas.
   Quantity ratio (VIX options per SPY option) = (SPY price x SPY 20-day HV) / (VIX future price x future's 20-day HV),
   the general two-underlying hedge ratio (V x P x U x D of one side over the other; the printed formula is garbled).
   Usually about 2 VIX options per SPY option, but compute it each time. Examples: (120 x 28) / (26 x 49) = 2.63,
   about 5 to 2 (the text gives the future as 25 but the arithmetic uses 26); (140 x 15) / (22 x 48) = 1.99;
   (112 x 50) / (34 x 82) = 2.01. Worked trade: 10 VIX Oct 32.5 calls at 3.70 + 5 SPY Oct 111 calls at 5.90 = $6,650;
   a week later VIX future 52, call 20.50, SPY 90.75, SPY call 0: +$13,850. Exit when VIX and the future converge;
   take partial profits and re-centre if one side builds a large delta; trailing stop on the winning side.
   Risk: the whole debit, if VIX and SPY stop moving opposite or nothing moves (e.g. market rallies, VIX falls, both
   calls lose). The put version suffers less from a falling VIX. He calls it like owning a straddle on the market with
   an edge from the gap. DEFINED RISK (long options only), but two premiums decay.
7. *VIX ratio spreads and backspreads* (pp. 941-947).
   - Call ratio spread (buy 1 July 25 call 1.75, sell 2 July 30 calls 1.05; credit 0.35; best 5.35 at 30; upside
     break-even 35.35): uses the forward skew (buy 108% IV, sell 122%). One call is naked: NEEDS MARGIN, unlimited
     risk in a crash. Defined-risk form: add a further call (a butterfly), which he says probably loses the appeal.
   - Put ratio spread (buy 1 July 20 put 1.30, sell 2 July 18 puts 0.50; debit 0.30; profit 16.30-19.70): against
     the skew; one naked put: NEEDS MARGIN. He sees little use for it.
   - Put backspread (VIX 37.81, Nov future 36.30: buy 2 Nov 37.5 puts 4.80, sell 1 Nov 45 put 10.70; credit 1.10;
     downside break-even 31.10; maximum loss $640 at 37.5): with the skew; used with VIX at or above 30 when a fall
     is more likely than a further rise. If nothing moves, exit by about the 1st of the expiry month (book: by
     "November 1st or so" for the November spread; roughly two weeks before VIX expiry is my reading). DEFINED RISK
     (requirement = strike difference minus credit), but it is still a spread requirement.
   - 2 x 1 call backspread as "no-cost" protection (VIX 17, July future 20.25: buy 2 July 32.5 calls 0.80, sell 1
     July 25 call 1.60; maximum loss $750 at 32.5; upside break-even 40): open two months out, roll one month out.
     His verdict: worse than a plain front-month call in a real crisis (second-month future lags: Oct 2008 future 56
     vs Nov 38), pays only above about 31-32, and ties up $500 vs $60 (pp. 930-933). (The text prints "October 2010"
     for this episode; the prices are those of October 2008.)

**Portfolio protection (pp. 918-933)** - needs a stock portfolio; listed here because the numbers are useful.
- Six macro methods: index puts; index put spreads (he does not recommend them: the protection is capped); selling
  index calls (BXM); collars; short index futures; volatility derivatives (pp. 918-920).
- Cost of SPX puts 10% out of the money: about 2-3% a year on average (p. 919). Simulation Jan 1997 - mid 2010,
  3-month puts 10% out, bought at quarterly expiries and held to expiry: cumulative cost about 18% of SPX value
  (about 1.4% a year, not compounded); worst point about -32% in late summer 2008 (pp. 922-923). Puts paid only in
  2001-02 and Q4 2008; in Q3 2007 they were profitable mid-quarter and still expired worthless.
- Number of SPX puts = volatility-adjusted portfolio value / (100 x strike); adjusted value of each holding = dollar
  value x (stock volatility / SPX volatility) (pp. 923-924).
- VIX calls are a better hedge than SPX puts because the protection is "dynamic": a fixed SPX put strike drifts far
  out of the money after a rally, a VIX call strike does not (pp. 921, 933).
- Sizing: hedge 10-20% of the adjusted value (Merrill Lynch study 10%; later studies nearer 20%).
  Quantity = percentage x NAV / (100 x strike), e.g. 10% x $10,000,000 / (100 x 20) = 500 calls, costing under 1.00
  each = under 0.5% of the portfolio (p. 925). Refined rule: buy one-month VIX calls three strikes out of the money
  (from the future's price); calls per $100,000 of adjusted value = percentage x 0.35 (20% -> 7 calls); he prefers
  20 or more (p. 927). No reason to buy longer-dated VIX options (p. 926). (The p. 926 payoff example prints
  $222,000 / 2.2% for 500 calls x $400; that product is $200,000.)
- No-cost SPX collar: best with long-dated options, low dividends, high volatility (June 2007: SPX about 1515, buy
  Dec 2009 1450 put 107.6, sell Dec 2009 1700 call 118.8). After a fall, take the credit and re-collar lower, or buy
  out-of-the-money puts, or leave it open (pp. 928-929). VIX collar: buy VIX calls, sell VIX puts (VIX 23.50: buy
  Nov 30 calls 0.90, sell Nov 20 puts 1.00) (pp. 929-930). The short put NEEDS MARGIN.

**Risks he names:** settlement jumps at VIX expiry; far-month futures barely respond; term-structure roll drag on
long-volatility products; broker Greeks wrong for VIX options; the VIX/SPX inverse relation is not guaranteed.

**On "cheap or dear" volatility in this chapter.** The percentile method is in Chapters 36-39 (earlier parts). Here
he adds only: high or low can be judged only against past readings (p. 864); a level that looks too high usually has
a reason (earnings, FDA ruling, takeover, a falling market) (p. 864); and for VIX no fixed "cheap" level worked
(below 20 failed in 2006-07; 36 in Sep 2008 was still a buy) (p. 917).

### Chapter 42 - Taxes (pp. 949-972) - short summary

US federal tax rules as of about 2012, for US taxpayers. Not usable as advice; of no use to a non-US resident.
- Options are capital assets. Bought options: gain or loss short-term unless held over one year. Written options
  closed or expired: always short-term (pp. 949-953).
- Exercise / assignment folds the premium into the stock's cost or sale price (Table 42-1, p. 951).
- "60/40 rule" (Section 1256): non-equity options (broad index options such as SPX, futures options) and futures are
  marked to market at year end, and the net gain or loss is treated as 60% long-term / 40% short-term whatever the
  holding period (pp. 953-954). SPY options are equity options and do not get this (my note; check current law).
- Covered writing and holding periods: out-of-the-money calls do not affect the stock's holding period; "qualified"
  in-the-money calls suspend it; calls too deep in the money eliminate it (pp. 956-959; tables in Appendix E).
- Wash-sale rule: a loss is disallowed if a substantially identical security, or a call on it, is bought within 30
  days before or after (pp. 963-964). Buying a put on stock held short-term wipes out its holding period unless the
  put is "married" (pp. 964-965).
- Ways to push a gain into the next tax year (buy an opposite in-the-money option, spread it, or offset with stock)
  (pp. 966-969). His closing rule: never let tax tactics override sound position management (p. 972).

### Chapter 43 - The Best Strategy? (pp. 973-978)

**Argument.** No strategy is best for everyone. Two things decide: knowing the strategy, and suitability (your
finances and how you react to the worst case).

- Three families (pp. 973-974): (a) directional and aggressive - outright calls or puts, low-debit bull and bear
  spreads; (b) directional but conservative - covered writing, large-debit in-the-money bull or bear spreads (small
  errors still pay, big errors cost a large percentage); (c) volatility trading. If the net change in the market
  is small: ratio writing, delta-neutral ratio spreads, straddle and strangle writing (these three NEED MARGIN),
  neutral calendars, butterflies.
  If options are cheap and movement is expected: straddle and strangle buys, backspreads, reverse hedges (short
  stock plus calls: NEEDS STOCK + MARGIN). Covered writing in (b) NEEDS STOCK.
- Calendars and diagonals straddle the families: neutral at first, directional after the near option expires; the
  short sales can pay for the long option (p. 974).
- To be avoided by most investors: naked writing of options for fractional prices, and covered or ratio put writing
  (p. 974).
- His stated preference: limited risk with a chance of a large profit, even if that chance is small, because one or
  two big wins can pay for a string of small losses. Examples: diagonal put-and-call combinations (Chs. 23-24) and,
  simplest, T-bills plus option purchases (Ch. 26) (p. 974).
- Equivalent positions have the same dollar profit graph but different capital and percentage risk (call = stock +
  put; straddle = stock + 2 puts = short stock + 2 calls) (pp. 974-975; Appendix B).
- By investor type (pp. 975-976): conservative - covered writing; aggressive - outright purchases, but with only
  15-20% of assets; in between - spreads, especially low-debit directional calendars, and T-bill/option; wealthy and
  aggressive - credit strategies (straddle and combination writing, ratio writing), which need "staying power"
  (NEED MARGIN).
- Suitability test: imagine the worst case in advance (T-bill/option with 10% of assets at risk a year can still be
  down 15-20% after three or four bad years) and ask how you would react (p. 976).
- **Mathematical ranking** (pp. 976-978), best first:
  1. Strategies taking in large time premium: ratio writing, ratio spreading, straddle writing, naked call writing
     (only with the roll-for-credits follow-up); ratios must be delta-neutral. All involve naked options and need
     substantial capital. NEEDS MARGIN. Nearest defined-risk forms (my note): iron condor / iron butterfly, or a
     ratio spread with a bought wing; these give up most of the premium; the iron butterfly was negative to
     break-even after the spread in the same-day test here and -$13 a butterfly in the next-day test (the iron
     condor itself was not tested).
  2. Limited risk with occasional large profit: T-bill/option; selling near-term options against longer-term ones
     (calendar combination, calendar straddle, diagonal butterfly, bullish call or bearish put calendars). Frequent
     small losses, rare large gains. Limit to 15-20% of the portfolio. DEFINED RISK.
  3. Limited profit with a reasonable probability: covered writing (NEEDS STOCK), large-debit in-the-money bull or
     bear spreads, neutral calendars, butterflies. DEFINED RISK (spreads).
  4. Lowest: speculative buying and spreading. In-the-money purchases (and the in-the-money combination) outrank
     out-of-the-money ones. Reason: time premium bought must decay, and chances of large gains and losses are about
     equal, so decay dominates. Exception he grants: traders who really can predict direction.
- All of these carry heavy commissions relative to size (p. 977). Dated as to level, still true as to bid / ask spread.
- The ranking is asserted, not shown: no data, no simulation in this chapter. It rests on expected-return work in
  Chapter 28.

**Postscript (pp. 979-980).** Options are neither aggressive nor conservative by themselves; the investor is. Have a
follow-up plan before entry (what you do if the underlying rises or falls).

### Appendices (pp. 983-1007)

- **A, Strategy summary (pp. 983-984).** Table A-1 classes every strategy by outlook and by limited / unlimited risk
  and reward. The scan scrambles the rows against the columns, so I do not transcribe it. Two cautions from the text:
  calendar and diagonal positions have limited profit until the near option expires; "limited risk" can still mean
  100% of the money put in (option purchases, bull, bear and calendar spreads).
- **B, Equivalent positions (pp. 985-986).** Call = long stock + long put. Put = short stock + long call. Long stock =
  long call + short put. Naked put write = covered call write. Bull call spread = bull put spread; bear call spread =
  bear put spread. Straddle buy = short stock + 2 calls = long stock + 2 puts. Ratio call write = straddle write.
  All four butterflies (calls, puts, iron both ways) are equivalent; the "butterfly combination" (bull call spread at
  the two lower strikes + bear put spread at the two higher strikes) = a protected straddle write (short straddle,
  long wings).
- **C, Formulae (pp. 987-996).** See section 3. Most formula images are garbled in the scan.
- **D, Graphs (pp. 997-1000).** Profit-graph thumbnails; unreadable in the scan.
- **E, Qualified covered calls (pp. 1001-1003).** US tax tables. NEEDS STOCK. Not relevant.
- **F, Portfolio margin (pp. 1005-1007).** From 2 April 2007: accounts approved for naked options with at least
  $100,000 ($150,000 without real-time margining) are margined on the worst loss over a fixed price range, valued at
  10 equally spaced points: +/-15% for stocks and narrow indices, +/-10% for broad non-high-cap indices, +6% / -8%
  for high-cap broad indices (SPX), minimum $37.50 a contract. Example: covered write on IBM at 106 drops from $5,150
  to $1,440 a 100 shares. Biggest reductions: protective puts, collars, short calendars; smallest: vertical spreads,
  long calendars. Out of reach for a $5,000 account.

### Glossary and Index (pp. 1009-1048, skimmed)

One-line definitions only. Useful ones: delta (price change per 1-point move; also read as the hedge ratio); gamma
(change of delta per 1-point move); "gamma of the gamma"; theta (decay per day); vega (price change per 1 percentage
point of volatility); rho (per 1% of interest rate, matters for long-dated or in-the-money options); delta-neutral
spread (ratio = delta of the bought option / delta of the written option); expected return (what an investor would
earn on average if the identical investment were repeated many times; p. 1016); forward (positive) skew = lower
strikes have lower implied volatility, reverse (negative) skew = the opposite; term structure (contango in bull
markets, backwardation in bear markets). Dated entries: expiration "the Saturday after the third Friday"; weekly
options described as a limited list expiring on Fridays.

## Formulas and rules of thumb

Notation (p. 987): x stock price, s strike, c call price, p put price, r interest rate, t time in years, v annual
volatility, B break-even, U / D upside / downside break-even, P maximum profit, R maximum risk. "Scan" = the printed
formula is unreadable in the machine text and I give the standard form that fits the legible fragments; check it
against the Chapter 28 / 40 notes before relying on it.

| Item | Formula or rule | Page | Note |
|---|---|---|---|
| Black-Scholes call | c = x N(d1) - s e^(-rt) N(d2); d1 = [ln(x/s) + (r + v^2/2) t] / (v sqrt(t)); d2 = d1 - v sqrt(t) | 989 | Scan partly garbled; standard form |
| Delta (call) | N(d1) | 989 | Legible |
| Gamma | e^(-d1^2 / 2) / (x v sqrt(2 pi t)) | 992 | Scan; denominator fragment "x v sqrt(2 pi t)" legible |
| Vega, theta | Not in Appendix C; defined in Ch. 40 | - | See earlier part |
| Cumulative normal N() | y = 1 / (1 + 0.2316419 abs(z0)); z = 0.3989423 e^(-z0^2 / 2); a = 1 - z (1.330274 y^5 - 1.821256 y^4 + 1.781478 y^3 - 0.3565638 y^2 + 0.3193815 y); N = a if z0 > 0, else 1 - a | 991 | Coefficients legible; the constant in y is unreadable in the scan (0.2316419 is the standard value) |
| Put from call (arbitrage model) | p = c + s - x + dividends - carrying cost; carrying cost = s r t (simple) or s [1 - (1 + r)^(-t)] | 993 | Legible |
| Black model (futures options) | call = e^(-rt) x Black-Scholes with r = 0 and the future f as underlying; put = call - e^(-rt) (f - s) | 988 | NEEDS FUTURES only if futures options are traded; the same idea prices VIX options off the VIX future |
| Volatility over a period | v_t = v x sqrt(t) (not verified against the scan) | 996 | Only the lead-in sentence is legible; the formula image is garbled; standard form |
| Historical volatility | Standard deviation with n - 1 divisor (not verified against the scan); legend: x_i daily close, mean, n observations | 996 | Formula image missing; p. 863 defines it on daily percentage changes |
| Future price after a move of "a" standard deviations | q = x e^(a v_t), a normally between -3 and +3 | 992 | Mostly legible |
| Probability stock below q at time t | P(below q) = N( ln(q / x) / v_t ); P(above q) = 1 - P(below q) | 993 | First line garbled, second legible. No drift or interest term |
| Expected return | No formula in this part; Glossary definition only | 1016 | Method is in Ch. 28 |
| Neutral ratio, stock vs option | 1 / delta of the option (options per 100 shares) | 991 | NEEDS STOCK |
| Neutral ratio, spread | delta of long option / delta of short option = number of short options per long option | 992 | NEEDS MARGIN when more are sold than bought |
| Equivalent stock position | ESP = unit of trading (100) x delta x number of options | 992 | Use to add up position delta |
| Equivalent futures position | EFP = delta x number of options | 992 | - |
| Index future fair value | index x (1 + r t) - present worth of dividends | 992 | Scan prints "+"; minus is the standard form |
| Present worth | future amount / (1 + r)^t | 993 | - |
| Annualized risk (T-bill / option) | Sum over positions of INV_i x 360 / H_i (INV = % of assets in options, H = holding period in days) | 988 | Scan garbled; standard form from Ch. 26 |
| Bull spread, calls (s1 < s2) | R = c1 - c2; P = s2 - s1 - R; B = s1 + R | 989 | Scan garbled |
| Bull spread, puts | P = p2 - p1; R = s2 - s1 - P; B = s2 - P | 989 | Legible |
| Bear spread, calls | P = c1 - c2; R = s2 - s1 - P; B = s1 + P | 988 | Legible in part |
| Bear spread, puts | R = p2 - p1; P = s2 - s1 - R; B = s2 - R | 988 | Scan unreadable; standard |
| Butterfly (s1 < s2 < s3, equal wings) | All calls: R = c1 + c3 - 2 c2. All puts: R = p1 + p3 - 2 p2. Iron (put bull + call bear, a credit): P = c2 + p2 - c3 - p1. Call bull + put bear: R = c1 + p3 - c2 - p2 - s3 + s2. Then P = s3 - s2 - R; D = s1 + R; U = s3 - R | 989-990 | Partly garbled |
| Iron condor (s1 < s2 < s3 < s4) | P = c3 - c4 + (p2 - p1); R = s4 - s3 - P; upside B = s3 + P; downside B = s2 - P | 990 | Legible |
| Straddle buy | R = p + c; U = s + R; D = s - R | 995 | Legible in part |
| Strangle ("combination") buy, s1 < s2 | Out of the money: R = c2 + p1. In the money: R = c1 + p2 - s2 + s1. D = s1 - R; U = s2 + R | 990 | Scan prints P for R in the break-evens |
| Ratio call spread (buy n1 at s1, sell n2 at s2) | R (downside) = n1 c1 - n2 c2; P = (s2 - s1) n1 - R; U = s2 + P / (n2 - n1) | 994 | NEEDS MARGIN |
| Ratio put spread (buy n2 at s2, sell n1 at s1) | R = n2 p2 - n1 p1; P = n2 (s2 - s1) - R; D = s1 - P / (n1 - n2) | 994 | NEEDS MARGIN |
| Blended VIX futures price | w x front + (1 - w) x second, w = trading days left to front expiry / trading days between the two expiries | 870-871, 907-908 | Premium = blended price - VIX |
| VIX future expiry | Wednesday 30 days before the next month's SPX monthly expiry | 868 | Still the monthly rule |
| Two-underlying hedge ratio | (V1 x P1 x U1 x D1) / (V2 x P2 x U2 x D2): volatility, price, unit, delta | 937 | Printed formula garbled; reconstructed from the worked examples |
| VIX options per SPY option | (SPY price x SPY 20-day HV) / (VIX future price x future 20-day HV), with equal deltas | 938-939 | About 2 historically |
| SPX puts to hedge a portfolio | sum over stocks of [dollar value x stock volatility / SPX volatility] / (100 x strike) | 923-924 | NEEDS STOCK |
| VIX calls to hedge | percentage x NAV / (100 x strike); or 0.35 x percentage per $100,000 adjusted value; percentage 10-20 | 925, 927 | NEEDS STOCK |
| "Three strikes out of the money" for VIX calls | The third listed strike above the same-month future: strikes counted 2.5 apart when VIX < 30 (future 18 -> 25 call), 5 apart when VIX > 30 (future 35 -> 50 call) | 916, 926 | p. 926 words it as "at least" 7.5 / 15 points out of the money; the p. 916 example is 7 points |
| Cost of index insurance | 10% out-of-the-money SPX puts: 2-3% a year typical; 1.4% a year realised 1997-2010 | 919, 923 | One simulation |
| VIX facts | Opposite to SPX on 75-80% of days; rarely below 10; usual range 10-50; 100-day HV median 90% | 894, 899-900 | Dated |
| Speculative buying cap | 15-20% of assets | 975 | p. 977 gives the same 15-20% cap for the rank-2 strategies (near-term options sold against longer-term ones) |

## Strategy cards

| Name | Structure | When the author uses it | Risk (defined? margin?) | Adjustments / exit | Page |
|---|---|---|---|---|---|
| VIX / SPY hedged position, discount case | Buy front-month slightly in-the-money VIX calls and SPY calls, about 2 VIX per SPY by the ratio formula | Front VIX future 2.0+ points below VIX (bigger gaps in panics) | DEFINED RISK: both premiums | Close on convergence; partial profits and re-centre when one side has a large delta; trailing stop on the winner | 935-941 |
| VIX / SPY hedged position, premium case | Buy VIX puts and SPY puts, same ratio | Front VIX future 2.0+ points above VIX | DEFINED RISK | Same; hurt less by a falling VIX than the call version | 937-940 |
| Perpetual VIX call | Buy 1-month VIX call three strikes out of the money, hold to last trading day, roll | Always ("without fail"); speculation or crash hedge | DEFINED RISK: premium, usually under 1.00 | None; no timing filter | 915-917, 926-927 |
| VIX calendar combination | Buy in-the-money call in month A + in-the-money put in month B | To be long month A against month B without futures | DEFINED RISK: total debit | Profit from the spread moving or from a large move of both | 934-935 |
| VIX put backspread | Buy 2 at-the-money puts, sell 1 in-the-money put, for a credit | VIX at or above 30; fall likelier than a further rise, but a new spike possible | DEFINED RISK: strike difference minus credit (worst at the long strike at expiry) | Take or lock profits on a fast move; if nothing happened, leave by about the 1st of the expiry month (book: "November 1st or so"; roughly two weeks before expiry is my reading) | 945-947 |
| VIX 2 x 1 call backspread | Sell 1 out-of-the-money call, buy 2 further-out calls, two months out, about zero cost | "Free" protection or upside speculation; roll one month before expiry | DEFINED RISK (strike difference + debit) but he judges it inferior to a plain front-month call | Roll before the last month | 930-933 |
| VIX call ratio spread | Buy 1 call, sell 2 higher calls for a credit | To use the forward skew when no VIX spike is expected | NEEDS MARGIN; unlimited loss in a crash. Defined form: add a call above (butterfly), which he thinks loses the point | Loss if futures rally or implied volatility expands | 942-944 |
| VIX put ratio spread | Buy 1 put, sell 2 lower puts | Expecting a modest fall in VIX | NEEDS MARGIN (naked put); against the skew | He sees little use | 944-945 |
| VIX option calendar spread | Buy far month, sell near month, same strike | He does NOT use it | Not defined risk in practice (different underlyings) | Avoid | 892-893 |
| VIX futures calendar as market bet | Bullish: long 2nd / short front. Bearish: the reverse | With a market signal; or when the slope is "too steep" | NEEDS FUTURES + MARGIN; unlimited. Defined form: the calendar combination, or simply SPY options | Sometimes hedged with SPY puts | 908-912 |
| Futures spread on a large discount / premium | Near expiry trade 2nd vs 3rd month toward VIX | Front future far from VIX with a week or so left | NEEDS FUTURES + MARGIN | Hold into front expiry | 912-915 |
| Long VXX / long XIV by term structure | Long VXX when futures are below VIX, long XIV when above | Regime switch on the slope | NEEDS STOCK (a held ETN share position: outside the owner's rules); no margin needed but not an option trade. The book's "short VXX" alternative NEEDS MARGIN. XIV no longer exists (my note) | Switch with the slope | 887-889 |
| Short SPX on "too low" VIX | Bearish position when VXO < 10 and VIX < 10.30 | Rare (9 cases 1993-2007) | Book says "shorts" (NEEDS MARGIN). Defined form: SPY puts or a put debit spread, 1-2 weeks | Take profit on the first big down day or tight trailing stop | 902-903 |
| Buy stocks on a VIX spike peak | Long market after VIX spikes and reverses down | After a sharp decline; stronger with all futures below VIX | Book gives no vehicle. Defined form: SPY calls | Intermediate-term trade; no exit rule given | 875, 880, 899 |
| Index puts as insurance | Buy SPX puts 5-15% out of the money, 3 months, roll | Portfolio protection | DEFINED RISK; NEEDS STOCK to be a hedge | Hold to expiry and re-buy | 918-923 |
| Index put spread as insurance | Buy 10% out, sell 15% out | He does not recommend it | DEFINED RISK; protection capped | - | 919 |
| No-cost SPX collar | Buy out-of-the-money put, sell out-of-the-money call, long-dated | Low dividends, high volatility | Short call NEEDS MARGIN unless stock / index holding covers it | After a fall: re-collar lower, or buy puts with the credit, or remove | 928-929 |
| VIX collar | Buy VIX calls, sell VIX puts | Cheaper VIX-call protection | Short put NEEDS MARGIN | - | 929-930 |
| T-bill / option purchase | About 90% in bills, 10% a year in bought options | His simplest "limited risk, large potential" approach | DEFINED RISK | See Ch. 26 | 974, 976-977 |
| Calendar combination, calendar straddle, diagonal butterfly | Sell near-term options against longer-term ones | Rank 2 in his ranking; 15-20% of portfolio at most | DEFINED RISK when every short option is covered by a longer one (broker may still treat as a spread requirement) | See Chs. 23-24 | 974, 977 |
| In-the-money debit spread | Buy in-the-money option, sell one nearer the money | Conservative directional view | DEFINED RISK | - | 973, 977 |

## Testable rules for SPY / SPX

| Rule precise enough to code | Fits no-margin rule? (else nearest defined-risk version) | Matches something already tested? | Data needed |
|---|---|---|---|
| VIX spike peak: after a sharp SPX fall, VIX makes an N-day high and then closes clearly below it; buy SPY calls for the "intermediate term". The book gives no threshold for "spike" or "reverses", and no exit: N, the size of the reversal and the holding period are free parameters (state them before testing) | Yes: long SPY calls | Close to the paper dip-buy (2-day RSI low, 1-5 days, best with VIX >= 30). Test whether a VIX-reversal trigger adds anything to that rule as a paired difference | VIX daily (or intraday) highs and closes; SPY option quotes |
| Same, taken only when the blended front VIX-future premium is negative (all futures below VIX) | Yes | Not tested | VIX futures daily settlements (front two months) |
| Discount shrink: blended premium below -X (book cases: -10 to -25) and rising for the first time; buy SPY calls | Yes | Not tested | Same |
| Bear-market premium: with the term structure recently inverted, front premium above 3 (book: above 3.00 for several days, 4.63 peak); buy SPY puts for up to a month | Yes: long puts or put debit spread | Not tested. The author says it failed from 2009 | Same |
| Trend filter: SPX down on the day / week and VIX up = keep bearish bias; SPX down and VIX not up = expect a bounce | Filter only | Not tested as a filter on the dip-buy rule; worth one paired test | VIX, SPX daily |
| "Too low": VXO close < 10 and VIX close < 10.30; buy SPY puts, exit on the first day SPX falls about 1% or after 8 trading days | Yes: long puts | Not tested. VXO is no longer published (my note), so use VIX < 10.30 alone; many more such days occurred in 2017 than the nine in the book (my note) | VIX daily; SPY option quotes |
| VIX / SPY hedge: abs(front future - VIX) >= 2.0. Discount: buy slightly in-the-money front-month calls on VIX and SPY; premium: puts on both. VIX contracts per SPY contract = (SPY x HV20 of SPY) / (future x HV20 of the future). Exit when the gap has closed (book: "more or less the same price"; the cut-off, e.g. 0.5, is my parameter), with partial profits on a large move, and before settlement day in any case | Yes: long options only, but two premiums; one unit costs about $1,000+ | It is a long-volatility position. Same-day long volatility lost here in every hour; this is a multi-week version with a convergence edge, so not the same test | VIX futures settlements; VIX option quotes; SPY option quotes |
| Perpetual VIX call: each VIX expiry, buy the next-month call three strikes above that month's future (strikes 2.5 apart, so about 7.5 points; 5 apart, so 15 points, when VIX > 30), hold to the last trading day | Yes | Not tested. Book sample ends Aug 2011; 2012-2019 was mostly quiet (my note: expect a long losing run with rare large wins) | VIX option quotes; VIX futures |
| VIX put backspread when VIX >= 30: buy 2 puts at the money (vs the future), sell 1 put 7.5 points in the money, credit >= 0; exit by about the 1st of the expiry month (book: "November 1st or so" for a November spread; roughly two weeks before expiry) | Yes if the broker treats it as a defined-risk spread (requirement = strike gap - credit, $640 in the example) | Not tested | VIX option quotes |
| Seasonal: own SPX volatility (straddle or strangle 2-4 months out) from late June to early October; avoid buying volatility in October-December | Yes: long straddle. No: the mirrored "sell in the fall" (use an iron condor) | Long straddles lost on same-day tests; multi-month not tested. Weak evidence (22-year average) | SPX option quotes; VIX daily |
| Insurance cost: buy a 3-month SPX put 10% out of the money at each quarterly expiry, hold to expiry; cumulative cost should be about 1.4% of the index a year | Yes | Not tested; a replication check on the quote data | SPX option quotes, 1997 on |
| Ranking check: for the same signal days, deep in-the-money call vs out-of-the-money call vs in-the-money debit spread | Yes | Already seen here: deep in-the-money steadier with lower return per dollar; spreads earned less than the single call on dip days | Have it |
| Premium collection ranks first (his rank 1), in its defined-risk form: iron condor / iron butterfly | Yes | Tested: same-day iron butterfly negative to break-even after the spread; next-day version -$13 a butterfly, 0 of 12 months positive. His rank-1 claim is about naked, delta-neutral, multi-week writing and is not shown with data | Have it |

## Cautions

- **Dated products and symbols (my notes, to verify):** XIV was closed after the 5 Feb 2018 volatility spike, which
  contradicts the book's remark that the inverse product has "definite profit potential" (p. 885); TVIX was later
  delisted; the original VXX matured in 2019 and was replaced; VXO is no longer published; VXV is now VIX3M; VIX
  closed below 10 dozens of times in 2017, so "rarely below 10" and the nine-case "too low" system are out of date.
  Margins quoted ($4,000 a VIX future, $625 a spread) are from about 2011.
- **Daily expiries.** The book assumes monthly SPX expiries and, for VIX, two monthly strips. SPX and SPY now expire
  every weekday and VIX options also list weeklies; the 30-day VIX is now built from weekly expiries. Nothing in this
  part addresses same-day or next-day options. The timing signals here are multi-day to multi-week.
- **Evidence is thin.** Chapter 41 rests on a few episodes (Feb 2007, Jul-Aug 2007, Sep-Oct 2008, May 2010,
  Aug 2011, Dec 2007) and simple cumulative-profit charts without costs, significance tests or out-of-sample checks.
  The spread examples on pp. 913-914 are two hand-picked cases, one of which shows the "obvious" spread failing.
  The author himself reports that the futures-premium sell signal stopped working after March 2009.
- **Chapter 43's ranking is opinion backed by earlier theory**, not by data in this chapter. Its top rank needs naked
  options; the defined-risk versions tested here (iron butterflies on same-day and next-day SPX / SPY options) were
  negative to break-even after costs.
- **Long volatility:** the book's advice to buy straddles or VIX calls when volatility is extremely low is a
  multi-week idea. The tests here found buying same-day volatility loses at every hour; do not read the book as
  support for 0DTE straddles.
- **VIX options are not SPY options.** European, cash settled on a Wednesday morning to a special opening print that
  can jump; priced off a future that can sit 10-25 points from VIX. Broker screens may show wrong Greeks.
  Close before settlement day (p. 870).
- **Needs a stock portfolio:** everything on pp. 918-933 (index puts, collars, VIX-call hedge sizing) is insurance
  for stock that this trader does not hold. The cost figures are still useful as a measure of what long puts cost.
- **Needs futures or margin:** VIX futures and futures spreads, variance futures, VIX ratio spreads, collars'
  short legs, and every rank-1 strategy of Chapter 43. Portfolio margin (Appendix F) needs $100,000.
- **Garbled in the scan:** most of Appendix C's formula images; Appendix D graphs; Table A-1's risk / reward columns;
  Tables 41-1, 41-2, 41-10 and 41-11 in part (some cells unreadable or shifted); the generic hedge-ratio formula on
  p. 937. Numbers quoted above are the ones I could read; where arithmetic in the text did not add up I said so
  (p. 871 blended premium, p. 926 hedge payoff, p. 938 ratio example, p. 932 "October 2010" for October 2008).
- **Tax chapter:** US law of about 2012 for US taxpayers. Do not use it for decisions.
