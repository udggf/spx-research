# Passarelli, "Trading Option Greeks" (1st ed., Bloomberg Press, 2008) - Part 2 notes

Covers: Chapter 9 (from printed p. 158; p. 157, the chapter's first page, is in part 1) to Chapter 17, printed pages 158-325.
Chapters: 9 Vertical Spreads, 10 Wing Spreads (condors and butterflies), 11 Calendar and Diagonal Spreads,
12 Delta-Neutral Trading: Trading Implied Volatility, 13 Delta-Neutral Trading: Trading Realized Volatility,
14 Studying Volatility Charts, 15 Straddles and Strangles, 16 Complex Spreads, 17 The Trader's Thought Process.
The index starts at printed p. 326 and was not read.
Source: page scans `passarelli_pages/p181.png` onward. Printed page = file number minus 23 up to p186, minus 24 from p188 (p187 is a blank scan).
Page numbers below are the printed ones. All paraphrased. "My view" marks the note-writer's judgment, not the book's.

The index starts at scan p350; the text ends at p349 (printed p. 325).

## Key rules and facts

1. Every vertical spread has one Greek map: long gamma, long vega, negative theta near the long strike; short gamma, short
   vega, positive theta near the short strike; close to pure delta midway. It needs the price at the short strike and time
   to pass (pp. 160-161, 172).
2. Spread against outright option: a fast move favours the single option, holding to expiry favours the spread. AAPL 100 call
   against the 100-110 spread: at expiry +170% against +233%; if the same move comes with 15 days left, +178% against +163%
   (p. 162). This matches the test here: dip-buy calls held 1-5 days beat spreads.
3. Selling the higher strike cuts delta by about 30% but theta and vega by about 60% (p. 160).
4. Once a debit spread has reached its short strike it has become a short-volatility position. Ask "would I put this on now?"
   and take the delta profit unless you now expect the price to sit still (p. 169; rule restated p. 323).
5. A credit call spread and the debit put spread at the same strikes and expiry have the same risk profile (put-call parity;
   likewise a credit put spread and the debit call spread); under Reg T both tie up cash (p. 175).
6. Credit spread after a fast favourable move: buy back the short leg, keep the nearly worthless long leg (p. 165).
7. Butterflies and condors are break-even trades with small vega. UPS: 65-70-75 butterfly for 2.00 makes 3.00 at 70,
   break-evens 67 / 73; the 60-65-75-80 iron condor for 0.65 risks 4.35, break-evens 64.35 / 75.65 (pp. 182-186).
8. Expected move to expiry = (IV / 16) x sqrt(trading days) x price. SPX 1530, IV 12.4%, 35 trading days: about 70 points;
   selling 1460 puts and 1600 calls has about a two-thirds chance (pp. 193-194).
9. A one-standard-deviation iron condor typically risks $4-$5 per $1. At fair value it breaks even; after the bid-ask it is
   "a statistical loser in the long run". Sell it only when you expect realized volatility below implied (pp. 194-195).
   Consistent with the negative same-day and next-day iron butterfly tests here.
10. Iron condor in trouble (stock 90 to 93, loss $300 of a possible $4,200): close it, or buy back the cheap untested short
    (0.07), or close the tested spread, or buy back only the tested short to turn directional. With no opinion on the
    underlying you "shouldn't have a position" (pp. 196-197).
11. A directional butterfly is a cheap bet on a price target but pays only with time: an immediate jump to the target earns
    about 0.30 of a possible 4.15 (pp. 188-190).
12. Candidates for selling wings: range-bound chart, no trend on ADX / MACD, no scheduled event; indexes and ETFs gap less
    (pp. 187, 190-191).
13. Long calendar = short gamma, positive theta, long vega. Buy it with the back month's IV in the lower third of its
    12-month range and no event pending: "Buy low, stay low" (pp. 205, 214).
14. In a term-structure calendar look at each leg's vega. The back leg's vega is about twice the front's, so a back-month IV
    fall half the size of the front-month fall wipes out the gain (pp. 213-214).
15. A directional calendar or diagonal needs the price to arrive at the short strike at the short expiry; a move too fast or
    too far loses (pp. 216-218, 225).
16. Out-of-the-money options have tighter markets than in-the-money ones; choose the out-of-the-money construction (iron
    butterfly over call butterfly, out-of-the-money calendar), and remember costs repeat at every roll (pp. 184, 219).
17. "Rush and crush": IV rises into a known event and collapses after it. Buying a straddle just before the event is "buying
    after the rush and before the crush"; many traders avoid events because vega and gamma pull opposite ways (pp. 236, 275,
    285).
18. Account for every volatility trade by Greek: delta x move; gamma x move^2 / 2; theta x days; vega x IV change
    (pp. 241, 245).
19. Theta sets how early to buy volatility: 14 days x $64 = $896 of decay against $480 saved by buying 4 IV points cheaper
    (p. 246).
20. Long gamma must earn its daily theta from movement. The IV paid is the break-even realized volatility; higher IV buys
    less gamma per dollar of theta (2.80 gamma for 0.50 theta at 25% IV; 1.40 for 0.90 at 50%) (pp. 249-254).
21. Short gamma: every hedge locks in a loss, and one gap ($4 on a $42 stock) undoes a week of theta. "Losses from rising vega
    are temporary"; gamma losses can be "permanent and profound" (pp. 257-259, 301).
22. Implied against realized: a 1-3 point gap can last a long time; a 7-10 point gap cannot last without a reason (p. 273).
    For selling he wants IV above realized "by between 2 and 20 percent" (p. 303, units unclear).
23. Shorter expiry means more gamma and less vega at the money (p. 285). His long-straddle example made money only because of
    one or two high-volatility days around one event; without them "a certain loser" (p. 289). Same-day straddles lost at every hour in the tests here.
24. Limit short-volatility risk by buying wings (iron butterfly / condor), never sell for a dime (a 45-55 strangle at 0.10),
    and buy back short options for 0.05-0.10 rather than carry pin risk (pp. 291, 303).
25. Ratio positions change sign with price: a 1:2 call backspread is long gamma / vega above the short strike and short below,
    and a buy-and-hold backspread is "a very hard way to make money" (pp. 305-309). IV tends to fall on rallies and rise on
    falls (pp. 173, 295, 309). Hope is not a plan: when you are hoping and praying, take the loss (p. 323).

## Chapter notes

### Chapter 9 - Vertical Spreads (pp. 158-177)

Argument: a vertical (buy one option, sell another, same class, same expiry, different strike) cuts the cost, theta and vega
of an outright option in exchange for a capped profit. All four verticals have the same Greek map: long gamma / long vega /
negative theta near the long strike, short gamma / short vega / positive theta near the short strike, close to pure delta in
between. The stock must move to (or sit at) the short strike, and time must pass, for the full profit.

**Bull call spread (debit), pp. 158-162.** Example: AAPL at 99.45, 45 days to June expiry. Buy 100 call 3.70, sell 110 call 0.70,
debit 3.00. At expiry: below 100 lose 3.00; break-even 103; above 110 gain 7.00 (p. 159).
- Greeks at entry (p. 160): call alone delta 0.523, gamma 0.044, theta -0.047, vega 0.141; spread delta 0.358, gamma 0.017,
  theta -0.020, vega 0.054. Spread delta about 30% lower; theta and vega each about 60% lower.
- Spread Greeks as the stock moves (p. 160): at 100: delta +0.368, gamma +0.015, theta -0.018, vega +0.050. At 105 (midway):
  delta +0.391, gamma -0.005, theta 0.000, vega -0.015 (nearly pure delta). At 110 (short strike): delta +0.328, gamma -0.019,
  theta +0.017, vega -0.076.
- Reading (p. 161): midway the two legs cancel theta and vega. At the short strike the position flips to short gamma, short vega,
  positive theta: the holder now wants the stock to sit still. Average delta over the 100 to 110 move is about 0.35.
  The stock has to travel, in the delta's direction, as far as the short strike - true of every vertical.
- Spread against outright call (pp. 161-162): for moves up to the short strike the spread tends to be the better trade; beyond it,
  the call. The more time passes, the better the lower-theta spread. Held to expiry with AAPL at 110: call 3.70 -> 10 (+170%),
  spread 3.00 -> 10 (+233%). If the rally to 110 comes with 15 days left: call worth 10.28 (+178%), spread worth 7.88 (+163%).
  So the spread must be held to (near) expiry to collect the full value; a fast move favours the outright call.

**Bear call spread (credit), pp. 162-166.** Same options sold: sell 100 call 3.70, buy 110 call 0.70, credit 3.00. Max gain 3.00
below 100, break-even 103, max loss 7.00 above 110. Greeks are the bull call spread's with signs reversed (p. 164: at 100
delta -0.368, gamma -0.015, theta +0.018, vega -0.050; at 105 -0.391 / +0.005 / 0.000 / +0.015; at 110 -0.328 / +0.019 /
-0.017 / +0.076).
- Use (p. 164): income trade, "nonbullish" rather than bearish. Sell the nearer-the-money option, buy the further one, profit from
  no movement. At entry the trade sits near its highest-theta point (short strike); it collects about $1.80 a day per spread
  with AAPL near 100. "Sit and wait."
- Early exit rule (p. 165): if the stock falls fast (example: two weeks later AAPL 92, the 100 calls 0.50 bid / 0.55 offered, the
  110 calls 0.05 bid / 0.10 offered), take most of the profit by buying back only the short 100 calls. Leave the long 110 calls
  on: selling them for 0.05 gains little and they pay off if the stock rebounds. He calls keeping the cheap long wing after a
  big favourable move a "win-win".
- The same spread sold with the stock at 110 (both calls in the money) for a 7.00 credit: max gain 7, break-even 107, and the
  seller is now long gamma, long vega, negative theta and needs a fall. Option prices do not change the Greeks (pp. 165-166).

**Bear put spread (debit), pp. 166-169.** Example: XOM at 80.55 after a two-month rally, trader expects a short pullback to 75.
June puts, 40 days. Buy 80 put 1.75, sell 75 put 0.45, debit 1.30. Lose 1.30 above 80; break-even 78.70; max gain 3.70 below 75.
- Greeks at entry (p. 168): 80 put delta -0.445, gamma +0.080, theta -0.018, vega +0.110; spread delta -0.300, gamma +0.041,
  theta -0.006, vega +0.046. Spread delta is two-thirds of the put's, gamma half, theta one-third, vega about 42%.
