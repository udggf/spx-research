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

## RESULT (6 Dec 2026, after Amendment 1; `qer_result_v1.json` on train2): PASS by the rule, with two caveats
- 55 usable quarters 2010 - Q3 2025. (a) Quarter ends with SPY's quarter-to-date lead over TLT >= 5%: 27; SPY close T -> close T+1 +40.2 bp (70% up, median +42, t 2.65)
  against +5.1 bp on all other days. PASS (>= 10 bp, >= 60% up, above control, >= 8 events).
- Mirror (lead <= -5%): -35.9 bp (10; median +24.8). (b) Pre-positioning (T-4 with lead <= -5%, close T-4 -> close T): +149 bp (11, 73% up, t 1.53); its mirror -2.7.
  Month-ends: lead >= 3% -> next day +26.5 bp (59, 68% up, t 2.21); lead <= -3% -> -26.0 (33).
- Caveat 1 (decay): 2010-2020 carries it; the nine 2022-2025 cases: +264, -42, +12, -4, -17, +21, -25, -3, +34 bp (median -3; the mean rests on 30 Sep 2022).
- Caveat 2 (options, information): SPX call expiring the next session, 16:01 ask -> 15:55 bid next day, on the 2022-25 cases: +204, -100, (no row), -99, -99, -25, -100,
  -92, +105% (mean about -26%); sold at 09:36: +16, +48, -20, -41, +10, +18, +7, -66, -53%.
- Owner rule tonight: "if they hold, freeze them": frozen as a SPY-level LEAD on forward paper (`PREREG_2026-12-06_quarter-end-forward-paper_v1.md`), NOT part of
  Trading Model V1 (its recent years and its option form are weak).
