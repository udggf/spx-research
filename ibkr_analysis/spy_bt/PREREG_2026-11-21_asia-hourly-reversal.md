# Pre-registration: the reversal rule on the owner's own markets, hourly bars (21 Nov 2026, before any result)

Owner wants the strategy tested on the data we have; v2's main markets are the Nikkei 225 and KOSPI 200 (STRATEGY_V2.html).
Free data there: hourly index bars only (Yahoo ^N225 from 2023-11-21, ^KS200 from 2023-11-17), no 15-minute bars and no
option prices. LOCKS (D:\0dte\n225\LOCK_2026-11-19.md, D:\0dte\kospi\LOCK_2026-11-19.md): rows from 2025-07-01 are dropped
right after loading. All usable rows fall in the locks' validation window: this is its one use for this rule.

Rule on 1-hour bars (Trading Strategy V1, same as before): TOP close > upper Bollinger (20, 2) and RSI(6) > 80 and NEW0 > 80;
BOTTOM mirror (RSI < 25, NEW0 < 20); fires when it becomes true; fade. Direction only (no options, no costs): signed index
move from the signal bar's close to the close 1 and 2 bars later, in the trade's direction.
PASS only if, pooled over both markets at 2 bars: mean > 0, more than 50% right, and t >= 2.0.

## RESULT (21 Nov 2026) - FAIL
Pre-lock hourly bars (Nikkei 2,732 from 2023-11-21; KOSPI 2,343 from 2023-11-17; nothing from 2025-07-01 loaded into any
statistic). Signals: Nikkei 67, KOSPI 54. Two bars later, pooled: mean -7.5 bp, right way 38%, t -1.20 (Nikkei 34% right,
KOSPI 43%). The fade went the wrong way more often than not in both markets.
