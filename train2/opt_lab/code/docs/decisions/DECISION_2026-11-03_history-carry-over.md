# Decision: earlier sessions carried into tonight (3 November 2026)

**Status: asked for by the owner and built the same day** ("yes build the yesterday prices carry over").

## Why

A setup on long candles waits for enough of them. With 15-minute candles and a 20-candle Bollinger band, tonight's
own session gives the 20th candle only at about 14:30. A chart reads the earlier days too, so its indicators are
ready at the open. The bot now does the same.

## What it does

- `core/history.py` reads up to the setup's number of earlier sessions (`history_sessions`, the owner's; 0 = tonight
  only) from the data the bot already holds: the earlier nights of the bench's source (the Databento import or the
  recordings) and, on a live or shadow night, the earlier nights in the event log that the nightly recorder fills.
- Only sessions strictly before tonight (causal), only regular hours, only real-time quotes. The bars are built by
  the engine's own `BarBuilder` from the bid-ask midpoint, as tonight's are.
- A session in the data but unusable (for example delayed quotes only) is skipped and named; sessions the data does
  not hold are counted. Fewer sessions than asked means the setup warms up later, never a made-up price.
- The night's log gets a `history` event: `"2 of 2 earlier sessions carried in (2026-10-30, 2026-10-31), 780 bars"`.
- Used by `band_reversal` today (its candles never span two sessions); the menu and the take-every rule pass it on.
  The AI's snapshot is unchanged.

## Files

`core/history.py` (new), `core/decision/rule.py` (`history_sessions`, `warm`, candles keyed by session),
`replay.py`, `run.py`, `shadow.py` (carry in before the night), `agent/rule.yaml` (the blank `history_sessions`).
Tests: `tests/test_history.py`.

## Undo

`history_sessions: 0`.
