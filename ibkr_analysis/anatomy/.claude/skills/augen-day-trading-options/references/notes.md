# Augen, "Day Trading Options" (2010): reference notes

Book: Jeff Augen, "Day Trading Options: Profiting from Price Distortions in Very Brief Time Frames" (FT Press, 2010).
Built 25 Nov 2026 from `NOTES_2026-11-25_augen-books-part1.md` (section 3 and the Book 2 rows of sections 4 and 6: preface and
printed pages 1-54) and `NOTES_2026-11-25_augen-books-part2.md` (printed pages 55-174). The book was not re-read for this file.

- Page numbers are the printed ones. Preface pages are roman (xiii-xviii).
- Scan-file offsets: up to file p095, printed page = file number minus 16. File p096 is missing (could not be converted). From
  p097 on, printed page = file number minus 15. The missing file is most likely printed 81, the opening page of Chapter 3 with its
  "Key Concepts" list; printed 80 is probably blank. Nothing else in Chapter 3 seems to depend on it.
- Printed 169-173 are the index, 174 is "About the Author". Skimmed only.
- Everything is paraphrased. Judgments are marked "My view" / "my check" (the note-takers') or "Check" (arithmetic done when this
  file was built).
- Test rule numbers: part 2's T1-T14 are D-T1 to D-T14 here. Part 1's T11 and T12 (the two that come from this book) are D-T15 and
  D-T16. Part 1's T1 also cites this book (p.7-8); it lives in the skill `augen-expiration-trading` as E-T1.

**Sample warning that applies to almost everything below:** nearly all data is April 2008 to June 2009, the banking crisis. Many
single examples are one stock on one day. Option results in Chapter 3 are Black-Scholes calculator outputs, not traded quotes.

Book layout (contents page): Ch 1 Basic Concepts, p.1-33 (part 1 of the notes says to p.34); Ch 2 New Directions in Automated
Trading, p.35-79; Ch 3 Trading Volatility Distortions, p.81-130; Ch 4 Working with Intraday Price Spike Charts, p.131-156; Ch 5
Special Events, p.157-168.

---

## Key rules and facts

1. Premise (p.xvii-xviii): pricing models assume continuous trading, but markets close nights and weekends. The market fixes this
   by moving implied volatility (IV). Those IV moves, and the minutes after news, are where a private trader should look.
2. Better targets than chart patterns (p.32): option-price distortions around earnings, expiration week, weekend decay, intraday
   IV swings, overnight vs intraday volatility gaps, and news.
3. SPY, 102,272 minutes, Apr 2008-Apr 2009 (Table 1.6, p.28-29): after a 1-minute move of 0.1% to 0.7%, the next minute went the
   same way 44%-50% of the time. News is absorbed within about a minute.
4. AAPL, 98,085 minutes (p.46-54): after two minutes the same way, the third reversed 51%-53% of the time. Small.
5. 20-minute breakout (Table 2.7, p.56-57): after a close above the prior 20-minute high, the next minute continues only
   40%-44% of the time for thresholds of 0%-0.6% (42.8% at 0.1%), and never more than 50% above that (39 events or fewer).
6. Big down minute (Table 2.8, p.58): after a break of 0.4%-0.7% below the 20-minute low, the next minute closes up 63%-67% of the
   time; average bounce $0.06-0.13 a share there ($0.15 at the 1.0% break, 24 events). He calls it real but too small for a
   public customer (p.59).
7. Same picture in dollar/yen (p.61-62) and, more strongly, at tick level (next tick repeats direction 34%, p.64-66). Only fast
   institutional computers can farm it.
8. Random-chart warning (p.67-73): a 20/50-day moving-average crossover made +23.9% on a random walk; a "cut losers, ride
   winners" rule made +30%. Rules can look profitable on pure noise.
9. Session volatility (p.93-95): intraday vol = SD of 20 open-to-close log changes x 30.50; overnight vol = SD of 20
   close-to-open log changes x 18.59; daily vol = SD of 20 close-to-close log changes x 15.87.
10. His finding (p.96-98): intraday vol is usually 3-5 times overnight vol (1.2 to 7.5 across 15 stocks), while options follow
    close-to-close vol. So, he argues, options are cheap during the day and dear overnight.
11. Core trade (p.106-112): buy a delta-neutral strangle at 9:30, sell at 16:00, about 15 days to expiry, on stocks with a high
    intraday / overnight ratio and many large intraday moves. Never carry it over a weekend, least of all the last one (p.109).
12. The flaw (my view): his "66 trades averaging +28%" (p.112, two stocks together) counts only days already known to have moved. The quiet days,
    which lose, are not priced. Not a strategy result.
13. Two-day strangle (p.112-116): open 9:30 day 1, close 16:00 day 2; 2-day SD = 1-day SD x 1.414. Prefer small repeated profits.
14. Down moves pay a long strangle better than up moves, because falling prices lift IV (p.116-117).
15. Weekdays, one year (p.99-105): Friday is the calmest day and the worst for buying moves; Tuesday is the most "intraday";
    weekend gaps were not bigger than other nights. For SPY the 24-hour move was only 1.2 times the 6.5-hour move (p.105-106).
16. Call ratio backspread (p.117-125): short 1 near call, long 2 farther calls, small credit, roughly delta-neutral. Loses
    slowly, wins quickly. Close it at a profit and start again (p.124).
17. Selling half a position to recover cost: he says there is no evidence it helps (p.126).
18. Large moves (in SD) are about equally frequent at every volatility level: about 17-19 moves over 2 SD and 4-5 over 3 SD per
    stock per year across 1,771 stocks (p.127-128).
19. Spike chart (p.137-146): each bar's price change divided by a 1-SD move taken from the previous 20 changes; plotted as a
    histogram under the price.
20. Four shapes he reads (Ch 4): shrinking spikes in the trend direction (trend tiring); a widening funnel of spikes both ways
    (instability); a big opposite pair after calm (end of a trend or start of a move); a reversal spike after shrinking
    counter-spikes. He says they time entries and exits only; they do not predict direction or size.
21. Against at-the-money IV, 2-minute moves over 3 SD were 10.8% of bars vs 0.3% in theory (p.141-142). My check: his 24-hour
    clock inflates spikes 1.92 times, which explains much of it.
22. Long weekend near expiry (p.7-8, 158-163): option prices are cut through the last trading day and restored on Monday. RIMM,
    9 Apr 2009: IV 65% at the open to 50% at the close.
23. Friday-afternoon IV already prices most of the weekend decay, so buying at Friday's close costs little decay (p.7).
24. Scheduled reports (p.159-167): IV rises into the report and falls after; the first reaction often reverses, sometimes harder
    than the first move; check short interest first.
25. Selling far puts on a steep crisis skew looks safe on a normal curve and is not: he shows his own 3:1 GS put ratio (naked puts, not
    allowed here) failing in crash months (p.15-23). Evidence across the book: one crisis year, hand-picked charts, model prices.

---

## Chapter notes

### Preface (p.xiii-xviii)
- Private traders face better-informed insiders and much faster machines. IBM insiders sold at an average $122.65 vs $103.21 for
  the public market, Jan 2008-May 2009, a 19% edge (p.xiv; volume-weighted, his own calculation).
- Algorithms remove simple chart patterns (p.xvi-xvii).
- His opening for small traders (p.xvii-xviii): pricing models assume continuous trading, but markets close nights and weekends.
  The market fixes this by moving IV. Those IV moves, and the minutes after news, are where he looks. He promises separate
  overnight, intraday and normal volatility measures, and a new volatility-spike chart (later chapters).

### Ch 1 "Basic Concepts" (p.1-33)
- Case for short holding periods (p.1-5): 2008-09 crash, 11% one-day bear rallies; S&P 500 back to its 1997 level on 22 Jan 2009;
  do not stay exposed.
- News straddle (p.5-7): a speech was scheduled before the weekend of 27-30 Mar 2009. DIA $78 straddle bought at Friday close for
  $5.12 ($2.49C / $2.63P). Monday low: $5.77 (+12.7%); close $5.55. One trade. He notes Friday-afternoon IV already prices most of
  the weekend decay, so buying at Friday's close costs little decay (p.7).
