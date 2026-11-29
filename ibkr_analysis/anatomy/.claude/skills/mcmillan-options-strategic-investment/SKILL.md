---
name: mcmillan-options-strategic-investment
description: Rules, formulas and strategy cards from Lawrence G. McMillan, "Options as a Strategic Investment" (5th ed.), each with its printed page, sorted for a small no-margin trader of SPY / SPX options and set beside this project's own test results. Load it for questions on which option to buy and how to manage it, a spread against an outright option, index option settlement, whether implied volatility is cheap or dear, position sizing, or what McMillan says about any option strategy.
---

# McMillan, "Options as a Strategic Investment" (5th ed.)

Research notes, not advice. Reader: one private trader, about US$5,000, SPY / SPX options, long options and defined-risk spreads only, no margin, no stock position. Page numbers are the book's printed pages.

## 1. What the book is and how far to trust it

- A 1,000-page manual of every listed-option strategy: stock options (ch. 1-27), the mathematics (ch. 28), index options and futures (ch. 29-35), volatility trading (ch. 36-41), taxes and a final ranking (ch. 42-43).
- **Evidence is weak.** Nearly every example is an invented stock "XYZ" at round prices. There are no back-tests. Most tables are model values with no bid / ask spread (p. 723). Words such as "attractive" or "positive expected return" are the author's judgment.
- Counted data appear in few places: fat tails in 2.5 million stock-days, 1993-2000 (pp. 745-748; stocks, bull market); OEX options dearer than the volatility that followed, 1999 (pp. 693-694; one chart); cost of SPX puts 1997-2010 (pp. 922-923); monthly VIX call buying 2006-2011 (pp. 915-917); "65-70% of options have value at expiry" (p. 123; his own unpublished study).
- **Dated:** margin formulas, commissions, the $2,000 spread minimum, monthly third-Friday expiries, OEX as the main index option, circuit breakers (pp. 502, 542-543), VXO / XIV / TVIX, US tax law of about 2012 (ch. 42). The book never discusses weekly or daily expiries.
- **Written for stock options.** Rules in "strikes" (5-10 points on a $30-60 stock) or in months must be turned into percent, delta or days before use on SPY / SPX.
- **The book disagrees with itself.** Premium selling ranks first and option buying last (pp. 976-977), yet he also says buyers do better than commonly believed, sellers should think twice (pp. 744, 750-751), and limited-profit, large-risk positions are inferior (p. 765). Bull spreads suit slow rises (pp. 164-166), are inferior when options are fairly priced (p. 765), yet in-the-money debit spreads outrank outright buying (p. 977). The butterfly is attractive (p. 190) and "not overly attractive" (p. 325). Index gaps are "almost nonexistent" (p. 128), yet 1987 and 2008 (pp. 507-509). The index skew is called wrong (pp. 794, 798) against his own fat downside tail (pp. 745-752).
- **Notes quality.** Five of the six files were checked against the scan: 311 claims, 37 corrected, nearly all wording, attribution or missing margin tags rather than numbers. `part2b.md` came with no checker report. Tables rebuilt from a garbled scan are marked in the notes. Weakest area: the Appendix C formula list in `part5.md`. Four items carry "(not verified against the scan)".

## 2. Map of the reference notes (`references/`)

| File | Chapters (pages) | Open it for |
|---|---|---|
| `part1.md` | Preface, ch. 1-11 (pp. 3-208) | Definitions, decay, assignment; call buying and delta choice (ch. 3); managing a long call; bull and bear call spreads; spread against outright call (ch. 7); calendars; butterfly; covered and ratio writing |
| `part2.md` | ch. 12-26, ch. 27 to p. 425 (pp. 209-425) | Backspreads, diagonals; put buying and put spreads; long and short straddles and strangles; iron butterfly and condor; call plus put credit spread; calendar combinations; LEAPS; the T-bill / option sizing plan (ch. 26) |
| `part2b.md` | End of ch. 27 (pp. 425-446) | Box spread, put-call parity, pin risk; quote-check rules; merger and pairs arbitrage |
| `part3.md` | ch. 28-34 (pp. 447-653) | Black-Scholes, historical and composite implied volatility, probability, expected return, ranking purchases; index options: cash settlement, European / American, a.m. settlement; futures fair value; put-call ratio; commodity skew |
| `part4.md` | ch. 35-40 (pp. 654-861) | The implied-volatility percentile method; how volatility changes each strategy; fat tails; touch against finish probability; index skew trades; the Greeks |
| `part5.md` | ch. 41-43, appendices (pp. 862-1048) | VIX, its futures and options; VIX signals for stocks; VIX / SPY hedge; tax summary; the "best strategy" ranking; formula appendix |