- As XOM falls (p. 169), spread Greeks at 80 / 79 / 78 / 77 / 76 / 75: delta -0.321 / -0.355 / -0.378 / -0.388 / -0.383 / -0.364;
  gamma 0.037 / 0.029 / 0.017 / 0.003 / -0.012 / -0.026; theta -0.004 / 0.000 / 0.004 / 0.009 / 0.013 / 0.016;
  vega 0.040 / 0.027 / 0.012 / -0.006 / -0.023 / -0.038.
- A one-day $5 drop at an average delta of about -0.36 makes about 1.80 ($180), a 138% gain on 1.30, far short of the 3.70
  maximum. The rest only arrives through time decay, and at 75 the trade has turned into a short-volatility position.
- Decision rule when the trade has moved from one strike to the other (p. 169): re-ask whether you would want this position
  now if you did not already hold it. Take the profit if you were only playing the pullback ("Nobody ever went broke taking a profit"); hold only if
  you now expect the stock to sit at the short strike. If a fast move is expected, the outright put (bigger delta) may be the
  better tool; verticals used as delta plays must factor time in.

**Bull put spread (credit), pp. 169-172.** Sell XOM 80 put 1.75, buy 75 put 0.45, credit 1.30. Max gain 1.30 above 80, break-even
78.70, max loss 3.70 below 75. Greeks are the bear put spread's with signs reversed (p. 171).
- Three uses by stock location (pp. 171-172): (a) stock near 75 (both puts in the money): delta +0.364, positive gamma, negative
  theta - a decaying long-volatility bullish bet that needs a rally; (b) stock near 77: delta +0.388, other Greeks negligible -
  nearly pure leveraged delta for a small move; (c) stock at 80 or above: income trade, theta only 0.004 a day at 40 days but
  speeding up as expiry nears - "selling gamma to earn theta".

**Verticals and volatility, pp. 172-174.**
- Rule: stock at the short strike = net negative vega; stock at the long strike = net positive vega; true for all four (p. 172).
- When a vertical is used for vega, delta is the bigger risk and "can hurt much more than help" (p. 172).
- XOM bull put at 80: gains 0.04 for each 1-point fall in implied volatility (p. 173).
- Bull spreads get a second tailwind: implied volatility tends to fall as stocks rise and rise as they fall, so a bull spread is
  short vega after a rally (helped by falling IV) and long vega after a drop (helped by rising IV). But this is paid for in the
  skew: the lower strikes bought in a bull spread carry higher IV than the higher strikes sold (p. 173).
- Takeover rumour example (pp. 173-174): XYZ at 52, rumoured cash bid at 60. Outright calls are already bid up. Buying the 50-60
  call spread gives positive delta and negligible vega; if a cash deal at 60 is announced the stock pins near 60, IV collapses,
  and the spread is then short vega with positive theta. Hypothetical example.

**Credit and debit spreads are the same thing, pp. 174-177.**
- Both want the underlying at the short strike and time to pass (p. 174).
- Under Regulation T a retail credit spread must post the maximum loss, so in cash terms every vertical is a debit (p. 175).
- A credit call spread and a debit put spread with the same strikes and expiry have the same risk profile (put-call parity)
  (p. 175). An in-the-money call (put) spread is synthetically an out-of-the-money put (call) spread (p. 177).
- Box (pp. 175-177): AMZN at 68.30, 25 days. Buy 67.50-70 call spread at 1.17 (delta +0.290, gamma +0.021, theta -0.002, vega 0)
  and the 67.50-70 put spread at 1.33 (delta -0.297, gamma -0.019, theta +0.002, vega +0.001). Total 2.50 = the strike width; no
  profit or loss. Box value = present value of the strike width: with one year at 5% the 2.50 box is worth about 2.38.
- Convention: name the lower strike first whichever leg is bought (note, p. 177).

### Chapter 10 - Wing Spreads: Condors and Butterflies (pp. 178-200)

Definitions (pp. 179-181), all legs same expiry:
- Long condor: long A, short B, short C, long D, all calls or all puts, B-A = D-C (e.g. +70 / -75 / -90 / +95 calls).
  Short condor is the reverse.
- Short iron condor: long put A, short put B, short call C, long call D (e.g. +70P / -75P / -90C / +95C). Long iron condor is
  the reverse.
- Long butterfly: long 1 A, short 2 B, long 1 C, all calls or all puts, equal spacing (e.g. +50 / -2x60 / +70).
- Short iron butterfly: long put A, short put B, short call B, long call C (+50P / -60P / -60C / +70C). (The book's second
  example label on p. 181 says "Short" again where it means long iron butterfly: a misprint.)
- Debit condors / butterflies are "long", credit ones "short"; what matters is which strikes hold the short options. A call
  debit spread equals a put credit spread at the same strikes, so a condor is synthetically an iron condor and a butterfly an
  iron butterfly (p. 181). Best case: debit verticals end with both options in the money, credit verticals with both out (p. 182).
- "Short the guts" = aim for low realized volatility. Long butterfly / short iron butterfly pay most with the stock exactly at
  the middle strike; long condor / short iron condor anywhere between the short strikes (p. 182).

**Long butterfly example, pp. 182-184.** UPS at 70.65, sideways view to July expiry. Buy 65 call 6.60, sell two 70 calls 2.50,
buy 75 call 0.40: debit 2.00. Max loss 2.00 below 65 or above 75; max gain 3.00 at 70; break-evens 67 and 73. It is a
"break-even analysis trade": the break-evens are what matter.
- Same strikes as an iron butterfly give the same risk; the iron version uses out-of-the-money options whose bid-ask spreads may
  be tighter (p. 184).

**Iron condor alternative, pp. 185-186.** Buy 60 put 0.20, sell 65 put 0.50, sell 75 call 0.40, buy 80 call 0.05: credit 0.65
(put spread 0.30 + call spread 0.35). Max gain 0.65 between 65 and 75; max loss 4.35; break-evens 64.35 and 75.65, 2.65 wider
each side than the butterfly. Lower payout for a wider winning range: risk and reward always move together (p. 186).

**Choosing candidates, p. 187.** (1) Chart: flat, non-volatile stock that has stayed inside the short strikes for the past few
months; trendlines, support / resistance; ADX or MACD showing a trend means not a good candidate. (2) Nothing on the calendar:
avoid earnings and announcements (FDA decision example). (3) Check the payout to risk (0.65 against 4.35) fits the environment.

**Greeks of wing spreads, p. 188.** Vegas are small; for a typical retail trader, four legs of commissions and margin make wing
spreads poor vehicles for trading implied volatility. Their strength is as break-even trades. An iron condor collects two
credits and only one side can lose at expiry, but both directions must be watched.

**Directional butterfly, pp. 188-190.** BHI at 81.67, target 90 in one to two months. July calls, 53 days: buy 85 at 2.25, sell
two 90 at 0.85, buy 95 at 0.30: debit 0.85. Max gain 4.15 at 90; max loss 0.85. Compare the 85-90 call spread at 1.40 (max gain
3.60) and the 85 call alone at 2.25. The butterfly risks less and can make more, but loses if the stock overshoots past 95.
- Greeks at entry (p. 190): delta +0.073, gamma -0.004, theta +0.001, vega -0.010. If the stock jumps to 90 at once the gain is
  only about 0.30; the rest (4.15 over an 8.33 move implies a delta of about 0.50) comes only with time. "Time is always a factor."
- Rule of thumb: directional butterflies work best in trending, low-volatility stocks (p. 189). Bearish version: all
  out-of-the-money puts (or all in-the-money calls) (p. 190).

**Strike selection for iron condors, pp. 190-195.**
- Index and ETF iron condors are popular because indexes rarely gap on single-company news (pp. 190-191).
- Too close (p. 191): QQQQ at 46.80, 31 days, 45-46-47-48 iron condor for 0.59 credit (legs 0.35 / 0.53 / 0.82 / 0.41). Max gain
  0.59, max risk 0.41, break-evens 45.41 and 47.59 - a 2.18 range; the ETF can fall only about 3% or rise 1.7%. He judges it a
  likely long-run loser.
- Too far (pp. 191-193): DJX at 135.20, 51 days, 120-123-142-145: the put spread sells for zero and the call spread for 0.10
  against 3.00 risk. High chance of success, no payoff.
- One-standard-deviation method (pp. 193-194): expected move to expiry = (IV / sqrt(256)) x sqrt(trading days to expiry) x price.
  Example: SPX 1530, IV 12.4%, 50 calendar days = 35 trading days: (0.124/16) x sqrt(35) x 1530 = about 70. Sell the 1460 puts and
  1600 calls: roughly a 68% (two-thirds) chance of expiring between them. He prefers 1- or 2-month options for faster decay.
  Note 2 (p. 200): the formula is a traders' approximation.
- The catch (pp. 194-195): max profit to max loss is usually worse than 1 to 3 - often $4 or $5 at risk per $1. If options are
  fairly priced, selling at one standard deviation breaks even before costs; because non-market-makers sell the bid and buy the
  offer ("giving up the edge"), the trade is a statistical loser over time. So sell the one-standard-deviation iron condor only
  when you judge the chance of staying inside to be better than two-thirds, i.e. you expect realized volatility below implied.

**Adjusting an iron condor ("a safe landing"), pp. 195-197.** Stock 90, IV 16.5%, 41 days, one standard deviation about 5.
10 lots: buy 80 puts 0.05, sell 85 puts 0.35, sell 95 calls 0.55, buy 100 calls 0.05: credit 0.80 ($800), max loss $4,200.
One week later the stock is 93 and the spread is worth about 1.10 (a $300 loss). Position Greeks then (p. 196): delta -2.54,
gamma -0.590, theta +0.230, vega -0.740. Choices:
1. Do nothing and take the occasional full loss - viable only for traders with a proven record.
2. Close everything: with no opinion on the underlying you "shouldn't have a position".
3. Dismantle piecemeal: buy back the 85 puts at 0.07 (a "no-brainer": removes a risk cheaply); do not bother selling the
   worthless 80 puts.
4. Close the 95-100 call spread for a loss: taking about $300 now beats risking $4,200 when a full loss looks likely.
5. If you now believe in the rally: buy back only the 95 calls. What remains (long 80 puts and long 100 calls, a strangle,
   cost basis shown as $210) has delta +0.96, gamma +0.37, theta -0.13, vega +0.57 (p. 197).