- Long-weekend IV markdown (p.7-8): April 2009, Good Friday holiday, then expiration week. On Thursday 9 Apr, RIMM ATM IV fell
  steadily from 65% at the open to 50% at the close, which exactly offset three days of decay. A 1:2 call ratio (long 10 $60 /
  short 20 $65) bought at the open for $0.89 sold at the close for $1.61, over +80%, with the stock up only $0.19. IV fell in a
  straight line of about 2.3 points per hour. One stock, one day. Chapter 5 returns to this.
- Market changes (p.8-10): penny pricing narrowed spreads; level II quotes. Claim: near the end of a rally, buyers lower bids and
  the option spread widens; he calls this a better sign of a top than any chart pattern (p.9). No data. Small orders fill at the
  best bid / ask (p.9-10).
- Strike spacing (p.10): $2.50 under $25, $5 to $200, $10 above; trials of $1 and $2.50. Long straddles should start only with
  the stock at a strike where call and put deltas match; closer spacing makes that easier.
- Crisis option pricing (p.10-21): higher IV, steeper skew, bigger IV swings. VIX from about 20 to as high as 80 (Fig. 1.2). GS IV
  19 days before expiry (Tables 1.1-1.2, p.12-13): Jul 2008 ATM about 45%, puts up to 63%; Mar 2009 ATM about 95%, $50 put 145%.
  - Trade (p.15-19): sell 30 GS $50 puts, buy 10 $60 puts (3:1), priced with 30 days left (p.16-17), credit $1,440. He computes 7.2% a month on margin, "144% a year"
    compounded, 87% chance the stock stays above $60 and 4.2% chance of a loss (normal distribution, Table 1.4, p.19; 94% chance
    of more than 7.2%, p.21).
  - Then he knocks it down himself (Table 1.5, p.22-23): over 15 GS expiries (Jan 2008-Mar 2009) three spanned 14-17 strikes. To
    price the Sep 2008 fall the $50 put would have needed about 589% IV. The skew was not enough.
  - **Not allowed** (naked puts; monthly, not a day trade).
- News days and gaps (p.23-25): GS 16-17 Sep 2008 closed $133.01, opened $120.94, low $97.78. A put backspread (long 20 $120 puts
  / short 10 $130, about zero cost) at the 16 Sep close would have made about $12.22 per unit (ignoring time value). Hindsight
  example. Also buying far puts paid for with far calls (risk reversal; the short calls are naked, not allowed).
- Technical analysis and efficiency (p.26-33). **Table 1.6, SPY, 102,272 minutes, 9 Apr 2008-9 Apr 2009 (p.28-29):** after a
  1-minute move of at least 0.1% to 0.7%, the next minute went the same way 44%-50% of the time (up and down alike; e.g. 0.454
  after 0.1% up, 0.462 after 0.1% down; 56 up and 53 down minutes at the 0.7% level). He says direction 10 minutes later is also
  random. Conclusion: news is absorbed within about a minute. Note: those rates include "unchanged" next minutes, which push the
  figure under 50%.
- Better targets for a private trader (p.32): option-price distortions around earnings, expiration week, weekend decay, intraday
  IV swings, overnight vs intraday volatility gaps, and news.

### Ch 2 "New Directions in Automated Trading" (p.35-79)

**In one paragraph (p.55-79):** he tests whether a big one-minute move carries on into the next minute. It does not. For Apple
(one year, 2008-09) and for dollar/yen, the next minute slightly reverses, and the reversal grows a little with the size of the
first move. At the tick level the reversal is strong and clean, but each move is pennies. His conclusion: these effects are real
but far too small for a public customer after spreads and commissions; only fast institutional computers can farm them. He then
shows that a simple moving-average system makes good money on a random-number price chart, to warn about over-fitting and to argue
that "cut losers, ride winners" rules can look profitable on pure noise. He ends with insider trading: unusual out-of-the-money
option volume before takeovers (Lotus 1995, Cognos 2007). Summary: chart-pattern edges are gone; the next chapter looks at option
pricing distortions instead, which do not need a direction call.

- Key ideas (p.35-36): machines remove inefficiencies at tick level; big moves do not lead to trends even at one minute;
  over-fitted rules on random charts look great; insider activity shows in options; option traders can use distortions that
  markets cannot remove.
- Speed race example (p.38-41): two institutions trading the same signal; AAPL 24 Apr 2009 14:03-14:05: 995 ticks, $0.43 range,
  net -$0.09. Bar boundaries can make false trends (p.42).
- Parable (p.42-45): informed short-term players win; longer horizons lose precision; the winning style is many small, precise
  trades.
- **AAPL minute tests, 98,085 minutes, 14 May 2008-14 May 2009 (252 days):**
  - Table 2.1 (p.46): after an up minute, the next minute up about 42%-47% and down 50%-57% for thresholds 0%-0.9%. A small,
    steady reversal. From 1.1% to 1.6% the "continue" share rises to 55%-65% but on 47 events or fewer (50% from 1.7% up). At 2%: 6 events, 3 continued. At
    1.5%: 15 events, 9 continued (p.47).
  - Spike minutes carried 6.4x normal volume (517,445 vs 80,965) (p.47). 15 of 23 spikes over 1.3% (65%) ran on into the next
    minute (p.49).
  - Table 2.3 (p.50): after a >1.5% minute and a second up minute, the third minute rose in only 5 of 9 cases.
  - Tables 2.4-2.5 (p.51-53): after two minutes in the same direction, the third reversed 51%-53% of the time (n = 21,000+ at the
    0% level). He calls it small but statistically significant.
  - Table 2.6 (p.54): 10-minute test. After an up minute, minute 11 above minute 1: 48.7% at 0%, rising to 57.1% at a 1.0%
    threshold (77 events), average change -$0.01 to +$0.16. Small and on few events.
  - **My view:** a 51%-53% one-minute reversal on last-trade prices is the size of bid-ask bounce, not a tradable signal.
    **Already tested by us:** intraday reversal signals on same-day options show no usable edge.

**2.1 Minute breakout continuation (he rejects it)**
- What: after a strong minute, bet the next minute(s) continue.
- Entry tested: (a) first minute of a sequence up by at least a threshold (0% to 1.0%), check whether the uptrend holds to minute
  11 (p.55); (b) minute 21 closes above the high (below the low) of the previous 20 minutes by a threshold of 0% to 1.0% in 0.1%
  steps; check minute 22 (Table 2.7, p.57). Opening minutes excluded (endnote 1, p.79).
- Result: (a) 49% at 0%, rising to 57% at a 1% threshold, but the average gain is only $0.16 and 66 of the 77 events fall in
  Sep-Oct 2008. (b) Next minute continues only 40%-44% of the time for thresholds up to 0.6%, and at most 50% above that (39
  events or fewer).
- Evidence: Apple, 98,085 minutes, 14 May 2008 to 14 May 2009.
- His view: not tradable by the public. Same family as our opening-range-break and late-day momentum tests (no effect).

**2.2 Big down minute, then bounce (he rejects it as too small)**
- What: after a large one-minute drop, the next minute tends to rise.
- Entry: minute 21 closes below the low of the prior 20 minutes by at least X%.
- Result (Table 2.8, p.58): share of next minutes that close up rises from 54% (any break) to 63-67% for breaks of 0.4% to 0.7%;
  the average bounce grows from $0.01 to $0.06-0.13 at those breaks ($0.15 at the 1.0% break). Sample at the big end is small
  (24 to 170 events).
- Same test on dollar/yen (Tables 2.9-2.10, p.61-62): 365,320 minutes, Apr 2008-Apr 2009; next minute reverses 48% (any move) to
  about 56-57% (big moves); the average reversal is under 2/100 of a cent.
- Tick level (Table 2.11, p.64): 60,000 Apple ticks on one afternoon (24 Apr 2009), same-price ticks removed. The next tick
  repeats direction only 34% of the time for any move, 24% for moves of 11 cents or more (25 cases).
