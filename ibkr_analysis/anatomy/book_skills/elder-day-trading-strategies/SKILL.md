---
name: elder-day-trading-strategies
description: Notes on Andrew Elder's e-book "Day Trading Strategies (Book 2)" (2020; not Alexander Elder), a low-reliability beginner compilation on day trading stocks, forex, futures and basic options with no data behind any claim and several errors. Load it only when the user asks what this book says, or when checking a beginner rule of thumb (risk limits, event blackout, scale-out, fixed profit goal on long options) against our own tests.
---

# Andrew Elder, "Day Trading Strategies" (Book 2)

## What it is and how far to trust it
- A 46,000-word self-published e-book, 28 short chapters, written for beginners. Author "Andrew Elder" is not
  Dr Alexander Elder; none of Alexander Elder's methods are in it.
- It is a compilation: the voice and market change by chapter (US stocks, forex, European futures scalping, 2018
  crypto), some chapters do not match their titles, and parts read as machine-rewritten.
- Evidence: none. No back-test, sample size or source for any claim. Examples are single hand-picked charts.
- Errors: ATR misnamed, iron butterfly legs wrong, a "diagonal" that leaves a naked short call, a futures loss
  misstated ($25,000 printed as $50,000), bull market dated from 2019, and more (list in the notes, Cautions).
- Trust level (my judgment): low. Use it as a list of common beginner ideas to test, never as authority.
- The text has no page numbers: cite chapter and section heading.

## Strategy cards (only rules exact enough to code)

These are the book's rules restated. None has evidence in the book, none is tested here unless the test section
says so, and none is a recommendation.

