# PREREG 2026-11-28: bot v3.2 = v3 + fixes for its own five miss themes (v1)

Filed 2026-11-28 23:35 AEST (Python zoneinfo clock), before any code was run. Owner: "Ok let's do it" (fix the bot's own misses on his
sure calls, `DIAG_2026-11-28_bot-own-misses_v1.md`). s045-s079 unanswered and unread.

## Honesty note
The fixes were designed by reading the bot's misses on the 96, so ANY score on the 96 is flattered and is shown only as a bug check (calls
must not collapse, as v3.1's did). The only evidence will be s045-s079, if he answers them. Frozen as written below, whatever the bug check shows,
unless it shows a real bug (a crash or a degenerate model calling one class > 85% of the time), which would be fixed and logged.

## Changes to v3 (all soft inputs, no hard gates), 8 new inputs (30 in all)
1. Gap size: `abs_gap` = |today's open / yesterday's close - 1| in %.
2. Single-timeframe extremes: `ext_max` / `ext_min` = highest / lowest band position among 15m, 1h, 4h, D.
3. No trade into an exhausted run (clarification 3): `os_down` = 1 if long_pos < -0.6 and short_dir <= -1; `ob_up` = 1 if long_pos > 0.6 and short_dir >= 1.
4. Short-frame momentum / middle line holding: `mid_hold` = +1 if the last 1m and 5m closes are above their middle line and one of the last 5
   1m lows touched it (within 0.1 sd), -1 for the mirror, else 0.
5. 1m / 5m engulfing: `eng1` / `eng5` = +1 / -1 if the Nison detector finds a bullish / bearish engulfing (context met) ending on the last
   finished 1m / 5m candle.
6. Candle read over neighbours: the blend stays 0.5 kNN + 0.5 balanced logistic, but when a strong candle read is present (solid1, eng1 or
   eng5 non-zero) and the kNN half's side disagrees with the logistic half's side, the logistic half alone decides.
Training for the freeze: 90 unedited full-screen moments + teach-back 30 (as v3). k = 5, L2 = 1.5 (as v3).

## BUG CHECK and FREEZE (2026-11-28 ~23:45 AEST; `bot_v3_2_own_misses_v1.py` -> `.out`; `FROZEN_2026-11-28_bot-v3-2.json`)
Even on the 96 it was designed from, v3.2 is WORSE: kappa +0.136 (v3 +0.286); calls [40, 22, 34] now match his mix [40, 24, 32], same side
74%. It fixed 5 of v3's 15 sure-call misses but broke 15 calls v3 had right (42 right vs 52). Not degenerate, so frozen as registered, but it
is not a candidate. Reading: with ~120 labelled moments, each extra input adds more noise (above all to the nearest-neighbour half, whose
distances get diluted) than its 2-4 target cases can teach. Fixing misses one theme at a time does not work at this sample size.
