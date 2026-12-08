# NOTE: AI Agent Lens candle and wick readings - hand-over for the candle / wick conversation (9 Dec 2026, Claude)

Owner, 9 Dec: the AI Agent Lens "might be good for candles wick"; take it to the other conversation. This note says what the indicator
measures on each candle, what was already tested from it, and what was not.

## Source
github.com/roan-maverick/tradingview-indicator-for-ai-agents, `ai-agent-lens.pine` (Pine v6, MIT), read as text on 8 Dec. Packet fields:
`docs/PACKET_SCHEMA.md`. Everything is computed on CLOSED bars; daily and 4-hour values use the [1] + lookahead_on pattern (no leak).

## Per-candle readings (lines ~200-245 of the Pine file)
- range = high - low; body = |close - open|.
- body % of range; upper wick % = (high - max(open, close)) / range; lower wick % = (min(open, close) - low) / range.
- close position in the range = (close - low) / range x 100 (50 when range is 0).
- range / ATR 14 (Wilder); gap % = (open - previous close) / previous close.
- direction bull / bear / flat.
- pattern, first match in this order: FLAT (range 0); BULLISH_ENGULFING (close > open, previous bear, close >= previous open, open <=
  previous close); BEARISH_ENGULFING (mirror); DOJI (body <= 10% of range); HAMMER (lower wick >= 2 x body and upper wick <= 15% of
  range); SHOOTING_STAR (mirror); MARUBOZU (body >= 90% of range); INSIDE_BAR; OUTSIDE_BAR; WIDE_RANGE (range >= 1.8 x ATR).
- the packet also carries the last 5 candles in the same form, so a reader sees the sequence.
The indicator itself has NO rule that uses these: they are for an AI agent to read. Only the 0-100 long / short scores trade.

## What was already tested from this repository (all committed in D:\0dte\ibkr_analysis\anatomy)
- The score setups (cross of 70, 1.5 ATR stop, 3R): `PREREG_2026-12-08_roan-maverick-two-repos-on-their-own_v1.md` + step 2: the long side
  is SPY's rise; the 60-minute same-day SHORT survived step 2 (+0.138% after cost, p 0.002) but as a card down vote it does not add
  (`PREREG_2026-12-08_lens-short-as-card-vote_v1.md`).
- Code that recomputes the Lens on SPY bars: `rm_train2_v1.py` (`sig_B`, `engine_B`, `htf_bias`), train2 ~/mm/ag_work.

## Not tested yet
- None of the per-candle wick / body / close-position readings or the pattern labels above has been tested as a reading from this
  source. Earlier cycles tested hammer and engulfing as indicator events (CYCLE_LOG line ~1752, the 17-event pool) and candle anatomy in
  other forms; check `CYCLE_LOG_0dte_v1.md` and the memory note `zdte-outside-indicator-links-2026-12-08` before choosing what to run.
- A fair first test: the lower-wick % and close position of the last closed 15- or 60-minute bar as card votes (wv11 measure, ADDS
  test), rules written first, under `BRIEF_github-repo-assessment_v1.md` step 2b.
