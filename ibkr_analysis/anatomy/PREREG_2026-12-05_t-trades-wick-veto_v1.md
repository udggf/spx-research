# PREREG: the owner's wick veto on T's past trades (5 Dec 2026, written before any run)

Owner, 5 Dec 2026, on T's 4 Dec put entered on a failed new low: "yeah you see why i wanted to put wick in"; to "run the wick veto check next?": "right sure". Claude. A check of an entry filter on trades that already exist: nothing fitted or tuned.

## Trades and money
The same 852 priced trades of book T as `PREREG_2026-12-05_t-trades-reversal-exit_v1.md` (Jan 2022 - Oct 2025, same-day ATM option, T's own exit A, fair and pessimistic fills, `rx_out/rx_trades.parquet`), plus the SPY move of all 985 trades.

## Veto (bars known at the option fill: SPY 1-minute bars up to and including the entry bar `ent_m`, END-labelled)
- **V1 (primary), 1-minute failed extreme against the trade:** for a put, one of the last 3 bars (ent_m - 2 .. ent_m) made a low below the lowest low of the 15 bars before it AND closed back above that old low (a new 15-minute low that did not hold). For a call, the mirror (a new 15-minute high that closed back below the old high).
- **V2 (shown), 5-minute:** the last complete 5-minute candle (minutes ending at a multiple of 5, at or before ent_m) made a low below the lowest low of the 3 five-minute candles before it and closed back above it (mirror for calls).

## Judged (V1)
Kept = trades not vetoed. **The veto helps if** kept trades beat all trades (kept mean minus all-trade mean above 0, day-clustered bootstrap 5% bound above 0) at BOTH fills, vetoed trades are below kept trades in at least 3 of 2022-2025 at fair fills, and at least 40 trades are vetoed. Otherwise "not shown". Also reported: veto counts by side, SPY bp of vetoed vs kept (all 985), V2 alike.

## Checks
Look-ahead: veto recomputed with every SPY price after `ent_m` spoiled, all trades, must match. Qwen and Kimi read the code before the result is opened.

## Amendment 1 (5 Dec 2026, after the Qwen and Kimi audits `qwen_out/wv_audit_qwen.md`, `qwen_out/wv_audit_kimi.md`; before any result was read)
A first run of the unaudited script wrote counts only (V1 347 vetoed, V2 35); its result file was not opened and is overwritten. Changes:
1. The 5% bound is a day-clustered bootstrap of (kept mean - all-trade mean): days are resampled once and both means recomputed (the first code froze the all-trade mean).
2. The year rule counts the years that have vetoed trades: vetoed below kept in at least 3 (no extra "all four years" condition).
3. Every window must be complete (15 one-minute bars for V1; four full 5-minute candles for V2), else no veto from it.
4. 985 trades and 852 priced trades are asserted; a missing SPY day stops the script; V1 and V2 must both merge.
5. A positive control beside the look-ahead test: moving the entry one bar later must change some V1 vetoes.