- What drives it, he says: short covering after sharp drops; at tick level, order flow that the market cannot erase.
- His verdict: real but too small after spreads; only high-frequency firms can use it. Matches our finding that intraday reversal
  signals have no edge in option P&L.

**2.3 Moving-average systems on random data (a warning, not a strategy)**
- Test 1 (p.67-70): random walk (each close = prior close plus a uniform random number from -2 to +2, endnote 3), 510 days,
  20/50-day crossover. 7 round trips, +23.9%.
- Test 2 (p.71-73): buy when price crosses above the 50-day average, but only if within 2.5% of the 10-day high; sell when price
  is more than 2.5% below the high of the last 10 closes. 14 trades, +30% on random data. A 20-day average doubles the trade
  count to 30.
- Lesson he draws: rules that cut losses fast and hold winners can show profit on pure noise; back-test optimisers make this
  worse. Matches the owner's existing test rules (holdouts, paired differences).

**2.4 Unusual option volume before news (anecdotes only)**
- What: heavy buying of cheap out-of-the-money options before a takeover hints at insiders.
- Examples (p.74-76): Lotus, June 1995: the $40 calls went from almost no volume to 400+, then 1,043 contracts at about $0.56 the
  day before IBM's bid; next day worth $21.75. Cognos, Nov 2007: rose 4.1% and then 7.6% over two days while the Nasdaq 100 fell;
  bid announced the next Monday. Also 9/11 put volume. The OCC treats orders over 200 contracts as institutional.
- No rule, no count, no test. Single-stock only; not usable for SPY.

### Ch 3 "Trading Volatility Distortions" (p.81-130)

**In one paragraph:** implied volatility surfaces (strike x expiry) have hills and rifts that can be traded, for example with
calendars. The main idea: volatility should be measured separately for the trading session (open to close) and the overnight gap
(close to open). For many stocks the open-to-close volatility, annualised his way, is several times the overnight volatility,
while option prices follow close-to-close volatility. So, he argues, options are cheap during the trading day and dear overnight.
The trade is to buy a delta-neutral strangle at the open and sell it at the close (or hold one night at most), on stocks whose
intraday-to-overnight ratio is high and whose large intraday moves (in standard deviations) are frequent. He also prices a call
ratio backspread as a lower-decay alternative, splits moves by weekday (Friday calmest, Tuesday most "intraday" for Apple and
SPY), and shows that large moves are about equally frequent at every volatility level across 1,771 stocks.

**2.5 Calendar on an implied-volatility "rift"**
- What (p.86-87): on SPY (1 June 2009, SPY $94.43) the second expiry month showed consistently lower implied volatility than its
  neighbours. He suggests short the near (June) call, long the next (July) call, for a bullish trader.
- Evidence: one surface on one day. No P&L shown.
- Defined risk: a long calendar (long later expiry, short earlier, same strike) is a debit spread.

**Session volatility numbers (p.93-98)**
- Autozone, 20 days to 3 Jun 2009 (p.96-97): close-to-close 36.1%, overnight 13.7%, intraday 64.5%; ATM IV 32%.
- Ratio intraday / overnight across 15 stocks on one date (3 Jun 2009; Table 3.6, p.98): 1.2 (BP) to 7.5 (BAX); most 3-5.

**2.6 Intraday long strangle on "cheap intraday volatility" (his core trade)**
- Idea (p.93-97, 106-112): options are priced off close-to-close volatility, but most movement happens in the 6.5 trading hours.
  So buy options at the open, sell at the close, and do not carry them overnight.
- Stock choice: high ratio of intraday (open-to-close) to overnight (close-to-open) volatility, and many large intraday moves in
  the past year (count of days whose open-to-close move exceeded 1.5, 2, 2.5, 3 SD). Avoid trades spanning weekends, especially
  the last weekend before expiry (p.109).
- Structure: delta-neutral long strangle, strikes one apart around the price (PNRA $55 call / $50 put; ISRG $155 call / $150 put,
  or $155 / $145, which did better). Delta-neutral centre found with Black-Scholes. Strangles preferred to straddles: cheaper,
  bigger percentage gain (p.108). Expiry: about 15 days left (front month).
- Entry: 9:30. Exit: 16:00 the same day.
- His numbers (Tables 3.10-3.11, p.111): with the stock moving 2 SD intraday, PNRA strangle +33%, ISRG +20% (+24% with the wider
  strangle); at 3 SD, +75% and +44% (+53%).
- His headline (p.112): each stock had 19 intraday moves of 1.5-2.0 SD in a year; over all moves above 1.5 SD (31 for PNRA,
  35 for ISRG, Table 3.9, p.109) the average size was 2.1 SD and 2.2 SD. Using the 2 SD rows he "conservatively" expects 31
  returns averaging 33% (PNRA) and 35 averaging 24% (ISRG): 66 trades a year on the two stocks together, averaging +28.2%.
  **Check (against the scan, p.109 and p.112):** the earlier puzzle is resolved. 66 counts all moves above 1.5 SD on both
  stocks together (31 + 35), not 19 per stock, and 2.1-2.2 SD is the average over that whole range, not over the 1.5-2.0 bin.
- What drives the profit, per him: intraday realised volatility far above the volatility priced into the option.
- Evidence quality: hand-picked two stocks; one crisis year; option prices are model outputs with implied volatility held fixed.
  **Big flaw (my view): he only counts the days with a big move. He does not price the strangles bought on the roughly 220 other
  days of the year, which lose.** You cannot know in the morning which day will move. So "66 returns averaging 28%" is not a
  strategy result.
- Risks he names: transaction costs and spreads; time decay; weekends; holding long trades.
- The volatility arithmetic is shaky (my check): on the same per-day basis, Autozone's open-to-close move (daily SD 2.11%) is
  about equal to what the 32% implied volatility prices for a whole day (2.02%), not double.
- Status for us: same-day long straddles already lose at every hour on real SPY quotes. The untested piece is his exact holding
  pattern on options with one or more days left (rule D-T2).

**2.7 Two-day strangle (hold one night)**
- What (p.112-116): open at 9:30 on day 1, close at 16:00 on day 2. Avoid nights near expiry and weekends.
- His reasoning: rumours trade during the day, news comes after the close, the move continues next day (or reverses); one night
  costs only a little decay. Decide whether to keep the trade overnight from the size of the day-1 profit; generally prefer taking
  small profits repeatedly.
- 2-day SD = 1-day SD x 1.414 (or SD of 20 two-day changes) (p.113).
- Counts (Table 3.12, p.114): moves from day-1 open to day-2 close above 1.5 SD: 36 (PNRA) and 41 (ISRG) in a year, i.e. 15.3% of
  windows (normal model: 13.4%). ISRG had 5 moves over 3.5 SD (2%, against 0.047% normal), two over 4.5 SD (4.83 and 6.18).
  Windows overlap (endnote 6).
- Model gains (Table 3.13, p.116): at 2 SD, PNRA +61.5%, ISRG +43.7%.
- Same flaw as 2.6: only winning days counted.
- He adds that down moves are better than up moves, because falling prices lift implied volatility, so the put gains and the call
  holds value (p.116-117).

**2.8 Weekday choice**
- Method (p.99-104): average absolute size, in SD, of close-to-close, close-to-open and open-to-close moves, by weekday.
- Apple, 4 Jun 2008-3 Jun 2009 (Table 3.8, p.104), close-to-close / close-to-open / open-to-close: Mon 1.03 / 0.49 / 0.83; Tue
  0.88 / 0.45 / 0.89; Wed 0.80 / 0.32 / 0.64; Thu 0.91 / 0.44 / 0.74; Fri 0.70 / 0.39 / 0.63.
- SPY, same year (Fig 3.4, p.105, read off a bar chart, approximate): open-to-close about 0.74 Mon, 0.80 Tue, 0.59 Wed, 0.75 Thu,
  0.63 Fri; close-to-close about 1.0, 0.88, 0.80, 0.88, 0.70.
