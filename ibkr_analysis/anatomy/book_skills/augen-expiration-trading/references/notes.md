# Augen, "Trading Options at Expiration" (2009): reference notes

Built 25 Nov 2026 from `NOTES_2026-11-25_augen-books-part1.md` (sections 1, 2, 4, 5, 6). The book was not re-read for this file.

- Page numbers are the printed ones.
- The book text was machine-read. Prose is clean. Most tables are garbled, so a few table values were read from the prose or
  worked out by the note-taker (marked).
- Everything is paraphrased. Judgments are marked "My view" (the note-taker's) or "Check" (arithmetic done when this file was built).
- The source notes are organised by topic, not by chapter. Table numbers suggest Chapter 1 runs to about p.52 (Tables 1.1-1.9),
  Chapter 2 about p.53-101 (Tables 2.1-2.11) and Chapter 3 about p.103-141 (Tables 3.2-3.8). These boundaries are inferred, not
  read from a contents page. Every item carries its page. Checked against the scan's chapter openings (25 Nov 2026): Chapter 1
  is p.13-53 (Tables 1.1-1.12), Chapter 2 p.55-103 (Tables 2.1-2.12), Chapter 3 p.105-141 (Tables 3.1-3.9).
- Test rule numbers: the source file's T1-T10 are E-T1 to E-T10 here. Its T11 and T12 come from the other Augen book and live in
  the skill `augen-day-trading-options` (as D-T15 and D-T16).

---

## Key rules and facts

1. Scope: the last two days of a monthly cycle (third-Friday expiry), single stocks, 2007-2008. Augen says option prices break
   down there because of three forces: implied volatility (IV) collapsing on the last day, stocks being pulled to strikes, and
   time decay that speeds up overnight (p.15-16, 26-28, 41).
2. He trades mainly Thursday and Friday of expiration week, mostly intraday (p.14, 103, 105-106). Exceptions he names: a
   morning sale on the Friday before expiration week (p.44) and a straddle bought at Friday's close for Monday (p.41).
3. Why IV collapses (p.15-16): the old monthly contracts expired Saturday 23:59. At Friday's close more than a day was left on
   paper but nobody could trade, so the market drives IV to near zero by 16:00.
4. Shape on expiry Friday (p.17-21, one GS day): flat or slightly up to 11:00, quick drop near 11:00, flat 11:00-14:00
   (the "midday stability window"), then a steep steady fall to the close.
5. The clock matters (p.23): a GOOG call at 14:30 shows IV of about 16% on a Saturday-23:59 clock but about 74% on a Friday-16:00
   clock. My view: much of the "collapse" is an artefact of the Saturday clock; do not expect it on same-day SPX / SPY options.
6. Timing rule (p.21, 81): long trades that need movement go on in the midday window, after IV settles. Short trades that need
   decay go on late, after the stock has settled near a strike. Ratios sit in between.
7. Do not open long premium at the open or in the last hour (p.132).
8. Share of remaining time lost between sessions peaks twice (p.41): 32.8% over the weekend before expiration week and 31.3% on
   the Thursday night before the last day (Saturday-midnight clock).
9. Model straddle, Table 1.8 (p.44): to keep the next morning's price equal to the evening price, close IV must be marked down
   from 50% to 41.0% (Friday before expiry week), 46.5% (Mon), 45.6% (Tue), 44.2% (Wed), 41.5% (Thu).
10. He says at-the-money options lose "nearly one-third" of their value at Friday's open (p.43). No sample size. Our test on SPY
    next-day options: median 10% (see Cautions).
11. Each afternoon IV slips, bids drop and spreads widen while asks hold; after the open spreads narrow and IV rises
    (p.43, 105). Thursday close prices sometimes already include the whole overnight decay; in many cases IV falls on
    Thursday and does not rebound on Friday (p.126).
12. His decay trade idea (p.44): sell in the morning, buy back at the close, and capture the markdown with no overnight risk.
    Best on the Friday before expiration week. He adds the market is "not 100% efficient": often the full markdown shows only at
    the next open.
13. Pinning, measured (p.28-29, Table 2.1 p.57): closes within $0.20 of a strike on 13.8% of expiry Fridays against 7.6% of
    mid-month days (15 heavily traded stocks, 14 expiries, 210 events); 18.6% against 7.1% for the 5 most active; 9.2% against
    7.7% for all 392 optionable stocks over $50. Random baseline with $5 strikes: 8% (p.34-35).
14. Pinning is confined to heavily traded, high open-interest names. Optionable stocks as a group close near strikes no more
    often than non-optionable ones (p.30, 35).
15. Expiry day does not raise the number of strike crossings (p.36, Table 2.1 p.57). Pinning is about where the stock closes.
16. Positions opened early in expiration week rarely survive: AAPL, MA and GS each crossed 4-6 strikes in the week and still
    closed within cents of a strike (p.32-34). A "false pin" can break: GS hugged $170 for 30 minutes, then ran to $179.63
    (p.64-65).
17. Stock filter (Table 2.2, p.61-63): minutes with high and low both more than $1 from a strike, divided by minutes containing
    a strike cross. High ratio (AAPL 19.4, MA 10.1) suits long straddles; low ratio (GOOG 5.5) is a true pinner and suits shorts.
18. AAPL crosses by time on expiry days (p.72-73): 38% before 12:00, 76% before 14:00, 10.9% in the last hour (147 crosses).
19. Long straddle rule (p.50, 132, 135): buy the at-the-money straddle when the stock crosses a strike and call and put are
    priced about equal ("point of symmetry"), inside the midday stable-IV window (about 11:00-14:00 on his GS chart, p.21; his
    MA entry was 10:21, p.136; the book states no fixed start time). Target often more than 50% (p.73). For stocks that calm
    down late, close before 14:00 (p.72-73).
20. Late short straddle rule (p.137, 80-81): sell after 14:00 once the stock has climbed to a new strike, crossed it, fallen back
    and steadied. In the last minutes a $0.50 move can more than double the cost of buying back the losing side; tighten stops
    (p.78).
21. The structure he shows most (he does not call it his favourite; for his own trading he names the Friday long straddle,
    p.50): the 1:3 (or 1:2) call ratio, long one strike, short three one strike higher, best when both strikes are out
    of the money and the short side pays for nearly all of the long side (p.93-96, 120-121). Naked short calls: not allowed here.
22. Overnight ratio (Thursday close to Friday morning): close winners at the open and start new trades for the last day (p.95).
    Earnings nights bring gaps of $15-$85 in GOOG (Table 2.9, p.89).
23. His own verdict (p.128): naked overnight shorts on expiry eve are risky; buying straddles overnight hoping IV rebounds is
    "unproven".
24. Earnings right before expiry: long straddles usually lose; selling far strikes "self-destructs" on the rare 8-sigma move;
    no consistent strategy (p.96-101).
25. Evidence quality: the stock-behaviour statistics are systematic (15 to 392 stocks, 12-14 expirations). The trade results are
    single hand-picked days at last-trade prices, with no spread, commission or margin cost counted (p.11-12, 14).

---

## Chapter notes

### The book in one paragraph
Augen says option prices break down in the last two days of a monthly cycle (third-Friday expiry, single stocks, 2007-2008).
Three forces drive it: IV collapsing on the last day, stocks being pulled to strike prices, and time decay that speeds up
overnight. He trades mainly Thursday and Friday of expiration week, mostly intraday (two exceptions: Key rule 2). His
tools: long straddles bought when a stock sits on a strike in the quiet midday window; short straddles sold late once a stock has
settled on a strike; and, the structure he shows most, call "ratios" (1 long, 2 or 3 short at a higher strike) that profit from decay but are
hedged against a drop. He picks stocks with minute-by-minute statistics: how often a stock crosses a strike and how long it stays
far from one. The statistics are systematic (15 to 392 stocks, 12-14 expirations). The trade results are single hand-picked days,
priced at last-trade prices, with no spreads, commissions or margin cost counted.

### Topic A (Chapter 1 pages): IV collapse on the last day, and its intraday shape
- His reasoning (p.15-16): the old monthly contracts expired Saturday 23:59. At Friday's close more than a day was "left" on
  paper, but nobody could trade. So the market must drive IV to near zero by 16:00, and it does so smoothly through the day.
- Shape, from one Goldman Sachs expiry, 18 Apr 2008 (p.17-21):
  - open to 11:00: flat or slightly rising;
  - around 11:00: quick drop (about 30% to 20% IV);
  - 11:00 to 14:00: flat again (the "midday stability window");
  - 14:00 to close: steep, steady decline.
  He says many heavily traded stocks look like this. Evidence: charts of one or two days (GS, GOOG). No count of how many days
  fit the shape.
- How he measures it (p.19-20): use the out-of-the-money side at each minute (in-the-money IV is noisy), then a 5-minute moving
  average.
- Clock matters (p.23): for a GOOG call at 14:30, IV is about 16% if expiry is Saturday 23:59, but about 74% if expiry is Friday
  16:00.
  **My view:** much of the "collapse" is an artefact of his Saturday-midnight clock. On a clock that ends at 16:00 (the real end
  for SPX / SPY dailies), IV need not fall at all. Do not expect a free IV-collapse edge on 0DTE.
- GOOG, April 2008, earnings the night before (Table 1.1, p.24): ATM IV 107% Thursday close, 42% Friday open, 16% at 14:30, 0.8%
  at the close.
- Timing rule he draws (p.21, p.81): long trades that need movement go on after IV settles early in the day (midday window).
  Short trades that need decay go on late, after the stock has settled near a strike. Ratios sit in between.
- Warning example (p.21): a short GS straddle sold at 11:44 for $2.26 was worth $3.43 at 12:41 (a 52% loss) when the stock
  rallied.

### Topic B (Chapter 1 pages): overnight time decay
- Options trade 6.5 hours and are closed 17.5 hours a day. With Saturday 23:59 expiry, the share of remaining life lost between
  sessions peaks twice (p.41):
  - weekend before expiration week: 32.8%;
  - Thursday night before the last day: 31.3%.
- Model straddle ($100 stock, 50% IV, 1.5% rate, Table 1.8, p.44): to keep the next morning's price equal to the evening price,
  IV at each close must be marked down. Close IV and the table's Change column (each day's 09:30 price to its 16:00 price at
  the marked-down IV, so the day plus the coming night, not the night alone):
  - Friday before expiry week: 41.0%, 19.3% drop;
  - Monday: 46.5%, 9.3%; Tuesday: 45.6%, 11.6%; Wednesday: 44.2%, 14.9%;
  - Thursday: 41.5%, about 22% (Change cell unreadable in the scan; the price column, $3.37 to $2.64, gives 21.7%).
  **Check (25 Nov 2026):** the close-IV column is reproduced exactly by the square-root-of-time rule on the Saturday clock. The
  Change column is not an overnight figure. The overnight-only drops that go with those IVs are about 18.0% (Friday before expiry
  week), 7.1% (Mon), 8.8% (Tue), 11.6% (Wed) and 17.1% (Thu). $3.37 is the model value at Thursday's open and $2.64 at Friday's
  open, so "22%" spans a full day, not the night; at constant 50% IV the Thursday close value would be about $3.19.
  Re-read against the scan: the table's price column runs $6.12, $4.94, $4.48, $3.96, $3.37, $2.64 (each close equals the next
  open), so the Change figures are open-to-close changes and agree with the IV column. They are not garbled; they are just not
  overnight-only.
