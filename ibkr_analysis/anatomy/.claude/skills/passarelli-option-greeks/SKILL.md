---
name: passarelli-option-greeks
description: Dan Passarelli's "Trading Option Greeks" (2008) - how delta, gamma, theta, vega and rho change with strike, time and volatility, and how they drive single options, vertical spreads, butterflies and condors, calendars, straddles and realized-against-implied volatility trades. Load for questions about option Greeks, expected-move arithmetic, strike or expiry choice, spread against single option, what an iron condor or butterfly really risks, or when planning a test of a Greek-based rule on SPY / SPX options.
---

# Passarelli: Trading Option Greeks (1st ed., Bloomberg Press, 2008)

## 1. What it is and how far to trust it
- A tutorial on why an option position makes or loses money, by a former CBOE floor market maker (1998-2005) turned teacher (pp. xiv, 314).
  He calls it a "how-come" book, not a trading system (pp. viii, xviii).
- **Mechanics** (Greeks against strike, time, volatility; parity; expected move): standard option arithmetic on model tables. Reliable.
- **Trades**: every one is a hand-built or hand-picked single-stock case (2006-2007 prices), some read with stated hindsight (p. 244).
  No backtest, sample size or win rate anywhere. Costs are left out of nearly every sum (p. viii). Floor stories are anecdotes.
