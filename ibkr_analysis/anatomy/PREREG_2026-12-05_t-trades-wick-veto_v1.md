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