Every file has the same six sections: key rules, chapter notes, formulas table, strategy cards, testable rules, cautions.

## 3. Rules that matter most for this account

These are the book's rules, restated with their pages. They are the author's opinion unless marked as counted data, none is tested here unless section 5 says so, and none is a recommendation.

**Which option to buy**
- Delta by holding time (pp. 91-93): the shorter the hold, the higher the delta. Day trade: the underlying itself (a stock position: outside the owner's rules), or a call of delta .90 or more. Hold one to two weeks: short-term in-the-money call, delta above .80. Several weeks to a couple of months: at the money. Long term: slightly out of the money or long-dated.
- Options are poor day-trading tools: wide bid / ask spread, weak response to small moves (p. 91).
- Never pick an option because its dollar price is low (p. 87). Out-of-the-money calls are generally not recommended (p. 93). In the money wins on a modest move, out of the money only on a large one (p. 87).
- Expiry (pp. 87-88): the middle expiry is often best. Sure of an immediate move: short-term. Unsure of timing: longest. Never an out-of-the-money call with one week left.
- Puts (pp. 244-245): prefer in the money unless a very large fall is expected. Buy the longer expiry when it costs little more. A put moving from out of to in the money gains slowly (pp. 233, 244).
- Ranking (pp. 93-95, 466-469): price each option after a 0.7 standard deviation move over a fixed 30 / 60 / 90 day hold, never at expiry. Up price = p x e^(0.7 x v x sqrt(t)); down price = p x e^(-0.7 x v x sqrt(t)); reward / risk = % gain / % loss. Percent gain alone picks at- or slightly out-of-the-money strikes. Reward / risk picks in-the-money strikes (p. 467).
- A model mispricing of 10-20 cents is not a reason to buy (pp. 95-96).
- The morning after a large down day puts are "notoriously overpriced": do not buy them at the open (p. 509).

**Managing a long option**
- Loser: sell it. Use a mental stop on the chart of the underlying, not a stop order on the option (pp. 29, 97).
- Loser repair (pp. 102-105): sell 2 of the calls held, buy 1 at the next lower strike, for about even money. His example: break-even 38 to 33, same risk, profit capped at 2 points. Put mirror: break-even 42 to 47 (pp. 252-253). Only for zero or a small debit.
- Winner, four tactics (pp. 98-101): liquidate; roll up (take out the cost, buy higher strikes); sell the next strike against it (a spread at zero cost); do nothing. Selling the next strike is never the worst. For puts a fifth: buy the opposite option (pp. 247-251).
- Each tactic is a bearish act on a bullish position. In a strong trend the best result is to hold with a trailing stop, such as the 20-day moving average of the underlying (p. 101). In a choppy market sell one third to one half (p. 97).
- Consider closing when the open profit exceeds the expected profit of holding the next 30 days (p. 480). Sell, do not exercise (pp. 97, 247).

**Spread or outright option**
- Bull call spread: break-even = lower strike + debit; maximum profit = strike difference - debit; maximum loss = debit (p. 162). Put bear spread: break-even = higher strike - debit (p. 317). Credit spreads: maximum profit = credit; risk = strike difference - credit (pp. 175, 320).
- Quick move: buy the option. Slow, moderate move held to expiry: the spread wins (pp. 164-166, Table 7-2). Stock 32 to 35 in a day: the call gains 2.50, the 30 / 35 spread gains 1 (p. 165).
- A centred call spread has negative vega. The 90 / 110 spread, stock 100, 4 months: 10.54 at 20% volatility, 8.30 at 80% (p. 724). Stock +30% in 30 days at 80% volatility: the spread makes about 5 points (p. 727). It reaches full width only near expiry (pp. 587, 725-726). His verdict: "in most cases" buy the call or put (p. 733).
- If a spread is used: wide strikes (pp. 165, 727). Short strike no further above the price than 2 x the at-the-money call's time value (p. 164). Both strikes out of the money is "deceptive" (p. 163).
- Price every spread from bid and ask, one order, no legging in (p. 159). Expect 4.80-4.90 for a full-value 5-point spread (p. 166).
- Same strikes and expiry: call spread + put spread = strike difference (p. 332). A debit spread and its twin credit spread are one trade; the credit spread saves no buying power (pp. 319-320).
- Bearish: the put spread widens faster than the call spread on a quick fall (pp. 317-319). In a fast fall the outright put is "probably superior" (pp. 733-734).

**When options are dear: call plus put credit spread** (pp. 328-330, 728-731)
- Use: strongly bullish while calls are overpriced, for example just after a plunge.
- His example: stock 100. Buy the 100 call at 10. Sell the 90 put and buy the 80 put for a 3 credit. Net debit 7. Maximum loss 17, below 80. At 87 the loss equals the lone call's 10, so it beats the call above 87 at expiry, and above about 95 after 30 days. Capital $1,700 against $1,000. Put a stop on the whole position.
- Risk he names: in a fast fall a put credit spread is hit by price and by rising volatility together (p. 733).
- Bearish mirror: buy the 80 put at 8, sell the 90 call at 4, buy the 100 call at 2: cost 6, risk 16 (pp. 330-331).
- The two chapters print different put prices (6 and 3 on p. 329; 5 and 2 on p. 728). The net figures agree.

**Index option settlement facts**
- Cash settled: (settlement value - strike) x $100 for a call, the reverse for a put. No position is left (p. 493).
- SPX is European: no early assignment, so a spread keeps its defined risk to expiry (p. 494). In American cash-settled options (OEX) an assigned spread lost $624 against a $300 "maximum" (p. 496).
- Standard third-Friday SPX: trading stops Thursday. The settlement value is built from each stock's Friday opening trade and can differ sharply from Thursday's close (pp. 501, 539).
- Deep in-the-money European puts trade below intrinsic value by about the carry on the strike (pp. 494, 606).
- Where the options price the index: forward = strike + call - put (pp. 518, 639). Change in call - change in put = change in the underlying; if not, a quote is stale (p. 634).
- SPY is American and settles in shares. A short leg with 0.10 or less of time value, or bid below parity, is at risk of assignment (pp. 477, 495). Any option one cent in the money at expiry is exercised (p. 18). So a SPY spread keeps its defined risk only if it is closed before that (the note-writer's inference, not a line in the book).
- Not in the book (verify with the exchange): the daily SPX series settle p.m. on the closing index value.

**Is implied volatility cheap or dear: the percentile method** (pp. 769-786)
1. Composite implied volatility, one number a day: each option's implied volatility weighted by volume and nearness to the money (pp. 454-457). Rank today against the last 600 trading days. At or below the 10th percentile is cheap; at or above the 90th is dear (p. 770).
2. Range test: would a return to the 50th percentile within a month at least pay for a month of decay? If not, the range is too narrow (p. 771).
3. Trend: do not buy a falling implied volatility or sell a rising one. Wait for the turn (pp. 773-775).
4. News: skip when an event explains the reading (p. 778). Never sell volatility that jumped for no public reason (pp. 700-701).
5. Second-choice screen: implied below 80% of each of the 10-, 20-, 50- and 100-day historical volatilities (pp. 771-773).
6. Probability gate on the chance of EVER touching a price: buy volatility only above 80% for a break-even; sell only below 25% for a loss price (p. 782). Volatility input: the lowest of the four historical figures when buying, the highest when selling (pp. 754-755). Endpoint formula: P(below q) = N( ln(q / p) / (v x sqrt(t)) ) (pp. 462, 758). Touching is likelier than finishing: 81% "safe" at the end was 67% never touched (pp. 759-760).
7. Past moves: the underlying made the needed percent move, in that many days, in over 90% of past windows (pp. 784-786).
- His vehicle is a straddle with several months to run, 7-10 months in his example (pp. 778-779). Vega falls from 0.098 at 3 months to 0.010 at 1 day (p. 708), so the method says nothing about same-day options.
- Selling is the dangerous side: a buyer's mistake costs some money, a seller's can be fatal (pp. 683-684, 703). His preferred volatility sale is a naked strangle (margin: outside the owner's rules, see section 4); the credit spread is his second choice (pp. 780-781).
- A calendar is long volatility: never buy one when implied volatility is spiked (pp. 734-736).

**Sizing limits**
- At most 15% of risk capital in call buying (p. 86); the same for put buying (p. 243). Chapter 43 says 15-20% of assets (p. 975).
- T-bill / option plan (pp. 407-410): annualised risk = % of assets in options x 360 / holding days. Keep the sum at 10% a year, never above 20%. Count every purchase as a possible 100% loss. Example: 2.5% of assets every 90 days.
- Iron condor: commit one third to one half of the capital set aside for it (p. 328). Calendar combinations: 15-20% of funds (pp. 347, 977). Both-strikes-out-of-the-money spreads and cheap strangles: a very small share (pp. 163, 277).

## 4. Strategy cards

**Inside the owner's rules** (long options, defined-risk spreads)

| Name | Structure | When the author uses it | Exit / adjustment | Page |
|---|---|---|---|---|
| Long call or put | One option; delta by holding time | Directional view with a timing view | Mental stop on the underlying; partial profits; four / five tactics; repair | 85-107, 241-254 |
| Bull call spread | Long lower call, short higher call | Slow, moderate rise to expiry; not for quick moves | None needed; buy back the short call when nearly worthless; never sell the long call and stay short | 157-167 |
| In-the-money call spread | Long deep in-the-money call with no time value, short near-the-money call | Covered-write aim with less capital (35 / 50 for 11, maximum profit 4) | A moderate fall can lose it all: not all funds | 163, 170-172 |
| Put bear spread | Long higher put, short lower put | Moderately bearish; leans on the index skew | Near expiry, lock value by buying the cheap call at the lower strike | 316-319, 334, 794 |
| Credit spread | Short nearer strike, long farther strike | Bear call: price closer to the lower strike (p. 176). Not a put credit spread with a strike at or in the money (p. 733) | SPY: close when the short leg has no time value. Defence usually destroys the profit, so check the touch chance first (pp. 763-764) | 173-177, 319-320, 731-733 |
| Call + put credit spread | Long call, short lower put, long put lower still | Very bullish, options dear | Stop on the whole position | 328-330, 728-731 |
| Long straddle / strangle | Call + put, several months out, ratio by delta (often 2 calls to 3 puts) | Percentile at or below 10 and every gate in section 3 passed | No small profits on one leg; roll the losing leg after a one-strike move (pp. 272-274); partial profits about 20% past a break-even (p. 783) | 268-277, 778-786 |
| Neutral calendar | Short near, long far, same strike | Quiet price, volatility low and not falling; open 8-12 weeks before the near expiry | Close at the near expiry; do nothing on an early breakout; never leg out | 178-183, 734-736 |
| Butterfly / iron butterfly | Bull spread + bear spread on one middle strike | Range-bound; maximum profit at least 3 x (better 4 x) maximum risk; wide strikes | Usually none; after a big move close the half near full value | 187-195, 323-325 |
| Iron condor | Short out-of-the-money put spread and call spread | Range view; short strikes 1 standard deviation or more away; loss = wider wing - credit | Close a side on breach, or hold and size at 1/3 to 1/2 | 326-328 |
| Call backspread | Short 1 lower call, long 2 or more higher calls, for a credit; ratio = short delta / long delta | Volatile underlying; on the index skew when the percentile is low | Maximum loss = strike difference - credit, at the long strike; take profit on a rally | 219-222, 794-798 |
| Calendar combination / diagonal butterfly | Out-of-the-money call calendar + put calendar; or short near straddle + far wings | Near options overpriced: near pair over 1/2 of far pair; straddle at least 1.5 x wings and (strike gap - credit) < credit | Hold the far pair after the near expiry; buy the straddle back for less than the credit | 334-345 |
| T-bill / option plan | About 90% in bills, 10% a year in bought options | Capped loss, open gain | Rebalance to fixed percentages each period | 403-411 |
| VIX / SPY hedge | Calls on both when the front VIX future is 2.0 or more below VIX; puts on both when 2.0 or more above. VIX options per SPY option = (SPY x its 20-day volatility) / (VIX future x its 20-day volatility), about 2 | Large gap between VIX and its future | Close on convergence and before settlement day; partial profits | 935-941 |

**Outside the owner's rules** (margin, naked options, stock or futures), with the nearest defined-risk form
- Covered call write, naked put (pp. 33-84, 278-286): in-the-money bull call spread, or put credit spread.
- Naked call (pp. 123-134): bear call spread. Rolling for credits is a Martingale: avoid (pp. 132-133).
- Short straddle or strangle (pp. 291-303, 780-783): iron butterfly or iron condor. He insists the risk be limited whatever the wings cost (p. 300).
- Ratio write, ratio call or put spread, three-strike put ratio (pp. 135-156, 197-208, 348-353): butterfly or a 1 x 1 spread. Adding a bought wing is the note-writer's construction, not the book's.
- Synthetic stock, split-strike (pp. 307-315): long option + credit spread (p. 328).
- Reverse calendar, volatility backspread (pp. 217-219, 787-790): margin. No defined-risk form with the same shape.
- Protective put, collar, reverse hedge, stock repair (ch. 4, 17; p. 168): long call, bull spread, long straddle.
- VIX futures spreads (pp. 908-915): in-the-money call in one month + in-the-money put in the other (pp. 934-935). A VIX option calendar is NOT defined risk: a 0.40 debit lost 18.30 points (pp. 892-893).
- Arbitrage, index arbitrage, portfolio hedging, futures (ch. 27, 30, 34-35): stock, futures or exchange-member scale.

## 5. What our own tests say

Tests used real bid / ask quotes. A book claim with no test beside it is unproven here.

| Book's claim (page) | Our test | Reading |
|---|---|---|
| Options are poor day-trade tools; use delta .90+ or the underlying (pp. 91-92) | Intraday reversal (Bollinger + RSI), MACD + KDJ, opening-range breaks, dealer-gamma regimes, late-day momentum, minute-data models: no usable edge on same-day options | Agrees |
| Short hold: in-the-money, high delta (p. 92); in-the-money outranks out-of-the-money (p. 977) | Stock-replacement (deep in-the-money) calls: steadier, lower return per dollar at risk | Agrees on steadier; not a higher return |
| A 1-2 week call purchase makes sense (p. 92); a VIX spike peak is a buy signal (p. 899) | SPY calls on multi-day dips (2-day RSI low), held 1-5 days: works on paper, best when VIX >= 30 | Consistent. Paper only. The VIX-peak trigger itself is untested |
| Decay dominates the buyer's results (pp. 96-97, 977) | Time decay took about half of the directional gain on the dip-buy calls | Agrees |
| Quick move: the outright option beats the spread (pp. 164-166, 727, 733) | Spreads and credit spreads earned less on the same dip days; narrow same-day debit spreads were worse than the single option (two extra crossings) | Agrees. Untested: wide spreads held to expiry on slow rises |
| Buying volatility is "the most useful strategy" (p. xix; pp. 682, 778) | Buying same-day straddles and long butterflies lost at every hour (SPY 2016-2023) | Contradicted for same-day. His version (months out, low percentile) is untested. He also says long gamma has a negative expected return (pp. 850-852) |
| Butterfly and protected straddle (pp. 187-195, 299-300); premium collection ranks first (pp. 976-977); index options "consistently overpriced" (pp. 693-694) | Same-day $2 iron butterfly: negative to break-even after the spread; late-day version failed on SPX quotes. Next-day iron butterfly (Nov 2025 - Oct 2026): flat at mid, -$13 after spread and fees, 0 of 12 months positive | Not supported in the forms tested. His case (multi-week, wide strikes, naked) is untested. Iron condors are untested |
| Sell premium only when implied volatility is very high (pp. 129, 717-718) | On dip days with VIX >= 30 the call buyer did best | One setup pointing the other way. The general claim is untested |
| Call + put credit spread when options are dear (pp. 328-330, 728-731) | Not tested. Credit spreads alone earned less on dip days | Untested |

## 6. Untested rules worth testing

Each needs a written plan first. Compare with the plain dip-buy call on the same days, as a paired difference, after spread and fees.

| # | Rule, precise enough to code | Data needed |
|---|---|---|
| 1 | Dear-option combination (pp. 328-330, 728-731). On dip-buy days with VIX close >= 30: (a) at-the-money call; (b) the same call + short put at 0.90 x spot + long put at 0.80 x spot, same expiry; (c) as (b) with puts at delta -0.25 and -0.10 and (width - credit) capped at a set share of the account. Same exit as (a), plus a stop on the whole position. Report per dollar of (call cost + width - credit) | Dip-day list, VIX closes, SPY chain bid / ask |
| 2 | Strike by ranking (pp. 91-93, 466-469). On each dip day price every call that outlives the hold at spot x e^(+0.7 v sqrt(t)) and spot x e^(-0.7 v sqrt(t)), t = the hold. Buy the best gain% / loss%. Compare with fixed delta .85, .55 and .25 | SPY chain with implied volatility and delta |
| 3 | Winner tactics (pp. 98-101). Once the call is worth 2 x its cost: liquidate; sell the strike priced nearest the original debit; roll up with the cost taken out; or hold while SPY closes above its 20-day moving average | SPY daily bars, chain quotes through the hold |
| 4 | Loser repair (pp. 102-105). When the call is down 50% and selling 2 pays for 1 call one strike lower within 0.05: do it, against holding and against exiting | Chain quotes through the hold |
| 5 | Percentile straddle (pp. 770-786). VIX (or SPX composite) at or below the 10th percentile of the prior 600 trading days, up over 5 days, range test passed, and Monte Carlo P(touch a break-even) > 80% with the lowest of the 10 / 20 / 50 / 100-day volatilities. Buy a delta-neutral straddle 3-7 months out. Exit 20% past a break-even, at the 50th percentile, or with 1 month left. The 5 days, 3-7 months and exits are coding choices, not the book's | VIX history, SPY closes, SPX / SPY chain 3-7 months out, several years |
| 6 | Gated iron condor (pp. 326-328, 755, 763, 782). Percentile at or above 90 and falling; short strikes where P(touch before expiry) < 25% (also 15%) using the highest historical volatility; 2-6 weeks. Compare "close a side on breach" with "hold to expiry". Mine: 1 standard deviation shorts (p. 327) have a touch chance near 2 x 16%, above the 25% gate, so test both | Chain bid / ask 2-6 weeks out, daily closes, VIX |
| 7 | VIX spike trigger (pp. 875, 880, 899, 906). VIX makes an N-day high after an SPX fall, then closes below it by a set amount; buy SPY calls. Version two: only when the blended front VIX-future premium is negative. N, the reversal size and the hold are free: fix them before the run. Does it add to the RSI dip rule? | VIX daily, VIX futures settlements, SPY chain |
| 8 | Call backspread on the skew (pp. 219-222, 794-796). Percentile at or below 10: sell 1 call near delta 0.40, buy 2 near delta 0.20, same expiry, net credit >= 0. Hold to expiry or exit on a rally | Chain quotes with delta, VIX |

## 7. How to use this skill

- Answer from the reference notes. Open the file named in the map, find the rule, and cite the printed page.
- Say what kind of claim it is: a formula or contract fact; the author's opinion; a hand-picked or invented example; or one of the few counted studies. Say when it is dated.
- Keep the book's numbers exact. If the notes mark a figure as garbled, rebuilt or "(not verified against the scan)", say so. Do not guess.
- Convert before applying: strikes to percent or delta, months to days, and add one bid / ask crossing for every leg and every adjustment.
- Put our own test result beside any matching claim (section 5). Never present an untested book claim as proven. Never read the book as support for buying or selling same-day volatility.
- Flag every strategy that needs margin, naked options, stock or futures, and give the defined-risk form. Say that the defined-risk form was not analysed by the author in the same detail.
- A new idea gets a written test plan before any result: rule, data, costs, comparison, and what would count as a failure.
- Label your own judgment as yours. Nothing here is advice.

## Test added after this skill was written (25 Nov 2026, Part BI)

The top untested idea above, **call plus put credit spread on fear dips (pp. 328-330, 728-731), has now been tested: not a lead.**
On the 19 fear-dip trades (real SPY quotes 2014-2025): the lone 5%-out call made +46.6% on capital at risk; the same call plus a
put credit spread 4% / 8% below made +20.6% (paired difference -26.0 points, better on 7 of 19). Per unit the combination earned
more dollars (+$311 against +$230) and won more often (79% against 74%), as the book says, but it ties up $1,580 a unit against
$447, and its worst day lost about twice the dollars. It is 32% of a $5,000 account a unit on average. Plan and result:
`D:\0dte\ibkr_analysis\anatomy\PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md`, Part BI. Do not present this idea as untested.
