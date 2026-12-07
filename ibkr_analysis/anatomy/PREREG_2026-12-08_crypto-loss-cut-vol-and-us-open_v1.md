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
