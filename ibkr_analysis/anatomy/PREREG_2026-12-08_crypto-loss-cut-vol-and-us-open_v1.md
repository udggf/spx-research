# PREREG: cutting losses by volatility regime and around US data / stock open (8 Dec 2026, ~10:50 AEST, Claude) - written before any rule is scored

**Owner, 8 Dec:** "Sure keep trying" (after: "we need ways to cut loss").

## What is known before the test
- 574 either-model trades, HOLD +76.2, Sharpe 12.0, worst day -13.4, worst drop 18.5. Fourteen rules to cut losses have failed today and on 7 Dec
  (exits, pauses, agreement, side, edge floor, shared-window stakes). A linear classifier on 23 inputs (rv60 among them) could not pick losers.
- Trades have NOT been split by the coin's recent volatility in terciles, nor by the US 13:30 UTC data / 14:30 UTC stock-open windows.

## Rules, fixed now
- **V. Volatility regime** (rv60 = the coin's 60-minute realised volatility, as recorded with each trade). Tercile cut points per coin from the
  trades of EARLIER days only (none for the first two days: those days are kept whole):
  V1 skip the top third; V2 skip the bottom third; V3 skip both (keep the middle third).
- **E. US scheduled hours** (Nov - Dec, US on standard time): E1 skip windows opening 13:30 UTC (US data releases at 8:30 New York);
  E2 skip windows opening 14:30 and 14:45 UTC (US stock open at 9:30 New York); E3 skip both.

## Reading (same bar as today's loss-cut tests)
- Total, Sharpe, worst day, worst drop, weeks; losses and wins removed.
- WORTH THE FORWARD READ only if all hold: Sharpe at least 1.0 above HOLD's; total at least 90% of HOLD's; worst drop no larger than HOLD's; better
  than HOLD in at least two of the three weeks; Sharpe beats at least 95% of 2,000 random skips of the same size (seed 0).
- Best by Sharpe named; read on the forward rows on 14 Dec; nothing in the pilot changes without the owner. None: recorded, next idea named.

## Expected, written first
- V: the model already uses rv60; a tercile cut removes winners and losers alike. Chance one qualifies ~15%.
- E: few trades (about 1 - 2% each); too small to move Sharpe by 1.0. Chance ~5%.

## RESULT (8 Dec 2026, ~11:00 AEST): NONE OF THE SIX QUALIFIES - one near miss that halves the worst drop (V2, skip the quiet third)
`crypto_loss_cut_vol_usopen_v1.py` (train2). 503 trades had cut points (first two days kept whole). HOLD +76.2, Sharpe 12.0, worst day -13.4, drop 18.5.
- V1 (skip the wildest third): +57.0 (75%), Sharpe 11.7, worst day -8.7, drop 12.0; 0/3 weeks.
- **V2 (skip the quietest third): +67.9 (89%), Sharpe 13.2, worst day -5.6, worst drop 8.7; removed 84 losses and 101 wins; better in 1/3 weeks;
  beats 86% of random skips.** Passes Sharpe (+1.2) and drop; misses total (89% against 90%), weeks (1 of 3) and the random-skip check (86%).
- V3 (middle third only): +48.6 (64%), 11.9, worst day -2.4, drop 6.2.
- E1 (skip 13:30 UTC): 4 trades, +74.6, 11.6. E2 (skip 14:30 / 14:45 UTC): 18 trades of which 15 won; skipping them costs: +65.9, 10.6. E3 +64.3, 10.3.
- By volatility third (descriptive, cut points from earlier days): top 200 trades, won 58%, +9.6% a trade; middle 118, 65%, +25.7%; bottom 185,
  55%, +4.5%. The quiet third earns least, and skipping it removed almost as many losses as wins (84 / 101), which no other skip did today.
- Against what was written first: V closer than expected (V2 a near miss); E as expected (and the US-open windows were mostly winners).
- **Next, written before the forward rows are read (14 Dec read):** V2 unchanged (cut points from earlier days only, per coin). Confirmed only if,
  on the forward rows, the quiet third again earns less a trade than the other two together AND V2's Sharpe beats flat's AND its worst drop is
  smaller. Twenty-one loss-cut rules have been scored on this sample now; V2's near miss is read with that in mind.
