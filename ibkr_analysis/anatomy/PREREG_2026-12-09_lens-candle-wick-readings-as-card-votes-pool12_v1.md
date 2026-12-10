# PREREG: the AI Agent Lens per-candle readings (wick, close position, hammer / star, engulfing) as card votes, pool 12 (v1)

Written 9 Dec 2026 00:09 AEST, before any number. Source of the request: the hand-over note
NOTE_2026-12-09_agent-lens-candle-wick-readings-handover_v1.md (owner, 9 Dec: the Lens "might be good for candles wick"). Follows
BRIEF_github-repo-assessment_v1.md step 2b. The readings come from github.com/roan-maverick/tradingview-indicator-for-ai-agents (MIT), as
described in that note; the indicator has no rule of its own for them, so they are SCORE CANDIDATES, not a strategy.
Already on record: wicks as a map, as learned inputs, combined with momentum and as vetoes all failed (4-6 Dec); hammer and engulfing on
15-minute bars failed as events (17-event pool). Not tested before: these readings as votes on the hourly card, with the ADDS split.

## Votes, fixed (last regular-session bar closed at or before the decision; 15-minute and 60-minute bars)
range = high - low; body = |close - open|; upper wick = high - max(open, close); lower wick = min(open, close) - low.
1. Long wick: lower wick >= 50% of range = up; upper wick >= 50% of range = down (both true: no vote). The source gives no threshold; 50% fixed here.
2. Close position (close - low) / range: >= 80% = up, <= 20% = down. Fixed here; the opposite reading shows as a negative score.
3. Hammer / star, the source's label in its own order (not flat, not engulfing, body > 10% of range): hammer (lower wick >= 2 x body and
   upper wick <= 15% of range) = up; shooting star (mirror) = down.
4. Engulfing, the source's definition: bull (close > open, previous bar down, close >= previous open, open <= previous close) = up; mirror = down.
A bar with zero range gives no vote.

## Measure and reading: exactly pool 11 (PREREG_2026-12-08_williams-readings-as-card-votes-pool11_v1.md, code of wv11_train2_v2.py)
Five :35 decisions, SPY 2017-18, 2019-20, 10 Jan 2022 - 19 Nov 2025; in at the close of t+1, out t+61; excess over the slot mean, signed by
the vote; judged in busy hours, all hours beside. 4 votes x 2 bar sizes x up / down = 16 tries.
VALID: score 2.5+ and right side in all but one counted year (20+ votes). ADDS: where the card's net points do not already point the vote's
way, signed excess above zero with score 1.5+. CANDIDATE needs both. Control (N1 up, N2 down) as in v2 of pool 11, or the run is void.
Expectation written first: none VALID; close position on the 60-minute bar the nearest, and only where the card already agrees.

## Files
`lcw12_train2_v1.py` (one run; refuses if `lcw12_result_v1.json` exists; result read-only).
Detail fixed before the run: only a full bar of the same day votes. For engulfing, the "previous bar" of the day's first 60-minute bar is
the last bar of the day before (as a chart would show it). Look-ahead check in the script: votes on the first two thirds of the bars equal the full run.

## RESULT (9 Dec 00:10 AEST, one run, controls passed, not void): 0 of 16 VALID
9,851 decisions, 2,451 in busy hours. Best row: close position <= 20% on the 60-minute bar = down, busy hours: 590 votes, +25.2c
(+0.037%), score 1.85, right 5 of 7 years; where the card does not already point down it is -6.6c. Long upper wick on the 60-minute bar =
down: +21.5c, score 1.0, and -29c where the card disagrees. Every 15-minute reading is negative in busy hours (-3c to -49c).
Hammer / star: 53-87 busy votes each, all negative. Engulfing: -24c to +20c, scores under 0.7.
Where the card does not agree with the candle, the 15-minute readings are wrong by a clear margin: long lower wick up -58c (score -2.32),
long upper wick down -64c (-2.73), close near the high up -53c (-2.77, wrong 6 of 7 years), close near the low down -47c.
Mechanism: in a busy hour the last 15-minute candle mostly shows which way the hour just went, which the card already knows from its hourly
votes. When the candle disagrees with the card (a lower wick or a close near the high while the card points down), the next hour follows
the card, not the candle: the wick is a pause inside the move, not a turn. On 60-minute bars the close-position reading is the card's own
direction again (same hour, same information), so it adds nothing where the card is silent.
This matches the 4-6 Dec wick results (map, learned inputs, wick x momentum, vetoes: all no). Closed: the Lens per-candle readings as card
votes, on 15- and 60-minute bars. Not a candidate: "trade against the candle when the card disagrees" is just the card.
