# DIAG 2026-11-28 ~23:40 AEST: which misses are the bot's own fault? (`bot_own_misses_v1.py` -> `.out`, `.csv`; diagnosis only)
v3 leave-one-out on the 96: kappa +0.286. His notes classed sure / unsure / none (word list: could also, maybe, may, might, unclear, not sure,
?, wait, but, either, hold is reasonable, hoping, possib, potential).
- Right: sure-note calls 25 / 40, unsure 20 / 40, no note 7 / 16.
- **What-if:** if the bot fixed only its misses on his SURE calls (15), kappa would be **+0.53**; adding the no-note calls, +0.68. So the 0.45 goal
  is within the bot's own errors; his close calls are not the blocker.
- The 15 own misses fall into five themes:
  1. **Fade a single-timeframe extreme** (m084 "High level on daily" sell, m085 "Overbought on 15m" sell, m088 "Extreme oversold" buy): bot did the opposite or held.
  2. **Big gap = wait** (m106 "3% gap up" hold, s032 "gap up day ... hold"): bot bought; v3 has the signed gap but not its size.
  3. **No short into an oversold / all-down market** (m110, s038, s040 holds; clarification 3): bot sold with its highest confidence (0.63-0.73).
  4. **Short-frame momentum / middle line holding** (m086, m101, s014, s026 buys): bot held or sold although 1m / 5m pointed up (s026 even had the reversal setup).
  5. **1m engulfing / 1m downtrend** (m112 sell with a solid red 1m candle, s037 sell): bot bought, against its own strongest read; the kNN half
     (nearest past moments) can overrule the candle read.
