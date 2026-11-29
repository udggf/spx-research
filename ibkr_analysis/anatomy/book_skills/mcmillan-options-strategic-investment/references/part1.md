# McMillan, "Options as a Strategic Investment" (5th ed.) - notes, part 1

**Covers:** Preface (pp. xv-xxii); Part I, Chapter 1 (Definitions, pp. 3-30); Part II, Chapters 2-11 (call option
strategies: covered writing, call buying, other call buying strategies, naked call writing, ratio call writing, bull
spreads, bear spreads, calendar spreads, butterfly spread, ratio call spreads; pp. 33-208). Chapter 12 (p. 209 on) is
left to the next part.
Source: machine-read scan, text lines 900-11,660, read in full. Prose read well; many tables and some formula boxes were garbled.
Where a number could not be read it is marked "(garbled)". Page numbers are the printed pages.

Reader for these notes: a no-margin SPY / SPX trader (long options and defined-risk spreads only, no stock position).
Each strategy is marked **[OK]** (long options or a defined-risk spread), **[STOCK]** (needs a stock position) or
**[MARGIN]** (needs naked-option margin). For the last two the nearest defined-risk form is given.

## Key rules and facts

1. **Delta by holding period** (pp. 91-93): "the shorter-term the strategy, the higher the delta". Day trade: the underlying,
   or a call of delta .90+. Hold one to two weeks: short-term in-the-money call, delta above .80. Several weeks to months:
   at the money. Long term: slightly out of the money or long-dated. Agrees with our tests (same-day options: no edge;
   multi-day dip-buy calls: works on paper).
2. Out-of-the-money calls are "generally ... not recommended" (p. 93); never pick a call because its dollar price is low
   (p. 87). An in-the-money call wins on a modest rise, an out-of-the-money call only on a large one (p. 87).
3. Put at most **15% of risk capital** into call buying (p. 86).
4. Options are poor day-trading tools because of their "relatively wide bid-asked spread" and low response to small moves
   (p. 91). Agrees with our tests.
5. **Quick move: buy the call outright. Slow, moderate rise held to expiry: the bull spread wins** (pp. 164-166, Table 7-2).
   A spread needs time to widen; wider strikes respond faster (p. 165). Agrees with our tests (spreads earned less).
6. Bull call spread: break-even = lower strike + debit; maximum profit = strike difference - debit; maximum loss = debit
   (p. 162). Both strikes out of the money is "deceptive"; both in the money is the conservative form (pp. 162-163).
7. Price every spread from the bid and the ask and enter it as one order; legging in is "generally a poor idea"
   (p. 159). Expect 4.80-4.90, not 5.00, when closing a full-value 5-point spread (p. 166).
8. Losing call: sell it. Use a mental stop on the chart of the underlying, not a stop order on the option (p. 97; stops
   trigger badly in thin options, p. 29).
9. Winning call, four tactics: liquidate, roll up, sell a higher call against it, or do nothing. Selling the higher call
   (a zero-cost bull spread) is never the worst of the four (pp. 98-101).
10. In a strong trend every adjustment is "something bearish"; the best result is to hold with a trailing stop such as the
    20-day moving average of the underlying (p. 101). In a choppy market take partial profits: one third to one half
    (pp. 97, 101).
11. Repair for a losing call: sell 2, buy 1 at the next lower strike for about even money. In the example the break-even
    drops from 38 to 33 for the same risk, with profit capped at 2 points (pp. 102-105). Better than averaging down.
12. Time decay is not linear; it is fastest in the final weeks and scales with the square root of time (pp. 13-14).
13. "Time value premium is a misnomer": with time left, the non-intrinsic part of an option is mostly a volatility bet
    (pp. 9, 96, 134). A seller can be hurt by a move or a volatility jump long before decay helps (p. 134).
14. His stated core philosophy: "sell time value and buy intrinsic value" (p. 176); roll short options at strikes so that
    intrinsic value is bought back and time value sold (p. 148).
15. Bear call (credit) spread: maximum profit = credit; break-even = lower strike + credit; risk = strike difference -
    credit (p. 175). Best opened with the stock "closer to the lower" strike than to the higher one; below the lower
    strike is his less aggressive, small-credit form (p. 176). Defined risk.
16. Butterfly: maximum profit = strike spacing - debit at the middle strike; break-evens = lowest strike + debit and highest
    strike - debit; risk = debit (p. 188). Best with wide strikes; four legs make costs heavy (pp. 190-191). Our same-day
    and next-day versions failed after costs.
17. Butterfly exception to "never leg out": after a big move, close the half that is near full value for a small cost and
    keep the other vertical (pp. 193-195).
18. Calendar spread: risk = debit while both legs are held; open 8-12 weeks before the near expiry; it gains when implied
    volatility rises and loses when it falls (pp. 179-181). On early breakouts, doing nothing is the conservative action;
    never leg out (pp. 181-183).
19. Bullish calendar: strike no more than one strike above the price, volatile underlying, small stake; a low-probability,
    high-payoff bet (pp. 183-184).
20. Naked option writing **[MARGIN, not for this owner]**: deep out-of-the-money naked calls are "a poor strategy" because
    one loss wipes out many gains (pp. 129, 134); his rules are sell only when implied volatility is extremely high, cover
    anything that goes in the money, watch daily (p. 129). **Rolling for credits is a Martingale: avoid** (pp. 132-133).
21. It is not true that most options expire worthless: 65-70% have some value at expiry (author's own study, p. 123).
22. Delta-neutral lasts "about a nanosecond" and is not an easy way to profit without predicting direction (p. 155).
    Equivalent stock position = quantity x delta x shares per option (p. 150).
23. Covered call writing **[STOCK, not for this owner]**: screens are return if unchanged of at least 1% a month and 10%
    downside protection (pp. 51-53); do not roll up unless a 10% pullback can be withstood (p. 70). Defined-risk substitute:
    buy a deep in-the-money call and sell the near-the-money call (pp. 170-172).
24. A short call is likely to be assigned when it has no time value left (parity or discount), at expiry in the money, or
    before a large dividend; a dividend bigger than the remaining time value is not enough by itself (pp. 18-20). Close any
    spread whose short call has lost its time value (pp. 166, 177, 193). Applies to SPY, not to European-style SPX.
25. Rank call purchases by what each underlying can do given its own volatility over a 30-90 day hold, not by an equal
    percentage move and not at expiry (pp. 93-95). Quick bull-spread screen: the stock can rise by about twice the
    at-the-money call's time value by expiry (p. 164).

## Chapter notes

### Preface (pp. xv-xxii)
- The book says which strategies work in which market and why; it gives most space to covered call writing and to
  follow-up action (his reason: opening a position is often the easier decision; acting to limit a loss or take a profit
  is the harder one, p. xvi).
- McMillan's own stated view (p. xix): buying volatility on stock options is "the most useful strategy" for traders of all
  levels, and volatility is easier to predict than price. This is an opinion, argued in Part VI (not in this part).
  **Contradicted here for same-day index options:** buying 0DTE straddles / long butterflies on SPY lost at every hour
  (2016-2023 quotes). His claim is about stock options held for weeks or months.
- He says there is no single "best" strategy; it depends on the trader's time and temperament (p. xxi).
- All strategies in chapters 1-28 are explained with stock options; for index options "substitute terms" (p. xvii).
  My note: that substitution hides real differences (cash settlement, European exercise for SPX, daily expiries).

### Chapter 1 - Definitions (pp. 3-30)
Argument: the price behaviour of an option must be understood before any strategy.

- **Time value premium (TVP)** of an in-the-money call = call price + strike - stock price (p. 8). Out of the money, the
  whole price is time value.
- TVP is largest when the stock is at the strike and shrinks deep in or out of the money (p. 8, Table 1-1).
- "Time value premium" is a misnomer: volatility drives much of it (p. 9; repeated p. 96).
- Six price factors: stock price, strike, time left, volatility (the four major ones), risk-free rate, dividends (pp. 9-10).
  Higher rates raise call prices slightly; dividends lower call prices (pp. 14-15).
- **Decay is not linear.** Time value falls much faster in the last weeks. Rate of decay is "related to the square root of
  the time remaining" (p. 14). His two examples (a 3-month option decaying at twice the rate of a 9-month one, justified
  by the square root of 9 being 3; a 2-month option at twice the rate of a 4-month one) are loose and do not agree with
  each other; keep the square-root idea, not the examples.
