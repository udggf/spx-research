# Decision: filters for the band reversal, a random comparison, and the menu trimmed (3 November 2026)

**Status: asked for by the owner and built the same day** ("sure", after the article on testing indicators; "also
for candle formation … like we had in the dashboard project"; "for the drop out ones maybe its time to consider
deleting them").

## Why

The signal screen kept one setup: the band reversal with the trend filter, out after 30 minutes (`rev-trend-30m`).
The owner asked to widen it with more technical analysis. The article the owner shared puts the work where the
results of 3 November point: describe a behaviour simply, then spend most of the effort testing it, against
randomness, across time, without stacking indicators of one family.

## What was built

**A random comparison in the screen** (`tools/signal_screen.py`): every candidate's signals are compared with 1,000
sets of random trades that keep each signal's time of day, direction and hold, on a random night. KEEP now also needs
the setup to beat 95% of those sets. This stops time-of-day drift, or a market that mostly rose, from passing as an
edge.

**Three optional filter groups on `band_reversal`** (each all or nothing; left out, nothing changes):

- **Trend strength (ADX):** `adx_minutes`, `adx_period`, `adx_level`. Wilder's ADX on the longer candles. Below the
  level the trend is weak and the trend filter is set aside (reversals both ways); at or above it, the trend filter
  applies. The owner's point that "all three charts trending" is not always right.
- **Volatility state (NATR):** `natr_period`, `natr_lookback`, `natr_state` (`rising` or `falling`). Wilder's ATR as a
  share of the close, on the signal's candles, against its value N candles earlier.
- **Candle formation:** `candle_patterns` (any of `hammer`, `bullish_engulfing` for calls, `shooting_star`,
  `bearish_engulfing` for puts), `shadow_to_body_min`, `tiny_shadow_to_range_max`. The geometry of the dashboard
  repository's analyzer (Nison); its numbers there are 2.0 and 0.10. The signal candle itself must form one pointing
  the trade's way. The band and RSI extreme give the context the book asks for, so no separate prior-trend test.

Time of day needs no code: `entry_from` and `entry_until` already set it.

**The menu trimmed:** `opening_range` and `midday_range` are off the menu in `agent/rule.yaml` (screened DROP). Their
code, numbers and tests stay, so the past results can still be checked and re-run; they cost nothing while unused.
The owner removes the dropped candidates from the local bench file.

## Variants decided before any result (test only these)

`rev-trend-30m` (as it is), `rev-adx` (ADX 14 on 15-minute candles, level 20), `rev-vol-up` and `rev-vol-down` (NATR
14 against 10 candles earlier), `rev-morning` (10:00–12:00), `rev-afternoon` (12:00–15:00), `rev-candles` (the four
patterns, 2.0 and 0.10). Screened first; only a KEEP goes to the bench; the winner gets the one look at the sealed
nights. Adding variants after seeing these results would make the test mean less.

## Files

`core/decision/rule.py` (`adx`, `natr`, `candle_patterns`, the filters; candles now carry their open),
`tools/signal_screen.py` (`random_comparison`), `agent/rule.yaml` (menu), tests in `tests/test_reversal.py` and
`tests/test_signal_screen.py`.