- At constant 50% IV the straddle would still be worth $2.41 at Friday's close (p.43): impossible, hence the last-day collapse.
- Market behaviour (p.43, p.105): each afternoon IV slips and bid-ask spreads widen before the overnight decay. After the open,
  spreads narrow and IV rises. Near the close, bids and IV fall while asks hold.
- Real example (Table 1.9, p.45): GS $175 call, 8 Aug 2008: IV 39.2% at the open, 34.4% at the close, then 42.4% at Monday's open.
- His trade idea (p.44): sell in the morning, buy back at the close, and capture the market's markdown with no overnight risk.
  Best on the Friday before expiration week. He adds that the market is "not 100% efficient": often the full markdown only shows
  up at the next open.
- ATM options lose "nearly one-third" of value at Friday's open (p.43). No sample size given.
  **Check:** 31.3% is the share of time lost. At constant IV that is about a 17% fall in value, not a third. Either the book or the
  notes may mix the two. Our SPY test found a median 10% (see Cautions).
- Model example of the overnight trade (p.46-48): see S1.

### Topic C (Chapter 1 and 2 pages): pinning and strike crosses
- Theory (p.26-28): academic work credits delta hedging of large long positions. Pinning is absent in stocks without listed
  options. High turnover matters: an option with 10,000 open interest can trade 40,000 contracts on expiry day (p.28). Traders
  also sell just above and buy just below a strike (p.55).