- At a given stock price a longer call always costs more; the gap between expiries is largest at the strike (p. 12).
- An out-of-the-money call can lose money even when the stock rises, because time passes (p. 14).
- **Early assignment signals** (p. 18): (1) call in the money at expiry; (2) option trading at parity or a discount before
  expiry; (3) a large dividend about to go ex. A call with time premium left is normally not exercised (p. 19). A dividend
  larger than the remaining time premium does NOT by itself mean exercise (worked example p. 20).
- Automatic exercise: any option one cent in the money at expiry is exercised unless the holder instructs otherwise (p. 18).
  This creates a stock purchase; with too little cash it creates a margin call. *Relevant to SPY (stock-settled); SPX is
  cash-settled.*
- A writer who covers during the day cannot be assigned that night; assignment is fixed on positions open at the close (p. 18).
- Trading details (pp. 23-26): trading can be frenetic at the end of the day and at the end of the last trading day, so
  act before the final "crush" (p. 23); avoid market orders in opening rotation, use limits (p. 24); after a split, trade
  only the standard 100-share contracts (p. 26).
- Order types (pp. 28-29): market, limit, stop, stop-limit, good-until-cancelled. Some exchanges trigger an option stop on
  the *bid*, so stops misfire in thin options: "be cautious about using stop orders with illiquid options" (p. 29).
- Dated material: third-Friday / Saturday expiry, weeklys listed Thursday for eight days (pp. 5-6), penny increments only
  under $3 for stocks (p. 6), position limits (p. 27), floor "market not held" orders (p. 28), 5:30 p.m. exercise cut-off.
  SPY and SPX now expire every weekday; none of the calendar detail carries over.

### Chapter 2 - Covered call writing (pp. 33-84) **[STOCK]**
Structure: own 100 shares, sell 1 call. Outlook: neutral to mildly bullish; never when bearish (pp. 33, 54).
*The owner cannot use it (stock position). Nearest defined-risk form: a bull put credit spread or the equivalent
in-the-money call debit spread (Chapter 7, pp. 170-172). The contents list "The Covered Put Sale" in Chapter 19 (p. 286);
my recollection, not checked in this part, is that he treats the naked put sale there as equivalent to the covered write.*

Formulas (p. 35 formula box garbled; these follow from the worked example on pp. 33-35, stock 48, July 50 call sold at 3):
- Maximum profit = strike - stock cost + call premium (reached at or above the strike at expiry). Example: 50 - 48 + 3 = 5.
- Downside break-even = stock cost - call premium. Example: 45.
- Loss below break-even is the full stock loss less the premium; it is not limited.

Philosophy:
- A covered write beats stock ownership if the stock falls, stays flat or rises a little; the stock owner wins only on a
  large rise (p. 36). Results are less volatile quarter to quarter. But do not assume it beats stock over time: stocks make
  gains "in large spurts" which the writer misses (p. 36).
- In-the-money writes are more defensive, out-of-the-money writes more aggressive (pp. 37-39). Example: stock 45, July 40
  call at 8 gives 8 points (about 18%) protection, max profit $300; July 50 call at 1 gives 1 point protection, max $600.
- "Total return concept": treat stock + call as one position and accept being called away; when premiums are small or
  moderate only in-the-money writes satisfy it (p. 39). A conservative covered write is defined by the option chosen,
  not by a conservative stock (pp. 40-41).
- Three numbers to compute before entry (pp. 41-44): return if exercised, return if unchanged, downside break-even
  (then percent downside protection). Example (buy 500 at 43, sell 5 six-month 45 calls at 3, $500 dividends,
  commissions 3 cents a share and $5 an option): net investment $20,040; return if exercised 14.7%; return if unchanged
  9.8%; break-even 39.08; protection 9.1% (Tables 2-3 to 2-7). On 50% margin at 10% interest: 25.6% if exercised (text;
  Table 2.13 prints 25.9%), 15.3% unchanged, break-even 40.16, protection 6.6% (pp. 45-47).
- Annualised returns are for comparison only; nothing guarantees the same write is available next period (pp. 41, 52).
- Percent protection means nothing without the stock's volatility (p. 44).
- "What a difference a dime makes": paying 10 cents more for stock and getting 10 cents less for the call cut the return if
  exercised from 14.7% to 14.1% cash and 25.9% to 24.6% margin (p. 49, Table 2.13). Enter as one "net" order (p. 50).
  *My note: the same lesson applies to any two-leg spread; our tests found narrow debit spreads lose to the single option
  because of the two extra crossings.*

Selection criteria (pp. 51-53):
- Minimum **return if unchanged of 1% a month** (3% for a 3-month write, 6% for 6 months); raise the bar to 1.5-2% a month
  when premiums are rich (pp. 51-52). (The "1%" figure sits in a garbled line; it is confirmed by the 3% / 6% examples and by
  "1% per month is not a return to be taken lightly", p. 52.)
- Minimum **downside protection 10%**, or alternatively require the call to be about 5% in the money (pp. 52-53).
- Work from two ranked lists: by annualised return among writes with at least 10% protection; by protection among writes
  with at least 12% annualised return if unchanged (p. 53).
- The deeper in the money, the more likely the return if unchanged is actually earned (p. 52).
- Split write: half the position against the in-the-money call, half against the out-of-the-money call. Example (stock 42,
  April 40 at 4, April 45 at 2): return if exercised 7.6% / 14.7% / 11.2% combined; protection 11.7% / 7.0% / 9.3% (pp. 58-59).
- Large holders: spread writes over three expiries, one third each (p. 60). He prefers not to write only the longest calls.
- Do not write calls on stock you are not willing to lose; that is psychologically a naked call (pp. 56-57).

Follow-up (pp. 60-78):
- **Stock falls: roll down** (buy back the call, sell a lower strike). Example: bought at 51, sold Jan 50 at 6; stock 45,
  Jan 50 at 1, Jan 45 at 4: roll for a 3 credit, break-even drops from 45 to 42, max profit falls from 5 to 3 points; the
  rolled position is better unless the stock recovers above 48 (pp. 61-63). He prefers this to simply closing out.
- "Locking in a loss": on low-priced stocks the roll-down can cap the position at a loss (bought 20, sold Jan 20 at 2; stock
  16; roll to Jan 15 gives a best case of -1 point). Still better than not rolling unless the stock gets back above 17
  (pp. 64-65). Use a broken support level as the trigger (pp. 65-66).
- Partial roll-down: roll only half the calls; keeps some upside (pp. 66-67).
- Rolling down to a longer expiry gives more points of protection but caps profit for longer; when locked into a loss, roll
  to the *near* expiry to earn back time premium fastest (pp. 67-68).
- **Stock rises: roll up** (a debit). The break-even rises by the debit paid. Example: bought 50, sold July 50 at 6; stock
  60; buy back at 11, sell July 60 at 7: debit 4, break-even 44 -> 48, max profit 6 -> 12; the two positions are equal at 54
  (pp. 69-70). **Rule: do not roll up unless a 10% pullback can be withstood** (p. 70).
- "Serious but all-too-common mistake": rolling up for debits again and again, then selling naked puts to pay for it;
  let the stock be called instead (pp. 70-71).
- Call at parity early: close the whole position and take the maximum profit sooner (p. 72).
- Partial extraction: sell enough shares to pay for buying back the in-the-money calls (pp. 73-74).
- **Rolling forward:** for an in-the-money call, roll when time premium has gone (parity or discount). For an
  out-of-the-money call, compare return per day: example Jan 30 call .50 left for 30 days = $8.33 a day against April 30
  call (2.50, 120 days, less $100 commissions) = $9.58 a day, so roll (pp. 74-75). Always roll up when it can be done for
  a credit (p. 75).
- Let the stock be called when rolling forward earns little and rolling up and forward raises the break-even a lot (p. 78).
- Do not sell the next call on expiry day before the old one has expired (uncovered over the weekend, p. 76). Dated.
- Special forms: against convertibles (avoid a conversion premium over 15%, p. 80), against warrants (only deep in the
  money, p. 81), against LEAPS calls (a diagonal spread, see Chapter 25, p. 81), and the "incremental return" method
  (write part of the holding at the nearest strike, roll up only for credits by adding calls, until the target price,
  pp. 81-83; wants 500-1,000 shares).

### Chapter 3 - Call buying (pp. 85-107) **[OK]** - the core chapter for the owner
Argument: call buying is leverage with a fixed dollar risk; it wins only if the stock rises, and many buyers are right on
the stock but buy "the wrong call on the right stock" (p. 87).

Rules and numbers:
- Put **no more than 15% of risk capital** into call buying (p. 86).
- Timing matters most, so technical factors outweigh fundamentals in choosing the underlying (p. 87).
- Never choose a call because it is cheap in dollars; a buyer who can afford only the cheapest calls "should not be
  speculating in this strategy" (p. 87).