**Retail trader against professional, pp. 198-200.** Retail traders like iron condors for limited risk, high win rate and profit
from a stock that does not move. Professionals tend to trade volatility with them: buy the guts and sell the wings when bullish
on volatility. Example: RIMM at 168.27, 45 days, 100 lots: sell 145 call 26.20, buy 155 call 18.60, buy 185 call 4.10, sell 195
call 2.05, credit 5.55 (the Greek table labels the two lower legs "put"; the trade list says calls). Position delta -0.3,
gamma +0.60, theta -5.7 ($570 a day), vega +10.1 ($1,010 per vol point). A 5-point IV rise ($5,050) must come within 9 calendar
days (theta cost $5,130) to break even, so it is a short-term play that needs a bigger IV move and more realized movement.
Works ahead of an expected shake-up; "Buy the rumor; sell the news": IV is usually already up by the time news is out.

### Chapter 11 - Calendar and Diagonal Spreads (pp. 201-228)

Argument: time spreads (buy one expiry, sell another) are the one family where gamma and vega can have opposite signs. A long
calendar is short gamma, long theta and long vega: it wants low realized volatility now but is hurt by a fall in implied
volatility. Expiry diagrams do not work; the long leg must be valued with a pricing model at the short leg's expiry (p. 201).

**Long calendar for income, pp. 201-206.** Buy the longer-dated at-the-money option, sell the shorter-dated one, same strike.
Example: CCL at 49.30. Sell July 50 call (26 days) 0.70, buy August 50 call (54 days) 1.25: debit 0.55.
- Max loss: 0.55 if the stock collapses. Above the strike, both calls go to parity; with 5.25% interest the carry on the 50
  strike is about 0.18, so the upside loss is estimated at about 0.37 (0.55 - 0.18), an estimate only (pp. 202-203).
- Max gain: stock at 50 at July expiry. With IV unchanged at 19%, rate 5.25%, a 0.35 dividend before August expiry, the August
  call is worth 1.10: a 100% gain (p. 204). At that point (July expired) the position is just the August call: delta +0.537,
  gamma +0.158, theta -0.023, vega +0.054, rho +0.018.
- Greeks at entry (p. 204): delta +0.052, gamma -0.052, theta +0.004, vega +0.023, rho +0.017.
- Gamma and theta both grow as the short expiry nears if the stock stays at the strike: more reward for no movement, more
  risk from movement (p. 205).
- Volatility rule (p. 205): for an income calendar, check that the back month's IV is in the lower third of its 12-month range
  and that no event is pending. A rise in IV is not really wanted: front-month IV usually rises more than back-month IV (so the
  short leg can lose more than the long gains), and rising IV signals more movement. Motto: "Buy low, stay low."
- Put calendar at the same strike (p. 206): July 50 put 1.25, August 50 put 1.80, debit 0.55; delta +0.030, gamma -0.063,
  theta +0.005, vega +0.023, rho -0.026. Nearly the same trade; same 1.10 best-case value.

**Managing an income calendar, pp. 206-208.** 20 lots, cash outlay $1,100: delta +1.035, gamma -1.040, theta +0.083 ($8.30 a
day), vega +0.454, rho +0.337 (p. 207). The payoff chart shows profit only between roughly 48.7 and 52 at July expiry.
- After one week CCL is 48.80 (down 0.50). Theta has risen to $11.60 a day (average about $10, so about $70 earned), but the
  delta is now +1.34 and about $70 was lost on price: a scratch.
- His adjustment: sell 134 shares to bring delta to zero and carry on collecting theta at the new level. Good if the stock
  keeps falling, bad if it rebounds (p. 208). [Needs a stock position: outside this trader's rules.]

**Rolling and the "free" call, pp. 208-211.** Buy a 6-12 month option and sell 1-month options against it month after month.
Example: XYZ at 60. Sell July 60 call (29 days) 1.45, buy December 60 call (180 days) 4.00: debit 2.55.
- If the stock is at 60 at July expiry the December call is worth 3.60: profit 1.05, about 41% - less than a short-dated long
  leg would give (p. 209).
- Roll: wait until the Monday after expiry and sell the next month, or, when the expiring short call is offered at 0.05-0.10,
  buy it and sell the next month as a spread (p. 209).
- Table (p. 210), stock unchanged: credits 1.45 (Jul), 1.45 (Aug), 1.60 (Sep, 36 days), 1.45 (Oct), 1.45 (Nov); running total
  1.45 / 2.90 / 4.50 / 5.95 / 7.40 (the book prints 6.95 for October, a misprint: 4.50 + 1.45 = 5.95); December call value 4.00 / 3.60 / 3.20 / 2.70 / 2.20. After three sales the 4.50 collected
  exceeds the 4.00 paid: the long call is "free". Then: sell it (bearish), hold it (bullish), or keep writing (neutral).
- His own caution (p. 211): it is very unlikely the stock sits at the strike for five months; he compares it to "Russian
  roulette" - at some point a month loses. A long calendar is a plain gamma / theta trade; without a directional view the only
  tool is to flatten delta with stock as gamma pushes it.

**Trading the volatility term structure, pp. 211-216.** Buy the "cheap" month, sell the "expensive" one.
- Selling the front, buying the back (pp. 212-214). RIMM at 164.15: sell 10 July 165 calls (22 days) 7.10 at 45% IV, buy 10
  September 165 calls (85 days) 12.60 at 38% IV, debit 5.50. Greeks (10 lots): delta +0.369, gamma -0.089, theta +0.945,
  vega +1.522, rho +1.357. Net vega means $152 per point only if both months move together. Leg vegas: July -1.604,
  September +3.127 (the book's table mislabels these as "50 calls"). If July IV alone falls 8 points (the text says 46 to 38,
  though July was quoted at 45): gain about $1,283.
- What goes wrong: (1) the IVs diverge further: -$160 per point of July IV rise; (2) September IV falls too: since its vega
  is about twice July's, an 8-point July fall is cancelled by a 4-point September fall. This is a common cause of time-spread
  losses for market makers (back months get bid when front-month options are bought, then both fall together) (p. 214).
- Guard (p. 214): buy the long-dated option with IV in the lower third of its 12-month range. Filter one-off spikes out of
  the IV history (example: six months in a 20-30 range and one spike to 55 nine months ago, usually excluded). The question
  is always "Is volatility cheap or expensive?"
- Buying the front, selling the back (short calendar, pp. 214-216): positive gamma, negative theta, short vega. A sideways
  market is a "slow, painful death". The front month is more sensitive to volatility. Two setups: (a) complacency has pushed
  front-month IV low because sellers prefer short-dated theta - the bet is the front month recovering; (b) an event falls
  after the front expiry but before the back expiry - the bet is back-month IV coming down, which is more speculative.
  Biggest risk: what is high goes higher as the event nears while the stock sits still, so the trade loses on theta and vega.

**Directional calendar, pp. 216-218.** A strike above the stock makes a long calendar bullish, below makes it bearish (calls or
puts alike). The stock must reach the strike by the short expiry: "distance and timing", like an outfielder catching a fly
ball. Example: WMT at 48.50, target 50 in 5-6 weeks. Sell 10 August 50 calls (39 days) 0.60, buy 10 September 50 calls
(74 days) 1.10: debit 0.50. Greeks (10 lots): delta +0.563, gamma -0.323, theta +0.030, vega +0.214, rho +0.213.
- Greeks by stock price (p. 218): at 47.00 delta 0.871, gamma -0.079, theta 0.002; 47.50: 0.816 / -0.171 / 0.012; 48.00:
  0.707 / -0.254 / 0.021; 48.50: 0.563 / -0.323 / 0.030; 49.00: 0.390 / -0.374 / 0.037; 49.50: 0.196 / -0.392 / 0.042;
  50.00: 0.002 / -0.390 / 0.044; 50.50: -0.187 / -0.362 / 0.043; 51.00: -0.351 / -0.309 / 0.039. The last two columns
  (51.50: -0.249 / -0.498 / 0.033; 52.00: -0.603 / -0.177 / 0.026) look misprinted in the book; do not rely on them.
- Reading: below about 47 theta is flat or negative and the delta loses faster; above 50 the delta turns negative. A move too
  big or too fast either way hurts. Do not expect a quick profit from a fast rally. The place to be is exactly the strike at
  the short expiry (flat delta, highest theta).

**In or out of the money, p. 219.** Calls and puts give the same calendar, but in-the-money options have wider bid-ask spreads.
Example quote: May 50 call 3.00-3.20 (theoretical 3.10), put 0.90-1.00 (theoretical 0.95): 0.10 of edge given up on the call,
0.05 on the put. Two legs, and again at every roll: a nickel or dime a month is a large share of a low-priced spread's profit.
Prefer the out-of-the-money side. American in-the-money short legs can be assigned early (calls for a dividend, puts for
interest); the resulting position (stock plus deep in-the-money option) is still roughly delta-flat.

**Double calendar, pp. 220-223.** Two calendars, same two months, two strikes ("strangle swap" when used for volatility). Long
version: short gamma, long theta, two target prices. Short version: long gamma, short theta.
- Example: MMM at 87.90, range 85-97, no news or earnings, market calm. August (38 days) IV one point above October (101 days);
  October IV in line with 30-day historical volatility. Sell 10 Aug 85 calls 4.30 and 10 Aug 90 calls 1.50; buy 10 Oct 85 calls
  5.90 and 10 Oct 90 calls 3.10: debit 3.20 ($3,200 max loss at August expiry). Greeks: delta 0.043, gamma -0.468, theta 0.189
  ($19 a day), vega 1.471 ($147 a point), rho 1.568. Chart: profit between about 83 and 94, peaks at 85 and 90.
- Break-evens cannot be known in advance; judge by how much movement the negative gamma can stand (p. 222).
- Checklist (p. 223): the slightly dearer month is sold, the cheaper bought; no news that should lift realized volatility; the
  bought month's IV is in line with historical volatility.

**Diagonals, pp. 223-225.** Different strike and different expiry: a calendar with more delta. Example: PAYX at 43.95 in an
uptrend, expected to reach 45 by August expiry (33 days; September 68 days). 20-day historical volatility 22.8%. Sell 10 August
45 calls 0.60 (bid at 20.2% IV), buy 10 September 42.50 calls 2.50 (offered at 21.6% IV): debit 1.90. Greeks (10 lots): delta
+3.198 (about 320 shares), gamma -0.535, theta +0.026, vega +0.197, rho +0.373.
- Skew check (pp. 224-225): the higher strike naturally trades at a lower IV. The August 45 call has a vega of 0.049 and a 0.10
  wide market, so the bid-ask is about two vol points wide; its mid is about 21.2%, in line with September. Rule: selling
  slightly cheaper volatility is acceptable when it is at a higher strike and the gap is not "grossly out of line".
- The trade wants a rise, but not a big one. As the stock nears 45 the delta shrinks and negative gamma grows. Buying stock to
  keep the delta risks "negative scalping" (buy high, sell low) if the stock retraces (p. 225).
- Diagonal against calendar (p. 225): the September 42.50 call has a delta of about 0.71, the September 45 call 0.45 (cost
  1.20). The 45 calendar would have a position delta of only about 0.60 against 3.198. With a directional view the diagonal
  gives "a bigger piece of the pie" for a higher debit.

**Double diagonal, pp. 226-228.** A call diagonal plus a put diagonal; the long options are later-dated and further out of the
money: an iron condor whose guts are the near month and wings the later month. Advantages: higher theta, rolling, possible
term-structure edge.
- Example: JPM at 49.85, tight range. Buy 10 September 55 calls 0.30 (19% IV), sell 10 August 52.50 calls 0.40 (20.5%), sell 10
  August 47.50 puts 0.50 (24.4%), buy 10 September 45 puts 0.45 (26%): net credit 0.15. Greeks: delta -0.032, gamma -0.842,
  theta +0.146, vega +0.183, rho -0.003. August at-the-money IV 22.9% against 20-day historical 23%: nothing cheap or dear.
- Gamma and theta are higher than a September iron condor's, lower than an August one's. Vega is positive where an iron
  condor's is negative; he would rather have vega as small as possible.
- After August expiry: sell the Septembers, hold them, or sell the September 47.50 / 52.50 to make an ordinary iron condor,
  depending on the volatility view (p. 228).

### Chapter 12 - Delta-Neutral Trading: Trading Implied Volatility (pp. 231-246)

Argument: an option's delta swamps its vega. To trade a view on implied volatility (IV) you must remove the delta (he does it
with stock) and then account for the trade Greek by Greek. IV mean-reverts inside a range that is particular to each stock.

