# Augen, Day Trading Options (2010): study notes, part 2

Book: Jeff Augen, "Day Trading Options: Profiting from Price Distortions in Very Brief Time Frames" (FT Press, 2010).
Covered here: printed pages 55 to 174 (scan files p071 to p189). Part 1 (another agent) covers the front of the book.
All page numbers below are PRINTED page numbers.

Scan notes:
- File p096 is missing (could not be converted). The file-to-page offset changes there: p095 is printed 79, p097 is printed 82. So the missing file is most likely printed 81, the opening page of Chapter 3 with its "Key Concepts" list. Printed 80 is probably blank. Nothing else in Chapter 3 seems to depend on it.
- From p097 on, file number = printed page + 15 (not +16).
- Printed 169-173 are the index, 174 is "About the Author". Skimmed only.

Book layout (contents, files p008-p009):
- Ch 1 Basic Concepts, pp 1-33 (part 1)
- Ch 2 New Directions in Automated Trading, pp 35-79 (this part covers pp 55-79: the end of "Testing the Market's Efficiency", "Fooled by Randomness", "Insider Trading", "Summary")
- Ch 3 Trading Volatility Distortions, pp 81-130
- Ch 4 Working with Intraday Price Spike Charts, pp 131-156
- Ch 5 Special Events, pp 157-168

Sample warning that applies to almost everything below: nearly all data is June 2008 to June 2009, the banking crisis. Many single examples are one stock on one day. Option results in Chapter 3 are Black-Scholes calculator outputs, not traded quotes.

---

## 1. The chapters, one paragraph each

**Ch 2, end (pp 55-79): markets are efficient at the minute level.**
He tests whether a big one-minute move carries on into the next minute. It does not. For Apple (one year, 2008-09) and for dollar/yen, the next minute slightly reverses, and the reversal grows a little with the size of the first move. At the tick level the reversal is strong and clean, but each move is pennies. His conclusion: these effects are real but far too small for a public customer after spreads and commissions; only fast institutional computers can farm them. He then shows that a simple moving-average system makes good money on a random-number price chart, to warn about over-fitting and to argue that "cut losers, ride winners" rules can look profitable on pure noise. He ends with insider trading: unusual out-of-the-money option volume before takeovers (Lotus 1995, Cognos 2007). Summary: chart-pattern edges are gone; the next chapter looks at option pricing distortions instead, which do not need a direction call.

**Ch 3 (pp 81-130): options are mispriced by time of day.**
Implied volatility surfaces (strike x expiry) have hills and rifts that can be traded, for example with calendars. The main idea: volatility should be measured separately for the trading session (open to close) and the overnight gap (close to open). For many stocks the open-to-close volatility, annualised his way, is several times the overnight volatility, while option prices follow close-to-close volatility. So, he argues, options are cheap during the trading day and dear overnight. The trade is to buy a delta-neutral strangle at the open and sell it at the close (or hold one night at most), on stocks whose intraday-to-overnight ratio is high and whose large intraday moves (in standard deviations) are frequent. He also prices a call ratio backspread as a lower-decay alternative, splits moves by weekday (Friday calmest, Tuesday most "intraday" for Apple and SPY), and shows that large moves are about equally frequent at every volatility level across 1,771 stocks.

**Ch 4 (pp 131-156): price-spike charts.**
Re-express every bar's price change in standard deviations, measured against a rolling window of the previous 20 changes, and plot it as a histogram under the price chart. He reads four shapes from it: shrinking spikes in the trend direction (trend tiring), a widening envelope of spikes in both directions (instability), a large pair of opposite spikes after calm (end of a trend or start of a move), and a reversal spike after a run of shrinking counter-spikes. He says these cannot predict direction or size, only timing, and suggests using them to enter, exit, or leg into multi-part option trades. He also shows that, measured against the at-the-money implied volatility, two-minute moves of 3+ SD are about 36 times more common than theory says. All evidence is a handful of hand-picked charts (Autozone, Intuitive Surgical, Amazon, 2009).

**Ch 5 (pp 157-168): special events.**
Two kinds. First, calendar gaps: before a long weekend near expiry the market cuts option prices during the last trading day (implied volatility falls through the day, then is restored on Monday). His single example (Research in Motion, Easter 2009) made 80% in one day with a 1-long / 2-short call ratio. Second, scheduled news: the Wednesday 10:30 oil inventory report moves oil stocks for hours while the market digests it; he trades the oil-services ETF (OIH) on one day using the spike chart to spot the end of the move. He warns of reversals after the first reaction and of short squeezes.