- In the money vs out of the money (p. 87): the out-of-the-money call has more risk and more reward. On a modest rise the
  in-the-money call does better. Example: stock 65, July 60 at 7, July 70 at 3; a slow rise to 68 can leave the 70 call at a
  loss while the 60 call must be worth at least 8.
- Expiry (pp. 87-88): the near-term call tracks the stock most closely (most reward, most risk); the far-term call has
  least risk and least percentage reward; the intermediate call is "often the most attractive". Most call buyers hold no
  more than 60-90 days, so paying up for the longest call is often wasted (p. 88); purchases are typically held 30-90 days
  (p. 94).
- Certainty of timing (p. 88): very sure of an immediate rise -> short-term, slightly out-of-the-money call (but not an
  out-of-the-money call with only one week left); unsure of timing -> the longest-term call; looking for a quick short
  move -> a short-term **in-the-money** call.
- **Delta** (pp. 88-90): change in call price per 1-point stock move. Near 1 deep in the money, near 0 far out, usually
  .50-.60 at the money (higher for very long calls). It is the slope of the price curve and changes continuously ("up delta"
  .55 / "down delta" .45 in his illustration).
- Delta example (p. 90): stock 47.50; July 45 call 3.50 (delta .65), July 50 call 1.00 (delta .25). For a quick move to 49:
  45 call +0.97 (+28%), 50 call +0.37 (+37%). So for a quick move the lower-delta call can win on percentage; he assumes
  constant delta and ignores the bid / ask spread.
- **General rule (p. 91): the shorter the holding period, the higher the delta of the instrument should be.**
  - Day trading: use the underlying itself (delta 1.0); options have a "relatively wide bid-asked spread" and at- or
    out-of-the-money options do not respond enough. If options must be used: short-term in-the-money, delta .90 or more
    (pp. 91-92). He notes statistics showing most day traders lose (p. 91).
    **Matches our tests:** no same-day signal produced a usable edge on 0DTE options, and the spread was a main cost.
  - Short-term trading (hold about one to two weeks): a short-term in-the-money call, delta usually above .80; the option
    now makes sense because it caps a surprise drop (p. 92). **Matches our tests:** the multi-day dip-buy on SPY calls is the
    one thing that works on paper, and deep in-the-money ("stock replacement") calls were steadier with lower return per
    dollar at risk.
  - Intermediate (several weeks to a couple of months, inexact timing such as sentiment signals): an at-the-money option
    (p. 92).
  - Long-term (vague timing, fundamentals): slightly out-of-the-money or a long-dated at-the-money option, or LEAPS;
    otherwise "buying out-of-the-money options is not recommended" (p. 93).
- Ranking candidate calls (pp. 93-95): rankings that assume the same percentage move for every stock are "useless".
  Method: (1) let each underlying rise by its own volatility-based expected move over a fixed period (30, 60 or 90 days);
  (2) estimate the call price after that rise (not at expiry); (3) rank by percentage gain (aggressive list); (4)-(5) do the
  same for a fall; (6) rank by reward / risk = % gain / % loss (conservative list). Needs a pricing model (Chapter 28).
- Under- or over-priced calls: the gap from model value is usually 10-20 cents and is not a reason to buy (pp. 95-96).
- The non-intrinsic part of a long-dated option is mostly a bet on volatility; a six-month option barely decays in a day but
  can move a lot when expected volatility changes (p. 96).
- "Call buyers' frustrations": a quick 3-4 point move in a volatile stock often pays little; reasons are delta, decay and
  volatility (pp. 96-97, detail deferred to Chapter 36). **Matches our finding** that time decay took about half of the
  directional gain on the dip-buy calls.

Follow-up for a losing call (p. 97): sell and cut the loss; use a "mental" stop based on the chart of the underlying
(for example a break of support), not a stop order on the option ("stop orders for options result in poor executions").

Follow-up for a winning call (pp. 97-101):
- Treat a doubling from 1 to 2 the same as from 5 to 10 (p. 97).
- Partial profits: for calls bought at 3 now worth 5, sell one third to one half and let the rest run (p. 97).
- Four tactics when the stock has run (example: bought Oct 50 at 3 with stock 48; stock now 58, Oct 50 = 9, Oct 60 = 3):
  1. **Liquidate**: take 6 points. Best if the stock falls back below 50; worst if it keeps rising (above 63 every other
     tactic beats it).
  2. **Roll up**: sell the 50 at 9, keep the original 3, buy two Oct 60s at 3. Zero risk left. Best on a big further rise;
     worst between about 53 and 63.
  3. **Spread**: keep the 50, sell the Oct 60 at 3 (bull spread at zero cost). Worth 0 to 10 points. Best if the stock stays
     roughly where it is; **never the worst of the four** at any expiry price.
  4. **Do nothing**: the only tactic that can still lose the original 3; best on a moderate further rise.
  Expiry results from Table 3-3 (roll up / do nothing / spread / liquidate, $): at 50 or below 0 / -300 / 0 / +600;
  53: 0 / 0 / +300 / +600; 56: 0 / +300 / +600 / +600; 60: 0 / +700 / +1,000 / +600; 63: +600 / +1,000 / +1,000 / +600;
  67: +1,400 / +1,400 / +1,000 / +600; 70: +2,000 / +1,700 / +1,000 / +600. (The table is garbled; these values are
  rebuilt from the prices and checked against the legible cells.)
- Counter-view he gives himself (p. 101): every partial sale, roll-up or spread is a bearish act on a bullish position;
  in a strong trend the best result comes from doing nothing with a trailing stop, for example the **20-day moving average
  of the underlying**. Partial profits suit a choppy market.

Defensive spreads for a losing call (pp. 101-107):
- **Roll down into a bull spread**: sell 2 of the calls held, buy 1 call at the next lower strike, for about even money.
  Example: bought Oct 35 at 3; stock 32; Oct 35 = 1.50, Oct 30 = 3. New position long 30 / short 35 at total cost 3.
  Break-even falls from 38 to 33; maximum profit is now 2 points at 35 or higher; total loss only below 30; better than the
  original for any expiry price between 30 and 40 (pp. 102-105, Table 3-5). If the roll costs a 1-point debit (Oct 30 = 4):
  break-even 34, risk 4, maximum profit 1 (p. 105). He prefers this to averaging down (averaging down costs 1.50 and still
  needs over 37).
- Calendar defence: sell a nearer call at the same strike against the long call. "Not as attractive"; a quick rally can leave
  a loss on both legs (pp. 106-107).
- Spreads need a margin account with minimum equity, "generally $2,000" (pp. 99, 107). Dated broker rule; the spread itself
  is defined-risk.
- Exercising a call rarely pays versus selling it (p. 97).

### Chapter 4 - Other call buying strategies (pp. 108-122) **[STOCK - short stock on margin]**
Both strategies pair long calls with a short sale of the stock. McMillan says they are often less effective than the put
versions and would not normally be used where listed puts exist (pp. 108, 121); the word "outmoded" is used of the
reverse hedge only (p. 113). *For SPY / SPX the defined-risk forms are simply: buy a put (for the protected short sale) and
buy a straddle or strangle (for the reverse hedge).*

**Protected short sale (synthetic put)**: short 100 shares + long 1 call.
- Maximum risk = strike of the call + call price - stock price (p. 110). Example: short at 40, buy July 40 call at 3: risk 3,
  break-even 37, beats a plain short sale above 43 (pp. 108-110).
- Which call: at the money or only slightly out of the money. A deep in-the-money call gives "too much protection" (short
  at 40 with a 35 call at 5.50 needs a fall below 34.50); a deep out-of-the-money call is only disaster insurance (p. 110).
- Follow-up: on a quick drop the short may be covered and the call kept; never sell the call for a profit after a rise and
  stay short unprotected (pp. 112-113).
- Margin (dated, pp. 111-112): lower of 10% of strike + out-of-the-money amount, or 30% of stock value. Portfolio margin
  needs an account of $100,000 or more.

**Synthetic straddle (reverse hedge)**: short 100 shares + long 2 calls. Profits on a large move either way.
- Maximum risk = strike + 2 x call price - stock price, taken only if the stock is exactly at the strike at expiry.
  Upside break-even = strike + maximum risk; downside break-even = strike - maximum risk (p. 115).
  Example: stock 40, two July 40 calls at 3: risk 6, break-evens 34 and 46 (pp. 113-115).