- Closing within $0.20 of a strike (15 heavily traded stocks, 14 expiries, Jul 2007-Aug 2008, 210 events; p.28-29, Table 2.1
  p.57):
  - mid-month day: about 7.6%; expiration Friday: 13.8%;
  - 5 most active stocks (AAPL, GOOG, GS, MA, RIMM): 7.1% vs 18.6%;
  - all optionable stocks over $50 (392 stocks, 5,488 events): 7.7% vs 9.2%.
  - Random baseline with $5 strikes: 8% ($0.40 window / $5 spacing; p.34-35); 7.6% after allowing for $10-strike names.
- Optionable stocks as a group close near strikes no more often than non-optionable ones (100 stocks, 1,400 events; p.30, p.35).
  The effect is confined to heavily traded, high open-interest names. Non-optionable stocks close within $0.10 of a $5 level over
  6% of the time vs 4% random: round-number buying and selling (p.35).
- Strike crosses per day (p.36, Table 2.1 p.57), expiry day vs random day:
  - all optionable >$50: 49.0% / 48.3%;
  - 15 select: 82.4% / 88.6%;
  - 5 select: 108.6% / 111.4% (more than one cross a day on average);
  - non-optionable: about 52%.
  So expiry day does not raise crossings. Pinning is about where it closes.
  **Check:** the notes call these the "chance of crossing at least one strike", but a chance cannot exceed 100%. They read as
  average crosses per stock-day times 100.
- Per minute (p.38-39): AAPL crossed a strike in more than 5% of minutes, about 20 crosses a day (one year). RIMM: 40 crossing
  minutes on a pinned expiry (Mar 2008, closed $0.06 from strike) vs 9 on a non-pinned one (Jul 2008).
- Path before the pin (p.32-34): AAPL, MA and GS each crossed 4-6 strikes in expiration week and still closed within cents of a
  strike. Picked "from a long list". Lesson: positions opened early in the week rarely survive.
- "False pin" (p.64-65): GS hugged $170 for 30 minutes on 20 Mar 2008, then ran to $179.63. A short straddle on that "pin" would
  have been badly hurt.
- Monday after a pinned Friday (p.41): pinned stocks tend to move a lot the next Monday. He suggests buying straddles minutes
  before Friday's close. No numbers given at all.

### Topic D: bid-ask near the close
- Afternoons: bids drop, spreads widen, asks stay put (p.105). Thursday close prices sometimes already include the whole
  overnight decay; in many cases IV falls on Thursday and does not rebound on Friday (p.126).
- Large holders exiting in-the-money options on expiry day often sell below intrinsic value (p.19; his example is near a midday
  peak, not late in the day). Shows as downward IV spikes.
- First trade of the morning can mislead: market orders before the bell, overnight panic (p.92).
- All his P&L uses trade prints, not bid and ask. He never charges a spread.

### Every strategy in the book

**S1. Overnight call ratio, Thursday close to Friday morning (Chapter 1 and 2 pages)**
- What: long 10 calls, short 30 calls one strike higher (1:3). Also 1:2.
- Entry: Thursday close of expiration week. Strikes: best when both strikes are out of the money and the short side pays for
  nearly all the long side (p.93-96). Example net cost $0.08.
- Exit: Friday open or by 10:00. He advises closing overnight winners at the open and starting new trades for the last day (p.95).
- Profit driver: the Thursday-night time loss (31.3%) hits the far short strike hardest; deltas favour the long side on a small
  rise.
- Evidence: one model example, stock at $123, long $120 / short 3x $125, 17-18 Apr 2008 (the stock's name is not readable in our
  copy): +95% by 10:00, +52% if the stock gapped up $2, +400% if held to a pin at $125 (p.46-48). AAPL, 4 expiries Sep-Dec 2007,
  1:2 and 1:3 (Tables 2.10-2.11, p.91-96). The both-OTM November trade did best; trades with the long strike already in the money
  did poorly; at 1:3 the December trade lost almost all its profit. Anecdotal: 4 dates, 1 stock, prints not quotes.
- Risks he names: big rally through the short strike (the main risk); gap down loses the debit ($980 on his example; about $400
  on a 10% gap, p.48); earnings nights (gaps of $15-$85 in GOOG, Table 2.9, p.89).
  **Check:** the two gap-down figures ($980 and about $400) do not agree as noted. Re-read against the scan (p.48): both are
  the book's. $980 is the loss if both sides go to zero; $400 is his figure for a 10% lower open, where he says the long side
  keeps about half its value (my view: doubtful for a $120 call with the stock near $111). Also the model example has its long strike ($120) in the money with the stock at $123, which is the build he later says
  does poorly.
- Table 2.8 (p.89): without earnings, the average absolute close-to-open move on that night was about 0.7%-1.2% for his five
  stocks.
- **Not allowed as written** (naked short calls).

**S2. Intraday short straddle or strangle on Thursday (Chapter 3 pages)**
- What: sell ATM straddle or OTM strangle at Thursday's open, buy back at the close.
- Evidence: AAPL, 4 Thursdays (Sep, Oct, Nov 2007; Aug 2008; Table 3.2, p.107-111). IV fell on both sides in every case (ATM 31%
  to 17-18% in Sep 2007). The two featured trades made 46% and 33%. He states results hold "across large datasets" but shows none
  (p.111).