---

## 2. Every strategy, signal or trade structure

### 2.1 Minute breakout continuation (he rejects it)
- What: after a strong minute, bet the next minute(s) continue.
- Entry tested: (a) first minute of a sequence up by at least a threshold (0% to 1.0%), check whether the uptrend holds to minute 11 (p 55); (b) minute 21 closes above the high (below the low) of the previous 20 minutes by a threshold of 0% to 1.0% in 0.1% steps; check minute 22 (Table 2.7, p 57). Opening minutes excluded (endnote 1, p 79).
- Result: (a) 49% at 0%, rising to 57% at a 1% threshold, but the average gain is only $0.16 and 66 of the 77 events fall in Sep-Oct 2008. (b) Next minute continues only about 43% of the time at every threshold.
- Evidence: Apple, 98,085 minutes, 14 May 2008 to 14 May 2009.
- His view: not tradable by the public. Note: same family as our opening-range-break and late-day momentum tests (no effect).

### 2.2 Big down minute, then bounce (he rejects it as too small)
- What: after a large one-minute drop, the next minute tends to rise.
- Entry: minute 21 closes below the low of the prior 20 minutes by at least X%.
- Result (Table 2.8, p 58): share of next minutes that close up rises from 54% (any break) to 63-67% for breaks of 0.4% to 0.7%; the average bounce grows from $0.01 to about $0.11-0.15. Sample at the big end is small (24 to 170 events).
- Same test on dollar/yen (Tables 2.9-2.10, pp 61-62): 365,320 minutes, Apr 2008-Apr 2009; next minute reverses 48% (any move) to about 56-57% (big moves); the average reversal is under 2/100 of a cent.
- Tick level (Table 2.11, p 64): 60,000 Apple ticks on one afternoon (24 Apr 2009), same-price ticks removed. The next tick repeats direction only 34% of the time for any move, 24% for moves of 11 cents or more (25 cases).
- What drives it, he says: short covering after sharp drops; at tick level, order flow that the market cannot erase.
- His verdict: real but too small after spreads; only HFT can use it. Matches our finding that intraday reversal signals have no edge in option P&L.

### 2.3 Moving-average systems on random data (a warning, not a strategy)
- Test 1 (pp 67-70): random walk (each close = prior close plus a uniform random number from -2 to +2, endnote 3), 510 days, 20/50-day crossover. 7 round trips, +23.9%.
- Test 2 (pp 71-73): buy when price crosses above the 50-day average, but only if within 2.5% of the 10-day high; sell when price is more than 2.5% below the high of the last 10 closes. 14 trades, +30% on random data. A 20-day average doubles the trade count to 30.
- Lesson he draws: rules that cut losses fast and hold winners can show profit on pure noise; back-test optimisers make this worse. Matches the owner's existing test rules (holdouts, paired differences).

### 2.4 Unusual option volume before news (anecdotes only)
- What: heavy buying of cheap out-of-the-money options before a takeover hints at insiders.
- Examples (pp 74-76): Lotus, June 1995: the $40 calls went from almost no volume to 400+, then 1,043 contracts at about $0.56 the day before IBM's bid; next day worth $21.75. Cognos, Nov 2007: rose 4.1% and then 7.6% over two days while the Nasdaq 100 fell; bid announced the next Monday. Also 9/11 put volume. OCC treats orders over 200 contracts as institutional.
- No rule, no count, no test. Single-stock only; not usable for SPY.

### 2.5 Calendar on an implied-volatility "rift"
- What (pp 86-87): on SPY (1 June 2009, SPY $94.43) the second expiry month showed consistently lower implied volatility than its neighbours. He suggests short the near (June) call, long the next (July) call, for a bullish trader.
- Evidence: one surface on one day. No P&L shown.
- Defined risk: a long calendar (long later expiry, short earlier, same strike) is a debit spread.

