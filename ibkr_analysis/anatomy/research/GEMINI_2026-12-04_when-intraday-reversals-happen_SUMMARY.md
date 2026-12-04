# Gemini deep research, 4 Dec 2026: when intraday reversals happen (owner pasted it, 4 Dec, about 23:15 AEST)

Full text: `GEMINI_2026-12-04_when-intraday-reversals-happen_FULL.md`. Prompt: `PROMPT_2026-12-03_gemini-deepresearch-when-intraday-reversals-happen_v1.md`.
**Status of the claims:** not checked against the papers. Treat every number and citation as a lead. Several citations are to working papers or practitioner sites, and some (2026 titles) could not be confirmed here.

## What it says, in short
- On broad index products, intraday moves tend to continue, not reverse. Reversals concentrate in special windows. This matches our own tests.
- It says these do not work after costs: single candle shapes, standard indicator rules, fading VWAP stretches, unfiltered opening-range breaks, fading the last half hour on the index.

## Its ten ideas against our own record
1. **High-volume drift burst, buy the rebound:** tested 3 Dec (B, 5 and 15 minutes, no reversal). Closed.
2. **Positive dealer gamma, fade a stretch:** the GEX direction test failed on 26 Nov; this exact combination is untested. Needs the gamma files, which are off limits. Owner decision.
3. **Small overnight gap fade:** gap fade failed (inventory row 22). Closed.
4. **Reversion in 16:00-16:15 futures:** not tradable with same-day SPY options.
5. **Strike pinning in the last 60-90 minutes:** untested; needs open interest by strike, which we hold only for reserved days.
6. **60-minute move of 4.5-6 times normal, no news:** 15-minute jumps failed (J, 3 Dec). The 60-minute version is untested, but about 15-35 events a year.
7. **End-of-day reversal of single losing stocks:** stock baskets, not SPY options.
8. **Round-number touch and reject:** **untested and cheap.** Needs a random-level control. Queued below.
9. **First-hour range edge fade:** opening-range levels did not differ from random levels (inventory row 18). Closed.
10. **VIX term-structure gate on dip buys:** VIX family tested several times; a gate, not a trade.

## Next
Round-number test: preregistered and run after the wick test, with random price levels as the control.
