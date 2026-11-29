# Extract: Raschke & Connors, Street Smarts (1995) - testable setups (owner's PDF, Downloads)
Extracted 26 Nov 2026 by a reader agent (text via pdftotext; image tables read separately). Printed page numbers. Rules in our own words.
**This copy lacks the appendix** (Moore Research back-test tables A.1-A.20 and the HV formula). Night sessions ignored throughout (regular hours
only). Tick offsets: express as % of price or of ATR for SPY [inferred].

General money management (pp. 3-11, 128-130): whole position at once; initial stop 1-2 ticks beyond the latest swing; scale out / trail as it
works; take everything on a climax or range-expansion bar in your favour; exit if it goes dull; never hold a loser overnight.

| # | Setup (pages) | Signal TF | Rules (long; shorts mirror) | Entry / stop / exit | Horizon | Data |
|---|---|---|---|---|---|---|
| SS1 | Turtle Soup (12-21) | daily (also 10-min, 20 bars) | new 20-day low today; the prior 20-day low (min Low[t-20..t-1]) was made >= 4 sessions earlier | buy stop 5-10 ticks above that prior low, today only; stop 1 tick under today's low; trail fast; re-enter at the same price on day 1-2 if stopped | hours to days | daily + minute |
| SS2 | Turtle Soup Plus One (22-30) | daily | day 1 makes a new 20-day low, prior 20-day low >= 3 sessions back, day 1 CLOSES at / below it | day 2 only: buy stop at the prior 20-day low; stop 1 tick under the lower of day-1/day-2 lows; partial profit in 2-6 bars, trail | 2-6 days | daily + minute |
| SS3 | 80-20's (31-35) | daily setup, intraday trade | yesterday opened in its top 20% and closed in its bottom 20% of range; today trades 5-15 ticks below yesterday's low | buy stop at yesterday's low; stop near today's low; flat by the close; optional: setup bar range above normal | intraday | daily + minute |
| SS4 | Momentum Pinball (36-41) | daily indicator | LBR/RSI = RSI(3) of the 1-day change (C - C[1]) [also test RSI(3) of close]; day 1 below 30 (sell: above 70) | day 2: buy stop above the first-hour (09:30-10:30) high, stop at first-hour low; one re-entry; hold overnight if in profit at the close, exit day 3 (morning follow-through or close) | overnight | daily + minute |
| SS5 | 2-period ROC flip (42-47) | daily | pivot P(t) = C(t) - C(t-2) + C(t-1); long at the close when the close crosses above the pivot (fresh flip), short when below | enter at the close, exit next day (authors: 8 of 11 on Dec 1994 S&P); filter ADX 16-30 | overnight | daily |
| SS6 | The Anti (48-57) | daily or 5-min | stochastic 7 / slow 4 / %D 10: %D rising; %K pulls back >= 2-3 bars toward %D then hooks up | buy next bar open (or buy stop above prior bar high after >= 3 bars of opposite slopes); stop under entry bar / swing low; exit in 2-4 bars or on a range-expansion bar | 10-20 min (5-min) / 2-4 days | daily / 5-min |
| SS7 | Holy Grail (58-62) | any (daily, 60-min, intraday) | ADX(14) > 30 and rising (strong trend); price pulls back to touch the EMA(20) | buy stop above the prior bar high after the touch; stop at the pullback low; target the last swing high; ADX must re-rise above 30 before the next trade | intraday / days | bars of that TF |
| SS8 | ADX Gapper (63-69) | daily filter | ADX(12) > 30, +DI(28) > -DI(28); today OPENS below yesterday's low | buy stop at / 1 tick above yesterday's low; stop at today's low; trail; hold into next morning if strong (authors: better); variant without a gap: down open in an ADX > 30 uptrend, buy when back above yesterday's close | intraday / overnight | daily + minute |
| SS9 | Whiplash (71-73) | daily | gap below yesterday's low; close above the open and in the top 50% of the range | buy market-on-close; next day: sell at the open if it opens below the entry, else trail (authors: ~60% headstart, slight sell-side bias) | overnight | daily (+ next open) |
| SS10 | 3-day unfilled gap reversal (74-79) | daily | gap down that does not fill (today's high < yesterday's low) | buy stop 1 tick above the gap day's high for 3 sessions; stop at the gap day's low; trail (2-7 days) | multi-day | daily |
| SS11 | Spike & ledge / Fakeout-shakeout / Three little Indians (80-87) | intraday | subjective climax patterns (authors: "impossible" to back-test) | - | intraday | zigzag sketches only |
| SS12 | Wolfe Waves (88-95) | 5-min / 60-min | 5-point geometry: point 3 below point 1, point 4 above point 1; buy at the 1-3 line (point 5) after a reversal back above it | stop under point 5; target the 1-4 line | intraday / days | zigzag |
| SS14 | Morning News Reversal (99-103) | 08:30 releases | report pushes price beyond yesterday's high / low by a set amount (bonds 4 ticks) | stop entry back inside the prior extreme; stop at the day's extreme; breakeven fast; re-entry allowed | intraday | ES pre-market + release calendar |
| SS15 | Big Picture News Reversal (104-108) | daily | extraordinary shock move (~10%+); buy stop at the last pre-event close | stop at the post-event low; hold weeks-months | weeks | daily + VIX |
| SS16 | ID / NR4 (109-114) | daily | today inside day AND narrowest range of the last 4 | next day: buy stop above high + sell stop below low; same-day stop-and-reverse at the other side; exit MOC on day 2 if not in profit, else trail (Connors: hold longer than Crabel's day trade) | 1-4 days | daily + minute |
| SS17 | HV(6)/HV(100) < 0.5 + inside day or NR4 (115-121) | daily | volatility compression + small day | day 2 stops both sides, same-day reversal, trail 1-4 days | 1-4 days | daily + minute |
| SS18 | Smart Money Index daily (122-123) | daily | SMI = -(first-hour change incl. gap) + (last-hour change, 15:00-16:00); > +20 Dow points: buy next day; below -20 [sign lost in this copy]: sell | next day | next day | minute (scale 20 Dow pts ~ 0.4%) |
| SS19-21 | TICK divergence, extreme TICK fade, TRIN 5-day | - | need NYSE TICK / breadth | - | - | DATA WE LACK |
| SS22 | A/D Market Buster (140) | daily | RSI(3) of 3-day avg advances - declines ticks up from < 30 with thrust < 40, above 100-day EMA (sell mirror below) | 3-day exit or 2% stop | 3 days | NEEDS BREADTH |

Authors' claims (unverified; appendix missing): 80-20 background (Moore): after a close in the top/bottom 10% of the range, the next morning
exceeds that extreme 80-90% of the time but closes beyond it only ~50%; Whiplash ~60% headstart; ROC flip 8 of 11; ADX Gapper better held
overnight; Pinball "one of the most consistent"; most monthly profit from 2-3 big trades.