**ABCD pattern (Intro).** Stock surges from A to a new high B. Wait for a pullback low C that holds above A. Buy
near C. Stop just under C. Sell half near D (retest of B or higher), move the stop to break-even, sell the rest at
target or when momentum fades. Stock trade (outside the owner's rules); no option version in the book.

**Scale-out (Intro).** Half off at target 1 and stop to break-even, a quarter at target 2, last quarter runs
(800 -> 400 / 200 / 200 shares; a stock example, outside the owner's rules as written). Chapter 4 tells beginners
not to use partial exits: the book contradicts itself.

**Momentum stock (Ch 24).** Filter: float under 100 million shares, relative volume at least 2x, price above its
moving average on the daily chart, a catalyst. Exit: half at target; before target, first red close = out; after
half is sold, hold through the first red candle unless stopped; extension bar = take profit. A stock trade on
small stocks, not SPY: outside the owner's rules.

**Long call or put with the trend (Ch 28).** Strike $1-2 out of the money with reasonable time left, or in the
money for a cushion. Take a fixed profit per contract: $50 (conservative $30), never wait for $100. Ch 27 rule 7:
sell at +100%. No stop-loss or time exit is given.

**Buy before scheduled news (Ch 28).** Buy the option the day before a jobs or GDP release rather than chase after
it. Direction is a guess; the book says so.

**Event blackout (Ch 4).** No new trades from 1 hour before to 1 hour after earnings, rate decisions, nonfarm
payrolls, elections. Open trade near target: take it before. Near stop: close before. In between: hold.

**Risk limits (Ch 3, Ch 4).** Risk 0.25% or less per trade as a beginner (Ch 1 says 1%). Stop for the month at
-2 to -3%, for the week at about -1%, for the day after a set number of losses. After a session gain above 0.5%,
stop if it falls back under 0.25% or after two more losses. Aim for payout ratio 2.

**Breakout conditions (Ch 12).** Only with the trend, near structure, after a tight buildup. No numbers. A stock /
forex trade as written (outside the owner's rules).

**Trend health and turning point (Ch 14).** Stronger counter-trend bars = weaker trend; keep the bias until the
defended swing level breaks decisively, then flip; near-month options only when a turn is likely. Discretionary.

Vague or unusable, one line each:
- Bull flag (Intro): description only, no entry, stop or target.
- 9 / 20 EMA cross, Bollinger bands, candles, chart patterns, Gann angles (Ch 5-6): definitions, no trade rules.
- Range trading and ATR (Ch 8): buy support, sell resistance; ATR passage is confused.
- News trading, scalping, pivot points, retracement, pairs, contrarian (Ch 9, 12): slogans; scalping and pairs
  are described wrongly.
- Straddle, strangle, LEAPS covered call, married put, credit and debit spreads, iron condor / butterfly (Ch 15):
  payoff descriptions only, no entry, strike, exit or adjustment rules; two structures described wrongly.
- Futures, forex, commodities, crypto, diversification chapters (Ch 7, 10, 16-22, 26): background, not for this
  account.

## Hard numbers in the book
- Position risk = shares x (entry - stop). Risk per trade 1% (Ch 1) or 0.25% (Ch 3).
- Limits: month 2-3%, week 1%; gain protection 0.5% / 0.25%; payout ratio 2; event blackout 1 hour each side.
- Options: at most 15% of the portfolio (Ch 13); take +100% (Ch 27); $50 or $30 a contract (Ch 28); strike $1-2
  OTM (Ch 28); at most 3 day trades per 5 trading days under $25,000 (Ch 28; check the current rule).
- Straddle example (Ch 15): $100 stock, 30-day at-the-money straddle $686; after 10 days at $107 worth $831, at
  $92 worth $876. Break-even = strike plus or minus total premium.
- Momentum screen (Ch 24): float < 100 million, relative volume >= 2, >= 5% daily move for 50+ days, volume
  thresholds 1 and 4 million.
- Losing streaks (Ch 3): "91% chance of ten straight losses at a 35% hit rate" holds only over about 500 trades
  (my calculation); the "10% drawdown is 99% unrecoverable" claim is unsupported.

## What our own tests say (real bid / ask quotes)
- Straddles / strangles "for volatile markets": buying same-day volatility lost at every hour (SPY 2016-2023). The
  book's 30-day version and an event-eve entry are untested here.
- Iron condor / butterfly "steady income": same-day $2 iron butterfly negative to break-even after the spread
  (late-day version failed on SPX); next-day iron butterfly flat at mid, -$13 after costs, 0 of 12 months positive.
- Indicator and breakout entries: our Bollinger + RSI reversals, MACD + KDJ rule, opening-range breaks and
  late-day momentum showed no usable edge on same-day options. The book's own versions were not coded.
- Debit spreads on same-day signals: worse than the single option. Credit spreads on dip days: earn less than calls.
- In-the-money calls "for a cushion": agrees with our stock-replacement result (steadier, lower return per dollar).
- The one rule that works on paper here (SPY calls on a 2-day RSI dip, held 1-5 days, best at VIX >= 30) is not in
  this book. Percent profit targets on those calls (+25 / +50 / +100%) did not beat the plain exit: 1 of 20
  option-exit cells passed, about what chance gives (Part AJ of
  `D:\0dte\ibkr_analysis\anatomy\PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md`). The fixed $50-a-contract
  target is untested.

## How to use this skill
1. Answer from `references/notes.md`; quote the chapter and section for every rule or number.
2. Say plainly that the book offers no evidence, and flag any item on the error list.
3. Never present a rule from this book as proven. Where it matches a test above, give the test result first.
4. Keep the account rules: long options and defined-risk spreads only, no margin, no stock position. Outside
   those rules: the stock day trades as written (ABCD, bull flag, range, breakout, pivot, momentum stock), the
   married put and the collar (need stock), pairs trading (short stock leg), selling puts outright (Ch 5) and the
   short diagonal (naked call). Futures, forex, CFD and crypto chapters are out of scope.
5. Anything new (for example the $50-a-contract exit, the event blackout, the event-eve option) gets a written
   test plan first: exact rule, data, costs at the real spread, pass mark. No conclusions before the test.
6. If the user means Alexander Elder (triple screen, impulse system, 2% / 6% rules), say this is a different book.
7. Research only. Nothing here is trading advice.

## Reference
Full notes in the six-section layout (key rules, chapter notes, formulas, strategy cards, testable rules for
SPY / SPX, cautions): `references/notes.md`.