### 2.6 Intraday long strangle on "cheap intraday volatility" (his core trade)
- Idea (pp 93-97, 106-112): options are priced off close-to-close volatility, but most movement happens in the 6.5 trading hours. So buy options at the open, sell at the close, and do not carry them overnight.
- Stock choice: high ratio of intraday (open-to-close) to overnight (close-to-open) volatility, and many large intraday moves in the past year (count of days whose open-to-close move exceeded 1.5, 2, 2.5, 3 SD). Avoid trades spanning weekends, especially the last weekend before expiry (p 109).
- Structure: delta-neutral long strangle, strikes one apart around the price (PNRA $55 call / $50 put; ISRG $155 call / $150 put, or $155 / $145, which did better). Delta-neutral centre found with Black-Scholes. Strangles preferred to straddles: cheaper, bigger percentage gain (p 108). Expiry: about 15 days left (front month).
- Entry: 9:30. Exit: 16:00 the same day.
- His numbers (Tables 3.10-3.11, p 111): with the stock moving 2 SD intraday, PNRA strangle +33%, ISRG +20% (+24% with the wider strangle); at 3 SD, +75% and +44% (+53%).
- His headline (p 112): each stock had 19 intraday moves of 1.5-2.0 SD in a year, average 2.1-2.2 SD, so he "conservatively" expects 66 trades a year averaging +28%.
- What drives the profit, per him: intraday realised volatility far above the volatility priced into the option.
- Evidence quality: hand-picked two stocks; one crisis year; option prices are model outputs with implied volatility held fixed. **Big flaw: he only counts the days with a big move. He does not price the strangles bought on the ~220 other days of the year, which lose.** You cannot know in the morning which day will move. So "66 returns averaging 28%" is not a strategy result.
- Risks he names: transaction costs and spreads; time decay; weekends; holding long trades.
- Also the volatility arithmetic is shaky (my check, section 5): on the same per-day basis, Autozone's open-to-close move (daily SD 2.11%) is about equal to what the 32% implied volatility prices for a whole day (2.02%), not double.
- Status for us: same-day long straddles already lose at every hour on real SPY quotes. The untested piece is his exact holding pattern on options with one or more days left (see rule T2).

### 2.7 Two-day strangle (hold one night)
- What (pp 112-116): open at 9:30 on day 1, close at 16:00 on day 2. Avoid nights near expiry and weekends.
- His reasoning: rumours trade during the day, news comes after the close, the move continues next day (or reverses); one night costs only a little decay. Decide whether to keep the trade overnight from the size of the day-1 profit; generally prefer taking small profits repeatedly.
- 2-day SD = 1-day SD x 1.414 (or SD of 20 two-day changes) (p 113).
- Counts (Table 3.12, p 114): moves from day-1 open to day-2 close above 1.5 SD: 36 (PNRA) and 41 (ISRG) in a year, i.e. 15.3% of windows (normal model: 13.4%). ISRG had 5 moves over 3.5 SD (2%, against 0.047% normal), two over 4.5 SD (4.83 and 6.18). Windows overlap (endnote 6).
- Model gains (Table 3.13, p 116): at 2 SD, PNRA +61.5%, ISRG +43.7%.
- Same flaw as 2.6: only winning days counted.
- He adds that down moves are better than up moves, because falling prices lift implied volatility, so the put gains and the call holds value (pp 116-117).

### 2.8 Weekday choice
- Method (pp 99-104): average absolute size, in SD, of close-to-close, close-to-open and open-to-close moves, by weekday.
- Apple, 4 Jun 2008 - 3 Jun 2009 (Table 3.8, p 104): Mon 1.03 / 0.49 / 0.83; Tue 0.88 / 0.45 / 0.89; Wed 0.80 / 0.32 / 0.64; Thu 0.91 / 0.44 / 0.74; Fri 0.70 / 0.39 / 0.63 (C-C / C-O / O-C).
- SPY, same year (Fig 3.4, p 105, read off a bar chart, approximate): open-to-close about 0.74 Mon, 0.80 Tue, 0.59 Wed, 0.75 Thu, 0.63 Fri; close-to-close about 1.0, 0.88, 0.80, 0.88, 0.70.
- Reading: when the intraday bar is as big as the 24-hour bar, the day tends to reverse the overnight move. Tuesday showed that most; Friday is the calmest day and the worst for buying moves; weekend gaps were not bigger than other nights.
- Evidence: one year, one stock and SPY. No significance test.

