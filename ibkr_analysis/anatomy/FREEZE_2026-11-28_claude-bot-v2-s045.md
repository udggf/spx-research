# FREEZE 2026-11-28 22:00 AEST: Claude's bot for the fresh SPX desk test s045-s079 (head-to-head with Antigravity's frozen Plan Bot)

Clock 2026-11-28 21:59:48 AEST (Python zoneinfo). s045-s079 answers have not been read; no feature of those moments has been computed by Claude.

## The bot (unchanged since its own pre-registration, PREREG_2026-11-28_bot-v2-wait-balance-levels_v1.md, results 21:55)
- Frozen file: `FROZEN_2026-11-28_bot-v2.json` (34 inputs: 16 must-haves + 8 forming 4h / D candle shape + 10 levels / stretch;
  the prereg text said "9 new" but lists all 10 that are used). Balanced logistic trained on every Buy / Sell he made (470 set + SPX desk
  trades); says Hold when |P(buy) - 0.5| < 0.05.
- Why this one and not another: it was frozen before Antigravity's results were seen. Choosing a different Claude bot now, after
  comparing scores on the 96, would be selection on the 96. On the 96 it scored kappa +0.183 (weaker than Antigravity's +0.325), but where
  it trades it took his side 91% of the time (32 moments).

## Scoring (fixed now) - `claude_bot_score_s045_v2.py`, run once after all 35 are answered
- Agreement: 3-class kappa against his clicks (bar +0.338, the same as Antigravity's); exact %; side agreement where both trade.
- Money (report beside Antigravity's): real SPXW quotes (`extract_quotes_spxdesk_v1.parquet`), NaN bid = $0, ATM at t+1, fixed 60 and the E2
  other-timeframe exit (5m middle line lost for 2 closes, or 1h flip, cap 60); trim 2; random direction 10,000 runs.
- Head-to-head reading: with ~20-28 trades each, a money difference between the two bots under ~10 points a trade is not a difference.