Definitions (pp. 231-232):
- Direction neutral: you think the stock will not trend. Short iron condors, long at-the-money time spreads, out-of-the-money
  credit spreads. Negative gamma: movement is the enemy.
- Direction indifferent: you want movement (long gamma) or a change in IV and do not care which way the stock goes; also
  conversions, reversals, boxes.
- Delta neutral: position delta of zero, made from any option position by trading stock. Example: long 20 at-the-money calls
  (delta 50 each = +1,000 deltas) and short 1,000 shares: delta 0, gamma +2.80, theta -0.50 ($50 a day), vega +1.15 ($115 a
  point) (p. 233). At expiry it is a V: short 1,000 shares below the strike, net long 1,000 above. Before expiry the curve is
  a smooth "U" that sits above the V. Bigger and faster moves are better.

Why retail could now do it (pp. 234-235): cheap commissions and portfolio margining (from 2007; SPX and SPY positions offset
each other). Old Reg. T protective-put margin: 50% of the stock plus up to 100% of the put premium. [Dated; this trader does
not hold stock or use margin.]

Volatility has bounds (p. 236): it cannot go to zero or stay at 100-200 for long; each stock's IV trades in its own range and
tends to return to it ("rubber band"). To judge high or low you need the history of both implied and realized volatility
(p. 237). "Inertia": absent an outside force, the stock keeps moving as it has, so IV should equal realized volatility;
earnings, Fed reports, holidays, lulls, rumours make the two diverge, and the divergences are the trades (p. 237).

**The rush and the crush, p. 236.** IV is bid up before a known event (earnings, FDA) and collapses right after it, sometimes
10-20 points or more within minutes.

**Volatility selling into earnings (Susie Seller), pp. 237-243.** A $50 chip stock; IV rose before each of the last three
earnings reports (October, January, April) and was crushed after. Earnings due 24 July after the close. IV in the mid-30s,
30-day realized down to about 13%. Just before the close she sells 20 one-month 50 calls at 2.10 (35 IV) and buys 1,100 shares
at 50. Per contract: delta -0.540, gamma -0.080, theta +0.0375, vega -0.0575. Position: delta +0.20, gamma -1.60, theta +0.75,
vega -1.15 (p. 239).
- Plan: "in and out and nobody gets hurt" - in just before the report, out as soon as IV falls, held under a day. Theta is not
  the prize; vega is. Target: a 10-point fall to the stock's normal non-earnings IV of about 25 (read off the chart between
  earnings: about 25 in Nov-Dec and February, nearer 20 in May, just above 25 in June) = $1,150 expected.
- Result: next morning she buys the calls back at 2.80 (25 IV) and sells the stock at 52. Calls -$1,400, stock +$2,200:
  net +$800 (p. 240).
- By Greek (p. 241), per unit then x100: delta 0.20 x 2 = +0.40; gamma (-1.60 x 2) x 2 / 2 = -3.20; theta +0.75; vega
  -1.15 x -10 = +11.50; total +9.45 = $945 against the actual $800. The gap comes from gamma changing during the move,
  slippage, and rounded IV (25 IV gives 2.796, she paid 2.80) (p. 242).
- Gamma loss shortcut: delta change = gamma x move; average delta over the move is half that; loss = average delta x move.
- Risk (p. 243): the "normal" level is not fixed. A terrible report can drop the stock and lift IV to a new level; gamma and
  vega then both lose. "Every ship on the bottom of the ocean has a chart."
- The stock's realized volatility jumped more than ten points on the October earnings: direction is irrelevant, any big move
  hurts the seller (pp. 238-239).

**Volatility buying before earnings (Bobby Buyer), pp. 243-246.** Same stock. On 21 July, an hour before the close and three
days before the report, IV is 30 and he expects at least 5 more points. Buys 20 33-day 50 calls at 1.75 and shorts 1,000
shares at 49.70. Per contract: delta +0.510, gamma +0.090, theta -0.0321, vega +0.060. Position: delta +0.20, gamma +1.80,
theta -0.64, vega +1.20 (p. 244).
- Plan: close just before the report, before the crush and before the stock moves. With realized volatility falling, gamma
  offers little.
- Result: the day before the report IV is 35; sells the calls at 2.10, buys the stock back at 50. Calls +$700, stock -$300:
  net +$400 (p. 245).
- By Greek (p. 245): delta 0.20 x 0.30 = 0.06; gamma (1.8 x 0.30) x 0.30 / 2 = 0.08; theta 0.64 x 3 = -1.92; vega
  1.20 x 5 = +6.00; total +4.22 = $422.
- Timing rule from theta (p. 246): two weeks earlier IV was near 26, but 14 days x $64 = $896 of theta is far more than the
  $480 gained by buying 4 points cheaper. Break-even: IV had to rise about 1.6 points to cover the 1.92 of theta.
- Risks: IV may not rise, an early announcement, or the market simply not reacting as expected.

### Chapter 13 - Delta-Neutral Trading: Trading Realized Volatility (pp. 247-263)

Argument: realized volatility is the annualized standard deviation of daily moves and has nothing to do with net direction
(stock A moving 0.10 a day and stock B moving 5 a day can both end flat, p. 247). Buy options delta neutral when you expect
more movement than is priced; sell them delta neutral when you expect less. Long-gamma traders try each day to scalp enough to
cover theta; short-gamma traders try to keep the day's movement loss below theta.

**Gamma scalping, pp. 248-253.** With positive gamma, delta grows as the stock rises and turns negative as it falls. Selling
stock after a rise and buying it after a fall locks in the gain and resets delta to zero: a forced "buy low, sell high".
Theta is the daily cost of running that business.
- Position (p. 249): long 20 40-strike calls (50 delta), short 1,000 shares at 40. Delta 0, gamma +2.80, theta -0.50
  ($50 a day), vega +1.15. Gamma held constant in the example.
- Profit per scalp = gamma x move x move / 2 (average delta is half the final delta).
- Seven-day diary:
  - Day 1: 40 -> 42 (delta +5.60, sell 560 shares), back to 40 (buy 560). 560 x $2 = $1,120, less $50 theta = +$1,070.
  - Day 2: dips 0.40 (delta -1.12, buy 112 at 39.60), back to 40 (sell 112). $45 - $50 = -$5. Covering everything by the
    close is called "going home flat" (p. 250).
  - Day 3: trends up 0.50 at a time to 42; sells 140 shares at 40.50, 41, 41.50 and 42. 4 x $35 = $140 - $50 = +$90. Selling
    all 560 at 42 would have made much more.
  - Day 4: gaps down $4 at the open; buys 1,120 shares at 38. 1,120 x $4 / 2 = $2,240 - $50 = +$2,190.
  - Days 5-6: weekend, -$100 of theta.
  - Day 7: drifts up 0.25; sells 70 shares at 38.25: $9 - $50 = -$41.
- Lessons (pp. 252-253): four losing days and three winners, yet a winning week; the gap day made it. Weekends and holidays are
  a hurdle for long gamma. Covering deltas too soon cuts profit; too late misses the chance. No one hedging method is best:
  daily standard deviation, a fixed percentage, a fixed dollar amount, a set time of day, or "market feel".
- Gamma, theta and IV (pp. 253-254): higher IV means lower gamma and higher theta for at-the-money options. At 25% IV, $0.50
  of theta buys 2.80 gamma; at 50% IV, 0.90 of theta buys only 1.40 gamma. The IV paid is the benchmark: realized below 25%
  makes long gamma hard to pay for, above 25% easier - and how well the stock is scalped still matters.

**Gamma hedging from the short side, pp. 254-259.** Mary sells 20 40-strike calls and buys 1,000 shares: delta 0, gamma -2.80,
theta +0.50, vega -1.15. Same week:
- Day 1: 40 -> 42 -> 40. Best case she does nothing ("sometimes the best trades are the ones you don't make"): +$50.
- Day 2: small dip, no action: +$50.
- Day 3: trends up $2. Buys 280 shares at 41 and 280 more at 42: -$280 + $50 = -$230. Hedging at 41 saved a further $280.
- Day 4: gap down $4, delta +11.20. Sells only half (560 shares at 38): -$1,120 locked in, -$1,120 open, +$50 = -$2,190.
  She keeps +560 deltas over the weekend on purpose.
