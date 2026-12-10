# Gemini deep research, 4 Dec 2026: who creates a long candle wick (owner pasted it, 4 Dec, late evening AEST)

Full text: `GEMINI_2026-12-04_who-creates-a-wick_FULL.md`. **Status:** numbers and citations not checked against the papers; treat as leads.

## What it says
- Five different causes make the same-looking wick, and they lead to opposite next moves: market makers pulling quotes (quick snap back), stop orders being hit (carries on), option dealers hedging (depends on the sign of their gamma), a resting order (no clear move), one large order ending (part reverses, not detectable in public data).
- 1-minute price and volume bars cannot tell them apart. That would explain why wick patterns alone fail.

## Its three tests against what we can do
1. **No-news liquidity wick, buy the snap back:** needs second-by-second quotes. We hold 1-second SPY quotes, but they are closed (owner). The bars-only version was the drift-burst test (B, 3 Dec): no reversal.
2. **Dealer gamma regime decides fade or follow:** needs option open interest for old dates. The gamma files are off limits; free history covers only the last year, which is reserved.
3. **Round-number rejection:** the first part is already queued tonight (`PREREG_2026-12-04_round-number-reject_v1.md`). The report adds a time window (12:00-15:30) and a "stop cascade" version; not added to the queued test, whose rules are fixed.

## Owner decisions this raises
- Opening the 1-second SPY quotes or the gamma files for a wick-cause test. Either would use data set aside so far.
