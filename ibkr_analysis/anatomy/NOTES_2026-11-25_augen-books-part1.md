# Augen books, part 1: study notes (25 Nov 2026)

Book 1: "Trading Options at Expiration" (Augen, 2009), all of it.
Book 2: "Day Trading Options" (Augen, 2010), scan pages p001-p070 only
(preface, Chapter 1, Chapter 2 up to printed page 54). Another agent covers p071 on.

Page numbers are the printed ones. Book 2 printed page = file number minus 16
(page 1 = p017, page 54 = p070). Preface pages are roman (xiii-xviii = p011-p016).

Book 1 text was machine-read. Prose is clean. Most tables are garbled, so a
few table values below are read from the prose or worked out by me (marked).

Everything is paraphrased. My own judgments are marked "My view".

---

## 1. Book 1 in one paragraph

Augen says option prices break down in the last two days of a monthly cycle
(third-Friday expiry, single stocks, 2007-2008). Three forces drive it:
implied volatility (IV) collapsing on the last day, stocks being pulled to
strike prices, and time decay that speeds up overnight. He trades only
Thursday and Friday of expiration week, mostly intraday, with no position
held over the weekend. His tools: long straddles bought when a stock sits on
a strike in the quiet midday window; short straddles sold late once a stock
has settled on a strike; and, his favourite, call "ratios" (1 long, 2 or 3
short at a higher strike) that profit from decay but are hedged against a
drop. He picks stocks with minute-by-minute statistics: how often a stock
crosses a strike and how long it stays far from one. The statistics are
systematic (15 to 392 stocks, 12-14 expirations). The trade results are
single hand-picked days, priced at last-trade prices, with no spreads,
commissions or margin cost counted.

### 1a. IV collapse on the last day, and its intraday shape

- His reasoning (p.15-16): the old monthly contracts expired Saturday 23:59.
  At Friday's close more than a day was "left" on paper, but nobody could
  trade. So the market must drive IV to near zero by 16:00, and it does so
  smoothly through the day.
- Shape, from one Goldman Sachs expiry, 18 Apr 2008 (p.17-21):
  - open to 11:00: flat or slightly rising;
  - around 11:00: quick drop (about 30% to 20% IV);
  - 11:00 to 14:00: flat again (the "midday stability window");
  - 14:00 to close: steep, steady decline.
  He says many heavily traded stocks look like this. Evidence: charts of one
  or two days (GS, GOOG). No count of how many days fit the shape.
- How he measures it (p.19-20): use the out-of-the-money side at each minute
  (in-the-money IV is noisy), then a 5-minute moving average.
- Clock matters (p.23): for a GOOG call at 14:30, IV is about 16% if expiry is
  Saturday 23:59, but about 74% if expiry is Friday 16:00.
  **My view:** much of the "collapse" is an artefact of his Saturday-midnight
  clock. On a clock that ends at 16:00 (the real end for SPX/SPY dailies),
  IV need not fall at all. Do not expect a free IV-collapse edge on 0DTE.
- GOOG, April 2008, earnings the night before (Table 1.1, p.24): ATM IV
  107% Thursday close, 42% Friday open, 16% at 14:30, 0.8% at the close.
- Timing rule he draws (p.21, p.81): long trades that need movement go on
  after IV settles early in the day (midday window). Short trades that need
  decay go on late, after the stock has settled near a strike. Ratios sit
  in between.
- Warning example (p.21): a short GS straddle sold at 11:44 for $2.26 was
  worth $3.43 at 12:41 (a 52% loss) when the stock rallied.

### 1b. Overnight time decay (percent of remaining time lost)

- Options trade 6.5 hours and are closed 17.5 hours a day. With Saturday
  23:59 expiry, the share of remaining life lost between sessions peaks
  twice (p.41):
  - weekend before expiration week: 32.8%;
  - Thursday night before the last day: 31.3%.
- Model straddle ($100 stock, 50% IV, 1.5% rate, Table 1.8, p.44): to keep the
  next morning's price equal to the evening price, IV at each close must be
  marked down. Close IV and overnight value change:
  - Friday before expiry week: 41.0%, 19.3% drop;
  - Monday: 46.5%, 9.3%; Tuesday: 45.6%, 11.6%; Wednesday: 44.2%, 14.9%;
  - Thursday: 41.5%, about 22% (cell unreadable; 3.37 to 2.64 is my arithmetic).
- At constant 50% IV the straddle would still be worth $2.41 at Friday's
  close (p.43): impossible, hence the last-day collapse.
- Market behaviour (p.43, p.105): each afternoon IV slips and bid-ask spreads
  widen before the overnight decay. After the open, spreads narrow and IV
  rises. Near the close, bids and IV fall while asks hold.
