# Pre-registration: multi-timeframe reversal confluence (21 Nov 2026, before any result)

Owner 21 Nov 2026: "it has to be a condition during entry ... looking at more granular time levels, one hourly, four hourly,
has a reversal also been called, or it's just on the 15 minute?" Not tested before: the FULL reversal signal on the 1-hour
and 4-hour charts (earlier tests used only hourly RSI as confirmation and the 4-hour as a trend filter), and a 5-minute trigger.

## Reversal condition (the same on every timeframe; Trading Strategy V1)
TOP: close > upper Bollinger (20, 2) and RSI(6) > 80 and NEW0 中线 > 80. BOTTOM: close < lower band and RSI(6) < 25 and 中线 < 20.
Bars 09:30-based, regular hours, indicators carried across days. 4-hour bars: 09:30-13:29 and 13:30-15:59.

## Versions (only these four; FADE: top -> buy put, bottom -> buy call)
- V1: 15-min reversal fires (becomes true) AND the 1-hour condition is true on its last or previous COMPLETED bar.
- V2: V1 AND the 4-hour condition is true on its last or previous completed bar.
- V3: V1, then entry only at the first 5-minute bar within 30 minutes that closes back inside its own 5-minute band
  (below the upper band after a 5-minute bar above it, for a put; mirror for a call). No such bar -> no trade.
- V4: V2 with the same 5-minute trigger.
Signals 10:00-15:00 NY; one position at a time, max 2 a day, none after a loss; per contract; minus $2 a contract spread.

## Data and bar (all of 2022-01-03 .. 2025-10-31 is used now; this spends the 2024-25 check years)
Outcome: the dataset's 0 DTE SPY option result, PRIMARY hold 60 minutes (+50% / -25%); 20 minutes reported beside.
PASS for a version (primary hold) only if ALL: >= 30 trades; mean > 0 after the spread charge in 2022-23 AND in 2024-25;
pooled day-level t >= 2.5 (strict, because 4 versions x 2 holds are looked at). Then checked on Nov 2025 - Jul 2026 real
bid / ask before any paper use.

## RESULT (21 Nov 2026; confluence_report.txt) - all FAIL
238 raw 15-min reversal signals in 2022-01 .. 2025-10. V1 (15-min + 1-hour reversal): 19 trades, -$13.16 a contract a trade,
26% wins, t -1.0 (both halves negative). V2 (+ 4-hour): 1 trade. V3 (V1 + 5-min re-entry): 6 trades, 0 wins, t -2.35.
V4: no trades. When the reversal shows on several timeframes at once, fading it lost more (strong moves kept going).
2024-25 is now spent for this rule family.