### 2.9 Call ratio backspread
- What (pp 117-125): short 1 near-strike call, long 2 farther calls, roughly delta-neutral, usually opened for a small credit. Example: ISRG $148.92, short 10 x $155 calls at $4.16, long 20 x $165 calls at $1.70, credit about $760, 15 days left, 54% implied volatility.
- Entry 9:30 day 1, exit 16:00 day 2.
- Model results (Tables 3.14-3.15, pp 120-123), as % of the $17,560 capital tied up: up 1.5 SD +3.5%, down 1.5 SD +1.7%, up 2 SD +7.9%, down 2 SD +2.4%, worst case over the two days -0.7%.
- His case for it: loses slowly, wins quickly; if the stock falls, all calls expire and the credit is kept (4.3%); little time decay; good when implied volatility is so high that straddles bleed (Goldman Sachs in Sep-Oct 2008: a 10-lot straddle decayed over $1,300 a day, p 125). He lists six ways the opposite trade (forward ratio) fails (pp 118-119).
- Risks he gives: collateral; the -0.7% two-day loss. **Risk he leaves out:** held to expiry, the worst case is the stock pinned at the long strike: 10 x $10 x 100 minus the $760 credit, about $9,240 (my arithmetic).
- No-margin fit: every short call is covered by a higher long call, so risk is defined. Needs a spread-enabled account. He prices collateral at the strike width plus the credit (pp 120-122).
- Advice: close it at a profit and start again (p 124). Rule of selling half to recover cost: he says there is no evidence it helps (p 126).

### 2.10 Spike-chart timing signals (Chapter 4)
Common setup: bars of 1 minute, 2 minutes, or 10 ticks; each bar's change in SD against the previous 20 changes (section 3). He says none of these predicts size or direction of the coming move; they time entries, exits and legs.

- **A. Uptrend tiring.** Up spikes get successively smaller (draw a falling line over their tops), then a large down spike. Autozone, 22 Apr 2009, 2-minute bars: a 5.1 SD down spike at 12:28 ended a $5 rise (Fig 4.3, pp 143-144). ISRG 4 Jun 2009 from 10:45 (Fig 4.4, p 148).
- **B. Instability.** Spikes grow in both directions (a widening funnel) while the price stays flat; it ends with big spikes and a sharp move. ISRG 4 Jun 2009, 11:05-11:30: one big up spike at 11:24, three big down spikes at 11:25, 11:26, 11:28, then a fast drop (p 149). ISRG on a later day (caption says 11 Jun 2009; text says the next day): successively larger down spikes, then a 2.1 SD up spike followed by a 1.8 SD down spike, then a $2 fall (Fig 4.6, pp 150-151).
- **C. Big opposite pair = end of trend.** After the ISRG drop, two very large opposite spikes (roughly +2.5 and -4.5 SD) around 12:02-12:04; a rise started at 12:15 and ran to 12:53 (Figs 4.4-4.5, pp 148-150). He suggests this as a trigger to sell the put side of a combined trade, buy the call side, or take profit on long puts / short calls.
- **D. Downtrend ending.** A fall made of successively smaller down spikes, ended by an up spike of about 1 SD. Autozone at the open, 10 Jun 2009, 2-minute bars, falling with a 100-point Dow drop (Fig 4.7, pp 152-153). He calls that up spike the best entry to **sell puts** (high implied volatility, low price) or buy calls; reversals like this are common when the stock falls with the market rather than on its own news.
- **E. Tick bars.** Minute bars hide where in the minute the move happened. Amazon, 12 Jun 2009, 14:46-15:00, 10-tick bars (about 6 seconds each), window 20 bars = 200 ticks: after a quiet spell, a -4.3 / +3.1 SD pair started a several-minute drop; the drop ended with growing up spikes and shrinking down spikes (two rising parallel lines), finishing with a 2.5 SD up spike (Fig 4.8, pp 153-155).
- Evidence: 6 charts, 4 stocks, all hand-picked from 2009, read by eye. No counts, no hit rate, no test against random times.
- Note: sell-puts entries in D are naked shorts. Our version would be a bull put credit spread or a long call / call debit spread.

### 2.11 Pre-long-weekend price collapse (Easter 2009)
- What (pp 158-163): before a long weekend near expiry, option prices drop through the last trading day (implied volatility is marked down to absorb the coming decay) and recover on Monday.
- Sizes: normal final weekend = 33% of the remaining time to expiry and 39% of remaining trading time (p 158). Easter 2009 closed the market 89.5 hours, 47% of the 192 hours left (p 160). A $100 call at 50% IV on a $100 stock falls from $3.19 to $2.47 over that weekend (calculator, p 161).
- Example: Research in Motion, Thu 9 Apr 2009. At-the-money IV fell steadily from 65% at the open to 50% at the close. Trade: long 1 $60 call, short 2 $65 calls (1:2 ratio), cost $0.89 at the open, sold $1.61 at the close (+80%) while the stock moved only $0.19 (Fig 5.1, p 162). He says the value rose in a nearly straight line, about 2.3% an hour.
- He notes lower-risk names (tech) are cut more than risky ones (financials) (p 161).
- Evidence: one stock, one day. His claim that a bold investor could have made a year's return that weekend is hype.
- No-margin fit: the 1:2 call ratio has one naked short call. Not allowed. Nearest defined-risk forms: a long call butterfly ($60/$65/$70), a short iron butterfly or condor, or a credit spread, opened in the morning, closed before the weekend.