- For SPY the 24-hour move was only 1.2 times the 6.5-hour move (p.105-106).
- Reading: when the intraday bar is as big as the 24-hour bar, the day tends to reverse the overnight move. Tuesday showed that
  most; Friday is the calmest day and the worst for buying moves; weekend gaps were not bigger than other nights.
- Evidence: one year, one stock and SPY. No significance test.

**2.9 Call ratio backspread**
- What (p.117-125): short 1 near-strike call, long 2 farther calls, roughly delta-neutral, usually opened for a small credit.
  Example: ISRG $148.92, short 10 x $155 calls at $4.16, long 20 x $165 calls at $1.70, credit about $760, 15 days left, 54%
  implied volatility.
- Entry 9:30 day 1, exit 16:00 day 2.
- Model results (Tables 3.14-3.15, p.120-123), as % of the $17,560 capital tied up: up 1.5 SD +3.5%, down 1.5 SD +1.7%, up 2 SD
  +7.9%, down 2 SD +2.4%, worst case over the two days -0.7%.
- His case for it: loses slowly, wins quickly; if the stock falls, all calls expire and the credit is kept (4.3%); little time
  decay; good when implied volatility is so high that straddles bleed (Goldman Sachs in Sep-Oct 2008: a 10-lot straddle decayed
  over $1,300 a day, p.125). He lists six ways the opposite trade (forward ratio) fails (p.118-119).
- Risks he gives: collateral; the -0.7% two-day loss. **Risk he leaves out (my arithmetic):** held to expiry, the worst case is
  the stock pinned at the long strike: 10 x $10 x 100 minus the $760 credit, about $9,240.
- No-margin fit: every short call is covered by a higher long call, so risk is defined. Needs a spread-enabled account. He counts
  capital as the strike width ($10,000) plus the short-call proceeds ($4,160) plus the cost of the long calls ($3,400) =
  $17,560 (p.121-122).
  **Check (against the scan, p.122):** confirmed; it is not width plus the net credit ($10,760). His 4.3% is 759 / 17,560.
- Advice: close it at a profit and start again (p.124). Rule of selling half to recover cost: he says there is no evidence it
  helps (p.126).

**Large moves vs volatility level (p.127-128)**
- 1,771 stocks over $20, Jun 2008-Jun 2009: about 17-19 moves over 2 SD and about 4-5 over 3 SD per stock per year at every
  volatility level.
- 2007 comparison (stated, no table): big moves were twice as likely for stocks with IV over 70% (p.128).

### Ch 4 "Working with Intraday Price Spike Charts" (p.131-156)

**In one paragraph:** re-express every bar's price change in standard deviations, measured against a rolling window of the
previous 20 changes, and plot it as a histogram under the price chart. He reads four shapes from it: shrinking spikes in the trend
direction (trend tiring), a widening envelope of spikes in both directions (instability), a large pair of opposite spikes after
calm (end of a trend or start of a move), and a reversal spike after a run of shrinking counter-spikes. He says these cannot
predict direction or size, only timing, and suggests using them to enter, exit, or leg into multi-part option trades. He also
shows that, measured against the at-the-money implied volatility, two-minute moves of 3+ SD are about 36 times more common than
theory says. All evidence is a handful of hand-picked charts (Autozone, Intuitive Surgical, Amazon, 2009).

**2.10 Spike-chart timing signals**
Common setup: bars of 1 minute, 2 minutes, or 10 ticks; each bar's change in SD against the previous 20 changes (method in
"Formulas" below). He says none of these predicts size or direction of the coming move; they time entries, exits and legs.

- **A. Uptrend tiring.** Up spikes get successively smaller (draw a falling line over their tops), then a large down spike.
  Autozone, 22 Apr 2009, 2-minute bars: a 5.1 SD down spike at 12:28 ended a $5 rise (Fig 4.3, p.143-144). ISRG 4 Jun 2009 from
  10:45 (Fig 4.4, p.148).
- **B. Instability.** Spikes grow in both directions (a widening funnel) while the price stays flat; it ends with big spikes and a
  sharp move. ISRG 4 Jun 2009, 11:05-11:30: one big up spike at 11:24, three big down spikes at 11:25, 11:26, 11:28, then a fast
  drop (p.149). ISRG on a later day (caption says 11 Jun 2009; text says the next day): successively larger down spikes, then a
  2.1 SD up spike followed by a 1.8 SD down spike, then a $2 fall (Fig 4.6, p.150-151).
- **C. Big opposite pair = end of trend.** After the ISRG drop, two very large opposite spikes (roughly +2.5 and -4.5 SD) around
  12:02-12:04; a rise started at 12:15 and ran to 12:53 (Figs 4.4-4.5, p.148-150). He suggests this as a trigger to sell the put
  side of a combined trade, buy the call side, or take profit on long puts / short calls. (A short put leg on its own is
  naked: not allowed.)
- **D. Downtrend ending.** A fall made of successively smaller down spikes, ended by an up spike of about 1 SD. Autozone at the
  open, 10 Jun 2009, 2-minute bars, falling with a 100-point Dow drop (Fig 4.7, p.152-153). He calls that up spike the best entry
  to **sell puts** (high implied volatility, low price) or buy calls; reversals like this are common when the stock falls with the
  market rather than on its own news.
- **E. Tick bars.** Minute bars hide where in the minute the move happened. Amazon, 12 Jun 2009, 14:46-15:00, 10-tick bars (about
  6 seconds each), window 20 bars = 200 ticks: after a quiet spell, a -4.3 / +3.1 SD pair started a several-minute drop; the drop
  ended with growing up spikes and shrinking down spikes (two rising parallel lines), finishing with a 2.5 SD up spike (Fig 4.8,
  p.153-155).
- Evidence: 6 charts, 4 stocks, all hand-picked from 2009, read by eye. No counts, no hit rate, no test against random times.
- Note: sell-puts entries in C and D are naked shorts. Our version would be a bull put credit spread or a long call / call debit spread.

### Ch 5 "Special Events" (p.157-168)

**In one paragraph:** two kinds. First, calendar gaps: before a long weekend near expiry the market cuts option prices during the
last trading day (implied volatility falls through the day, then is restored on Monday). His single example (Research in Motion,
Easter 2009) made 80% in one day with a 1-long / 2-short call ratio. Second, scheduled news: the Wednesday 10:30 oil inventory
report moves oil stocks for hours while the market digests it; he trades the oil-services ETF (OIH) on one day using the spike
chart to spot the end of the move. He warns of reversals after the first reaction and of short squeezes.

**2.11 Pre-long-weekend price collapse (Easter 2009)**
- What (p.158-163): before a long weekend near expiry, option prices drop through the last trading day (implied volatility is
  marked down to absorb the coming decay) and recover on Monday.
- Sizes: normal final weekend = 33% of the remaining time to expiry and 39% of remaining trading time (p.158). Easter 2009 closed
  the market 89.5 hours, 47% of the 192 hours left (p.160). A $100 call at 50% IV on a $100 stock falls from $3.19 to $2.47 over
  that weekend (calculator, p.161).
  **Check:** the figures mix two clocks. 47% = 89.5 / 192 uses a Friday-16:00 end. The $3.19 to $2.47 calculator values use the
  Saturday-midnight end (224 hours left, of which 89.5 is 40%; a 23% fall in value). Likewise 33% is the Saturday clock
  (65.5 / 200) and 39% the Friday clock (65.5 / 168).
- Example: Research in Motion, Thu 9 Apr 2009. At-the-money IV fell steadily from 65% at the open to 50% at the close. Trade: long
  1 $60 call, short 2 $65 calls (1:2 ratio), cost $0.89 at the open, sold $1.61 at the close (+80%) while the stock moved only
  $0.19 (Fig 5.1, p.162). He says the IV collapse followed a straight path of 2.3% an hour (p.8, p.163); the position value in
  Fig 5.1 also rose in a nearly straight line.
  **Check (against the scan):** the 2.3 belongs to IV, as part 1 of the notes had it: about 2.3 points an hour. That fits (15
  points over 6.5 hours).
  An 80% gain over 6.5 hours is about 12% an hour, so "2.3% an hour" for the position value does not fit.
