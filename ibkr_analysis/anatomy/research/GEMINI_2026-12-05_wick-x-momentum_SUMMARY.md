# Gemini deep research, 5 Dec 2026: wick shape x momentum (owner pasted it just after midnight AEST; the report is in Chinese)

Full text: `GEMINI_2026-12-05_wick-x-momentum_FULL_zh.md`. **Status:** numbers and citations not checked against the papers; treat as leads.

## What it says
- After removing simple momentum and distance from the recent high or low, a wick alone has almost no average direction left after costs. Our planted-effect work found the same: those inputs already show about 70% of a big wick.
- What a wick adds is mainly **how volatile the next minutes are** and **which side price reaches first**, not the average move.
- Wick and momentum together can matter: a wick against a stretched move on 1-hour and daily bars; on 1-minute bars it matters after a breakout that closes back inside.
- Machine learning: raw prices plus volume worked at least as well as piles of indicators; unfinished higher-timeframe bars create fake accuracy (we count only finished bars).

## Against our own record
- **Breakout that closes back inside (Perdomo 2026):** tested on 4 Dec (PX) on 1m and 5m SPY over about seven years: no effect. The study used 3 months of NASDAQ futures and no costs.
- **Noise-band breakouts:** the published intraday trend rule failed here earlier.
- **Round-number rejection:** queued tonight.
- **Path ("which side first"):** our learned wick test scores the average 15-minute move only. A path label is untested with the learned inputs, but section 9 of the LW preregistration closes new labels on the same bars if both LW and PX fail. Reopening it is the owner's decision.
- **Wicks for volatility:** untested here as a direction-free idea. It would suit an option buyer only if the option price does not already include it.