### 2.12 Scheduled report: oil inventory (EIA, Wed 10:30)
- What (pp 159-160, 163-167): implied volatility rises into the report and falls after; prices jump, then the market spends hours digesting.
- Example: OIH (oil services ETF), Wed 13 May 2009, expiry week (2 trading days left). Bearish report. OIH spiked to about $98.7 just after release, reversed, settled near $97, then fell to about $95 by early afternoon (Fig 5.2, p 165).
- Trades he lists (pp 165-166): sell front-month calls at the peak ($100 call $1.41 to $0.35 at the bottom, 3 hours later); June $100 call $5.40 to $3.75; buy May $95 puts ($0.58 to $1.95); June $95 put $4.50 to $6.04.
- Exit: the spike chart shows two rising parallel lines (up spikes growing, down spikes shrinking) before the bottom.
- Risks he names: the first reaction often reverses, sometimes harder than the first move; short squeezes cause sharp up spikes and wide option spreads; check short interest first (pp 166-167).
- Evidence: one day, entry at the "peak" chosen with hindsight.
- No-margin fit: selling calls naked is out; a bear call spread or a long put / put debit spread is the defined-risk version.

### 2.13 Earnings and other scheduled events (description only)
- Implied volatility can rise several-fold before earnings and collapses after, whatever the news. Hard to know if the pre-event IV is too high or low. Put-call parity lifts both sides, but the market usually fears one side, so one side ends up dear (p 159).
- Market-wide events: Fed (FOMC) decisions, presidential speeches, congressional votes, OPEC, foreign central banks (p 159). No concrete trade given.

---

## 3. His standard-deviation ("price spike") method, exact enough to recode

**Daily version (Tables 3.7 and 4.1, pp 100-101, 137-138)**
1. r_t = ln(C_t / C_{t-1}), close-to-close.
2. s_t = sample standard deviation (n-1) of the 20 most recent r (r_{t-19} .. r_t). I checked his Amgen table (p 92): sample SD 0.0230 matches; population SD would give 0.0224.
3. One-SD dollar move: D_t = s_t x C_t.
4. Spike for the next day: z_{t+1} = (price change on day t+1) / D_t. The change being scored is never inside its own window.
5. The same D_t (from close-to-close returns) is used for all three kinds of change: close-to-close (C_{t+1} - C_t), overnight (O_{t+1} - C_t), intraday (C_{t+1} - O_{t+1}). He does not rescale for the shorter intraday or overnight span.
6. Check: D = 0.0269 x 168.18 = 4.52; next intraday change 0.53 gives 0.12 SD (p 100).
7. Weekday table: average |z| by weekday of day t+1 (absolute values, magnitude only) (p 101).
8. Counting: bins 1.5-2.0, 2.1-2.5, 2.6-3.0, 3.1-3.5, 3.6-4.0 (and above 4.5 for 2-day) (pp 109, 114).

**Two-day version (p 113-114):** change from day-1 open to day-2 close, divided by D_t x sqrt(2) (or by the SD of 20 two-day changes). Windows overlap day by day.

**Volatility by session (pp 93-95):**
- Intraday vol = SD of the 20 latest open-to-close log changes x sqrt(252 x 24/6.5) = x 30.50.
- Overnight vol = SD of the 20 latest close-to-open log changes x sqrt(252 x 24/17.5) = x 18.59.
- Daily vol = SD of 20 close-to-close log changes x sqrt(252) = x 15.87.
- Ratio column in Table 3.6 = intraday vol / overnight vol.
- One-day 1 SD from implied vol: IV x price / 15.87; two-day: IV x price / 11.22 (pp 110, 115).

