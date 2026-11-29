# Decision: a trend filter from support and resistance on the 15-minute, 1-hour and 4-hour charts (3 November 2026)

**Status: asked for by the owner and built the same day** ("i want 15 and 1 hour … and 4 hour if possible. measuring
trend by support and resistance see online on how other would do it").

## Why

The owner's own failed example: the short-chart reversal said "bottom", the bigger trend was still falling, and the
price kept dropping. The common practitioner answer is to take short-chart signals only in the direction of the
longer charts' trend.

## How others measure trend from support and resistance (what was built)

Practitioner convention (market structure, "break of structure"): resistance is the last confirmed swing high,
support the last confirmed swing low; higher highs and higher lows make an uptrend, and the trend is read as up once
a candle closes above resistance, down once one closes below support. Higher-timeframe values are read on closed
candles only, so the filter never uses a candle still forming. Requiring two or three charts to agree makes the
filter stricter: fewer, more selective signals. No source showed the filter improves results; the bench compares the
filtered and unfiltered versions. (LuxAlgo concept pages on break of structure, multi-timeframe structure alignment
and higher-timeframe trend filters.)

- `structure_trend` in `core/decision/rule.py`: a swing high is a candle above the owner's `trend_swing_bars`
  candles before it and not below as many after it (so it is confirmed that many candles later); a swing low the
  mirror. Trend up on a close above the last swing high, down on a close below the last swing low; unknown until the
  first break.
- The longer candles start at the 09:30 open (09:30, 10:30 … for 1 hour; 09:30 and 13:30 for 4 hours), as charting
  platforms draw them; only completed candles count; earlier sessions come from the history carry-over.
- `band_reversal` gains `trend_minutes` (for example `[15, 60, 240]`, or `[]` for none), `trend_swing_bars` and
  `trend_rule`: `with` (puts need every chart trending down, calls every chart up) or `not_against` (no chart may
  trend against the trade). An unknown trend blocks (fail closed). Each blocked signal is logged with the charts that
  blocked it, so the bench shows what the filter removed.

## Notes for the owner

- The 4-hour chart has two candles a day; its swings need several days, so carry in about 10 earlier sessions
  (`history_sessions: 10`) or it stays unknown and blocks everything.
- `with` on three charts will trade rarely. Bench both rules beside the unfiltered version.

## Files and undo

`core/decision/rule.py`, `agent/rule.yaml` (blank keys), `tests/test_reversal.py`. Undo: `trend_minutes: []`.