- **Dated (2008)**: monthly expiries only; the shortest cases are 7 days (gamma, p. 36) and the last ten days (theta, p. 42); SPX is
  a.m.-settled (pp. 9-10). Nothing on same-day or next-day options: effects carry over in direction, not in size (note-writer's view).
- **The notes**: a checker compared both files with the page scans. Numbers and pages matched; the fixes were wording (rules stated more
  absolutely than the author states them). Two values were read off charts (7-day ATM gamma, ATM gamma at 38% volatility).

## 2. Map of the reference files
| File | Chapters (printed pages) | Open it for |
|---|---|---|
| `references/part1.md` | Intro, Ch. 1-8 (pp. viii-154, plus p. 157) | Each Greek by strike / time / volatility (Ch. 2); historical, implied, expected volatility, IV / 16, term structure, skew (Ch. 3); ITM / ATM / OTM call comparison, buyer's rules (Ch. 4); naked and covered selling, stop conversion, "Would I Do It Now?" (Ch. 5); parity, synthetics, conversion, box (Ch. 6); rho (Ch. 7); dividends, early exercise (Ch. 8) |
| `references/part2.md` | Ch. 9-17 (pp. 158-325) | Vertical spreads (Ch. 9); butterflies, condors, strike selection, iron condor repair (Ch. 10); calendars, diagonals (Ch. 11); implied volatility around events (Ch. 12); gamma scalping, realized volatility (Ch. 13); nine volatility-chart patterns (Ch. 14); straddles, strangles (Ch. 15); backspreads, ratio spreads, skew (Ch. 16); discipline, order entry (Ch. 17) |

## 3. The rules that matter most (small account, SPY / SPX, no margin)
These are the book's statements, restated with their pages: model arithmetic, the author's opinion or single examples. None
is tested here unless section 5 says so, and none is a recommendation.

**Greeks in the last days before expiry**
- Delta: less time (or less volatility) pushes in-the-money deltas to 1.00 and out-of-the-money deltas to 0; more of either pulls all
  deltas toward 0.50. 50-strike call one month out, stock 48 / 50 / 52: 0.32 / 0.53 / 0.73. At expiry: 0 / 0.50 / 1.00, "either stock or
  not" (pp. 29-31). Delta as the chance of finishing in the money is a shortcut he calls imprecise (pp. 28, 52).
- Gamma: highest at the money (ATM), short-dated, at LOW volatility. QQQQ at 44: ATM gamma about 0.093 at 92 days, about 0.35 at 7 days
  (about four times); strikes below 41 and above 48 had none at 7 days (pp. 35-37). Doubling volatility roughly halves it (p. 37, chart).
- Theta: one day on a seven-day week; check what the platform shows (p. 38). ATM call on a $70 stock, days left 10 / 5 / 4 / 3 / 2 / 1:
  0.075 / 0.106 / 0.118 / 0.137 / 0.171 / 0.443. The last day takes all that is left (0.44) (p. 42). Only time value decays (pp. 39-40).
- Vega: per 1 point of IV, equal for the call and put of one strike, highest ATM (p. 43). ATM vega 0.094 at 12 weeks, 0.055 at 4, 0.028
  at 1 (p. 45). A $0.10 price change is 1 IV point at 240 days, 3 at 21, about 7 at 7 (pp. 68-69). Quote width in IV = (ask - bid) / vega (p. 63).
- Gamma and theta come as a pair: long options +gamma / -theta, short options the reverse; bigger gamma tends to bring bigger theta. He
  rates this the most important consideration for many strategies (p. 93). Shorter expiry = more gamma, less vega (p. 285). Higher IV
  buys less gamma per dollar of theta: 2.80 gamma for 0.50 theta at 25% IV, 1.40 for 0.90 at 50% (pp. 253-254).
- Anecdote, no data: market makers "take the day out" around midday and price much of the weekend by Friday afternoon (pp. 38-39). His
  own gamma-scalping diary still charges the weekend as two full theta days (pp. 252, 258).

**Expected move and price-change arithmetic**
- One-day move (1 standard deviation, about 68%) = IV / 16. N trading days: (IV / 16) x sqrt(N). IV 32% = 2% a day, 9.38% over 22 days
  (pp. 61-62). 68 / 95 / 99.7% inside 1 / 2 / 3 standard deviations, normal assumption (p. 56).
- In points: (IV / 16) x sqrt(trading days) x price. SPX 1530, IV 12.4%, 35 trading days = about 70 points; short 1460 puts and 1600
  calls have about a two-thirds chance (pp. 193-194). A traders' approximation: 256 days, no drift (note 2, p. 200).
- Option price change = average delta x move, about (delta + gamma / 2) per $1 (pp. 32-34, 100). Stop conversion: underlying move =
  option price change / (delta + gamma / 2), e.g. 0.45 / (0.341 + 0.0775) = $1.08; measure from the side of the quote you must trade on
  (pp. 96-97). The shortcut fits moves near $1; delta x m + 0.5 x gamma x m^2 is the note-writer's general form, not the book's.
- P&L by Greek: delta x move; gamma x move^2 / 2; theta x days (weekends count); vega x IV change (pp. 241, 245).

**Strike choice for a directional trade** (one example: DIS 35.10, 44 days, 19% IV, pp. 71-83)
- ITM 32.50 call: 3.00, delta 0.862, gamma 0.079, theta -0.010, vega 0.026. Only its 0.40 of time value (13% of the premium) can be lost
  to time and IV; it behaves like stock (pp. 81-83).
- ATM 35 call: 1.10, delta 0.570, gamma 0.166, theta -0.013, vega 0.048. For a short hold: delta first, theta second, vega third
  (pp. 73-77). Stock flat for three of the six weeks: about 30% of the premium gone (p. 74).
- OTM 37.50 call: 0.20, delta 0.185, gamma 0.119, theta -0.007, vega 0.032. Needs a large fast move THROUGH the strike; finishes below
  the strike more than four times in five. After three weeks: +150% at stock 37, +420% at 38, a small loss at 36 (pp. 77-81).
- Buyer's rules: budget the decay before entry; look at theta on the planned exit day; average daily theta = premium lost / days; leave
  before the last stretch; act fast if the move is late (pp. 85-86). He gives no fixed number of days.
- "Would I Do It Now?": if you would not open the position today at today's prices, close it (pp. 97, 169, 323).
- IV usually falls on rallies and jumps on declines: a winning call gives back under 0.10 for a 5-point IV fall in his example (pp. 65-66, 75-76).

**Spread against single option**
- Every vertical: +gamma / +vega / -theta near the long strike; -gamma / -vega / +theta near the short strike; near pure delta midway.
  Full profit needs the price AT the short strike AND time to pass (pp. 160-161, 172).
- AAPL 99.45, 45 days: 100 call at 3.70 against the 100-110 call spread at 3.00. Spread delta about 30% lower (0.358 against 0.523),
  theta and vega about 60% lower (p. 160). Held to expiry at 110: call +170%, spread +233%. Same move with 15 days left: call +178%
  (10.28), spread +163% (7.88). A fast move favours the single option; holding to expiry favours the spread (pp. 161-162).
- XOM bear put spread at 1.30: a one-day $5 drop earns about 1.80 (+138%) of a possible 3.70; the rest needs time at the short strike (p. 169).
- A credit call spread equals the debit put spread at the same strikes and expiry; under Reg T both tie up cash (p. 175). Box value =
  strike width minus interest (pp. 129, 177). OTM options have tighter markets than ITM; costs repeat on every leg and roll (pp. 184, 219).

**What a short iron condor or butterfly really risks**
- UPS 70.65: 65-70-75 butterfly for 2.00 makes 3.00 only at exactly 70; break-evens 67 / 73. The 60-65-75-80 iron condor for 0.65 risks
  4.35; break-evens 64.35 / 75.65 (pp. 182-186). An iron butterfly on the same strikes has the same risk (p. 184).
- A one-standard-deviation iron condor wins about two times in three but often risks $4-$5 per $1. At fair value it breaks even; after
  the bid-ask it is "a statistical loser in the long run". Sell it only when you expect realized volatility below implied (pp. 194-195).
- Too close: QQQQ 45-46-47-48 for 0.59 (risk 0.41, 2.18-wide range), judged a likely loser. Too far: DJX 120-123-142-145 pays 0.10
  against 3.00 (pp. 191-193). Vega is small: these are break-even trades, and four legs of costs make them poor tools for trading IV (p. 188).
- In trouble (stock 90 to 93, loss $300 of a possible $4,200): close all; or buy back the cheap untested short (0.07); or close the
  tested spread; or buy back only the tested short to turn directional. With no opinion you "shouldn't have a position" (pp. 196-197).
- Sellers win often and lose big (p. 90). "Losses from rising vega are temporary"; gamma losses can be "permanent and profound" (p. 301).
  Buy wings, never sell for a dime, buy shorts back at 0.05-0.10 instead of carrying pin risk (pp. 291, 303).
- A directional butterfly pays only with time: an immediate jump to the target earns about 0.30 of a possible 4.15 (pp. 188-190).

**Realized against implied volatility**
- The IV paid is the break-even realized volatility: long gamma must earn its daily theta from movement (pp. 249-254).
- Single-stock rule of thumb: an implied-realized gap of 1-3 points can last a long time; 7-10 points cannot last without a reason
  (p. 273). For selling he wants IV above realized "by between 2 and 20 percent", units not stated (p. 303). Index IV normally sits
  above realized for long periods, so these would trigger too often on SPX (note-writer's view).
- IV reverts to its own range, measured over 3-12 months, but the range can shift for years: SPX 10-13% in late 2006 against 20-30% in
  1998-2003 (p. 64). Front month below later months when volatility is falling, above when rising (pp. 67-69).
- "Rush and crush": IV rises into a known event and collapses after. A straddle bought just before is bought "after the rush and before
  the crush" (pp. 236, 285). Theta sets how early to buy: 14 days x $64 = $896 of decay against $480 saved (p. 246).
- His long straddle made money only from one or two volatile days around one event; without them "a certain loser" (p. 289).
- Apart from interest-rate strategies and perhaps some arbitrage, every option trade is a volatility trade; if volatility is priced
  efficiently neither buyers nor sellers have a built-in edge (pp. 88-91). An argument, not a measurement.

## 4. Strategy cards
**Allowed (long options, defined-risk spreads).**

| Card | Structure | When the author uses it | Exit / adjustment | Page |
|---|---|---|---|---|
| Long ATM call or put | 1 option near the money (delta about 0.55) | Directional view over about 3 weeks | Planned time exit; act fast if the move is late | 71-77, 83-87 |
| Long OTM call | Delta about 0.19 | Large fast move expected; small outlay | Needs the price through the strike soon; loses most of the time | 77-81 |
| Long ITM call | Delta about 0.86, little time value | Most direction, least time and IV risk | Acts like stock; large premium | 81-83 |
| Bull call / bear put spread (debit) | Buy nearer strike, sell further, same expiry | Moderate move to the short strike, with time to wait | Hold toward expiry for full value; if the short strike is reached early ask "would I do it now?" | 158-162, 166-169 |
| Bear call / bull put spread (credit) | Sell nearer strike, buy further | Income; price expected to stay beyond the short strike | After a fast favourable move buy back the short leg only, keep the cheap long leg | 162-166, 169-172 |
| Long butterfly / short iron butterfly | +1 / -2 / +1, or put spread + call spread sharing the short strike | Price expected to sit at the middle strike; no events | Judge by break-evens; iron form may have tighter markets | 180-184 |
| Short iron condor | Put credit spread + call credit spread | Flat chart, no ADX / MACD trend, no scheduled event; indexes gap less (pp. 187, 190-191); 1-2 month options; shorts about 1 standard deviation out; only if realized expected below implied | The four repair choices in section 3 | 185-197 |
| Directional butterfly | OTM butterfly centred on the target | Price target 1-2 months out, trending low-volatility stock | Needs time; overshoot loses | 188-190 |
| Long calendar | Sell near ATM option, buy later one, same strike | Price at the strike at near expiry; back-month IV in the lower third of its 12-month range; no event ("Buy low, stay low") | He flattens delta with stock (not allowed here); otherwise close when price leaves the range | 201-208, 214 |
| Directional calendar / diagonal | Calendar at a strike away from the price; diagonal = later lower-strike long call, near higher-strike short call | Slow move to the short strike by the near expiry | Too fast or too far loses; use the OTM side | 216-219, 223-225 |
| Double calendar / double diagonal | Two calendars or two diagonals around the price | Tight range for a month | No fixed break-evens; judge by how much movement the negative gamma can stand | 220-223, 226-228 |
| Long straddle / strangle | Call + put, same strike or OTM pair | Big move expected before it is priced; front IV cheap | Leg out: sell calls on rises, puts on falls; exit when volatility looks set to ebb | 281-289, 296-300 |
| Call / put backspread | Sell 1, buy 2 further out | Buying IV to scalp gamma, not to hold ("a very hard way to make money") | Loss capped at the long strike; note-writer: the broker holds the embedded spread width | 304-310 |

**Outside the owner's rules (margin, naked options or stock), with the nearest defined-risk form**
- Naked call (pp. 94-98) -> bear call spread. Naked put, cash-secured put at SPY size (pp. 98-103) -> bull put spread.
- Covered call, covered put (pp. 103-109; stock or short stock) -> bull put spread, bear call spread. Protective put (pp. 21-22) ->
  long call. Both by parity (p. 115).
- Short straddle (pp. 289-295) -> short iron butterfly. Short strangle (pp. 300-303) -> short iron condor (his own advice, p. 303).
- Ratio vertical 1:2 (pp. 310-314, one naked call) -> butterfly (add the far wing). Risk reversal (pp. 318-319) -> put credit spread
  plus call debit spread. Both substitutes are the note-writer's.
- Gamma scalping, delta-neutral option selling, synthetic straddle (pp. 232-259, 295-296; stock hedge) -> legging out of long options (p. 286).
- Synthetic stock, conversion, reversal, jelly roll, dividend play, short calendar (pp. 117-130, 147-148, 214-216): no defined-risk form
  in the notes. The box (pp. 127-129) is defined risk but only a financing trade.

## 5. What our own tests say (real bid / ask quotes)
| Book's claim | Our test | Status |
|---|---|---|
| Long straddles are "a tough strategy"; shorter expiry is all gamma and theta; the last day takes all time value (pp. 42, 285, 289) | Buying same-day volatility (straddles, long butterflies) loses at every hour of the day, SPY 2016-2023 | Agrees |
| A fairly priced iron condor is a long-run loser after the bid-ask unless realized comes in below implied (pp. 194-195) | Selling a same-day $2 iron butterfly: negative to break-even after the spread; the late-day version failed on SPX quotes | Agrees. The book's own 1-2 month, one-standard-deviation condor is untested |
| IV is crushed after an event: sell just before, buy back next morning (pp. 237-243; his form is short calls hedged with stock, outside the owner's rules). Decay is marked into prices ahead of the close and the weekend (pp. 38-39, anecdote) | Next-day iron butterfly sold at the close, bought back next morning (Nov 2025 - Oct 2026): flat at mid prices, -$13 a butterfly after spread and fees, 0 of 12 months positive | No edge over all nights. Not split by weekday or event day, so the event-only version is untested |
| A fast move favours the single option; costs repeat on each leg (pp. 162, 219) | Narrow debit spreads on same-day signals: worse than the single option (two extra crossings) | Agrees |
| A spread beats the call only if held to expiry (p. 162); decay must be budgeted (pp. 74, 85-86) | Buying SPY calls on multi-day dips (2-day RSI low), held 1-5 days, works on paper so far; time decay costs half of the directional gain; spreads and credit spreads on the same days earn less | Agrees for early exits. Holding a spread to a short expiry is untested |
| ITM call: only the time value can decay; behaves like stock (pp. 81-83) | Stock-replacement (deep ITM) calls: steadier, lower return per dollar at risk | Agrees |
| Higher IV buys less gamma per dollar of theta (p. 254); buy calendars when IV is low (p. 205) | The dip-buy calls are best when VIX >= 30 | Do not stretch the book into "buy options only when IV is low": direction mattered more in that test |
| Chart prompts (ADX / MACD, CCI, Bollinger Bands) offered without evidence (pp. 187, 281) | Intraday reversal signals (Bollinger + RSI), MACD + KDJ, opening-range breaks, dealer-gamma regimes, late-day momentum, minute-data direction models: no usable edge on same-day options | Not the same tests; the book's prompts stay unproven |
| No built-in edge to buying or selling options (pp. 90-91) | The next-day butterfly was flat at mid prices and negative after costs; same-day buying and selling of volatility both failed after the spread | Consistent: an argument in the book, a measurement here |

The only thing working on paper here is the dip-buy call. It does not come from this book; the book only explains its costs.

## 6. Untested rules worth testing
Numbers the book does not give are marked "ours". More coded rules (stop on the underlying, quote-width filter, Friday decay, SPX box
check, condor repair, call diagonal) are in the "Testable rules" tables of both reference files.
1. **Strike choice on dip-buy days** (pp. 71-83): on each signal buy the 0.85-, 0.55- and 0.20-delta call, same expiry, hold 1-5 days.
   Compare return per dollar at risk, win rate, share of gain lost to decay. Data: SPY daily chains with bid / ask and deltas.
2. **Days left at exit** (pp. 42, 74, 86): require N days to expiry on the planned exit day; N = 2, 5, 10, 20, 40 (ours). Data: chains.
3. **Debit call spread held to expiry** (p. 162): on dip-buy days, long ATM call, short call at price x (1 + (IV / 16) x sqrt(days))
   (target ours), expiry 3-7 days out (ours), held to expiry, against the single call. Data: SPY chain on signal days.
4. **Directional call butterfly** (pp. 188-190): same days, centre at the +1 standard deviation target (ours), equal wings, expiry =
   holding horizon. Data: SPY / SPX chain.
5. **One-standard-deviation iron condor with a volatility filter** (pp. 193-195, 270-272): shorts at price +/- (IV / 16) x sqrt(trading
   days) x price, 20-45 trading days out, fixed wings; enter only when IV minus 30-day realized is positive and realized is flat; skip
   FOMC / CPI weeks (p. 187; event list ours). Data: SPX chain, daily closes, event calendar.
6. **Credit spread early exit** (p. 165): after a fast favourable move buy back the short leg when it is worth X% of its sale price (book
   example 0.55 against 3.70; scan X = 10-20, ours) and keep the long wing to expiry. Data: chain quotes.
7. **Pre-event IV purchase** (pp. 243-246): buy an ATM straddle expiring after the event at the close 3 trading days before FOMC / CPI;
   sell at the close before the event. Data: SPX chain, event dates.
8. **Low-IV calendar** (pp. 205, 214): sell a 1-5 day ATM option, buy the 2-4 week one (expiries ours), only when the long leg's IV is in
   the lower third of its 12-month range and no event falls before the short expiry. Data: chain, 12-month IV history.

## 7. How to use this skill
1. Answer from the reference notes, not from memory. Open the file the map points to (each has key rules, chapter notes, formulas,
   strategy cards, testable rules, cautions). Give the printed page for every rule and number.
2. Say what kind of claim it is: model arithmetic, the author's opinion, a floor anecdote, or one hand-picked example. Nothing is "proven".
3. If a test in section 5 covers the idea, give that result beside the book's claim. If none does, say "untested".
4. Turn any naked, stock-backed or margin position into its defined-risk form (section 4) before discussing it for this account: about
   US$5,000, long options and defined-risk spreads only, no margin, no standing stock position.
5. Mark what is dated: nothing under 7 days to expiry; 2006-2007 stocks, rates of 4-8%, old margin rules. Early exercise, dividends
   and pin risk apply to SPY (American), not to SPX (European, cash settled).
6. Keep the notes' flags: chart-read values, the unitless "2 to 20 percent" (p. 303), book misprints, and "my view" lines (not the author's).
7. A new idea gets a written test plan before any result: trade fixed, fills at bid / ask, pass rule set in advance.
8. Research only. Nothing here is trading advice.