- Real example (Table 1.9, p.45): GS $175 call, 8 Aug 2008: IV 39.2% at the
  open, 34.4% at the close, then 42.4% at Monday's open.
- His trade idea (p.44): sell in the morning, buy back at the close, and
  capture the market's markdown with no overnight risk. Best on the Friday
  before expiration week. He adds that the market is "not 100% efficient":
  often the full markdown only shows up at the next open.
- ATM options lose "nearly one-third" of value at Friday's open (p.43).
  No sample size given.

### 1c. Pinning and strike crosses

- Theory (p.26-28): academic work credits delta hedging of large long
  positions. Pinning is absent in stocks without listed options. High
  turnover matters: an option with 10,000 open interest can trade 40,000
  contracts on expiry day (p.28). Traders also sell just above and buy just
  below a strike (p.55).
- Closing within $0.20 of a strike (15 heavily traded stocks, 14 expiries,
  Jul 2007-Aug 2008, 210 events; p.28-29, Table 2.1 p.57):
  - mid-month day: about 7.6%; expiration Friday: 13.8%;
  - 5 most active stocks (AAPL, GOOG, GS, MA, RIMM): 7.1% vs 18.6%;
  - all optionable stocks over $50 (392 stocks, 5,488 events): 7.7% vs 9.2%.
  - Random baseline with $5 strikes: 8% ($0.40 window / $5 spacing; p.34-35).
- Optionable stocks as a group close near strikes no more often than
  non-optionable ones (100 stocks, 1,400 events; p.30, p.35). The effect is
  confined to heavily traded, high open-interest names. Non-optionable stocks
  close within $0.10 of a $5 level over 6% of the time vs 4% random: round
  number buying and selling (p.35).
- Strike crosses per day (p.36, Table 2.1 p.57): chance of crossing at least
  one strike, expiry day vs random day:
  - all optionable >$50: 49.0% / 48.3%;
  - 15 select: 82.4% / 88.6%;
  - 5 select: 108.6% / 111.4% (more than one cross a day on average).
  - Non-optionable: about 52%.
  So expiry day does not raise crossings. Pinning is about where it closes.
- Per minute (p.38-39): AAPL crossed a strike in more than 5% of minutes,
  about 20 crosses a day. RIMM: 40 crossing minutes on a pinned expiry
  (Mar 2008, closed $0.06 from strike) vs 9 on a non-pinned one (Jul 2008).
- Path before the pin (p.32-34): AAPL, MA and GS each crossed 4-6 strikes in
  expiration week and still closed within cents of a strike. Picked "from a
  long list". Lesson: positions opened early in the week rarely survive.
- "False pin" (p.64-65): GS hugged $170 for 30 minutes on 20 Mar 2008, then
  ran to $179.63. A short straddle on that "pin" would have been badly hurt.
- Monday after a pinned Friday (p.41): pinned stocks tend to move a lot the
  next Monday. He suggests buying straddles minutes before Friday's close.
  No numbers given at all.

### 1d. Bid-ask near the close

- Afternoons: bids drop, spreads widen, asks stay put (p.105). Thursday close
  prices often already include the overnight decay (p.126).
- Large holders exiting in-the-money options late on expiry day often sell
  below intrinsic value (p.18-19). Shows as downward IV spikes.
- First trade of the morning can mislead: market orders before the bell,
  overnight panic (p.92).
- All his P&L uses trade prints, not bid and ask. He never charges a spread.

---

## 2. Every strategy in Book 1

### S1. Overnight call ratio, Thursday close to Friday morning
- What: long 10 calls, short 30 calls one strike higher (1:3). Also 1:2.
- Entry: Thursday close of expiration week. Strikes: best when **both strikes
  are out of the money** and the short side pays for nearly all the long side
  (p.93-96). Example net cost $0.08.
- Exit: Friday open or by 10:00. He advises closing overnight winners at the
  open and starting new trades for the last day (p.95).
- Profit driver: the Thursday-night time loss (31.3%) hits the far short strike
  hardest; deltas favour the long side on a small rise.
- Evidence: one model example, stock at $123, long $120 / short 3x $125,
  17-18 Apr 2008 (stock not readable in our copy): +95% by 10:00, +52% if the
  stock gapped up $2, +400% if held to a pin at $125 (p.46-48). AAPL, 4 expiries
  Sep-Dec 2007, 1:2 and 1:3 (Tables 2.10-2.11, p.91-96). The both-OTM
  November trade did best; trades with the long strike already in the money
  did poorly; at 1:3 the December trade lost almost all its profit.
  Anecdotal: 4 dates, 1 stock, prints not quotes.
