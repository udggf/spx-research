# PREREG 2026-11-28: do the Nison standouts (piercing pattern, bullish harami) hold on SPY days he never saw? (v1)

Filed 2026-11-28 23:00 AEST (Python zoneinfo clock), before any result. Owner: "the Nison patterns that worked well that I am not using
could be added". Laptop only; no option money in this step.

## Where the idea came from (discovery set, already used)
`nison_study_v1_signals.csv`: at his 522 answered moments SPY rose over the next 60 minutes 57.9% of the time. After a piercing pattern
(any timeframe, finished candles, prior trend met, last 3 candles) it rose 68.3% (139); after a bullish harami 63.2% (220); after a bearish
harami also 64.4% up (so harami looks like no signal). About 27 patterns were looked at, so a standout or two is expected by luck.

## Confirmation set (fresh)
- 600 random trading days 2016-2026 from the unified clean 1m source (seed 20261128), excluding every date of his 96 / 470 / teach-back /
  SPX desk moments (s000-s079 dates included, answers not read).
- Decision points: every 30 minutes 10:00-15:00 ET (11 a day, 60 minutes of data after each).
- Detector: the skill's `candle_metrics.py` unmodified, on the last 40 finished candles of 1m, 15m, 1h and 4h; a signal counts if its last
  candle is among the last 3 and its prior-trend context is met (as in the discovery study).
- Outcome: SPY close 60 minutes later vs the last close before the point (%), and up / down.

## Pass (for each pattern; both reported)
Up-rate after the pattern minus the up-rate at all decision points (same days, same times) >= +5 points, AND the mean 60-minute move after it
above the all-points mean, AND a day-clustered bootstrap (10,000) puts the up-rate difference above 0 in >= 99% of resamples.
A pass means only "worth pricing on options next" (pre-registered separately); a fail ends this idea.

## RESULT (2026-11-28 ~23:05 AEST; `nison_standouts_confirm_v1.py` -> `.out`, `.csv`)
6,600 fresh points on 600 days; SPY up over the next 60 min 53.2% at all points.
- Piercing pattern: 870 times, up 52.0% (-1.2 points vs all points). **FAIL.**
- Bullish harami: 1,513 times, up 53.9% (+0.7 points; above 0 in 70.7% of day resamples). **FAIL.**
The discovery standouts (68% / 63%) were luck plus the up-drift at his moments (57.9% up at all of them). Idea closed; nothing added to any bot.
