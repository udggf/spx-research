# PREREG 6 Dec 2026: quarter-end pension / target-date rebalancing (research method 3), SPY against long bonds

Source: Gemini paste (method 3, citing Harvey, Mazzoleni & Melone 2025; Parker, Schoar & Sun 2023). Overnight grant. Written before any number.

## Signals (daily, moomoo qfq closes; bond leg = TLT, the bond fund we hold; quarter-to-date spread dR = SPY QTD return - TLT QTD return, from the last close of the
previous quarter)
- (a) Post-rebalance bounce: at the quarter's last session T, if dR >= +5% (equities outran bonds, so funds sold equities into the quarter end): SPY close T -> close
  T+1. PRIMARY.
- (b) Pre-positioning: at session T-4, if dR <= -5% (equities lagged, so funds will buy): SPY close T-4 -> close T.
- (c) Information: the mirror cases ((a) with dR <= -5%, (b) with dR >= +5%) and month-ends with |dR (month to date)| >= 3%.
- Data: Jan 2010 - 19 Nov 2025, reserved rows dropped (`holdout_2021.keep`), quarters touching the reserved gap left out. Control = all other close -> next close.

## Reading (fixed now)
- PASS (freeze + forward paper): (a) mean >= +10 bp, >= 60% positive, above the control, at least 8 events. With fewer than 8: NOT JUDGEABLE. Options form (SPX
  next-day call 16:01 -> 15:55 next day, 2022-25) shown as information only (too few events).
- Expected, written first: about 10-15 qualifying quarter-ends for (a); a small positive mean with large swings; PASS about one in five.

## Amendment 1 (review, before any number)
- The window 2010-01-01 - 2025-11-19 is applied to the data; close -> next close returns across the reserved gap (or past the last row) are removed from every line,
  the control included. The options information line is not computed tonight (too few events in 2022-25).