- He notes lower-risk names (tech) are cut more than risky ones (financials) (p.161).
- Evidence: one stock, one day. His claim that a bold investor could have made a year's return that weekend is hype.
- No-margin fit: the 1:2 call ratio has one naked short call. Not allowed. Nearest defined-risk forms: a long call butterfly
  ($60 / $65 / $70), a short iron butterfly or condor, or a credit spread, opened in the morning, closed before the weekend.

**2.12 Scheduled report: oil inventory (EIA, Wednesday 10:30)**
- What (p.159-160, 163-167): implied volatility rises into the report and falls after; prices jump, then the market spends hours
  digesting.
- Example: OIH (oil services ETF), Wed 13 May 2009, expiry week (2 trading days left). Bearish report. OIH spiked to about $98.7
  just after release, reversed, settled near $97, then fell to about $95 by early afternoon (Fig 5.2, p.165).
- Trades he lists (p.165-166): sell front-month calls at the peak ($100 call $1.41 to $0.35 at the bottom, 3 hours later); June
  $100 call $5.40 to $3.75; buy May $95 puts ($0.58 to $1.95); June $95 put $4.50 to $6.04.
- Exit: the spike chart shows two rising parallel lines (up spikes growing, down spikes shrinking) before the bottom.
- Risks he names: the first reaction often reverses, sometimes harder than the first move; short squeezes cause sharp up spikes
  and wide option spreads; check short interest first (p.166-167).
- Evidence: one day, entry at the "peak" chosen with hindsight.
- No-margin fit: selling calls naked is out; a bear call spread or a long put / put debit spread is the defined-risk version.

**2.13 Earnings and other scheduled events (description only)**
- Implied volatility can rise several-fold before earnings and collapses after, whatever the news. Hard to know if the pre-event
  IV is too high or low. Put-call parity lifts both sides, but the market usually fears one side, so one side ends up dear (p.159).
- Market-wide events: Fed (FOMC) decisions, presidential speeches, congressional votes, OPEC, foreign central banks (p.159). No
  concrete trade given.

---

## Formulas and rules of thumb

| Item | Formula or rule | Page | Note |
|---|---|---|---|
| Daily return | r_t = ln(C_t / C_{t-1}) | p.100-101, 137-138 | Close-to-close |
| Rolling SD | sample SD (n-1) of the 20 most recent r | p.92, 100 | Amgen check: sample SD 0.0230 matches; population SD would give 0.0224 |
| One-SD dollar move | D_t = s_t x C_t | p.100 | 0.0269 x 168.18 = 4.52 |
| Spike score | z_{t+1} = price change on day t+1 / D_t | p.100 | The change scored is never inside its own window; 0.53 / 4.52 = 0.12 SD |
| Daily vol | SD of 20 close-to-close log changes x sqrt(252) = x 15.87 | p.94-95 | |
| Intraday vol | SD of 20 open-to-close log changes x sqrt(252 x 24 / 6.5) = x 30.50 | p.93-95 | |
| Overnight vol | SD of 20 close-to-open log changes x sqrt(252 x 24 / 17.5) = x 18.59 | p.93-95 | |
| Session ratio | intraday vol / overnight vol | p.98 | 1.2 to 7.5; most 3-5 |
| 1 SD for one day from IV | IV x price / 15.87 | p.110 | |
| 1 SD for two days from IV | IV x price / 11.22; or 1-day SD x 1.414 | p.113, 115 | |
| 1 SD for an m-minute bar from IV | IV / sqrt(252 x 24 x 60 / m) x price | p.139-141 | 2-minute bars: divisor 425.96; IV 34%, $164.45 gives $0.13; a -$0.45 bar = -3.46 SD |
| Trading-hours correction | divisor 221.7 for 2-minute bars if only 252 x 6.5 h count | my check | His spikes are inflated by sqrt(24 / 6.5) = 1.92 |
| Rolling window | 20 changes; suits 20-30 minute views; shorten for very short frames | p.146 | His choice |
| Counting bins | 1.5-2.0, 2.1-2.5, 2.6-3.0, 3.1-3.5, 3.6-4.0 SD (and above 4.5 for 2-day) | p.109, 114 | |
| Thresholds he uses | 1.5 SD (counting); 2 SD (sizing examples); +1 SD up spike (reversal entry); 2.5-5 SD (big signal spikes) | p.109, 117, 152, Ch 4 | No formal rule for "successively smaller" |
| Strangle vs straddle | strangle: cheaper, bigger percentage gain | p.108 | |
| Weekend rule | no long trades across weekends, least of all the last before expiry | p.109 | |
| Down vs up | down moves pay a long strangle more (IV rises) | p.116-117 | |
| Backspread capital | he ties up $17,560 on the ISRG example | p.120-122 | See check in 2.9 |
| Backspread worst case at expiry | (width x short contracts x 100) - credit, at the long strike | my arithmetic | $9,240 on his example |
| Profit handling | close at a profit and restart; selling half has no evidence | p.124, 126 | |
| Final weekend | 33% of time to expiry; 39% of trading-clock time | p.158 | Two clocks, see check in 2.11 |
| Strike spacing (2010) | $2.50 under $25, $5 to $200, $10 above | p.10 | Dated |
| Straddle entry | only with the stock at a strike where call and put deltas match | p.10 | |
| Rally-end tell | option bid drops and spread widens near the end of a rally | p.9 | Claim only, no data |

### His standard-deviation ("price spike") method, exact enough to recode

**Daily version (Tables 3.7 and 4.1, p.100-101, 137-138)**
1. r_t = ln(C_t / C_{t-1}), close-to-close.
2. s_t = sample standard deviation (n-1) of the 20 most recent r (r_{t-19} .. r_t). Checked against his Amgen table (p.92):
   sample SD 0.0230 matches; population SD would give 0.0224.
3. One-SD dollar move: D_t = s_t x C_t.
4. Spike for the next day: z_{t+1} = (price change on day t+1) / D_t. The change being scored is never inside its own window.
5. The same D_t (from close-to-close returns) is used for all three kinds of change: close-to-close (C_{t+1} - C_t), overnight
   (O_{t+1} - C_t), intraday (C_{t+1} - O_{t+1}). He does not rescale for the shorter intraday or overnight span.
6. Check: D = 0.0269 x 168.18 = 4.52; next intraday change 0.53 gives 0.12 SD (p.100).
7. Weekday table: average |z| by weekday of day t+1 (absolute values, magnitude only) (p.101).
8. Counting: bins 1.5-2.0, 2.1-2.5, 2.6-3.0, 3.1-3.5, 3.6-4.0 (and above 4.5 for 2-day) (p.109, 114).

**Two-day version (p.113-114):** change from day-1 open to day-2 close, divided by D_t x sqrt(2) (or by the SD of 20 two-day
changes). Windows overlap day by day.

**Volatility by session (p.93-95):**
- Intraday vol = SD of the 20 latest open-to-close log changes x sqrt(252 x 24 / 6.5) = x 30.50.
- Overnight vol = SD of the 20 latest close-to-open log changes x sqrt(252 x 24 / 17.5) = x 18.59.
- Daily vol = SD of 20 close-to-close log changes x sqrt(252) = x 15.87.
- Ratio column in Table 3.6 = intraday vol / overnight vol.
- One-day 1 SD from implied vol: IV x price / 15.87; two-day: IV x price / 11.22 (p.110, 115).

**Intraday bars, rolling window (p.137-146):**
- Same as the daily steps, with each bar's close in place of the daily close. Window: 20 changes (he says this suits 20-30 minute
  views; shorten for very short frames). Bars used: 1 minute, 2 minutes, 10 ticks. Opening minute of the day excluded in the Ch 2
  tests (endnote 1).
