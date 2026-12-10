# PREREG: the 1m / 5m card only in busy hours, sides apart, against a plain fade baseline (8 Dec 2026, ~12:00 AEST, Claude) - written before any split is scored

**Why:** the SPY session (8 Dec): the only SPY card left standing pays ONLY inside a busy-hour gate (last-60-minute realised volatility above a
frozen cut), on the buy side only; outside the gate it earns nothing; plain gate rules without the card earn about zero; run the dumb baselines
beside it and score the sides apart. Owner: "check with the other session"; "keep trying".

## Known before the test
- The frozen card (`PREREG_2026-12-08_crypto-1m5m-card-own-trades_v1.md`) on all windows 16 Nov - 4 Dec at the real asks: C3 585 trades, won 49.6%,
  -6.2% a trade; C3b -9.3%. These markets settled on the old rule. Not yet split by volatility or by side.
- Our own trades: the quiet third earned least (+4.5% a trade), the middle most.

## Rules (card points and T unchanged; busy = the coin's rv60 in the top third of its own rv60 over all windows of EARLIER days; first two days none)
- G1: the card's side, busy windows only. G2: G1, Up side only. G3: G1, Down side only.
- B1 (baseline): in busy windows, buy against the last 5-minute candle every time (fade), at the ask.
- Each read on all windows and on windows the models did not trade ("b").

## Reading and bar (as C3b, set before the scores)
- Trades, won, mean ask, mean a trade, total, t by window, Sharpe, weeks.
- Worth the forward read only if, on the "b" set: at least 60 trades; mean at least +4% a trade; t at least 2.0; positive in two of three weeks; and
  above B1b's mean a trade. A pass is read on the new-rule forward rows at the 14 Dec read before anything else; nothing goes into the pilot
  without the owner.

## Expected, written first
- The card lost 6 - 9% a trade overall on these markets; a third of it will not turn that into +4%. Chance any G passes ~10%.

## RESULT (8 Dec 2026, ~12:10 AEST): NONE PASSES - in busy hours the card breaks about even
`crypto_card_busy_gate_v1.py` (train2). Busy windows 2,218 of 6,412 with a cut.
- G1 (card, busy): 143 trades, won 53.1%, ask 0.513, +1.2% a trade, t 0.12; G1b 115, +0.6%, t 0.05.
- G2 (Up only): 89, 53.9%, ask 0.525, -0.3%; G2b 67, -2.4%. G3 (Down only): 54, 51.9%, ask 0.493, +3.8%; G3b 48, +4.7%, t 0.23 (under 60 trades).
- B1 (fade the last 5 minutes in busy windows): 2,072 trades, won 51.7%, -2.0% a trade; B1b -2.8%.
- Against what was written first: as expected. Reading: the busy gate lifts the card from -6% to about 0% a trade here (as on SPY, the gate helps),
  but not to an edge at prices near 0.51; the plain fade loses. These markets settled on the old rule. The card (all windows, G1 and C3) is read
  again on the new-rule forward rows at the 14 Dec read, unchanged.