- Days 5-6: +$100 theta. Day 7: +0.25: 560 x 0.25 = $140, gamma -$9, theta +$50 = +$181.
- Net: a losing week. She sold volatility on a stock that moved at well over 25%. A $4 fall on a $42 stock is a big move.
- Rules (pp. 256, 259): hedge negative gamma to stop a trend from building ever larger adverse deltas, but do not overtrade
  and "negative scalp". Long-gamma hedges always lock in a profit; short-gamma hedges always lock in a loss. Partial hedges
  are common; some over-hedge in a trend. The daily standard deviation implied by IV is a common hedge trigger. Selling
  options delta neutral works in low volatility; big moves are what "can blow you out of the water". The buyer's gain
  and the seller's loss differ because each hedged differently: it is not a zero-sum game between the two.

**Smileys and frowns, pp. 259-263.** Before expiry a long-gamma delta-neutral position's P&L against price is a "smiley"
(zero at the centre, rising both ways); as time passes the centre sinks until it becomes the V at expiry. A short-gamma
position is a "frown" whose centre rises with time to a peak at the strike at expiry. Rising IV lifts the smiley and lowers
the frown; falling IV the reverse. These charts show price only; judge these trades on gamma against theta.

### Chapter 14 - Studying Volatility Charts (pp. 264-278)

Argument: plot implied volatility (IV) and 30-day realized volatility on one chart (his are from iVolatility.com: black = IV,
grey = 30-day realized). The chart answers: is IV high or low against its own past; were the last 30 days more or less volatile
than usual; what is the stock's typical range; how much did it move around past recurring events (p. 264). He sorts charts into
nine patterns (realized up / flat / down against implied up / flat / down). All examples are single stocks, read in hindsight.

1. **Realized up, implied up (pp. 265-267).** Active "story" stocks; IV often leads. Long volatility bought early wins on both
   vega and gamma. Late in the move (his chart: IV about 50, realized about 35) the question is why IV is so far above realized.
   News pending: the premium may be fair, one big move pays. No news: buyers may be overpaying for gamma, and selling is a
   candidate, but "not for the fainthearted". If realized does not catch up to IV, the gamma is too dear to pay for by scalping.
   - Spike against "mesa": a one-day jump in the stock stays in the 30-day realized figure for exactly 30 trading days, then
     drops out. Example: realized jumps from about 20 to about 40 in a day, sits there 30 days, then falls 20 points just as
     fast. The 30 days were not unusually volatile; one day was (p. 267).
2. **Realized up, implied flat (pp. 267-269).** (a) A one-off surprise move not expected to repeat: no reason to bid options.
   (b) IV was already far above realized (example: IV low 60s to high 70s for months, realized high 40s to low 50s, IV about
   20 points higher) because the market expected something. Buying options in August meant three months of theta before the
   November move, and even then the stock moved less than the options had priced. Sellers who were short just before the move
   had one big losing day and too few theta days to make it up; IV stayed high for more than a month afterwards.
3. **Realized up, implied down (pp. 269-270).** (a) IV, after months slightly above realized, crosses below it: a chance to buy
   volatility below what the stock is delivering, with IV (35 in the example) also in the lower part of its four-month range:
   "buying value". (b) The earnings crush: IV collapses as realized jumps (example: realized 28% to 53% in one day). A
   delta-neutral buyer the day before earnings would lose about 10 points of vega but probably more than recover it on gamma.
   [This is a single hand-picked case; see Cautions.]
4. **Realized flat, implied up (pp. 270-271).** Example: realized 20-24 for nearly two months while IV rises from 24 to over
   30. With no news to justify it, a chance to sell IV 5 to 10 points above the stock's volatility and earn theta and vega.
5. **Realized flat, implied flat (pp. 271-272).** A dull stock: IV in the high teens, realized in the low teens for six months.
   A prime setting for option sellers (delta-neutral short calls, time spreads, iron condors). Still no guarantee: an
   oscillating stock causes negative scalping; a trend breaks time spreads and iron condors. The edge from selling IV above
   realized is statistical. Use a price chart with the volatility chart, including for hedge timing.
6. **Realized flat, implied down (p. 273).** Convergence: realized 22-25, IV 33, IV collapses to about 22 in a few days.
   "Arbitrage" is the reason: a gap of 1 to 3 points between implied and realized can persist for long periods, but a gap of
   7 to 10 points cannot last without good reason, because sellers have a gamma / theta edge. A slower convergence (mid-March
   to mid-May) is long-volatility market makers giving up and lowering their offers.
7. **Realized down, implied up (pp. 274-275).** The pre-earnings "rush" (or a pending FDA decision, where the gap can reach
   hundreds of points). One of the most predictable patterns and one of the hardest to trade: when the news breaks the stock
   often moves a lot and IV is crushed, so vega and gamma work against each other and you cannot tell which will be bigger.
   "Many traders simply avoid trading earnings events"; "there are easier ways to make money."
8. **Realized down, implied flat (pp. 275-276).** Example: realized drifts from about 30 to about 23 while IV sits near 25; the
   lines cross in mid-February. Hard to take a confident side just after the crossover (IV is cheap against its own history
   but above realized). Hedging detail: a one-day standard deviation taken from IV was smaller than the stock's actual moves in
   late January (hedges too early) and larger by late February (hedges too late). Fixed-interval hedgers must narrow the
   interval as volatility ebbs (every 0.50 in late January, perhaps every 0.40 by late February).
9. **Realized down, implied down (pp. 277-278).** A scare is resolved: IV sells off from 75 to 55, then realized falls from the
   low 50s to below 25 with IV following but staying a little higher for months. Mean reversion again. If the volatile period
   was long, or the company has changed (spin-off, merger), the "normal" level is hard to know: look at similar stocks in the
   same industry.

Rule stated on p. 276: the options market reacts to the stock's volatility, "not the other way around"; when IV moves, look to
the underlying for the reason.

### Chapter 15 - Straddles and Strangles (pp. 281-303)

Argument: straddles and strangles are the purest ways to buy or sell realized and implied volatility. They must be actively
managed. Long ones are a race between movement and theta; short ones have limited gain and unlimited loss.

**Long straddle, pp. 281-289.** Buy one call and one put, same strike and expiry.
- Example (p. 282): $70 stock, one-month 70 call 2.25 + 70 put 2.00 = 4.25. Break-evens at expiry 65.75 and 74.25; lose all
  4.25 at exactly 70.
- Use when a big move is expected but not its direction (he lists CCI, Bollinger Bands, a pennant, or a pending catalyst as
  possible prompts, without evidence) (p. 281).
- Most active traders do not hold to expiry. Movement is "a race against theta". Rule: pay theta only as long as needed;
  exit once the stock's volatility looks about to ebb (p. 283).
- Vega is doubled: call vega 0.05 + put vega 0.05 = about 0.10 per straddle, $10 a point (p. 284). Buying gamma through a
  straddle is also buying IV, so do not overpay; a winning gamma trade can lose on IV, and a vega speculation can lose to
  theta.
- Gamma against vega by expiry (p. 285): the shorter the time to expiry, the higher the gamma and the lower the vega of
  at-the-money options. Gamma traders should buy short-dated contracts covering the expected volatile period; vega traders
  should buy whichever month looks cheap.
- Timing (p. 285): buying a straddle just before earnings is a common mistake: it is "buying after the rush and before the
  crush", "a hard way to make money". Buy volatility before the move is priced in.
- Legging out (p. 286): instead of scalping stock, sell some calls after a rise (enough to bring delta to zero) and some puts
  after a fall, shrinking the position with each hedge: takes profit and cuts risk at once. [No stock needed: fits this trader.]
- Worked example (pp. 286-289): ABC at 74.80. 30-day stock range 66.94-78.66; realized volatility range 36-47, now 36;
  front-month IV range 34-55, now 36. A Fed meeting is about two weeks away. Buys 20 July 75 straddles (4 weeks) at 5.75
  (calls 2.90, puts 2.85). Greeks: delta +0.85, gamma +2.16, theta -2.07 ($207 a day to scalp), vega +3.35.
  - Week 1: realized ends at 34, IV stays 36. Scalps +$1,100; straddle 5.10 bid: (5.10 - 5.75) x 20 = -$1,300. Net -$200.
  - Week 2: by Tuesday IV is 40 but realized keeps falling; no scalps for four days; straddle 5.20 bid - a scratch if sold.
    After the FOMC the stock jumps more than $4 and falls back; scalps +$5,200. By Friday IV is 30 and the straddle 3.50 bid:
    (3.50 - 5.10) x 20 = -$3,200. Week +$2,000. Closed.
  - His verdict (p. 289): gamma saved it; the profit came from one or two high-volatility days; without them it was "a certain
    loser", and a 4-point rise in IV had not produced a profit by the Tuesday. Paying decay on two options makes the long
    straddle "a tough strategy to trade". Hypothetical scenario.

**Short straddle, pp. 289-295.** Sell the call and the put. Highest return of the volatility-selling strategies and "one of
the riskiest positions". Example: sell the 70 straddle at 4.25; break-evens 65.75 and 74.25; best case exactly 70 at expiry.
- Pin risk (p. 291): at-the-money or even slightly out-of-the-money short options can be assigned. Buy both back for 0.05 or
  0.10 rather than carry the risk over the weekend. Most traders close short options before expiry.
- Management (p. 292): monitor constantly; hedge growing deltas with stock or by legging out; every hedge locks in a loss.
  Short-straddle traders take a longer view and watch the expiry diagram. Exception: when IV is extreme against both realized
  and its own history, sell for a quick fall in IV. Double vega and double gamma of a single option.
- Example (pp. 292-295): XYZ at 104.75 (30-day range 102.05-111.71). Realized 22 (30-day range 21-26); front-month IV 26
  (range 24-30); over the year IV was typically about 20 and realized 15-20. Sells 10 September 105 straddles (3 weeks) at
  5.40 (2.70 + 2.70). Greeks: delta +0.26, gamma -1.18, theta +1.20, vega -2.09. Target IV 20: 6 x 2.09 = $1,254.
  - Week 1: Monday the stock is 106, delta about -1.22 ((-1.18 x 1.25) + 0.26). Next day 107.30, delta about -3. Options: buy
    back some calls (also cuts gamma), buy stock, or wait. He waits with a stop order to buy all his deltas at 107.50; close
    107.45. The stock retraces to 105.50; IV 23; straddle offered at 4.10.
  - Week 2: Wednesday gap to 109 (+3.50). Straddle offered at 4.75, still a winner; IV fell 1 point to 22 as the stock rose
    ("very common in many equity and index options"). He closes: "Nobody ever went broke taking a profit."
  - A gap to 115 would have been "ugly" (p. 295).