- Any ratio (p. 119): maximum risk = (strike - stock price) x round lots short + number of calls x call price;
  upside break-even = strike + risk / (calls - round lots short); downside break-even = strike - risk / round lots short.
  Examples: 3 calls vs 100 short: risk 9, break-evens 31 and 44.50; 3 calls vs 200 short: 35.50 and 49.
  Stock 38, July 40 call at 2, 3:1 ratio: risk 8, break-evens 32 and 44 (pp. 119-120).
- Two-strike version ("synthetic strangle"): stock 37.50, short 100, long July 35 call at 4 and July 40 call at 2: maximum
  loss 3.50 anywhere from 35 to 40 (pp. 120-121). Use only when the stock sits midway between strikes.
- Selection (p. 116): volatile stock; calls cheap relative to that volatility; no chart support or resistance inside the loss
  zone, or a trading range wider than the loss zone. He admits that stocks in general "do not move very far" in 3 or 6
  months and that this is no "sure money-maker" (p. 115). Loss is "generally around 20 to 30%" of the investment (p. 121).
- Follow-up (pp. 116-118): none is needed and doing nothing "is often the best". "Trading against the straddle" (taking the
  profit on one side after a move and hoping for a swing back) caps the rare big wins that pay for the strategy; he advises
  against it unless one is "an extremely adept trader".
- **Tested here:** buying same-day straddles on SPY lost at every hour. McMillan's version is a 3-6 month position on a
  volatile stock chosen for cheap options; his own caveat (stocks usually do not move far enough) is the reason ours failed.

### Chapter 5 - Naked call writing (pp. 123-134) **[MARGIN]**
*Not available to the owner. Nearest defined-risk form: the call bear (credit) spread of Chapter 8.*
- Claim (p. 123): it is not true that most options expire worthless; studies by McMillan Analysis Corp. "in both bull and
  bear months" found about 65-70% of all options had some value (at least half a point) at expiry. Evidence: the author's
  own unpublished study, no dates or sample given.
- Professionals do not mostly sell naked options; they hedge (p. 123).
- Structure: sell a call with no stock. Profit limited to the premium; loss unlimited in theory. Example: stock 50, July 50
  call sold at 5: break-even 55. It loses only if the stock rises by more than the time value sold (p. 124).
- Margin (dated, p. 126): 20% of stock price + premium - out-of-the-money amount, minimum 10% of stock price; marked
  to market daily.
- Rules (pp. 127-129): set aside collateral as if the stock were already at the strike (20% of the highest naked strike),
  so that the market, not a margin call, forces the exit; write out-of-the-money options; someone must watch
  the position at all times; sell only options whose **implied volatility is extremely high**; **cover any naked option that
  becomes in the money**. He says gaps are common in stocks and "almost nonexistent in indices", so index options are "the
  options of choice" for naked writing (p. 128). *My note: indices do gap overnight; the remark is relative to single stocks.*
- Deep out-of-the-money naked calls: high chance of a small profit, but one or two losses of only a couple of points each
  can erase many periods of profit (p. 129); the summary calls it "a poor strategy" (p. 134).
- Deep in-the-money naked call as a substitute for a short sale: write the longest expiry so some time premium remains and
  assignment is unlikely (pp. 130-131).
- Follow-up (p. 131): stop out when the stock reaches the strike, or at the expiry break-even price. Take profits when
  little is left: annualised return = call price / (0.20 x strike x fraction of year left). Example: call at 0.05, strike
  50, one month left = 6% a year, so cover and redeploy.
- **Rolling for credits is a Martingale and must be avoided** (pp. 132-133): 5 calls become 8 then 15, collateral grows from
  $5,000 to $21,000, all to win $3,800.
- "Time value premium is a misnomer" again (p. 134): a seller can be hurt by a price move or a jump in implied volatility
  long before decay helps.

### Chapter 6 - Ratio call writing (pp. 135-156) **[STOCK + MARGIN]**
Structure: own 100 shares, sell 2 calls (or another ratio). A "roof" shaped payoff: profit near the strike, unlimited loss
above, large loss below. McMillan notes it is the reverse of the Chapter 4 reverse hedge (p. 143).
*Not available to the owner. Nearest defined-risk forms: the long call butterfly (Chapter 10) or an iron butterfly /
iron condor (Chapter 23, outside this part). **Tested here:** selling a same-day $2 iron butterfly on SPY was negative to
break-even after the spread; the next-day version lost $13 a butterfly after costs with 0 of 12 months positive.*

Formulas:
- 2:1 write (p. 140): points of maximum profit = strike - stock price + 2 x call price; downside break-even = strike - that
  (= stock price - 2 x call price); upside break-even = strike + that. Example: stock 49, two Oct 50 calls at 6:
  maximum 13 at 50, break-evens 37 and 63.
- Any ratio (p. 142): maximum profit = (strike - stock price) x round lots owned + calls written x call price;
  downside break-even = strike - maximum profit / round lots; upside break-even = strike + maximum profit / (calls - round
  lots). 3:1 gives 31 and 59.50; 3 calls vs 200 shares gives 40 and 70.
- **Neutral ratio = 1 / delta of the written call** (p. 142). Delta .60 gives 5 calls to 300 shares; often about right for
  an at-the-money call (break-evens 39 and 66.50).
- Variable ratio write / "trapezoidal hedge" (own 100, sell 1 in-the-money and 1 out-of-the-money call; pp. 143-146):
  points of maximum profit = total premiums + lower strike - stock price; break-evens = lower strike - that, higher strike
  + that. Example: stock 65, Oct 60 at 8, Oct 70 at 3: maximum 6 anywhere from 60 to 70, break-evens 54 and 76.
- Equivalent stock position (p. 150): **ESP = option quantity x delta x shares per option**. Example: 10 calls of delta .45
  = 450 shares. Use it to reduce any position to one number.
- Delta adjustments (p. 150): calls to sell = round lots held / delta of the call; round lots to buy = current delta x short
  calls - round lots held (negative means sell).

Selection (pp. 140-141): the next strike above and the next strike below must both lie inside the profit range; the range
should be wide relative to the stock's volatility; volatile stocks are the best candidates; chart support and resistance
inside the range help. Plan collateral for the stock at the upside break-even ($3,910 in the example, not the $2,730
initial requirement, pp. 139-140).

Argument and its limits: the payoff peaks where a stock is most likely to finish (Figure 6-2, p. 138), so held to expiry it
profits "in a large majority of cases" (p. 143). No data are given. He then concedes that adjustments forced before expiry
often destroy the profit range, so that the ratio write becomes less attractive and the reverse hedge more so
(p. 143).

Follow-up (pp. 146-155):
1. Roll at the strikes. Stock 49 -> 40: buy back the two Oct 50s at 1, sell two Oct 40s at 4; new range 31-49. Stock 49 -> 60:
   buy back at 11, sell two Oct 60s at 6; new range 47-73 (p. 147). Rolling at a strike buys back intrinsic value and sells
   the most time value (p. 148). Worst case is having to roll right after entry. On a straight-line run cut the ratio
   toward 1:1 (pp. 148-149).
2. Adjust by delta (formulas above), allowing a few points of movement between adjustments (p. 149).
3. Stop orders on the stock: buy stop for another 100 shares at 57 turns it into a covered write (break-even 47); sell stop
   at 41 turns it into a naked write (break-even 52). Place both stops at entry, cancel the other when one fills, close out
   if the stock whipsaws back through the strike (pp. 152-153). Stops can be set as far out as a 5% annual return allows
   (p. 154).
4. "Telescoping": as profit builds, pull the action points in. With the stock at 51 and the calls at 3, $800 of the $1,300
   maximum is in hand, so the action points become 45 and 55 (pp. 154-155). (The page calls the original range "39 to 61",
   which conflicts with the 37-63 computed earlier; a slip in the book or the scan.)

Delta-neutral trading (pp. 155-156): neutrality "lasts for about a nanosecond". It is not an easy way to make money without
predicting direction: either accept price risk as the stock moves or keep adjusting (too costly for the public). Common
novice error: selling options "neutrally" (for example a naked straddle) and being ruined by one sizeable move.

### Chapter 7 - Bull spreads using call options (pp. 157-172) **[OK - debit spread]**
Definitions (pp. 157-160): vertical spread = same expiry, different strikes; horizontal (calendar) = same strike, different
expiries; diagonal = both differ. A spread is a debit or a credit. The short call counts as covered only if the long call
expires at the same time or later.

Execution (pp. 158-159):
- Price a spread from bid and ask, never from last sales. Example: Oct 30 call 3.90 bid / 4.10 ask, Oct 35 call 1.95 / 2.00:
  the market debit is 2.15, not the 2.00 the last sales suggest. Try a limit inside (2.10).