- Variant (Table 4.3, p.144-146): move the window forward only every second bar, so two successive changes are scored against the
  same SD (stops one big spike from shrinking the next one's score). Check: SD 0.0455 scores -0.439 and +0.659; next SD 0.0461
  scores 0.651 and 0.217.

**Intraday bars, implied-volatility reference (p.139-141):**
- 1 SD for an m-minute bar = IV / sqrt(252 x 24 x 60 / m) x price. For 2-minute bars: sqrt(181,440) = 425.96; with IV 34% and
  price $164.45, 1 SD = $0.13; a -$0.45 bar = -3.46 SD.
- Note (my arithmetic): he spreads the year over 24-hour days. If only trading hours count (252 x 6.5 h), the divisor is 221.7, so
  his spikes are inflated by sqrt(24 / 6.5) = 1.92. His "4 SD" two-minute move is about 2.1 SD on a trading-hours clock. This
  explains much of his "36 times more 3 SD moves than theory".

**Thresholds he actually uses:** 1.5 SD (counting), 2 SD (trade sizing examples; "reasonable threshold" for PNRA / ISRG, p.117),
1 SD up spike as the reversal entry (p.152), 2.5-5 SD for the big signal spikes in Ch 4. No formal rule for "successively smaller"
spikes: he draws lines by eye.

### Hard numbers

| Claim | Value | Page | Sample |
|---|---|---|---|
| IBM insiders' average sale price vs public | $122.65 vs $103.21 (19%) | p.xiv | Jan 2008-May 2009, his calculation |
| DIA weekend news straddle | $5.12 to $5.77 at Monday's low (+12.7%) | p.5-7 | 1 trade |
| RIMM ATM IV on Thursday before 3-day weekend | 65% to 50%, about 2.3 points an hour | p.7-8, 161 | 1 day |
| RIMM 1:2 call ratio | $0.89 to $1.61 (+80%), stock +$0.19 | p.7-8, 162 | 1 trade |
| GS IV skew, 19 days out | 45% ATM / 63% far put (Jul 08); 95% / 145% (Mar 09) | p.12-13 | 2 dates |
| GS 3:1 put ratio, his odds | 87% above $60; 4.2% chance of loss; 7.2% a month | p.15-21 | Normal-curve model |
| GS expiries spanning 14-17 strikes | 3 of 15 | p.22-23 | Jan 2008-Mar 2009 |
| IV needed to price GS Sep 2008 fall | about 589% | p.22-23 | 1 expiry |
| GS gap, 16-17 Sep 2008 | close $133.01, open $120.94, low $97.78 | p.23-25 | 1 night |
| SPY 1-minute direction repeat | 44%-50% for 0.1%-0.7% moves | p.28-29 | 102,272 min, 2008-09 |
| AAPL speed-race minutes | 995 ticks, $0.43 range, net -$0.09 | p.38-41 | 24 Apr 2009 14:03-14:05 |
| AAPL next minute after an up minute | up 42%-47%, down 50%-57% (thresholds 0%-0.9%) | p.46 | 98,085 min, May 08-May 09 |
| AAPL spike-minute volume | 6.4x normal (517,445 vs 80,965) | p.47 | same |
| AAPL spikes over 1.3% that ran on | 15 of 23 (65%) | p.49 | same |
| AAPL 3rd-minute reversal after 2 same-way minutes | 51%-53% | p.51-53 | n = 21,000+ at 0% |
| AAPL 10-minute continuation after a 1% minute | 57% (44 of 77); avg +$0.16; 66 of 77 in Sep-Oct 08 | p.54-56 | 77 events |
| Next minute continues after close above 20-min high by 0.1% | 42.8% (3,527 cases); below low 42.7% | p.56-57 | AAPL, 98,085 min |
| Next minute rises after a drop of 0.5% / 0.6% below the 20-min low | 64.7% (n 170) / 67.0% (n 100) | p.58 | same |
| Average bounce after the biggest drops | $0.07-0.15 per share (breaks of 0.6%-1.0%) | p.58-59 | 24-100 cases |
| Dollar/yen next-minute reversal | 48% (any) to about 56-57% (big); avg 0.0177 yen | p.61-62 | 365,320 min, Apr 08-Apr 09 |
| Next tick repeats direction | 34.4% (any) down to 24% (moves of 11c+, n 25) | p.64-66 | AAPL, one afternoon, 60,000 ticks |
| Moving-average systems on random data | +23.9% (7 trades); +30% (14 trades) | p.69-72 | one random series each |
| Lotus $40 calls before the IBM bid | about $0.56 to $21.75; 1,043 contracts | p.74-76 | 1995, anecdote |
| Autozone vols by session | close-close 36.1%, overnight 13.7%, intraday 64.5%; ATM IV 32% | p.96-97 | 20 days to 3 Jun 2009 |
| Intraday / overnight vol ratio | 1.2 (BP) to 7.5 (BAX); most 3-5 | p.98 | 15 stocks, one date (3 Jun 09) |
| Annualisation factors | 15.87 / 30.50 / 18.59 | p.94-95 | arithmetic |
| SPY: 24-hour move vs 6.5-hour move | only 1.2 times | p.105-106 | SPY, Jun 08-Jun 09 |
| Calmest weekday | Friday (AAPL close-to-close 0.70 SD; SPY about 0.70) | p.102-105 | same year |
| Intraday moves of 1.5-2.0 SD per year | 19 each for PNRA and ISRG | p.109 | 2 stocks, 1 yr |
| Strangle gain if the stock moves 2 SD in a day (model) | +33% PNRA, +20-24% ISRG; 3 SD: +75%, +44-53% | p.111 | Black-Scholes, IV fixed |
| His headline | 66 trades a year averaging +28% (31 PNRA + 35 ISRG) | p.112 | Winning days only |
| Same over 2 days (model) | +61.5% PNRA, +43.7% ISRG | p.116 | Black-Scholes |
| 2-day moves above 1.5 SD | 15.3% of windows (normal 13.4%) | p.114-115 | 2 stocks, 1 yr |
| ISRG 2-day moves above 3.5 SD | 2% (normal 0.047%) | p.115 | 5 cases |
| Backspread (model) | +7.9% of capital at 2 SD up; -0.7% worst over 2 days; 4.3% credit kept on a fall | p.123 | one ISRG setup |
| Large moves vs volatility level | about 17-19 moves >2 SD and about 4-5 >3 SD per stock per year at every vol level | p.127-128 | 1,771 stocks over $20, Jun 08-Jun 09 |
| 2007 comparison (no table) | big moves twice as likely for stocks with IV over 70% | p.128 | stated only |
| Goldman 2008 straddle decay | over $1.30 per day per share | p.125 | one stock |
| Two-minute moves over 3 SD vs ATM IV | 10.8% vs 0.3% (about 36x) | p.141-142 | Autozone, 1 day, 195 bars; inflated about 1.9x by his 24-h clock |
| Rolling window length | 20 changes (fits 20-30 min views) | p.146 | his choice |
| Final weekend share of time to expiry | 33% (39% of trading time left) | p.158 | arithmetic |
| Easter 2009 closure | 89.5 h = 47% of 192 h left | p.160 | arithmetic |
| $100 call, 50% IV, over the Easter weekend | $3.19 to $2.47 | p.161 | calculator |
| OIH after oil report | front call $1.41 to $0.35; put $0.58 to $1.95 in about 3 h | p.165-166 | one day, entry with hindsight |

---

## Strategy cards

| Name | Structure | When the author uses it | Risk (defined? needs margin?) | Adjustments / exit | Page |
|---|---|---|---|---|---|
| Weekend news straddle | Long ATM straddle bought at Friday's close | A scheduled speech or event over the weekend | Defined (premium); no margin | Sell into Monday's move | p.5-7 |
| Pre-long-weekend call ratio | Long 1 call, short 2 calls one strike higher | Morning of the last trading day before a long weekend near expiry | Undefined (one naked call); needs margin. Not allowed. Twin: long call butterfly, short iron butterfly / condor, or credit spread | Close the same afternoon, before the weekend | p.7-8, 158-163 |
| 3:1 put ratio on crisis skew | Short 3 far puts, long 1 nearer put, for a credit | High IV and steep skew; priced with 30 days left (his skew tables are 19 days out) | Undefined (naked puts); needs margin. Not allowed | None; he shows it fails in crash months | p.15-23 |
| Put backspread into news | Long 2 lower puts, short 1 higher put, about zero cost; or far puts paid for with far calls | Before a possible gap down | Backspread: defined with a spread account. Risk reversal: naked call, not allowed | None given (hindsight example) | p.23-25 |
| Minute breakout continuation | Buy after a strong minute or a 20-minute high | He tests it and rejects it | n/a (stock trade; outside the owner's options-only rule) | n/a | p.55-57 |
| Big-down-minute bounce | Buy after a break below the 20-minute low | He tests it and calls it too small | n/a (stock trade; outside the owner's options-only rule) | n/a | p.58-66 |
| Unusual option volume | Follow heavy cheap OTM option buying | Before takeovers (anecdotes) | n/a | No rule | p.74-76 |
| Calendar on an IV rift | Short near expiry, long next expiry, same strike | When one expiry shows lower IV than its neighbours | Defined (debit) if the long leg outlives the short | None given | p.86-87 |
| Intraday long strangle (core) | Delta-neutral long strangle, strikes one apart, about 15 days left | 9:30, on stocks with high intraday / overnight vol ratio and many big intraday moves | Defined; no margin | Sell at 16:00; never over a weekend | p.93-97, 106-112 |
| Two-day strangle | Same strangle held one night | When day 1 shows a move worth carrying | Defined; no margin | Sell 16:00 day 2; avoid nights near expiry and weekends; prefer small repeated profits | p.112-116 |
| Weekday filter | Not a trade: pick days by average move size | Avoid Friday for long-move trades | n/a | n/a | p.99-105 |
| Call ratio backspread | Short 1 near call, long 2 farther calls, small credit, about delta-neutral | When IV is so high that straddles bleed | Defined (each short covered by a farther long); needs a spread account; worst case at the long strike at expiry | 9:30 day 1 to 16:00 day 2; close at a profit and restart | p.117-125 |
| Spike A: uptrend tiring | Shrinking up spikes, then a large down spike | Exit longs / time a bearish leg | Depends on the leg used | Timing only | p.143-148 |
| Spike B: instability | Widening funnel of spikes, flat price | Expect a sharp move; direction unknown | Depends on the leg used | Timing only | p.149-151 |
| Spike C: big opposite pair | Two very large opposite spikes after a move | Close the winning side, open the other | Depends on the leg used; a short put leg alone is naked, not allowed | Timing only | p.148-150 |
| Spike D: downtrend ending | Shrinking down spikes, then a +1 SD up spike | He sells puts or buys calls | Short puts undefined, not allowed. Twin: bull put spread, long call, call debit spread | Timing only | p.152-153 |
| Spike E: tick bars | Same shapes on 10-tick bars | Very short frames | Depends on the leg used | Timing only | p.153-155 |
| Scheduled report fade | Sell calls at the post-report peak, or buy puts | After the Wednesday 10:30 oil report, when the first move reverses | Short calls undefined, not allowed. Twin: bear call spread, long put, put debit spread | Exit when the spike chart shows growing up spikes and shrinking down spikes | p.159-167 |
| Earnings / macro events | No concrete trade | IV rises before, collapses after | n/a | n/a | p.159 |

---

## Testable rules for SPY / SPX

Notation: z = his spike score (method above), 20-bar window, sample SD. "Chain" = whole SPY chain Nov 2025-Oct 2026. "0DTE quotes"
= SPY same-day 1-minute bid / ask 2016-2023 (before Nov 2022 mostly Mon / Wed / Fri expiries). "Bars" = SPY 1-minute bars
2016-2026. All option fills at bid / ask.

| # | Rule (codeable) | No-margin fit | Already tested? | Data |
|---|---|---|---|---|
| D-T1 | Weekday profile: mean abs(intraday change) / prior-day 1 SD (his daily method) by weekday; then 0DTE ATM straddle bought 9:35, sold 15:55, P&L split by weekday | Yes (long straddle) | Partly: straddles lose at every hour; weekday split not reported | Bars; 0DTE quotes; chain |
| D-T2 | His core trade on dailies: buy delta-neutral next-day strangle (nearest call above, put below spot) at 9:35, sell 15:55 same day; repeat with 2-day options | Yes | No (only same-day options tested) | Chain |
| D-T3 | Two-day hold: buy 2-day strangle 9:35 day 1, sell 15:55 day 2; skip if a weekend falls between | Yes | No. Background: the next-day ATM straddle was a median 10% cheaper after one night (overnight test, see Cautions) | Chain |
| D-T4 | Weekend decay, defined risk: last trading day before a weekend, 9:35 sell ATM iron butterfly (wings about 1% out) on the first expiry after the weekend; buy back 15:55. Control: same trade Mon-Thu on the next-day expiry. Flag 3-day holiday weekends | Yes (iron fly) | No. Tested short flies were same-day held to the close, or next-day held overnight 15:55 to 09:35 (failed); this daytime leg is not run | Chain |
| D-T5 | IV drift measurement (no trade): ATM IV of the next expiry at 9:35 vs 15:55, by weekday and before holidays | n/a | No | Chain |
| D-T6 | Downtrend end (Ch 4 D): 30-min return <= -0.4%, last 3 down spikes strictly shrinking in abs(z), current z >= +1.0, go long. Screen: SPY return next 15 / 30 / 60 min, AUC. If AUC >= 0.60: buy 0DTE ATM call or $2-wide call debit spread, exit +30 min or 15:55 | Yes (long call / debit spread; his short put becomes a bull put spread) | Close cousin of the Bollinger + RSI reversal test (no edge). Narrow debit spreads did worse than the single option | Bars, then 0DTE quotes |
| D-T7 | Uptrend end (Ch 4 A): 30-min return >= +0.4%, last 3 up spikes strictly shrinking, then z <= -2.5, go short; mirror of D-T6 with puts / put debit spread | Yes | Same family as D-T6 | Bars, 0DTE quotes |
| D-T8 | Instability trigger (Ch 4 B / C): prior 20-bar SD in the day's bottom third, then two bars within 3 bars with abs(z) >= 2.5 and opposite signs, buy 0DTE ATM straddle, exit +30 / +60 min or 15:55. Screen first: realised abs(move) next 30 min vs same time-of-day baseline | Yes | Unconditional long vol tested (loses); this trigger not tested | Bars, 0DTE quotes |
| D-T9 | Big-minute bounce (Ch 2): 1-min return <= -3 x 20-min SD (or <= -0.3%): P(next minute up), mean next 1-5 min return | Underlying only (he says the bounce is too small for a public customer, p.59) | Matches reversal tests (no edge) | Bars |
| D-T10 | 20-min breakout: minute close > prior 20-min high by >= 0.1%: next-minute continuation rate (his about 43%) | Underlying only | Matches opening-range break / late momentum (no effect) | Bars |
| D-T11 | Event fade: FOMC days, from 14:05 to 15:30, first D-T6 / D-T7 signature in the opposite direction of the first post-release move, debit spread that way; alt: sell ATM iron fly at 14:10, close 15:55 | Yes (debit spread / iron fly; his naked call sale becomes a bear call spread) | No | 0DTE quotes, chain; needs FOMC date list (owner to supply) |
| D-T12 | Call ratio backspread on next-day options: 9:35 sell 1 call about 0.40 delta, buy 2 calls about 0.20 delta for near-zero or credit; close 15:55. Put version too | Yes (each short covered by a farther long; max loss = width minus credit, at the long strike) | Related to long vol (loses); credit side not tested | Chain; 0DTE quotes |
| D-T13 | Adjacent-expiry calendar: when next-day ATM IV is below same-day ATM IV by more than X vol points at 10:00 (X from the sample's top decile), buy next-day / sell same-day ATM, close 15:55 | Yes (debit calendar; long leg outlives short) | No | Chain |
| D-T14 | Session-vol regime filter: 20-day intraday vol / overnight vol (his factors 30.50 / 18.59) in top quintile, buy 0DTE ATM straddle at 9:35, exit 15:55; compare with bottom quintile | Yes | Unconditional tested (loses); conditional not | Bars (daily open / close), 0DTE quotes |
| D-T15 | Option spread widening at the end of a rally (p.9). After a 15-minute SPY rise above 0.3%, flag minutes where the ATM call spread widens by over 50% vs its 15-minute median; test SPY's next 15-minute return (was T11 in part 1) | n/a | Yes in spirit: intraday reversal signals had no edge | 0DTE quotes, chain |
| D-T16 | Minute-3 reversal (p.51-53). After two SPY minutes moving the same way, bet on reversal in minute 3 (was T12 in part 1) | n/a | Yes: intraday reversal on options has no edge; likely bid-ask bounce | 0DTE quotes / bars |

Not worth coding: the 3:1 naked GS put ratio (monthly, naked, and Augen himself shows it fails in crash months), insider-volume
watching and oil-stock events (single-stock ideas).

Suggested order if any are run: D-T5 and D-T1 first (measurement only, cheap), then D-T4 and D-T2 (the two with a real mechanism
on daily expiries), then the spike screens D-T6 to D-T8 on bars with the AUC 0.60 gate before touching option quotes.

---

## Cautions

**Does not carry over to SPY / SPX dailies, or is already answered (my judgment).**
- **The core "intraday options are cheap" claim.** Augen compares options priced on 24-hour volatility with moves annualised as if
  the 6.5-hour session repeated 3.7 times a day. On a like-for-like per-day basis, his own Autozone numbers show intraday realised
  movement (2.11% a day) about equal to what the 32% IV priced for a whole day (2.02%). Same-day SPY options are priced directly on
  the session's variance, with no overnight in them. Our real-quote result (long same-day straddles and flies lose at every hour)
  says the market prices intraday variance fully, or more. His idea is answered for same-day options.
- **The other half, "options are dear overnight".** Tested once on SPY next-day options (plan filed first:
  `D:\0dte\ibkr_analysis\anatomy\PREREG_2026-11-25_augen-overnight-fly_v1.md`). A $2-wide short iron butterfly sold at 15:55 and
  bought back at 09:35 next morning, 244 nights Nov 2025-Oct 2026: +$0.51 a butterfly at mid prices (not different from zero);
  -$13.21 with the spread crossed and $5.60 fees; 11% winners; negative in both halves and in 12 of 12 months. The at-the-money
  straddle was a median 10% cheaper next morning. So overnight premium on SPY is fairly priced at mid and cannot be collected
  after costs. One year, SPY not SPX, quotes not a fresh sample.
- **His strangle profits.** They are model prices on days already known to have moved 1.5-3 SD. They ignore the quiet days. Not
  evidence.
- **Minute breakouts and minute reversals.** He found them too small in 2008-09; we found no option edge in reversal signals,
  opening-range breaks, late-day momentum, or MACD / KDJ timing. Consistent.
- **Two-minute "fat tails vs IV".** Mostly his clock choice (1.92x). Not a usable edge.
- **Insider volume, oil-stock events, single-stock selection by spike counts.** SPY / SPX is one underlying; stock screening does
  not apply.
- **Naked structures** (1:2 front ratios, short puts at the low, short calls after a spike, the 3:1 put ratio). Not allowed; only
  their defined-risk cousins are candidates. Narrow debit spreads on same-day signals did worse than the single option in our
  tests (two extra crossings), so a spread version is not automatically safer for the result.

**Might carry over (worth a cheap test; my judgment).**
- **His holding pattern on options with 1-2 days left.** Buying a next-day or 2-day strangle at the open and selling at the close
  is the exact Ch 3 trade. With daily expiries it can be tested on real quotes (2025-26 chain). Prior: it loses like the same-day
  version, because dealers mark IV down through the day (his own RIMM example shows this). But it is untested.
- **The "weekend / holiday decay is charged on the last trading day" effect (Ch 5).** This is a market efficiency, as he says, so
  the money is on the SHORT side of it: options expiring after a weekend lose value through Friday even if SPY is flat. A
  defined-risk short (iron butterfly / condor on the Monday expiry, opened Friday morning, closed Friday afternoon) tests it. It
  differs from our tested same-day short iron fly (held to expiry the same day) and from the overnight fly (close to next open).
  Holiday weekends (3-day) should show it most.
- **Weekday pattern.** Friday calm, Tuesday "intraday-heavy" in 2008-09. A cheap slice of our existing straddle tests by weekday.
  Low prior: one crisis year.
- **Event days (FOMC 14:00, CPI pre-open).** IV rise before and collapse after is real for SPX. The defined-risk versions (short
  iron fly after the release, or a debit spread in the direction of the post-release reversal) are testable on our quotes. His one
  OIH example is hindsight-picked.
- **Spike-chart signals.** Codeable from SPY 1-minute bars. They are reversal / volatility-timing signals, the family that has
  failed for us. Worth a fast screen only on the underlying (AUC gate 0.60) before any option test. The "opposing big pair after
  calm predicts a bigger move" version is a volatility trigger, which we have not tested conditionally.
- **Calendar on IV kinks between adjacent daily expiries.** With five expiries a week there are many adjacent pairs. A calendar is
  defined risk. Untested.
- **Backspread.** Defined risk with a spread account. Behaves like long volatility with a small credit cushion; expect it to share
  the long-straddle result, but the "flat or down = small win" side is different enough to price once.

**Process lessons that carry over.** His random-chart demo is a good reminder for our test rules; his window choice (20 changes)
and thresholds (1.5 / 2 SD) are reasonable defaults for any spike feature; never trust a model-priced option result over quotes.

**Dated material.** One crisis year (2008-09, VIX 20 to 80). Strike spacing of $2.50 / $5 / $10 (p.10). Monthly expiries only;
the "final weekend" arithmetic assumes them. Margin-based returns on naked trades (p.15-19). Penny pricing was new (p.8-10).

**Weak evidence, by chapter.**
- Ch 1-2 minute tests: large samples, sound, and they argue against trading the patterns. The reversal rates sit on last-trade
  prices and include unchanged minutes.
- Ch 3: two hand-picked stocks, Black-Scholes prices with IV fixed, winners only.
- Ch 4: six charts read by eye; no counts.
- Ch 5: one stock-day each (RIMM, OIH); the OIH entry is the hindsight peak.

**Things in the source notes that do not reconcile (found when this file was built).**
- RIMM 9 Apr 2009: "2.3 an hour" is IV points in part 1 (p.7-8) and percent of position value in part 2 (p.162). Only the IV
  reading fits the arithmetic. Resolved against the scan: p.8 and p.163 attach it to the IV fall.
- p.112: 19 moves of 1.5-2.0 SD per stock, "average 2.1-2.2 SD", "66 trades": the three cannot all describe the same set.
  Resolved against the scan: 66 = 31 (PNRA) + 35 (ISRG), all moves above 1.5 SD; 2.1-2.2 SD is the average over that range.
- Backspread capital: $17,560 does not equal "strike width plus the credit" ($10,760). Resolved against the scan (p.122): it
  is width $10,000 + short-call proceeds $4,160 + long-call cost $3,400.
- Easter weekend: 47% (Friday clock) and $3.19 to $2.47 (Saturday clock) use different clocks.
- GS put ratio: 7.2% a month compounded over 12 months is about 130%, not 144% (p.15-19); his compounding period is not noted.
- ISRG second spike chart: caption 11 Jun 2009, text "the next day" after 4 Jun (p.150-151).
- Chapter 1 ends on p.33 in one note file and p.34 in the other.
- Up minutes over 1.1% tended to continue (55%-65%, p.46-49) while down breaks of 0.4%-0.7% tended to bounce (63%-67%, p.58).
  Not a contradiction (both say "next minute up"), but both sit on small samples from Sep-Oct 2008.
