# Specialist book, round 2: setups from the books, coded with the books' own rules (plan fixed before results)

Filed 2026-11-26 22:38 AEST (clock-read: 12:37 UTC), BEFORE any result. Owner, 26 Nov 2026: "go" (specialist book) and the books found in
his Downloads (Street Smarts, Crabel, Grimes, Trader's Toolkit). Extracts: `book_extracts\EXTRACT_2026-11-26_*.md`. Research, not advice.

## Why this round differs from round 1
Every setup's direction, trigger, parameters and exit come from the book (converted to SPY), so nothing is fitted here. Prices: SPY minute
bars, regular hours, 2016-01 .. 2025-10 (lockbox build, full days), daily bars built from them. Fills: a stop order fills at its level, or at
the minute's open if the market opens through it; an intraday stop exits at its level (or the minute open if gapped through). **Cost 1 bp a
round trip on every trade.** Index points converted at the book's era: S&P 0.80 / 1.60 points -> 0.3% / 0.6% of the open; ticks -> 0.02%.

## The setups (fixed list, 27; long and short mirrored unless noted)
Crabel: CR1 day after a contraction day (NR4 or NR7 or ID/NR4 or 2-bar NR or 3-bar NR in 20 days) -> buy stop open + 0.3%, sell stop open - 0.3%,
first fill trades, the other level is its stop, exit 15:55 | CR2 same with 0.6% | CR3 day after WS4 or WS7 -> fade: sell at open + 0.3% / buy at
open - 0.3% (limit), stop 0.6% away, exit 15:55 | CR4 stretch ORB (stretch = 10-day mean of min(H-O, O-L)), entries only 09:30-10:30, other side
stop, exit 15:55 | CR5 first touch of open +- 0.8% -> enter in that direction, exit 15:55 | CR6 four down closes -> buy at the close, sell next open
(4 up closes -> sell, buy back next open) | CR7 gap >= 0.25% -> stop at open +- 0.6% in the GAP direction only, exit 15:55 | CR8 inside day that
closed up + higher open -> buy the open (mirror), exit 15:55 | CR9 upthrust day (Crabel definition) -> BUY at its close (the book's S&P result),
exit 3 days later at the close.
Street Smarts: SS1 Turtle Soup (new 20-day low, prior 20-day low >= 4 days back) -> buy stop prior low + 0.05% that day, stop the day's low,
exit 15:55 | SS1b same, exit the 2nd day's close | SS2 Turtle Soup Plus One (close at / below the prior 20-day low, prior low >= 3 days back) ->
next day buy stop at the prior low, stop the lower of the two lows, exit the 3rd day's close | SS3 80-20 (yesterday opened top 20%, closed bottom
20% of its range; today trades 0.05% below yesterday's low) -> buy stop at yesterday's low, stop today's low so far, exit 15:55 | SS4 Momentum
Pinball (RSI(3) of the daily change < 30) -> next day buy stop above the 09:30-10:30 high, stop its low, hold overnight if in profit at the close
else exit 15:55, overnight exit next day 15:55 | SS5 2-period ROC flip -> enter at the close on a fresh flip, exit next close | SS6 Holy Grail daily
(ADX(14) > 30, low touches EMA(20)) -> next day buy stop above the prior high, stop the touch day's low, exit 3rd day close | SS7 ADX Gapper
(ADX(12) > 30, +DI(28) > -DI(28), open below yesterday's low) -> buy stop at yesterday's low, stop today's low, exit next open | SS8 Whiplash (gap
below yesterday's low, close > open, close in top half) -> buy at the close, sell next open if below entry, else next close | SS9 3-day unfilled
gap (gap down with high < yesterday's low) -> buy stop above the gap day's high within 3 days, stop the gap-day low, exit 5 days after entry |
SS10 ID/NR4 -> next day stops both sides, same-day stop-and-reverse at the other side, exit the next day's close | SS11 HV(6)/HV(100) < 0.5 and
inside day or NR4 -> as SS10 | SS12 Smart Money Index (-(first-hour change incl. gap) + last-hour change, in %) > +0.4% -> buy next open, exit
next close (< -0.4% -> sell).
Toolkit / papers: TK1 VWAP trend checked every 30 min from 10:00 (long above session VWAP, short below, flat 15:55) | TK2 VWAP reclaim 10:00-11:30
(a 1-min close back above VWAP after being below) -> long to 15:55 (mirror) | TK3 first 5-minute bar direction -> enter 09:35 open, stop the
bar's other extreme, target 10R else 15:55.
Grimes: GR1 failure test at yesterday's high / low (5-min bar probes beyond by >= 0.05% and closes back inside) -> enter at that close, stop at the
probe extreme, exit 1R or 15:55 | GR2 daily close outside the Keltner band (EMA 20 +- 2.25 x ATR(20)) -> fade at the next open, exit 3rd day
close | GR3 three down closes -> buy the close, exit next close.

## Reading (fixed)
Per setup and period (2016-19, 2020-23, 2024-25): trades, net mean bp, hit, t.
- **Setup passes** if net mean > 0 in 2016-19 AND 2020-23 with the pooled 2016-23 t >= 2. **Book** = passing setups, equal weight, read once on
  2024-25 (net bp a day, 90% lower bound, Sharpe, each year); **book PASS** = 2024-25 mean > 0 with the 90% lower bound > 0 and both years > 0.
- **Luck check:** each setup's trade results with signs flipped at random per trade (500 draws) -> how many setups would pass by chance; the
  real pass count must beat its 95th draw.

## Amendment 1 (26 Nov 2026 22:40 AEST, after the first run): Holy Grail coding slip
SS6 made no trades: the code required ADX(14) to be rising on the touch day, but the book says the ADX usually turns down during the pullback.
Fixed to: ADX(14) > 30 on the touch day, or ADX > 30 and rising within the 3 days before it. Rerun; nothing else changed.

---

## RESULT (26 Nov 2026 22:40 AEST, clock-read 12:40 UTC; train2 `~/fwdTT/book_r2`, `specialist_book_r2_v1.py` -> `optB_out_v1\book\`): FAIL
28 setups (27 + Turtle Soup held to the next close), 2,454 days, 1 bp cost. **Setups passing 2016-23: 0** (random sign-flip null: mean 0.66,
95th draw 2). No book could be formed.
- **Losers with the book's own rules:** Turtle Soup and Plus One (hit 20-30%), 80-20 (-5 bp, all periods), Momentum Pinball, 2-period ROC flip
  (-4 / -12 bp), ADX Gapper (-16 / -30 / -37 bp), Smart Money Index, Crabel inside-day + open (-4 / -32 / -23 bp), expansion fade, first-5-minute ORB.
- **Positive in all three periods but too weak to pass (t < 2 pooled):** Crabel contraction ORB 0.3% (+5.5 / +3.1 / +4.2 bp, 231 / 310 / 139 trades),
  Keltner close-outside fade, buy the upthrust close (tiny n), 3-day unfilled gap reversal, VWAP reclaim 10:00-11:30 (+0.3 / +1.9 / +5.5).
- **Daily mean-reversion items** (3 down closes buy the close: -3.5 / +32 / +48 bp; Keltner fade; buy upthrust) carry the same SPY behaviour the
  dip-buy book already uses.
**Reading.** The classic short-term setups, coded exactly as the books give them, do not beat costs on SPY 2016-2025; the strongest thread is
again short-term daily mean reversion (already the dip-buy book) and a weak contraction-breakout tendency.