- Enter as one spread order; do not "leg" in. For back-tests on closing prices, screen for liquid options.
- "Spread at least 5 options at a time" to dilute commissions (p. 162). Dated; margin-account minimum "normally $2,000"
  (p. 158) is also a dated broker rule.

Structure and formulas (pp. 160-162): buy the lower-strike call, sell the higher-strike call, same expiry. Always a debit.
- Break-even = lower strike + net debit.
- Maximum profit = higher strike - lower strike - net debit, at or above the higher strike at expiry.
- Maximum loss = net debit, at or below the lower strike.
- Example: stock 32, Oct 30 at 3, Oct 35 at 1: debit 2, break-even 32, maximum profit 3, maximum loss 2. It beats the outright
  30 call in dollars as long as the stock is not above 36 at expiry (pp. 160-161).

Degrees of aggressiveness (pp. 162-163):
- Aggressive (most common): stock near the lower strike, well below the higher strike; low cost, large percentage return.
- Extremely aggressive: both calls out of the money. "Deceptive"; a 100% loss is possible even on a moderate rise. Only "a
  very small percentage of one's speculative funds".
- Least aggressive: both calls in the money. Example: stock 37, Oct 30 at 7, Oct 35 at 4: debit 3, maximum profit 2, earned
  unless the stock falls below 35; a total loss needs a 7-point fall.

Ranking (pp. 163-164): never rank by maximum profit at expiry (that favours far out-of-the-money spreads). Quick screen:
assume the stock can rise by expiry by **twice the time value premium of the at-the-money call**, and drop spreads whose
maximum-profit price is further away than that. He calls this "not completely correct" but usable; the proper way uses
volatility and expected return (Chapter 28).

**Spread or outright call? (pp. 164-166) - the key passage for the owner**
- A spread needs time to widen. Bull spreads "are not for traders" unless the options are very short-term; for a
  short-term upward move he says buying the call outright is generally better (p. 164).
- Example (p. 165): stock jumps 32 -> 35 in a day. The 30 call goes 3 -> about 5.50 (+2.50); the 35 call 1 -> about 2.50; the
  spread is worth 3, a gain of only 1. If the stock only reaches 35 at expiry the spread makes 3 and the call makes 2.
- Table 7-2 (p. 166; garbled, rebuilt from the text): the bull spread is better if the stock declines or stays flat at any
  horizon (fewer dollars lost) and for a moderate advance held to expiry; the outright call is better for a moderate advance
  within 1 week or 1 month and for a substantial advance at every horizon.
- A wider distance between the strikes lets the spread respond more to a quick rise (p. 165).
- Bull spreads are a common response to expensive options, but should not be used just because premiums are high, since
  much upside is given away (p. 164).
- **Matches our tests:** on the multi-day SPY dip-buy, spreads earned less than the single call; on same-day signals narrow
  debit spreads were worse than the single option.

Follow-up (pp. 166-167):
- None is required. Close if the short call loses its time value (assignment risk; SPY only, not SPX). Close early to cut
  a loss if the stock falls.
- Expect to collect slightly less than the full width at expiry because of bid / ask: ask for 4.80 or 4.90 on a 5-point
  spread (p. 166).
- If the stock falls, the short call may be bought back when it is nearly worthless (1/16 or 1/8 in the old fractions) and
  the long call kept. Never leg out the other way (sell the long call after a rise and stay short) (p. 167).
- A bull spread that has not widened after a quick rise can only be locked in by buying the matching put bear spread
  (a box; Chapter 23) (p. 167).

Other uses (pp. 167-172):
- Repair of a losing stock position **[STOCK]**: own 100 at 48, stock now 42; buy 1 Oct 40 call at 4, sell 2 Oct 45 calls at
  2 each (no cost). Break-even falls from 48 to 44, maximum profit 2 points at 45 or above; better than the stock alone
  between 40 and 50; same below 40 (pp. 168-169).
- Covered-write substitute **[OK]**: buy a deep in-the-money call with no time premium and sell a nearer-the-money call.
  Example: stock 49, buy April 35 call at 14, sell April 50 call at 3: investment $1,100 against $4,600 for the covered
  write, same maximum profit ($400) and same break-even (46), maximum loss $1,100; keep the rest of the cash in
  interest-bearing paper (pp. 170-172). Warning: a moderate decline can wipe out the whole spread, so do not put all
  funds in it (p. 171). *This is the defined-risk covered write the owner can use.*

### Chapter 8 - Bear spreads using call options (pp. 173-177) **[OK - credit spread, defined risk, needs spread margin]**
Structure: sell the lower-strike call, buy the higher-strike call, same expiry. Always a credit.
- Maximum profit = net credit (stock at or below the lower strike at expiry).
- Break-even = lower strike + credit.
- Maximum risk = collateral required = difference in strikes - credit (+ commissions) (p. 175).
- Example: stock 32, sell Oct 30 at 3, buy Oct 35 at 1: credit 2, break-even 32, maximum loss 3 above 35.

Selection (p. 176):
- Large-credit spread (stock well above the lower strike): aggressive; needs a big fall. It sells intrinsic value and buys
  time value, the opposite of his basic philosophy, "**sell time value and buy intrinsic value**"; "not
  an optimum strategy" and exposed to early assignment (pp. 176-177).
- Small-credit spread (stock below the lower strike): high chance of a small profit. Example: sell Oct 30 at 1.50, buy Oct
  35 at .50, credit 1 (the page gives the stock as 25 and then 29; one is a misprint).
- His general verdict: the best bear spreads are those opened with the stock "closer to the lower striking price" (p. 176).
- Like the bull spread it does not collapse at once after a fall. For a quick fall use a deep in-the-money short call with
  an out-of-the-money long call as "disaster insurance" (p. 177).
- He adds that bearish spreads are usually better built with puts (pp. 173, 177; Part III).

Follow-up (p. 177): close the spread whenever the short call is in the money with no time premium left, however much time
remains (assignment risk; applies to SPY, not to European-style SPX).
*My note: this is the "credit spread" tested on the SPY dip-buy days (as its put mirror); it earned less than the long call.*

### Chapter 9 - Calendar spreads (pp. 178-186) **[OK - debit spread; risk = debit only while both legs are held]**
Structure: sell a nearer-expiry call, buy a later-expiry call, same strike. Idea: the near option loses time value faster.
- Risk is limited to the debit, because two calls at one strike cannot be worth less than zero as a spread (p. 179).
  This holds only if the spread is closed by the near expiry and never legged.
- Example (pp. 178-180): stock 50; April 50 call 5, July 50 call 8, October 50 call 10. Sell April, buy July: debit 3. If
  the stock is still 50 at April expiry the July call is worth about 5: profit 2.
- Estimated results at April expiry (Table 9-1, rebuilt and arithmetic-checked): stock 40 -> -250; 45 -> -50; 48 -> +100;
  50 -> +200; 52 -> +100; 55 -> 0; 60 -> -250. Profit range about 46 to 55. The full $300 is lost only well beyond 40 or 60.
  A call calendar has a slight bullish bias (a put calendar a bearish one) (p. 179).
- **Timing rule: open a neutral calendar 8 to 12 weeks before the near option expires**; under 8 weeks the near option's
  decay speeds up relative to the longer one (pp. 180-181).
- Volatility (p. 181): the spread widens when implied volatility rises and shrinks when it falls. So a calendar wants a
  quiet price but not falling implied volatility. Calendars on a volatile stock look attractive but mislead twice: the
  stock is more likely to leave the profit zone, and if it does settle down the fall in volatility can cost more than
  decay earns.

Neutral calendar follow-up (pp. 181-183):
- Intend to close by the near expiry. Ideal: stock just below the strike so the short call expires worthless. Most traders
  close both legs near the close on expiry day rather than hold the long call over the weekend.
- Close if the short call trades at parity (assignment).
- Early break down or up: the "easiest and most conservative" action is to do nothing; the debit stays the maximum loss
  and a reversal can still help. Do not sell the long call and stay short (naked), and do not cover the short call and
  ride the long one on a breakout ("extremely aggressive and illogical for the neutral strategist").
- If the short call expires worthless with the stock a little below the strike: sell part of the long position to recover
  the cost and hold the rest (p. 182).
- With two weeks left and the stock near the strike, set mental stop-out points and close quickly if the stock moves
  away (p. 183).