- Path risk: the Nov 2007 strangle was up $1.40 at 14:45, went through break-even at 14:58, worst at 15:08, and only recovered by
  the close (p.112-113).
- Rules: stop out quickly when a winning short starts losing (p.113). Watch ATM option volume: it jumped 500% about 10 minutes
  before the AAPL drop (Table 3.3, p.113-115). One example.
- **Not allowed as written** (naked). Defined-risk twin: iron butterfly or iron condor.

**S3. Thursday call ratio "profit from move and decay" (Chapter 3 pages)**
- What: 1:3 call ratio, long strike just above the stock, short strike one step higher, both OTM (p.120-121).
- Entry: Thursday 09:30. Exit: Thursday close (or carry, see S4).
- Evidence: GOOG 14 Aug 2008, stock $497.70, long $500 / short 3x $510: $1.20 to $3.91, +226% (p.121). At constant IV the same
  price path would have lost 25% (p.122). Profit curve flat 10:30-13:00, rising after 13:00 (p.125). AAPL 15 Nov 2007, long $160
  / short 3x $170 (long in the money): $2.77 to $3.93, +42% (p.116). Variant long $165 / short 3x $170: +192% but wild early
  swings; he calls it badly built (p.118-120). One-day examples.
- Driver: the far short strike loses IV faster; 1:3 near delta-neutral at entry (net delta -0.14 and +0.03 in his two cases).
- Risk: a rally past the short strike; net delta drifting; a too-bearish ratio is just a disguised short.
- **Not allowed as written.**

**S4. Carrying the Thursday ratio overnight (Chapter 3 pages)**
- GOOG ratio held to Friday open made more because IV stayed low (p.126). If IV had reset to Thursday-morning levels, almost all
  of Thursday's profit was gone (Table 3.7, p.128).
- Thursday-night naked short strangle $510C / $500P: +25% overnight; break-evens only about $3.3-$3.6 away; if IV returned to the
  morning level it loses 71% with the stock unchanged (p.129-131).
- Same day: intraday short straddle +17%, ratio +209% intraday, ratio +16% overnight (prose, p.129).
  **Check:** S3 gives the same GOOG ratio as +226% (p.121, $1.20 to $3.91); the prose on p.129 says +209%. Re-read against the
  scan: both figures are in the book, which does not reconcile them (the tables are garbled).
- His verdict: naked overnight shorts on expiry eve are risky (p.128, 131); buying straddles overnight hoping IV rebounds is
  "unproven" (p.128).
- **Not allowed as written** (naked short calls in the ratio; naked short strangle).

**S5. Expiration Friday long straddle at a strike, midday window (Chapters 1-3 pages)**
- What: buy ATM straddle when the stock crosses a strike and call and put are priced about equal ("point of symmetry"; p.50,
  p.135).
- Entry: after IV has settled, inside the midday stable-IV window (about 11:00-14:00 on the GS chart, p.21; MA entry at 10:21,
  p.136; the book gives no fixed start time). Avoid the open and the last part of the day (IV still falling fast; p.132).
- Exit: profit target, often more than 50% (p.73); for stocks that calm down late (AAPL type) close before 14:00 (p.72-73); else
  ride to the next strike.
- Stock choice: high ratio of "minutes more than $1 from a strike" to "minutes containing a strike cross" (see Topic C and S9).
- Evidence (all single days, chosen after the fact):
  - OIH Apr 2008: $2.50 to over $8 by noon, +220% (p.14);
  - GS / MA Mar 2008: near-open longs about 10x; GS $170 calls $0.30 to $10 (p.50); GS $170 straddle at 10:50, +300% in an hour
    (p.51);
  - MA 16 Nov 2007, $180 straddle at 14:57 for $1.15, call worth $4.60 at close, +300% (p.75-76);
  - MA 15 Feb 2008, $200 straddle at 13:00 for $1.93, call $6.20 at close, +221% (p.82-83);
  - MA 20 Mar 2008, $210 straddle at 10:21 for $4.45, sold 13:54 for $11.65, +162% (p.136); $200P / $210C strangle at 09:41 for
    $1.80, worth $10.40, +478% (p.77);
  - RIMM 20 Mar 2008, about $3.00 to $5.00, +67% (p.132-133);
  - RIMM 18 Jul 2008, late jump $110 to $115, +230% (p.134).
- Failures he shows: MA 18 Jan 2008, straddle at first cross went nowhere (p.79-80); RIMM Oct 2007, only 1 of several crosses
  paid (p.86).
- Risk: steady decay and IV loss; a stock that pins kills it.
- **Already tested by us:** buying same-day straddles / flies loses at every hour. Augen's evidence is a set of winners chosen
  afterwards.

**S6. Late-day resting bid for a cheap straddle (Chapter 3 pages)**
- What: a limit order to buy the straddle at the strike the stock is sitting on, at an "aggressively low" price (p.135).
- If filled and the stock just sits there a couple of minutes, close for a small loss. If it breaks away, hold.
- Evidence: RIMM 18 Jul 2008, $115 straddle bought for $0.50 at 15:45, +400% minutes later. One trade.

**S7. Late short straddle after a stock settles on a new strike (Chapters 2-3 pages)**
- What: sell the ATM straddle after the stock has climbed to a new strike, crossed it, fallen back and steadied (p.137).
- Entry: after 14:00, ideally once pinning is plain. Exit: close.
- Evidence: MA 20 Mar 2008, $220 straddle sold 14:16 at $2.70, $0.45 at close, +83% (p.137); same day at 13:33, $3.10 to $0.45,
  +85% (p.77). MA 18 Jan 2008: selling at 12:28 worked ($2.80 to $0.50) but he says waiting to 14:00 ($1.75 to $0.50) was the
  sound choice (p.80-81).
- Risks: in the last minutes a $0.50 move can more than double the cost to buy back the losing side; tighten stops as the close nears
  (p.78). False pins (p.64-65).
- **Not allowed as written.** Defined-risk twin: iron butterfly.
  **Already tested:** short iron fly held to close is negative to break-even after the spread; the late version failed on SPX quotes.
  The new part here would only be the "settled on a new strike" filter.