- Risks he names: big rally through the short strike (the main risk); gap down
  loses the debit ($980 on his example; about $400 on a 10% gap, p.48);
  earnings nights (gaps of $15-$85 in GOOG, Table 2.9, p.89).
- Book 1 numbers (Table 2.8, p.89): without earnings, average absolute
  close-to-open move on that night was about 0.7%-1.2% for his five stocks.
- **Not allowed as written** (naked short calls).

### S2. Intraday short straddle or strangle on Thursday
- What: sell ATM straddle or OTM strangle at Thursday's open, buy back at close.
- Evidence: AAPL, 4 Thursdays (Sep, Oct, Nov 2007; Aug 2008; Table 3.2,
  p.107-111). IV fell on both sides in every case (ATM 31% to 17-18% in
  Sep 2007). The two featured trades made 46% and 33%. He states results
  hold "across large datasets" but shows none (p.111).
- Path risk: the Nov 2007 strangle was up $1.40 at 14:45, went through
  break-even at 14:58, worst at 15:08, and only recovered by the close
  (p.112-113).
- Rules: stop out quickly when a winning short starts losing (p.113). Watch
  ATM option volume: it jumped 500% about 10 minutes before the AAPL drop
  (Table 3.3, p.113-115). One example.
- **Not allowed as written** (naked). Defined-risk twin: iron butterfly or
  iron condor.

### S3. Thursday call ratio "profit from move and decay"
- What: 1:3 call ratio, long strike just above the stock, short strike one
  step higher, both OTM (p.120-121).
- Entry: Thursday 09:30. Exit: Thursday close (or carry, see S4).
- Evidence: GOOG 14 Aug 2008, stock $497.70, long $500 / short 3x $510:
  $1.20 to $3.91, +226% (p.121). At constant IV the same price path would
  have lost 25% (p.122). Profit curve flat 10:30-13:00, rising after 13:00
  (p.125). AAPL 15 Nov 2007, long $160 / short 3x $170 (long in the money):
  $2.77 to $3.93, +42% (p.116). Variant long $165 / short 3x $170: +192% but
  wild early swings; he calls it badly built (p.118-120). One-day examples.
- Driver: the far short strike loses IV faster; 1:3 near delta-neutral at entry
  (net delta -0.14 and +0.03 in his two cases).
- Risk: a rally past the short strike; net delta drifting; a too-bearish
  ratio is just a disguised short.
- **Not allowed as written.**

### S4. Carrying the Thursday ratio overnight
- GOOG ratio held to Friday open made more because IV stayed low (p.126).
  If IV had reset to Thursday-morning levels, almost all of Thursday's profit
  was gone (Table 3.7, p.128).
- Thursday-night naked short strangle $510C/$500P: +25% overnight; break-evens
  only about $3.3-$3.6 away; if IV returned to the morning level it loses 71%
  with the stock unchanged (p.129-131).
- Same day: intraday short straddle +17%, ratio +209% intraday, ratio +16%
  overnight (Table 3.8, p.129).
- His verdict: naked overnight shorts on expiry eve are risky; buying straddles
  overnight hoping IV rebounds is "unproven" (p.128).

### S5. Expiration Friday long straddle at a strike, midday window
- What: buy ATM straddle when the stock crosses a strike and call and put are
  priced about equal ("point of symmetry"; p.50, p.135).
- Entry: after IV has settled, inside roughly 10:30-14:00. Avoid the open and
  the last part of the day (IV still falling fast; p.132).
- Exit: profit target, often more than 50% (p.73); for stocks that calm down
  late (AAPL type) close before 14:00 (p.72-73); else ride to the next strike.
- Stock choice: high ratio of "minutes more than $1 from a strike" to
  "minutes containing a strike cross" (see section 1c and S9).
- Evidence (all single days, chosen after the fact):
  - OIH Apr 2008: $2.50 to over $8 by noon, +220% (p.14);
  - GS / MA Mar 2008: near-open longs about 10x; GS $170 calls $0.30 to $10
    (p.50); GS $170 straddle at 10:50, +300% in an hour (p.51);
  - MA 16 Nov 2007, $180 straddle at 14:57 for $1.15, call worth $4.60 at
    close, +300% (p.75-76);
  - MA 15 Feb 2008, $200 straddle at 13:00 for $1.93, call $6.20 at close,
    +221% (p.82-83);
  - MA 20 Mar 2008, $210 straddle at 10:21 for $4.45, sold 13:54 for $11.65,
    +162% (p.136); $200P/$210C strangle at 09:41 for $1.80, worth $10.40,
    +478% (p.77);
  - RIMM 20 Mar 2008, about $3.00 to $5.00, +67% (p.132-133);
  - RIMM 18 Jul 2008, late jump $110 to $115, +230% (p.134).