**Bullish calendar** (pp. 183-185): same construction with the stock below the strike (out-of-the-money calls).
- Example: stock 45, sell April 50 at 1, buy July 50 at 1.50: debit .50. Needs two things: the near call expires worthless,
  then the stock rallies above the strike before the far expiry. A move to 52 makes the July call worth at least 2 on a cost
  of .50. "A small probability of making a large profit"; the usual loss is 100% of a small debit.
- Entry criteria (p. 184): (1) the underlying must be volatile enough to reach the strike in the time allowed; (2) use a
  strike **no more than one strike above** the current price; (3) only a small share of trading capital.
- Follow-up: never leg out or cover the short call at a loss. The only early action is to close the whole spread at a
  profit if it widens (example: stock reaches 50 with a month left, April 1.50, July 3: spread 1.50, gain 1) (p. 185).

Choice of expiries (pp. 185-186): near / middle is the usual pair. Near / far costs more but lets a second near call be sold
after the first expires, sometimes for a total credit. Middle / far is "generally an inferior approach".
*Not tested here. With daily SPY / SPX expiries the "near" leg can be days, not months; his 8-12 week rule is from the
quarterly cycle and does not transfer directly.*

### Chapter 10 - The butterfly spread (pp. 187-196) **[OK - debit spread, defined risk]**
Structure (calls): buy 1 call at the lowest strike, sell 2 at the middle strike, buy 1 at the highest strike. It is a bull
spread plus a bear spread. Neutral outlook: the stock is expected to finish near the middle strike.
- Formulas, equal spacing and same expiry (p. 188): net investment = net debit; maximum profit = distance between strikes -
  net debit (at the middle strike); downside break-even = lowest strike + debit; upside break-even = highest strike - debit;
  maximum loss = debit, at or beyond either outer strike.
- Example (pp. 187-189): stock 60; July 50 call 12, July 60 call 6, July 70 call 3. Debit 3, maximum profit 7 at 60,
  profit range 53 to 67. "Profits of nearly 133%" of the debit against a 100% loss (133% is what the page prints; 7 on a
  3 debit is 233%); he calls this attractive but warns that
  up to eight commissions are paid and that a 3 debit on 10-wide strikes may not be available (p. 190).
- Since 2000 the margin is just the debit (p. 188).

Selection (pp. 190-193):
- Low debit and stock at the middle strike cannot both be had. The cheapest butterflies sit away from the price and are
  directional bets. Example: stock 70, strikes 50 / 60 / 70 at 20 / 12 / 5: debit 1, maximum profit 9 at 60, needs a fall.
- A neutral butterfly costs more but "would theoretically have a better chance of making money" because unchanged is "the
  most probable occurrence" (p. 191). No data given.
- Best on expensive and / or volatile stocks with strikes 10 or 20 points apart, so the maximum profit outweighs costs.
  Strikes 5 points apart on low-priced stocks are a disadvantage unless the debit is "extremely small" (p. 191).
- Check the bid and ask of all three options; closing prices mislead (pp. 191-192).
- Unequal strikes (45 / 50 / 60; stock 50; calls 7 / 5 / 2): the plain 1-2-1 gives a 1 credit but 4 points of risk above 60.
  To rebalance buy 2 x 45, sell 3 x 50, buy 1 x 60: debit 1, loss 1 below 45 or above 60. Margin is then charged spread by
  spread ($1,100 for a $100 risk) (pp. 192-193).

Follow-up (pp. 193-195):
- Usually nothing. Close if the middle-strike call trades at parity (assignment; SPY only). Take the profit early if the
  stock is near the middle strike after some time and looks about to move.
- The one acceptable way to leg out: after a large move, close the half that is near its maximum profit.
  - Stock falls 60 -> 45 (calls now 2 / 1 / .50): buy back the bear spread (short 60, long 70) for .50. Left with the 50 / 60
    bull spread at a total cost of 3.50: break-even 53.50, maximum profit 6.50 anywhere above 60. Risk rose by only .50.
  - Stock rises 60 -> 75 (calls 25.50 / 16 / 7): close the bull spread for 9.50. Left with the 60 / 70 bear spread at a net
    credit of 6.50: maximum profit 6.50 below 60, maximum risk 3.50 above 70.
- **Tested here:** this payoff is the same as a sold iron butterfly. Same-day $2 iron butterflies on SPY were negative to
  break-even after the spread; the late-day version failed on SPX quotes; the next-day version lost $13 a butterfly after
  costs (0 of 12 months positive). McMillan's own warnings (costs of four legs, narrow strikes) point the same way. His
  favourable case is wide strikes and months to expiry, which is untested here.

### Chapter 11 - Ratio call spreads (pp. 197-208) **[MARGIN - contains naked calls]**
Structure: buy calls at a lower strike, sell more calls at a higher strike (2:1 is usual). Small or no downside risk,
unlimited upside risk. *Not available to the owner. Nearest defined-risk forms: the 1:1 bull spread (Chapter 7), or add
one more long call above to cap it, which makes a butterfly (Chapter 10).*
- Example (pp. 197-198): stock 44; buy 1 April 40 call at 5, sell 2 April 45 calls at 3: credit 1. Below 40 the result is
  +1; maximum profit 6 at 45; upside break-even 51.
- 2:1 formulas (p. 198): points of maximum profit = initial credit + difference between strikes (or difference - initial
  debit); upside break-even = higher strike + points of maximum profit.
- Any ratio (p. 203): maximum profit = net credit + number of long calls x difference in strikes (or - net debit);
  upside break-even = higher strike + maximum profit / number of naked calls.
- Ratios compared (Table 11-3, p. 202; same prices): 3:2 (buy 2, sell 3) 1 debit, break-evens 40.50 and 54, maximum 9;
  2:1 1 credit, upside break-even 51, maximum 6; 3:1 4 credit, upside break-even 49.50, maximum 9. More than 4:1 is uncommon.
- Margin (dated, p. 199): naked-call requirement less the credit ($980 in the example); allow for the stock at the upside
  break-even ($1,520).
- Three philosophies (pp. 200-204): (1) a cheaper ratio write, buying a deep in-the-money call at parity (stock 50, buy
  July 40 at 11, sell 2 July 50 at 5: range 41-59, maximum 9, downside risk 1 point, $1,600 against $3,000 for the ratio
  write, Table 11-2); (2) credits only, with the stock below the short strike, so no downside risk; (3) the "delta spread":
  **neutral ratio = delta of the long call / delta of the short call** (.80 / .50 = 1.6, so 16:10).
- Delta-spread screens (p. 204): ratio no larger than 4:1; do not sell options priced under .50; reject if the neutral
  ratio is under 1.2:1; pay no more than 1 point of debit per long option.
- Upside follow-up (pp. 204-206): do not roll up; buy more long calls to bring the ratio down toward 1:1 (a bull spread).
  Break-even price for those extra calls = (number of short calls x difference in strikes - total debit to date) /
  number of naked calls. Example: (2 x 5 + 1) / 1 = 11. In a 10:5 spread, buying 2 at 8 lets the last 3 wait until 13.
- Delta follow-up (pp. 206-207): stock 44 -> 47, deltas .90 and .65, neutral ratio 1.38; a 10 x 16 spread is short 140
  shares of ESP; buy two April 40s.
- Take profits when time has passed and the stock is near the short strike, or sits between the strikes near expiry
  (pp. 207-208).
- His verdict (p. 208): "one of the more attractive forms of spreading" because it buys mostly intrinsic value and sells
  mostly time value, with "a large probability of making a limited profit". No data given; the claim rests on the same
  bell-curve picture as Chapter 6.

### Chapter 12 (opening only, pp. 209-210)
My range ended inside the first page of Chapter 12 (ratio calendar spread: sell 2 near calls, buy 1 far call, **[MARGIN]**).
It is left to the notes for the next part.

## Formulas and rules of thumb

