# PREREG 2026-11-28: bot v3 = the owner's own reads (clarifications 9-11) + Nison patterns only at his levels (v1)

Filed 2026-11-28 22:42 AEST (Python zoneinfo clock), before any code was run. Owner: "Yes code it, maybe teach bot Nison candle book".
s045-s079 have NOT been answered or read. This bot is frozen the moment its leave-one-out report is written, whatever it shows, and is
scored once on s045-s079 beside Antigravity's frozen Plan Bot and Claude's bot v2 (three bots, labelled; read as a 3-way comparison).

## Inputs (22; all from candles before t; unified clean 1m source)
- **Solid confirming candle (clar. 11):** `solid1`, `solid5` = +1 / -1 if the last finished 1m / 5m candle has body >= 60% of its range and
  >= 1.2x the median body of the 20 before it (sign = colour), else 0. `star1` = 1 if the last 1m body <= 25% of range and <= 0.5x median body.
- **Reversal setup (clar. 11):** `short_dir` = sign(1m middle-line slope) + sign(5m); `long_dir` = sign of 1h + 4h + D slopes; `long_pos` =
  mean band position of 1h / 4h / D; `rev_setup` = +1 if short_dir >= 1 and long_dir <= -1 and long_pos < 0, -1 for the mirror, else 0.
- **His levels (clar. 4, 10):** major lows = yesterday's low + 15m swing lows of the last 8 days (5 candles either side) that have a lower
  tail >= 40% of the candle or were tested twice (within 0.25 ATR); major highs mirrored. `sup_d` / `res_d` = distance from the last close
  to the nearest major low below / high above, in 15m ATR (cap 10); `sup_broken` / `res_broken` = one of the last 3 finished 15m closes
  crossed below a major low / above a major high.
- **Unclear (clar. 7, 10, 11):** `unclear` = 1 if |short_dir| < 2 and |15m band position| < 0.6 and no solid 1m candle and no level broken.
- **Higher-timeframe candle shape (clar. 9):** forming D / 4h / 1h body and (lower tail - upper tail), each over the candle's range (6 inputs).
- **Nison at his levels:** the skill's `candle_metrics.py` (unmodified) on the last 40 candles of 15m and of 1h; `nison15` / `nison1h` = +1
  if a bullish signal with its prior-trend context ends in the last 3 candles AND sup_d < 1.0; -1 for a bearish one with res_d < 1.0; else 0.
- `m1_band` (1m band position, for the no-chase rule) and `gap` (today's open vs yesterday's close, %).

## Model (fixed now, not tuned): the same recipe as Antigravity's frozen bot
0.5 x kNN (k = 5, inverse distance, standardised) + 0.5 x balanced logistic (sqrt class weights, L2 1.5), 3 classes. Training for the freeze:
the 90 unedited full-screen moments + teach-back 30. Exit for money: E2 (5m middle line lost for 2 closes, or 1h flip; cap 60; NaN bid = $0).

## Report before freezing (descriptive only; nothing is changed after it)
Leave-one-out on the 96 (training = the other 95 + TB 30): kappa all / unedited 90; calls mix; same-side agreement; the inputs that separate
his buys and sells. Bars on s045-s079 (the same as the other two bots): kappa >= +0.338; money > 0, > fixed 60, trim > 0, > 95% of random.

## REPORT and FREEZE (2026-11-28 ~22:50 AEST; `bot_v3_owner_reads_v1.py` -> `.out`; `FROZEN_2026-11-28_bot-v3.json`; scorer `claude_bot_score_s045_v3.py`)
Leave-one-out on the 96 (descriptive, plain LOO; no setting was chosen): kappa +0.286, unedited 90 +0.317; exact 54.2%; calls [47, 18, 31]
vs his [40, 24, 32]; same side where both trade 80% (59). His reads separate his buys from his sells strongly: solid 1m candle +0.59 sd,
solid 5m +0.58, daily tails +0.53, reversal setup +0.48, 1h tails +0.46, 4h tails +0.43. Weak: `unclear` fires on 4% of his holds vs 8% of
his trades (it does not capture his waits); Nison-at-level fires on 16-19% of moments. Clarifications 10 / 11 came from two of these 96
moments (s001, s005), so this report is slightly optimistic. Frozen as is; scored once on s045-s079.