**Synthetic straddle, pp. 295-296.** A put is a call plus short stock. $40 stock, 60 days, 25 volatility, 4% rate: 40 call
delta 0.55, gamma 0.096, theta -0.016, vega 0.064; 40 put delta -0.46, gamma 0.099, theta -0.012, vega 0.064; straddle delta
0.09, gamma 0.195, theta -0.028, vega 0.128. Two calls plus 100 short shares: delta 0.10, gamma 0.192, theta -0.032, vega 0.128.
[Needs short stock on margin: outside this trader's rules; the plain call + put straddle is the allowed form.]

**Long strangle, pp. 296-300.** Buy an out-of-the-money call and put (in-the-money pair = "guts" strangle). Example: $70 stock,
75 call 0.60 + 65 put 0.40 = 1.00; break-evens 64 and 76 (the straddle's were 65.75 and 74.25); lose all between 65 and 75.
- Lower gamma, theta and vega than the straddle: the stock must move more for the same dollar gain, but less to cover decay.
  Lower dollar profit, generally higher percentage profit (p. 298).
- Vega is highest near a strike: a moving stock carries the strangle towards its highest vega and the straddle away from its
  highest vega (p. 298).
- Comparison (p. 299), ABC at 74.80, 4 weeks, 20 lots: 75 straddle 5.75: delta +0.85, gamma +2.16, theta -2.07, vega +3.35.
  70-80 strangle 2.35 (80 call 1.05 + 70 put 1.30): delta +0.23, gamma +1.70, theta -1.71, vega +2.80. The strangle costs about
  40% of the straddle. A $5 rally to 79.80 makes about 1.50 on the straddle (about 25%) and 1.15 on the strangle (almost 50%).
  At 79.80 the two vegas are about equal (2.66 and 2.67). IV usually falls as a stock rallies and rises as it falls, which
  works against both on the way up (pp. 299-300).

**Short strangle, pp. 300-303.** Sell an out-of-the-money call and put: more room, less premium. Example: sold at 1.00 with
strikes 65 / 75: break-evens 64 and 76.
- Principle (p. 301): "Losses from rising vega are temporary", since all time value is zero at expiry; gamma losses "can be
  permanent and profound". Limited profit, unlimited loss; the real goal is theta.
- Example (pp. 301-302): XYZ at 104.75, IV 26, realized 22. Sells 10 three-week 100-110 strangles at 1.80 (110 call 0.95 +
  100 put 0.85). Greeks: delta +0.13, gamma -0.91, theta +0.92, vega -1.61 (straddle: +0.26 / -1.18 / +1.20 / -2.09).
  Break-evens 98.20 and 111.80 against the straddle's 99.60 and 110.40. To capture a fall in IV the straddle's larger vega is
  better; to let premium expire the strangle is better. He picks the three-week expiry because its theta is highest (the second
  month's theta figure is 0.71 and the third's 0.58). Before selling, he looks for reasons not to (news, financials).
- Implied against realized (p. 303): IV far above realized is a red flag that something is expected, but pays more if nothing
  happens. IV below realized means selling too cheaply. "Ideally" IV should be above realized "by between 2 and 20 percent,
  perhaps more for highly speculative traders." [The book does not say whether this means points or a ratio.]
- Limiting risk (p. 303): stocks sometimes move three or more standard deviations (takeover, politics, lawsuit). Buy further
  out-of-the-money options: sell an iron butterfly or iron condor instead of a straddle or strangle.
- "How cheap is too cheap" (p. 303): do not sell a two-month 45-55 strangle for 0.10 whatever the realized volatility: it is
  hard to justify "risking dollars to make a dime".

### Chapter 16 - Complex Spreads (pp. 304-320)

Argument: spreads need not be one-to-one. Ratio positions have a long strike and a short strike, so gamma, theta and vega
change sign as the price moves: they are a long-volatility and a short-volatility position at the same time. They are trades
for people who hedge actively, usually in portfolio-margined accounts.

**Backspread (more longs than shorts), pp. 304-310.** Example: stock 71, one month to March expiry. Sell 1 March 70 call 3.20,
buy 2 March 75 calls 1.10 each: credit 1.00. At expiry: below 70 keep 1.00; break-even 71; maximum loss 4.00 at 75; upper
break-even 79; unlimited gain above (p. 305).
- Held to expiry it is a poor trade - "a very hard way to make money" and "a common trap" for new traders. A bear would buy a
  put; someone wanting movement would buy a straddle or strangle; a bull could just buy two 75 calls for 2.20 (maximum risk
  2.20 instead of 4, break-even 77.20 instead of 79) (p. 306).
- It is really a gamma-scalping and implied-volatility position. One 1:2 has delta -0.02 and gamma +0.05 (too small to scalp).
  A 20:40 has delta -0.46, gamma +1.06, theta -0.55, vega +1.07 with the 75 calls at 30% IV and the 70 calls at 32% (p. 307).
  The price of the spread matters less than the IV bought (30) compared with the stock's expected volatility.
- Skew: the lower strike naturally has the higher IV, so a call backspread buys 30 and sells 32, "two volatility points of
  what some traders would call edge" (p. 308).
- Greeks (20:40) by stock price (p. 308): 62: delta -1.46, gamma -0.35, theta +0.23, vega -0.36. 64: -2.17 / -0.32 / +0.24 /
  -0.35. 66: -2.63 / -0.11 / +0.17 / -0.16. 68: -2.50 / +0.29 / -0.04 / +0.26. 70: -1.38 / +0.81 / -0.37 / +0.86.
  72: +0.72 / +1.29 / -0.73 / +1.50. 74: +3.65 / +1.61 / -1.05 / +2.01. 76: +7.00 / +1.70 / -1.22 / +2.27.
  78: +10.3 / +1.59 / -1.2 / +2.24. Below about 67 the position is short gamma, short vega, positive theta.
- Hedging trap (p. 309): at 68 the delta is -2.50. Buying 250 shares makes it flat, but if the stock then falls to 62 the
  position is long 1.04 deltas and losing. So "lean short": under-hedge (buy only 100 or 200 shares) when the stock looks weak.
- Volatility trap (p. 309): stock prices and IV tend to move inversely, more so on fast falls. The call backspread turns short
  vega on the way down (when IV tends to rise) and is long vega on the way up (when IV tends to fall). Ask whether the two
  points of skew pay for that.
- Put backspread (pp. 309-310): buy two lower-strike puts against one higher-strike put. The skew is against you (buy the
  higher IV, sell the lower), but the vega sign is with the usual IV reaction: long gamma / vega on the downside, short on
  the upside.

**Ratio vertical spread (more shorts than longs), pp. 310-314.** Mirror image. Buy 1 March 70 call 3.20, sell 2 March 75 calls
1.10: debit 1.00. Maximum loss 1.00 below 70; maximum gain 4.00 at 75; break-evens 71 and 79; unlimited loss above 79 because
one call is naked (p. 311).
- 20:40 Greeks at 71 (p. 312): delta +0.46, gamma -1.06, theta +0.55, vega -1.07. The price table on p. 313 is the backspread's
  with signs reversed.
- Why: a leveraged bet on a moderate rise to 75 for 1.00, and a short-volatility position (low implied and realized).
  "Not very bullish": a big rally hurts. If more bullish, use a balanced bull call spread and remove the unlimited risk. A
  1-by-3 would be done for a small credit (the book says 0.05; the quoted prices give 0.10) with double the upside punishment.
- Management (pp. 311-314): the fewer negative scalps the better; cover deltas only when the stock looks set to trend deep
  into negative gamma; he warns that delta covering turns out wrong at least half the time. If the stock rises and
  volatility may rise too, buy back some of the short 75 calls: this cuts delta, gamma and vega together, at the price of
  locking in a loss. That decision "is based on looking forward".

**How market makers manage positions, pp. 314-318.** He was a CBOE floor market maker from 1998 to 2005. They react to order
flow, buy the bid and sell the offer (theoretical value sits mid-market), and hedge delta at once with stock.
- His Ford position in 2001 (pp. 315-316): dozens of strikes from January 2002 to January 2004 plus 140,700 shares. With F at
  15.72: delta +1,075, gamma -10,191, theta +1,708 a day, vega +7,171, rho -33,137. Short 1,006 January 15 calls and puts
  combined (synthetically 503 short straddles); long 1,927 January 2003 20-strike options (the vega); long 439 at the 17.50
  strike; short 871 at the 20 strike. At 17.50 the gamma would be about +5,000.
- "Butterflied": alternating long and short strikes, which limits risk (p. 316).
- "Through your longs to your shorts" (p. 317): the best outcome is the price moving through a long strike (long gamma on the
  way) and settling at a short strike (theta).
- Trading flat (pp. 317-318): in seven years he could "count on one hand" the times he bought an option and sold the same
  option straight back at the offer. Normally risk is laid off in other options: market makers lower their bids and offers
  when long gamma or vega and raise them when short. Prices move on supply and demand for gamma, theta and vega.

**Trading skew: the risk reversal, pp. 318-319.** Each stock has a "normal" skew. Example: a call 10% out of the money usually
trades about 4 volatility points below the put 10% out of the money ($50 stock: 55 calls at 21, 45 puts at 25). If the puts
are bid at 32 and the calls offered at 23 (9 points apart), sell the puts, buy the calls, and sell stock to be delta neutral:
a risk reversal, betting the skew returns to normal.
- Risks: long gamma (and paying decay) near the call strike, short gamma near the put strike. Worse, it is short vega on the
  downside, where IV rises, and long vega on the upside, where IV falls: "a potentially bad position whichever way the stock
  moves" (p. 319).

**When delta neutral is not direction indifferent, pp. 319-320.** A position whose gamma and vega turn negative if the stock
falls carries hidden directional risk. A "delta lean" (holding slightly short delta instead of zero) partly hedges it, at
the cost of losing if the stock rises. For experienced traders only; simulate first. If the lean leaves a loss both ways
and little hope from the other Greeks, close the position instead.

**Several option classes, p. 320.** He recommends holding positions in more than one class (it gives detachment from any one
trade) and watching the net portfolio Greeks.

### Chapter 17 - The Trader's Thought Process (pp. 321-325)

- Three steps (pp. 321-322): study; paper trade; then real money, starting with one or two lots a trade. It takes most people
  one to five years. Getting rich quick is "a poor motivation".
- The trader controls only two numbers: entry price and exit price. Before entry weigh the forecast, the statistical chance
  of success, payout and loss, and your own risk tolerance; that stops knee-jerk reactions later (p. 322).
- "Good traders are good at losing money": take losses quickly, let profits run; accept beforehand that trading is statistical.
- "Would I Do It Now?" rule (from Chapter 5, restated p. 323): if I did not hold this position, would I put it on now at
  current prices? If not, close it.
- HAPI, the "Hope and Pray Index" (p. 323): when you find yourself hoping and praying, take the loss. The higher the index,
  the worse the trade.
- Overtrading and undertrading (p. 323): if the reason for a trade is "I don't know" or "I was bored", it was overtrading.
  Trading without an opportunity is gambling. Missing real opportunities is the opposite fault.
- Entering orders (pp. 323-324): he mostly uses limit orders. Tight market: limit at the offer (buying) or the bid (selling).
  Wider market: work the middle. Example: market 1.80-2.00, buyer bids 1.95; to get filled you usually must go past the
  midpoint (1.90). No fill is guaranteed, and the market can move away so you end up paying more than the original offer.
  Very fast market: a market order, or a "market order with a limit": bid above the offer (market 1.80-2.00, most you will pay
  2.10: enter a 2.10 bid; it fills at the best offer up to 2.10).
- Know your risk (p. 325): always know the up and down (directional) risk. Three-standard-deviation moves are rare but happen;
  plan for the worst. Expiry diagrams show the bottom-line risk; the Greeks show the rest. Know the Greeks of every trade and
  of the whole portfolio at all times.

## Formulas and rules of thumb

| Item | Formula or rule | Page |
|---|---|---|
| Debit vertical | Max loss = debit. Max gain = strike width - debit. Break-even = long strike +/- debit | 159, 167 |
| Credit vertical | Max gain = credit. Max loss = width - credit. Break-even = short strike +/- credit | 163, 170 |
| Vertical Greek map | Near the long strike: +gamma, +vega, -theta. Near the short strike: -gamma, -vega, +theta. Midway: about pure delta | 160-161, 172 |
| Spread against outright call (AAPL) | Delta about 30% lower; theta and vega about 60% lower | 160 |
| Spread against outright put (XOM) | Delta 2/3, gamma 1/2, theta 1/3, vega about 42% of the put's | 168 |
| Quick P&L for a move | Average delta over the move x size of move (0.36 x 5 = 1.80) | 169 |
| Box | Value = present value of the strike width (2.50 for one year at 5% = about 2.38) | 177 |
| Long butterfly | Max loss = debit. Max gain = wing width - debit, at the middle strike. Break-evens = outer strikes +/- debit inward | 182-184 |
| Iron condor | Max gain = credit. Max loss = wing width - credit. Break-evens = short strikes -/+ credit | 185-186 |
| Expected move to expiry | (IV / sqrt(256)) x sqrt(trading days left) x price = one standard deviation; about 68% inside | 193-194 |
| One-standard-deviation iron condor | About 2/3 win chance; payout usually worse than 1 to 3, often $4-$5 at risk per $1 | 194 |
| Fair value | Trades at fair value break even in the long run; paying the bid-ask makes them losers unless your forecast is better | 195 |
| Vol play break-even time | Days you can wait = (vega x expected IV points) / daily theta (RIMM: 5 points x $1,010 = 9 days x $570) | 199 |
| Calendar value | Model value of the long leg at the short leg's expiry; no fixed expiry diagram | 201-204 |
| Calendar upside loss | About debit - carry on the strike (0.55 - 0.18 = 0.37) | 203 |
| Calendar Greeks | Long calendar: -gamma, +theta, +vega. Short calendar: +gamma, -theta, -vega | 205, 215 |
| Calendar IV entry | Back-month IV in the lower third of its 12-month range; no pending event | 205, 214 |
| Term-structure trade | Use each leg's own vega, not the net vega. If back vega is about 2x front vega, a back-month fall of half the front-month fall cancels the gain | 213-214 |
| Bid-ask in volatility terms | Bid-ask width / vega = width in volatility points (0.10 / 0.049 = about 2 points) | 224-225 |
| Delta-neutral ratio | Shares = contracts x 100 x option delta | 232 |
| Delta P&L | Starting delta x move | 241 |
| Gamma P&L (estimate) | Gamma x move x move / 2 | 241, 245, 251 |
| Theta P&L | Daily theta x days held (weekends count) | 241, 252 |
| Vega P&L | Position vega x change in IV points | 242 |
| Theta against waiting | Buying early costs days x theta; compare with vega x the IV points saved (14 x $64 = $896 against 4 x $120 = $480) | 246 |
| Gamma per theta | At 25% IV: 2.80 gamma for 0.50 theta. At 50% IV: 1.40 gamma for 0.90 theta | 254 |
| Realized against implied benchmark | Long gamma pays if realized volatility exceeds the IV paid; short gamma pays if it is lower | 254 |
| Implied-realized gap | 1-3 points can persist for long periods; 7-10 points cannot last without a reason | 273 |
| 30-day realized "mesa" | One big day stays in the 30-day figure for 30 trading days, then drops out | 267 |
| Straddle break-evens | Strike +/- total premium | 282 |
| Strangle break-evens | Call strike + premium; put strike - premium | 297-298 |
| Straddle vega | Call vega + put vega (about double one option) | 284 |
| Time and Greeks | Shorter time to expiry: higher at-the-money gamma, lower vega | 285 |
| Short-option seller's IV margin | IV "ideally" above realized by 2 to 20 percent (units not stated) | 303 |
| Synthetic straddle | 2 calls + short 100 shares = call + put | 296 |
| Backspread 1:2 (credit) | Lower break-even = short strike + credit. Max loss = width - credit at the long strike. Upper break-even = long strike + max loss | 305-306 |
| Ratio vertical 1:2 (debit) | Max loss below = debit. Max gain = width - debit at the short strike. Upper break-even = short strike + max gain. Unlimited loss above | 310-311 |
| Normal skew example | 10% out-of-the-money call about 4 points below the 10% out-of-the-money put | 318-319 |
| Price and IV | IV tends to fall as prices rise and rise as they fall, fastest on quick drops | 173, 295, 309 |

## Strategy cards

| Name | Structure | When the author uses it | Risk (defined? needs margin?) | Adjustments / exit | Page |
|---|---|---|---|---|---|
| Bull call spread | Buy lower call, sell higher call, same expiry | Moderate rise to the short strike, with time to wait; cheaper theta and vega than a call | Defined (debit) | Hold towards expiry for full value; if it reaches the short strike early, apply "would I do it now?" | 158-162 |
| Bear call spread | Sell lower call, buy higher call | Income; "nonbullish"; stock at or below the short strike | Defined (width - credit) | After a fast favourable move buy back the short leg only; keep the cheap long call | 162-166 |
| Bear put spread | Buy higher put, sell lower put | Small pullback to the short strike, then quiet | Defined (debit) | Take the delta profit (e.g. +138%) or hold for theta only if you now expect no movement | 166-169 |
| Bull put spread | Sell higher put, buy lower put | Income above the short strike; or leveraged delta when between strikes; or long-vol bullish when both in the money | Defined (width - credit) | Same as other verticals | 169-172 |
| Takeover call spread | Buy in-the-money call, sell call at the rumoured price | Rumoured cash bid; avoids paying inflated IV | Defined | Hold: after a cash deal the stock pins and IV collapses | 173-174 |
| Box | Bull call spread + bear put spread, same strikes | Financing / pricing reference only | No market risk | None | 175-177 |
| Long butterfly / short iron butterfly | +1 / -2 / +1 same class; or put spread + call spread sharing the short strike | Stock expected to sit at the middle strike; no events | Defined | Managed by break-evens; iron version may have tighter markets | 180-184 |
| Long condor / short iron condor | Two credit spreads around the price | Range-bound stock or index; sell 1-2 month options; strikes about one standard deviation out, and only if you expect realized below implied | Defined (width - credit) | Do nothing / close all / buy back the cheap untested short / close the tested spread / buy back the tested short only to turn it directional | 185-197 |
| Directional butterfly | All out-of-the-money calls (or puts) centred on the target | A price target one to two months out, in a trending low-volatility stock | Defined (small debit) | Needs time; overshoot loses | 188-190 |
| Short condor (long volatility) | Sell the wings' outer strikes, buy the guts | Expecting IV and movement to rise soon (pending shake-up) | Defined; he trades it at size with portfolio margin | Short-term only: theta eats the vega gain in days | 198-200 |
| Long calendar | Sell near at-the-money option, buy the later one, same strike | Income; stock expected at the strike at the near expiry; back IV low | Defined (debit) | He flattens delta with stock; otherwise close when the stock leaves the profitable range | 201-208 |
| Rolling calendar ("free call") | Buy 6-12 month option, sell 1-month options repeatedly | Neutral for many months | Defined per cycle | Roll when the short is 0.05-0.10 or after expiry; once credits exceed cost, sell, hold or keep writing | 208-211 |
| Term-structure calendar | Sell the high-IV month, buy the low-IV month | Front IV well above back IV with no news reason | Defined (debit) | Watch each leg's vega; risk that both IVs fall together | 211-214 |
| Short calendar | Buy the front, sell the back | Front IV unusually low, or back month inflated by a far event | Needs margin (my note: the later-dated short option is treated as uncovered) | Negative theta: dies slowly if nothing moves | 214-216 |
| Directional calendar | Calendar at a strike above (bullish) or below (bearish) the price | Slow move to the strike by the near expiry | Defined (debit) | Too fast or too far hurts; prefer the out-of-the-money side for tighter markets | 216-219 |
| Double calendar | Two calendars, two strikes | Range between two strikes; or a volatility view | Defined (debit) if bought | Judge by gamma tolerance; no fixed break-evens | 220-223 |
| Diagonal | Buy later lower-strike call, sell near higher-strike call | Uptrend expected to reach the short strike by the near expiry | Defined (debit) | Avoid "negative scalping" with stock as it nears the strike | 223-225 |
| Double diagonal | Near-month short strangle inside later-month long strangle | Tight range for a month; higher theta than a far iron condor | Defined (long wings) | After the near expiry: sell the longs, hold, or sell the later strangle to make an iron condor | 226-228 |
| Delta-neutral long call (or straddle) | Long options, stock hedge | Expecting IV to rise (enter days before an event, exit before it) or realized to exceed IV | Option risk defined; the stock hedge is short stock on margin: outside the no-margin rule (use legging out instead) | Scalp gamma; exit before the crush | 232-246, 248-254 |
| Delta-neutral short call | Short options, long stock | IV rich against realized; crush after an event | Not defined; needs margin | In and out within a day; hedge sparingly, partial hedges | 237-243, 254-259 |
| Long straddle | Buy call + put, same strike | Big move expected before it is priced; front IV cheap | Defined (debit) | Scalp or leg out (sell calls on rises, puts on falls); exit when volatility looks set to ebb | 281-289 |
| Short straddle | Sell call + put, same strike | IV extreme against realized and its history; range expected | Unlimited; needs margin | Hedge or leg out; buy back for 0.05-0.10 before expiry; take profits early | 289-295 |
| Long strangle | Buy out-of-the-money call + put | As the straddle, cheaper, lower Greeks | Defined (debit) | As the straddle | 296-300 |
| Short strangle | Sell out-of-the-money call + put | Premium to expire inside a range; pick the expiry with the highest theta | Unlimited; needs margin. He says: buy wings (iron condor) | Watch delta and gamma; never sell for a dime | 300-303 |
| Call backspread | Sell 1 lower call, buy 2 higher calls | Buying cheap IV via skew, to scalp gamma; not to hold | Defined (max loss at the long strike); my note: the broker holds the embedded credit spread's width | Under-hedge on weakness ("lean short") | 304-310 |
| Ratio vertical | Buy 1 lower call, sell 2 higher calls | Moderate rise to the short strike with low volatility | Unlimited above; naked call; needs margin | Buy back some shorts if a rally threatens | 310-314 |
| Risk reversal (skew) | Sell put, buy call, short stock | Skew stretched far beyond normal | Naked put; needs margin | Vega is wrong-way on both sides | 318-319 |

## Testable rules for SPY / SPX

| Rule precise enough to code | Fits the no-margin rule? (else nearest defined-risk version) | Matches something already tested? | Data needed |
|---|---|---|---|
| One-standard-deviation iron condor: short strikes at price +/- (IV/16) x sqrt(trading days) x price, fixed-width wings, 20-45 trading days out (the book's 1- or 2-month options; its example is 35 trading days), hold to expiry or to a profit / loss stop (pp. 193-195) | Yes, defined risk | Not this horizon. The same-day and next-day iron butterfly tests were flat to negative after spreads; the book itself predicts a loser after the bid-ask unless filtered | SPX chain with quotes, 20-45 trading days out |
| Filter for the above: enter only when IV minus 30-day realized volatility is positive and IV has risen with realized flat (pattern 4), or both flat with IV above realized (pattern 5) (pp. 270-272); skip weeks with FOMC / CPI (p. 187) | Yes | No | VIX or at-the-money IV, daily closes, event calendar |
| Iron condor repair: when the price has moved 60% of the way to a short strike, compare (a) hold, (b) close all, (c) close the tested spread and buy back the untested short if it is 0.10 or less (pp. 196-197) | Yes | No | Same chain, intraday or daily |
| Credit spread early exit: after a fast favourable move, buy back the short leg when it is worth about 15% or less of the price it was sold at (book: 0.55 against 3.70, which is about 18% of the 3.00 credit) and keep the long wing to expiry (p. 165) | Yes | No | Chain quotes |
| Debit call spread on dip-buy days with the short strike at the expected target and the expiry equal to the holding horizon, held to expiry, against the single call (p. 162: spread +233% against +170% at expiry, but +163% against +178% if the move is early) | Yes | Partly: spreads on the dip-buy days earned less than calls when sold after 1-5 days, which is what p. 162 predicts for early exits. Holding to a short-dated expiry is untested | SPY chain on signal days, expiries 3-7 days out |
| Directional call butterfly on dip-buy days: centre at the target (for example +1 standard deviation), wings equal, expiry = horizon (pp. 188-190) | Yes | No. Same-day long butterflies lose, but that is a neutral, not directional, use | SPY / SPX chain |
| Call diagonal on dip-buy days: buy a 2-4 week call slightly in the money, sell a 2-5 day call at the target strike (pp. 223-225) | Yes (long leg expires later) | No | Chain with two expiries |
| Long at-the-money calendar: sell 1-5 day, buy 2-4 week, only when the long leg's IV is in the lower third of its 12-month range and no event falls before the short expiry (p. 205) | Yes | No | Chain, 12-month IV history |
| Term-structure calendar: enter when front IV exceeds back IV by X points with no event before the front expiry (pp. 212-214); record each leg's IV change | Yes | No | Same |
| Pre-event volatility purchase: buy an at-the-money straddle 3 trading days before FOMC / CPI at the close and sell at the close before the event (pp. 243-246) | Yes | Not directly. Same-day straddles lose at every hour; this is a multi-day IV-rise bet. The book's theta arithmetic says entry earlier than a few days loses | SPX chain with expiries after the event, event dates |
| Post-event crush sale: sell an iron butterfly at the close before an event, buy back next morning (defined-risk form of pp. 237-243) | Yes as an iron butterfly; the book's version (short calls + stock) is not allowed | Close match: the next-day iron butterfly test was flat at mid, -$13 after costs, 0 of 12 months. Event days only were not separated | Existing next-day data plus event flags |
| Long straddle with legging out: buy a 2-4 week straddle; each time delta exceeds a threshold sell enough of the winning side to return to zero; exit when realized volatility turns down (pp. 283-289) | Yes | Same-day version of plain long straddles loses; the legging rule and longer expiry are untested | Chain, intraday underlying |
| Buy volatility only when 30-day realized is above IV and IV is in the lower part of its 4-month range (pattern 3a, p. 270) | Yes (long straddle / strangle) | No | IV and realized history |
| Strangle against straddle for a directional burst: percent return of a +/-5-strike strangle against the at-the-money straddle on the same days (p. 299: about 50% against 25%) | Yes | Related to the finding that the dip-buy's main cost is time decay | Chain |
| Put backspread as crash convexity: sell 1 put, buy 2 lower puts for about zero cost; measure P&L by size of fall (pp. 309-310) | Defined risk, but the broker holds the width of the embedded credit spread; check it fits a $5,000 account | No | SPX / SPY chain |
| Ratio vertical 1:2 (p. 310) | No: one naked call. Nearest defined-risk form is the butterfly (add the far wing), i.e. the directional butterfly row above | - | - |
| Skew risk reversal (pp. 318-319) | No: naked put and stock. Nearest: put credit spread plus call debit spread when the 10%-out put-call IV gap is far above its norm | No | Skew history |
| IV change against price change: regress daily at-the-money IV change on return; confirm bull spreads at the short strike gain vega on rallies (pp. 173, 295) | Analysis only | No | VIX or chain IV |

## Cautions

- **Evidence is thin everywhere.** Every trade in these chapters is a constructed or hand-picked example, often with stated
  hindsight ("we have the benefit of 20/20 hindsight", p. 244). There is no back-test, sample size or win rate in the book. The
  nine chart patterns are single-stock pictures read after the fact. Treat the rules as mechanics and hypotheses, not as
  tested edges. (My view.)
- **The book agrees with the tests done here on one point.** It says outright that a non-market-maker selling a fairly priced
  one-standard-deviation iron condor is "a statistical loser in the long run" because of the bid-ask (p. 195), that long
  straddles are "a tough strategy" (p. 289), and that four legs of costs put wing spreads out of reach for active trading
  (p. 188). That matches the negative results for same-day and next-day iron butterflies, same-day long volatility, and
  narrow same-day debit spreads.
- **Dated (2008).** Monthly expiries only; "short-dated" means 3-8 weeks. Nothing covers daily expiries or same-day options.
  Interest rates of 4-5.25% (box and calendar carry numbers will differ). QQQQ, RIMM, DJX quotes; nickel option ticks;
  commissions; Regulation T against the then-new portfolio margining (2007). Weekend theta is charged as two full days
  (pp. 252, 258); real markets partly price weekends in advance.
- **Needs stock or margin.** Gamma scalping, delta-neutral option selling, synthetic straddles, his calendar adjustment
  (selling 134 shares), ratio verticals, short straddles / strangles, risk reversals and short calendars all need a stock
  position, naked options or margin. This trader cannot use them as written. The usable substitutes from the book: legging
  out of long options (p. 286), buying back short legs (pp. 165, 197, 313), and adding wings (p. 303).
- **Single-stock logic.** Earnings rush and crush, takeover spreads, FDA events and "no news pending" filters are stock
  stories. For SPX / SPY the analogues are FOMC, CPI and jobs reports, with far smaller IV moves than the 10-point crushes
  shown; do not assume the sizes carry over. (My view.)
- **Settlement differences.** Pin risk and early assignment (pp. 219, 291) apply to SPY (American, share-settled) but not to
  SPX (European, cash-settled). An SPX calendar's short leg settles in cash while the long leg stays open.
- **Approximations.** The expected-move formula uses 256 trading days and ignores drift (note 2, p. 200). The gamma P&L
  estimates assume constant gamma (p. 242); with a day or less to expiry gamma changes far too fast for that shortcut.
- **Same-day options sit at the extreme of his own rule** that shorter expiry means more gamma and less vega (p. 285): a 0DTE
  position is almost all gamma and theta, so his vega-based trades (calendars for IV, pre-event IV purchases, crush sales)
  do not translate to same-day expiries; they need at least several days to expiry. (My view.)
- **Misprints noticed.** p. 181 labels the long iron butterfly example "Short"; p. 199 labels two condor call legs as puts;
  p. 213 labels the RIMM 165 calls as "50 calls" and uses 46 where 45 was quoted; p. 218's last two table columns (51.50,
  52.00) are inconsistent; p. 293 labels a credit as "Net debit"; p. 312's 1-by-3 credit of 0.05 does not match the prices.
  The p. 302 theta figures for later months are printed with a minus sign. None changes a rule.
- **Vague threshold.** "IV above realized by between 2 and 20 percent" (p. 303) gives no units and no evidence. The p. 273
  figures (1-3 points normal, 7-10 unsustainable) are for individual stocks; index IV normally sits several points above
  realized for long periods, so the stock thresholds would trigger too often on SPX. (My view.)
- **The "free call" roll** (pp. 208-211) assumes the stock sits at the strike for months; the author himself calls it
  "Russian roulette".