**S8. Expiration Friday call ratio (Chapters 1-3 pages)**
- What: same 1:3 as S3 on the last day; also entered once a pin is clear.
- Evidence: GOOG 15 Aug 2008 continuation: entered 13:33 at $6.15, out 15:59 at $10.05, +63% (p.139-140). MA 20 Mar 2008, long
  $210 / short 3x $220 at 13:33: +53% (p.77). MA 18 Jan 2008, long $170 / short 3x $175 at 12:02 for a $0.20 debit, worth $4.30
  at close (p.80). RIMM Oct 2007 $110 / $115 at 10:55: +$2.55 on $2.35 (p.86). RIMM Dec 2007 $115 / $120 at 09:39: $0.25 to $3.40
  (p.87). Google Apr 2008 earnings day $530 / $540 at 14:30: +117% in 90 minutes (p.22-23).
- Note: tiny debits produce huge percentages. He measures return on the net debit and ignores margin on the naked calls
  (p.11-12).
- Friday profile: fast early decay, flat 11:00-13:00, steep gain after 13:30 (p.139-140).
- Legging: close the short calls on a down-tick and the long calls on an up-tick when the stock oscillates around a strike (p.81).
- **Not allowed as written.**

**S9. Stock selection by strike behaviour (a filter, not a trade; Chapter 2 pages)**
- Metric (Table 2.2, p.61-63; 5 stocks, 12 expiries Sep 2007-Aug 2008): minutes with high and low both more than $1 from a
  strike, divided by minutes containing a strike cross.
  - AAPL 19.4 (few crosses, 3.1% of minutes; long-straddle type);
  - GOOG 5.5 (true pinner; short type; close-to-strike average $1.80, 0.3%);
  - GS 10.0, MA 10.1 (MA 6.6% crossing minutes, 66% of minutes >$1 away; best long-straddle type), RIMM 8.75.
- Also use the high-low range as % of close: about 4% typical, 8% on the GS Mar 2008 earnings expiry (p.65). AAPL: 2.9% average
  range; only 16 of 147 crosses (10.9%) in the last hour; 38% of crosses before 12:00, 76% before 14:00 (p.72-73).
- Reverse trades on the same day: long straddle midday, then short once it settles (p.58, p.137).

**S10. Earnings right before expiry: long straddle or wide strangle (Chapter 2 pages)**
- His finding (p.96-101): usually a loser. GOOG, 3 earnings expiries: 2 of 3 ATM straddles lost; Oct 2007 lost heavily despite a
  $15 move. Apr 2008 won only because of a 19% ($85) jump, about 8 standard deviations. Wide strangle that day: +1,183% vs +180%
  for ATM (p.98). RIMM Dec 2007 strangles +61% and +90% (p.100). 2 of 5 earnings expiries had moves the options did not price.
- Selling far strikes on earnings "self-destructs" on the rare 8-sigma move (p.101). No consistent strategy.

**S11. Selling ATM each expiry against long-dated longs (mentioned only)**
- Buy far-dated options and sell at-the-money options on expiry days to pay for their decay (p.141). Also calendar ratios (p.26).
  No evidence given.