- Failures he shows: MA 18 Jan 2008, straddle at first cross went nowhere
  (p.79-80); RIMM Oct 2007, only 1 of several crosses paid (p.86).
- Risk: steady decay and IV loss; a stock that pins kills it.
- **Already tested by us:** buying same-day straddles / flies loses at every
  hour. Augen's evidence is a set of winners chosen afterwards.

### S6. Late-day resting bid for a cheap straddle
- What: a limit order to buy the straddle at the strike the stock is sitting
  on, at an "aggressively low" price (p.135).
- If filled and the stock just sits there a couple of minutes, close for a
  small loss. If it breaks away, hold.
- Evidence: RIMM 18 Jul 2008, $115 straddle bought for $0.50 at 15:45,
  +400% minutes later. One trade.

### S7. Late short straddle after a stock settles on a new strike
- What: sell the ATM straddle after the stock has climbed to a new strike,
  crossed it, fallen back and steadied (p.137).
- Entry: after 14:00, ideally once pinning is plain. Exit: close.
- Evidence: MA 20 Mar 2008, $220 straddle sold 14:16 at $2.70, $0.45 at close,
  +83% (p.137); same day at 13:33, $3.10 to $0.45, +85% (p.77). MA 18 Jan 2008:
  selling at 12:28 worked ($2.80 to $0.50) but he says waiting to 14:00
  ($1.75 to $0.50) was the sound choice (p.80-81).
- Risks: in the last minutes a $0.50 move can double the cost to buy back the
  losing side; tighten stops as the close nears (p.78). False pins (p.64-65).
- **Not allowed as written.** Defined-risk twin: iron butterfly.
  **Already tested:** short iron fly held to close is about break-even after
  the spread; the late version failed on SPX quotes. The new part here would
  only be the "settled on a new strike" filter.

### S8. Expiration Friday call ratio
- What: same 1:3 as S3 on the last day; also entered once a pin is clear.
- Evidence: GOOG 15 Aug 2008 continuation: entered 13:33 at $6.15, out 15:59
  at $10.05, +63% (p.139-140). MA 20 Mar 2008, long $210 / short 3x $220 at
  13:33: +53% (p.77). MA 18 Jan 2008, long $170 / short 3x $175 at 12:02 for
  a $0.20 debit, worth $4.30 at close (p.80). RIMM Oct 2007 $110/$115 at
  10:55: +$2.55 on $2.35 (p.86). RIMM Dec 2007 $115/$120 at 09:39: $0.25 to
  $3.40 (p.87). Google Apr 2008 earnings day $530/$540 at 14:30: +117% in
  90 minutes (p.22-23).
- Note: tiny debits produce huge percentages. He measures return on the net
  debit and ignores margin on the naked calls (p.11-12).
- Friday profile: fast early decay, flat 11:00-13:00, steep gain after 13:30
  (p.139-140).
- Legging: close the short calls on a down-tick and the long calls on an
  up-tick when the stock oscillates around a strike (p.81).
- **Not allowed as written.**

### S9. Stock selection by strike behaviour (a filter, not a trade)
- Metric (Table 2.2, p.61-63; 5 stocks, 12 expiries Sep 2007-Aug 2008):
  minutes with high and low both more than $1 from a strike, divided by minutes
  containing a strike cross.
  - AAPL 19.4 (few crosses, 3.1% of minutes; long-straddle type);
  - GOOG 5.5 (true pinner; short type; close-to-strike average $1.80, 0.3%);
  - GS 10.0, MA 10.1 (MA 6.6% crossing minutes, 66% of minutes >$1 away; best
    long-straddle type), RIMM 8.75.
- Also use the high-low range as % of close: about 4% typical, 8% on the GS
  Mar 2008 earnings expiry (p.65). AAPL: 2.9% average range; only 16 of 147
  crosses (10.9%) in the last hour; 38% of crosses before 12:00, 76% before
  14:00 (p.72-73).
- Reverse trades on the same day: long straddle midday, then short once it
  settles (p.58, p.137).

### S10. Earnings right before expiry (long straddle or wide strangle)
- His finding (p.96-101): usually a loser. GOOG, 3 earnings expiries: 2 of 3
  ATM straddles lost; Oct 2007 lost heavily despite a $15 move. Apr 2008 won
  only because of a 19% ($85) jump, about 8 standard deviations. Wide strangle
  that day: +1,183% vs +180% for ATM (p.98). RIMM Dec 2007 strangles +61% and
  +90% (p.100). 2 of 5 earnings expiries had moves the options did not price.
- Selling far strikes on earnings "self-destructs" on the rare 8-sigma move
  (p.101). No consistent strategy.

