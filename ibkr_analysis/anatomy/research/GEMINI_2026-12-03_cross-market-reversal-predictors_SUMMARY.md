# Gemini Deep Research (Chinese), 3 Dec 2026: cross-market reversal predictors (28 signals). Condensed record with claim status

Owner paste, 3 Dec 2026 evening (broad prompt "reversal signs in general", any market). All numbers are Gemini's report of its sources: UNVERIFIED until checked.

## Main claims
1. Repeatable reversals come from liquidity providers' limits, non-information shocks, scheduled rebalancing flows and dealer positive gamma, not from chart shapes or overbought / oversold levels. Moves driven by news, split institutional parent orders or dealer negative gamma continue. Matches our R1-R7 and C1/C2/C7 results.
2. Several signals flip sign by state (volume, last half-hour, order imbalance), which is why a linear sum of "reversal signs" cancels out (our scorecard result).
3. "Fast break through the middle line, then hold" is read as a change-point test plus a check that the original order flow has stopped (our counting result: separates reversal from retrace; payoff about nil after cost).
4. Rejected or fragile: single candles in mature markets; static Bollinger / bare RSI (Bollinger decayed after publication); 7,846-rule libraries (negative out of sample); fading the first counter-move in a strong push; CDS / index-option flow / A-D breadth as non-confirmation; free GEX (sign easily wrong); VPIN; NR7. RSI(2) works only with a 200-day filter (practitioner).

## Items relevant to SPY 0DTE / 1DTE and their status
| item | status |
|---|---|
| #8 market intraday momentum (rest of day -> last half-hour), then 1-3 day reversal | last half-hour: cycle 15 (since 2024 it goes against the day; missed the bar); noise-band intraday momentum ruled out (log, cycle 32 area); next-day reversal after the late run = C7 / late-selloff filter, both NO PASS 3 Dec |
| #13 detrended volume x down day -> next-day reversal, strongest on the index (Campbell-Grossman-Wang 1993) | UNTESTED on SPY; daily data on hand; natural filter on the dip-call F1 |
| #7 drift burst: extreme standardized local drift, down bursts with volume reverse within 5 minutes (Christensen-Oomen-Reno 2018, ES included) | close to R1-R7 push extremes (NO PASS) but a stricter, rarer trigger; untested as defined |
| #19 15-minute ETF jumps: no-news / scheduled-macro jumps reverse within 60 min, unscheduled news continues (Xiao-Yin-Zhao 2020) | partly: R3 Fed window (no pass); jump test with a macro calendar untested |
| #10 dealer gamma | GEX direction FAIL (moomoo, Nov) |
| #24 VIX / VIX3M back below 1 -> 1-3 month rebound (practitioner) | horizon too long for 0DTE / 1DTE; possible dip-call trigger only |
| #17 month-end payment-cycle reversal | monthly; not 0DTE / 1DTE |
| #1-#4, #9, #11, #12, #14, #21, #25, #26 | single-stock cross-section, bonds, FX, commodities, news / analyst data: not SPY options |