### Rules of thumb collected from the book
- Avoid opening long premium at the open or in the last hour (p.132).
- Hedged structures beat pure shorts; pure options beat stock plus options (p.140-141).
- Close winners early; reopen as the stock returns to a strike (p.58, p.73).
- Pattern-day-trader rule: four or more round-trip day trades in five business days needs $25,000 (p.12; rule as of 2009, check
  today's version).

---

## Formulas and rules of thumb

| Item | Formula or rule | Page | Note |
|---|---|---|---|
| Session clock | Options trade 6.5 h and are closed 17.5 h a day | p.41 | |
| Share of remaining time lost overnight | closed hours / hours left to Saturday 23:59 | p.41 | Thursday night 17.5 / 56 = 31.3%; weekend before expiry week 65.5 / 200 = 32.8% (hours are my check; they reproduce his figures) |
| Value lost at constant IV | 1 - sqrt(1 - share of time lost) for an at-the-money option | my check | 31.3% of time = about 17% of value; 32.8% = about 18% |
| Close-IV markdown | IV at close = IV x (value next morning / value this evening) | p.44 | 50% becomes 41.0 / 46.5 / 45.6 / 44.2 / 41.5 (Fri before, Mon, Tue, Wed, Thu) |
| Constant-IV straddle at Friday's close | $2.41 on a $100 stock at 50% IV | p.43 | Shows IV must collapse on the Saturday clock |
| Measuring intraday IV | out-of-the-money side each minute, then a 5-minute moving average | p.19-20 | In-the-money IV is noisy |
| IV on two clocks | same option price: about 16% (Saturday 23:59) vs about 74% (Friday 16:00) | p.23 | GOOG call, 14:30 |
| Random pin baseline | window / strike spacing: $0.40 / $5 = 8% | p.34-35 | 7.6% after $10-strike names |
| Round-number effect without options | within $0.10 of a $5 level: over 6% vs 4% random | p.35 | Non-optionable stocks |
| Stock filter ratio | minutes with high and low both > $1 from a strike / minutes containing a strike cross | p.61-63 | High = long-straddle type; low = pinner |
| Range filter | high-low range as % of close: about 4% typical, 8% on an event expiry | p.65 | AAPL 2.9% |
| Point of symmetry | enter a straddle when the stock is on a strike and call and put prices are about equal | p.50, 135 | |
| Long-premium window | the midday stable-IV window (about 11:00-14:00 on the GS chart; one entry at 10:21); not at the open, not very late in the day | p.21, 132, 136 | The book gives no fixed start time |
| Short-premium window | after 14:00, once the stock has settled on a strike | p.80-81, 137 | |
| Long straddle target | often more than 50%; AAPL-type names out before 14:00 | p.72-73 | |
| Ratio build | 1 long : 3 short one strike higher, both out of the money, short side paying for nearly all of the long | p.93-96, 120-121 | Net delta about zero at entry (-0.14, +0.03) |
| Ratio return | measured on the net debit; margin on naked calls ignored | p.11-12 | Inflates percentages |
| Overnight exit | close overnight winners at the open; open new trades for the last day | p.95 | |
| Short stop | stop out quickly when a winning short starts losing | p.113 | |
| Late-day gamma | a $0.50 move in the last minutes can more than double the buy-back cost of the losing side | p.78 | |
| Volume warning | ATM option volume up 500% about 10 minutes before a drop | p.113-115 | One event |
| Legging out of a ratio | buy back short calls on a down-tick, sell long calls on an up-tick | p.81 | |
| Overnight move, expiry eve, no earnings | about 0.7%-1.2% average absolute | p.89 | 5 stocks, 12 expiries |
| Pattern-day-trader rule | 4+ round-trip day trades in 5 business days needs $25,000 | p.12 | 2009 rule; check today's |

### Hard numbers

| Claim | Value | Page | Sample |
|---|---|---|---|
| Remaining time lost, weekend before expiry week | 32.8% | p.41 | Arithmetic, Saturday-midnight clock |
| Remaining time lost, Thursday night before last day | 31.3% | p.41, 105 | Same |
| Close-IV markdown that offsets overnight decay ($100, 50% IV straddle) | Fri 41.0%; Mon 46.5%; Tue 45.6%; Wed 44.2%; Thu 41.5% | p.44 | Model |
| Table 1.8 Change column: open-to-close price change with the close-IV markdown (day plus the coming night; not overnight-only, see check above) | Fri 19.3%; Mon 9.3%; Tue 11.6%; Wed 14.9%; Thu about 22% (cell unreadable; $3.37 to $2.64) | p.44 | Model; overnight-only at constant IV, my check: 18.0 / 7.1 / 8.8 / 11.6 / 17.1 |
| ATM options lose at Friday open | "nearly one-third" | p.43 | Not stated |
| GS IV, Friday 8 Aug 2008 to Monday open | 39.2% to 34.4% to 42.4% | p.45 | 1 option |
| IV shape on expiry Friday | flat to 11:00, drop, flat 11-14, steep fall to close | p.20-21 | 1-2 days (GS, GOOG Apr 2008) |
| GOOG ATM IV, earnings expiry | 107% Thu close; 42% open; 16% 14:30; 0.8% close | p.24 | 1 day |
| Same IV on a 16:00 clock vs Saturday clock (GOOG 14:30) | 74% vs 16% | p.23 | 1 option |
| Close within $0.20 of strike: expiry vs mid-month | 13.8% vs 7.6% (15 stocks); 18.6% vs 7.1% (5 stocks); 9.2% vs 7.7% (all >$50) | p.57 | 14 expiries 2007-08; 210 / 70 / 5,488 events |
| Random chance within $0.20, $5 strikes | 8% (7.6% after $10-strike names) | p.34-35 | Arithmetic |
| Daily strike crossing (see check in Topic C) | 52% non-optionable; 49% all optionable; 82-89% (15); about 110% (5) | p.36, 57 | Same 14 expiries |
| Minute share with a strike cross | AAPL >5% (about 20 a day); MA 6.6%, AAPL 3.1% on expiry days | p.38-39, 62-63 | 1 year; 12 expiries |
| AAPL crosses by time (expiry days) | 38% before 12:00; 76% before 14:00; 10.9% in last hour | p.72-73 | 147 crosses, 12 expiries |
| Ratio "minutes >$1 away / crossing minutes" | AAPL 19.4, MA 10.1, GS 10.0, RIMM 8.75, GOOG 5.5 | p.61-62 | 12 expiries |
| Avg close-to-open move, expiry eve, no earnings | about 0.7%-1.2% | p.89 | 5 stocks, 12 expiries |
| Earnings-night gaps, GOOG | $15 to $85 | p.89 | Table 2.9 |
| Open interest vs expiry-day volume | 10,000 OI, 40,000+ traded | p.28 | Anecdote |
| ATM option volume before a drop | +500% about 10 min ahead | p.113-115 | 1 event |
| Typical returns claimed | 40% to 300% per trade | p.14 | Hand-picked |
| Short GS straddle hurt by a rally | $2.26 at 11:44 to $3.43 at 12:41 (-52%) | p.21 | 1 trade |

---

## Strategy cards

| Name | Structure | When the author uses it | Risk (defined? needs margin?) | Adjustments / exit | Page |
|---|---|---|---|---|---|
| S1 Overnight call ratio | Long 1 call, short 3 (or 2) one strike higher, both OTM, net debit near zero | Thursday close of expiration week | Undefined (naked short calls); needs margin. Not allowed. Defined-risk twin: OTM call butterfly (E-T2) | Close at Friday open or by 10:00; close winners, reopen for the last day; avoid earnings nights | p.46-48, 89-96 |
| S2 Thursday short straddle / strangle | Short ATM straddle or OTM strangle | Thursday open, to capture the day's IV markdown | Undefined; needs margin. Not allowed. Twin: iron butterfly / condor | Buy back at the close; stop quickly if a winner turns; watch ATM volume | p.107-115 |
| S3 Thursday call ratio | 1:3 call ratio, long just above the stock, short one step higher | Thursday 09:30 | Undefined; needs margin. Not allowed. Twin: OTM call butterfly | Exit at the close, or carry (S4); watch net delta | p.116-125 |
| S4 Ratio or short strangle carried overnight | S3 held to Friday open; or naked short strangle Thursday night | When IV is expected to stay low overnight | Undefined; needs margin. Not allowed. Twin: iron condor (E-T9) | Close at Friday open; he calls naked overnight shorts risky | p.126-131 |
| S5 Midday long straddle at a strike | Long ATM straddle at the point of symmetry | Expiry Friday, midday stable-IV window (about 11:00-14:00; one entry at 10:21), on "crosser" stocks | Defined (premium paid); no margin | Target often >50%; out before 14:00 on AAPL-type names; else ride to the next strike | p.14, 50-51, 72-83, 132-136 |
| S6 Late resting straddle bid | Limit order to buy the straddle very cheaply at the strike the stock sits on | Late on expiry Friday, when the stock touches a strike without pinning (his one example: 15:45; the book states no time window) | Defined; no margin | If the stock sits for a couple of minutes, close for a small loss; if it breaks away, hold | p.135 |
| S7 Late short straddle on a settled strike | Short ATM straddle | Expiry Friday after 14:00, stock crossed a new strike, fell back, steadied | Undefined; needs margin. Not allowed. Twin: iron butterfly (E-T5) | Hold to the close; tighten stops near the close; beware false pins | p.64-65, 77-81, 137 |
| S8 Expiry Friday call ratio | 1:3 call ratio as S3 | Expiry Friday, any time; also once a pin is clear | Undefined; needs margin. Not allowed. Twin: call butterfly (E-T6) | Hold to the close; leg out on ticks around the strike | p.22-23, 77-87, 139-140 |
| S9 Strike-behaviour filter | Not a trade: ratio of "far from strike" minutes to "crossing" minutes; daily range % | Choosing which stock gets a long (high ratio) or a short (low ratio) | n/a | Reverse during the day: long midday, short once settled | p.58, 61-65, 72-73 |
| S10 Earnings before expiry | Long ATM straddle or wide strangle over the announcement | Earnings on expiry eve | Defined; no margin | None; he finds it usually loses | p.96-101 |
| S11 Short ATM each expiry against long-dated longs | Long far-dated options, short ATM on expiry days; calendar ratios | Mentioned only | Calendar is defined risk if the long leg outlives the short; ratios are not (extra short options are naked, need margin: not allowed) | None given | p.26, 141 |
| Friday-close straddle after a pin | Long straddle minutes before Friday's close on a pinned stock | Expecting a large Monday move | Defined; no margin | None given; no numbers | p.41 |
| Morning sale, close buy-back | Short premium at the open, covered at the close | Any day; best on the Friday before expiration week | Undefined as he writes it (naked short; needs margin). Not allowed. Twin: iron butterfly on the next expiry (E-T1) | Buy back at the close; no overnight hold | p.44 |

---

## Testable rules for SPY / SPX

Data key: **Q0** = SPY same-day 1-minute bid / ask 2016-2023. **QC** = whole SPY chain Nov 2025-Oct 2026 (needed for anything
held overnight or using next-day options). Fill at the ask to buy and the bid to sell throughout.

| # | Rule (codeable) | Fits no-margin? | Already tested? | Data |
|---|---|---|---|---|
| E-T1 | Next-day option daytime markdown (p.44; also the other book p.7-8). At 09:45 sell an iron butterfly in options expiring the next trading day: short ATM call and put, long wings +/-$3. Buy back at 15:50 same day. Report all days and slices: Fridays (Monday expiry), day before a holiday, Mon-Thu. | Yes (defined risk) | No. Our fly tests used same-day options, or the overnight leg (see below) | QC |
| E-T2 | Overnight OTM call fly (S1 made defined-risk). At 15:50 buy next-day options: long 1 call at first strike above spot, short 2 calls $2 higher, long 1 call $4 higher (1:2:1; also test 1:3:2 broken wing). Sell at 10:00 next day. Skip nights before CPI / jobs / FOMC. Mirror test with puts. | Yes | Partly: same-day long flies lose; the overnight short iron fly failed (below); this OTM long version not run | QC |
| E-T3 | Midday strike-cross straddle (S5). Between 10:30 and 13:30, when SPY trades through a $5 round strike and the ATM call and put mids differ by under 10%, buy the 0DTE straddle at that strike. Exit at +50%, or 14:00, whichever first. | Yes | Yes, in effect: long straddles lose at every hour. Only the cross trigger and 14:00 exit are new | Q0, QC |
| E-T4 | Same as E-T3 but only on "crosser" days: the 09:30-10:30 ratio of minutes more than $1 from the nearest $5 strike to minutes crossing one is above its prior 60-day median (S9 metric). | Yes | No (conditioning is new) | Q0, QC |
| E-T5 | Late pin fly (S7). After 14:00, if SPY has crossed a $5 strike, come back to it and stayed within $0.50 of it for 15 minutes, sell a 0DTE iron fly centred there, wings +/-$3. Stop if SPY gets $1.25 from the strike; else close 15:50. | Yes | Partly: late short iron fly failed on SPX quotes; the "settled on a strike" filter is new | Q0, QC |
| E-T6 | Same-day call fly with drift (S3 / S8). At 13:30 on 0DTE, buy long 1 call at the first strike above spot, short 2 calls $2 higher, long 1 call $4 higher. Close 15:50. Put version mirrored. | Yes | Partly (long flies lose same-day; this OTM, late variant not run as such) | Q0, QC |
| E-T7 | Late resting straddle bid (S6). From 15:00, if SPY is within $0.20 of a strike, rest a buy order for that 0DTE straddle at 50% of its 15:00 mid. Count as filled only if the ask total touches the limit. Exit at the bid if SPY is still within $0.20 two minutes later; else hold to 15:55 or +100%. | Yes | Long-vol family tested negative; the limit-fill rule is new. Quote-based fills are optimistic | Q0, QC |
| E-T8 | Next-day straddle after a pin close (p.41). If SPY's last 30 minutes stay within $0.40 and it closes within $0.15 of a whole-dollar strike, buy the next-day ATM straddle at 15:55, sell at 10:30 next day. Friday version: Monday expiry. | Yes | Not as a rule. Background from the overnight test: the ATM straddle was a median 10% cheaper next morning before any spread, so an unconditional overnight long starts behind | QC |
| E-T9 | Thursday-style short strangle carried overnight (S4), made defined-risk: at 15:50 sell next-day iron condor, short strikes about 1 standard deviation of the overnight move out (from the last 60 days), wings $2 further. Buy back at 09:45. | Yes | Close cousin tested and failed: short $2 iron butterfly 15:55 to 09:35 (below). The condor form itself was not run | QC |
| E-T10 | ATM option-volume spike as warning (p.113-115). When 1-minute ATM 0DTE volume exceeds 5x its 30-minute average while SPY sits within $0.30 of a strike, measure the next 10-minute SPY move vs normal minutes. Use to exit shorts, not to enter. | n/a (a filter) | No | Needs trade volume; check if our quote files carry it |

**Test already run on the "evening before expiry" idea (S1 / S4 / E-T9 family).**
Plan filed before the result: `D:\0dte\ibkr_analysis\anatomy\PREREG_2026-11-25_augen-overnight-fly_v1.md`.
- Trade: short iron butterfly, $2 wings, on SPY options expiring the next trading day. Sold at the 15:55 quotes, bought back at
  the 09:35 quotes next morning. 244 nights, Nov 2025-Oct 2026.
- At mid prices: +$0.51 a butterfly, not different from zero.
- With the spread crossed on every leg and $5.60 fees: -$13.21 a butterfly. 11% winners. Negative in both halves and in 12 of 12
  months. The pre-set pass rule (positive in both halves, positive lower bound, positive without the best days, 8 of 12 months)
  failed on every count.
- The at-the-money straddle was a median 10% cheaper next morning, not the "one third" of p.43.
- Limits: one year, SPY not SPX, quotes already used for other tests (not a fresh sample).

Not worth coding from this book: nothing further. Earnings straddles (S10) have no SPY equivalent; macro days could be a separate
study.

Order suggested in the source notes: E-T1 and E-T9 first (the only ideas pointing at a mechanism our earlier tests did not cover:
decay priced into the close of options with a night left), then E-T2 and E-T8. Update after the overnight test: the E-T9 family is
answered for the $2 butterfly; E-T1 (the daytime leg) is the one mechanism still unmeasured. E-T3 to E-T7 are close variants of
tests that already failed and should only run if cheap.

---

## Cautions

**Monthly vs daily expiry (my view).**
- Every trading day is now an "expiration Friday" for same-day options, and every evening is an "expiration Thursday night" for
  next-day options. Augen's single monthly event becomes a daily one. If an edge existed it would be far more crowded now.
- His "IV collapse" depends on the Saturday 23:59 expiry of old monthly contracts. SPXW and SPY dailies end the same day at the
  close. On a clock that ends at 16:00 there is no built-in reason for IV to fall to zero, and his own GOOG case shows 74% on that
  clock vs 16% on his. Our results agree: short iron flies held to the close are negative to break-even after the spread.
- The overnight-decay idea (Table 1.8) carries over only to options with at least one night left: next-day options, and
  Friday-to-Monday (or pre-holiday) options. It has now been tested once on SPY (above): flat at mid, a loss after costs.
- Check on that result: a SPY next-day option at 15:55 has about 24 clock hours left, and 17.5 of them (73%) pass overnight. At
  constant clock-time IV the straddle would open about 48% cheaper. It opened a median 10% cheaper. So the market prices most of
  the remaining variance into trading hours, and the Saturday-clock arithmetic of p.41-44 does not describe how these options
  are priced.
- Weekend effect: Friday's next-day options (Monday expiry) carry a 3-day gap, his strongest case. Fridays were inside the
  overnight test; they were not reported separately in the figures given here.

**Single stocks vs the index (my view).**
- His pinning evidence is about a few heavily traded single stocks with $5-$10 strikes and big range per day. SPY has $1 strikes
  (SPX $5): SPY crosses several strikes every day, so "strike cross" counts mean little unless we use round levels with heavy open
  interest (SPY $5 levels, SPX 25 / 50 / 100).
- The index has no earnings, but scheduled macro releases (CPI, jobs, FOMC) play the same role. His earnings finding (long
  straddles usually lose; rare huge moves wreck short far strikes) is a fair prior for event days.
- Our dealer-gamma test found no effect on intraday follow-through in 2022-25. That weakens the delta-hedging pinning story for
  SPX.
- SPY options are American and settle into shares. A short leg near the money at the close can be assigned while the long wing
  expires. That can leave a share position overnight, which a no-margin account may not carry. Close SPY spreads before the close,
  or test on SPX (cash, European).

**2008 spreads vs today.**
- All his P&L uses last-trade prints. He never pays the spread or commission, and he measures return on tiny net debits while
  ignoring margin. A 1:3 ratio at $0.20 net debit shows thousands of percent on paper.
- Penny-wide SPY quotes are narrow in cents but wide in percent of a late-day 0DTE premium (often 5%-20% of a cheap option). That
  alone can erase the sizes of edge he describes. In the overnight test the spread and fees cost about $13.70 a butterfly against
  $0.51 earned at mid.
- His period (VIX 20 to 80, IV over 100% on many stocks) is the friendliest possible for selling premium. He says so (p.52, p.59).

**Dated material.**
- Saturday 23:59 expiry of monthly contracts; third-Friday-only expiries; $5 and $10 strike spacing; 2009 pattern-day-trader text
  (p.12); 2007-08 commissions and spreads.
- Almost every trade (S1-S4, S7, S8) is a naked short and cannot be held in this account. Only the defined-risk twins are
  candidates.

**Evidence quality overall.** The stock-behaviour statistics are systematic and modest. None of the trade rules are back-tested.
Every trade example is a chosen day, several are named as picked to illustrate. The Monday-after-a-pin claim (p.41) and the
"large datasets" claim for Thursday shorts (p.111) come with no numbers at all. Treat all of them as ideas, not results.

**Things in the source notes that do not reconcile (found when this file was built).**
- Table 1.8 (p.44): the value-change column looked inconsistent with the close-IV column. Resolved against the scan: the column
  is the open-to-close change (day plus the coming night), which matches the IV column. It is not an overnight-only figure.
- "Nearly one-third" of value at Friday's open (p.43) vs 31.3% of time (p.41) vs about 17% of value in his own model.
- S1 gap-down loss: $980 and "about $400 on a 10% gap" (p.48) are both given.
- GOOG Thursday ratio: +226% (p.121) vs +209% (prose, p.129). Both are in the book.
- Strike-crossing "chance" above 100% (p.36, 57): these are average counts.
- Chapter boundaries in this file were inferred from table numbers; the checked page ranges are in the header list.