| Item | Formula / rule | Page |
|---|---|---|
| Time value of an in-the-money call | call price + strike - stock price | 8 |
| Decay | Not linear; fastest in the last weeks; rate related to the square root of time left | 13-14 |
| Delta | Price change of the call per 1-point move; about 1 deep in the money, .50-.60 at the money, about 0 far out | 89 |
| Delta and holding period | The shorter the holding period, the higher the delta: day trade = underlying or delta .90+; 1-2 weeks = in the money, delta above .80; weeks to months = at the money; long term = slightly out of the money or long-dated | 91-93 |
| Call-buying budget | At most 15% of risk capital | 86 |
| Holding period assumed for call buying | 30-90 days; rank calls on a 30 / 60 / 90 day horizon, not at expiry | 88, 94-95 |
| Call ranking | Move each underlying by its own volatility; aggressive list = % gain on the up move; conservative list = % gain / % loss | 95 |
| Mispricing | Usually only 10-20 cents; not a reason to buy | 96 |
| Partial profit on calls | Sell 1/3 to 1/2 after a rise such as 3 -> 5 | 97 |
| Trailing stop for a winning call | 20-day moving average of the underlying (example given) | 101 |
| Roll a losing call down | Sell 2 of the calls held, buy 1 at the next lower strike, near even money; new break-even = lower strike + total debit paid | 102-105 |
| Covered write (STOCK) | Max profit = strike - stock cost + premium; break-even = stock cost - premium | 33-35 |
| Covered write screens (STOCK) | Return if unchanged at least 1% a month (1.5-2% when premiums are rich); protection at least 10% or call about 5% in the money | 51-53 |
| Roll forward test (STOCK) | Compare time premium earned per day, net of commissions, in the near and the far call | 74-75 |
| Rolling up (STOCK) | Break-even rises by the debit paid; do not roll up unless a 10% pullback can be withstood | 69-70 |
| Convertible premium limit (STOCK) | Avoid a conversion premium over 15% | 80 |
| Protected short sale (STOCK) | Max risk = call strike + call price - stock price | 110 |
| Reverse hedge 2:1 (STOCK) | Max risk = strike + 2 x call - stock price; break-evens = strike +/- max risk | 115 |
| Reverse hedge, any ratio (STOCK) | Risk = (strike - stock) x lots short + calls x call price; up b/e = strike + risk / (calls - lots short); down b/e = strike - risk / lots short | 119 |
| Options with value at expiry | 65-70% worth at least 1/2 point (author's own study) | 123 |
| Naked call margin (MARGIN, dated) | 20% of stock + premium - out-of-the-money amount; minimum 10% of stock | 126 |
| Naked collateral rule (MARGIN) | Reserve 20% of the highest naked strike, as if the stock were already there | 128 |
| Remaining return on a short option (MARGIN) | option price / (0.20 x strike x years left); 6% a year was too little in his example | 131 |
| Ratio write 2:1 (STOCK + MARGIN) | Max profit points = strike - stock + 2 x call; break-evens = strike +/- that | 140 |
| Ratio write, any ratio | Max profit = (strike - stock) x lots + calls x call price; down b/e = strike - profit / lots; up b/e = strike + profit / (calls - lots) | 142 |
| Neutral ratio (write) | 1 / delta of the written call (delta .60 -> 5:3) | 142 |
| Variable ratio write | Max profit points = total premiums + lower strike - stock; b/e = lower strike - that, higher strike + that | 145 |
| Equivalent stock position | ESP = option quantity x delta x shares per option | 150 |
| Spread pricing | Buy at the ask, sell at the bid: quote 3.90 / 4.10 and 1.95 / 2.00 gives a 2.15 debit, not 2.00 | 159 |
| Bull call spread | Break-even = lower strike + debit; max profit = strike difference - debit; max loss = debit | 162 |
| Bull spread screen | Assume the stock can rise by twice the at-the-money call's time value by expiry | 164 |
| Closing a full-value spread | Expect 4.80-4.90 on a 5-point spread | 166 |
| Bear call spread | Max profit = credit; break-even = lower strike + credit; risk = strike difference - credit | 175 |
| Core philosophy | "Sell time value and buy intrinsic value" | 176 |
| Calendar spread | Risk = debit; open 8-12 weeks before the near expiry; gains from rising implied volatility | 179-181 |
| Bullish calendar | Strike no more than one strike above the price; volatile underlying; small share of capital | 184 |
| Butterfly (equal spacing) | Max profit = strike spacing - debit; break-evens = lowest strike + debit, highest strike - debit; risk = debit | 188 |
| Ratio call spread 2:1 (MARGIN) | Max profit points = credit + strike difference; up b/e = higher strike + that | 198 |
| Ratio call spread, any ratio | Max profit = credit + long calls x strike difference; up b/e = higher strike + profit / naked calls | 203 |
| Delta spread ratio | delta of long call / delta of short call; keep between 1.2:1 and 4:1; debit at most 1 point per long call | 203-204 |
| Ratio spread upside repair | Break-even price of extra long calls = (short calls x strike difference - debit to date) / naked calls | 205 |

## Strategy cards

| Name | Structure | When the author uses it | Risk (defined? needs margin?) | Adjustments / exit | Page |
|---|---|---|---|---|---|
| Call purchase | Long 1 call | Bullish with a timing view; delta chosen by holding period | Defined (premium). No margin. **OK** | Cut on a chart break of the underlying; partial profits; four tactics for winners; roll down into a bull spread | 85-107 |
| Call rolled up | Sell winning call, bank the cost, buy more calls at a higher strike | After a run, expecting much more | Defined (profit only at risk). **OK** | None | 99 |
| Call turned into bull spread (winner) | Keep the call, sell a higher-strike call for about the original cost | After a run, expecting little more | Defined, zero cost. **OK** | Hold to expiry; never the worst of the four tactics | 99-101 |
| Call rolled down (loser) | Sell 2 calls held, buy 1 lower strike at about even money | Losing call, mild rebound expected | Defined, about the original debit. **OK** | Hold to expiry | 101-106 |
| Covered call write | Long 100 shares, short 1 call | Neutral to mildly bullish; income | Stock downside less premium; **STOCK**. Defined-risk form: in-the-money bull call spread (pp. 170-172) or bull put spread | Roll down, roll forward, roll up (10% rule), let it be called | 33-84 |
| Incremental return write | Write part of holding, roll up for credits adding calls | Large holder with a target sale price | **STOCK** | Roll only for credits | 81-83 |
| Protected short sale | Short 100 shares, long 1 call | Bearish, wants a capped loss | Defined but **STOCK (short) + margin**. Defined-risk form: long put | Cover the short on a quick drop; never drop the call after a rise | 108-113 |
| Reverse hedge (synthetic straddle) | Short 100 shares, long 2 calls (or two strikes) | Expects a large move either way; cheap calls on a volatile stock | Defined (20-30% of investment) but **STOCK (short) + margin**. Defined-risk form: long straddle / strangle | Best left alone; "trading against the straddle" discouraged | 113-122 |
| Naked call write | Short 1 call | Collateral-financed income, or a short-sale substitute (deep in the money) | Unlimited; **MARGIN**. Defined-risk form: bear call spread | Cover when the stock reaches the strike or break-even; cover when little premium is left; never roll for credits | 123-134 |
| Ratio call write | Long 100 shares, short 2 calls | Neutral; wants to sell much time value | Two-sided, unlimited above; **STOCK + MARGIN**. Defined-risk form: long butterfly or iron butterfly | Roll at strikes; delta / ESP adjustment; stop orders on the stock; telescope action points | 135-156 |
| Variable ratio write | Long 100 shares, short 1 in-the-money + 1 out-of-the-money call | Neutral with the stock between strikes | As above; **STOCK + MARGIN**. Defined-risk form: long condor or iron condor | As ratio write | 143-146 |
| Bull call spread | Long lower-strike call, short higher-strike call | Moderately bullish, slow rise to expiry; expensive options | Defined (debit). **OK** | None needed; close if short call loses time value; buy back short call when nearly worthless | 157-172 |
| Stock repair | Own 100 shares at a loss; buy 1 call, sell 2 higher calls at no cost | Lower the break-even on a losing stock | **STOCK** | Hold to expiry | 168-170 |
| Covered-write substitute | Long deep in-the-money call, short near-the-money call | Same aim as a covered write with less capital | Defined (debit). **OK** | Roll the short call down as in a covered write | 170-172 |
| Bear call spread | Short lower-strike call, long higher-strike call | Bearish or neutral; best with the stock near the lower strike rather than the higher one (below it = less aggressive form) | Defined (width - credit); spread collateral only. **OK** | Close when the short call has no time value | 173-177 |
| Neutral calendar | Short near call, long far call, same strike at the money | Expects little movement for 8-12 weeks | Defined (debit) if not legged. **OK** | Close at near expiry; do nothing on early breakouts; mental stops late | 178-183 |
| Bullish calendar | Same, strike one step above the price | Cheap, low-probability bet on a later rally | Defined (small debit). **OK** | Never leg out; close early only at a profit | 183-185 |
| Butterfly | Long 1 low, short 2 middle, long 1 high call | Neutral; wants limited risk both sides | Defined (debit). **OK** | Usually none; close the half near full value after a big move | 187-196 |
| Ratio call spread | Long 1 lower call, short 2 (or more) higher calls | Neutral to mildly bullish; buys intrinsic, sells time | Unlimited above; **MARGIN**. Defined-risk form: bull spread or butterfly | Buy extra long calls to cut the ratio; delta adjustment | 197-208 |

## Testable rules for SPY / SPX

| Rule (precise enough to code) | Fits no-margin? | Matches something already tested? | Data needed |
|---|---|---|---|
| Delta by holding period (pp. 91-93): on the multi-day dip-buy signal (hold 1-5 days) buy the shortest expiry that outlives the hold at delta .80-.90, and compare with delta .50-.60 and delta .25 | Yes | Partly. Deep in-the-money ("stock replacement") calls were steadier with lower return per dollar at risk; the delta ladder itself can be re-run | SPY chain bid / ask with deltas at entry and exit |
| Same-day trades: use delta .90+ calls or do not use options (pp. 91-92) | Yes | Yes. No same-day signal gave a usable edge on options; this rule predicts the at-the-money losses and says the spread is the reason | 0DTE SPY / SPX quotes by delta |
| Call vs bull call spread by speed of the move (pp. 164-166): after a signal, compare (a) long call, (b) spread with adjacent strikes, (c) spread with wide strikes, at 1 day, 1 week, 1 month and expiry | Yes | Yes. Spreads earned less than the single call on dip days; narrow same-day debit spreads were worse. Untested parts: wide strikes and hold-to-expiry on slow, moderate rises | SPY chain quotes for several expiries |
| Bull-spread strike screen (p. 164): short strike no further above spot than 2 x the time value of the at-the-money call of that expiry | Yes | No | At-the-money call quote per expiry |
| In-the-money bull call spread as covered-write substitute (pp. 163, 170-172): buy a call with almost no time value, sell the at-the-money call, hold to expiry | Yes | Partly. Its put mirror (credit spread) earned less than the long call on dip days; not tested as a standing income position | SPY chain quotes; assignment and dividend dates for SPY |
| Loser repair (pp. 102-105): when a long call is down about 50% and the next lower strike costs about 2 x the held call, sell 2 / buy 1; compare with holding and with exiting | Yes | No | Intraday or daily chain quotes |
| Winner tactics (pp. 98-101): once the call has about tripled and the next strike's call costs about the original debit, compare liquidate / roll up / sell that call / hold | Yes | No | Chain quotes |
| Trend hold (p. 101): hold a winning call while the underlying closes above its 20-day moving average; exit on the first close below | Yes | No (the dip-buy exits after 1-5 days) | SPY daily bars, chain quotes |
| Partial profit (p. 97): sell one third to one half at +67%, rest on a trailing rule | Yes | No | Chain quotes |
| Mental stop (p. 97): exit a long call when the underlying breaks a defined support (for example the lowest low of the last N days), not on an option-price stop | Yes | No | SPY bars, chain quotes |
| Bear call credit spread (p. 176): open only with spot at or below the short strike (my coding; he says only "closer to the lower" strike than the higher one); close when the short call's time value is under a few cents or spot touches the short strike (pp. 131, 177) | Yes (defined risk) | Partly. Same-day and next-day iron butterflies (two credit spreads) were flat to negative after costs; the "close at the strike" rule is untested | Chain quotes, intraday spot |
| Sell premium only when implied volatility is "extremely high" (p. 129), as a credit spread | Yes as a spread; his version is naked (no) | My note: opposite evidence here on one setup. The long-call dip-buy was best when VIX >= 30, so high VIX favoured the buyer after dips; selling into high volatility in general is untested | VIX or implied volatility rank, chain quotes |
| Neutral butterfly, wide strikes, months to expiry (pp. 187-195): body at spot, debit at most 30% of the wing width (his example: 3 on 10), hold toward expiry, close one half when it reaches about 95% of its value (his example: 9.50 of 10) | Yes | Same-day and next-day versions failed after costs; the multi-week wide version is untested | Chain quotes 30-90 days out |
| Neutral calendar (pp. 179-181): sell the at-the-money option 8-12 weeks out, buy the next expiry, close at near expiry or when spot leaves roughly -8% / +10% of the strike (the 46-55 range on a 50 strike in his example; the width depends on volatility) | Yes (defined while both legs held) | No | Two-expiry chain quotes, implied volatility |
| Bullish calendar (pp. 183-184): strike one step above spot, debit small; hold the long leg after the short expires | Yes | No | Two-expiry chain quotes |
| Long straddle left alone (pp. 113-118): buy when options are cheap against the underlying's volatility, loss zone free of support / resistance, 3-6 months, no adjustment | Yes (as a straddle; his version shorts stock) | 0DTE straddle buying lost at every hour; longer-dated cheap-volatility entries are untested here | Chain quotes, realised and implied volatility |
| Check the claim that 65-70% of options are worth at least 0.50 at expiry (p. 123) | n/a (fact check) | No | Expiry-day settlement values for all listed SPY / SPX series |

## Cautions

- **Evidence is thin in this part.** Every strategy is shown with an invented stock "XYZ" and round prices; the author says
  many examples come from real prices (p. xvi) but none is dated. There are no back-tests. Statements such as stocks
  "do not move very far" in 3 or 6 months (pp. 115, 136), ratio writing profits "in a large majority of cases"
  (p. 143), "unchanged is the most probable occurrence" (p. 191) and the 65-70% expiry statistic (p. 123) are assertions or
  the author's unpublished work. The bell curve in Figure 6-2 (p. 138) is a sketch, not data; the contents list a later
  chapter (38) on how stock prices are really distributed, which should be read before trusting it.
- **Examples ignore the bid / ask spread** except on p. 159. Our own tests found the spread decisive for same-day trades and
  for narrow spreads. Treat every "even money" roll or adjustment in the book as costing two to four crossings.
- **Stock options, not daily-expiry index options.** Strikes in the examples are 5 or 10 points apart on a $30-$60 stock
  (10-20% of the price) and expiries are 3, 6 and 9 months. SPY strikes are $1 apart (well under 1%) and expire daily.
  Rules stated in "strikes" (one strike out of the money, next strike inside the profit range) or in weeks (8-12 weeks,
  30-90 day holds) must be converted to percentages of price, deltas or days before use.
- **Assignment, dividends, exercise.** The early-assignment rules (pp. 18-20, 166, 177, 193) apply to American-style SPY
  options and not to European-style, cash-settled SPX options. SPY options one cent in the money at expiry are exercised
  into shares, which a $5,000 no-margin account cannot carry: close or roll before the close.
- **Dated material:** third-Friday / Saturday expiry and weeklys listed for eight days (pp. 5-6); option symbols; floor
  orders ("market not held", discretion, rotations, pp. 23-29); $5-a-contract commissions and "spread at least 5 options"
  (pp. 41, 162); the $2,000 minimum equity for spreads (pp. 99, 158); all margin formulas (pp. 111, 126, 139, 199) and
  portfolio-margin thresholds (p. 112); position limits (p. 27); prices in eighths and sixteenths (p. 167).
- **Strategies the owner cannot use** (stock position or naked options): covered writing (ch. 2), protected short sale and
  reverse hedge (ch. 4), naked calls (ch. 5), ratio writing (ch. 6), ratio call spreads (ch. 11), stock repair (p. 168). About
  half of these pages. Their defined-risk forms are given in the strategy cards; the selection numbers (1% a month, 10%
  protection) were written for stock positions and should not be carried over unchanged.
- **Where the book disagrees with what was measured here:** the preface's praise of volatility buying (p. xix) and the
  favourable view of neutral premium-selling structures (ch. 6, 10, 11) are not supported by our same-day and next-day SPY /
  SPX tests. The book never discusses same-day options. Where the book agrees with our tests: high delta for short holds,
  outright call rather than a spread for a quick move, the bid / ask spread as the enemy of the day trader, and time decay
  as the call buyer's main cost.
- **Scan quality.** Prose is readable. The formula box on p. 35, Table 3-3, Table 7-2, Table 9-1 and several other tables
  were garbled; values quoted from them were rebuilt from the surrounding text and checked by arithmetic, and are marked
  so. In many places a sentence is missing from the scan (apparently highlighted lines in the source copy, for example on
  pp. 4-5, 36-41, 51, 53-57, 61, 63, 66); where a rule sat in such a gap it is flagged in the chapter notes.
- **My own judgment (not the book's):** for this owner the usable content of pages 3-208 is Chapter 3 (which call to buy
  and how to manage it), the call-versus-spread comparison in Chapter 7, and the bid / ask warning on p. 159. The rest is
  background for understanding payoff shapes.