### S11. Selling ATM each expiry against long-dated longs (mentioned only)
- Buy far-dated options and sell at-the-money options on expiry days to pay
  for their decay (p.141). Also calendar ratios (p.26). No evidence given.

### Book 1 rules of thumb collected
- Avoid opening long premium at the open or in the last hour (p.132).
- Hedged structures beat pure shorts; pure options beat stock plus options (p.140-141).
- Close winners early; reopen as the stock returns to a strike (p.58, p.73).
- PDT rule: four or more round-trip day trades in five business days needs
  $25,000 (p.12; rule as of 2009, check today's version).

---

## 3. Book 2, pages p001-p070 (preface, Ch.1, Ch.2 to p.54)

### Preface (p.xiii-xviii)
- Private traders face better-informed insiders and much faster machines.
  IBM insiders sold at an average $122.65 vs $103.21 for the public market,
  Jan 2008-May 2009, a 19% edge (p.xiv; volume-weighted, his own calculation).
- Algorithms remove simple chart patterns (p.xvi-xvii).
- His opening for small traders (p.xvii-xviii): pricing models assume
  continuous trading, but markets close nights and weekends. The market fixes
  this by moving IV. Those IV moves, and the minutes after news, are where he
  looks. He promises separate overnight, intraday and normal volatility
  measures, and a new volatility-spike chart (later chapters).

### Ch.1 "Basic Concepts" (p.1-34)
- Case for short holding periods (p.1-5): 2008-09 crash, 11% one-day bear
  rallies; S&P 500 back to its 1997 level on 22 Jan 2009; do not stay exposed.
- News straddle (p.5-7): a speech was scheduled before the weekend of
  27-30 Mar 2009. DIA $78 straddle bought at Friday close for $5.12
  ($2.49C/$2.63P). Monday low: $5.77 (+12.7%); close $5.55. One trade.
  He notes Friday-afternoon IV already prices most of the weekend decay, so
  buying at Friday's close costs little decay (p.7).
- Long-weekend IV markdown (p.7-8): April 2009, Good Friday holiday, then
  expiration week. On Thursday 9 Apr, RIMM ATM IV fell steadily from 65% at
  the open to 50% at the close, which exactly offset three days of decay.
  A 1:2 call ratio (long 10 $60 / short 20 $65) bought at the open for $0.89
  sold at the close for $1.61, over +80%, with the stock up only $0.19. IV
  fell in a straight line of about 2.3 points per hour. One stock, one day.
  (Ch.5, beyond my pages, returns to this.)
- Market changes (p.8-10): penny pricing narrowed spreads; level II quotes.
  Claim: near the end of a rally, buyers lower bids and the option spread
  widens; he calls this a better sign of a top than any chart pattern (p.9).
  No data. Small orders fill at the best bid/ask (p.9-10).
- Strike spacing (p.10): $2.50 under $25, $5 to $200, $10 above; trials of
  $1 and $2.50. Long straddles should start only with the stock at a strike
  where call and put deltas match; closer spacing makes that easier.
- Crisis option pricing (p.10-21): higher IV, steeper skew, bigger IV swings.
  VIX from about 20 to as high as 80 (Fig. 1.2). GS IV 19 days before expiry
  (Tables 1.1-1.2, p.12-13): Jul 2008 ATM about 45%, puts up to 63%;
  Mar 2009 ATM about 95%, $50 put 145%.
  - Trade (p.15-19): sell 30 GS $50 puts, buy 10 $60 puts (3:1), credit $1,440.
    He computes 7.2% a month on margin, "144% a year" compounded, 87% chance
    the stock stays above $60 and 4.2% chance of a loss (normal distribution,
    Table 1.4, p.19; 94% chance of more than 7.2%, p.21).
  - Then he knocks it down himself (Table 1.5, p.22-23): over 15 GS expiries
    (Jan 2008-Mar 2009) three spanned 14-17 strikes. To price the Sep 2008 fall
    the $50 put would have needed about 589% IV. The skew was not enough.
  - **Not allowed** (naked puts; monthly, not a day trade).
- News days and gaps (p.23-25): GS 16-17 Sep 2008 closed $133.01, opened
  $120.94, low $97.78. A put backspread (long 20 $120 puts / short 10 $130,
  about zero cost) at the 16 Sep close would have made about $12.22 per unit
  (ignoring time value). Hindsight example. Also buying far puts paid for with
  far calls (risk reversal).
- Technical analysis and efficiency (p.26-33). **Table 1.6, SPY, 102,272
  minutes, 9 Apr 2008-9 Apr 2009 (p.28-29):** after a 1-minute move of at least
  0.1% to 0.7%, the next minute went the same way 44%-50% of the time (up and
  down alike; e.g. 0.454 after 0.1% up, 0.462 after 0.1% down; 56 up and 53
  down minutes at the 0.7% level). He says direction 10 minutes later is also
  random. Conclusion: news is absorbed within about a minute.
  Note: those rates include "unchanged" next minutes, which push the figure
  under 50%.
- Better targets for a private trader (p.32): option-price distortions around
  earnings, expiration week, weekend decay, intraday IV swings, overnight vs
  intraday volatility gaps, and news.

### Ch.2 "New Directions in Automated Trading" (p.35-54, to my page limit)
- Key ideas (p.35-36): machines remove inefficiencies at tick level; big
  moves do not lead to trends even at one minute; over-fitted rules on random
  charts look great; insider activity shows in options; option traders can
  use distortions that markets cannot remove.
- Speed race example (p.38-41): two institutions trading the same signal;
  AAPL 24 Apr 2009 14:03-14:05: 995 ticks, $0.43 range, net -$0.09.
  Bar boundaries can make false trends (p.42).
- Parable (p.42-45): informed short-term players win; longer horizons lose
  precision; the winning style is many small, precise trades.
- **AAPL minute tests, 98,085 minutes, 14 May 2008-14 May 2009 (252 days):**
  - Table 2.1 (p.46): after an up minute, the next minute up about 44%-47%
    and down 50%-57% for thresholds 0%-0.9%. A small, steady reversal.
    Above 1.1% the "continue" share rises to 55%-65% but on 47 events or fewer.
    At 2%: 6 events, 3 continued. At 1.5%: 15 events, 9 continued (p.47).
  - Spike minutes carried 6.4x normal volume (517,445 vs 80,965) (p.47).
    15 of 23 spikes over 1.3% (65%) ran on into the next minute (p.49).
  - Table 2.3 (p.50): after a >1.5% minute and a second up minute, the third
    minute rose in only 5 of 9 cases.
  - Tables 2.4-2.5 (p.51-53): after two minutes in the same direction, the
    third reversed 51%-53% of the time (n = 21,000+ at the 0% level). He calls
    it small but statistically significant.
  - Table 2.6 (p.54): 10-minute test. After an up minute, minute 11 above
    minute 1: 48.7% at 0%, rising to 57.1% at a 1.0% threshold (77 events),
    average change -$0.01 to +$0.16. Small and on few events.
  - **My view:** a 51%-53% one-minute reversal on last-trade prices is the size
    of bid-ask bounce, not a tradable signal. **Already tested by us:**
    intraday reversal signals on same-day options show no edge even before
    costs.

---

## 4. Hard numbers worth keeping

| Claim | Value | Page | Sample |
|---|---|---|---|
| Remaining time lost, weekend before expiry week | 32.8% | B1 p.41 | Arithmetic, Saturday-midnight clock |
| Remaining time lost, Thursday night before last day | 31.3% | B1 p.41, 105 | Same |
| Close-IV markdown that offsets overnight decay ($100, 50% IV straddle) | Fri 41.0%; Mon 46.5%; Tue 45.6%; Wed 44.2%; Thu 41.5% | B1 p.44 | Model |
| Value lost overnight at constant IV | Fri 19.3%; Mon 9.3%; Tue 11.6%; Wed 14.9%; Thu about 22% (my arithmetic) | B1 p.44 | Model |
| ATM options lose at Friday open | "nearly one-third" | B1 p.43 | Not stated |
| GS IV, Friday 8 Aug 2008 to Monday open | 39.2% to 34.4% to 42.4% | B1 p.45 | 1 option |
| IV shape on expiry Friday | flat to 11:00, drop, flat 11-14, steep fall to close | B1 p.20-21 | 1-2 days (GS, GOOG Apr 2008) |
| GOOG ATM IV, earnings expiry | 107% Thu close; 42% open; 16% 14:30; 0.8% close | B1 p.24 | 1 day |
| Same IV on a 16:00 clock vs Saturday clock (GOOG 14:30) | 74% vs 16% | B1 p.23 | 1 option |
| Close within $0.20 of strike: expiry vs mid-month | 13.8% vs 7.6% (15 stocks); 18.6% vs 7.1% (5 stocks); 9.2% vs 7.7% (all >$50) | B1 p.57 | 14 expiries 2007-08; 210 / 70 / 5,488 events |
| Random chance within $0.20, $5 strikes | 8% (7.6% after $10-strike names) | B1 p.34-35 | Arithmetic |
| Daily chance of crossing a strike | 52% non-optionable; 49% all optionable; 82-89% (15); about 110% (5) | B1 p.36, 57 | Same 14 expiries |
| Minute share with a strike cross | AAPL >5% (about 20/day); MA 6.6%, AAPL 3.1% on expiry days | B1 p.38-39, 62-63 | 1 year; 12 expiries |
| AAPL crosses by time (expiry days) | 38% before 12:00; 76% before 14:00; 10.9% in last hour | B1 p.72-73 | 147 crosses, 12 expiries |
| Ratio "minutes >$1 away / crossing minutes" | AAPL 19.4, MA 10.1, GS 10.0, RIMM 8.75, GOOG 5.5 | B1 p.61-62 | 12 expiries |
| Avg close-to-open move, expiry eve, no earnings | about 0.7%-1.2% | B1 p.89 | 5 stocks, 12 expiries |
| OI vs expiry-day volume | 10,000 OI, 40,000+ traded | B1 p.28 | Anecdote |
| ATM option volume before a drop | +500% about 10 min ahead | B1 p.113-115 | 1 event |
| Typical returns claimed | 40% to 300% per trade | B1 p.14 | Hand-picked |
| RIMM ATM IV on Thursday before 3-day weekend | 65% to 50%, about 2.3 pts/hour | B2 p.7-8 | 1 day |
| SPY 1-min direction repeat | 44%-50% for 0.1%-0.7% moves | B2 p.28-29 | 102,272 min, 2008-09 |
| AAPL 3rd-minute reversal after 2 same-way minutes | 51%-53% | B2 p.51-53 | 98,085 min, 2008-09 |
| AAPL 10-minute continuation after a 1% minute | 57% (44 of 77) | B2 p.54 | 77 events |
| GS IV skew, 19 days out | 45% ATM / 63% far put (Jul 08); 95% / 145% (Mar 09) | B2 p.12-13 | 2 dates |
| IV needed to price GS Sep 2008 fall | about 589% | B2 p.22-23 | 1 expiry |

---

## 5. What carries over to SPY / SPX dailies today (my view)

**Monthly vs daily expiry.**
- Every trading day is now an "expiration Friday" for 0DTE, and every evening
  is an "expiration Thursday night" for 1DTE. Augen's single monthly event
  becomes a daily one. If an edge existed it would be far more crowded now.
- His "IV collapse" depends on the Saturday 23:59 expiry of old monthly
  contracts. SPXW and SPY dailies end the same day at the close. On a clock
  that ends at 16:00 there is no built-in reason for IV to fall to zero, and
  his own GOOG case shows 74% on that clock vs 16% on his. Our results agree:
  short iron flies held to the close are about break-even after the spread.
- The overnight-decay idea (Table 1.8) does carry over, but only to options
  with at least one night left: 1DTE, and Friday-to-Monday (or pre-holiday)
  options. The 0DTE quotes cannot test it; the whole chain Nov 2025-Oct 2026
  can.
- Weekend effect: Friday's 1DTE options (Monday expiry) carry a 3-day gap,
  his strongest case (19.3% at constant IV). Testable directly.

**Single stocks vs the index.**
- His pinning evidence is about a few heavily traded single stocks with $5-$10
  strikes and big range per day. SPY has $1 strikes (SPX $5): SPY crosses
  several strikes every day, so "strike cross" counts mean little unless we
  use round levels with heavy open interest (SPY $5 levels, SPX 25 / 50 / 100).
- Index has no earnings, but scheduled macro releases (CPI, jobs, FOMC) play
  the same role. His earnings finding (long straddles usually lose; rare huge
  moves wreck short far strikes) is a fair prior for event days.
- Our dealer-gamma test found no effect on intraday follow-through in 2022-25.
  That weakens the delta-hedging pinning story for SPX.
- SPY options are American and settle into shares. A short leg near the money
  at the close can be assigned while the long wing expires. That can leave a
  share position overnight, which a no-margin account may not carry. Close SPY
  spreads before the close, or test on SPX (cash, European).

**2008 spreads vs today.**
- All his P&L uses last-trade prints. He never pays the spread or commission,
  and he measures return on tiny net debits while ignoring margin. A 1:3 ratio
  at $0.20 net debit shows thousands of percent on paper.
- Penny-wide SPY quotes are narrow in cents but wide in percent of a late-day
  0DTE premium (often 5%-20% of a cheap option). That alone can erase the
  sizes of edge he describes.
- His period (VIX 20 to 80, IV over 100% on many stocks) is the friendliest
  possible for selling premium. He says so (p.52, p.59).

**Evidence quality overall.** The stock-behaviour statistics are systematic
and modest. None of the trade rules are back-tested. Every trade example is a
chosen day, several are named as picked to illustrate. Treat all of them as
ideas, not results.

---

## 6. Testable rules

Data key: **Q0** = SPY same-day 1-minute bid/ask 2016-2023. **QC** = whole SPY
chain Nov 2025-Oct 2026 (needed for anything held overnight or using 1DTE).
Fill at the ask to buy and the bid to sell throughout.

| # | Rule (codeable) | Fits no-margin? | Already tested? | Data |
|---|---|---|---|---|
| T1 | 1DTE daytime markdown (B1 p.44; B2 p.7-8). At 09:45 sell an iron butterfly in options expiring the next trading day: short ATM call and put, long wings ±$3. Buy back at 15:50 same day. Report all days and slices: Fridays (Monday expiry), day before a holiday, Mon-Thu. | Yes (defined risk) | No. Our fly test used 0DTE | QC |
| T2 | Overnight OTM call fly (Augen S1, made defined-risk). At 15:50 buy 1DTE: long 1 call at first strike above spot, short 2 calls $2 higher, long 1 call $4 higher (1:2:1; also test 1:3:2 broken wing). Sell at 10:00 next day. Skip nights before CPI / jobs / FOMC. Mirror test with puts. | Yes | Partly: same-day long flies lose; overnight version not tested | QC |
| T3 | Midday strike-cross straddle (S5). Between 10:30 and 13:30, when SPY trades through a $5 round strike and the ATM call and put mids differ by under 10%, buy the 0DTE straddle at that strike. Exit at +50%, or 14:00, whichever first. | Yes | Yes, in effect: long straddles lose at every hour. Only the cross trigger and 14:00 exit are new | Q0, QC |
| T4 | Same as T3 but only on "crosser" days: the 09:30-10:30 ratio of minutes more than $1 from the nearest $5 strike to minutes crossing one is above its prior 60-day median (S9 metric). | Yes | No (conditioning is new) | Q0, QC |
| T5 | Late pin fly (S7). After 14:00, if SPY has crossed a $5 strike, come back to it and stayed within $0.50 of it for 15 minutes, sell a 0DTE iron fly centred there, wings ±$3. Stop if SPY gets $1.25 from the strike; else close 15:50. | Yes | Partly: late short iron fly failed on SPX quotes; the "settled on a strike" filter is new | Q0, QC |
| T6 | Same-day call fly with drift (S3 / S8). At 13:30 on 0DTE, buy long 1 call at the first strike above spot, short 2 calls $2 higher, long 1 call $4 higher. Close 15:50. Put version mirrored. | Yes | Partly (long flies lose same-day; this OTM, late variant not run as such) | Q0, QC |
| T7 | Late resting straddle bid (S6). From 15:00, if SPY is within $0.20 of a strike, rest a buy order for that 0DTE straddle at 50% of its 15:00 mid. Count as filled only if the ask total touches the limit. Exit at the bid if SPY is still within $0.20 two minutes later; else hold to 15:55 or +100%. | Yes | Long-vol family tested negative; the limit-fill rule is new. Quote-based fills are optimistic | Q0, QC |
| T8 | Next-day straddle after a pin close (B1 p.41). If SPY's last 30 minutes stay within $0.40 and it closes within $0.15 of a whole-dollar strike, buy the 1DTE ATM straddle at 15:55, sell at 10:30 next day. Friday version: Monday expiry. | Yes | No (overnight long vol untested) | QC |
| T9 | Thursday-style short strangle carried overnight (S4), made defined-risk: at 15:50 sell 1DTE iron condor, short strikes about 1 standard deviation of the overnight move out (from the last 60 days), wings $2 further. Buy back at 09:45. | Yes | No | QC |
| T10 | ATM option-volume spike as warning (B1 p.113-115). When 1-minute ATM 0DTE volume exceeds 5x its 30-minute average while SPY sits within $0.30 of a strike, measure the next 10-minute SPY move vs normal minutes. Use to exit shorts, not to enter. | n/a (a filter) | No | Needs trade volume; check if our quote files carry it |
| T11 | Option spread widening at the end of a rally (B2 p.9). After a 15-minute SPY rise above 0.3%, flag minutes where the ATM call spread widens by over 50% vs its 15-minute median; test SPY's next 15-minute return. | n/a | Yes in spirit: intraday reversal signals had no edge | Q0, QC |
| T12 | Minute-3 reversal (B2 p.51-53). After two SPY minutes moving the same way, bet on reversal in minute 3. | n/a | Yes: intraday reversal on options has no edge; likely bid-ask bounce | Q0 |

Not worth coding: Book 2's 3:1 naked GS put ratio (monthly, naked, and Augen
himself shows it fails in crash months) and the earnings straddles (no
single-stock earnings in SPY; macro days could be a separate study).

Suggested order if any are run: T1 and T9 first (the only ideas that point at
a real mechanism our earlier tests did not cover: decay priced into the close
of options with a night left), then T2 and T8. T3-T7 are close variants of
tests that already failed and should only run if cheap.