**Intraday bars, rolling window (pp 137-146):**
- Same as the daily steps, with each bar's close in place of the daily close. Window: 20 changes (he says this suits 20-30 minute views; shorten for very short frames). Bars used: 1 minute, 2 minutes, 10 ticks. Opening minute of the day excluded in Ch 2 tests (endnote 1).
- Variant (Table 4.3, pp 144-146): move the window forward only every second bar, so two successive changes are scored against the same SD (stops one big spike from shrinking the next one's score). Check: SD 0.0455 scores -0.439 and +0.659; next SD 0.0461 scores 0.651 and 0.217.

**Intraday bars, implied-volatility reference (pp 139-141):**
- 1 SD for an m-minute bar = IV / sqrt(252 x 24 x 60/m) x price. For 2-minute bars: sqrt(181,440) = 425.96; with IV 34% and price $164.45, 1 SD = $0.13; a -$0.45 bar = -3.46 SD.
- Note: he spreads the year over 24-hour days. If only trading hours count (252 x 6.5 h), the divisor is 221.7, so his spikes are inflated by sqrt(24/6.5) = 1.92 (my arithmetic). His "4 SD" two-minute move is about 2.1 SD on a trading-hours clock. This explains much of his "36 times more 3 SD moves than theory".

**Thresholds he actually uses:** 1.5 SD (counting), 2 SD (trade sizing examples; "reasonable threshold" for PNRA/ISRG, p 117), 1 SD up spike as the reversal entry (p 152), 2.5-5 SD for the big signal spikes in Ch 4. No formal rule for "successively smaller" spikes: he draws lines by eye.

---

## 4. Hard numbers worth keeping

| Claim | Value | Page | Sample |
|---|---|---|---|
| Next minute continues after close above 20-min high by 0.1% | 42.8% (3,527 cases); below low 42.7% | 56-57 | AAPL, 98,085 min, May 08-May 09 |
| Next minute rises after a drop of 0.5% / 0.6% below the 20-min low | 64.7% (n 170) / 67.0% (n 100) | 58 | same |
| Average bounce after the biggest drops | $0.11-0.15 per share | 58-59 | 24-100 cases |
| Uptrend from a 1% first minute lasts to minute 11 | 57% (49% at 0%); avg +$0.16; 66 of 77 in Sep-Oct 08 | 55-56 | AAPL 1 yr |
| Dollar/yen next-minute reversal | 48% (any) to ~56-57% (big); avg 0.0177 yen | 61-62 | 365,320 min, Apr 08-Apr 09 |
| Next tick repeats direction | 34.4% (any) down to 24% (moves of 11c+, n 25) | 64-66 | AAPL, one afternoon, 60,000 ticks |
| MA systems on random data | +23.9% (7 trades); +30% (14 trades) | 69-72 | one random series each |
| Autozone vols by session | close-close 36.1%, overnight 13.7%, intraday 64.5%; ATM IV 32% | 96-97 | 20 days to 3 Jun 2009 |
| Intraday / overnight vol ratio | 1.2 (BP) to 7.5 (BAX); most 3-5 | 98 | 15 stocks, one date (3 Jun 09) |
| Annualisation factors | 15.87 / 30.50 / 18.59 | 94-95 | arithmetic |
| SPY: 24-hour move vs 6.5-hour move | only 1.2 times | 105-106 | SPY, Jun 08-Jun 09 |
| Calmest weekday | Friday (AAPL C-C 0.70 SD; SPY ~0.70) | 102-105 | same year |
| Intraday moves of 1.5-2.0 SD per year | 19 each for PNRA and ISRG | 109 | 2 stocks, 1 yr |
| Strangle gain if the stock moves 2 SD in a day (model) | +33% PNRA, +20-24% ISRG | 111 | Black-Scholes, IV fixed |
| Same over 2 days (model) | +61.5% PNRA, +43.7% ISRG | 116 | Black-Scholes |
| 2-day moves above 1.5 SD | 15.3% of windows (normal 13.4%) | 114-115 | 2 stocks, 1 yr |
| ISRG 2-day moves above 3.5 SD | 2% (normal 0.047%) | 115 | 5 cases |
| Backspread (model) | +7.9% of capital at 2 SD up; -0.7% worst over 2 days | 123 | one ISRG setup |
| Large moves vs volatility level | ~17-19 moves >2 SD and ~4-5 >3 SD per stock per year at every vol level | 127-128 | 1,771 stocks over $20, Jun 08-Jun 09 |
| 2007 comparison (no table) | big moves twice as likely for stocks with IV over 70% | 128 | stated only |
| Goldman 2008 straddle decay | over $1.30 per day per share | 125 | one stock |
| Two-minute moves over 3 SD vs ATM IV | 10.8% vs 0.3% (about 36x) | 141-142 | Autozone, 1 day, 195 bars; inflated ~1.9x by his 24-h clock |
| Rolling window length | 20 changes (fits 20-30 min views) | 146 | his choice |
| Final weekend share of time to expiry | 33% (39% of trading time left) | 158 | arithmetic |
| Easter 2009 closure | 89.5 h = 47% of 192 h left | 160 | arithmetic |
| RIMM IV drift before Easter | 65% at open to 50% at close | 161 | one stock, one day |
| RIMM 1:2 call ratio | $0.89 to $1.61 (+80%), stock +$0.19 | 162 | one trade |
| OIH after oil report | front call $1.41 to $0.35; put $0.58 to $1.95 in ~3 h | 165-166 | one day, entry with hindsight |

---

## 5. What carries over to SPY / SPX daily expiries, and what does not (my judgment)

**Does not carry over, or is already answered:**
- **The core "intraday options are cheap" claim.** Augen compares options priced on 24-hour volatility with moves annualised as if the 6.5-hour session repeated 3.7 times a day. On a like-for-like per-day basis, his own Autozone numbers show intraday realised movement (2.11% a day) about equal to what the 32% IV priced for a whole day (2.02%). Same-day (0DTE) SPY options are priced directly on the session's variance, with no overnight in them. Our real-quote result (long same-day straddles and flies lose at every hour) says the market prices intraday variance fully, or more. His idea is answered for 0DTE.
- **His strangle profits.** They are model prices on days already known to have moved 1.5-3 SD. They ignore the quiet days. Not evidence.
- **Minute breakouts and minute reversals.** He found them too small in 2008-09; we found no option edge in reversal signals, opening-range breaks, late-day momentum, or MACD/KDJ timing. Consistent.
- **Two-minute "fat tails vs IV".** Mostly his clock choice (1.92x). Not a usable edge.
- **Insider volume, oil-stock events, single-stock selection by spike counts.** SPY/SPX is one underlying; stock screening does not apply.
- **Naked structures** (1:2 front ratios, short puts at the low, short calls after a spike). Not allowed; only their defined-risk cousins are candidates.

**Might carry over (worth a cheap test):**
- **His holding pattern on options with 1-2 days left.** Buying a 1DTE or 2DTE strangle at the open and selling at the close is the exact Ch 3 trade. With daily expiries it can be tested on real quotes (2025-26 chain). My prior is that it loses like the 0DTE version, because dealers mark IV down through the day (his own RIMM example shows this). But it is untested.
- **The "weekend / holiday decay is charged on the last trading day" effect (Ch 5).** This is a market efficiency, as he says, so the money is on the SHORT side of it: options expiring after a weekend lose value through Friday even if SPY is flat. A defined-risk short (iron butterfly / condor on the Monday expiry, opened Friday morning, closed Friday afternoon) tests it. It differs from our tested same-day short iron fly (held to expiry the same day). Holiday weekends (3-day) should show it most.
- **Weekday pattern.** Friday calm, Tuesday "intraday-heavy" in 2008-09. A cheap slice of our existing straddle tests by weekday. Low prior: one crisis year.
- **Event days (FOMC 14:00, CPI pre-open).** IV rise before and collapse after is real for SPX. The defined-risk versions (short iron fly after the release, or a debit spread in the direction of the post-release reversal) are testable on our quotes. His one OIH example is hindsight-picked.
- **Spike-chart signals.** Codeable from SPY 1-minute bars. They are reversal / volatility-timing signals, the family that has failed for us. Worth a fast screen only on the underlying (AUC gate 0.60) before any option test. The "opposing big pair after calm predicts a bigger move" version is a volatility trigger, which we have not tested conditionally.
- **Calendar on IV kinks between adjacent daily expiries.** With five expiries a week there are many adjacent pairs. A calendar is defined risk. Untested.
- **Backspread.** Defined risk with a spread account. Behaves like long volatility with a small credit cushion; expect it to share the long-straddle result, but the "flat or down = small win" side is different enough to price once.

**Process lessons that carry over:** his random-chart demo is a good reminder for our test rules; his window choice (20 changes) and thresholds (1.5 / 2 SD) are reasonable defaults for any spike feature; never trust a model-priced option result over quotes.

---

## 6. Testable rules

Notation: z = his spike score (section 3), 20-bar window, sample SD. "Chain" = whole SPY chain Nov 2025 - Oct 2026. "0DTE quotes" = SPY same-day 1-min bid/ask 2016-2023 (before Nov 2022 mostly Mon/Wed/Fri expiries). "Bars" = SPY 1-minute bars 2016-2026. All option fills at bid/ask.

| # | Rule (codeable) | No-margin fit | Already tested? | Data |
|---|---|---|---|---|
| T1 | Weekday profile: mean |intraday change| / prior-day 1 SD (his daily method) by weekday; then 0DTE ATM straddle bought 9:35, sold 15:55, P&L split by weekday | Yes (long straddle) | Partly: straddles lose at every hour; weekday split not reported | Bars; 0DTE quotes; chain |
| T2 | His core trade on dailies: buy delta-neutral 1DTE strangle (nearest call above, put below spot) at 9:35, sell 15:55 same day; repeat with 2DTE | Yes | No (only 0DTE tested) | Chain |
| T3 | Two-day hold: buy 2DTE strangle 9:35 day 1, sell 15:55 day 2; skip if a weekend falls between | Yes | No | Chain |
| T4 | Weekend decay, defined risk: last trading day before a weekend, 9:35 sell ATM iron butterfly (wings about 1% out) on the first expiry after the weekend; buy back 15:55. Control: same trade Mon-Thu on the next-day expiry. Flag 3-day holiday weekends | Yes (iron fly) | No (tested short fly was same-day, held to close) | Chain |
| T5 | IV drift measurement (no trade): ATM IV of the next expiry at 9:35 vs 15:55, by weekday and before holidays | n/a | No | Chain |
| T6 | Downtrend end (Ch4 D): 30-min return <= -0.4%, last 3 down spikes strictly shrinking in |z|, current z >= +1.0 → long. Screen: SPY return next 15/30/60 min, AUC. If AUC >= 0.60: buy 0DTE ATM call or $2-wide call debit spread, exit +30 min or 15:55 | Yes (long call / debit spread; his short put becomes a bull put spread) | Close cousin of the Bollinger+RSI reversal test (no edge) | Bars, then 0DTE quotes |
| T7 | Uptrend end (Ch4 A): 30-min return >= +0.4%, last 3 up spikes strictly shrinking, then z <= -2.5 → short; mirror of T6 with puts / put debit spread | Yes | Same family as T6 | Bars, 0DTE quotes |
| T8 | Instability trigger (Ch4 B/C): prior 20-bar SD in the day's bottom third, then two bars within 3 bars with |z| >= 2.5 and opposite signs → buy 0DTE ATM straddle, exit +30 / +60 min or 15:55. Screen first: realised |move| next 30 min vs same time-of-day baseline | Yes | Unconditional long vol tested (loses); this trigger not tested | Bars, 0DTE quotes |
| T9 | Big-minute bounce (Ch2): 1-min return <= -3 x 20-min SD (or <= -0.3%) → P(next minute up), mean next 1-5 min return | Underlying only (he says options cannot pay) | Matches reversal tests (no edge) | Bars |
| T10 | 20-min breakout: minute close > prior 20-min high by >= 0.1% → next-minute continuation rate (his ~43%) | Underlying only | Matches opening-range break / late momentum (no effect) | Bars |
| T11 | Event fade: FOMC days, from 14:05 to 15:30, first T6/T7 signature in the opposite direction of the first post-release move → debit spread that way; alt: sell ATM iron fly at 14:10, close 15:55 | Yes (debit spread / iron fly; his naked call sale becomes a bear call spread) | No | 0DTE quotes, chain; needs FOMC date list (owner to supply) |
| T12 | Call ratio backspread on 1DTE: 9:35 sell 1 call ~0.40 delta, buy 2 calls ~0.20 delta for near-zero or credit; close 15:55. Put version too | Yes (each short covered by a farther long; max loss = width minus credit, at the long strike) | Related to long vol (loses); credit side not tested | Chain; 0DTE quotes |
| T13 | Adjacent-expiry calendar: when next-day ATM IV is below same-day ATM IV by more than X vol points at 10:00 (X from the sample's top decile), buy next-day / sell same-day ATM, close 15:55 | Yes (debit calendar; long leg outlives short) | No | Chain |
| T14 | Session-vol regime filter: 20-day intraday vol / overnight vol (his factors 30.50 / 18.59) in top quintile → buy 0DTE ATM straddle at 9:35, exit 15:55; compare with bottom quintile | Yes | Unconditional tested (loses); conditional not | Bars (daily O/C), 0DTE quotes |

Suggested order if any are run: T5 and T1 first (measurement only, cheap), then T4 and T2 (the two with a real mechanism on daily expiries), then the spike screens T6-T8 on bars with the AUC 0.60 gate before touching option quotes.
