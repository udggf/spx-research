# Five option books, read for same-day, next-day and 2-day SPX / SPY options (26 Nov 2026)

Research notes. Nothing here is advice. Nothing was run: no scripts, no internet, no data opened.

**Built from** the skill notes in `book_skills\` (not from the books themselves), the four result files named in the task, and
`ZDTE_INVENTORY_2026-11-26.md` (read so that nothing below repeats a test).
**Book tags:** AE = Augen, Trading Options at Expiration (2009). AD = Augen, Day Trading Options (2010).
P = Passarelli, Trading Option Greeks (2008). M = McMillan, Options as a Strategic Investment (5th ed.).
E = Andrew Elder, Day Trading Strategies (2020; chapters only, no page numbers; no evidence in it).
**Test tags:** PM = `PREREG_2026-11-25_0dte-price-map_v1.md`. LH = `PREREG_2026-11-25_spx-0dte-lasthour_v1.md`.
SD = `PREREG_2026-11-25_structural-diagnostics_v1.md`. OF = `PREREG_2026-11-25_augen-overnight-fly_v1.md`.
INV n = row n of `ZDTE_INVENTORY_2026-11-26.md`.

**Whose numbers.** A page number means the book says it. "Measured here" means one of the owner's tests. "Mine" means my own
arithmetic or judgment. All of the model arithmetic in sections 1 and 2 is mine, done by hand and rounded: re-compute before relying on it.
None of the books covers same-day options: their shortest cases are 7 days (P pp. 36, 42). Directions carry over, sizes do not.

**The short version (mine).**
1. No structure escapes the same hurdle. A bought same-day option needs a direction call right about 54-60% of the time, or a
   one-standard-deviation move inside the holding window. Section 2 shows the sums.
2. The books agree with the tests: the spread decides, every leg pays it again, and a fair option gives no edge to buyer or
   seller (P pp. 88-91, 194-195; M pp. 91, 159).
3. The one family in the books that has never been tried here is **cross-expiry**: sell the same-day option, own the next-day
   one (calendar, diagonal butterfly). It is the top trade candidate. My own cost estimate says it probably still fails.
4. The cheapest useful work is measurement: how next-day and 2-day options are priced through the day session, and what one
   crossing costs per unit of delta.

---

## 1. Mechanics that govern a same-day option

### 1.1 Delta, gamma, theta, vega in the last hours

What the books say (their cases are days or weeks, not hours):
- **Delta.** Less time pushes in-the-money deltas to 1.00 and out-of-the-money deltas to 0. At expiry an option is
  "either stock or not" (P pp. 29-31). At-the-money delta is about 0.50 very short-term (M pp. 245, 377-380).
  With a day or two left a 2-point move takes delta from 0.50 to nearly 1.00 in his example (M pp. 807-812).
- **Gamma.** Highest at the money, short-dated, at LOW volatility. About four times larger at 7 days than at 92 days;
  strikes 7-9% away have none (P pp. 35-37). At the money it "explodes": 0.086 at 3 months, 0.288 at 1 week (M pp. 807-812).
  Doubling volatility roughly halves it (P p. 37).
- **Theta.** The last day takes all that is left. At-the-money call on a $70 stock, days left 10 / 4 / 2 / 1:
  0.075 / 0.118 / 0.171 / 0.443 a day (P p. 42). One week left against two months: theta 8 times larger (M pp. 719-720).
  Decay goes with the square root of time left (M pp. 13-14). Only time value decays (P pp. 39-40).
- **Vega.** Nearly gone: 0.098 at 3 months, 0.010 at 1 day (M p. 708). 0.094 at 12 weeks, 0.028 at 1 week (P p. 45).
  So rules about "cheap" or "dear" implied volatility say nothing for same-day options (M p. 708; P p. 285).
- **Gamma and theta are one package.** Long options: plus gamma, minus theta. Bigger gamma brings bigger theta (P p. 93).
  The volatility paid is the break-even movement: a long option must earn its theta from movement (P pp. 249-254).
  Higher volatility buys less gamma per dollar of theta (P p. 254). Long gamma has a negative expected return over time (M pp. 847-852).

The same thing inside one session (mine: constant volatility through the day, price at the strike):

| Time (New York) | Minutes left | At-the-money price, share of the 10:00 price | Gamma against 10:00 | Decay per minute, share of price | Lost in the next 30 min if the index does not move | Delta of a call 0.25% above the index (VIX 20) |
|---|---|---|---|---|---|---|
| 10:00 | 360 | 100% | 1.0 x | 0.14% | 4% | 0.40 |
| 12:00 | 240 | 82% | 1.2 x | 0.21% | 6.5% | 0.38 |
| 14:00 | 120 | 58% | 1.7 x | 0.42% | 13% | 0.33 |
| 15:00 | 60 | 41% | 2.4 x | 0.83% | 29% | 0.27 |
| 15:30 | 30 | 29% | 3.5 x | 1.7% | all of it | 0.19 |
| 15:55 | 5 | 12% | 8.5 x | 10% | - | 0.02 |

Rules behind the table (mine): price goes with the square root of minutes left; gamma with 1 / that; decay per minute = price / (2 x minutes left).

### 1.2 Expected move: formulas and a worked SPX example

Formulas from the books:
- One day, 1 standard deviation (about 68%): **IV / 16** (P p. 61). N trading days: **(IV / 16) x sqrt(N)** (P pp. 61-62).
  In points: (IV / 16) x sqrt(trading days) x price (P pp. 193-194). 68 / 95 / 99.7% inside 1 / 2 / 3 (P p. 56).
- Augen uses 15.87 for one day and 11.22 for two days: IV x price / 15.87; IV x price / 11.22 (AD pp. 110, 113, 115).
- Part of a day, m minutes: IV / sqrt(252 x 24 x 60 / m) x price (AD pp. 139-141). That spreads the year over 24-hour days.
  On a trading-hours clock the answer is 1.92 times larger (the note-writer's check, AD notes).
- How much of a day's move is the session: SPY's 24-hour move was only 1.2 times its 6.5-hour move (AD pp. 105-106, one year).
  Measured here: the next-day straddle is a median 10.4% cheaper after the night (OF), which puts about a fifth of the
  variance in the night (mine). So session move = full-day move / 1.1 to 1.2. I use 1.2 below.
- A one-way move of 1 standard deviation has about a 16% chance; 0.7 of one about 25% (M pp. 467, 469).
- Touching a level is far likelier than finishing beyond it (M pp. 272, 759-763).

Worked example, **SPX 6,000** (a round number; scale by percent). Mine.

| VIX | Full day, close to close: IV / 16 | Session only (divide by 1.2) | Last two hours, 14:00-16:00 (session x sqrt(120 / 390) = x 0.555) |
|---|---|---|---|
| 15 | 0.94% = 56 points | 0.78% = 47 points | 0.43% = 26 points |
| 20 | 1.25% = 75 points | 1.04% = 62.5 points | 0.58% = 35 points |
| 30 | 1.88% = 112.5 points | 1.56% = 94 points | 0.87% = 52 points |

- Range for the last two hours at VIX 20: 22 points on Augen's 24-hour clock (too low for the session), 42 points if the whole
  day's variance sits in trading hours, 35 points on the base case above.
- The **average** absolute move is 0.8 of these figures (mine: 0.8 x the standard deviation).
- Check against the owner's data: typical 60-minute moves were 12 / 20 / 25 / 37 basis points for VIX under 15 / 15-20 / 20-25 /
  over 25 (inventory, section 4). That is about 70-90% of what this table implies for an hour. Treat the table as an upper guide.
  VIX is a 30-day number and index options have been dearer than the move that followed (M pp. 693-694; measured here in 7 of 8 years).

### 1.3 What a same-day at-the-money option should cost, by time of day

Mine. Constant volatility through the session. One option = 0.4 x the remaining 1-standard-deviation move. A straddle = 0.8 x.
SPX 6,000, in index points. Multiply by $100 for one SPX contract. Divide by 10 for one SPY contract at $600.

| Time | Share of the 09:30 price | VIX 15 | VIX 20 | VIX 30 |
|---|---|---|---|---|
| 09:30 | 100% | 18.7 | 24.9 | 37.4 |
| 10:00 | 96% | 18.0 | 24.0 | 35.9 |
| 11:00 | 88% | 16.4 | 21.9 | 32.8 |
| 12:00 | 78% | 14.7 | 19.6 | 29.3 |
| 13:00 | 68% | 12.7 | 16.9 | 25.4 |
| 14:00 | 55% | 10.4 | 13.8 | 20.7 |
| 15:00 | 39% | 7.3 | 9.8 | 14.7 |
| 15:30 | 28% | 5.2 | 6.9 | 10.4 |
| 15:45 | 20% | 3.7 | 4.9 | 7.3 |
| 15:55 | 11% | 2.1 | 2.8 | 4.2 |

- Size for a $5,000 account: one SPX at-the-money option at 10:00 and VIX 20 is about $2,400, 48% of the account.
  McMillan's ceiling for bought options is 15% of risk capital, $750 (M pp. 86, 243). At SPX size only a spread, or a single
  option late in the day at low VIX, fits that. SPY is a tenth of the size.
- The real late-day price sits ABOVE this curve. Measured here (PM), SPY straddle at the middle price: $1.07 at 15:00, $0.88
  at 15:30, $0.62 at 15:55. Square-root time says 15:30 should be 71% of 15:00 and 15:55 should be 29%. The quotes say 82% and 58%.
  Reasons (mine): the nearest strike is on average a quarter of a strike gap away, which is value that cannot decay ($0.25 on SPY's
  $1 strikes, 1.25 points on SPX's 5-point strikes); SPY options keep $0.16-0.33 of value at the bell (PM); movement per minute rises into the close.

### 1.4 The bid-ask spread as a share of that price

| What | Cost | Source |
|---|---|---|
| One SPY same-day option, round trip | about $3.71: spread 2.5 points of premium, commission 1.8 points; 4.3% of its price on average | inventory section 3b (INV 43) |
| Same, at the money / out of the money / after 14:00 | about 6% / 12-17% / 9% | inventory section 3b |
| Median quoted spread, SPY at the money, at entry | 2.41% of the middle price before 14 Nov 2022, 1.09% after. The result did not change | SD |
| Four-leg SPY structure, opened and closed | $11-13 a unit ($13.07 in K; about $13.70 overnight) | INV 50, OF |
| Four-leg SPX butterfly in the last hour, opened only (it settles in cash) | $20-78 of spread by year, plus $5.20 | LH |
| SPX at-the-money straddle at 16:00 | 2.5 points wide on a 0.67 middle price | LH |

- Mine: per leg the last-hour SPX spread was about 0.2 points on average (the 15:00 butterfly was +$18.7 at the middle and -$24.9
  crossed, over four legs). On a 5-10 point option the full spread is 2-4% of the premium. In percent, SPX was wider than SPY in those years.
- The percent cost rises through the day because the option gets cheaper and the tick and the commission do not.
  Mine, SPY at $600, VIX 20, 2-cent spread, $1.40 of commission: 1.4% of the premium at 10:00, 2.5% at 14:00, 3.5% at 15:00,
  5% at 15:30, 12% at 15:55. In 2016-2023 SPY was nearer $330, so the percentages were almost twice these.
- In volatility terms the quote width is (ask - bid) / vega (P pp. 63, 224-225). With vega near zero on the last day that width
  is many volatility points, so judge a same-day quote in percent of premium, not in volatility (mine).
- Out-of-the-money options have tighter markets than in-the-money ones (P p. 184). Price a spread from bid and ask, as one
  order, never by legging in (M p. 159). A full-value 5-point spread closes at 4.80-4.90, not 5.00 (M p. 166).

### 1.5 Why the first minutes and the last minutes are different

First minutes:
- The first trade of the morning can mislead: market orders before the bell, overnight panic (AE p. 92).
- After the open spreads narrow and implied volatility rises (AE pp. 43, 105).
- The morning after a large down day puts are "notoriously overpriced". Do not buy them in the opening rotation. Be careful
  with any market order then (M p. 509).
- Augen: nothing long at the open (AE p. 132). His tests leave out the opening minute (AD, Ch 2 endnote 1).
- News is absorbed within about a minute (AD pp. 28-29).
- Measured here: the short butterfly was worst at 09:35 (-$3.37, PM). The reversal trade's 09:45 bucket was the least bad for a
  buyer (-0.9% crossed, +2.7% at mid, 59 trades, SD). Early is the cheap time to own an option and the dear time to sell one.

Last minutes:
- In the afternoon bids drop, spreads widen and asks hold (AE pp. 43, 105).
- In the last minutes a $0.50 move can more than double the cost of buying back the losing side of a short (AE p. 78).
- No long premium in the last hour (AE p. 132). His "volatility collapse" into the close came from the old Saturday expiry clock:
  the same price is 16% on that clock and 74% on a 16:00 clock (AE p. 23). Do not expect it in an option that ends at 16:00 (note-writer's view; mine too).
- Market makers "take the day out" around midday, and price the weekend by Friday afternoon (P pp. 38-39; a floor story, no data).
- A stock near a strike on the last day is pushed "virtually right onto" it (M p. 426, stated not measured). Augen measured
  pinning only in a few heavy single stocks; expiry day did not raise strike crossings (AE pp. 30, 35, 36, 57).
- Measured here: the seller's premium at the middle price grows through the day, +5.3% of the straddle at 09:35, +10.9% at
  12:00-14:00, +16.9% at 15:00 (PM; SPY stand-in, so overstated). On SPX's own quotes nothing was positive in the last hour once
  the spread was crossed (LH). Since 2024 the last half-hour has gone against the day (inventory section 4, item 7).

### 1.6 Settlement and exercise: SPX against SPY

| Fact | SPX | SPY | Source |
|---|---|---|---|
| Settles in | Cash: (settlement value - strike) x $100. No position left | 100 shares a contract | M p. 493 |
| Exercise style | European: no early assignment. A spread keeps its defined risk to expiry | American: can be assigned early | M p. 494; P p. 146 |
| Risk of a "defined-risk" spread | Holds | A short leg can be assigned while the long leg expires, leaving shares a small no-margin account cannot carry. Close before the bell | M pp. 477, 495-496; note-writers' inference |
| Assignment warning signs | none | Short leg with 0.10 or less of time value, or bid under parity; the day before an ex-dividend date | M pp. 477, 495; P p. 146 |
| At expiry | Pays on the official close | Any option 1 cent in the money is exercised | M pp. 18, 493 |
| After the bell | Trading stops at 16:00. Straddle only 0.35 points over its payoff at 15:59 | Trades to 16:15, exercisable on news to 17:30. Straddle still $0.33 over its payoff at 16:00 | LH, PM (measured here, not in the books) |
| Third-Friday standard series | Stops Thursday; settles on Friday's opening prints, which can differ sharply from Thursday's close | n.a. | M pp. 501, 539 |
| Daily series | Not in the books. The note-writers say: p.m.-settled on the closing value. Verify with the exchange | daily, American | M notes, cautions |
| Where the options price the index | forward = strike + call - put. Call change less put change must equal the index change, or a quote is stale | same | M pp. 518, 634, 639 |
| Deep in-the-money European put | Trades below intrinsic by about the carry on the strike. Cents at a day | n.a. | M pp. 494, 606 |
| Exit of a deep in-the-money spread with wide markets | Buy the cheap opposite option at the short strike and hold to cash settlement | Not safe: assignment | M pp. 332-334 |
| Size | 10 x SPY. A mini contract (XSP) is not in the books and no quotes are on hand | - | mine |

- Parity check worth running on any stand-in data: call spread + put spread at the same strikes = the strike difference; the four
  markets at two adjacent strikes should straddle it (M pp. 332, 433-434; P p. 129). It would have flagged the SPY stand-in problem (mine).
- Day-trade count: both books state the old rule, 4 or more round-trip day trades in 5 business days needs $25,000
  (AE p. 12; E Ch 28). Dated. Check today's rule, and whether an option left to settle counts, before planning daily round trips.

---

## 2. Break-even arithmetic

All mine. A model, not a result. Assumptions: constant volatility through the session; the option is fairly priced; moves are
normal. **E** = the 1-standard-deviation move from entry to the close. "Window move" = the 1-standard-deviation move over the
holding time. Example column: SPX 6,000, VIX 20, session move 62.5 points.

| Bought at | E, points | Window move, 30 min | Window move, 60 min |
|---|---|---|---|
| 10:00 | 60 | 17 | 24.5 |
| 12:00 | 49 | 17 | 24.5 |
| 14:00 | 35 | 17 | 24.5 |
| 15:00 | 24.5 | 17 | 24.5 (= the close) |

### 2.1 Long call at the money

Price = 0.40 E. Each cell: index points needed, and (in brackets) that as a multiple of the window move.

| Bought at | Price, points | After 30 min | After 60 min | By the close |
|---|---|---|---|---|
| 10:00 | 23.9 | 2.0 (0.11) | 4.0 (0.16) | 23.9 (0.40 E) |
| 12:00 | 19.6 | 2.4 (0.14) | 5.0 (0.20) | 19.6 (0.40 E) |
| 14:00 | 13.8 | 3.5 (0.20) | 7.2 (0.30) | 13.8 (0.40 E) |
| 15:00 | 9.8 | 5.1 (0.30) | - | 9.8 (0.40 E) |

- That is decay only. **Add the round trip**: 6% of the premium at the money, 9% after 14:00 (measured here). In index points
  that adds about 2.9 / 2.3 / 2.5 / 1.8. After costs every 30- or 60-minute exit needs **0.28 to 0.40 of the window move**.
- For a short hold the spread is the bigger hurdle. For a long hold decay is. That matches SD: -5.0% at 5 minutes (all spread),
  -35.4% at 15:55 (mostly decay with no move).
- By the close: a 34% chance at a fair price. After costs the break-even is 0.42-0.44 E.

### 2.2 Long call 0.3 delta out of the money

Strike 0.52 E above the index. Price = 0.19 E (48% of the at-the-money price).

| Bought at | Strike is above by | Price, points | After 30 min | After 60 min | By the close |
|---|---|---|---|---|---|
| 10:00 | 31 | 11.4 | 2.9 (0.17) | 5.9 (0.24) | 42.9 (0.72 E) |
| 12:00 | 26 | 9.3 | 3.6 (0.21) | 7.3 (0.30) | 35.0 (0.72 E) |
| 14:00 | 18 | 6.6 | 5.2 (0.30) | 11.0 (0.45) | 24.8 (0.72 E) |
| 15:00 | 13 | 4.7 | 7.8 (0.45) | - | 17.5 (0.72 E) |

- Round trip 12-17% of the premium (measured here). That adds 5.7 / 4.7 / 3.3 / 2.3 points. After costs every early exit needs
  about **half of the window move** (0.47-0.58).
- By the close: a 24% chance at a fair price. This is P pp. 77-81 (ends below the strike over four times in five) and M pp. 87,
  93 in numbers. Out of the money was the worst strike in every bucket (SD; INV 49: -4% / -13% / -29% at 1 / 2 / 3 strikes out).

### 2.3 Debit call spread

Long the at-the-money call, short the 0.3-delta call. Width 0.52 E. Debit 0.21 E. Pays 1.5 to 1 at best.

| Bought at | Width, points | Debit, points | After 30 min | After 60 min | By the close |
|---|---|---|---|---|---|
| 10:00 | 31 | 12.5 | 0.8 (0.05) | 1.4 (0.06) | 12.5 (0.21 E) |
| 12:00 | 26 | 10.2 | 0.9 (0.05) | 1.7 (0.07) | 10.2 (0.21 E) |
| 14:00 | 18 | 7.2 | 1.2 (0.07) | 2.6 (0.11) | 7.2 (0.21 E) |
| 15:00 | 13 | 5.1 | 1.8 (0.11) | - | 5.1 (0.21 E) |

- Before costs the spread hardly decays near its long strike. That is the Greek map of P pp. 160-161.
- But an early exit crosses four times. Measured here: about 11% of the debit for a $3-wide SPY spread, 18% for $1 (SD).
  That adds about 6.6 / 5.4 / 3.8 / 2.7 points. **After costs an early exit needs a bigger move than the single call.**
  This is P p. 162 and M pp. 164-166, 727 in numbers, and it is what SD found (-12% to -21% against -7% to -11%).
- Held to cash settlement on SPX there are two crossings, not four: break-even about 12.8 points at 10:00 (0.21-0.22 E), a 41%
  chance at a fair price. Full profit needs a finish beyond 0.52 E (30%). The call beats the spread only beyond 0.72 E (24%).
- On SPY the spread cannot be left to settle (section 1.6), so it always pays four crossings.

### 2.4 Butterfly (the kind that pays if the index sits still)

Naming trap: the books' "long butterfly / short iron butterfly" (P pp. 180-184) is the owner's "short iron butterfly". It is short volatility.
Centre at the money, wings 0.52 E each side. Cost 0.107 E. Pays 3.9 to 1 at the centre (McMillan's filter wants at least 3 to 1, M p. 325).

| Bought at | Cost, points | Break-even by the close | If the index has not moved after 60 min | Drift it can stand at 60 min and still break even |
|---|---|---|---|---|
| 10:00 | 6.4 | finish within 25 points of the centre (0.42 E); 32% chance | worth 10% more | about 23 points (0.95 of the window move) |
| 12:00 | 5.3 | within 20 | 15% more | about 22 points (0.9) |
| 14:00 | 3.7 | within 14.5 | 39% more | about 21 points (0.85) |
| 15:00 | 2.6 | within 10 | (30 min: 39% more) | - |

- Four legs both ways cost $11-13 on SPY (measured), 17-20% of this butterfly's cost. An hour of perfect stillness earns 10-15%.
  **So it cannot pay as a round trip.** It can only be held to the bell: on SPX one set of crossings, $20-78 measured (LH).
- A butterfly aimed at a target away from the index pays only with time. An immediate jump to the target earns about 0.30 of a
  possible 4.15 (P pp. 188-190). Mine, same-day: about +14% on an instant move to the centre.

### 2.5 Long straddle, and a same-day / next-day calendar

- **Straddle.** Early exit: the index must move about **1.0 x the window move** (0.94-1.0 in every case I worked). That happens
  about one time in three. By the close: beyond 0.80 E either way, 42% at a fair price. Break-evens = strike plus or minus the
  premium (P p. 282; M pp. 268-269). Measured here: priced above the move in 7 of 8 years; lost at every hour (PM).
- **Timing a burst.** To pay a 3% round trip the movement in the next 30 minutes must be about 30% above what is priced at
  10:00, about 11% above at 14:00, about 5% at 15:00 (mine: decay in the window x (ratio squared - 1) must exceed the cost).
- **Calendar** (sell the same-day option, buy the next-day one, same strike, at 10:00; close at 15:55). SPY $600, VIX 20: debit
  about $1.28; worth about $2.50 if SPY ends on the strike; break-even if SPY ends within **0.64 E** of the strike, a 48% chance.
  The butterfly's band is 0.42 E (32%). Assumes the night holds a quarter of a session's variance (from OF) and the next-day
  option's volatility does not change. Untested: candidate C1.

### 2.6 Which structures can pay at all

How right must a direction call be? Mine: for an at-the-money option, **needed hit rate = 50% + cost share / (2 x sqrt(holding
minutes / minutes left))**, if right and wrong moves are the same size.

| Bought | Hold | Round trip | Hit rate needed |
|---|---|---|---|
| 10:00 | 30 min | 6% | 60% |
| 10:00 | 60 min | 6% | 57% |
| 12:00 | 60 min | 6% | 56% |
| 14:00 | 30 min | 9% | 59% |
| 14:00 | 60 min | 9% | 56% |
| 10:00 | to the close, SPX, one crossing | 3% | 51.5%, and 54% once the option's overpricing (5%) is added |
| 14:00 | to the close, SPX, one crossing | 4.5% | 52%, and about 59% with overpricing of 11% |

- Cross-check: the close-drift model was right 57.6% of days to 15:55 and its call was about break-even (INV 48). The direction
  models here score 0.53-0.55.

| Structure | Break-even | Chance at a fair price | Can it pay? (mine) |
|---|---|---|---|
| At-the-money call, exit inside the hour | 0.28-0.40 of the window move after costs | - | Only with 56-60% direction. Not seen here |
| At-the-money call, to the close | 0.42-0.44 E | 34% | Only with 54-59% direction |
| 0.3-delta call | half the window move; 0.72 E to the close | 24% | Worst. Costs double in percent |
| Debit spread, early exit | more than the single call | - | No (four crossings) |
| Debit spread, SPX, to settlement | 0.22 E | 41% | Lowest cash outlay at SPX size. Same direction hurdle |
| Butterfly at the money, to the bell | finish within 0.42 E | 32% | Only if the move is smaller than priced by more than four spreads. Failed here |
| Straddle | 1.0 x the window move; 0.80 E to the close | 32%; 42% | Needs movement above what is priced. Failed at every hour |
| Calendar, same-day against next-day | finish within 0.64 E | 48% | Untested. Two legs, hedge leg keeps its value |

---

## 3. Every book rule that applies to 0-2 day options

"Fits?" = long options and defined-risk spreads only, no margin. "Twin" = the book's form is naked; the defined-risk form is named.
The data on hand: **Q0** = SPY same-day quotes 2016-2023 (strikes within $2 of the day's range). **QC** = whole SPY chain,
Nov 2025 - Oct 2026 (a used year). **SA** = SPX last hour 2016-2023 (used). **Bars** = SPY 1-minute bars.

### 3a. Augen, Trading Options at Expiration

| Rule | Page | Structure | Timing | Fits? | Tested here? | Data if untested |
|---|---|---|---|---|---|---|
| Long premium only in the midday window, after volatility settles | AE pp. 21, 81, 132 | Long straddle | about 11:00-14:00 | Yes | Yes. PM: long straddle -$13 to -$17 at 11:00-14:00 too | - |
| Buy the straddle when the price crosses a strike and call = put; target over 50%; out before 14:00 on names that calm late | AE pp. 50, 72-73, 132-136 | Long straddle | 10:30-14:00 | Yes | In effect (PM). The cross trigger and the 50% target were not coded | Q0, SPY $5 levels |
| Pick "crosser" days: far-from-strike minutes / crossing minutes | AE pp. 61-63 | Filter on the row above | first hour | Yes | No | Bars, Q0 |
| Sell the straddle after 14:00 once the price has settled on a new strike | AE pp. 77-81, 137 | Twin: iron butterfly | after 14:00 | Twin | Late short butterfly failed on SPX: 15:00 -$24.9, 15:30 -$45.7 (LH). The "settled" filter was not coded | SA |
| Rest a very low bid for the straddle late in the day | AE p. 135 | Long straddle, limit order | last 15 min | Yes | Long straddle lost $35-71 in the last hour (LH). A resting-bid fill cannot be shown from top-of-book quotes | - |
| 1:3 call ratio, long just above the price, both out of the money | AE pp. 93-96, 116-125, 139-140 | Twin: out-of-the-money call butterfly | 09:30 or 13:30 to the close | Twin | No. At-the-money butterflies only | QC (Q0 is too narrow) |
| Overnight ratio from the close to the next open; close winners at the open | AE pp. 46-48, 89-96 | Twin: call butterfly on the next-day expiry | 15:50 to 10:00 | Twin | Close cousin failed: OF, +$0.51 at mid, -$13.21 crossed | QC |
| Sell in the morning, buy back at the close: the market marks options down through the day | AE p. 44 | Twin: iron butterfly on the next-day expiry | 09:45 to 15:50 | Twin | No on quotes. Trade bars: a 1-day hold of a 1-10 day straddle loses 1-3% (INV 62) | QC (candidate M1) |
| At-the-money options open "nearly one-third" cheaper on expiry morning | AE p. 43 | - | close to open | - | Yes. Median 10.4% (OF) | - |
| Afternoon: bids drop, spreads widen, asks hold. After the open spreads narrow | AE pp. 43, 105 | Execution | all day | - | Not measured by time of day | QC, Q0 (candidate K1) |
| Thursday's close can already hold the whole night's decay | AE p. 126 | - | - | - | Consistent with OF | - |
| Naked overnight shorts are risky; buying straddles overnight is "unproven" | AE p. 128 | - | overnight | - | Long side not run on quotes; the straddle fell 2.9% on average overnight at mid (OF) | QC |
| Buy a straddle minutes before the close after a pin, for the next session | AE p. 41 | Long next-day straddle | 15:55 to next morning | Yes | No. No numbers in the book | QC |
| Event before expiry: long straddles usually lose; far strikes sold "self-destruct" on the rare huge move | AE pp. 96-101 | Long straddle; short far strikes | event eve | Yes / twin | OF was not split by event | QC + dates (candidate E1) |
| Last minutes: a $0.50 move doubles the buy-back | AE p. 78 | Short-gamma risk | last minutes | - | Consistent (LH: 2.5-point market on a 0.67 straddle) | - |
| Stop a winning short quickly when it turns | AE p. 113 | Exit | - | - | No short worth managing | - |
| At-the-money option volume jumps before a move | AE pp. 113-115 | Warning filter | - | n.a. | No. Quotes carry no volume | not on hand |
| Pinning: heavy single stocks only; expiry day does not raise strike crossings | AE pp. 30, 35, 36, 57 | - | - | - | Dealer-gamma tests: nothing usable (INV 17, 42, 59) | - |

### 3b. Augen, Day Trading Options

| Rule | Page | Structure | Timing | Fits? | Tested here? | Data if untested |
|---|---|---|---|---|---|---|
| The next minute does not continue; breakouts continue 43%; the bounce is too small | AD pp. 28-29, 51-58 | - | minutes | - | Yes, agrees. Every intraday direction test failed | - |
| Chart rules profit on random numbers | AD pp. 67-73 | - | - | - | Agrees (section 5) | - |
| Options are cheap by day: buy a strangle at 09:30, sell at 16:00, about 15 days left | AD pp. 106-112 | Long strangle | open to close | Yes | Same-day: contradicted (PM). Next-day and 2-day: only on trade bars (INV 62, 64) | QC (candidate M1) |
| Two-day strangle: 09:30 day 1 to 16:00 day 2 | AD pp. 112-116 | Long strangle | 2 days | Yes | No on quotes | QC |
| Never carry long premium over a weekend. Friday's close already holds the decay | AD pp. 7, 109 | - | Friday | - | Friday nights no different for the short butterfly (-$12.58 against -$13.36, OF) | - |
| Before a weekend the market cuts option prices through the last day | AD pp. 7-8, 158-163 | Twin: iron butterfly on the Monday expiry | Friday 09:35 to 15:55 | Twin | No. A naked weekend straddle on trade bars faded (INV 64) | QC, 47 Fridays (M1) |
| Session volatility: x 30.50 intraday, x 18.59 overnight, x 15.87 daily; pick high-ratio names | AD pp. 93-98 | Filter for long volatility | - | Yes | Unconditional long volatility loses. This ratio was not used | Bars, Q0 |
| Friday is the calmest day, Tuesday the most "intraday" | AD pp. 99-105 | Filter | - | - | In PM's weekday split (descriptive). Read it | - |
| Spike shapes that time a reversal (tiring trend, reversal spike) | AD pp. 143-148, 152-153 | Long call / put | minutes | Yes | Same family as the reversal tests (failed) | Bars |
| Spike shapes that mark instability: widening funnel, big opposite pair after calm | AD pp. 148-151 | Long straddle | minutes | Yes | Close: the layers call the next hour's range at 0.81 and still find no mispriced straddle (INV 16, 41) | Bars, Q0 (candidate V1) |
| Fade the first reaction to a scheduled report | AD pp. 159-167 | Twin: bear call spread or long put | after a release | Twin | No. Fed days only as a split | Q0 + dates (E1) |
| Call ratio backspread: short 1 near, long 2 farther, small credit; day 1 open to day 2 close | AD pp. 117-125 | Backspread | 2 days | Yes | Never | QC (candidate B1) |
| Calendar when one expiry's volatility is out of line with its neighbours | AD pp. 86-87 | Calendar | - | Yes | Never | QC (candidate C1) |
| Buy a straddle only with the price at a strike where the deltas match | AD p. 10 | Entry rule | - | Yes | PM used the nearest strike | - |
| Down moves pay a long strangle more than up moves | AD pp. 116-117 | - | - | - | Opposite seen: puts lost far more than calls (SD, INV 54), in a rising sample | - |
| Large moves are as frequent at every volatility level | AD pp. 127-128 | Filter | - | - | PM's VIX split (descriptive) | - |
| Selling half to recover cost has no evidence | AD p. 126 | Exit | - | - | Agrees: exits never made an edge (INV 46, 55, 70) | - |
| Option bid drops and its spread widens at the end of a rally | AD p. 9 | Reversal filter | minutes | n.a. | Not coded; reversal family failed | Q0 |

### 3c. Passarelli, Trading Option Greeks

| Rule | Page | Structure | Timing | Fits? | Tested here? | Data if untested |
|---|---|---|---|---|---|---|
| Expected move = (IV / 16) x sqrt(days) x price | P pp. 61-62, 193-194 | Strike and target setting | - | - | Used in sections 1-2 | - |
| The last day's theta takes everything; shortest expiry = most gamma, least vega | P pp. 42, 285 | - | - | - | Consistent: -35% by 15:55 with no signal (SD) | - |
| A fast move favours the single option; a spread needs time at its short strike | P pp. 160-162, 169 | Call against call spread | - | Yes | Yes (SD): $1-3 spreads -12% to -21%, single -7% to -11% | - |
| Spread held to expiry beats the call if the price ends at the short strike | P p. 162 | Debit spread to expiry | - | Yes | Never to settlement, never on SPX | SPX full-day quotes: not on hand |
| "Would I do it now?" once a spread reaches its short strike, take the profit | P pp. 97, 169, 323 | Exit | - | Yes | No | Q0 |
| Turn an option stop into an index level: option change / (delta + gamma / 2) | P pp. 96-97 | Exit | - | Yes | No same-day. Option stops hurt the dip calls (INV 70) | Q0 |
| Credit spread: after a fast move your way, buy back the short leg, keep the long | P p. 165 | Credit spread | - | Yes | No | Q0 |
| Butterflies and condors are break-even trades; four legs of cost | P pp. 182-188 | Butterfly, condor | - | Yes | Yes: K, PM, LH, OF | - |
| One-standard-deviation iron condor: wins 2 in 3, risks $4-5 per $1, a loser after the bid-ask unless the move comes in under the price | P pp. 193-195 | Iron condor | 1-2 months in the book | Yes | At-the-money butterflies yes. A same-day condor away from the money: trade bars only (INV 59) | QC; SPX full-day not on hand (S1) |
| Sell wings only with no trend and no scheduled event | P pp. 187, 190-191 | Filter | - | - | Fed days were the exception for late short butterflies (PM) | - |
| Too close is a likely loser; too far pays a dime | P pp. 191-193 | Condor strikes | - | Yes | Consistent with K | - |
| A directional butterfly pays only with time | P pp. 188-190 | Out-of-the-money butterfly | - | Yes | Never | QC |
| Long calendar: short gamma, plus theta. Back-month volatility low, no event. Watch each leg's vega | P pp. 205, 213-214 | Calendar | - | Yes | Never | QC (C1) |
| Front volatility well above the back with no news: sell the front, buy the back | P pp. 211-214 | Calendar | - | Yes | Never | QC (C1 gate) |
| Double calendar, double diagonal | P pp. 220-228 | Two calendars | - | Yes | Never | QC |
| Out-of-the-money markets are tighter; costs repeat on every leg and roll | P pp. 184, 219 | Execution | - | - | Consistent | QC (K1) |
| Rush and crush: buy days before an event, sell before it; theta sets how early | P pp. 236, 243-246 | Long straddle | 3 days before | Yes | No. Needs days, so 2-day options at most | QC + dates |
| Sell before the event, buy back next morning | P pp. 237-243 | Twin: iron butterfly | eve to morning | Twin | OF failed over all nights; event nights not split | QC + dates (E1) |
| The volatility paid is the break-even movement | P pp. 249-254 | Long gamma | - | - | Agrees: straddle priced above the move in 7 of 8 years | - |
| Market makers take the day out at midday and the weekend out on Friday | P pp. 38-39 | - | midday; Friday | - | Not measured | QC (M1) |
| Leg out of a straddle: sell calls on rises, puts on falls | P p. 286 | Straddle management | - | Yes | No. 87% of single options were above cost at some minute and no fixed hold caught it (SD) | Q0 |
| Never sell for a dime; buy shorts back at 0.05-0.10; avoid pin risk | P pp. 291, 303 | Risk rule | last hour | - | A rule, not an edge | - |
| A backspread held is "a very hard way to make money" | P pp. 304-310 | Backspread | - | Yes | Never | QC (B1) |
| Fairly priced options give no edge to buyer or seller | P pp. 88-91 | - | - | - | Agrees: about zero at the middle price in every test | - |

### 3d. McMillan, Options as a Strategic Investment

| Rule | Page | Structure | Timing | Fits? | Tested here? | Data if untested |
|---|---|---|---|---|---|---|
| Options are poor day-trade tools. Day trade: the underlying, or delta 0.90 and up | M pp. 91-93 | Deep in-the-money option | intraday | Yes | Partly: 1 strike in was least bad (-5.4% against -8.3% at the money, -15.1% out, SD); $1-2 in about +2% on one signal (INV 49). Delta 0.90 is not in Q0 | QC (K1) |
| Never an out-of-the-money call with a week left; never buy because the price is low | M pp. 87-88, 93 | - | - | - | Agrees | - |
| If a spread: wide strikes; short strike no more than 2 x the at-the-money time value above the price | M pp. 164-165, 727 | Debit spread | - | Yes | Narrow yes (failed). Wide, to settlement: no | SPX full-day: not on hand |
| A spread reaches full width only near expiry | M pp. 587, 725-726 | Debit spread | - | - | Consistent | - |
| Price spreads from bid and ask, one order, no legging | M p. 159 | Execution | - | - | Every test crossed. Limit orders near the middle: never modelled | 1-minute quotes cannot show fills |
| A full-value spread closes at 4.80-4.90 of 5 | M p. 166 | Exit cost | last hour | - | Not measured | SA (candidate X1) |
| Deep in-the-money spread: buy the cheap opposite option at the short strike and hold | M pp. 332-334 | Exit | last hour | Yes (SPX) | Never | SA (X1) |
| Call spread + put spread = strike difference; four-market check | M pp. 332, 433-434 | Data check | - | - | Not run as a check | any quotes |
| Winner: sell the next strike against it, roll up, or hold. Selling the next strike is never the worst | M pp. 98-101 | Management | - | Yes | Never same-day. Exits made no edge elsewhere | Q0 |
| Loser: sell 2, buy 1 a strike nearer, for even money | M pp. 102-105 | Management | - | Yes | Never. Three crossings | Q0 |
| Stop on the chart of the underlying, not on the option | M pp. 29, 97 | Exit | - | Yes | A stop at the signal candle removes 73% of true turns (INV 25) | - |
| Butterfly only if best profit is 3-4 x the risk, and range-bound | M p. 325 | Butterfly | - | Yes | The $2 butterfly brought $0.71-0.82 for $1.18-1.29 of risk (PM), far under 3 to 1. Filter not applied | QC |
| Iron condor: short strikes 1 standard deviation or more away; size at 1/3 to 1/2 | M pp. 326-328 | Iron condor | - | Yes | Trade bars only (INV 59) | QC; SPX full-day not on hand (S1) |
| Selling short-dated, fractionally priced out-of-the-money strangles "should be avoided" | M p. 303 | - | - | - | Agrees with the cost arithmetic | - |
| A short straddle's risk "must be limited regardless of the cost"; wings at the outset | M pp. 299-300, 325 | Iron butterfly | - | Yes | Tested, failed after costs | - |
| Sell short-dated options and own longer-dated ones: decay is fastest at the end | M p. 228 | Calendar, diagonal | - | Yes | Never | QC (C1) |
| Calendar straddle if the near straddle is at least 2/3 of the far one | M pp. 338-340, 344 | Short near straddle, long far straddle | - | Yes | Never | QC (C1 gate) |
| Diagonal butterfly: near straddle at least 1.5 x the far wings, and (strike gap - credit) under the credit | M pp. 340-345 | Short near straddle, long far wings | - | Yes | Never | QC (candidate C2) |
| Around an event: calendars one near-term straddle price away on each side | M p. 336 | Two calendars | event | Yes | Never. About 20 event days a year | QC + dates |
| Never buy a calendar when volatility is spiked | M pp. 734-736 | Calendar | - | - | n.a. until C1 runs | - |
| Cash settlement; SPX European; assignment flags on American options | M pp. 18, 477, 493-496 | Settlement | - | - | Used (LH settles on the official close) | - |
| Morning after a large down day: puts overpriced at the open | M p. 509 | Twin: put credit spread; or simply no long puts | 09:30-10:00 | Yes | Never | Q0 (candidate O1) |
| Touching a price is likelier than finishing beyond it | M pp. 272, 759-763 | Stops, targets | - | - | Seen: 87% above cost at some minute, 24% at 15:55 (SD) | - |
| Cheap / dear by volatility percentile; vega 0.010 at one day | M pp. 708, 769-786 | - | months | - | Says nothing same-day. A cheap / dear filter separated 0 of 5 cells (INV 58, closed) | - |
| Index skew: out-of-the-money puts dearest, calls cheapest | M pp. 792-798 | Put bear spread; call backspread | - | Yes | Never at 0-2 days | QC |
| Expiry-day imbalance and futures-premium impulses move the index for minutes | M pp. 541-546 | Direction, minutes | - | - | Minute direction failed. He calls the clue weakened | - |
| At most 15% of risk capital in bought options | M pp. 86, 243 | Sizing | - | - | One SPX at-the-money option is far over it (section 1.3) | - |
| Close when the open profit exceeds the expected profit of holding | M p. 480 | Exit | - | Yes | No | Q0 |

### 3e. Elder, Day Trading Strategies (no evidence in the book)

| Rule | Chapter | Structure | Timing | Fits? | Tested here? | Data if untested |
|---|---|---|---|---|---|---|
| Call $1-2 out of the money; take $50 a contract, or +100% | E Ch 27, 28 | Long call | - | Yes | Percent targets: 1 of 20 cells (INV 70). The $50 target is untested; on same-day entries there is no signal behind it | Q0 |
| Buy the option the day before a jobs or GDP release | E Ch 28 | Long call or straddle | eve | Yes | Never | QC + dates (E1) |
| No new trades from 1 hour before to 1 hour after a scheduled release | E Ch 4 | Filter | - | - | Not as a filter. Worst short-premium losses fell on Fed days (INV 51) | Q0 + dates |
| Risk 0.25-1% a trade; stop for the day, week, month at set losses | E Ch 1, 3, 4 | Sizing | - | - | Not a signal | - |
| Moving-average crosses, Bollinger bands, breakouts | E Ch 5-6, 12 | Direction | - | Yes | The family failed | - |
| Iron condor or butterfly for "steady income" | E Ch 15 | - | - | Yes | Failed after costs | - |
| In the money "for a cushion" | E Ch 28 | Long call | - | Yes | Agrees: 1 strike in was least bad (SD) | - |

---

## 4. Candidates (10, ranked; the ranking is my judgment)

Common rules for all of them (inventory section 6): a PREREG file first; decide at a bar's close and fill one minute later; buy at
the ask, sell at the bid, every leg; $0.70 a contract a leg on SPY, $1.30 on SPX; SPY-priced options are closed at their own 15:55
quotes, never settled at intrinsic; a pass on a used year earns forward paper only. No candidate uses the sealed SPX group B.
None depends on a chart pattern. **My honest prior: each is more likely to fail than to pass.** Rank means "least unlikely, for the least work".

### 1. M1 - How next-day and 2-day options are priced through the day (measurement first)

- **Data:** QC, 249 days. No trade in step 1.
- **Each day D**, for the expiry on the next trading day and the one after: index level F from parity at 09:44
  (F = K + call mid - put mid at the strike where they are closest, M pp. 518, 639). Strike = the $1 strike nearest F. Same contracts all day.
- **Read:** straddle middle price at 09:45, 12:00, 14:00, 15:50. The result of holding it 09:45 to 15:50, at the middle price,
  as a percent of the 09:45 price. Split, fixed now: Monday-Thursday / Friday (next expiry is Monday) / the day before a holiday.
- **Benchmark (mine):** with the index unchanged the next-day straddle should fall about 24% in the day and the 2-day one about
  15%. Movement should pay that back on average. A mean result near zero = fairly priced.
- **Step 2, only if step 1 clears a bar fixed now:**
  - Mean result below -4% of the price: the short side. Short iron butterfly on the next-day expiry, $5 wings, sold 09:45, bought back
    15:50, $5.60 of fees.
  - Mean result above +2%: the long side, Augen's own trade. Buy the next-day strangle (first strike above and below F) at 09:45,
    sell at 15:50, $2.80.
  - Between the two: closed. The day-session price of 1-2 day options is fair.
- **Book reasoning:** the market marks options down through the day to pre-pay the night; sell in the morning, buy back at the
  close (AE p. 44). Before a weekend it does this all through Friday (AD pp. 7-8, 158-163; P pp. 38-39). Augen also claims the
  opposite trade: options are cheap by day (AD pp. 106-116). One measurement answers both.
- **Most likely failure:** the spread. Four legs twice cost $13-14 on this very instrument (OF). A same-day straddle earns its
  seller 4.2-4.9% at the middle; a next-day option has about two-thirds of the gamma, so expect 2-3%, about $10-14 on a $4.80
  straddle (mine). That is break-even at best. On trade bars a 1-day hold already showed only 1-3% (INV 62).
- **Why it differs:** every butterfly tested was same-day (held to the close) or next-day held overnight. The day session of a
  1-2 day option has never been read on quotes.
- **Flag for the owner:** the closed list bars "next-day iron butterflies at other widths or minutes on the same data" and
  "single 1-5 day option buying variants". Step 1 is a measurement and is clear of both. Whether step 2 is a new holding period or
  a barred variant is the owner's call.

### 2. C1 - Calendar: sell the same-day option, own the next-day one

- **Data:** QC.
- **Entry:** decide 10:00 New York, fill at the quotes stamped 10:01. Every day that has a same-day and a next-trading-day expiry.
- **Strike:** K = the $1 strike nearest F (parity, as above). If K is at or above F use calls, otherwise puts (the
  out-of-the-money side has the tighter market, P pp. 184, 219).
- **Structure:** sell 1 same-day option at K at the bid. Buy 1 next-day option at K at the ask. One of each. Risk = the debit,
  about $1.30 a share at SPY $600 and VIX 20 ($130, 2.6% of the account; mine).
- **Exit:** 15:55. Buy the same-day leg back at the ask. Sell the next-day leg at the bid. Fees $2.80.
- **Second line, not the primary:** only on days when (same-day straddle mid) / (next-day straddle mid) at 10:00 is at least
  2/3. The 2/3 is McMillan's number for a calendar straddle (M p. 344). By my square-root arithmetic the fair ratio at 10:00 is
  about 0.65, so the gate picks the days when the same-day option is rich against its neighbour. Report scheduled-release days apart
  (a release today, or tomorrow before the close): the books want no event (P pp. 205, 214; M p. 778).
- **Book reasoning:** decay is fastest at the end of an option's life: sell the short-dated, own the longer (M p. 228). A long
  calendar is short gamma with positive theta (P p. 205). Look for a rift between neighbouring expiries (AD pp. 86-87; P pp. 211-214).
- **Break-even (section 2.5):** SPY within 0.64 E of the strike at 15:55, a 48% chance at a fair price. The butterfly needed 0.42 E.
- **Most likely failure:** the spread, again, but smaller. Four crossings of 1-1.5 cents plus $2.80 is about $8 a calendar, 6% of
  the debit (mine). At the middle price I expect only $3-6 a calendar: the same-day option's day premium is about $10, and the
  next-day leg pays for the same day's movement at about two-thirds of the gamma. So about -$2 to -$5 after costs unless the
  gate adds something. Second risk: Augen's markdown (AE p. 44) lands on the long leg. Third: a trend day loses most of the debit.
- **Why it differs:** nothing here has ever spanned two expiries. Every tested short-premium trade bought same-day wings, which
  expire worthless with the trade; this hedge leg keeps most of its value.
- **SPX form (no data on hand):** let the same-day leg settle in cash and sell the next-day leg at 15:59: three crossings.

### 3. K1 - Cost map: what one crossing costs per unit of delta (measurement)

- **Data:** QC. No trade.
- **Read:** for 0, 1 and 2 days to expiry, at 09:35, 10:00, 12:00, 14:00, 15:00, 15:30, 15:50; calls and puts at delta about
  0.10, 0.20, 0.30, 0.50, 0.70, 0.90 (delta from the straddle-implied move). Median ask - bid; that as a percent of the middle;
  and **(ask - bid + $0.014) / delta** = the SPY move in cents that pays for one round trip.
- **Book claims it checks:** day trades need delta 0.90 or the underlying (M pp. 91-93). Out-of-the-money markets are tighter than
  in-the-money (P p. 184). Afternoon bids drop while asks hold; spreads narrow after the open (AE pp. 43, 105). Width / vega as a filter (P p. 63).
- **Most likely "failure":** it shows what the tests already imply, that no strike is cheap per delta (mine: about 7 cents of SPY
  a round trip at the money against 1 cent in shares).
- **Why it differs:** strikes have only been chosen by dollar distance; delta 0.90 and anything beyond $2 are not in Q0. It also
  replaces my flat cost guesses in section 2 with a table, for every later test.

### 4. E1 - Scheduled-release cells (four cells, named now)

- **Cell a, release mornings, same-day.** Days with a CPI or jobs report at 08:30. At 09:35: long straddle, and short $2 iron
  butterfly, both closed at the 15:55 quotes. Data: Q0, 2018-2023 (release dates for 2018-2024 are on hand).
- **Cell b, Fed day, long.** Buy the same-day straddle at 13:55. Sell at 14:45. Data: Q0, 2016-2023, about 56 days with a same-day expiry.
- **Cell c, Fed day, short.** Sell the $2 iron butterfly at 14:35, buy back 15:55. Same days.
- **Cell d, release eve.** Buy the next-day straddle at 15:55 on the eve of a CPI or jobs report, sell at 09:35. Data: the
  overnight test's own trade file plus 2025-26 release dates (not on hand; about 24 nights).
- **Book reasoning. The books disagree, which is why it is a cell and not a rule.** Buy the day before the news (E Ch 28). A
  straddle bought just before is bought "after the rush and before the crush" and needs the move (P pp. 236, 285). Event straddles
  usually lose, and far strikes sold into an event self-destruct on the rare huge move (AE pp. 96-101). Volatility falls after a
  report and the first reaction often reverses (AD pp. 159-167). Sell before, buy back after (P pp. 237-243; his form uses stock).
  No wing-selling into an event (P pp. 187, 190-191). Stand aside an hour each side (E Ch 4).
- **Break-even:** the straddle needs about one window move (section 2.5); in cell b that is the Fed's own 50 minutes.
- **Most likely failure:** the release is in the price. And the sample: 56, about 100 and 24 days cannot meet a strict pass rule,
  so the most this gives is a forward-paper nomination. Spread: about $7 a straddle round trip, $13 a butterfly.
- **Why it differs:** release days were only split descriptively (Fed days at 15:00 / 15:30 in PM) or run on trade bars
  (a 13:55 Fed straddle, t 1.9, INV 60). CPI and jobs days have never been tried with options.

### 5. C2 - McMillan's diagonal butterfly, only when his two filters pass

- **Data:** QC.
- **Entry:** 10:00. Sell the same-day straddle at K (nearest F). Buy the next-day put at K - w and call at K + w, where w = the
  $1 step nearest the same-day straddle's middle price (borrowing his "one straddle price away", M p. 336; the choice is mine).
- **Condition, both his:** (i) same-day straddle at the bid at least 1.5 x the two wings at the ask; (ii) (w - net credit) less
  than the net credit (M p. 345).
- **Step 0:** count the days that pass. Fewer than 30 of 249: stop and report the count.
- **Exit:** 15:55. Buy back both same-day legs, sell both wings. Fees $5.60. Requirement in a no-margin account = w - credit.
  His second filter forces that under half of w: under about $250 a unit at SPY size (mine). At SPX size it is ten times that,
  so SPY or a mini contract only.
- **Book reasoning:** when the near straddle is "outrageously" priced against later options, sell it and own later-dated wings;
  buy the straddle back for less than the credit (M pp. 340-345). Limit a short straddle's risk whatever the wings cost (M p. 300).
- **Most likely failure:** it hardly ever fires. At fair square-root prices the two filters cannot both pass (mine: straddle $4.79
  against wings $3.53 at SPY $600, VIX 20). When it does fire the same-day option probably holds a release. And it is eight
  crossings: $13-14.
- **Why it differs:** the wings are next-day options and keep most of their value at the close. OF's verdict on the same-day
  wings was that the butterfly "keeps almost none" of the premium.

### 6. O1 - The morning after a big fall (measurement, then a put credit spread)

- **Data:** Q0 and daily closes.
- **Days:** same-day expiry days that follow a close-to-close fall of 1.5% or more (the threshold is mine; the book says "large").
  Control: all other expiry days.
- **Step 1:** the at-the-money straddle and put, strike nearest the price at 09:31, same contracts at 09:31, 09:35, 09:45, 10:00,
  at the middle price. Fair decay 09:31 to 10:00 is about 4% (mine). Does the straddle fall more on these mornings than on control mornings?
- **Step 2, only if it falls at least 5 points more:** sell the put nearest the price and buy the put $2 lower at 09:32. Buy the
  spread back at 10:00. Fees $2.80.
- **Book reasoning:** the morning after a large down day puts are "notoriously overpriced" in the opening rotation (M p. 509).
  First prints mislead and spreads narrow after the open (AE pp. 43, 92, 105).
- **Most likely failure:** 09:31 spreads are the widest of the day, and the short butterfly's worst hour here was 09:35 (PM).
  The claim is from floor days. A two-leg round trip is about $7-10 against a few dollars of volatility, and the direction noise
  on a $2 put spread is about $40 a trade (mine). Perhaps 90 such days in 8 years (my rough guess; count them first).
- **Why it differs:** no test has conditioned on the previous day's fall. It is a claim about the option's price, not about direction.

### 7. S1 - SPX iron condor one expected move out, held to cash settlement

- **Data:** NOT on hand (SPX quotes before 14:55). A first read is possible on QC in SPY form, closed at the 15:55 quotes, shown
  at the middle and crossed. A pull of SPXW quotes from 10:25 is the owner's decision.
- **Entry:** 10:30 and 12:00 (two cells). E = the same-day at-the-money straddle's middle price / 0.8.
- **Structure:** short call at the 5-point strike nearest F + E and short put nearest F - E; long call and put 20 points further
  out. At VIX 20: about 5 points of credit for 15 of risk (mine).
- **Exit:** none. Official close. Four crossings, $5.20.
- **Book reasoning:** short strikes one standard deviation out win about two times in three (P pp. 193-194; M pp. 326-328).
  Index options have been dearer than the move that followed (M pp. 693-694). Size at a third to a half (M p. 328).
- **Most likely failure:** Passarelli says this exact trade is "a statistical loser in the long run" after the bid-ask (P p. 195).
  Mine: the move must come in about 3% under the price just to pay about 0.25 points of crossing, and wing quotes are a nickel wide
  on a 2.5-point option. The at-the-money versions were about zero at these hours (PM).
- **Why it differs:** short strikes away from the money have only been run on trade bars (INV 59). SPX settlement halves the
  crossings against SPY. Hours before the last hour have never been read on SPX quotes. No regime gate: those are closed.

### 8. B1 - Next-day call backspread (only if M1's long side clears its bar)

- **Data:** QC. **Entry:** 09:35. Next-day expiry. Sell 1 call nearest delta 0.40, buy 2 nearest delta 0.20. Only for a net
  credit of zero or more. **Exit:** 15:55. Second line: hold to 15:55 the next day (Augen's two days). Requirement = strike gap - credit.
- **Book reasoning:** it loses slowly and wins quickly; close at a profit and start again (AD pp. 117-125). Open only for a
  credit; ratio from the deltas (M pp. 219-222).
- **Most likely failure:** worst result is at the long strike. Six crossings, about $9. Passarelli: "a very hard way to make
  money" (P pp. 304-310). If M1 shows day-session movement is not underpriced, this loses with it.
- **Why it differs:** no backspread or ratio has been tested here.

### 9. X1 - Leaving a deep in-the-money SPX spread: sell it, or lock it and wait? (measurement)

- **Data:** SA (already used; nothing sealed is touched).
- **Read:** at 15:00 and 15:30, for 10-point call and put spreads with both strikes at least 15 points in the money: (a) the
  bid-ask exit now; (b) hold to the official close; (c) hold and buy the opposite option at the short strike at its ask.
  Dollars a spread, each way, by year.
- **Book reasoning:** a full-value 5-point spread closes at 4.80-4.90 (M p. 166). With wide markets, buy the cheap opposite
  option at the short strike and hold to expiry (M pp. 332-334). In-the-money markets are the wide ones (P p. 184).
- **Most likely "failure":** it is a cost rule, not an edge. It matters only if a spread is ever worth holding.
- **Why it differs:** no exit-cost study exists. It puts a number on the last crossing of any SPX spread trade.

### 10. V1 - Augen's "instability" spikes as a trigger for a straddle (low)

- **Data:** Bars for the screen, Q0 for the trade.
- **Spike score:** bar change / (sample standard deviation of the previous 20 one-minute log changes x price) (AD pp. 100, 137-146).
- **Trigger, 13:00-15:15, first of the day:** the 20-bar standard deviation is in the bottom third of the day so far; then two
  bars within three bars with scores of 2.5 or more and opposite signs (thresholds mine; his are by eye).
- **Screen:** absolute SPY move over the next 30 minutes, against the median for that time of day over the prior 60 days.
  Go on only if the ratio's median is 1.25 or more (section 2.5: a straddle needs movement 11-30% above the price).
- **Trade:** buy the at-the-money straddle two stamps after the trigger, sell 30 minutes later. Fees $2.80.
- **Book reasoning:** a widening funnel of spikes, or a big opposite pair after calm, marks a sharp move of unknown direction
  (AD pp. 148-151).
- **Most likely failure:** already close to answered. The layers call the next hour's range at 0.81 and still cannot find a
  mispriced straddle (INV 16, 41). Quotes re-price within the minute (AD pp. 28-29) and spreads widen in fast markets (AD p. 9).
- **Why it differs:** only that the trigger is a named book rule and the hold is 30 minutes, not to expiry.

**Left out on purpose (mine):** the late "settled on a strike" butterfly (AE p. 137; pinning is not in the index and the late
butterfly failed on SPX); the resting low straddle bid (AE p. 135; cannot be tested honestly on top-of-book quotes); spike-shape
reversals and report fades by direction (AD Ch 4-5; the closed reversal family); any 0-2 day form of the dip-buy (rolling 1-day
calls was much worse, INV 70); volatility-percentile and cheap / dear gates (M pp. 769-786; closed, and vega is gone at one day).

---

## 5. What the books say will NOT work for a small no-margin account in same-day options

1. **Day-trading with options at all.** Wide spread, weak response to small moves. Use the underlying or delta 0.90 (M pp. 91-93).
2. **Minute patterns.** The next minute does not continue; a 20-minute breakout continues 43%; the bounce after a big down
   minute is $0.11-0.15 (AD pp. 28-29, 51-58). Moving-average rules made +24% and +30% on random numbers (AD pp. 67-73).
3. **Buying the last day's volatility.** The last day takes all the time value (P p. 42). A long straddle paid only on one or
   two big days, otherwise "a certain loser" (P p. 289). Long gamma has a negative expected return (M pp. 847-852). Event straddles
   usually lose (AE pp. 96-101). Buying overnight hoping volatility rebounds is "unproven" (AE p. 128).
4. **Cheap out-of-the-money options.** Not recommended; never because the price is low; never with a week left (M pp. 87-88, 93).
   A 0.19-delta call ends below its strike over four times in five (P pp. 77-81).
5. **A spread for a quick move.** A vertical needs the price at the short strike AND time to pass (P pp. 160-162). It reaches
   full width only near expiry (M pp. 587, 725-727). "In most cases" buy the option instead (M p. 733). Both strikes out of the
   money is "deceptive" (M p. 163).
6. **Defined-risk premium selling near the money.** A fair iron condor is "a statistical loser in the long run" after the
   bid-ask (P pp. 194-195). Butterflies and condors are break-even trades and four legs of cost make them poor tools (P p. 188).
   The butterfly is "not an overly attractive strategy" (M p. 325).
7. **Selling far, cheap options.** Short-dated strangles priced in fractions "should be avoided" (M p. 303). Never sell for a
   dime (P pp. 291, 303). Sold far strikes "self-destruct" on the rare huge move (AE p. 101).
8. **The strategies the authors actually like.** Augen's 1:3 ratios and late short straddles are naked, and their returns are
   quoted on a tiny debit with margin ignored (AE pp. 11-12, 93-96, 137). McMillan's top rank is naked or covered writing
   (M pp. 976-977). Rolling shorts for credits is a Martingale (M pp. 132-133). The twins with wings are the break-even trades of point 6.
9. **A directional butterfly without time.** An immediate move to the target earns about 0.30 of a possible 4.15 (P pp. 188-190).
10. **Stops on the option's own price.** They trigger badly in thin options; use the chart of the underlying (M pp. 29, 97; P pp. 96-97).
11. **Profit targets and selling half as a source of edge.** No evidence (AD p. 126). In a trend every such tactic is
    "something bearish" (M p. 101). At a fair price no stop or target changes the expected result; it only moves it around (mine, from P pp. 88-91).
12. **Volatility-level rules on one-day options.** Vega is 0.010 at one day (M p. 708). A same-day option is all gamma and theta
    (P p. 285). Percentile, "cheap" and "dear" rules need months (M pp. 778-779).
13. **Collecting the night or the weekend.** The decay is marked into the close ahead of time (AE pp. 43-45, 126; AD p. 7).
    Naked overnight shorts on the eve are risky by Augen's own word (AE p. 128).
14. **Trading the pin.** Measured only in a few heavy single stocks; "false pins" break (AE pp. 30, 35, 64-65).
15. **Delta-neutral scalping, boxes, conversions.** Need stock, margin or a market maker's costs (P pp. 121-129, 232-259;
    M pp. 428, 433, 446). Delta-neutral lasts "about a nanosecond" (M p. 155).
16. **SPY spreads left to expire.** A short leg can be assigned and the wing lost: the "limit" is not a limit unless the spread
    is closed first (M pp. 477, 495-496; P pp. 219, 291). SPX has no such problem (M p. 494).
17. **Size.** At most 15% of risk capital in bought options (M pp. 86, 243). One SPX at-the-money same-day option is $1,000-2,400
    at VIX 20 (mine). At SPX size a single long option breaks the book's rule for most of the day.

**My reading of the whole.** The books and the tests say the same thing in different words. A same-day option is a fair bet
with a toll on every leg. The toll is 6-17% of a single option and $11-13 of a four-leg trade. Direction skill of 54-60% would pay
it; the models here stop at 0.53-0.55. What is left to look at is not a new signal. It is the price of one expiry against the
next (C1, C2, M1), the cost per delta (K1), and a handful of release-day cells (E1). I expect most of those to fail too. They are
cheap, and each failure closes a family the books still hold open.
